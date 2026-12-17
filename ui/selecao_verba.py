import unicodedata
import streamlit as st
from data import ProvedorDadosFhemig
from calculadoras import CalculadoraVerba, REGISTRO_CALCULADORAS
from utils import FormatadorCampos, GeradorPDF
from datetime import date 
from .config import CONFIG_CAMPOS

# Filtro do select de verbas: rótulo exibido → regra (nome da verba, metadados em tabelas.json) → entra na lista?
FILTROS_TIPO_VERBA = {
    "Todas": lambda nome, meta: True,
    "Vantagens": lambda nome, meta: meta["tipo"] == "Vantagem",
    "Descontos": lambda nome, meta: meta["tipo"] == "Desconto",
    "Piso Enfermagem": lambda nome, meta: nome.startswith("Piso Enfermagem"),
}

# Verbas de meses de direito em que o valor mensal é fixo: cada mês vira um lançamento com sua competência.
# (GIEFS — Meses fica de fora porque o valor muda de mês a mês.)
VERBAS_COMPETENCIA_POR_MES = {
    "GRS — Meses (Atraso)", "GRS — Meses (Reposição)",
    "Piso Enfermagem — Meses (Atraso)", "Piso Enfermagem — Meses (Reposição)",
    "Vencimento Básico — Meses (Atraso)", "Vencimento Básico — Meses (Reposição)",
    "Abono de Emergência — Meses (Atraso)", "Abono de Emergência — Meses (Reposição)",
}

# Campos pré-preenchidos com o último lançamento de uma verba do histórico: campo → nome da verba
CAMPOS_ULTIMO_LANCAMENTO = {
    "grat_final_semana": "Gratificação de Final de Semana (Atraso)",
    "adicional_noturno": "Adicional Noturno (Atraso)",
    "valor_13_salario": "13º Salário (Atraso)",
    "giefs_13_salario": "GIEFS — 13º Salário (Atraso)",
    "piso_13_salario": "Piso Enfermagem — 13º Salário (Atraso)",
}

# Devolução Custeio Ajuda de Custo: a base é a soma de todas as parcelas fixa e variável lançadas
NOMES_AJUDA_CUSTO = ("Ajuda de Custo Fixa (Atraso)", "Ajuda de Custo Variável (Atraso)")

# Vantagens que não entram em "Outras Vantagens" do INSS Mensal (as de 13º entram no INSS do 13º)
NOMES_EXCLUIDOS_INSS = {
    "Ajuda de Custo Fixa (Atraso)",
    "Ajuda de Custo Variável (Atraso)",
    "13º Salário (Atraso)",
    "GIEFS — 13º Salário (Atraso)",
    "Piso Enfermagem — 13º Salário (Atraso)",
    "GRS — 13º Salário",
}

CAMPOS_DO_HISTORICO = (*CAMPOS_ULTIMO_LANCAMENTO, "valor_ajuda_custo", "valor_outras_vantagens")


def _valor_do_historico(campo: str, historico: list) -> float | None:
    """Valor que a lista de cálculos fornece para o campo (None se não houver lançamento de origem)."""
    if campo == "valor_outras_vantagens":
        return sum(
            (item["valor"] for item in historico
             if item.get("tipo") == "Vantagem" and item.get("nome_verba") not in NOMES_EXCLUIDOS_INSS),
            start=0.0,
        )
    if campo == "valor_ajuda_custo":
        lancamentos = [item["valor"] for item in historico if item.get("nome_verba") in NOMES_AJUDA_CUSTO]
        return sum(lancamentos) if lancamentos else None
    nome_alvo = CAMPOS_ULTIMO_LANCAMENTO[campo]
    return next((item["valor"] for item in reversed(historico) if item.get("nome_verba") == nome_alvo), None)


class SelecaoVerba:

    def __init__(self):
        # Carrega o session_state["historico"] vazio se não houver dados salvos no banco
        if "historico" not in st.session_state:
            st.session_state["historico"] = []

        if "ultimo_resultado" not in st.session_state:
            st.session_state["ultimo_resultado"] = None

        # Entra na `key` da tabela do histórico: mudar o número recria a tabela sem linhas marcadas
        # (a seleção guarda posições, que deixam de valer quando a lista muda)
        if "historico_nonce" not in st.session_state:
            st.session_state["historico_nonce"] = 0

        if "ultima_verba_selecionada" not in st.session_state:
            st.session_state["ultima_verba_selecionada"] = None

        # Guarda o último valor digitado em cada campo, entre trocas de verba
        if "valores_digitados" not in st.session_state:
            st.session_state["valores_digitados"] = {}

        # Guarda a última "assinatura" do cabeçalho vista, para detectar troca de servidor
        if "ultima_referencia_cabecalho" not in st.session_state:
            st.session_state["ultima_referencia_cabecalho"] = None

        # (masp, admissão) do servidor a que pertencem os valores digitados nas verbas
        if "servidor_das_verbas" not in st.session_state:
            st.session_state["servidor_das_verbas"] = None

    def render(self):
        self._render_aviso_troca_servidor()

        verbas_json = ProvedorDadosFhemig.obter_verbas()
        st.markdown("### 1. Selecione a verba")

        # Filtro por tipo, só para encurtar a lista do select (não altera nada do cálculo).
        # Se a verba selecionada não pertencer ao tipo escolhido, o select volta para o placeholder.
        filtro_tipo = st.radio(
            "Tipo de verba",
            options=list(FILTROS_TIPO_VERBA),
            horizontal=True,
            key="filtro_tipo_verba",
        )
        entra_na_lista = FILTROS_TIPO_VERBA[filtro_tipo]

        # Ordem alfabética ignorando acentos e maiúsculas (ex.: "Décimo..." entre "D" e não depois do "Z")
        nomes_verbas = sorted(
            (nome for nome, meta in verbas_json.items() if entra_na_lista(nome, meta)),
            key=lambda nome: unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().casefold(),
        )

        opcoes = ["— Selecione uma verba —"] + nomes_verbas
        verba_input   = st.selectbox(
            "Verba",
            options=opcoes,
            label_visibility="collapsed"
        )

        if verba_input == "— Selecione uma verba —":
            st.info("Selecione uma verba acima para exibir os campos de cálculo.")
            # Persistir a tabela do histórico (mesmo quando não tiver verba selecionada)
            self._render_historico()
            return

        st.divider()

        """
        Detecta troca de verba: se a verba escolhida agora é diferente da última
        selecionada, faz dois ajustes de estado:
        1. Limpa "ultimo_resultado" — some o resultado (e tudo que depende dele:
            competência, observação, botão "Adicionar à lista") da tela, já que
            pertence ao cálculo da verba anterior.
        2. Incrementa "verba_nonce" — esse número entra na `key` de todos os
            campos (`f"{nonce}::{campo}"`), fazendo o Streamlit tratá-los como
            widgets "novos" e reaplicar o `value=valor_default` (histórico/
            persistido/cabeçalho), em vez de manter o valor antigo que estava
            guardado na `key` da verba anterior.
        Só entra aqui na troca de verba (não em todo rerun) — por isso a comparação
        com "ultima_verba_selecionada" antes de agir.
        """
        if st.session_state.get("ultima_verba_selecionada") != verba_input:
            st.session_state["ultimo_resultado"] = None
            if "verba_nonce" not in st.session_state:
                st.session_state["verba_nonce"] = 0
            st.session_state["verba_nonce"] += 1
            st.session_state["ultima_verba_selecionada"] = verba_input

        # Seleciona a verba e passa os metadados correspondentes
        st.markdown("### 2. Preencha os dados")
        verba_meta = verbas_json[verba_input]

        if verba_meta["tipo"] == "Vantagem":
            tipo_tag = (
            '<span style="background:#e6f5ee;color:#1a7f4b;padding:2px 10px;'
            'border-radius:20px;font-size:0.75rem;font-weight:700;">VANTAGEM</span>'
            ) # Sintaxe para concatenar string
        else:
            tipo_tag = (
            '<span style="background:#fef2f2;color:#b91c1c;padding:2px 10px;'
            'border-radius:20px;font-size:0.75rem;font-weight:700;">DESCONTO</span>'
        )

        st.markdown(f'**Verba {verba_meta["codigo"]}** &nbsp; {tipo_tag}', unsafe_allow_html=True)

        # Verifica se existe calculadora correspondente
        calculadora = REGISTRO_CALCULADORAS.get(verba_input)
        if calculadora: 
            self._render_calculadora(calculadora, verba_meta, verba_input)

        # Fica fora do if p/ persistir a tabela do histórico (mesmo se não encontrar calculadora ou quando trocar de verba)
        self._render_historico()

    def _render_calculadora(self, calculadora: CalculadoraVerba, verba_meta: dict, nome_verba: str):
        # Exibe a fórmula
        st.caption(calculadora.descricao_formula)

        # Pega valores default preenchidos no cabeçalho
        ds = st.session_state.get("dados_servidor", {})

        # Nonce da verba atual
        nonce = st.session_state.get("verba_nonce", 0)

        # Atalho para o dicionário persistente
        persistidos = st.session_state["valores_digitados"]

        # Gera os campos dinamicamente
        valores = {}
        cols = st.columns(2)

        """
        Se vencimento/ch_mensal/piso do cabeçalho mudarem, limpa o valor persistido
        desses campos e bump no verba_nonce para recriar as `key`s dos widgets —
        assim o cabeçalho novo "irradia" para os campos, e a partir daí o usuário
        pode editá-los livremente até a próxima mudança. Se mudou o próprio servidor
        (nova busca por MASP/admissão), limpa TODOS os valores digitados (GIEFS, GRS,
        dias...). Nos dois casos o resultado na tela sai, pois usou os dados antigos.
        Informar o primeiro MASP (servidor anterior None) não conta como troca.
        """
        servidor_atual = st.session_state.get("ultima_busca_servidor")
        servidor_anterior = st.session_state["servidor_das_verbas"]
        trocou_servidor = servidor_anterior is not None and servidor_anterior != servidor_atual
        st.session_state["servidor_das_verbas"] = servidor_atual
        if trocou_servidor:
            persistidos.clear()

        referencia_cabecalho = (ds.get("vencimento_basico"), ds.get("ch_mensal"), ds.get("piso_enfermagem"))
        referencia_anterior = st.session_state["ultima_referencia_cabecalho"]
        if trocou_servidor or (referencia_anterior is not None and referencia_anterior != referencia_cabecalho):
            for campo_cabecalho in ("vencimento_basico", "carga_horaria_mensal", "valor_base_aumento", "valor_piso"):
                persistidos.pop(campo_cabecalho, None)
            st.session_state["verba_nonce"] = st.session_state.get("verba_nonce", 0) + 1
            nonce = st.session_state["verba_nonce"]  # atualiza a variável já usada nas keys abaixo
            st.session_state["ultimo_resultado"] = None
        st.session_state["ultima_referencia_cabecalho"] = referencia_cabecalho

        for i, campo in enumerate(calculadora.campos_necessarios):
            config = CONFIG_CAMPOS.get(campo)

            # Define os valores default para cada campo
            ## Campos do Cabeçalho → default do cabeçalho, mas persiste o que digitei
            if campo == "vencimento_basico":
                valor_default = persistidos.get(campo, ds.get("vencimento_basico"))
            elif campo == "carga_horaria_mensal":
                valor_default = persistidos.get(campo, ds.get("ch_mensal"))
            elif campo == "valor_base_aumento":
                valor_default = persistidos.get(campo, ds.get("vencimento_basico"))
            ## Piso Enfermagem → default do cabeçalho (PENF II/IV contratados, 0 nos demais cargos)
            elif campo == "valor_piso":
                valor_default = persistidos.get(campo, ds.get("piso_enfermagem", 0.0))
            ## Campos de selectbox → índice vem do persistido (se a opção existir)
            elif campo in ("ano_referencia", "ano_referencia_aumento"):
                opcoes_ano = [2024, 2026] if campo == "ano_referencia_aumento" else [2024, 2025, 2026]
                valor_persistido = persistidos.get(campo)
                if valor_persistido in opcoes_ano:
                    ano_default = valor_persistido
                else:
                    ano_default = date.today().year if date.today().year in opcoes_ano else opcoes_ano[-1]
                indice_default_ano = opcoes_ano.index(ano_default)
            ## Campos do Histórico → lançamento da lista primeiro, valor digitado como fallback
            elif campo in CAMPOS_DO_HISTORICO:
                valor_historico = _valor_do_historico(campo, st.session_state["historico"])
                valor_default = valor_historico if valor_historico is not None else persistidos.get(campo, 0.0)
            ## IPSEMG de filhos: campo editável, com a regra geral por filho como default
            elif campo == "valor_ipsemg_filho_menor21":
                valor_default = persistidos.get(campo, 60.0)
            elif campo == "valor_ipsemg_filho_21_39":
                valor_default = persistidos.get(campo, 90.0)
            # Demais manuais → persistido, com default puro
            elif campo == "ajuda_custo_fixa_diario":
                valor_default = persistidos.get(campo, 50.0)  # parcela fixa (3198): valor previsto, editável
            elif campo in ("dias_trabalhados", "numero_meses", "dias_ferias_indenizadas", "faltas_horas", "faltas_dias"):
                valor_default = persistidos.get(campo, 1)
            else:  # horas_realizadas, abono_emergencia, valor_giefs, valor_piso, valor_grs, etc.
                if config["tipo"] == "moeda":
                    valor_default = persistidos.get(campo, 0.0)
                else:
                    valor_default = persistidos.get(campo, 0)

            ## Chave sempre com nonce: widget "novo" a cada troca de verba
            campo_key = f"{nonce}::{campo}"

            with cols[i % 2]:
                if campo in ("ano_referencia", "ano_referencia_aumento"):
                    valores[campo] = st.selectbox(
                        config["label"],
                        options=opcoes_ano,
                        index=indice_default_ano,
                        help=config.get("help"),
                        key=campo_key,
                    )
                elif campo in ("dias_trabalhados", "dias_ferias_indenizadas", "faltas_dias"):
                    valores[campo] = st.number_input(
                        config["label"],
                        value=valor_default,
                        min_value=1,
                        max_value=30,
                        key=campo_key,
                    )
                elif campo == "numero_meses":
                    valores[campo] = st.number_input(
                        config["label"],
                        value=valor_default,
                        min_value=1,
                        max_value=12,
                        key=campo_key,
                    )
                elif campo == "faltas_horas":
                    valores[campo] = st.number_input(
                        config["label"],
                        value=valor_default,
                        key=campo_key,
                    )
                else: # vencimento_basico, carga_horaria_mensal, horas_realizadas, valor_grs, etc.
                    valores[campo] = st.number_input(
                            config["label"],
                            value=valor_default,
                            help=config.get("help"),
                            key=campo_key,
                        )

            # Persiste o valor atual. Exceção: valor que veio da lista não é "digitado" — se fosse
            # guardado aqui, continuaria aparecendo depois de o lançamento ser removido
            if campo in CAMPOS_DO_HISTORICO and valor_historico is not None:
                persistidos.pop(campo, None)
            else:
                persistidos[campo] = valores[campo]

        if st.button("Calcular", type="primary", use_container_width=True):
            resultado = calculadora.calcular(**valores)

            # Se for Aumento Salarial, inclui o ano no nome p/ diferenciar no histórico
            nome_verba_historico = nome_verba
            if nome_verba == "Aumento Salarial":
                nome_verba_historico = f"{nome_verba} ({valores['ano_referencia_aumento']})"

            st.session_state["ultimo_resultado"] = {
                "nome_verba": nome_verba_historico,
                "codigo": verba_meta["codigo"],
                "tipo": verba_meta["tipo"],
                "valor": resultado.valor,
                "memoria": resultado.memoria_calculo,
                "numero_meses": valores.get("numero_meses"),
            }
        # Fica fora do if p/ persistir o resultado mesmo se clicar em outro campo (rerender do streamlit)
        self._render_resultado()

    def _render_resultado(self):
        ur = st.session_state["ultimo_resultado"]

        # Limpa a renderização do resultado e tudo depois dele
        if ur is None:
            return

        st.divider()
        st.markdown("### Resultado")
        st.metric(label="Resultado", value=FormatadorCampos.brl(ur["valor"]), label_visibility="collapsed")

        with st.expander("Ver memória de cálculo", expanded=True):
            texto_memoria = "\n".join(ur["memoria"])
            st.code(texto_memoria, language="text")

        # Renderiza os campos correspondentes e retorna a competência e a observação
        ## Se verba selecionada for da lista das de múltiplos meses de competência e o número de meses for maior que 1
        por_mes = ur["nome_verba"] in VERBAS_COMPETENCIA_POR_MES and (ur.get("numero_meses") or 1) > 1
        if por_mes:
            competencias = self._render_competencias_meses(ur["numero_meses"])
            competencia = None
        else:
            competencia = self._render_competencia(ur["nome_verba"])
        observacao = self._render_observacao()

        # Meses repetidos bloqueiam o lançamento
        repetidas = por_mes and len(set(competencias)) < len(competencias)
        if repetidas:
            st.warning("Há competências repetidas. Ajuste os meses para poder adicionar à lista.")

        if st.button("➕ Adicionar à lista", type="secondary", use_container_width=True, disabled=repetidas):
            if por_mes:
                # Um lançamento por mês de competência; a última parcela absorve a diferença de centavos
                n = len(competencias)
                parcela = round(ur["valor"] / n, 2)
                for i, comp in enumerate(competencias):
                    valor_item = round(ur["valor"] - parcela * (n - 1), 2) if i == n - 1 else parcela
                    st.session_state["historico"].append({
                        "nome_verba": ur["nome_verba"],
                        "codigo": ur["codigo"],
                        "tipo": ur["tipo"],
                        "valor": valor_item,
                        "memoria": ur["memoria"] + [
                            f"Competência {comp} ({i + 1}/{n}): {FormatadorCampos.brl(valor_item)}"
                        ],
                        "competencia": comp,
                        "observacao": observacao,
                    })
            else:
                st.session_state["historico"].append({
                    "nome_verba": ur["nome_verba"],
                    "codigo": ur["codigo"],
                    "tipo": ur["tipo"],
                    "valor": ur["valor"],
                    "memoria": ur["memoria"],
                    "competencia": competencia,
                    "observacao": observacao
                })
            st.session_state["historico_nonce"] += 1
            st.rerun()

    def _render_competencias_meses(self, numero_meses: int) -> list[str]:
        """Um seletor mês/ano por mês de direito. Sugere meses consecutivos a partir do mês anterior;
        a chave de cada seletor inclui a escolha do anterior, então mudar um mês reajusta os seguintes."""
        st.divider()
        st.markdown("#### 📅 Competências")
        st.caption(f"Selecione o mês/ano de referência de cada um dos {numero_meses} meses de direito")

        hoje = date.today()
        mes, ano = (12, hoje.year - 1) if hoje.month == 1 else (hoje.month - 1, hoje.year)

        competencias = []
        chave_anterior = ""
        for i in range(numero_meses):
            col_mes, col_ano = st.columns(2)
            mes = col_mes.selectbox(
                f"Mês {i + 1}", options=range(1, 13), format_func=lambda m: f"{m:02d}",
                index=mes - 1, key=f"comp_mes_{i}{chave_anterior}",
            )
            ano = col_ano.selectbox(
                f"Ano {i + 1}", options=range(2000, 2031),
                index=ano - 2000, key=f"comp_ano_{i}{chave_anterior}",
            )
            competencias.append(f"{mes:02d}/{ano}")
            chave_anterior = f"_{mes}_{ano}"
            # Sugestão do próximo seletor: mês seguinte
            mes, ano = (1, ano + 1) if mes == 12 else (mes + 1, ano)
            ano = min(ano, 2030)
        return competencias

    def _render_competencia(self, nome_verba: str):
        st.divider()
        st.markdown("#### 📅 Competência")

        if nome_verba in (
            "13º Salário (Atraso)",
            "13º Salário (Reposição)",
            "GIEFS — 13º Salário (Atraso)",
            "GIEFS — 13º Salário (Reposição)",
            "Piso Enfermagem — 13º Salário (Atraso)",
            "Piso Enfermagem — 13º Salário (Reposição)",
            "GRS — 13º Salário",
            "IPSEMG 13º Salário Restituição (Atraso)",
            "IPSEMG 13º Salário (Reposição)",
            "INSS sobre 13º Salário Restituição (Atraso)",
            "INSS sobre 13º Salário (Reposição)",
        ):
            # Apenas ano
            st.caption("Selecione o ano de referência do cálculo")
            hoje = date.today()
            ano = st.selectbox("Ano", options=range(2000, 2031), index=hoje.year - 2000)
            competencia = str(ano)
            return competencia
        else: 
            st.caption("Selecione o mês/ano de referência do cálculo")

            # Lógica para buscar mês anterior e ano atual como default
            hoje = date.today()
            if hoje.month == 1:
                mes_default, ano_default = 12, hoje.year - 1
            else:
                mes_default, ano_default = hoje.month - 1, hoje.year

            # Competência do cálculo (mês/ano)
            col_mes, col_ano = st.columns(2)
            mes = col_mes.selectbox("Mês", options=range(1, 13), format_func=lambda m: f"{m:02d}", index=mes_default - 1)
            ano = col_ano.selectbox("Ano", options=range(2000, 2031), index=ano_default - 2000)
            competencia = f"{mes:02d}/{ano}"

            return competencia

    def _render_observacao(self): 
        st.divider()
        st.markdown("#### 📝 Observação")
        observacao = st.text_area(
            "Observação (opcional)",
            max_chars=200,
            placeholder="Ex: Verba calculada com base no mês de competência...",
            label_visibility="collapsed",
        )
        st.caption(f"{len(observacao)}/200 caracteres")
        return observacao

    def _render_aviso_troca_servidor(self):
        """Avisa quando a lista de cálculos foi montada para outro servidor e oferece limpar ou manter.

        O dono da lista, [masp, admissão], fica em dados_servidor para ser salvo com a análise: o aviso
        continua após um F5 e some sozinho se o técnico voltar ao MASP anterior (ex.: erro de digitação).
        """
        ds = st.session_state["dados_servidor"]
        if not st.session_state["historico"]:
            ds["servidor_da_lista"] = None
            return

        busca = st.session_state.get("ultima_busca_servidor")
        if not busca:
            return
        atual = list(busca)
        dono = ds.get("servidor_da_lista")
        if dono is None:  # lista iniciada neste servidor (ou antes de informar o MASP)
            ds["servidor_da_lista"] = atual
            return
        if dono == atual:
            return

        st.warning(
            f"⚠️ A lista de cálculos foi montada para outro servidor (MASP {FormatadorCampos.masp(dono[0])}, "
            f"admissão {dono[1]}). Se for mantida, os lançamentos sairão no PDF do servidor atual e "
            "continuarão pré-preenchendo os campos das verbas."
        )
        col_limpar, col_manter = st.columns(2)
        if col_limpar.button("Limpar lista", key="aviso_limpar_lista", type="primary", use_container_width=True):
            self._substituir_historico([])
        if col_manter.button("Manter lista", key="aviso_manter_lista", use_container_width=True):
            ds["servidor_da_lista"] = atual
            st.rerun()

    def _substituir_historico(self, novo: list):
        """Troca a lista após uma remoção e descarta o que dependia dos lançamentos removidos.

        Só age sobre os campos cujo valor de origem mudou: esquece o valor guardado e, se a verba
        aberta usa algum deles, recria os campos (nonce) e tira da tela o resultado já calculado.
        """
        antigo = st.session_state["historico"]
        alterados = [c for c in CAMPOS_DO_HISTORICO if _valor_do_historico(c, antigo) != _valor_do_historico(c, novo)]
        for campo in alterados:
            st.session_state["valores_digitados"].pop(campo, None)

        calculadora = REGISTRO_CALCULADORAS.get(st.session_state["ultima_verba_selecionada"])
        if calculadora and any(c in calculadora.campos_necessarios for c in alterados):
            st.session_state["verba_nonce"] = st.session_state.get("verba_nonce", 0) + 1
            st.session_state["ultimo_resultado"] = None

        st.session_state["historico"] = novo
        st.session_state["historico_nonce"] += 1
        st.rerun()

    def _render_historico(self):
        # Carrega os dados do histórico com os dados do session_state["historico"]
        # Vazio se não houver dados salvos no banco, ou pré-preenchido se houver dados
        historico = st.session_state.get("historico")

        if not historico:
            return

        st.divider()
        st.markdown("### Lista de cálculos realizados")

        # Monta o dataframe c/ os itens
        dados = []
        for item in historico:
            dados.append({
                "Verba": item.get("nome_verba"),
                "Código": item.get("codigo"),
                "Tipo": item.get("tipo"),
                "Competência": item.get("competencia"),
                "Observação": item.get("observacao"), 
                "Valor (R$)": FormatadorCampos.brl(item["valor"]),
            })

        # Seleção de linhas: as posições marcadas coincidem com as posições em `historico`
        # (a tabela é montada na mesma ordem da lista)
        evento = st.dataframe(
            dados, width="stretch", hide_index=True,
            on_select="rerun", selection_mode="multi-row",
            key=f"tabela_historico_{st.session_state['historico_nonce']}",
        )
        linhas_selecionadas = [i for i in evento.selection.rows if i < len(historico)]

        # Exibe totais separados
        vantagens = sum(item["valor"] for item in historico if item.get("tipo") == "Vantagem")
        descontos = sum(item["valor"] for item in historico if item.get("tipo") == "Desconto")
        liquido = vantagens - descontos

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Vantagens", FormatadorCampos.brl(vantagens))
        col2.metric("Total Descontos", FormatadorCampos.brl(descontos))
        col3.metric("Líquido", FormatadorCampos.brl(liquido))

        # Botões de ação sobre a lista (remover selecionadas / remover último / limpar / gerar PDF)
        # Duas colunas por linha, para o texto dos botões caber
        col_btn0, col_btn1 = st.columns(2)
        col_btn2, col_btn3 = st.columns(2)
        with col_btn0:
            rotulo_remover = "🗑️ Remover selecionadas"
            if linhas_selecionadas:
                rotulo_remover += f" ({len(linhas_selecionadas)})"
            if st.button(rotulo_remover, type="secondary", use_container_width=True, disabled=not linhas_selecionadas):
                self._substituir_historico(
                    [item for i, item in enumerate(historico) if i not in linhas_selecionadas]
                )
        with col_btn1:
            if st.button("🗑️ Remover último", type="secondary", use_container_width=True):
                self._substituir_historico(historico[:-1])
        with col_btn2:
            if st.button("🗑️ Limpar lista", type="secondary", use_container_width=True):
                self._substituir_historico([])
        with col_btn3:
            ds = st.session_state.get("dados_servidor", {})
            masp = FormatadorCampos.masp(ds.get("masp")) or "servidor"
            nome_arquivo = f"verbas_{masp}_{date.today().strftime('%d%m%Y')}.pdf"
            st.download_button(
                "📄 Gerar PDF",
                data=GeradorPDF(historico, ds).gerar(),
                file_name=nome_arquivo,
                mime="application/pdf",
                type="primary",
                use_container_width=True,
            )