# Contexto do Projeto — Calculadora de Verbas FHEMIG

> **Propósito:** Refatoração do `app.py` (monolítico) para arquitetura modular com pacotes e OOP.
> **Stack:** Python + Streamlit + ReportLab (PDF) + Pandas
> **Entrypoint atual:** `app.py` (renomeado de `main.py` no commit `f4bf15f`, para viabilizar deploy de múltiplos apps no mesmo repo no Streamlit Cloud — ver pendência 4.13). A pasta `old/` (arquivo legado monolítico) não existe mais no repositório.


> **▶ Retomar daqui (17/12/2026):** versão entregue com as correções da seção 31 (executável gerado, e-mail em `gestao/e-mail gestores 17-12.md`). Próximo trabalho: **campos Referência e Vigência**, assim que a área enviar a lista de verbas (`BACKLOG.md`, item 6). Ver seção 32.

---

## 1. Arquitetura do Projeto

```
calculadora-verbas-fhemig/
├── app.py                     # Entrypoint da versão modular (renomeado de main.py — ver 4.13)
├── contexto.md                # Este arquivo (inclui dúvidas em aberto — seção 6; `dúvidas.md` foi descontinuado em 25/09, tudo centralizado aqui)
├── requirements.txt           # streamlit, reportlab, pandas, openpyxl, pyinstaller
│
├── assets/                    # Identidade visual
│   ├── icone.png               # Favicon (page_icon em app.py)
│   ├── LogoFhemig.png           # Logo institucional no cabeçalho (ui/cabecalho.py)
│   └── cabecalho_pdf.png       # Logo usado no PDF exportado (utils/exportador_pdf.py)
│
├── calculadoras/              # Pacote de classes de cálculo (OOP)
│   ├── __init__.py            # Exporta classes + factory
│   ├── base.py                # Classe abstrata CalculadoraVerba + ResultadoCalculo
│   ├── factory.py             # REGISTRO_CALCULADORAS (conecta UI às classes)
│   ├── hora_extra.py          # ✅ Implementada
│   ├── adicional_noturno.py   # ✅ Implementada
│   ├── gratificacao_final_semana.py  # ✅ Implementada
│   ├── grs_dias.py            # ✅ Implementada
│   ├── inss_mensal.py         # ✅ Implementada
│   ├── decimo_terceiro.py     # ✅ Implementada
│   ├── giefs_13.py            # ✅ Implementada
│   ├── piso_enfermagem_13.py  # ✅ Implementada
│   ├── giefs_dias.py          # ✅ Implementada
│   ├── giefs_meses.py         # ✅ Implementada
│   ├── giefs_terco_ferias.py  # ✅ Implementada (renomeado de giefs_ferias.py)
│   ├── inss_decimo_terceiro.py# ✅ Implementada
│   ├── grs_meses.py           # ✅ Implementada
│   ├── grs_13.py              # ✅ Implementada (nova)
│   ├── grs_desconto_horas.py  # ✅ Implementada
│   ├── ferias_terco.py        # ✅ Implementada (renomeado de terco_ferias.py)
│   ├── ferias_indenizadas.py  # ✅ Implementada
│   ├── faltas_horas.py        # ✅ Implementada
│   ├── faltas_dias.py         # ✅ Implementada
│   ├── ajuda_custo.py         # ✅ Implementada
│   ├── ajuda_custo_desconto.py# ✅ Implementada
│   ├── aumento_salarial.py    # ✅ Implementada
│   ├── ipsemg.py              # ✅ Implementada
│   ├── licenca_maternidade.py # ✅ Implementada (17/08)
│   └── ...                    # + abono_emergencia_*, vencimento_basico_*, piso_enfermagem_*, plantao_medico_complementar, auxilio_transporte, custeio_alimentacao, ipsemg_13, ipsemg_filho (lista completa: `ls calculadoras/`; 36 módulos)
│
├── data/                      # Dados externos
│   ├── __init__.py
│   ├── armazenamento_local.py # SQLite local: esquema, conexão e caminho do banco
│   ├── provedor_analises.py   # ProvedorAnalises: salva/restaura a análise ativa
│   ├── provedor_dados.py      # ProvedorDadosFhemig (cache + acesso JSON)
│   ├── provedor_servidores.py # ProvedorServidoresLocal (SQLite): importação CSV/XLSX + mescla de CH + busca por MASP+Admissão — ver seções 25 e 29
│   └── tabelas.json           # Cargos, INSS, verbas, GRS, reajustes
│
├── ui/                        # Componentes de interface Streamlit
│   ├── __init__.py
│   ├── base_servidores.py     # Painel de importação da base de servidores
│   ├── cabecalho.py           # Cabeçalho institucional
│   ├── config.py              # CONFIG_CAMPOS (labels dos campos dinâmicos)
│   ├── form_servidor.py       # Formulário de dados do servidor
│   └── selecao_verba.py       # Seleção + cálculo + histórico
│
└── utils/                     # Utilitários
    ├── __init__.py
    ├── formatador_campos.py   # FormatadorCampos (brl, masp, arredondar)
    ├── ui_callbacks.py        # on_change_masp, on_change_moeda
    └── exportador_pdf.py      # ✅ GeradorPDF — PDF do histórico (layout FHEMIG)
```

---

## 2. O que já foi implementado (versão modular)

### 2.1 Calculadoras (36 módulos, 41 classes, 71 verbas registradas — atualizado em 14/10)

> A tabela abaixo é o **conjunto original de 24 verbas** (histórico). Desde então foram adicionados as variantes **(Atraso)/(Reposição)** — mesma calculadora, tipo/código em `tabelas.json` —, Vencimento Básico, Abono de Emergência, Piso Enfermagem (dias/meses/desconto), PMC, Auxílio Transporte, Custeio Alimentação, IPSEMG 13º/dependentes/filhos, Perda Sexto Oitavo e outras. A fonte de verdade é `calculadoras/factory.py` (`REGISTRO_CALCULADORAS`, 71 entradas) e `data/tabelas.json` → `verbas` (71 itens, código + tipo).

| Verba | Arquivo | Status |
|---|---|---|
| Hora Extra | `calculadoras/hora_extra.py` | ✅ |
| Adicional Noturno | `calculadoras/adicional_noturno.py` | ✅ |
| Gratificação de Final de Semana | `calculadoras/gratificacao_final_semana.py` | ✅ |
| GRS — Dias | `calculadoras/grs_dias.py` | ✅ |
| 13º Salário | `calculadoras/decimo_terceiro.py` | ✅ |
| GIEFS — 13º Salário | `calculadoras/giefs_13.py` | ✅ |
| Piso Enfermagem — 13º Salário | `calculadoras/piso_enfermagem_13.py` | ✅ |
| INSS Mensal (tabela progressiva) | `calculadoras/inss_mensal.py` | ✅ |
| INSS sobre 13º Salário | `calculadoras/inss_decimo_terceiro.py` | ✅ |
| GIEFS — Dias | `calculadoras/giefs_dias.py` | ✅ |
| GIEFS — Meses | `calculadoras/giefs_meses.py` | ✅ |
| GIEFS — 1/3 de Férias | `calculadoras/giefs_terco_ferias.py` | ✅ |
| GRS — Meses | `calculadoras/grs_meses.py` | ✅ |
| GRS — 13º Salário | `calculadoras/grs_13.py` | ✅ |
| GRS — Desconto de Horas | `calculadoras/grs_desconto_horas.py` | ✅ |
| 1/3 de Férias | `calculadoras/ferias_terco.py` | ✅ |
| Férias Indenizadas | `calculadoras/ferias_indenizadas.py` | ✅ |
| Faltas — Horas | `calculadoras/faltas_horas.py` | ✅ |
| Faltas — Dias | `calculadoras/faltas_dias.py` | ✅ |
| Ajuda de Custo Mensal | `calculadoras/ajuda_custo.py` | ✅ |
| Desconto de Ajuda de Custo | `calculadoras/ajuda_custo_desconto.py` | ✅ |
| Aumento Salarial | `calculadoras/aumento_salarial.py` | ✅ |
| Desconto de IPSEMG (3,2%) | `calculadoras/ipsemg.py` | ✅ |
| Licença Maternidade | `calculadoras/licenca_maternidade.py` | ✅ |

### 2.2 Interface

- **Cabeçalho** com identidade visual FHEMIG/DIGEPE/CCPT
- **Formulário do servidor** com:
  - Nome, MASP, Admissão, Datas
  - Cargo (Classe/Nível/Grau) com busca automática no JSON
  - CH Semanal (select: 20/30/40/44, default 40) → CH Mensal calculada (÷5×30)
  - Vencimento básico preenchido automaticamente se cargo encontrado
- **Seleção de verba** com:
  - Selectbox carregado do JSON
  - Campos gerados dinamicamente via `CONFIG_CAMPOS`
  - Valores default vindos do formulário do servidor ou do histórico
  - CH Mensal como selectbox [120, 180, 240, 264] com default do formulário
  - GRS com opções dinâmicas (3 opções para verbas remuneratórias, 2 para GRS Dias)
- **Resultado** com memória de cálculo em expander
- **Competência** (mês/ano; apenas **ano** para todas as verbas de 13º: 13º Salário, GIEFS 13º, Piso 13º, GRS 13º e INSS sobre 13º)
- **Observação** (opcional, até 200 caracteres)
- **Histórico** em dataframe com totais (vantagens, descontos, líquido)
- Botões: "Remover último", "Limpar lista", "📄 Gerar PDF"

### 2.3 Dados

- `data/tabelas.json` com:
  - `tabela_cargos`: 4 registros (PENF, TOS, AGAS)
  - `tabela_inss`: 2024, 2025, 2026
  - `verbas`: 71 metadados (código + tipo; atualizado em 14/10 — eram 23 na versão original)
  - `tabela_grs`: `nao_faz_jus: 0.0`, `risco_medio: 160.20`, `risco_alto: 320.40`
  - `tabela_reajustes`: `2024: 0.0462`, `2026: 0.0540`

### 2.4 Decisões de implementação recentes

- **GRS**: Parser **centralizado** em `ProvedorDadosFhemig.obter_valor_grs(grs_risco)` — recebe a string da UI e mapeia para a chave do JSON (`risco_medio`, `risco_alto`, `nao_faz_jus`). Eliminou os `_parser_nivel_grs` locais e parsers inline. UI dinâmica: verbas GRS (Dias, Meses, 13º, Desconto de Horas) exibem apenas "Risco Médio" e "Risco Alto"; demais verbas exibem as 3 opções.
- **CH Mensal**: Mudou de `number_input` para `selectbox` com opções [120, 180, 240, 264]. Default vem do formulário do servidor (CH Semanal ÷ 5 × 30). Se valor default não estiver nas opções, fallback para índice 2 (240).
- **CH Semanal**: Selectbox sem opção "Selecione", default = 40 (index 2).
- **Aumento Salarial**: Multi-alíquotas via `tabela_reajustes` no JSON. Usa o campo único `ano_referencia` (selectbox 2024/2026, sem 2025 por não haver reajuste nesse ano). No histórico, o nome vira "Aumento Salarial (2024)" / "Aumento Salarial (2026)" para diferenciar.
- **Campo unificado `ano_referencia`**: os antigos campos `ano_referencia` e `ano_reajuste` foram unificados em um só (`ano_referencia`). As chaves em `tabelas.json` continuam **string** (JSON não tem chave numérica); os provedores convertem na borda com `str(ano)` (`obter_tabela_inss` e `obter_aliquota_reajuste`). Opções por verba: Aumento Salarial → [2024, 2026]; demais → [2024, 2025, 2026].
- **Faltas — Dias e Faltas — Horas**: Fórmulas revisadas para incluir **Piso Enfermagem** na base. Faltas — Dias divide por 30; Faltas — Horas divide pela carga horária.
- **GRS — 13º Salário**: Nova verba (código 3171, Vantagem). Fórmula `Valor GRS ÷ 12 × Nº de Meses`. Usa `grs_risco` (selectbox) + `numero_meses`. Competência exibe apenas **ano** (como 13º Salário).
- **Parser GRS migrado**: `grs_desconto_horas.py`, `ferias_indenizadas.py` e `ferias_terco.py` tiveram o `_parser_nivel_grs` local removido, passando a chamar `ProvedorDadosFhemig.obter_valor_grs(grs_risco)` diretamente. Isso corrigiu um bug onde o valor da GRS sempre resultava em 0.0.
- **GRS — Desconto de Horas**: Campo `horas_realizadas` → `faltas_horas` (semântica correta para desconto por faltas). `descricao_formula` atualizada.
- **Férias Indenizadas**: **GIEFS removida** da regra de cálculo (confirmado que não entra). Fórmula agora `(Venc + Ab. Emergência + GRS + Ad. Noturno) ÷ 30 × Dias`.
- **Campo `valor_base` → `valor_giefs`**: Renomeado em `giefs_dias.py` e `giefs_meses.py` para clareza. **Removida a busca no histórico** — o valor da GIEFS é informado manualmente pelo usuário (default 0.0).
- **Campo `valor_base_desconto` → `valor_ajuda_custo`**: Renomeado no Desconto de Ajuda de Custo. **Adicionado pré-preenchimento** do histórico (última "Ajuda de Custo Mensal").
- **Arquivo `terco_ferias.py` → `ferias_terco.py`**: Renomeado (classe `CalculadoraTercoFerias` mantida).
- **GIEFS — Meses**: Simplificada para **campo único de valor** — fórmula `Valor GIEFS ÷ 6 × Parcelas` → `Valor total da GIEFS para o período`. O campo órfão `numero_parcelas` foi removido de `ui/config.py` e `ui/selecao_verba.py`.
- **Correção de renderização GIEFS — Meses**: Renomeada a verba `"GIEFS — Meses (parcelas)"` → `"GIEFS — Meses"` no `data/tabelas.json`, alinhando com o registro do `factory.py` (resolvia o bug de verba não renderizada).
- **Arquivo `giefs_ferias.py` → `giefs_terco_ferias.py`**: Renomeado, classe `CalculadoraGIEFSFerias` → `CalculadoraGIEFSTercoFerias` (arquivo + `factory.py` + `__init__.py`).
- **Revisão verbas de 13º**: Usuário revisou 13º Salário, GIEFS 13º, Piso 13º e GRS 13º — **validadas** (fórmulas corretas conforme área).
- **Competência das verbas de 13º**: todas as verbas de 13º (13º Salário, GIEFS 13º, Piso 13º, GRS 13º e INSS sobre 13º) usam competência **somente por ano** em `_render_competencia`.
- **Refactor render/defaults**: a decisão de `opcoes` e valor/índice default de `ano_referencia` e `grs_risco` foi movida para o bloco de defaults; o bloco de render passou a só renderizar (padrão do `carga_horaria_mensal`).
- **Persistência de campos "genéricos" (17/08)**: no `else` final do bloco de defaults (`horas_realizadas`, `abono_emergencia`, `valor_giefs`, `valor_piso`, etc.), o fallback de `persistidos.get(campo, ...)` passou a checar `CONFIG_CAMPOS[campo]["tipo"]`: se for `"moeda"`, o default é `0.0` (float); senão, `0` (int) — como já era.
- **Cabeçalho volta a "irradiar" para vencimento/CH/valor_base_aumento (17/08)**: `persistidos[campo] = valores[campo]` passou a gravar **todos** os campos (removida a exclusão anterior de `vencimento_basico`, `carga_horaria_mensal`, `valor_base_aumento`). Para não deixar esses 3 campos "grudados" no primeiro valor digitado e ignorando trocas de servidor no cabeçalho, foi adicionado `st.session_state["ultima_referencia_cabecalho"]`: ao detectar mudança em `(vencimento_basico, ch_mensal)` do `dados_servidor`, `_render_calculadora` limpa esses 3 campos de `persistidos` e incrementa `verba_nonce` (força o Streamlit a recriar a `key` dos widgets). Resultado: o cabeçalho sempre prevalece quando muda, mas o usuário pode editar livremente os 3 campos até a próxima troca de servidor.
- **Correção de 2 bugs de comparação em `ui/selecao_verba.py` (17/08)**:
  - `elif campo == ("dias_trabalhados", "dias_ferias_indenizadas", "faltas_dias"):` (string comparada com tupla, sempre `False`) → corrigido para `campo in (...)`. Antes do fix, esses 3 campos caíam no `else` genérico sem `min_value=1, max_value=30`, permitindo valores inválidos (0, negativos, >30).
  - `desabilitado = campo in ("ad_desempenho")` (sem vírgula = string, testava substring) → corrigido para `campo in ("ad_desempenho",)` (tupla de fato).
- **Licença Maternidade (17/08)**: nova verba implementada — ver seção 3.16.

---

## 3. Novas calculadoras implementadas

### 3.1 ✅ INSS sobre 13º Salário

**Arquivo:** `calculadoras/inss_decimo_terceiro.py` — classe `CalculadoraINSSDecimoTerceiro`

**Fórmula:** `INSS s/ 13º = (13º + GIEFS 13º) × Alíquota − Dedução (tabela progressiva)`

**Campos:** `valor_13_salario` (moeda, busca no histórico), `giefs_13_salario` (moeda, busca no histórico), `ano_referencia` (selectbox 2024-2026)

**Detalhes:**
- Reaproveita `ProvedorDadosFhemig.obter_tabela_inss(ano)` — mesma tabela progressiva do INSS Mensal
- Base é a **soma** do 13º Salário com a GIEFS do 13º
- Registrada como `"INSS sobre 13º Salário"` (código 7708, Desconto)

### 3.2 ✅ GIEFS — Dias

**Arquivo:** `calculadoras/giefs_dias.py` — classe `CalculadoraGIEFSDias`

**Fórmula:** `Valor GIEFS ÷ 30 × Dias`

**Campos:** `valor_giefs` (moeda, default 0.0 — informado manualmente), `dias_trabalhados` (reaproveitado, 1-30)

**Detalhes:**
- Registrada como `"GIEFS — Dias"` (código 2417, Vantagem)

### 3.3 ✅ GIEFS — Meses

**Arquivo:** `calculadoras/giefs_meses.py` — classe `CalculadoraGIEFSMeses`

**Fórmula:** `Valor GIEFS ÷ 6 × Parcelas`

**Campos:** `valor_giefs` (moeda, default 0.0 — informado manualmente), `numero_parcelas` (novo, 1-12)

**Detalhes:**
- Registrada como `"GIEFS — Meses"` (código 2417, Vantagem)

### 3.4 ✅ GIEFS — 1/3 de Férias

**Arquivo:** `calculadoras/giefs_terco_ferias.py` — classe `CalculadoraGIEFSTercoFerias`

**Fórmula:** `Valor GIEFS ÷ 3`

**Campos:** `valor_giefs` (moeda, default 0.0)

**Detalhes:**
- Registrada como `"GIEFS — 1/3 de Férias"` (código 3242, Vantagem)

### 3.5 ✅ GRS — Meses

**Arquivo:** `calculadoras/grs_meses.py` — classe `CalculadoraGRSMeses`

**Fórmula:** `GRS × Meses`

**Campos:** `grs_risco` (select), `numero_meses` (1-12)

**Detalhes:**
- Reaproveita `ProvedorDadosFhemig.obter_valor_grs()`
- Registrada como `"GRS — Meses"` (código 2420, Vantagem)

### 3.6 ✅ GRS — Desconto de Horas

**Arquivo:** `calculadoras/grs_desconto_horas.py` — classe `CalculadoraGRSDescontoHoras`

**Fórmula:** `GRS ÷ CH × Horas de Falta`

**Campos:** `grs_risco` (select), `carga_horaria_mensal` (selectbox 120-264), `faltas_horas` (inteiro)

**Detalhes:**
- Reaproveita `ProvedorDadosFhemig.obter_valor_grs()`
- Possui proteção contra divisão por zero (CH = 0 → fallback 1)
- Campo `faltas_horas` (semântica correta para desconto por faltas)
- Registrada como `"GRS — Desconto de Horas"` (código 7820, Desconto)

### 3.7 ✅ 1/3 de Férias

**Arquivo:** `calculadoras/ferias_terco.py` — classe `CalculadoraTercoFerias`

**Fórmula:** `(Venc + Ad.Desemp + Ab.Emerg + Ad.Noturno + GRS) ÷ 3`

**Campos:** `vencimento_basico` (do cabeçalho), `ad_desempenho` (default 0), `abono_emergencia` (default 0), `adicional_noturno` (busca no histórico), `grs_risco` (select)

**Detalhes:**
- Reaproveita `ProvedorDadosFhemig.obter_valor_grs()`
- Registrada como `"1/3 de Férias"` (código 2431, Vantagem)

### 3.8 ✅ Férias Indenizadas

**Arquivo:** `calculadoras/ferias_indenizadas.py` — classe `CalculadoraFeriasIndenizadas`

**Fórmula:** `(Venc. Básico + Ab. Emergência + GRS + Ad. Noturno) ÷ 30 × Nº de Dias`

**Campos:** `vencimento_basico` (do cabeçalho), `abono_emergencia` (moeda), `grs_risco` (select), `adicional_noturno` (busca no histórico), `dias_ferias_indenizadas` (1-30, default 30)

**Detalhes:**
- Reaproveita `ProvedorDadosFhemig.obter_valor_grs()`
- **GIEFS NÃO entra** na regra de cálculo (confirmado)
- Registrada como `"Férias Indenizadas"` (código 2432, Vantagem)

### 3.9 ✅ Faltas — Horas

**Arquivo:** `calculadoras/faltas_horas.py` — classe `CalculadoraFaltasHoras`

**Fórmula:** `(Venc + Ad. Desempenho + Ab. Emergência + GRS + Piso Enf.) ÷ CH × Horas de Falta`

**Campos:** `vencimento_basico` (do cabeçalho), `ad_desempenho` (moeda), `abono_emergencia` (moeda), `grs_risco` (select), `valor_piso` (moeda), `carga_horaria_mensal` (selectbox 120-264), `faltas_horas` (inteiro)

**Detalhes:**
- Reaproveita `ProvedorDadosFhemig.obter_valor_grs()`
- Inclui **Piso Enfermagem** na base (default 0.0, editável)
- Registrada como `"Faltas — Horas"` (código 7810, Desconto)

### 3.10 ✅ Faltas — Dias

**Arquivo:** `calculadoras/faltas_dias.py` — classe `CalculadoraFaltasDias`

**Fórmula:** `(Venc + Ad. Desempenho + Ab. Emergência + GRS + Piso Enf.) ÷ 30 × Dias de Falta`

**Campos:** `vencimento_basico` (do cabeçalho), `ad_desempenho` (moeda), `abono_emergencia` (moeda), `grs_risco` (select), `valor_piso` (moeda), `faltas_dias` (1-30)

**Detalhes:**
- Reaproveita `ProvedorDadosFhemig.obter_valor_grs()`
- Inclui **Piso Enfermagem** na base (default 0.0, editável)
- Divisor é **30** (dias)
- Registrada como `"Faltas — Dias"` (código 7811, Desconto)

### 3.11 ✅ Ajuda de Custo Mensal

**Arquivo:** `calculadoras/ajuda_custo.py` — classe `CalculadoraAjudaCusto`

**Fórmula:** `Valor Diário × Dias Trabalhados`

**Campos:** `ajuda_custo_diario` (moeda, 0-75), `dias_trabalhados` (1-30)

**Detalhes:**
- Registrada como `"Ajuda de Custo Mensal"` (código 2070, Vantagem)

### 3.12 ✅ Desconto de Ajuda de Custo

**Arquivo:** `calculadoras/ajuda_custo_desconto.py` — classe `CalculadoraDescontoAjudaCusto`

**Fórmula:** `Valor da Ajuda de Custo × 4%`

**Campos:** `valor_ajuda_custo` (moeda, busca no histórico — última "Ajuda de Custo Mensal")

**Detalhes:**
- Registrada como `"Desconto de Ajuda de Custo"` (código 9018, Desconto)
- Campo `valor_ajuda_custo` pré-preenchido com a última "Ajuda de Custo Mensal" do histórico

### 3.13 ✅ Aumento Salarial (multi-alíquotas)

**Arquivo:** `calculadoras/aumento_salarial.py` — classe `CalculadoraAumentoSalarial`

**Fórmula:** `Venc. Básico × alíquota do reajuste`

**Campos:** `ano_referencia` (selectbox 2024/2026), `vencimento_basico` (do cabeçalho)

**Detalhes:**
- Alíquotas vêm de `tabela_reajustes` no JSON (2024: 4,62%, 2026: 5,4%)
- No histórico, o nome vira "Aumento Salarial (2024)" / "Aumento Salarial (2026)"
- Registrada como `"Aumento Salarial"` (código ----, Vantagem)
- **Pendência:** cálculo combinado "2024 + 2026" (composto) aguardando confirmação da área

### 3.14 ✅ GRS — 13º Salário

**Arquivo:** `calculadoras/grs_13.py` — classe `CalculadoraGRS13`

**Fórmula:** `Valor GRS ÷ 12 × Nº de Meses` (confirmado: 151,99 ÷ 12 × 6 = 75,99)

**Campos:** `grs_risco` (selectbox, 2 opções — sem "Não faz jus"), `numero_meses` (1-12)

**Detalhes:**
- Usa `ProvedorDadosFhemig.obter_valor_grs(grs_risco)` (parser centralizado)
- Registrada como `"GRS — 13º Salário"` (código 3171, Vantagem) em `data/tabelas.json`
- Registrada no `factory.py` como `"GRS — 13º Salário"`
- **Competência** exibe apenas **ano** (não mês/ano) — tratada em `_render_competencia` junto com "13º Salário"
- Incluída na condição que exibe apenas 2 opções no selectbox GRS (Risco Médio e Risco Alto)

### 3.15 ✅ Desconto de IPSEMG (3,2%)

**Arquivo:** `calculadoras/ipsemg.py` — classe `CalculadoraIPSEMG`

**Fórmula:** `(Venc. Básico + Grat. Fim Semana + Ab. Emergência + GIEFS + Ad. Noturno + GRS + Ad. Desempenho + 13º) × 3,2%`

**Campos:** `vencimento_basico` (cabeçalho), `grat_final_semana` (histórico), `abono_emergencia` (default 0), `valor_giefs` (manual), `adicional_noturno` (histórico), `grs_risco` (select), `ad_desempenho` (default 0), `valor_13_salario` (histórico)

**Detalhes:**
- Base montada pela soma dos componentes; aplica alíquota fixa de 3,2%
- **GIEFS e GRS** ficam com tratamento padrão (manual/select), **sem pré-preenchimento**; os demais campos vêm pré-preenchidos de cabeçalho/histórico
- Registrada como `"Desconto de IPSEMG (3,2%)"` (código 7700, Desconto)
- Exemplo confirmado: 20,55 × 0,032 = 0,66

### 3.16 ✅ Licença Maternidade (17/08)

**Arquivo:** `calculadoras/licenca_maternidade.py` — classe `CalculadoraLicencaMaternidade`

**Fórmula:** `Venc. Básico + Valor GIEFS + Ab. Emergência + GRS` (confirmado: 4232,07 + 371,91 + 180,00 + 0,00 = 4783,98)

**Campos:** `vencimento_basico` (cabeçalho), `valor_giefs` (manual), `abono_emergencia` (manual), `grs_risco` (select, 3 opções)

**Detalhes:**
- Verba identificada na planilha da área e implementada nesta sessão (antes ausente do app)
- Reaproveita `ProvedorDadosFhemig.obter_valor_grs()`
- Nenhum campo novo em `CONFIG_CAMPOS` — os 4 campos usados já existiam
- Registrada como `"Licença Maternidade"` (código 1200, Vantagem) em `data/tabelas.json`, `factory.py` e `__init__.py`
- Competência segue o padrão mês/ano (não é verba de 13º)

---

## 4. Pendências (a fazer)

### 4.1 ✅ Desconto de IPSEMG (3,2%) — implementado

| Verba | Código | Tipo | Fórmula | Arquivo |
|---|---|---|---|---|
| Desconto de IPSEMG (3,2%) | 7700 | Desconto | (base de incidência) × 3,2% | `calculadoras/ipsemg.py` |

### 4.2 ✅ Exportação PDF — implementada (14/08)

- `utils/exportador_pdf.py` com a classe **`GeradorPDF`** (layout do `PDFGenerator` de outra aplicação).
- Estrutura: `BaseDocTemplate` + templates de página (1ª com logo, demais sem), cor `#108da5`, seções "Dados do Servidor", "Verbas Calculadas" (com totais), "Memória de Cálculo", "Observações" e rodapé.
- Integrado à UI: botão **"📄 Gerar PDF"** em `_render_historico` (via `st.download_button`).
- Logo institucional: `assets/cabecalho_pdf.png` (desenhado só se o arquivo existir).
- Detalhes no plano de sessão (seção 12.2).

### 4.3 ✅ Resolvido (18/08) — Remover duplicação de dados

- `app.py` (que tinha `TABELA_CARGOS`, `TABELA_INSS`, `VERBAS_META` duplicados) foi **removido da raiz**, arquivado em `old/app_old.py`.
- Versão modular usa exclusivamente `data/tabelas.json` — sem duplicidade restante.
- `main.py` agora é o único entrypoint da aplicação.

### 4.4 ✅ Concluído — Migração dos parsers GRS

Todos os `_parser_nivel_grs` locais foram eliminados; todas as calculadoras usam `ProvedorDadosFhemig.obter_valor_grs(grs_risco)` diretamente (ver 10.2). Confirmado por busca: **nenhuma ocorrência restante**.

### 4.5 ✅ Resolvido — renomeação Desconto de Ajuda de Custo

- Arquivo `ajuda_custo_desconto.py` em uso (`calculadora_modelo.py` não existe mais)
- Renomeações e ajustes já registrados nos commits anteriores

### 4.6 🟡 Pendente — expandir base do INSS sobre 13º Salário

- Hoje (`calculadoras/inss_decimo_terceiro.py`) a base é só `valor_13_salario + giefs_13_salario`.
- Pelo mesmo raciocínio aplicado ao INSS Mensal nesta sessão (ver seção 14): **Piso Enfermagem — 13º Salário** e **GRS — 13º Salário** também deveriam entrar na base.
- Ao implementar, avaliar se vale a mesma abordagem residual (soma automática das 4 verbas de 13º do histórico, com um campo tipo `valor_outras_vantagens_13`) em vez de campos individuais — replicando o padrão criado em 14.

### 4.7 🟡 Parcialmente resolvido (19/08) — substituir códigos das verbas pelos códigos corretos

- Vários registros em `data/tabelas.json` têm código placeholder ou a confirmar (ex.: "Aumento Salarial" com código `----`; GIEFS 13º e GRS 13º compartilhando o mesmo código `3171`, provavelmente por engano/placeholder).
- Levantar com a área a tabela oficial de códigos de cada verba e atualizar `data/tabelas.json` (campo `codigo` de cada entrada em `verbas`).

**Aplicado em 19/08**, a partir do documento "Levantamento de Dados — Cálculo de Rescisão" (RH/CCPT), que traz os códigos oficiais de rubrica separados por **Contrato** vs **Efetivo**. Como a calculadora é só para **contratados**, foi usada sempre a variante Contrato. Confirmado pelo usuário que os códigos de 3 dígitos do documento são os corretos (não truncados) — **já atualizado em `data/tabelas.json`**:

| Verba (`tabelas.json`) | Código anterior | Código atual (Contrato) |
|---|---|---|
| Gratificação de Final de Semana | `2416` | ✅ `416` |
| Adicional Noturno | `2411` | ✅ `773` |
| 13º Salário | `2491` | ✅ `491` |
| GIEFS — Dias | `2417` | ✅ `417` |
| GIEFS — Meses | `2417` | ✅ `417` |
| GIEFS — 13º Salário | `3171` | ✅ `417` |
| GRS — Dias | `2420` | ✅ `774` |
| GRS — Meses | `2420` | ✅ `774` |
| GRS — 13º Salário | `3171` (bug — copiado do GIEFS) | ✅ `774` |
| 1/3 de Férias | `2431` | ✅ `492` |

Observações do levantamento:
- O documento **não distingue código por periodicidade** para GIEFS e GRS — o mesmo código (`417` e `774`, respectivamente) vale pra Dias, Meses e 13º. Isso confirma que `GRS — 13º Salário` estava com código errado (herdado do GIEFS por engano).
- **Sem código encontrado no documento** para: Hora Extra, GIEFS — 1/3 de Férias, Férias Indenizadas, Faltas — Horas/Dias, GRS — Desconto de Horas, INSS Mensal, INSS sobre 13º, IPSEMG, Ajuda de Custo (Mensal/Desconto), Aumento Salarial, Licença Maternidade, Piso Enfermagem — 13º Salário. O documento só lista os códigos dos **componentes da base de cálculo**, não o código de pagamento dessas verbas — continuam pendentes de confirmação com a área.
- **Achado à parte (não tratado nesta pendência):** o documento indica que o **Adicional de Desempenho (ADE, código 537) é "SOMENTE EFETIVO"**. Como a calculadora é só para contratados, isso pode significar que o campo `ad_desempenho` (usado hoje em `ferias_terco.py`, `faltas_horas.py`, `faltas_dias.py`, `ipsemg.py`) não deveria compor essas fórmulas. Fica registrado como **nova dúvida em aberto** (ver seção 6) — decidido explicitamente **não tratar** nesta pendência, escopo restrito à troca de códigos.

### 4.8 🟡 Pendente — preenchimento automático dos dados do servidor pelo MASP

- Já registrado como melhoria na seção 13.2, item 4 — reforçado como pendência aqui.
- Hoje `ui/form_servidor.py` não faz nenhuma busca a partir do MASP digitado; usuário preenche tudo manualmente.
- Avaliar fonte de dados disponível (nova tabela em `tabelas.json`? integração externa?) antes de implementar.

### 4.9 ✅ Resolvido (19/08) — Data Fim Efetiva não aparece na tabela "Dados do Servidor" do PDF

- `utils/exportador_pdf.py` (`_adicionar_dados_servidor`): adicionada a linha `linha("Data Fim Efetiva", data_fim_efetiva)`, logo após "Data de Admissão", formatada do mesmo jeito (`%d/%m/%Y`, ou "—" se vazia).

### 4.10 ✅ Resolvido (19/08) — ampliar intervalo de anos em Data de Admissão e Data Fim Efetiva

- `ui/form_servidor.py`: os dois `st.date_input` (Data de Admissão e Data Fim Efetiva) passaram a receber `min_value=date(1950, 1, 1)` e `max_value=date.today()` explícitos.
- Antes, sem esses parâmetros, o Streamlit usava um intervalo padrão de ±10 anos a partir de hoje (já que `value` começa como `None`), limitando a seleção aos últimos ~10 anos e, de quebra, permitindo datas futuras (que não fazem sentido pra admissão/fim efetiva) — ambos os problemas corrigidos.

### 4.11 🟡 Pendente — confirmar unicidade de `masp_admissao` na extração de dados

- Ao popular a tabela `servidores` (`scripts/populate_servidores.py`) a partir de `data/dados_funcionais_calculadora_verbas.csv`, o `upsert` com `on_conflict="masp_admissao"` falhava com o erro do Postgres `ON CONFLICT DO UPDATE command cannot affect row a second time` — havia **45 valores duplicados** de `Masp/Admissão` no CSV (de 2904 linhas, só 2859 valores únicos).
- Investigação (24/08): **42 grupos** eram linhas 100% idênticas repetidas (ruído de exportação). **3 grupos** tinham o mesmo `masp_admissao`, mas divergiam só na `Carga Horária Pagamento` (ex.: 30h e 40h) — podendo indicar dois vínculos/cargos reais da mesma pessoa, e não necessariamente ruído.
- **Decisão temporária do usuário:** por ora, partir do pressuposto de que `masp/admissão` é suficiente como chave única para os dados e tratar todos os 45 casos (incluindo os 3 com carga horária diferente) como ruído — resolvidos deduplicando no script antes do upsert.
- **Fica como pendência:** checar com a área de extração de dados se `masp_admissao` é de fato garantidamente único por vínculo, ou se os 3 casos de carga horária diferente representam acúmulo de cargo real (o que exigiria incluir mais alguma coluna, ex. `carga_horaria`, na chave de conflito/unicidade).

### 4.12 🟡 Pendente — ampliar opções de Carga Horária Semanal/Mensal + pendência de confirmação

- **Achado:** ao implementar o pré-preenchimento via Supabase (ver seção 15), constatou-se que a coluna `carga_horaria` da tabela `servidores` tem 5 valores distintos na base real (2861 registros): **12h (3,7%), 24h (6,0%), 30h (14,7%), 40h (60,4%), 60h (15,2%)** — ou seja, ~25% dos servidores têm carga horária fora do `selectbox` de "Carga Horária Semanal", que só aceitava `[20, 30, 40, 44]` (20h e 44h, por sua vez, **não aparecem nenhuma vez** na base real).
- Esse valor vem da coluna `Carga Horária Pagamento` do CSV original (não necessariamente "carga horária semanal" no sentido estrito — pode representar regime de plantão de 12h, acúmulo de cargos somando 60h, etc.).
- **Bug relacionado encontrado:** quando o valor de CH não batia com as opções fixas, tanto o `selectbox` de Carga Horária Semanal (`ui/form_servidor.py`) quanto o de Carga Horária Mensal (`ui/selecao_verba.py`) caíam **silenciosamente** para um valor default (40h / 120h respectivamente) — sem qualquer aviso ao usuário, mascarando o valor real do servidor.
- **Resolvido:** opções ampliadas para incluir os 5 valores encontrados na base:
  - `ui/form_servidor.py`: `opcoes_ch_semanal = [12, 20, 24, 30, 40, 44, 60]` (linha ~81); filtro de aceitação do valor vindo do Supabase (linha ~51) ampliado de `(20, 30, 40, 44)` para `(12, 20, 24, 30, 40, 44, 60)`.
  - `ui/selecao_verba.py`: `opcoes_ch = [72, 120, 144, 180, 240, 264, 360]` (CH Mensal = CH Semanal × 6), usado tanto no cálculo do índice default quanto no `selectbox` do campo `carga_horaria_mensal`.
  - Fallback de índice em ambos os selectbox ajustado para apontar para 40h/240h (antes eram índices fixos que, por coincidência, apontavam pros valores errados após a ampliação da lista).
- **🟡 Pendência (decisão do usuário):** avaliar se **20h e 44h devem ser removidas** das opções, já que não há nenhum registro na base real com esses valores — usuário pediu para não excluir agora e primeiro **confirmar com a área de extração de dados se há (ou pode haver no futuro) servidores com 20h ou 44h semanais** que hoje simplesmente não estão nos 2861 registros já importados.
- **Impacto nas calculadoras:** nenhuma mudança de fórmula necessária — `adicional_noturno.py`, `faltas_horas.py`, `gratificacao_final_semana.py`, `grs_desconto_horas.py` e `hora_extra.py` usam `carga_horaria_mensal` apenas como divisor numérico puro (valor-hora = base ÷ CH), então os novos valores (72, 144, 360) funcionam sem alteração de lógica.
- **Achado à parte, não tratado:** `calculadoras/faltas_horas.py` é a única das 5 calculadoras que usa `carga_horaria_mensal` **sem proteção contra divisão por zero** (as outras 4 têm guarda `if carga_horaria_mensal <= 0`). Fica registrado como possível bug a corrigir em sessão futura.
- Confirmar os valores possíveis de carga horária com a taxação.

**Atualização (24/08) — solução dos selectbox substituída por campos livres:** a abordagem acima (ampliar as listas fixas) foi **superada** por uma solução mais simples, decidida na mesma sessão: em vez de listar valores possíveis de CH num `selectbox`, os campos viraram `number_input` livres.
  - `ui/form_servidor.py`: "Carga Horária Semanal" agora é `st.number_input` (`min_value=0, step=1`), sem lista de opções fixa; o pré-preenchimento via Supabase (`ds["ch_semanal"] = int(servidor_encontrado["carga_horaria"])`) passou a aceitar qualquer valor, sem filtro. Isso também corrigiu de quebra um `NameError` (variável `ch_encontrada` referenciada sem estar definida, introduzido numa edição manual entre sessões).
  - `ui/selecao_verba.py`: bloco especial de `carga_horaria_mensal` (antes um `selectbox` com `opcoes_ch`/`indice_default` próprios) foi removido; o campo agora cai naturalmente no `number_input` genérico já usado por `vencimento_basico` — o próprio comentário do código já antecipava esse caminho ("vencimento_basico, ad_desempenho, carga_horaria_mensal, horas_realizadas, etc.").
  - **Efeito:** a pendência de "20h/44h devem sair da lista?" fica **resolvida por construção** — não há mais lista fixa para incluir/excluir valores. A confirmação com a área sobre quais cargas horárias são válidas de fato continua útil como checagem de sanidade dos dados, mas não bloqueia mais a UI.
  - Testado end-to-end com servidor real de 60h/semana (MASP 15434251): CH Semanal exibe 60, CH Mensal (cabeçalho) exibe 360, e ao selecionar a verba "Hora Extra" o campo Carga Horária Mensal já vem pré-preenchido com 360.

### 4.13 🟡 Pendente — configurar secrets do Supabase no deploy do Streamlit Cloud

- O pré-preenchimento via Supabase (ver seção 15) só funciona hoje **localmente**, porque `.streamlit/secrets.toml` (com a seção `[supabase_admin]`) existe apenas na máquina de desenvolvimento — **não foi configurado no app publicado** em [share.streamlit.io](https://share.streamlit.io).
- **Antes de fazer merge/deploy dessa funcionalidade:** adicionar a seção `[supabase_admin]` (com `url` e `key`) nos "Secrets" do app no painel do Streamlit Cloud (Settings → Secrets), senão `ProvedorServidoresSupabase.buscar_servidor` vai lançar exceção em produção — hoje isso é capturado (`try/except` em `data/provedor_servidores.py`, mostra aviso e retorna `None`), mas o pré-preenchimento simplesmente não vai funcionar pra ninguém em produção até essa configuração ser feita.
- **Achado à parte:** o entrypoint do app foi renomeado de `main.py` para `app.py` num commit anterior (`f4bf15f`), aparentemente para viabilizar deploy de múltiplos apps a partir do mesmo repositório (existe também um `app_hem.py` de teste na raiz). O cabeçalho deste `contexto.md` ainda citava `main.py` como entrypoint — **corrigido nesta sessão** (ver topo do arquivo). Vale confirmar se `app_hem.py` ainda é necessário ou se pode ser removido.

### 4.14 🟡 Pendente — confirmar correção do bug de reset de campos do cabeçalho (digitação)

- Usuário relatou (24/08): ao digitar um novo MASP/Nº de Admissão para fazer uma **segunda** busca de servidor (após já ter feito uma primeira busca), o campo às vezes volta pro valor anterior e exige digitar de novo.
- **Causa provável:** `MASP` e `Nº de Admissão` não tinham `key=` explícita — mesma classe de bug já documentada e corrigida antes neste projeto para outros campos (ver seção 12.1: sem `key`, o Streamlit pode "remontar" o widget quando o `value` muda entre execuções, descartando o que o usuário digitou).
- **Corrigido:** adicionada `key="masp"` / `key="admissao"` só nesses dois campos em `ui/form_servidor.py`.
- **Regressão nº 1 (encontrada e corrigida na mesma sessão):** a primeira tentativa de correção também adicionou `key=` fixa em `Nome`, `Cargo`, `Nível`, `Grau` e `Carga Horária Semanal` — o que **quebrou o pré-preenchimento automático** desses campos (a busca no Supabase continuava funcionando e a mensagem "Servidor encontrado" aparecia, mas os campos não eram mais atualizados na tela). Causa: com `key=` explícita, o Streamlit ignora o parâmetro `value=` em toda rodada após a primeira, usando só o valor já guardado sob aquela chave — um espaço de armazenamento **diferente** de `ds["nome"]` etc. (o dicionário `dados_servidor`), então a atualização feita pela busca nunca chegava ao widget.
- **Regressão nº 2 (usuário relatou em seguida):** ao remover a `key=` desses 5 campos pra corrigir a regressão nº 1, o **mesmo bug original de digitação voltou** — mas agora nos campos Cargo/Nível/Grau/CH Semanal (que o usuário também edita manualmente quando o cargo não é encontrado automaticamente). Ou seja: `key=` fixa quebra o pré-preenchimento; nenhuma `key=` traz de volta o bug de digitação. As duas necessidades (aceitar sobrescrita programática da busca **e** permitir edição manual confiável) são incompatíveis com uma única `key=` estática.
- **Solução final:** padrão de **nonce**, já usado em `ui/selecao_verba.py` (`campo_key = f"{nonce}::{campo}"`) — um contador (`st.session_state["servidor_nonce"]`) que só é incrementado quando uma **busca nova encontra um servidor diferente** do último buscado (rastreado via `st.session_state["ultima_busca_servidor"]`, comparando o par `(masp, admissao)`). A `key` de cada campo (`f"{nonce}::nome"`, `f"{nonce}::cargo_classe"`, etc.) só muda quando o nonce muda:
  - Nonce parado (usuário digitando manualmente, sem nova busca): `key` estável → Streamlit confia no widget, digitação não reverte.
  - Nonce incrementado (nova busca encontrou servidor diferente): `key` muda → Streamlit trata como widget novo → aplica o `value=ds[...]` fresco vindo do Supabase, sobrescrevendo qualquer edição manual anterior (comportamento desejado, já que é outro servidor).
- **Campos com nonce:** `nome`, `cargo_classe`, `cargo_nivel`, `cargo_grau`, `ch_semanal`, `dt_admissao` e `dt_fim_efetiva` — todos os campos que são **sobrescritos pela busca E editáveis manualmente**. `masp`/`admissao` ficam com `key` fixa (nunca sobrescritos por código). `Carga Horária Mensal` não recebeu key nenhuma — é `disabled=True` (só leitura, recalculada a cada rodada), então não há risco de reverter uma digitação que nunca acontece.
- **Efeito colateral encontrado e corrigido (mesma sessão):** com `key` estável (nonce parado), o `.upper().strip()` encadeado após `c6.text_input(...)` (Cargo/Grau) e `.strip()` (Nível) passou a normalizar só a **variável Python** (`ds["cargo_classe"]`, usada na busca de cargo e no PDF exportado), sem refletir na **tela** — digitar `"penf  "` (minúsculo, espaços sobrando) continuava mostrando `"penf  "` no campo, porque o widget (chave estável) ignora `value=` depois da primeira renderização; só a variável interna ficava normalizada. Corrigido com o mesmo padrão de `on_change` já usado no projeto para `on_change_masp`/`on_change_moeda` (`utils/ui_callbacks.py`): dois callbacks novos, `on_change_maiusculo_strip` e `on_change_strip` (mais os métodos `FormatadorCampos.maiusculo_strip`/`FormatadorCampos.strip`), conectados via `on_change=..., args=(key,)` nos 3 campos de Cargo — o callback normaliza `st.session_state[key]` **antes** do rerun, então a normalização já aparece na tela na mesma interação. Testado com Playwright: digitar `"penf  "` agora exibe `"PENF"` no campo.
- **2º efeito colateral encontrado e corrigido (mesma sessão):** o Streamlit acusou o warning `"The widget with key ... was created with a default value but also had its value set via the Session State API"` para os 3 campos de Cargo — porque, ao mesmo tempo, o código passava `value=ds["cargo_classe"]` pro widget **e** o callback `on_change` escrevia direto em `st.session_state[key]`; as duas formas de definir o valor do mesmo widget são consideradas conflitantes pelo Streamlit (hoje só warning, mas pode virar erro em versão futura). **Corrigido:** removido o `value=` desses 3 campos — a "semente" inicial do valor passou a ser escrita direto em `st.session_state[f"{nonce_novo}::cargo_classe"]` (e `cargo_nivel`/`cargo_grau`) no próprio bloco de busca, **só quando o nonce é incrementado** (busca nova, não em toda rodada — importante pra não sobrescrever edição manual a cada rerun). `nome`, `dt_admissao`, `dt_fim_efetiva` e `ch_semanal` não têm `on_change`, então não disparam esse warning e continuam com `value=ds[...]` normalmente. Confirmado via log do servidor: warning não aparece mais após a correção.
- **Melhorias adicionais pedidas pelo usuário (mesma sessão):**
  1. **`.upper()`/`.strip()` redundantes removidos:** como o `on_change` já garante que `st.session_state[key]` chega normalizado *antes* do widget renderizar nesta rodada, encadear `.upper().strip()` no retorno de `c6.text_input(...)` (Cargo/Grau) e `.strip()` (Nível) virou trabalho duplicado. Removido dos 3 campos — confirmado (via consulta ao Supabase) que os dados de origem (`cod_carreira`, `grau`) já são uniformemente maiúsculos e sem espaços, então a "semente" inicial (vinda da busca) também não precisa de normalização extra.
  2. **Campos limpos quando a busca não encontra correspondência:** antes, mudar MASP/Admissão para uma combinação sem correspondência **mantinha na tela** os dados do servidor buscado anteriormente (Nome, Cargo, Nível, Grau, CH, datas) — enganoso, pois pareciam pertencer ao MASP/Admissão atual. Corrigido: a mesma lógica de nonce que já preenchia os campos numa busca nova bem-sucedida agora também **limpa** esses campos (`""`/`0`/`None`) quando uma busca nova não encontra nada — usando o mesmo gatilho (`busca_atual != ultima_busca_servidor`), então digitar parcialmente um MASP/Admissão não fica limpando os campos a cada tecla, só quando uma combinação *diferente* da última processada é de fato buscada.
  - Testado (Playwright): busca válida preenche Nome/Cargo/Nível; busca seguinte com combinação inexistente limpa os 3 campos para `''`. Fluxo completo (busca → edição manual → nova busca) e normalização continuam funcionando sem regressão; nenhum warning/erro no log do servidor.
- **Testado (Playwright, 3 passos em sequência):** 1) primeira busca preenche Cargo=PENF/Nível=2 corretamente; 2) edição manual do campo Cargo (digitação char-a-char) persiste como "TOS", sem reverter; 3) segunda busca com servidor diferente (60h, MEDRE) sobrescreve corretamente para Cargo=MEDRE/Nível=1/CH=60. Os três cenários confirmados sem erros de console.
- **Ainda não confirmado em uso real:** o sintoma original relatado pelo usuário (revert ao digitar MASP/Admissão) não foi replicável em teste automatizado (Playwright não recria com fidelidade o timing de foco/digitação humana). A correção de MASP/Admissão (`key="masp"`/`key="admissao"`, estável — não usa nonce, pois esses dois campos nunca são sobrescritos por código) segue de pé, mas pede confirmação do usuário em uso real.
- **Reimplementação (01-02/09) — guarda condicional substitui a semente dentro do bloco de busca:** o usuário reverteu `ui/form_servidor.py` pra uma versão anterior a essa pendência (pra reduzir volume de mudanças acumuladas) e reimplementou a lógica de nonce do zero, com o mesmo objetivo mas uma variação mais simples pro problema do 2º efeito colateral (linha 499 acima): em vez de escrever a semente de `cargo_classe`/`cargo_nivel`/`cargo_grau` **dentro** do bloco `if busca_atual != ultima_busca_servidor` (acoplado à lógica de busca), a semente agora é escrita **logo antes de cada widget renderizar**, protegida por `if key not in st.session_state: st.session_state[key] = ds[campo]`. Efeito prático idêntico (a guarda só dispara na primeira aparição de cada key, ou seja, exatamente quando o nonce muda), mas desacopla a semeadura da lógica de busca — não precisa calcular `nonce_novo` dentro do bloco de busca nem duplicar a atribuição lá.
  - Também corrigido nesta reimplementação: os 3 `on_change` (Cargo/Nível/Grau) precisam de `args=(key,)` explícito — sem isso o Streamlit chama o callback sem argumento e lança `TypeError` (`on_change_maiusculo_strip() missing 1 required positional argument: 'key'`) assim que o usuário edita o campo. Bug introduzido numa iteração intermediária (key adicionada antes do `args=`) e pego em revisão antes de ir pra teste.
  - Nível usa `on_change_strip` (sem forçar maiúsculas — valor costuma ser numérico/romano, ex. "2" ou "II", ver `data/provedor_servidores.py`), Cargo e Grau usam `on_change_maiusculo_strip`.
  - **Decisão registrada:** o warning do Streamlit sobre `value=` + Session State API (linha 499) foi avaliado e considerado aceitável de ignorar caso reapareça em algum campo no futuro — funcionalmente o `session_state` sempre prevalece sobre `value=` quando os dois coexistem, então não há bug real, só ruído no terminal. Se for necessário silenciar, a opção mais cirúrgica é um `logging.Filter` no logger `"streamlit"` filtrando pela mensagem específica (em vez de `[logger] level = "error"` no `.streamlit/config.toml`, que esconde todo warning do Streamlit, não só esse).
  - Comentários explicando o padrão (leitura do nonce pós-busca; guarda `if key not in session_state` nos campos com `on_change`) foram adicionados diretamente em `ui/form_servidor.py`, pra não depender só deste histórico pra entender o "porquê" do código.
  - Validação desta rodada foi só por revisão de código (sem Playwright) — segue valendo o mesmo aviso da linha 505: confirmação em uso real ainda pendente.
  - **Achado à parte, não tratado:** `ui/form_servidor.py` ainda importa `FormatadorCampos` e `on_change_masp` (linha 3) sem usar nenhum dos dois — sobra de uma versão anterior do arquivo. Cleanup trivial, não bloqueia nada.

### 4.15 🟡 Pendente — ajustes nos cálculos de verbas conforme repasses da equipe do HEM

- Aguardando detalhamento específico da equipe do HEM sobre quais fórmulas/regras precisam de ajuste. Registrado aqui só como lembrete de que revisões nas calculadoras (`calculadoras/*.py`) estão a caminho — sem escopo definido ainda.

### 4.16 🟡 Pendente — Nível: converter algarismo arábico para romano ao preencher manualmente

- Hoje a conversão só acontece num sentido: `data/provedor_servidores.py` (`NIVEL_ROMANO_PARA_ARABICO`) converte o `nivel` vindo do Supabase (romano, ex. "II") para arábico (ex. "2"), porque `data/tabelas.json` (`tabela_cargos`) usa arábico na busca de cargo.
- Quando o usuário **digita** o Nível manualmente (cargo não encontrado automaticamente), o campo aceita o algarismo arábico como está — não há conversão de volta pra romano em nenhum ponto do fluxo (tela, PDF, etc.).
- Falta avaliar: converter pra romano só na exibição (mantendo arábico internamente pra bater com `tabela_cargos`), ou se o pedido é sobre outro ponto do fluxo (ex. PDF exportado). Confirmar com o usuário o comportamento exato esperado antes de implementar.

### 4.17 ✅ Resolvido (25/09) — GRS: trocar de selectbox por preenchimento manual do valor

- Ver detalhamento completo na seção 22.4. Resumo: campo `grs_risco` (selectbox) virou `valor_grs` (campo monetário livre, com `help` mostrando os valores de referência); as 11 calculadoras afetadas (o levantamento original citava só 10, faltava `decimo_terceiro.py`) passaram a receber `valor_grs: float` direto, sem o parser `ProvedorDadosFhemig.obter_valor_grs`, que foi removido junto com a tabela `tabela_grs` (código morto).

### 4.18 🟡 Pendente — faxina periódica de sessões expiradas via `pg_cron`

- Contexto: a branch `feature/login-persistencia-historico` implementa login (tabela `usuarios`, caminho "tabela própria" — ver decisão na seção de login) e sessão persistente via cookie (tabela `sessoes`, `data/provedor_usuarios.py`: `criar_sessao`/`validar_sessao`/`encerrar_sessao`), pra manter o usuário logado após F5 (que por padrão limpa `st.session_state`).
- `encerrar_sessao` (logout) deleta a linha da sessão no banco. `validar_sessao` também deleta a linha quando encontra uma sessão **expirada sendo consultada** (limpeza "de passagem", implementada). O que falta: sessões que expiram e **nunca mais são consultadas** (usuário fechou o navegador, trocou de máquina, apagou o cookie) ficam órfãs na tabela `sessoes` para sempre — nenhuma limpeza automática cobre esse caso.
- **Solução proposta:** um job agendado no Postgres via extensão `pg_cron` (geralmente disponível no Supabase), rodando periodicamente algo como `delete from sessoes where expira_em < now()`. Preferível a agendar a limpeza dentro do próprio app Streamlit porque o Streamlit Community Cloud hiberna apps sem uso — não dá pra confiar que o processo vai estar de pé na hora agendada.
- Não implementado ainda — só a limpeza "de passagem" (dentro de `validar_sessao`) está no código até o momento.

### 4.19 ✅ Resolvido — Vencimento Básico não atualizava ao trocar Cargo/Nível/Grau/CH sem trocar MASP

- **Sintoma:** a 1ª combinação de Cargo/Nível/Grau/CH Semanal que encontrava um registro em `tabela_cargos` preenchia corretamente o campo "Vencimento Básico" (`ui/form_servidor.py`). Se o usuário depois editava manualmente esses 4 campos pra outra combinação válida (sem trocar MASP/Admissão), `cargo_encontrado` era recalculado certo internamente, mas o campo "Vencimento Básico" na tela continuava mostrando o valor da 1ª busca.
- **Causa:** o `number_input` do Vencimento Básico usava `key=f"{nonce}::vencimento_basico"`, onde `nonce` é o `servidor_nonce` — que só é incrementado numa busca **nova de MASP/Admissão**, não quando Cargo/Nível/Grau/CH mudam manualmente. Como a `key` ficava estável entre essas trocas, o Streamlit ignorava o novo `value=cargo_encontrado["vencimento_basico"]` a partir da 2ª renderização daquela `key` (mesmo bug de fundo já documentado na pendência 4.14 — "key estável ignora `value=` novo").
- **Correção aplicada:** a combinação de cargo passou a fazer parte da `key`: `key=f"{nonce}::vencimento_basico::{ds['cargo_classe']}::{ds['cargo_nivel']}::{ds['cargo_grau']}::{ds['ch_semanal']}"`, nos dois `number_input` (encontrado/não encontrado) — assim qualquer mudança em cargo/nível/grau/CH também gera `key` nova, sem precisar alterar o `servidor_nonce` (que continua só para troca de MASP).

### 4.20 ✅ Resolvido (24/09) — "Esqueci minha senha" (reset via e-mail)

- Já detalhado na seção 17.3: chegou a ser **implementado e depois revertido** na sessão de 09/09, porque dependia de decisões fora do controle do usuário sozinho (qual serviço de e-mail usar — SMTP institucional da FHEMIG vs. API transacional externa — e credenciais de uma conta remetente dedicada).
- **Retomado em 23/09** seguindo o plano detalhado da seção 18.3, concluído em 24/09 — ver seções 19, 20 e 21 para o detalhamento completo (tabela `redefinicoes_senha`, 3 métodos em `provedor_usuarios.py`, envio real via Gmail/SMTP com achado de proxy corporativo, e UI em `ui/login.py`).
- **Fluxo completo e testado ponta a ponta** pelo usuário na UI: aba "Entrar" → expander "Esqueci minha senha" → e-mail recebido → link → tela "Definir nova senha" → login com a senha nova.

### 4.21 🟡 Pendente — Migrar tabela de cargos/vencimentos (`tabela_cargos`) para o Supabase

- Hoje `data/tabelas.json` (`tabela_cargos`) tem só **4 registros** (PENF nível 2/4, TOS nível 1, AGAS nível 1 — todos com CH 40h), usados pela busca local em `ProvedorDadosFhemig.buscar_cargo` (`data/provedor_dados.py`) pra pré-preencher o Vencimento Básico a partir de Cargo/Nível/Grau/CH.
- Essa tabela é **diferente** da tabela `servidores` já migrada pro Supabase (~2861 registros reais, usada por `ProvedorServidoresSupabase.buscar_servidor` pra achar nome/cargo/CH pelo MASP) — a de vencimentos continua só local, manual, e cobre pouquíssimas combinações reais, o que explica boa parte dos casos de "cargo não encontrado" (ver também 4.19, relacionado mas é bug diferente).
- **Proposta:** seguir o mesmo caminho já usado pra `servidores` (script tipo `scripts/populate_servidores.py`) — levantar a tabela oficial de vencimentos por classe/nível/grau/CH com a área de RH/taxação e importar pro Supabase, substituindo a busca local por uma consulta remota (mesmo padrão de `ProvedorServidoresSupabase`).
- Não iniciado — depende de ter a fonte de dados completa (planilha oficial) disponível, o que ainda não foi levantado com a área.

### 4.22 🟡 Pendente — Modularizar melhor o `app.py` (bloco de restauração da análise)

- Hoje o `app.py` (entrypoint) tem, além da orquestração de alto nível (login → restaura análise → renderiza componentes → salva), um bloco de lógica bem específica embutido direto no script (linhas ~21-39): busca a análise salva no Supabase, desserializa `dados_servidor`, popula `session_state["historico"]` e reconstrói `ultima_busca_servidor` pra evitar rebusca indevida (ver explicação detalhada dada nesta sessão).
- Isso foge um pouco do padrão do resto do projeto, onde cada `ui/*.py` encapsula sua própria lógica de estado (ex.: `FormularioServidor.__init__`, `Login._restaurar_sessao`) e o `app.py` só orquestra chamadas de alto nível.
- **Proposta:** extrair esse bloco pra um método próprio — por exemplo `ProvedorAnalises.restaurar_sessao(usuario_id)` (mesmo padrão de nome usado em `Login._restaurar_sessao`), encapsulando a checagem da flag `analise_carregada`, a chamada a `carregar`/`desserializar_dados_servidor` e a reconstrução de `ultima_busca_servidor` — deixando o `app.py` só com uma chamada de uma linha, como já acontece com `Login()`.
- Não implementado ainda — ajuste de organização/legibilidade, sem mudança de comportamento esperada.

### 4.23 🟡 Pendente — Testar fluxo de login/reset de senha em produção (Streamlit Cloud)

- O fluxo completo (login, autocadastro, persistência de sessão via cookie, e agora "Esqueci minha senha" — seções 16, 17 e 20/21) só foi testado **localmente** até aqui.
- **Achado já registrado (seção 4.13), ainda pendente:** os secrets do Supabase (`[supabase_admin]`) não estão configurados no painel do Streamlit Cloud — sem isso, nada que dependa do banco funciona em produção, login incluso.
- **✅ Analisado e decidido (28/09) — manter a `service_role`, não migrar pra `publishable`/RLS.** Motivo: a recomendação padrão do Supabase (usar `publishable` + RLS) existe pra apps que rodam **no navegador**, onde a chave fica exposta no JS e qualquer um pode copiá-la do DevTools. Esse app é Streamlit — roda inteiramente no servidor, a chave nunca é enviada pro navegador de quem usa. Além disso, checado no código: `provedor_usuarios.py`, `provedor_analises.py` e `provedor_servidores.py` usam a mesma `service_role` uniformemente, sem nenhum uso de `auth.uid()` — porque o projeto usa uma **tabela própria de usuários** (bcrypt, ver pendência/decisão 16.1), não o `Supabase Auth` nativo. Sem `Supabase Auth`, políticas de RLS não têm como diferenciar usuários pra valer — trocar pra `publishable` sem migrar a autenticação inteira pra `Supabase Auth` só quebraria o app (RLS bloqueando tudo) ou exigiria políticas permissivas equivalentes à `service_role`, sem ganho real de segurança. Migrar pra esse modelo de verdade é um projeto bem maior (adotar `Supabase Auth`), desproporcional ao porte da ferramenta hoje.
- **O que de fato reduz risco, sem mudar a arquitetura:** manter `.streamlit/secrets.toml` fora do git (já é, via `.gitignore`), restringir quem tem acesso ao painel do Streamlit Cloud e ao repositório GitHub, e rotacionar a chave no painel do Supabase (Settings → API) se algum dia houver suspeita de vazamento.
- Também vale testar especificamente o envio de e-mail (passo 4, seção 20) em produção — o código já foi feito pra funcionar sem o túnel de proxy corporativo (que só existe na rede local de dev), mas isso nunca foi confirmado rodando de fato no Streamlit Cloud.

### 4.24 🟡 Pendente — Ajustes de regras de negócio conforme retorno das unidades

- Pendência genérica registrada para quando as unidades (RH/CCPT e demais áreas consultadas ao longo do projeto — ver dúvidas em aberto na seção 6) retornarem com confirmações ou correções sobre regras de cálculo.
- Ver seção 6 para a lista de dúvidas já registradas aguardando resposta das áreas.

### 4.25 🟡 Pendente — confirmar se "Vencimento Básico — Dias" deveria ser excluída da soma de "Outras Vantagens" do INSS Mensal

- A verba "Vencimento Básico — Dias" (2400, nova — ver seção 22.2) entra no histórico como Vantagem e é somada automaticamente em `valor_outras_vantagens` (soma de todo o histórico do tipo Vantagem, usada como input da INSS Mensal — ver `ui/selecao_verba.py`, campo `valor_outras_vantagens`).
- A INSS Mensal (`calculadoras/inss_mensal.py`) já soma `vencimento_basico` (campo direto, cheio, vindo do cabeçalho) **+** `valor_outras_vantagens`. Se as duas verbas ("Vencimento Básico — Dias" e "INSS Mensal") forem calculadas na mesma sessão, o vencimento básico entra **duas vezes** na base do INSS Mensal.
- **Decisão tomada em 25/09:** manter assim por ora — **não** adicionar "Vencimento Básico — Dias" à lista `NOMES_EXCLUIDOS_INSS` (que hoje já exclui "Ajuda de Custo Mensal" e as verbas de 13º dessa soma), até confirmação da área de RH/taxação sobre qual é o comportamento correto.
- Ver também seção 6, "INSS Mensal e INSS sobre 13º".

### 4.26 🟡 Pendente — validar com a área "Piso Enfermagem — Dias/Meses" (implementadas em 28/09 com interpretações forçadas)

- **Implementado (28/09, ver seção 23):** "Piso Enfermagem — Dias" e "Piso Enfermagem — Meses", ambas com código **3154** (mesmo código nas duas — o único código que o usuário tinha em mãos, do feedback original de "COMPLEMENTO PISO ENFERMAGEM"; **provavelmente não é o código real da variante Meses**, um sistema de folha não costuma ter duas verbas distintas com o mesmo código).
- **Interpretações forçadas a validar com a área:**
  1. Se "Complemento Piso Enfermagem" (3154) corresponde mesmo a "Piso Enfermagem — Dias".
  2. Se a variante "— Meses" é realmente necessária (ninguém pediu explicitamente — foi suposição por espelhamento de padrão).
  3. O código correto de "Piso Enfermagem — Meses" (hoje duplicado com o de Dias, só como placeholder).
- Ver seção 6, "Piso Enfermagem" para as dúvidas específicas levantadas por uma servidora sobre pré-preenchimento e vinculação ao vencimento básico (ainda sem resposta técnica).
- Ver também pendência **4.27** (nova) sobre o efeito dessas verbas na base do INSS Mensal.

### 4.27 🟡 Pendente — revisão completa da regra de "Outras Vantagens" do INSS Mensal (acumula com 4.25)

- **Decisão tomada em 28/09:** "Piso Enfermagem — Dias" e "Piso Enfermagem — Meses" **não** foram adicionadas a `NOMES_EXCLUIDOS_INSS` — continuam entrando normalmente na soma automática de "Outras Vantagens" do INSS Mensal, como qualquer outra verba do tipo Vantagem no histórico.
- Essa é mais uma peça de uma questão maior, já em aberto desde a pendência 4.25 (Vencimento Básico — Dias): a regra de "quais verbas entram na base do INSS Mensal, e como evitar dupla contagem entre um campo direto e a soma automática do histórico" precisa de um **redesenho completo**, não só ajustes pontuais verba a verba. Fica combinado fazer essa revisão com calma numa sessão futura dedicada a isso, depois de conversar com a área.
- Ver seção 6, "INSS Mensal e INSS sobre 13º", pra lista completa de dúvidas relacionadas.

### 4.28 ✅ Resolvido (02/10) — Piso Enfermagem pré-preenchido a partir do cabeçalho

- **Origem (fala de servidora, feedback de 25/09):** pedido para o valor do piso ficar predefinido a partir do cabeçalho.
- **Regra (planilha "Verificação do PISO 1.XLSX"):** complemento = `piso nacional (por função e CH) − vencimento básico`, ou 0 se o vencimento já alcança o piso. Pisos nacionais: Aux. 20h/30h/40h = 1.079,54 / 1.619,31 / 2.159,09; Téc. = 1.511,36 / 2.267,04 / 3.022,73; Enfermeiro = 2.159,09 / 3.238,64 / 4.318,18. A comparação é só com o vencimento básico. PENF II = Técnico, PENF IV = Enfermeiro.
- **Escopo:** apenas contratados e apenas PENF nível II e IV (CH 30 e 40). Efetivos, PENF VI, TOS, AGAS e MED ficam com piso 0 (campo manual).
- **Implementação:** o valor pronto fica em `tabela_cargos` (`data/tabelas.json`, campo `piso_enfermagem`): PENF II = 576,03 (30h) / 891,65 (40h); PENF IV = 27,61 (30h) / 113,66 (40h). `FormularioServidor` grava em `dados_servidor["piso_enfermagem"]` e `SelecaoVerba` usa como default de `valor_piso` (todas as verbas que usam o campo, inclusive Piso — Desconto), editável e persistido como o vencimento básico. Se vencimento/piso do cabeçalho mudarem, o `valor_piso` persistido é limpo.
- **Manutenção:** se o vencimento ou o piso nacional mudar, atualizar `vencimento_basico` e `piso_enfermagem` juntos na tabela.

### 4.29 🟡 Pendente — confirmar com a área a interpretação de "Piso Enfermagem — Desconto" (9154)

- **Implementado em 28/09** (ver seção 23.3) com uma interpretação forçada, não confirmada: que a verba 9154 (originalmente "REPOSIÇÃO COMP.PISO ENFERMAGEM", que a servidora pediu pra deixar como campo livre) é, na prática, um **desconto calculado sobre o mesmo valor do Piso Enfermagem** — por isso o campo reaproveita `valor_piso` (já compartilhado com Piso Enfermagem — Dias/Meses/13º) em vez de ter um campo de valor próprio e independente.
- **A confirmar com a área:** essa interpretação está correta? "Reposição" e "desconto sobre o piso" são realmente a mesma coisa, ou a verba deveria ter seu próprio valor, sem vínculo direto com `valor_piso`?
- Verba continua funcionando como campo livre (o usuário digita o valor de `valor_piso`, que a calculadora só repassa como desconto) — não há fórmula nova envolvida, só a reutilização do campo.

### 4.30 🟡 Pendente — confirmar com a área se "Faltas — Horas" é de fato a verba 7810 (PERDA SEXTO/OITAVO)

- **Levantamento da servidora:** *"7810 — PERDA SEXTO/OITAVO: Esse seria o Atraso, creio que você lançou ele na calculadora como falta horas"*.
- **Checado no código (28/09):** `data/tabelas.json` já atribui o código **7810** à verba "Faltas — Horas" (`calculadoras/faltas_horas.py`) — bate com a suspeita da servidora, mas **não há confirmação formal** de que "Faltas — Horas" e "Perda Sexto/Oitavo" são de fato a mesma verba (nomes de negócio diferentes podem, ou não, mapear pro mesmo código/fórmula).
- **A confirmar com a área:** o código 7810 e a fórmula atual de "Faltas — Horas" (`(Venc. Básico + Ab. Emergência + GRS + Piso Enfermagem) ÷ Carga Horária Mensal × Horas Descontadas`) correspondem mesmo ao "Perda Sexto/Oitavo"? Nenhuma mudança de código feita até essa confirmação.

### 4.31 🟡 Pendente — descobrir código e fórmula de "IPSEMG Filho 21 a 39 anos" (implementada como campo livre em 28/09)

- **Atualização (06/10):** código descoberto (815/8115) e implementado como campo editável com R$ 90 de default; bases e regras em validação na **4.65**.

- **Relato da própria servidora:** *"IPSEMG FILHO 21 A 39 ANOS — não sei a verba, e o desconto também acho que não é padrão. Qualquer coisa deixa livre até a gente descobrir, só pra inserir algum valor — quase não aparece."*
- **Implementado (ver seção 23.4):** `calculadoras/ipsemg_filho.py` (novo) — campo livre puro, sem fórmula, campo `valor_ipsemg_filho`. Código registrado como **"----"** (placeholder, mesmo recurso já usado em "Aumento Salarial") até ser descoberto.
- **Pendente descobrir:** o código oficial da verba na folha, e se existe de fato uma fórmula de cálculo (mesmo a servidora suspeitando que não é padrão) — a própria origem/regra do desconto é desconhecida por enquanto.

### 4.32 🟡 Pendente — confirmar com a área se "IPSEMG Assist. Méd. 13º Salário" (7701) é a mesma verba/fórmula do "Desconto de IPSEMG (3,2%)"

- **Atualização (06/10):** implementada como `(13º + GIEFS 13º + Piso 13º) × 3,2%`; confirmação das bases na **4.65**.

- **Relato da servidora:** *"7701 — IPSEMG ASSIST. MED. 13º SALARIO: fórmula é a mesma"*.
- **Não entendido ainda:** se é a mesma verba de "Desconto de IPSEMG (3,2%)" (`calculadoras/ipsemg.py`, código 7700) só que aplicada sobre a base do 13º em vez da base mensal — ou se é uma verba genuinamente distinta que só compartilha a mesma alíquota/fórmula, mas com base de cálculo diferente (por ser referente ao 13º). Se for o segundo caso, o cálculo provavelmente muda mesmo (base do 13º, não a base mensal).
- **Nada implementado** — precisa confirmar com a área antes de decidir entre: (a) não fazer nada, se for coberto pelo cálculo já existente; (b) criar uma verba nova (`Desconto de IPSEMG sobre 13º` ou nome similar) com a base de incidência do 13º; (c) outra coisa.

### 4.33 🟡 Pendente — esclarecer com a área o "desconto de IPSEMG para dependente"

- **Atualização (06/10):** esclarecido pela Leud (816/8116 para cônjuge/pais/irmãos, 1419/9619 e 815/8115 para filhos) e implementado; validações na **4.65**.

- **Relato da servidora:** mencionado como necessário adicionalmente, mas **sem detalhamento** — não ficou claro se é uma das verbas de IPSEMG já previstas/citadas (ex.: a 7701 acima, ou o desconto de 3,2% já implementado) aplicada a um cenário específico, ou se é uma verba própria e distinta. Também não foi informada a fórmula de cálculo.
- **Nada implementado** — precisa de mais detalhamento da servidora/área antes de qualquer ação (nem dá pra tratar como campo livre com segurança, já que nem o conceito da verba está claro ainda).

### 4.34 ✅ Resolvido (28/09) — Horário do PDF com discrepância de 3h em produção

- **Relatado por:** Lia da Silva Vicente (feedback anterior) e confirmado pelo usuário rodando a homologação no Streamlit Cloud.
- **Causa:** [utils/exportador_pdf.py](utils/exportador_pdf.py) usava `datetime.now()` sem fuso horário no rodapé do PDF ("Relatório gerado em...") — isso pega o horário **local do servidor**, não do Brasil. Localmente coincide (máquina configurada em horário de Brasília), mas o Streamlit Cloud roda em UTC, então o PDF saía 3h adiantado em produção.
- **Correção:** forçado o fuso `America/Sao_Paulo` via `zoneinfo` (biblioteca padrão do Python, sem dependência nova) — `datetime.now(FUSO_BRASIL)` sempre retorna o horário certo de Brasília, independente do fuso do servidor onde o app está rodando.
- **Validado:** simulação com o processo Python forçado a rodar em UTC confirmou a diferença de 3h antes da correção, e o horário correto depois.
- **Achado relacionado, não corrigido agora (baixa prioridade):** o mesmo padrão frágil (`date.today()` sem fuso) aparece em mais 4 pontos — `ui/selecao_verba.py` (linhas ~144, 297, 305: defaults de ano/mês de competência; linha ~379: data no nome do arquivo PDF) e `ui/form_servidor.py` (linhas ~110/115: limite máximo dos seletores de data de admissão/fim efetiva). O impacto ali é bem menor — só afetaria por poucas horas perto da virada de mês/ano/dia — mas segue o mesmo risco estrutural. Vale uma limpeza futura centralizando um helper `agora_brasil()`/`hoje_brasil()` reaproveitável, em vez de espalhar `ZoneInfo("America/Sao_Paulo")` em cada lugar.

### 4.35 ✅ Resolvido (05/10) — remover um item específico do histórico, não só o último

- Hoje (`ui/selecao_verba.py`, `_render_historico`) só existem dois botões de ação sobre a lista: **"Remover último"** (`st.session_state["historico"].pop()`, sempre o último elemento) e **"Limpar lista"** (remove tudo). Não há como remover um item específico do meio da lista.
- **Complicador técnico:** os itens do histórico (dicionários com `nome_verba`, `codigo`, `tipo`, `competencia`, `observacao`, `valor`, `memoria`) não têm nenhum identificador único hoje — pra selecionar "qual item remover" seria preciso adicionar um id a cada item (ex.: um índice estável ou um `uuid`), e trocar a exibição de `st.dataframe` (só leitura) por algo que suporte seleção de linha (`st.dataframe` com `on_select`, disponível em versões recentes do Streamlit, ou `st.data_editor` com suporte a exclusão de linhas).
- **Implementado (05/10):** a tabela do histórico (`_render_historico`, `ui/selecao_verba.py`) aceita seleção de linhas (`st.dataframe` com `on_select="rerun"` e `selection_mode="multi-row"`) e ganhou o botão **"Remover selecionadas (N)"**; "Remover último" e "Limpar lista" foram mantidos. As posições marcadas coincidem com as posições da lista `historico` (sem id). `st.session_state["historico_nonce"]` entra na `key` da tabela e sobe a cada mudança da lista (adicionar, remover, limpar), recriando a tabela sem linhas marcadas. Totais, PDF e gravação da análise já leem a lista inteira, então se atualizam sozinhos. Não foi preciso adicionar identificador aos itens.

### 4.36 🟡 Pendente — criar rotina de atualização automática da base de dados funcionais dos servidores

- Hoje a tabela `servidores` no Supabase (~2861 registros, usada pra pré-preencher nome/cargo/vencimento a partir do MASP) é populada **manualmente**, rodando `scripts/populate_servidores.py` a partir de um CSV exportado à parte (`data/dados_funcionais_calculadora_verbas.csv`) — é um script avulso, sem agendamento nem automação nenhuma.
- Sem uma rotina de atualização, a base tende a ficar desatualizada com o tempo (novas admissões, desligamentos, mudanças de cargo/nível/grau/vencimento não refletidas), fazendo o pré-preenchimento por MASP cada vez menos confiável.
- **A avaliar:** de onde viria a atualização automática (exportação periódica de algum sistema de RH, reimportação manual periódica, outra fonte de dados), e qual mecanismo usar pra automatizar (`pg_cron` no Supabase, um job agendado fora do Supabase, etc.) — nada definido ainda, só registrado como necessidade.

### 4.59 🟡 Pendente — confirmar com a área o que fazer com "GRS — 13º Salário" (774) e "GRS — Desconto de Horas" (7820)

- **Origem (02/10):** ao implementar as reposições das verbas em atraso (lista da unidade: coluna "Vencimentos em atraso" × "Débitos – reposição"), essas duas verbas já existentes no app **não aparecem na lista**. Por isso foram mantidas como estavam, sem versão "(Atraso)" / "(Reposição)".
- **A confirmar com a área:** (1) se "GRS — 13º Salário" (774) e "GRS — Desconto de Horas" (7820) continuam válidas no escopo; (2) se precisam de contrapartida de reposição/atraso e com quais códigos; (3) se o código 774 do GRS 13º está correto (as demais verbas de GRS usam 2774/7774).

### 4.51 🟡 Pendente — confirmar com a área como as verbas "(Reposição)" devem interagir com bases e pré-preenchimentos que leem o histórico

- **Origem (02/10):** ao criar as reposições (Desconto) das verbas em atraso, os campos que são pré-preenchidos a partir do histórico, buscando o lançamento por **nome da verba**, passaram a procurar apenas a versão "(Atraso)" (Vantagem). Uma "(Reposição)" lançada na sessão **não** alimenta esses campos. Decisão tomada: manter assim por ora, sem casar o tipo (Atraso com Atraso, Reposição com Reposição).
- **Onde acontece:**
  1. **Campos de entrada do 13º** (tanto "13º Salário (Atraso)" quanto "13º Salário (Reposição)", que compartilham a calculadora): "Grat. Final de Semana" e "Ad. Noturno" vêm do último lançamento "(Atraso)" da gratificação/adicional noturno. Quem calcula o 13º (Reposição) pode precisar digitar esses valores à mão. O mesmo vale para o **Adicional Noturno** nas demais verbas que o usam como campo de entrada: 1/3 de Férias, Férias Indenizadas e IPSEMG (as duas variantes de cada, quando existirem).
  2. **INSS sobre 13º Salário:** a base soma `valor_13_salario` + `giefs_13_salario`, lidos só de "13º Salário (Atraso)" e "GIEFS — 13º Salário (Atraso)". Reposição de 13º não abate essa base.
  3. **INSS Mensal ("Outras Vantagens"):** soma só verbas do tipo Vantagem; as reposições, por serem Desconto, não reduzem a base (ver também 4.25 e 4.27).
- **A confirmar com a área:** (a) a reposição deve abater a base do INSS Mensal e do INSS sobre 13º? (b) no 13º (Reposição), os campos de gratificação e adicional noturno devem puxar o lançamento de reposição correspondente? (c) o comportamento deve ser o mesmo para todas as reposições da lista?
- **Se a área confirmar o casamento por tipo:** ajustar `nome_alvo_dict` em `ui/selecao_verba.py` para escolher o nome "(Atraso)" ou "(Reposição)" conforme a verba que está sendo calculada.

### 4.52 🟡 Pendente — confirmar com a unidade as variantes "Meses" de Vencimento Básico e Abono de Emergência

- **Origem (02/10):** criadas por iniciativa do desenvolvimento, por analogia com GRS/Piso — Meses (ninguém na unidade pediu explicitamente): "Vencimento Básico — Meses" (2400/7400) e "Abono de Emergência — Meses" (2435/7435), cada uma com "(Atraso)" e "(Reposição)". Usam os mesmos códigos das variantes "Dias".
- **A confirmar com a unidade:** (1) se as variantes "Meses" são mesmo necessárias; (2) se o valor mensal é o mesmo em todos os meses — o vencimento básico pode mudar entre meses (reajuste, progressão); nesse caso a variante "Meses" não serve para períodos que atravessem a mudança (mesma razão de GIEFS — Meses ficar fora da competência mês a mês); (3) se os códigos 2400/7400 e 2435/7435 valem para as duas variantes.

### 4.53 🟡 Pendente — entender com a área o "Desconto Custeio Ajuda de Custo" e onde ele entra no bloco de Ajuda de Custo

- **Estado (02/10):** a ajuda de custo ficou assim: "Ajuda de Custo Fixa" 3198 (Atraso) / 9198 (Reposição) e "Ajuda de Custo Variável" 2070 (Atraso) / 8070 (Reposição), seguindo a lógica da tabela da unidade (cada vantagem em atraso tem sua reposição). A "Devolução Custeio Ajuda de Custo" (desconto de 4% sobre o valor da ajuda de custo) foi **mantida como estava**, a pedido, com o código **8070**.
- **Conflito de código:** o **8070** passou a identificar duas verbas Desconto no app: "Ajuda de Custo Variável (Reposição)" (da tabela da unidade: "Reposição ajuda de custo 70% - G. Saúde") e a "Devolução Custeio Ajuda de Custo". Um sistema de folha normalmente não tem dois significados para o mesmo código.
- **A confirmar com a área:** (1) o que de fato é o "Desconto Custeio Ajuda de Custo" (a regra de 4%) e qual é o código oficial dele; (2) se é uma verba independente das reposições 9198/8070 ou se é a própria reposição de alguma parcela; (3) sobre quais parcelas incide (hoje soma as lançadas de "Ajuda de Custo Fixa (Atraso)" e "Variável (Atraso)"; reposições lançadas **não** entram nessa base); (4) se a ajuda de custo e suas reposições entram na base do INSS Mensal (hoje as parcelas (Atraso) estão excluídas dessa soma e as reposições, por serem Desconto, também não a afetam; ver 4.51).

### 4.54 🟡 Pendente — definir com a unidade a regra do Auxílio Transporte (campo livre hoje) e sua relação com o INSS e com as verbas de restituição/custeio

- **Estado (02/10):** "Auxílio Transporte (Atraso)" (2979, Vantagem) e "Auxílio Transporte (Reposição)" (7979, Desconto) foram criadas como **campo livre**: o técnico digita o valor e a calculadora só o repassa (mesmo padrão do Piso — Desconto e do IPSEMG Filho). Não há fórmula nem valor pré-definido; a regra de cálculo não foi informada.
- **A confirmar com a unidade:** (1) a fórmula do auxílio transporte (valor diário × dias? depende de trajeto/tarifa? desconto de 6% do vencimento?); (2) se deve haver um campo de dias/valor diário em vez de valor total; (3) **INSS:** como é Vantagem, hoje o auxílio transporte entra automaticamente em "Outras Vantagens" do INSS Mensal; ajuda de custo e verbas de 13º já são excluídas dessa soma — confirmar se o auxílio transporte também deve ser excluído (costuma ser indenizatório); (4) as verbas relacionadas 948 "Restituição desconto aux. transporte" (Vantagem) e 8849 "Desconto custeio aux. transporte - atraso" (Desconto) também foram criadas como campo livre (`valor_restituicao_aux_transporte` e `valor_custeio_aux_transporte`) — confirmar se a 948 é de fato a restituição do desconto de custeio (8849) ou do auxílio em si, e se a restituição (Vantagem) também deve ficar fora da base do INSS Mensal.

### 4.55 🟡 Pendente — confirmar com a área a nomenclatura das verbas 948/8849 (Auxílio Transporte) e 3018/9018 (Custeio Alimentação) e 1549/7701 (IPSEMG 13º)

- **Estado (05/10):** na lista da unidade, a 948 é "RESTITUICAO DESCONTO AUX.TRANSPORTE" (Vantagem, coluna "Vencimentos em atraso") e a 8849 é "DESCONTO CUSTEIO AUX. TRANS. - ATRASO" (Desconto, coluna "Débitos – reposição"). No app ficaram como **"Desconto Auxílio Transporte Restituição (Atraso)"** (948, Vantagem) e **"Desconto Auxílio Transporte (Reposição)"** (8849, Desconto), campos livres.
- **Por que checar:** o nome "Desconto Auxílio Transporte (Atraso)" identificaria uma verba **Vantagem** como se fosse desconto, por isso a 948 recebeu "Restituição" no nome ("Desconto Auxílio Transporte Restituição (Atraso)"), que ainda mistura "Desconto" e "Restituição". A 8849, "Desconto Auxílio Transporte (Reposição)", perdeu o termo "Custeio" da descrição original. Além disso, a lista da unidade usa descrições diferentes para as duas ("restituição" × "custeio"), então não é certo que sejam o par atraso/reposição de uma mesma verba.
- **Mesmo padrão aplicado ao custeio de alimentação (05/10):** 3018 = "Custeio Alimentação Restituição (Atraso)" (Vantagem) e 9018 = "Custeio Alimentação (Reposição)" (Desconto). Vale a mesma dúvida: se "Atraso"/"Reposição" descrevem bem verbas que são restituição × custeio.
- **A confirmar com a área:** se os nomes estão coerentes com o uso real e qual rótulo é melhor (ex.: voltar a "Restituição…" e "Custeio…", como na lista original). Ver também 4.54 (regra de cálculo e INSS).

### 4.56 🟡 Pendente — definir com a unidade a regra do Custeio de Alimentação (campo livre hoje) e sua relação com o INSS

- **Estado (05/10):** "Custeio Alimentação Restituição (Atraso)" (3018, Vantagem) e "Custeio Alimentação (Reposição)" (9018, Desconto) foram criadas como **campo livre** (`valor_restituicao_custeio_alimentacao` e `valor_custeio_alimentacao`): o técnico digita o valor e a calculadora só o repassa. Não há fórmula nem valor pré-definido.
- **A confirmar com a unidade:** (1) a fórmula do custeio de alimentação (percentual sobre algum valor? valor fixo por dia?); (2) se a restituição (Vantagem) também deve ficar fora da base do INSS Mensal — hoje ela entra automaticamente em "Outras Vantagens"; (3) se a 9018 ("custeio alimentação local de trabalho atraso") é de fato a contrapartida da 3018 ("restituição custeio alimentação").

### 4.57 🟡 Pendente — validar com a área o modelo Atraso/Reposição do Piso Enfermagem e se o "Piso Enfermagem — Desconto" pode ser removido

- **Estado (05/10):** "Piso Enfermagem — Dias" e "Piso Enfermagem — Meses" (antes só Vantagem, 3154) foram replicadas no modelo das demais verbas: "(Atraso)" = 3154, Vantagem; "(Reposição)" = 9154, Desconto. Mesma fórmula e mesma calculadora de cada variante (`Piso ÷ 30 × Dias` e `Piso × Nº de Meses`); as variantes "Meses" geram um lançamento por mês, com competência por mês. O `valor_piso` continua pré-preenchido pelo cabeçalho (PENF II/IV) nas quatro verbas (ver 4.28).
- **Validar com a área (mesma lógica da pendência 4.52 para Vencimento Básico/Abono):** (1) se as quatro variantes (Dias e Meses × Atraso e Reposição) são mesmo necessárias e usadas; (2) se o valor do piso é o mesmo em todos os meses de um período (a variante "Meses" assume isso; o piso muda com vencimento/CH/reajuste); (3) ver também 4.51 (reposição não abate bases do INSS).
- **"Piso Enfermagem — Desconto" (9154) mantida intocada**, a pedido, como campo livre (ver 4.29). **Conflito de código:** o 9154 identifica agora três verbas Desconto: "Piso Enfermagem — Dias (Reposição)", "Piso Enfermagem — Meses (Reposição)" e "Piso Enfermagem — Desconto".
- **A confirmar com a área:** se a "Piso Enfermagem — Desconto" ainda é necessária ou pode ser **removida**, já que as reposições de Dias/Meses cobrem o mesmo código. Se puder sair, remover de `data/tabelas.json` e `calculadoras/factory.py` (a calculadora `piso_enfermagem_desconto.py` e o campo compartilhado `valor_piso` seguem em uso pelas demais verbas).

### 4.58 🟡 Pendente — definir a regra do IPSEMG 13º (1549/7701), hoje campo livre, e ligar à pendência 4.32

- **Atualização (06/10):** deixou de ser campo livre: `(13º + GIEFS 13º + Piso 13º) × 3,2%`; confirmação das bases na **4.65**.

- **Estado (05/10):** "IPSEMG 13º Salário Restituição (Atraso)" (1549, Vantagem) e "IPSEMG 13º Salário (Reposição)" (7701, Desconto) foram criadas como **campo livre** (`valor_restituicao_ipsemg_13` e `valor_ipsemg_13`): o técnico digita o valor e a calculadora só o repassa. Mesmo padrão de nomes da 948/3018 (tema, "Restituição" e o tipo entre parênteses; ver 4.55).
- **Relação com a 4.32:** a servidora disse que a 7701 tem "fórmula é a mesma" do desconto de IPSEMG (3,2%), mas a base de incidência provavelmente é a do 13º. Enquanto não houver resposta, o campo livre evita assumir uma base. Se a área confirmar que é o mesmo cálculo sobre a base do 13º, trocar o campo livre por uma calculadora com a base do 13º (`valor_13_salario` etc.) e alíquota de 3,2%; a 1549 seria a restituição correspondente.
- **A confirmar com a área:** (1) fórmula e base do IPSEMG 13º (7701) e da restituição (1549); (2) se "IPSEMG 13º Salário (Reposição)" é um bom nome para "IPSEMG ASSIST. MED. 13º ATRASO"; (3) se a restituição (Vantagem) deve ficar fora da base do INSS Mensal (hoje entra automaticamente em "Outras Vantagens").

### 4.60 🟡 Pendente — validar com a área o par IPSEMG Restituição (Atraso) 1411 / IPSEMG (Reposição) 7801

- **Atualização (06/10):** o 13º saiu da base da calculadora (tem verba própria); bases em validação na **4.65**.

- **Estado (05/10):** o antigo "Desconto de IPSEMG (3,2%)" (7801, Desconto) foi **renomeado para "IPSEMG (Reposição)"** e criada "IPSEMG Restituição (Atraso)" (1411, Vantagem). As duas usam a **mesma calculadora** (`calculadoras/ipsemg.py`: `(Venc. Básico + Grat. Fim Semana + Ab. Emergência + GIEFS + Ad. Noturno + GRS + 13º) × 3,2%`), por suposição de que a restituição devolve o mesmo valor que seria descontado. Os campos lidos do histórico (gratificação, adicional noturno, 13º) procuram só os lançamentos "(Atraso)" (ver 4.51).
- **A confirmar com a área:** (1) se a restituição 1411 tem de fato a mesma fórmula e base do desconto; (2) se o nome "IPSEMG (Reposição)" não confunde, já que antes o nome trazia a alíquota (3,2%) — ver também 4.55; (3) se a restituição (Vantagem) deve ficar fora da base do INSS Mensal (hoje entra automaticamente em "Outras Vantagens"). Relacionada à 4.58 (IPSEMG 13º).
- **Observação de numeração:** as pendências 4.37–4.50 listadas na seção 26.3 não têm cabeçalho próprio na seção 4; a pendência desta sessão que antes se chamava 4.50 foi renumerada para **4.59** para não colidir com a 4.50 ("Regras do piso") de lá. A 4.57 (modelo Atraso/Reposição do piso) complementa essa 4.50; a 4.59 complementa as 4.47 e 4.48.

### 4.61 🟡 Pendente — validar com a área as restituições de INSS (408 e 548) e o efeito delas na base do INSS

- **Estado (05/10):** "INSS Mensal (tabela progressiva)" (7808) virou **"INSS Mensal (Reposição)"** e "INSS sobre 13º Salário" (7708) virou **"INSS sobre 13º Salário (Reposição)"**; criadas "INSS Mensal Restituição (Atraso)" (408, Vantagem) e "INSS sobre 13º Salário Restituição (Atraso)" (548, Vantagem), cada uma com a **mesma calculadora** do desconto correspondente (por suposição de que a restituição devolve o valor que seria descontado). Nos nomes, o antigo "(tabela progressiva)" saiu (a fórmula continua na descrição do campo). O INSS sobre 13º segue com competência só por ano nas duas variantes.
- **Efeito colateral a decidir (não alterado):** como "INSS Mensal Restituição (Atraso)" e "INSS sobre 13º Salário Restituição (Atraso)" são Vantagem, a soma automática de **"Outras Vantagens"** do INSS Mensal as inclui na base. Uma restituição de INSS dentro da base do próprio INSS provavelmente não está correta. Mesma situação das demais restituições (IPSEMG 1411/1549, aux. transporte 948, custeio de alimentação 3018). Ligada às 4.25, 4.27 e 4.51.
- **A confirmar com a área:** (1) se a restituição usa a mesma tabela e fórmula do desconto (INSS Mensal e sobre 13º); (2) se as restituições devem ser excluídas da soma de "Outras Vantagens" (e, se sim, quais verbas de restituição entram na lista `NOMES_EXCLUIDOS_INSS` de `ui/selecao_verba.py`); (3) se os nomes sem "(tabela progressiva)" estão adequados (ver 4.55).

### 4.62 🟡 Pendente — validar com a área as verbas de falta (839/7803) e a Perda Sexto Oitavo (7810)

- **Estado (05/10):** "Faltas — Dias" (7803, Desconto) virou **"Faltas (Reposição)"** e foi criada "Faltas Restituição (Atraso)" (839, Vantagem), reaproveitando a mesma calculadora (`calculadoras/faltas_dias.py`: `(Venc. Básico + Ab. Emergência + GRS + Piso) ÷ 30 × Nº de Dias de Falta`) por suposição de que a restituição devolve o valor que seria descontado. "Perda Sexto/Oitavo" (7810, Desconto, `faltas_horas.py`) virou **"Perda Sexto Oitavo (Reposição)"** — registrada como reposição por ser débito (a lista da unidade traz o 7810 na coluna de reposição); não há par de Vantagem para ela na lista.
- **A confirmar com a área:** (1) se a restituição de falta (839) usa a mesma fórmula e base do desconto (`Faltas — Dias`); (2) se a Perda Sexto Oitavo precisa de uma contrapartida em Vantagem (restituição) — a lista não traz; (3) a restituição (Vantagem) deve ficar fora da base do INSS Mensal? Ver 4.61; (4) a variante em horas (7810) e a em dias (7803) são verbas distintas na lista; confirmar que "Faltas (Reposição)" e "Perda Sexto Oitavo (Reposição)" não se confundem para quem escolhe a verba (ver 4.55).

### 4.63 🟡 Pendente — validar com a área o par PMC (Atraso) 2961 / PMC (Reposição) 8961

- **Estado (05/10):** "Plantão Médico Complementar (PMC)" (2961, Vantagem) foi renomeada para **"PMC (Atraso)"** e criada **"PMC (Reposição)"** (8961, Desconto, "REP. PLANTAO MEDICO COMPLEMENTAR"). As duas usam a mesma calculadora de **campo livre** (`calculadoras/plantao_medico_complementar.py`, campo `valor_pmc`): o técnico digita o valor e a calculadora só o repassa. Nomes escolhidos com base na sigla ("PMC"), sem "Plantão Médico Complementar" por extenso.
- **A confirmar com a área:** (1) a regra de cálculo do PMC (hoje campo livre, sem fórmula); (2) se o nome abreviado "PMC" é claro para quem escolhe a verba (ver 4.55); (3) se a reposição 8961 usa o mesmo campo/valor da vantagem; (4) se o PMC (Vantagem) entra na base do INSS Mensal (hoje entra automaticamente em "Outras Vantagens").

### 4.64 🟡 Pendente — confirmar com a área as verbas que ficaram sem o par de Atraso/Reposição

- **Origem (05/10):** ao percorrer a lista da unidade (coluna "Vencimentos em atraso" × "Débitos – reposição"), algumas verbas do app **não têm a contrapartida** correspondente. Em parte é porque a verba não consta na lista da unidade, em parte porque a lista não traz o par. Precisa confirmar se é assim mesmo ou se falta criar o par.
- **Verbas sem par e que não estão na lista da unidade (a confirmar se precisam de par):**
  - **Hora Extra** (2094, Vantagem) — sem "(Atraso)"/"(Reposição)".
  - **Aumento Salarial** (2400, Vantagem; compartilha o código com Vencimento Básico — Dias/Meses (Atraso), cuja reposição é o 7400) — sem reposição própria.
  - **Licença Maternidade** (3200, Vantagem).
  - **Férias Indenizadas** (1324, Vantagem).
- **Verbas sem par já registradas em outras pendências (só referência, sem decisão nova aqui):**
  - **GRS — 13º Salário** (774, Vantagem) e **GRS — Desconto de Horas** (7820, Desconto) — ver 4.59.
  - **Piso Enfermagem — Desconto** (9154, Desconto; código duplicado com as reposições do piso) — ver 4.57.
  - **Devolução Custeio Ajuda de Custo** (8070, Desconto; código duplicado com "Ajuda de Custo Variável (Reposição)") — ver 4.53.
  - **Perda Sexto Oitavo (Reposição)** (7810, Desconto) — sem par de Vantagem na lista da unidade — ver 4.62.
  - **IPSEMG Filho 21 a 39 anos** (sem código, Desconto) — ver 4.31 e 26.3.
- **Pares que só existem como Restituição × Reposição (não é erro, só registrar):** Faltas (839/7803), INSS Mensal (408/7808), INSS sobre 13º (548/7708), IPSEMG (1411/7801), IPSEMG 13º (1549/7701), Desconto Auxílio Transporte (948/8849) e Custeio Alimentação (3018/9018). Nesses casos o "(Atraso)" é uma restituição de desconto e o "(Reposição)" é o próprio desconto (ver 4.55).
- **A confirmar com a área:** (1) para as quatro verbas sem par e fora da lista (Hora Extra, Aumento Salarial, Licença Maternidade, Férias Indenizadas), se precisam das variantes "(Atraso)" e "(Reposição)" e com quais códigos; (2) se as demais ficam sem par de propósito (ligações acima).

### 4.65 🟡 Pendente — área conferir as bases de cálculo do IPSEMG (mensal e 13º) e demais regras da Lei 25.143/2025

- **Estado (06/10, commit `4140063`):** regras implementadas a partir da conversa com a Leud (material em `gestao/ipsemg/`) e da Lei 25.143/2025 (art. 6º), de forma simplificada:
  - **IPSEMG mensal do titular (1411/7801) e dependentes 3,2% (816/8116)** — `calculadoras/ipsemg.py`: `(Venc. Básico + Grat. Fim Semana + Ab. Emergência + GIEFS + Ad. Noturno + GRS) × 3,2%`, **sem o 13º** (a área disse que o 13º tem verba própria). A 816/8116 reaproveita a mesma calculadora (cônjuge, pais e irmãos dependentes), um lançamento por dependente.
  - **IPSEMG 13º (1549/7701)** — `calculadoras/ipsemg_13.py`: `(13º + GIEFS 13º + Piso 13º) × 3,2%`; os três campos são pré-preenchidos do histórico e editáveis.
  - **Filhos (1419/9619 menor de 21; 815/8115 de 21 a 39)** — campo editável com R$ 60 / R$ 90 como default e help com a regra geral por filho.
- **A confirmar com a área — base do IPSEMG mensal (1411/7801 e 816/8116):**
  1. Se a base está completa. A lei define remuneração como vencimentos, adicionais, gratificações, vantagens permanentes e hora extra (excluídas só as indenizatórias — ajuda de custo, auxílio-transporte, vale-alimentação etc., §9º). A base atual **não inclui** Hora Extra, Piso Enfermagem, 1/3 de Férias, Aumento Salarial nem PMC: confirmar se alguma delas deve entrar.
  2. Se, para cônjuge, pais e irmãos (816/8116), a base é a remuneração do **titular**.
  3. Se, no mês de atraso, a base deve ser a da competência do lançamento.
- **A confirmar com a área — base do IPSEMG 13º (1549/7701):**
  4. Se o **Piso 13º** entra mesmo na base (a Leud disse "piso 13º se tiver, mas piso é a parte") ou se tem verba própria de IPSEMG.
  5. Se o desconto do 13º tem **mínimo (R$ 60) e máximo (R$ 500)** ou se é só 3,2% direto (hoje, só 3,2%).
  6. Se a base do 13º inclui outras verbas além de 13º, GIEFS 13º e Piso 13º.
- **Regras da lei não aplicadas (a validar se precisam entrar):** mínimo de R$ 60 e máximo de R$ 500 por beneficiário (§1º); adicional de 1% para 59 anos ou mais, limitado a R$ 500 (§3º); regra de renda baixa, até 2 salários mínimos (§5º a §7º: filho menor de 21 isento, filho de 21 a 39 com 3,2% limitado a R$ 90); valores fixos reajustados pela revisão geral (§4º); maior vínculo como base (§8º); dependentes com deficiência. A memória de cálculo do titular indicava essa ressalva (removida depois por ajuste manual).
- **Outras dúvidas:** se o valor fixo dos filhos menores de 21 está dentro do teto de R$ 500 do titular (§2º); nome do código 9519 (aparece ora como filho menor de 21, ora como "filho 21 a 39").
- **Relação com outras pendências:** substitui o escopo de **4.31** (IPSEMG Filho, agora 815/8115), **4.32/4.49/4.58** (IPSEMG 13º) e **4.33** (dependente) no que foi implementado; **4.60** e **4.61** seguem valendo (restituição como Vantagem entrando em "Outras Vantagens" do INSS Mensal).

### 4.66 🟡 Pendente — definir como vincular a nova consulta de dados funcionais (servidores inativos/encerrados) ao cabeçalho

- **Atualização (09/10):** a importação com mesclagem das duas abas e a gravação de um registro por contrato foram implementadas (seção **29.4**); a escolha do contrato no cabeçalho é a segunda implementação (**29.5**).

- **Contexto (07/10):** a consulta anterior trazia em sua maioria servidores **ativos**, mas os técnicos pagam principalmente servidores **inativos ou com contrato encerrado**. Foi carregada uma nova consulta em `data/dados_funcionais_calculadora_verbas.csv` (arquivo ainda **sem versionar**). Análise completa e tentativa de implementação (revertida) na seção 28.
- **Situação atual:** com o CSV novo, a importação **falha** (cabeçalho "Data Início" com acento × "Data Inicio" exigido; MASP com `/` antes do dígito verificador; 2 linhas com 12 campos, ver 28.1). O código voltou ao estado do último commit, sem nenhuma adaptação.
- **A decidir:** (1) a base passa a ter só inativos/encerrados ou une com a consulta antiga de ativos; (2) filtrar a consulta por carreira (28.4); (3) estratégia de vinculação do vínculo (MASP + admissão) com seus períodos (28.3); (4) o que pedir à equipe que mantém a consulta (28.5). Relacionada às **4.11** (unicidade de `masp_admissao`) e **4.36** (atualização da base).

---

## 5. Observações sobre regras de negócio

- **Gratificação de Final de Semana**: fator de cálculo é **0,5** (confirmado como correto)
- **Condição obsoleta no form_servidor.py**: já corrigida — a condição `!= "- Selecione -"` foi removida junto com a opção obsoleta
- **INSS sobre 13º**: a base de cálculo é a **soma** do 13º Salário com a GIEFS do 13º (confirmado com exemplo: 1010,95 + 64,04 = 1074,99)
- **GIEFS 13º**: campo `valor_giefs`, reutiliza `numero_meses` existente
- **Piso Enfermagem 13º**: novo campo `valor_piso`, reutiliza `numero_meses` existente
- **GIEFS — Dias, GIEFS — Meses, GIEFS — 1/3 de Férias**: usam o mesmo campo `valor_giefs` (informado manualmente pelo usuário)
- **GIEFS — 13º**: usa `valor_giefs` + `numero_meses`
- **Campo `numero_parcelas`**: removido — a GIEFS — Meses foi simplificada para **campo único de valor** (ver 2.4/10.4). **Atualização (25/09, seção 22.5):** essa simplificação tinha deixado faltando a multiplicação pelo período — a GIEFS — Meses passou a reaproveitar o campo genérico `numero_meses` (não é o antigo `numero_parcelas` de volta) para multiplicar `valor_giefs × numero_meses`.
- **INSS sobre 13º**: `valor_13_salario` e `giefs_13_salario` são preenchidos automaticamente via busca no histórico
- **Faltas — Dias e Faltas — Horas**: base inclui **Piso Enfermagem** (CPE — Lei 14434/22). Faltas — Dias divide por 30; Faltas — Horas divide pela carga horária.
- **Férias Indenizadas**: **GIEFS NÃO entra** na base de cálculo (confirmado)
- **GRS — Desconto de Horas**: usa campo `faltas_horas` (horas de falta), não `horas_realizadas`
- **Desconto de Ajuda de Custo**: campo `valor_ajuda_custo` pré-preenchido do histórico (última "Ajuda de Custo Mensal")
- **Arquivo `terco_ferias.py` → `ferias_terco.py`**: renomeado (classe `CalculadoraTercoFerias` mantida)

---

## 6. Dúvidas em aberto

> Consolidado aqui em 25/09 — o arquivo `dúvidas.md` foi descontinuado, todo o histórico (resolvido e em aberto) passou pra cá.

### INSS Mensal e INSS sobre 13º
- ~~**INSS Mensal**: a base atualmente usa **apenas o `vencimento_basico`**...~~ ✅ Esclarecido (18/08) — ver seção 14
- **INSS Mensal — soma por competência**: hoje `valor_outras_vantagens` soma **todo** o histórico da sessão, sem filtrar por mês/ano batendo com a competência do cálculo do INSS Mensal sendo feito. Confirmar com a área se é necessário filtrar por competência (ver seção 14).
- **INSS Mensal — quais verbas entram de fato?** Dúvida genérica ainda em aberto, guarda-chuva das duas acima.
- ~~GIEFS 13º: o valor a sofrer incidência é o próprio valor da GIEFS?~~ ✅ Esclarecido — a base do INSS sobre 13º é a soma (13º + GIEFS 13º). A alíquota e a dedução usam essa mesma soma (13º + GIEFS 13º), não só o 13º isolado.
- **INSS sobre 13º Salário**: base hoje é só `13º Salário + GIEFS 13º`. Falta avaliar se **Piso Enfermagem — 13º** e **GRS — 13º** também devem entrar, seguindo o mesmo raciocínio aplicado ao INSS Mensal (ver seção 14 e pendência 4.6). Confirmar também se os valores desses dois estão corretos.
- **"Vencimento Básico — Dias" pode contar em dobro na base do INSS Mensal** — ver pendência **4.25** (seção 4) para o detalhamento completo.
- **"Piso Enfermagem — Dias" e "Piso Enfermagem — Meses" entram na soma de "Outras Vantagens" do INSS Mensal, sem exclusão** (decisão tomada em 28/09, não excluídas de `NOMES_EXCLUIDOS_INSS`) — ver pendência **4.27** (seção 4) para o detalhamento completo. Acumula com o ponto acima (4.25): ambas fazem parte da mesma revisão maior, ainda não agendada, de "o que entra de fato na base do INSS Mensal".

### Aumento Salarial
- **Checado em 25/09:** `calculadoras/aumento_salarial.py` não tem nenhuma lógica de composição automática — cada cálculo é isolado, um ano por vez (`vencimento_basico × alíquota do ano`). A dúvida é sobre o **uso manual**: se o usuário precisa aplicar 2024 e 2026 sobre o mesmo vencimento, deve calcular os dois separadamente sobre o valor **original**, ou calcular 2024 primeiro e usar o resultado (já reajustado) como base pra calcular 2026 em seguida (`base × 1,0462 × 1,054`, cálculo composto)? Aguardando confirmação da área. **Relacionado:** o campo `valor_outras_vantagens` do INSS Mensal soma automaticamente todas as ocorrências de "Aumento Salarial" no histórico (2024 e 2026 juntos, se ambas existirem) — se o cálculo composto for confirmado, pode ser necessário revisar essa soma simples.

### Adicional de Desempenho
- ~~**ADE é "somente efetivo"** (achado em 19/08, ver pendência 4.7): deveria ser removido das fórmulas?~~ ✅ Resolvido (25/09) — removido por completo de todas as calculadoras (ver seção 22.1).

### GIEFS e GRS
- ~~**GIEFS — Meses**: qual seria a fórmula de cálculo? Não localizada na planilha.~~ ✅ Resolvido (25/09) — fórmula real da GIEFS é mais complexa e segue não localizada; mantida a decisão de o usuário informar `valor_giefs` já calculado externamente. Só faltava multiplicar pelo período: adicionado o campo "Nº de Meses" (default 1), fórmula agora `valor_giefs × numero_meses` (ver seção 22.5).
- Abono Emergência é valor fixo (R$ 150)? (mesma dúvida se aplica a GIEFS: os valores digitados hoje são sempre manuais, não puxados de nenhuma tabela.)
- Qual é o jeito certo de deixar os valores de **GIEFS** pré-preenchidos pros usuários, nas verbas que usam `valor_giefs` como input? (Para **GRS**, essa dúvida perdeu parte da relevância desde 25/09 — seção 22.4 — já que o campo virou valor livre digitado pelo usuário em vez de selectbox resolvido por tabela.)
- O atraso em horas ou dias (Faltas — Horas/Dias) afeta o valor de `valor_grs` considerado na fórmula, ou é sempre o valor cheio da GRS mensal?
- Pra as verbas de GRS, trazer no nome da linha do histórico algum indicativo do valor usado (já que não há mais rótulo de "risco médio/alto" desde 25/09).

### Piso Enfermagem
- O valor do piso (`valor_piso`, usado em Faltas — Dias/Horas e Piso Enfermagem — 13º) é fixo? Faz sentido puxar automaticamente (existe uma tabela oficial?) ou manter como campo livre mesmo?
- Definir regra vinculando o Piso Enfermagem — 13º pra aparecer só quando a carreira selecionada for PENF (hoje aparece sempre, independente da carreira).
- **Novo (25/09), falas de uma servidora sobre o piso, ainda sem resposta:**
  - *"Complemento do piso também não tem (tem só piso 13º)"* — confirma que falta algo equivalente ao "Complemento Piso Enfermagem" fora do 13º. **Não confirmado** se isso corresponde a uma verba "Piso Enfermagem — Dias" (ver pendência 4.26) ou é outra coisa.
  - *"O ideal é que no cabeçalho a gente consiga marcar se o PISO se aplica, e já inserir o valor pra que ele fique predefinido depois, ou se der que ele já entenda o valor do piso a partir do salário inserido no cabeçalho."* — hoje não existe isso: `valor_piso` só é persistido campo a campo depois que o usuário digita manualmente uma vez numa verba (mecanismo genérico de `persistidos`, igual a qualquer outro campo monetário — não vem do cabeçalho nem de nenhuma tabela). **Precisa confirmar com a área/usuária** se esse comportamento (persistir depois da 1ª digitação) já atende, ou se ela realmente quer um campo no cabeçalho pra marcar "faz jus ao piso" com pré-preenchimento automático a partir do vencimento básico.
  - Pergunta em aberto da própria servidora: **existe alguma regra de cálculo vinculando o valor do piso ao vencimento básico?** Não identificada nenhuma relação assim no código ou nos dados hoje — `valor_piso` é sempre um valor independente digitado pelo usuário. Precisa perguntar à área qual é essa regra, se existir. **Elevado a pendência formal 4.28** (seção 4).

### Plantão Médico Complementar (PMC)
- **Fórmula não validada com a área (25/09):** verba 2961 implementada como **campo livre** (`valor_pmc`, sem fórmula — o usuário digita o valor total do PMC diretamente, mesmo padrão do `valor_giefs`), porque não foi possível confirmar a fórmula de cálculo com a área a tempo. Pendente confirmar se existe uma fórmula de fato (ex.: valor de plantão × quantidade, algum piso/teto) e, se sim, implementá-la — ver seção 22.6.

### Ajuda de Custo — possível separação entre fixa e variável (registrado em 25/09, ainda não validado)
- **Feedback de usuárias da rede:** Juliane Martins de Almeida pediu ajuste no cálculo de ajuda de custo pra acrescentar carga horária e percentual de faltas, com separação entre parcela fixa e variável. Leudmarlen Rubia Gusmao Figueiredo relatou: *"a verba de ajuda de custo quando a gente lança no resumo funcional, tem que separar ajuda de custo fixa e ajuda de custo variável"*.
- **Nova verba citada:** 3198 — AJ.CUST/ALIMENT.FIXA, "do mesmo jeito da que já está lançada" (ou seja, mesmo padrão de `calculadoras/ajuda_custo.py`, só que como a parcela **fixa**).
- **Hipótese ainda não confirmada:** pode ser necessário desmembrar o cálculo de "Ajuda de Custo Mensal" em dois — ajuda de custo fixa e ajuda de custo variável — em vez do cálculo único atual (`ajuda_custo_diario × dias_trabalhados`).
- **Nada implementado ainda** — registrado só como pendência, aguardando validação de como exatamente essa separação deveria funcionar (o que compõe a parte fixa vs. a variável, se a carga horária e o percentual de faltas entram em alguma fórmula específica, etc.) antes de mexer no código.

### Desconto de Ajuda de Custo
- Faz sentido buscar automaticamente o valor da "Ajuda de Custo Mensal" calculada num passo anterior (via histórico) para servir de base ao "Desconto de Ajuda de Custo"? (Hoje `valor_ajuda_custo` já é pré-preenchido do histórico — ver seção 5 — mas vale confirmar se é isso mesmo que deveria acontecer.)
- Checar dúvida da Iza: "essa calculadora é do CUSTEIO ALIMENTAÇÃO?"

### Melhorias sugeridas (baixa prioridade, não classificadas como pendência formal)
- Trazer dados do servidor a partir do MASP de forma mais completa (relacionado à pendência 4.8).
- Listar Data Fim Efetiva no PDF (relacionado à pendência 4.9, já resolvida — confirmar se cobre esse ponto).

---

## 7. Como rodar

```bash
streamlit run app.py
```

Dependências: ver `requirements.txt`.

Para importar ou atualizar a base de servidores, use o painel "Base de servidores" na própria tela ("Importar base").

---

## 8. Histórico de commits (resumo)

Os commits mais recentes mostram a evolução da refatoração:
- `d4c6674` — Refatoração inicial para arquitetura modular
- `7a2e329` a `ee184f0` — Implementação incremental das calculadoras, formulário, histórico, competência, observação
- `3a48aa9` — "feat: implementa GRS dinâmico, CH Mensal como selectbox e contexto.md"
- `ee184f0` — "feat: implementa competencia por ano para cálculo de 13o e campo de observação"
- `9bc2c2d` — "feat: implementa calculadoras de GRS Dias e 13º Salário"
- `f955347` — "feat: implementa aumento salarial com diferentes alíquotas e revisa cálculo de faltas de dias e horas"
- Implementações recentes: Férias Indenizadas, Faltas — Horas, Faltas — Dias, Ajuda de Custo Mensal, Desconto de Ajuda de Custo, Aumento Salarial (multi-alíquotas)
- `65b10ae` — "feat: revisa verbas de cálculo de grs, férias e inicia revisão de verbas de giefs"
- `4892e40` — "feat: revisa cálculos de giefs e verbas de 13º"
- `a4a6e14` — "feat: revisa verbas de 13o, implementa inss 13o e desconto de ipsemg"
- `d5f4576` — "feat: adiciona lógica de exportar pdf com histórico dos cálculos"
- `172ccef` — "feat: implementa lógica de persistência dos valores dos campos entre troca de verbas e cálculo de licença maternidade, revisão final das regras de negócio iniciais dos cálculos conforme planilha fornecida pela equipe da taxação" (sessão 17/08 — ver seção 13)

---

## 9. Padrão para criar novas calculadoras

1. Criar classe em `calculadoras/` estendendo `CalculadoraVerba`
2. Implementar `descricao_formula`, `campos_necessarios`, `calcular()`
3. Importar em `calculadoras/__init__.py`
4. Registrar em `calculadoras/factory.py`
5. Adicionar campos em `ui/config.py` (se forem novos)
6. Adicionar defaults e renderização em `ui/selecao_verba.py`

---

## 10. Plano de desenvolvimento — próxima sessão

> **Data:** 07/03/2026
> **Objetivo:** Revisar o cálculo do INSS sobre o 13º Salário e commitar pendências.

### 10.1 ✅ Concluído em 05/03 — Nova verba GRS — 13º Salário

- `calculadoras/grs_13.py` criada
- Registrada em `factory.py`, `__init__.py` e `data/tabelas.json` (código 3171)
- Competência exibe apenas ano

### 10.2 ✅ Concluído em 05/03 — Migração dos parsers GRS

- `grs_desconto_horas.py`, `ferias_indenizadas.py`, `ferias_terco.py`: `_parser_nivel_grs` local removido, agora usam `ProvedorDadosFhemig.obter_valor_grs(grs_risco)` diretamente
- ✅ Todos os `_parser_nivel_grs` foram eliminados do projeto

### 10.3 ✅ Concluído em 05/03 — Renomeações de campos

- `valor_base` → `valor_giefs` (GIEFS — Dias e GIEFS — Meses); busca no histórico removida
- `valor_base_desconto` → `valor_ajuda_custo` (Desconto de Ajuda de Custo) + pré-preenchimento do histórico

### 10.4 ✅ Concluído em 06/03 — Revisão verbas de GIEFS

- **GIEFS — Meses**: simplificada para **campo único de valor** (fórmula `Valor GIEFS ÷ 6 × Parcelas` → `Valor total da GIEFS para o período`)
- **Correção de renderização**: verba renomeada `"GIEFS — Meses (parcelas)"` → `"GIEFS — Meses"` no JSON
- **Arquivo `giefs_ferias.py` → `giefs_terco_ferias.py`**: renomeado, classe `CalculadoraGIEFSTercoFerias`

### 10.5 ✅ Concluído em 06/03 — Revisão das verbas de 13º

Usuário revisou as fórmulas de:
- **13º Salário** ✓
- **GIEFS — 13º Salário** ✓
- **Piso Enfermagem — 13º Salário** ✓
- **GRS — 13º Salário** ✓

Todas **validadas** conforme a área competente.

### 10.6 ✅ Concluído — INSS sobre o 13º Salário (validado)

**Fórmula confirmada:** `(13º + GIEFS 13º) × Alíquota − Dedução (tabela progressiva)`

**Decisão:** a base é **somente** `13º + GIEFS 13º`. **GRS 13º e Piso 13º NÃO entram** na base (conforme spec da área).

**Campos:** `valor_13_salario` e `giefs_13_salario` (pré-preenchidos via histórico), `ano_referencia` (selectbox 2024-2026).

**Exemplo validado:** `1010,95 + 64,04 = 1074,99` → faixa 7,5% → **80,62** (tabela progressiva; `ano_referencia: int`, convertido com `str()` na borda).

### 10.7 🟡 Aumento Salarial — cálculo combinado "2024 + 2026"

- Aguardando confirmação da área se será **composto** (`base × 1,0462 × 1,054`)
- Se confirmado, adicionar opção "2024 + 2026" no selectbox e lógica de múltiplas alíquotas

### 10.8 ✅ Concluído — Desconto de IPSEMG (3,2%)

| Verba | Código | Tipo | Fórmula |
|---|---|---|---|
| Desconto de IPSEMG (3,2%) | 7700 | Desconto | (Venc + Grat. Fim Sem. + Ab. Emerg. + GIEFS + Ad. Noturno + GRS + Ad. Desemp. + 13º) × 3,2% |

Base de incidência montada a partir dos campos dos componentes (com pré-preenchimento do histórico/cabeçalho para os campos exceto GIEFS e GRS, que ficam com default/manual). Exemplo confirmado: 20,55 × 0,032 = 0,66.

---

## 11. Próximos passos (pendências em aberto)

> Consolidação do que segue em aberto, com referência às seções detalhadas. Itens em `🟡` dependem de confirmação da área.

### 11.1 Desenvolvimento

1. **Exportação PDF (ver 4.2)** — Implementar `utils/exportador_pdf.py`, extraindo o `gerar_pdf()` do `app.py` (linhas 141-273) e integrar à UI modular (exportar resultado/histórico).
2. **Remover duplicação de dados (ver 4.3)** — Quando `app.py` for descontinuado, remover `TABELA_CARGOS`, `TABELA_INSS`, `VERBAS_META` duplicados e passar a usar exclusivamente `data/tabelas.json`.
3. **Aumento Salarial combinado (ver 10.7 🟡)** — Aguardando confirmação da área se o cálculo "2024 + 2026" será **composto** (`base × 1,0462 × 1,054`). Se confirmado, adicionar opção "2024 + 2026" no selectbox de `ano_referencia` e a lógica de múltiplas alíquotas.

### 11.2 Decisões de regra de negócio em aberto (ver `duvidas.md` e seção 6)

- **Abono Emergência**: é valor fixo (R$ 150)?
- **INSS Mensal**: base atualmente usa **apenas o `vencimento_basico`**; definir se deve usar a base completa de remuneração (como no legado)
- **Piso Enfermagem**: o valor é fixo? faz sentido puxar o valor automaticamente (carreira PENF) ou manter campo aberto?
- **Desconto de Ajuda de Custo**: confirmar se é do **"Custeio Alimentação"**
- **Faltas/atrasos**: o atraso (horas/dias) afeta o campo GRS considerado na fórmula?
- **GIEFS — Meses**: confirmar a fórmula (não localizada na planilha)

### 11.3 Encerramento da sessão

- **Commit do trabalho da sessão atual** (ainda não commitado — ver seção 8)
- **Revisão final** da versão modular em relação ao `app.py` legado antes de descontinuá-lo
---

## 12. Plano de desenvolvimento — sessão 14/08

> **Sessão:** correção do pré-preenchimento do histórico + implementação do PDF + planejamento da persistência de campos manuais.
> **Status:** trabalho em andamento — alguns itens concluídos, outros pendentes (ver marcadores ✅/🟡).

### 12.1 ✅ Concluído — Correção do pré-preenchimento (bug do histórico)

**Problema:** ao trocar de verba, campos que vêm do histórico (adicional noturno, grat. final de semana, 13º, GIEFS 13º, ajuda de custo) não voltavam para o valor do cálculo anterior — mantinham o valor editado manualmente em outra verba (ex.: editar "Adicional Noturno" no 13º e ver esse valor no IPSEMG em vez do histórico).

**Causa raiz:** widgets sem `key` explícita tinham chave automática baseada no rótulo; o Streamlit reutilizava o estado persistido e ignorava o default `value`, e **apaga o estado de widgets não renderizados** numa execução (confirmado via debug).

**Solução aplicada em `ui/selecao_verba.py`:**
- Cada campo passou a receber uma `campo_key` explícita:
  - **Campos do histórico** (5): `key = "{verba_nonce}::{campo}"` → o nonce muda a cada troca de verba, o widget é tratado como novo e o default do histórico é reaplicado.
  - **Campos manuais** (vencimento, GIEFS, dias, GRS, etc.): `key = "in::{campo}"` → mantém o valor digitado enquanto o widget for renderizado entre verbas.

**Validação (AppTest):**
| Cenário | Resultado |
|---|---|
| Histórico reseta na troca (adicional no IPSEMG volta pro histórico) | ✅ |
| GRS persiste entre verbas que o usam (IPSEMG → 13º) | ✅ |
| **GIEFS/dias persiste após passar por verba não relacionada (GIEFS → 13º → GIEFS)** | ❌ **PENDENTE** (requer mecanismo `mem`, ver 12.3) |

### 12.2 ✅ Concluído — Exportação de PDF (`utils/exportador_pdf.py`)

- Classe **`GeradorPDF`** implementada no layout do `PDFGenerator` de outra aplicação.
- Estrutura: `BaseDocTemplate` + `PageTemplate` (1ª página com logo, demais sem), cor institucional `#108da5`, seções "Dados do Servidor", "Verbas Calculadas" (com totais), "Memória de Cálculo" e "Observações", rodapé com data/aviso.
- Logo: `assets/cabecalho_pdf.png` (desenhado só se o arquivo existir).
- Integração: botão **"📄 Gerar PDF"** em `_render_historico` (`st.download_button`); `GeradorPDF` exportado pelo pacote `utils`.

### 12.3 ✅ Resolvido (17/08) — Persistência de campos manuais

**Resolução:** em vez do mecanismo `mem::{campo}` descrito abaixo, a persistência foi implementada via o dicionário `st.session_state["valores_digitados"]` (`persistidos`), já usado como fallback em todo o bloco de defaults de `_render_calculadora`. Cada campo grava seu valor em `persistidos[campo] = valores[campo]` ao final de cada iteração do loop (ver 2.4 — "Cabeçalho volta a 'irradiar'..."), sobrevivendo à troca de verba (diferente do estado de widget, que o Streamlit apaga quando o campo não é renderizado). Resolve o mesmo problema descrito no critério de aceite abaixo.

> Plano original (histórico, não implementado literalmente — mantido como referência):

**Contexto:** descoberto (via debug/`AppTest`) que o **Streamlit apaga o estado de widgets não renderizados** — `in::valor_giefs` vira `<nao existe>` ao passar pelo 13º. Por isso, a chave `in::...` não garante persistência quando o campo some de uma verba intermediária.

**Plano (a implementar):** persistir o valor dos campos manuais em chave própria (dado nosso, não de widget — o Streamlit não apaga):
1. **Gravar:** ao renderizar cada campo manual, gravar o retorno do widget em `st.session_state[f"mem::{campo}"]` (ou usar callback `on_change`).
2. **Ler:** ao renderizar, usar `value = st.session_state.get(f"mem::{campo}", valor_default)` como default.
3. **Selectbox (GRS, ano, carga):** guardar a string selecionada em `mem`; ao voltar, recomputar o `index` (com fallback pro default se a opção não existir mais — caso do "Não faz jus").
4. **Campos do histórico continuam com o nonce** (reset na troca) — convivem sem conflito.

**Critério de aceite (AppTest):** GIEFS — Dias digita 500 → vai ao 13º → volta → campo GIEFS deve mostrar **500** (hoje volta a 0).

### 12.4 ✅ Commitado
- Trabalho da sessão 14/08 commitado em `d5f4576` ("feat: adiciona lógica de exportar pdf com histórico dos cálculos") e commits seguintes — ver seção 8.

---

## 13. Plano de desenvolvimento — sessão 17/08

> **Sessão:** correção de bugs de persistência/comparação em `ui/selecao_verba.py`, implementação da verba **Licença Maternidade** e revisão final das regras de negócio conforme planilha da equipe de taxação. Trabalho **commitado** em `172ccef` (ver seção 8).

### 13.1 ✅ Concluído — ver seção 2.4 e 3.16
- Fallback `0.0`/`0` do `else` genérico de defaults conforme `tipo` (`moeda` vs. demais)
- Cabeçalho volta a "irradiar" para `vencimento_basico`/`carga_horaria_mensal`/`valor_base_aumento` ao trocar de servidor, mantendo edição manual entre trocas de verba
- Correção de 2 bugs de comparação (`campo == (tupla)` sempre falso; `campo in ("ad_desempenho")` sem vírgula)
- Reordenação de verbas no selectbox (`data/tabelas.json`): "Aumento Salarial" movida para logo após "Hora Extra"
- Nova verba **Licença Maternidade** implementada e validada (4232,07 + 371,91 + 180,00 + 0,00 = 4783,98)

### 13.2 🟡 Plano para amanhã

1. **Deploy** — gerar a URL pública do Streamlit (Streamlit Community Cloud ou equivalente) para a aplicação.
2. **Merge para `main`** — dar merge da branch `galhozinho-iza` (branch de trabalho atual) na `main`.
3. **Dúvida a esclarecer com a área — INSS Mensal e INSS sobre 13º:**
   - Quais verbas efetivamente entram na base de cálculo do INSS Mensal? (ver dúvida já registrada na seção 6/11.2 — hoje a base usa só `vencimento_basico`)
   - Confirmar mais uma vez se a base do INSS sobre 13º (`13º + GIEFS 13º`, já validada em 10.6) está correta, ou se há algo a revisar.
4. **Melhorias a implementar:**
   - **GRS no histórico:** para as verbas de GRS, exibir no nome da linha da tabela do histórico se é "Risco Alto" ou "Risco Médio" (hoje o histórico mostra só o nome da verba, sem essa distinção) — provavelmente ajustar `nome_verba_historico` em `_render_calculadora` (`ui/selecao_verba.py`, por analogia ao tratamento já existente para "Aumento Salarial (2024)"/"Aumento Salarial (2026)").
   - **Busca de dados do servidor pelo MASP:** trazer/preencher automaticamente os dados do servidor a partir do MASP informado (hoje o formulário em `ui/form_servidor.py` não faz essa busca — precisa avaliar se há fonte de dados disponível para isso, ex: nova tabela em `tabelas.json` ou integração externa).
5. **Encaminhar e-mail para a área** solicitando validação e testes para homologação da ferramenta (após os itens acima, ou em paralelo, conforme prioridade).

---

## 14. Plano de desenvolvimento — sessão 18/08

> **Sessão:** revisão da base de cálculo do INSS Mensal, conforme resposta da área de taxação (ver dúvida da seção 13.2, item 3).

### 14.1 ✅ Concluído — Base do INSS Mensal ampliada (residual)

**Resposta da área:** entram na base do INSS Mensal **todas as verbas de Vantagem já calculadas**, **exceto Ajuda de Custo**. As verbas de 13º (13º Salário, GIEFS 13º, Piso 13º, GRS 13º) **não** entram aqui — pelo mesmo raciocínio, elas entram é na base do **INSS sobre 13º Salário** (ver pendência 4.6).

**Abordagem implementada:** em vez de um campo por verba (chegou a ser cogitado e descartado por ficar com campos demais), a base usa um **campo único somado automaticamente** a partir do histórico:

```python
NOMES_EXCLUIDOS_INSS = {
    "Ajuda de Custo Mensal",
    "13º Salário", "GIEFS — 13º Salário",
    "Piso Enfermagem — 13º Salário", "GRS — 13º Salário",
}
valor_outras_vantagens = sum(
    item["valor"] for item in historico
    if item.get("tipo") == "Vantagem" and item.get("nome_verba") not in NOMES_EXCLUIDOS_INSS
)
```

- Campo `valor_outras_vantagens` (novo em `ui/config.py`/`ui/selecao_verba.py`): pré-preenchido com essa soma, mas continua **editável**.
- Campo `outras_verbas` (novo): manual, default `0.0`, sem pré-preenchimento — resguardo para vantagens que a área possa ter esquecido de mapear como verba própria na aplicação.
- **Fórmula:** `Base = vencimento_basico + valor_outras_vantagens + outras_verbas` → tabela progressiva do INSS aplicada sobre essa base (lógica de faixas inalterada).
- **Vantagem da abordagem residual:** soma automaticamente **todas as ocorrências** de cada verba no histórico (não só a mais recente) — resolve por construção a dúvida que existia sobre "somar tudo vs. valor mais recente". Também resolve o caso do "Aumento Salarial" (nome no histórico vem com sufixo de ano, ex. `"Aumento Salarial (2026)"`) sem precisar de lógica de prefixo, já que a soma só filtra por `tipo` e nomes excluídos explícitos.
- **Arquivos alterados:** `calculadoras/inss_mensal.py` (fórmula reescrita), `ui/config.py` (2 campos novos), `ui/selecao_verba.py` (bloco de default para `valor_outras_vantagens`).
- Nenhuma verba de **Desconto** entra na base (natural, já que a soma filtra só `tipo == "Vantagem"`).

**Limitação conhecida (ver seção 6):** a soma não filtra por competência (mês/ano) — soma todo o histórico da sessão, independente do período de cada lançamento. Fica como pendência para quando a área confirmar se isso é necessário.

### 14.2 🟡 Pendências geradas nesta sessão

- Ver seção 4.6: expandir a base do **INSS sobre 13º Salário** para incluir Piso 13º e GRS 13º (mesmo raciocínio, ainda não implementado).
- Ver seção 6: confirmar com a área se `valor_outras_vantagens` deve filtrar por competência.
- Ver seção 6: se o cálculo combinado "Aumento Salarial 2024+2026" vier a ser composto (pendência 10.7), revisar se a soma simples de `valor_outras_vantagens` ainda está correta nesse cenário.

### 14.3 ✅ Concluído — Identidade visual

- **`main.py`**: `st.set_page_config` atualizado — `page_title="Calculadora de Verbas - Fhemig"` e `page_icon="assets/icone.png"` (favicon na aba do navegador).
- **`ui/cabecalho.py`**: adicionada a logo institucional `assets/LogoFhemig.png` no topo da página, ao lado do título (`st.columns` com `vertical_alignment="center"`).
- Novos arquivos de imagem em `assets/`: `icone.png` (favicon) e `LogoFhemig.png` (logo do cabeçalho) — além do já existente `cabecalho_pdf.png` (logo do PDF).

### 14.4 ✅ Concluído — Remoção do `app.py` legado

- Ver seção 4.3 (resolvida). `app.py` saiu da raiz e foi arquivado em `old/app_old.py`; `main.py` é agora o único entrypoint.

### 14.5 ✅ Concluído (18/08) — Deploy no Streamlit Community Cloud

Pendência da seção 13.2 (itens 1 e 2) **executada**:

- Merge de `galhozinho-iza` → `main` feito diretamente no GitHub; branch `galhozinho-iza` excluída (local e remota) após o merge.
- Deploy realizado no [share.streamlit.io](https://share.streamlit.io) apontando pra `main` / `main.py`.
- **Obstáculo encontrado:** erro "You do not have access to this app or it does not exist" ao tentar deployar — causa raiz foi o **GitHub App do Streamlit não estar instalado na organização `fhemig-projetos`** (só na conta pessoal). Resolvido instalando/configurando o app em `github.com/settings/installations` (ou pelo link de gerenciamento de acesso dentro do próprio Streamlit Cloud) e liberando o repositório `calculadora-verbas-fhemig` para a org.
- Mesmo após corrigir a instalação, o deploy só emplacou **colando a URL completa do repositório manualmente** no formulário do Streamlit Cloud (o seletor de repositório/organização não estava listando o repo, provavelmente por cache do dropdown).
- **Local:** branch `galhozinho-iza` local também apagada após confirmar (`git merge-base --is-ancestor`) que estava 100% contida em `origin/main`; `main` local atualizado via `git pull`.

### 14.6 🟡 Novas pendências identificadas pós-deploy (18/08)

Levantadas pelo usuário após o app já publicado — ver detalhes em 4.7 a 4.10:
1. ✅ Substituir os códigos placeholder/incorretos das verbas em `data/tabelas.json` pelos códigos oficiais (4.7) — **10 de ~20 códigos aplicados em 19/08**, restante aguardando confirmação da área.
2. Preenchimento automático dos dados do servidor no cabeçalho a partir do MASP (4.8).
3. ✅ Incluir Data Fim Efetiva na tabela "Dados do Servidor" do PDF exportado (4.9) — resolvido em 19/08.
4. ✅ Ampliar o intervalo de anos selecionáveis em Data de Admissão e Data Fim Efetiva (4.10) — resolvido em 19/08.

### 14.7 ✅ Concluído (19/08) — README.md atualizado

- Entrypoint corrigido para `main.py` (antes mandava rodar `app.py`, já removido).
- Lista das 24 verbas (na época; hoje são 71 registradas) com nomes atuais (antes faltavam Piso 13º, GRS 13º, GRS — Meses, Licença Maternidade).
- Nova seção com o link da aplicação publicada: `https://calculadora-verbas-fhemig.streamlit.app/`.
- Instalação via `pip install -r requirements.txt` (antes só mandava instalar `streamlit`).
- Seção "Próximos passos" desatualizada substituída por ponteiro para `contexto.md`/`duvidas.md`.

---

## 15. Plano de desenvolvimento — sessão 24/08

> **Sessão:** integração com Supabase para popular e consultar dados funcionais dos servidores, com pré-preenchimento automático do cabeçalho a partir de MASP + Nº de Admissão. Trabalho **não commitado ainda** nesta sessão.

### 15.1 ✅ Concluído — Script de importação para o Supabase (`scripts/populate_servidores.py`)

- Novo script (fora do pacote da aplicação) que lê `data/dados_funcionais_calculadora_verbas.csv` e faz `upsert` em lotes de 500 na tabela `servidores` do Supabase, usando `masp_admissao` como chave de conflito.
- **Bug encontrado e corrigido:** 45 valores duplicados de `masp_admissao` no CSV (2904 linhas → 2859 únicas) faziam o `upsert` falhar com `ON CONFLICT DO UPDATE command cannot affect row a second time`. Resolvido deduplicando via `{r["masp_admissao"]: r for r in registros}` antes do upsert (mantém a última ocorrência de cada). Detalhes e a pendência de confirmação com a área de extração de dados em 4.11.
- Requer `.streamlit/secrets_admin.toml` (ou `secrets.toml`, dependendo da versão) com a seção `[supabase_admin]` (`url`, `key`) — **não versionado** (fora do git).
- Executado com sucesso: **2859 registros** importados para a tabela `servidores`.

### 15.2 ✅ Concluído — Pré-preenchimento do cabeçalho via Supabase

**Novo arquivo:** `data/provedor_servidores.py` — classe `ProvedorServidoresSupabase`, seguindo o mesmo padrão de `ProvedorDadosFhemig` (namespace estático), mas para dados externos (Supabase) em vez do JSON local:
- `_cliente()` (função de módulo, `@st.cache_resource`) — cria e cacheia o cliente Supabase a partir de `st.secrets["supabase_admin"]`.
- `buscar_servidor(masp, numero_admissao)` (`@st.cache_data`) — consulta `servidores` filtrando por `masp` + `numero_admissao` (`.eq(...).eq(...).limit(1)`), com `try/except` pra não quebrar o app em caso de falha de rede (mostra `st.warning` e retorna `None`).
- **Conversão de nível romano→arábico:** o campo `nivel` vem em algarismo romano no Supabase (`"I"` a `"VI"`, confirmado por consulta — ver `NIVEL_ROMANO_PARA_ARABICO`), mas `tabela_cargos` (`data/tabelas.json`) usa arábico (`"1"` a `"4"`). Sem essa conversão, a busca local de cargo (`ProvedorDadosFhemig.buscar_cargo`) nunca encontraria nada para dados reais vindos do Supabase — corrigido na fonte, dentro de `buscar_servidor`.
- Registrado em `data/__init__.py` e adicionado `supabase>=2.0.0` ao `requirements.txt`.

**`ui/form_servidor.py` reestruturado:**
- Ordem dos campos do cabeçalho mudou de **Nome → MASP → Admissão** para **MASP → Nº de Admissão → Nome** (decisão do usuário) — a busca acontece assim que os dois primeiros estão preenchidos, e o Nome (junto com os demais campos) já vem pré-preenchido quando o widget de Nome é renderizado.
- Gatilho da busca: **automático** (mesmo padrão já usado pela busca de cargo local), não por botão — decisão explícita do usuário, com cache (`st.cache_data`) evitando reconsultas repetidas pra mesma combinação MASP+Admissão.
- Quando encontrado: preenche `nome`, `dt_admissao`, `dt_fim_efetiva` (convertidas de string ISO via `datetime.date.fromisoformat`), `cargo_classe` (de `cod_carreira`), `cargo_nivel`, `cargo_grau` e `ch_semanal` (de `carga_horaria`) — disparando em cascata a busca local de cargo já existente (`ProvedorDadosFhemig.buscar_cargo`), que por sua vez preenche o vencimento básico.
- Quando não encontrado: `st.info` avisando, campos ficam livres para preenchimento manual (comportamento idêntico ao já existente para cargo não encontrado).
- **Simplificação do usuário:** consolidada a checagem `if ds["masp"] and ds["admissao"]:` (antes duplicada — uma vez pra disparar a busca, outra pra decidir qual mensagem mostrar) num único bloco, fundindo a exibição de `st.success`/`st.info` dentro do próprio bloco de busca — mais simples que a alternativa cogitada (variável `busca_realizada`).
- Testado end-to-end no navegador (Playwright) nos dois caminhos (encontrado / não encontrado), sem erros de console.

### 15.3 ✅ Concluído — Carga Horária Semanal/Mensal viraram campos livres

Ver detalhamento completo em 4.12. Resumo: `selectbox` com opções fixas (que não cobriam todos os valores reais da base: 12h, 24h, 60h além de 30h/40h) foi substituído por `number_input` livre em `ui/form_servidor.py`, e o campo espelho `carga_horaria_mensal` em `ui/selecao_verba.py` teve seu bloco especial de `selectbox` removido, caindo no `number_input` genérico já usado por `vencimento_basico`.

### 15.4 🟡 Pendências geradas nesta sessão

1. **Configurar secrets do Supabase no Streamlit Cloud** antes do deploy dessa funcionalidade (ver 4.13) — hoje só funciona localmente.
2. **Confirmar correção do bug de reset de campos ao digitar duas buscas seguidas** (ver 4.14) — corrigido via `key=` explícita, mas não confirmado em uso real.
3. **Confirmar com a área de extração de dados** a unicidade de `masp_admissao` (ver 4.11) e os valores válidos de carga horária (ver 4.12).
4. `calculadoras/faltas_horas.py` sem proteção contra divisão por zero em `carga_horaria_mensal` (ver 4.12) — não corrigido, só identificado.
5. Avaliar se `app_hem.py` (app de teste na raiz, criado para testar deploy de múltiplos apps no mesmo repo) ainda é necessário ou pode ser removido (ver 4.13).
6. `teste_supabase.py` (raiz do repo, não commitado) parece ser um script exploratório do usuário para testar a conexão com Supabase — avaliar se deve ser movido para `scripts/`, formalizado, ou descartado antes do commit.

## 16. Plano de desenvolvimento — sessão 01-02/09

> **Sessão:** sistema de login (tabela própria, sem Supabase Auth) + sessão persistente via cookie, na branch **`feature/login-persistencia-historico`** (criada a partir do `main` nesta sessão — ver 16.5). Objetivo maior por trás disso: permitir manutenção de valores preenchidos e histórico por usuário (login é o meio, não o fim — a persistência do histórico em si ainda não foi implementada, ver 16.6).

### 16.1 ✅ Concluído — Decisão de arquitetura: tabela própria em vez de Supabase Auth ou `st.login()`

- Avaliadas 3 rotas: (A) Supabase Auth (`auth.users`, gerenciado pelo Supabase), (B) `st.login()` nativo do Streamlit (OIDC, exige provedor de identidade externo tipo Google/Microsoft), (C) tabela própria (`usuarios`) no mesmo Postgres do Supabase, com hash de senha calculado em Python.
- **Escolhida a rota C**, motivado por um plano futuro de migração do banco para MySQL — tanto Supabase Auth quanto RLS são features proprietárias do Supabase/Postgres, sem equivalente direto fora dele; uma tabela simples + hash em Python (bcrypt) é portável pra qualquer banco relacional sem reescrever a lógica de autenticação.
- **Nota de arquitetura registrada:** como o app usa (hoje, em dev) a chave `service-role` do Supabase — que ignora RLS completamente — e em produção usará uma chave *publishable* (anon), o isolamento de dados por usuário (histórico, etc.) precisa ser feito **manualmente no código** (`.eq("usuario_id", ...)`), independente da rota escolhida — RLS só filtraria automaticamem se o app usasse o JWT de sessão do próprio Supabase Auth, o que não é o caso na rota C.

### 16.2 ✅ Concluído — Tabela `usuarios`

```sql
create table public.usuarios (
    id bigint generated always as identity primary key,
    email text not null unique,
    senha_hash text not null,
    nome text not null,
    unidade text,
    ativo boolean not null default true,
    criado_em timestamptz not null default now()
);
```
- `unidade` (texto livre, opcional): coluna só informativa por decisão do usuário — não filtra/agrupa nada hoje. Se algum dia precisar filtrar por unidade, vale revisitar como tabela `unidades` separada (FK) pra evitar inconsistência de grafia.
- E-mail é normalizado (`strip().lower()`) só do lado do código (`data/provedor_usuarios.py`), não no banco — `unique` do Postgres é case-sensitive.
- **SQL rodado manualmente pelo usuário no Supabase** (não versionado como migration formal — sem ferramenta de migração no projeto ainda).

### 16.3 ✅ Concluído — `data/provedor_usuarios.py` (novo arquivo, classe `ProvedorUsuarios`)

Segue o mesmo padrão dos outros provedores (`_cliente()` cacheado via `@st.cache_resource`, lendo `st.secrets["supabase_admin"]`):
- **`gerar_hash(senha)`** — `bcrypt.hashpw(..., bcrypt.gensalt())`. Uso: só em criação/reset de usuário (ainda não existe um script formal pra isso — ver pendência 16.6).
- **`autenticar(email, senha)`** — busca por e-mail normalizado + `ativo=True` já filtrado na query (não distingue "e-mail não existe" de "senha errada" na resposta, evita user enumeration), confere com `bcrypt.checkpw` (com `try/except ValueError` pra hash corrompido), remove `senha_hash` do dicionário antes de retornar. **Não usa `@st.cache_data`** (diferente dos outros provedores) — cachear autenticação permitiria login com senha revogada até o cache expirar.
- **`criar_sessao(usuario_id, validade_horas=1)`** — gera token opaco via `secrets.token_urlsafe(32)`, insere na tabela `sessoes` (ver 16.4) com `expira_em`.
- **`validar_sessao(token)`** — busca a sessão com *embedding* do Supabase (`.select("expira_em, usuarios(id, email, nome, unidade, ativo)")`, aproveitando a FK `sessoes.usuario_id → usuarios.id` num select só). Retorna `None` se token não existe, expirou, ou usuário foi desativado depois de a sessão ter sido criada. **Limpeza "de passagem":** se encontra uma sessão expirada, já deleta a linha antes de retornar `None` (não cobre sessões nunca mais consultadas — ver pendência 4.18, `pg_cron`).
- **`encerrar_sessao(token)`** — deleta a linha da sessão (usado no logout; mata a sessão no banco, não só o cookie local).
- Dependência nova: `bcrypt>=4.0.0` (`requirements.txt`).

### 16.4 ✅ Concluído — Tabela `sessoes`

```sql
create table public.sessoes (
    token text primary key,
    usuario_id bigint not null references public.usuarios(id) on delete cascade,
    expira_em timestamptz not null,
    criado_em timestamptz not null default now()
);
```
`token` como chave primária (não um `id` sequencial) porque é ele mesmo que é buscado — precisa ser imprevisível, diferente de um id incremental. `on delete cascade`: remover um usuário já limpa as sessões dele.

### 16.5 ✅ Concluído — `ui/login.py` (novo) + gate em `app.py` + branch dedicada

- **Branch `feature/login-persistencia-historico`** criada a partir do `main` nesta sessão, especificamente para não influenciar o app já publicado no Streamlit Cloud. **Achado importante:** o commit `3ca5b9a` ("implementa provedor_usuarios", de uma sessão anterior) já estava no `main` **e já tinha sido empurrado pro `origin/main`** antes desta sessão começar — decisão do usuário foi deixar como está (é código morto hoje, nada no `main` atual chama essas funções), em vez de reescrever histórico já publicado.
- **`ui/login.py`** — classe `Login`, mesmo padrão dos outros componentes de `ui/`:
  - `__init__`: inicializa `session_state["usuario_logado"]`, instancia `CookieController()` (lib `streamlit-cookies-controller`, nova dependência), e chama `_restaurar_sessao()` se ainda não autenticado.
  - `_restaurar_sessao()`: lê o cookie `token_sessao`, valida via `ProvedorUsuarios.validar_sessao`, restaura `usuario_logado` — é isso que mantém o login após F5 (que por padrão zera `st.session_state`).
  - `autenticado()`, `render_formulario()` (form de e-mail/senha), `render_logout()` (mostra "Logado como X" + botão "Sair").
- **`app.py`**: portão simples — se não autenticado, mostra só cabeçalho + login e `st.stop()`; se autenticado, segue o fluxo normal (form servidor + seleção de verba), com `render_logout()` visível.
- **Validade da sessão:** `VALIDADE_SESSAO_HORAS = 1` (decisão do usuário — inicialmente cogitado 7 dias no plano, reduzido pra 1 hora).

### 16.6 🐛 Dois bugs de corrida (race condition) encontrados e corrigidos — leitura/escrita assíncrona de cookie

`streamlit-cookies-controller` lê/escreve cookies via componente customizado (JS no navegador) de forma **assíncrona** — o valor só fica disponível pro Python numa rodada *seguinte* à que disparou a leitura/escrita, nunca na mesma execução do script.
1. **Escrita (bug real, confirmado via DevTools — cookie `token_sessao` não aparecia após login):** `self._cookies.set(...)` seguido de `st.rerun()` imediato não dava tempo do JS executar `document.cookie = ...` antes da tela mudar. Corrigido com `time.sleep(0.3)` entre o `.set()`/`.remove()` e o `st.rerun()`, em `render_formulario` e `render_logout`.
2. **Leitura (defensivo, não isolado/confirmado como causa raiz de sintoma real — ver nota abaixo):** logo após F5, a primeira leitura de `self._cookies.getAll()` vem vazia mesmo com o cookie existindo de verdade (round-trip ainda não completou). Mitigado em `_restaurar_sessao` com uma espera + `st.rerun()` guardado por uma flag em `session_state` (evita loop infinito).
- **Nota em aberto:** o bug confirmado por evidência (DevTools) foi o da escrita; a mitigação de leitura foi adicionada de forma defensiva, sem isolar se o Streamlit já resolveria isso sozinho via seu próprio mecanismo de rerun automático em widgets com `key=`. Não testado em isolamento — fica como possível simplificação futura, se alguém quiser confirmar removendo o bloco e testando o F5 sem ele.

### 16.7 🟡 Pendências geradas nesta sessão

1. **Script de criação de usuários** — hoje não existe nenhuma forma de inserir um usuário na tabela `usuarios` além de fazer manualmente no Supabase (usando `ProvedorUsuarios.gerar_hash(...)` pra gerar o hash certo). Cogitado um script tipo `scripts/populate_servidores.py`, não implementado.
2. **Faxina de sessões órfãs via `pg_cron`** — ver 4.18.
3. **Persistência de fato do histórico por usuário** — o objetivo final por trás do login (ver introdução desta seção). Login funciona, mas `st.session_state["historico"]` (`ui/selecao_verba.py`) continua em memória, não persistido em nenhuma tabela ainda. Também em aberto: se "valores preenchidos" deve incluir o formulário do cabeçalho (`dados_servidor`), não só o histórico de cálculos.
4. **Confirmação em uso real** do fluxo completo (login → F5 → continua logado → Sair → F5 → volta pro login) — testado durante a sessão via DevTools/observação direta, mas sem um teste automatizado (Playwright) cobrindo esse fluxo.
5. **Nota de segurança não tratada:** se em produção a tabela `usuarios` ficar acessível pela chave *publishable* (anon) com RLS habilitado sem policy, a própria consulta de login do app seria bloqueada — precisa decidir entre manter uma chave com mais privilégio só pra essa tabela, ou modelar policies específicas (discutido em conversa, não decidido/implementado).

---

## 17. Plano de desenvolvimento — sessão 09/09

> **Sessão:** fechar a pendência 16.7.1 (criação de usuários) e avaliar autocadastro/reset de senha pela própria aplicação. Trabalho **não commitado ainda** nesta sessão.

### 17.1 🔁 Criado e depois descartado — Script administrativo de gerenciamento de usuários

- Chegou a ser criado `scripts/gerenciar_usuarios.py` (mesmo padrão de `populate_servidores.py`: standalone, sem depender do runtime do Streamlit) com dois comandos via CLI: `criar <email> <nome> [--unidade ...]` e `resetar-senha <email>`.
- **Descartado pelo usuário** logo em seguida (arquivo nunca chegou a ser commitado nem usado de fato) — a criação de usuário já ficou coberta pelo autocadastro no app (ver 17.2), e resetar senha por esse script deixou de ser prioridade nesta sessão.
- Pendência 16.7.1 (script de criação de usuários) **volta a ficar em aberto** — se precisar de um caminho administrativo de criar/resetar usuário fora do app, terá que ser refeito.

### 17.2 ✅ Concluído — Autocadastro pela própria aplicação ("Criar conta")

- **Decisão do usuário:** conta criada por autocadastro já nasce **ativa** (`ativo=True`, default da tabela) — sem fluxo de aprovação manual. **Sem restrição de domínio de e-mail** (aceita qualquer e-mail, não só `@fhemig.mg.gov.br`).
- `data/provedor_usuarios.py`: novo método `criar_usuario(email, senha, nome, unidade)` — checa duplicidade de e-mail, insere com hash da senha, retorna `None` (sucesso) ou mensagem de erro.
- `ui/login.py`: `render_formulario()` agora mostra duas abas (`st.tabs`) — "Entrar" (fluxo antigo, extraído para `_render_login`) e "Criar conta" (`_render_cadastro`, novo: nome, e-mail, unidade opcional, senha + confirmação). Em sucesso, não loga automaticamente — pede pra ir na aba "Entrar".
- Placeholder `"exemplo@fhemig.mg.gov.br"` adicionado nos campos de e-mail (login e cadastro), a pedido do usuário.

### 17.3 🟡 Avaliado e adiado — "Esqueci minha senha" (reset via e-mail)

Chegou a ser **implementado e depois revertido** nesta sessão (tabela `redefinicoes_senha`, `ProvedorUsuarios.solicitar_redefinicao_senha`/`validar_token_redefinicao`/`redefinir_senha`, envio via SMTP com `smtplib`, tela de redefinição em `ui/login.py` acionada por `?token_reset=` na URL). **Usuário decidiu recuar** porque a funcionalidade depende de decisões que não estão sob seu controle sozinho:

1. **Qual serviço de envio de e-mail usar** — SMTP direto (Gmail com "senha de app", Office 365/Outlook institucional, SMTP próprio da FHEMIG) ou uma API de e-mail transacional (SendGrid, Resend, Mailgun, SES). Cada opção tem custo/confiabilidade/setup diferentes.
2. **Credenciais de uma conta de e-mail dedicada** para ser o remetente (`no-reply@...`) — não deveria ser o e-mail pessoal de ninguém.
3. Depende de descobrir se a FHEMIG já tem infraestrutura de e-mail institucional disponível (SMTP corporativo) antes de optar por uma alternativa externa (Gmail/SendGrid/etc.).

**Quando retomar:** o design já foi pensado e pode ser reimplementado rapidamente (a lógica de tokens de redefinição é análoga à de `sessoes`/`criar_sessao`/`validar_sessao`, já existente). Falta só:
- Confirmar com quem de direito na FHEMIG qual canal de e-mail usar.
- Criar a tabela `redefinicoes_senha` (schema: `token` PK, `usuario_id` FK, `expira_em`, `usado`, `criado_em`).
- Preencher a seção `[smtp]` em `.streamlit/secrets.toml` (`host`, `port`, `usuario`, `senha`, `remetente`, `url_base`) — ou trocar `_enviar_email_redefinicao` por uma chamada HTTP à API do serviço escolhido, se não for SMTP.

**Enquanto isso não é decidido**, não há nenhum caminho de reset de senha disponível — nem via app, nem via script administrativo (ver 17.1, descartado). Só resta editar `senha_hash` manualmente no Supabase, usando `ProvedorUsuarios.gerar_hash(...)` pra gerar o valor certo.

### 17.4 ✅ Concluído — Persistência da análise ativa (cabeçalho + histórico) por usuário

Objetivo final por trás de todo o trabalho de login (pendência 16.7.3, agora resolvida): o cabeçalho e o histórico de cálculos deixam de existir só em `st.session_state` e passam a sobreviver a F5/fechar o navegador, por usuário logado.

**Decisões do usuário (escopo):**
- Persiste **cabeçalho (`dados_servidor`) + histórico**, não só o histórico — resolve de vez o problema original que motivou a migração de Streamlit puro pra essa arquitetura com login.
- **Só uma análise ativa por usuário** (não várias análises salvas simultaneamente) — cada nova análise sobrescreve a anterior. Mais simples, sem precisar de tela de "minhas análises salvas".

**Tabela nova (rodar manualmente no Supabase, como as demais):**
```sql
create table public.analises (
    usuario_id bigint primary key references public.usuarios(id) on delete cascade,
    dados_servidor jsonb not null default '{}'::jsonb,
    historico jsonb not null default '[]'::jsonb,
    atualizado_em timestamptz not null default now()
);
```
`usuario_id` como chave primária (não um `id` próprio) é o que garante "só uma análise por usuário" — `salvar` sempre faz `upsert(on_conflict="usuario_id")`.

**Novo arquivo `data/provedor_analises.py`** — classe `ProvedorAnalises`:
- `carregar(usuario_id)`: busca a análise salva, ou `None` se o usuário nunca salvou nada.
- `salvar(usuario_id, dados_servidor, historico)`: upsert; falha silenciosa (não deve travar a aplicação por causa de persistência, já que os dados continuam íntegros em `session_state`).
- `serializar_dados_servidor` / `desserializar_dados_servidor`: `dt_admissao`/`dt_fim_efetiva` são `datetime.date` em memória, mas precisam virar string ISO pra caber em `jsonb` — conversão isolada nesses dois métodos (idem na volta, de string pra `date`).

**`app.py` — integração:**
- Após confirmar `login.autenticado()`, restaura a análise salva **uma única vez por sessão de login** (flag `analise_carregada` em `session_state`) — sem essa guarda, cada rerun sobrescreveria edições em andamento com o que estava salvo no banco.
- Ao final do script (depois de `form_servidor.render()` e `sv.render()`), chama `ProvedorAnalises.salvar(...)` a cada rerun — qualquer edição de campo do cabeçalho ou mudança no histórico (adicionar/remover/limpar) passa por um rerun do Streamlit, então isso garante que o banco fica sempre atualizado sem precisar de hooks espalhados pelo código.

**Bug encontrado e corrigido na mesma sessão — vazamento de estado entre usuários no logout:** sem tratamento, se a Pessoa A fizesse logout e a Pessoa B logasse na mesma aba do navegador, `analise_carregada` continuaria `True` e `dados_servidor`/`historico` ainda em memória seriam da Pessoa A — o próximo `salvar()` sobrescreveria a análise da Pessoa B com os dados da Pessoa A. **Corrigido** em `ui/login.py` (`render_logout`): ao sair, `dados_servidor`, `historico` e `analise_carregada` são removidos de `session_state`, forçando uma carga limpa (do banco ou dos defaults) no próximo login.

**Dois bugs encontrados durante teste real (usuário testou F5 com um MASP "não encontrado" na tabela `servidores`) e corrigidos em `ui/form_servidor.py`:**

1. **Re-busca indevida após restaurar do banco:** `ultima_busca_servidor` (controle que evita repetir a consulta ao Supabase a cada rerun) não fazia parte do que era persistido — um F5 zerava esse controle, e o formulário achava que era uma busca nova, disparava `buscar_servidor` de novo e, não achando nada, **limpava o cabeçalho recém-restaurado**. **Corrigido em `app.py`:** ao restaurar a análise, `ultima_busca_servidor` também é pré-preenchido com o par `(masp, admissao)` restaurado, fazendo o formulário pular a re-busca inteira (consulta **e** preenchimento/limpeza, que estão aninhados no mesmo bloco).
2. **Preenchimento/limpeza rodava em todo rerun, não só na busca nova:** o bloco que decide "encontrado" vs. "não encontrado" ficava fora do `if` que checa se a busca é nova — então ele executava (e limpava os campos) em **qualquer** rerun, mascarado numa sessão contínua só porque os widgets com `key` estável ignoram o `value=` e preservam o que o usuário digitou por trás da limpeza. Num `session_state` fresco (pós-F5) esse "colchão" não existe, e a limpeza aparecia de verdade. **Corrigido:** todo o preenchimento/limpeza foi movido pra **dentro** do `if busca_atual != ultima_busca_servidor:`, rodando só quando há busca nova de fato. O resultado da busca (`servidor_encontrado`) passou a ser guardado dentro do próprio `ds` (não mais solto em `session_state`) — assim a mensagem "✅ encontrado"/"ℹ️ não encontrado" também sobrevive ao F5, lendo o valor real da última busca em vez de resetar pro padrão.

**Testado e confirmado pelo usuário:** fluxo completo de F5 no meio de uma análise com servidor **não encontrado** (dados preenchidos manualmente) — cabeçalho, mensagem e histórico voltam corretos.

**Pendências geradas:**
1. Cenário de **servidor encontrado** (MASP que existe na tabela `servidores`) ainda não testado após F5 — o caminho de código é o mesmo do "não encontrado", mas não foi validado na prática.
2. Cenário de **troca de usuário na mesma aba** (logout da Pessoa A → login da Pessoa B) ainda não testado na prática — só corrigido por leitura de código (ver bug de vazamento acima).
3. Todo rerun do Streamlit dispara um `upsert` no Supabase (mesmo sem mudança de dado) — aceitável para o volume de uso interno esperado, mas fica registrado como possível otimização futura (comparar se o conteúdo mudou antes de gravar) se algum dia o tráfego justificar.

---

## 18. Plano de desenvolvimento — sessão 16/09

> **Sessão:** revisão do fluxo geral do app (didática, sem mudanças) + correção de bug de pré-preenchimento + planejamento do "Esqueci minha senha". Trabalho desta sessão **não commitado ainda**.

### 18.1 ✅ Concluído — Vencimento Básico não atualizava ao trocar Cargo/Nível/Grau/CH sem trocar MASP

Ver detalhamento completo na pendência **4.19** (já atualizada pra ✅ Resolvido). Resumo: `key` do `number_input` de Vencimento Básico (`ui/form_servidor.py`) passou a incluir a combinação de cargo/nível/grau/CH, além do `servidor_nonce` — corrige o campo ficando "travado" no valor da 1ª combinação encontrada quando o usuário edita cargo manualmente sem trocar MASP/Admissão.

### 18.2 🟡 Pendências registradas nesta sessão (sem implementação ainda)

- **4.20** — "Esqueci minha senha" (retomada do desenho da seção 17.3, ver plano detalhado abaixo em 18.3).
- **4.21** — Migrar `tabela_cargos` (hoje só 4 registros locais em `data/tabelas.json`) para o Supabase, no mesmo padrão da tabela `servidores`.
- **4.22** — Modularizar o bloco de restauração da análise salva, hoje embutido direto no `app.py` (linhas ~21-39) — extrair pra um método próprio (ex.: `ProvedorAnalises.restaurar_sessao(usuario_id)`), no padrão de encapsulamento já usado em `Login._restaurar_sessao`.

### 18.3 📋 Plano detalhado — "Esqueci minha senha" (próximo passo, a começar amanhã)

**Decisão do usuário:** usar **Gmail com senha de app** como canal de envio por enquanto (gratuito, limite de ~500 e-mails/dia — bem acima do necessário), com plano de trocar para SMTP institucional da FHEMIG mais adiante. Recomendado usar uma conta Gmail **dedicada** (ex.: `noreply.calculadorafhemig@gmail.com`), não a pessoal, com verificação em duas etapas ativada pra gerar a senha de app.

**1. Tabela nova no Supabase** (rodar manualmente, como as demais):
```sql
create table public.redefinicoes_senha (
    token text primary key,
    usuario_id bigint not null references public.usuarios(id) on delete cascade,
    expira_em timestamptz not null,
    usado boolean not null default false,
    criado_em timestamptz not null default now()
);
```
Mesmo padrão de `sessoes` (token opaco como PK). Validade curta sugerida: **30 minutos**. `usado` impede reaproveitar o mesmo link duas vezes.

**2. Três métodos novos em `data/provedor_usuarios.py`:**
- `solicitar_redefinicao_senha(email)` — busca o usuário pelo e-mail; se existir, gera token (`secrets.token_urlsafe`), insere em `redefinicoes_senha`, chama o envio de e-mail. **Sempre retorna a mesma mensagem genérica**, ache ou não o e-mail — evita user enumeration (mesmo padrão já usado em `autenticar`).
- `validar_token_redefinicao(token)` — confere se o token existe, não expirou e não foi usado.
- `redefinir_senha(token, nova_senha)` — revalida o token, atualiza `senha_hash` do usuário, marca `usado=True`.

**3. Envio de e-mail — função isolada, plugável:**
```python
def _enviar_email_redefinicao(email, token):
    url = f"{st.secrets['app']['url_base']}?token_reset={token}"
    # smtplib.SMTP_SSL("smtp.gmail.com", 465) + login com secrets["smtp"]
```
Isolar essa função é o que vai tornar a troca futura pra SMTP institucional (ou uma API tipo Resend/SendGrid) só uma questão de reescrever essa função sozinha, sem tocar no resto do fluxo.

**4. `secrets.toml`** — novas seções:
```toml
[smtp]
host = "smtp.gmail.com"
port = 465
usuario = "noreply.calculadorafhemig@gmail.com"
senha = "xxxx xxxx xxxx xxxx"  # senha de app, não a senha normal da conta
remetente = "noreply.calculadorafhemig@gmail.com"

[app]
url_base = "https://sua-url.streamlit.app"
```

**5. UI em `ui/login.py`:**
- Aba "Entrar" ganha um link/botão "Esqueci minha senha" → formulário simples (só e-mail) → chama `solicitar_redefinicao_senha`.
- `app.py` (ou o próprio `login.py`) verifica `st.query_params.get("token_reset")` no início — se presente, mostra a tela de "Nova senha" (2 campos: senha + confirmação) em vez do formulário normal de login, chamando `redefinir_senha` ao confirmar.

**Ordem de implementação sugerida (retomar por aqui amanhã):**
1. Criar a tabela `redefinicoes_senha` no Supabase.
2. Implementar os 3 métodos em `provedor_usuarios.py` **sem** e-mail ainda (token exibido no console/tela pra teste manual).
3. Validar o fluxo de token ponta a ponta (solicitar → token válido → redefinir → token não pode ser reusado → token expirado é rejeitado).
4. Só então plugar o envio via Gmail (`secrets.toml` + `smtplib`).
5. Construir a UI (`ui/login.py` + leitura de `?token_reset=` no `app.py`).

---

## 19. Plano de desenvolvimento — sessão 23/09

> **Sessão:** ajuste de ambiente local (secrets do Supabase, autoreload) + correção de bug no cabeçalho + passos 1-3 do plano de "Esqueci minha senha" (seção 18.3). Trabalho desta sessão **não commitado ainda**.

### 19.1 ✅ Concluído — Ambiente local configurado

- Criado `.streamlit/secrets.toml` local (gitignored) com a seção `[supabase_admin]` (url + `service_role` key), obtida em Project Settings → API Keys no painel do Supabase. Sem esse arquivo, o app não conseguia consultar nenhuma tabela.
- `runOnSave` do Streamlit explicado (Settings → Run on save, ou `[server] runOnSave = true` em `.streamlit/config.toml`) para reload automático ao salvar `.py`.

### 19.2 ✅ Concluído — CH Mensal do cabeçalho não atualizava automaticamente

- Mesma causa raiz do bug já documentado e corrigido para o Vencimento Básico (seções 4.14/4.19/18.1): `ui/form_servidor.py` recalculava `ds["ch_mensal"]` corretamente a cada execução, mas o `st.number_input` que o exibe usava `key=f"{nonce}::ch_mensal"` — como o Streamlit ignora `value=` quando a `key` já existe em `session_state`, o campo ficava travado no primeiro valor calculado sob aquele nonce (só voltava a atualizar numa nova busca de servidor, não ao editar CH Semanal manualmente).
- **Corrigido:** `key` do campo passou a incluir `ds["ch_semanal"]` (`f"{nonce}::ch_mensal::{ds['ch_semanal']}"`), forçando o widget a remontar sempre que a CH Semanal mudar — mesmo padrão já usado no Vencimento Básico.

### 19.3 ✅ Concluído — Passos 1-3 do plano de "Esqueci minha senha" (ver seção 18.3)

- **Tabela `redefinicoes_senha`** criada manualmente no Supabase (SQL da seção 18.3, sem alteração).
- **3 métodos novos em `data/provedor_usuarios.py`:**
  - `solicitar_redefinicao_senha(email)` — busca usuário ativo pelo e-mail, gera token (`secrets.token_urlsafe(32)`), grava em `redefinicoes_senha` com validade de 30 min, retorna sempre mensagem genérica (evita user enumeration, mesmo padrão de `autenticar`). **Temporário:** enquanto o SMTP não é plugado (passo 4), o token vai embutido na própria mensagem de retorno (`(DEBUG — token: ...)`) só para permitir teste manual — remover antes de ir pra produção.
  - `validar_token_redefinicao(token)` — checagem pura (sem side effects): existe? não `usado`? não expirado? Retorna o registro ou `None`.
  - `redefinir_senha(token, nova_senha)` — revalida via `validar_token_redefinicao`, atualiza `senha_hash` do usuário (bcrypt) e marca o token como `usado=True`. Retorna `bool`.
- **Validado ponta a ponta** manualmente via script (`solicitar → validar → redefinir → tentar reusar (bloqueado) → login com senha nova (funciona) → token expirado é rejeitado (confirmado ao vivo: token gerado há mais de 30 min falhou em `redefinir_senha`, como esperado)`).

### 19.4 ✅ Concluído (24/09) — Passo 4 do plano (18.3): envio real de e-mail

Ver detalhamento completo na seção 20.

- Demais pendências da sessão de 16/09 (seção 18.2) continuam em aberto: **4.21** (migrar `tabela_cargos` pro Supabase) e **4.22** (modularizar restauração de análise do `app.py`).

---

## 20. Plano de desenvolvimento — sessão 24/09

> **Sessão:** conclusão do passo 4 do plano de "Esqueci minha senha" (envio real via Gmail/SMTP) — incluindo um achado de infraestrutura de rede não previsto no plano original.

### 20.1 ✅ Concluído — Envio real de e-mail via Gmail/SMTP (`data/provedor_usuarios.py`)

- **`secrets.toml` local** ganhou as seções `[smtp]` (host, port, usuario, senha de app, remetente) e `[app]` (`url_base`), conforme desenhado na seção 18.3.
- **Nova função `_enviar_email_redefinicao(email, token)`** — monta o link `{url_base}?token_reset={token}`, envia e-mail em texto puro via `smtplib.SMTP_SSL` + `MIMEText`. Isolada de propósito (trocar por SMTP institucional/API transacional no futuro é só reescrever essa função).
- **`solicitar_redefinicao_senha`** atualizada: removido o retorno de debug com o token embutido (`(DEBUG — token: ...)`); agora chama `_enviar_email_redefinicao` dentro de um `try/except` e **sempre** retorna a mesma mensagem genérica — inclusive em caso de falha no envio (decisão do usuário: não diferenciar "e-mail não cadastrado" de "erro técnico no envio", pelos mesmos motivos de não vazar quais e-mails existem). Falha real fica só num `print` no console do servidor (projeto não tem logging estruturado ainda).

### 20.2 🐛 Achado e resolvido — proxy corporativo (rede PRODEMGE) bloqueava `smtplib`

- **Sintoma:** ao testar o envio pela primeira vez, a chamada travava indefinidamente (sem lançar exceção) até estourar timeout.
- **Diagnóstico:** o ambiente de desenvolvimento local está atrás de um proxy HTTP corporativo obrigatório (`https_proxy` = `http://usuario:senha@proxyint.prodemge.gov.br:8080`). Bibliotecas como `requests`/`httpx` (usadas pelo cliente do Supabase) já leem essa variável de ambiente e usam o proxy automaticamente — mas `smtplib` (biblioteca padrão) não tem esse suporte, e tenta conexão direta, que a rede derruba silenciosamente.
- **Corrigido:** nova função `_conectar_smtp(host, port)` em `provedor_usuarios.py` — se `https_proxy`/`HTTPS_PROXY` não estiver definido no ambiente (caso da produção, Streamlit Cloud), conecta direto, comportamento idêntico a antes. Se estiver definido (caso do dev local nesta rede), abre manualmente um túnel `CONNECT` HTTP até o proxy (mesmo mecanismo usado pelo `curl`), depois envelopa o socket resultante em TLS (`ssl.wrap_socket`) e "enxerta" esse socket já pronto num objeto `smtplib.SMTP_SSL` vazio (via atributo `.sock` + `.getreply()`), em vez de deixar o `smtplib` tentar conectar sozinho.
- **Sub-achado:** a senha do proxy contém um caractere `@`, que chega codificado como `%40` na URL da variável de ambiente. `urlparse` não decodifica isso automaticamente — precisou de `urllib.parse.unquote()` nas credenciais do proxy antes de montar o cabeçalho `Proxy-Authorization`, senão o proxy recusava com `407 authenticationrequired`.
- **Importante para sessões futuras:** esse proxy é específico desta rede/máquina (PRODEMGE) — não deve existir no deploy em produção (Streamlit Cloud), então o caminho de conexão direta (sem túnel) é o que roda lá. Se o envio de e-mail parar de funcionar em produção por algum motivo, **não é esse o código a suspeitar primeiro** (a branch do túnel nem deveria ativar sem a variável de ambiente presente).

### 20.3 ✅ Concluído — Validação ponta a ponta (Parte E do plano)

- Usuário de teste novo criado via autocadastro: `antonio.marcel@fhemig.mg.gov.br` (id 5) — os e-mails de teste anteriores (`xarope@wars.com`, `pdidi@fhemig.mg.gov.br`, `jubileu@fhemig.mg.gov.br`) não eram caixas reais acessíveis para conferir recebimento.
- E-mail de redefinição enviado e **recebido com sucesso**, confirmado visualmente pelo usuário.
- Token do link recebido no e-mail conferido contra o registro gravado em `redefinicoes_senha` — bateu.
- Cenário de falha testado (mock de `_enviar_email_redefinicao` lançando exceção) — confirmado que `solicitar_redefinicao_senha` não propaga o erro, loga no console e retorna a mensagem genérica normalmente.

### 20.4 ✅ Concluído (24/09) — Passo 5 do plano (18.3): UI de "Esqueci minha senha"

Ver detalhamento completo na seção 21. Fecha a pendência 4.20 por completo — fluxo de reset de senha 100% funcional de ponta a ponta pela interface.

- Remover/revisar o usuário de teste `antonio.marcel@fhemig.mg.gov.br` se não for mais necessário (ou manter como conta de teste oficial do projeto).
- Demais pendências da sessão de 16/09 (seção 18.2) continuam em aberto: **4.21** (migrar `tabela_cargos` pro Supabase) e **4.22** (modularizar restauração de análise do `app.py`).

---

## 21. Plano de desenvolvimento — sessão 24/09 (continuação)

> **Sessão:** conclusão do passo 5 do plano de "Esqueci minha senha" (UI em `ui/login.py`) — fecha a pendência 4.20 por completo.

### 21.1 ✅ Concluído — UI de "Esqueci minha senha" (`ui/login.py`)

- **`_render_esqueci_senha`** (novo método, chamado no final de `_render_login`) — um `st.expander("Esqueci minha senha")` na própria aba "Entrar", com um mini-formulário (só e-mail) que chama `ProvedorUsuarios.solicitar_redefinicao_senha(email)` e exibe a mensagem genérica retornada diretamente.
- **`render_formulario`** passou a checar `st.query_params.get("token_reset")` logo no início — se presente (usuário clicou no link do e-mail), pula as abas normais de login/cadastro e chama `_render_nova_senha(token)` em vez disso.
- **`_render_nova_senha`** (novo método) — revalida o token via `validar_token_redefinicao` antes de mostrar qualquer formulário (token inválido/expirado → mensagem de erro + botão que limpa a URL e volta pro login); se válido, mostra formulário de senha + confirmação (mesma regra de mínimo 8 caracteres já usada em `_render_cadastro`), chama `redefinir_senha(token, senha)` ao submeter, e limpa `?token_reset=` da URL (`st.query_params.clear()`) tanto no sucesso quanto ao clicar em "voltar" no caso de erro — evita reprocessar o mesmo token num F5 subsequente.
- `app.py` não precisou de nenhuma alteração — toda a lógica ficou contida em `ui/login.py`, que já era o único ponto de entrada da tela pré-login.

### 21.2 ✅ Concluído — Validação ponta a ponta pela UI

Usuário testou o fluxo completo manualmente pelo navegador: pedido de reset pela aba "Entrar" → e-mail recebido → clique no link → tela "Definir nova senha" exibida corretamente → redefinição → login com a senha nova funcionando. Sem problemas encontrados.

### 21.3 🟡 Limitação conhecida, não tratada (fora de escopo)

- Se o usuário já estiver com sessão válida (cookie) e clicar num link de reset antigo, a tela de reset não aparece — `app.py` só chama `login.render_formulario()` quando `not login.autenticado()`. Cenário considerado raro (reset normalmente é usado justamente por não conseguir logar) e deixado como está por decisão implícita de escopo.

### 21.4 🟡 Pendências para a próxima sessão

- **4.21** — migrar `tabela_cargos` (hoje só 4 registros locais em `data/tabelas.json`) para o Supabase, no mesmo padrão da tabela `servidores`.
- **4.22** — modularizar o bloco de restauração da análise salva, hoje embutido direto no `app.py` — extrair pra um método próprio (ex.: `ProvedorAnalises.restaurar_sessao(usuario_id)`).
- **4.23** — testar o fluxo completo de login/reset de senha em produção (Streamlit Cloud) — inclui configurar os secrets do Supabase lá (seção 4.13) e avaliar a troca da chave `service_role` pela chave **publishable**, com políticas de RLS adequadas.
- **4.24** — implementar ajustes de regras de negócio conforme retorno das unidades (RH/CCPT e demais áreas — ver dúvidas em aberto na seção 6).
- Revisar/remover o usuário de teste `antonio.marcel@fhemig.mg.gov.br` se não for mais necessário.

---

## 22. Plano de desenvolvimento — sessão 25/09

> **Sessão:** início do ciclo de ajustes de regras de negócio a partir do feedback dos usuários da rede Fhemig que testaram a aplicação (pendência 4.24) — inclui remoção de campo e primeira verba nova.

### 22.1 ✅ Concluído — Remoção do Adicional de Desempenho

- **Feedback recebido:** usuária (Luana Cristina da Silva Correa) relatou não conseguir preencher o campo "Adicional de Desempenho" — ele aparecia desabilitado (sempre R$ 0,00) em várias verbas, confundindo os usuários.
- **Causa:** essa verba só existe pra servidores efetivos; a calculadora se destina a contratados, que nunca a recebem — por isso o campo já vinha fixo em 0,0 e desabilitado.
- **Decisão:** em vez de só ocultar o campo (mantendo o valor fixo internamente — "gambiarra"), removido **por completo** de todas as calculadoras que o usavam, já que está fora do escopo atual do projeto.
- Removido de 7 calculadoras (`hora_extra`, `gratificacao_final_semana`, `decimo_terceiro`, `faltas_dias`, `faltas_horas`, `ferias_terco`, `ipsemg`): campo, parâmetro de `calcular`, termo na fórmula, linha na memória de cálculo e menção em `descricao_formula`.
- Removida a entrada `"ad_desempenho"` de `CONFIG_CAMPOS` (`ui/config.py`) e a lógica órfã de campo desabilitado em `ui/selecao_verba.py`.
- Nenhum resultado numérico muda (o termo já era sempre 0.0 na prática).

### 22.2 ✅ Concluído — Nova verba independente "Vencimento Básico — Dias" (2400)

- **Motivação:** algumas verbas hoje só existem como variável de input de outras (ex.: `vencimento_basico` só aparecia embutido em Hora Extra, 13º, etc.), mas na prática o técnico às vezes precisa pagar só essa parcela isoladamente (ex.: pagamento proporcional a X dias trabalhados). Início de uma série de ajustes pra transformar essas variáveis em verbas independentes, registráveis no histórico — uma de cada vez.
- **Implementado:** `calculadoras/vencimento_basico_dias.py` (novo) — fórmula `Venc. Básico ÷ 30 × Dias`, reaproveitando os campos já existentes `vencimento_basico` (pré-preenchido do cabeçalho) e `dias_trabalhados` (já usado por Ajuda de Custo, GRS — Dias e GIEFS — Dias). Registrada em `calculadoras/__init__.py`, `calculadoras/factory.py` e `data/tabelas.json` (código 2400, tipo Vantagem).
- **Nome escolhido:** "Vencimento Básico — Dias", seguindo o padrão já usado por outras verbas fracionadas por dia (GRS — Dias, GIEFS — Dias).
- **Cuidado tomado:** o campo `vencimento_basico` usado como input direto em todas as outras calculadoras continua vindo do cabeçalho normalmente — a nova verba não interfere nesse pré-preenchimento.
- **Risco identificado e não resolvido:** possível dupla contagem do vencimento básico na base da INSS Mensal se as duas verbas forem calculadas na mesma sessão — ver pendência **4.25** (nova) e seção 6.
- **Atualização (02/10):** a verba foi renomeada para "Vencimento Básico — Dias (Atraso)" (2400, Vantagem) e ganhou a contrapartida "Vencimento Básico — Dias (Reposição)" (7400, Desconto — pagamento a maior), com a mesma fórmula e a mesma calculadora. Primeira de uma série de reposições (lista de verbas em atraso × débitos-reposição da unidade): cada vantagem em atraso ganha um desconto de reposição com o código da coluna "Débitos".

### 22.3 ✅ Concluído — Nova verba independente "Abono de Emergência — Dias" (2435)

- Mesmo padrão da 22.2: `calculadoras/abono_emergencia_dias.py` (novo) — fórmula `Abono de Emergência ÷ 30 × Dias`, reaproveitando `abono_emergencia` (campo manual já existente) e `dias_trabalhados`. Registrada em `calculadoras/__init__.py`, `calculadoras/factory.py` e `data/tabelas.json` (código 2435, tipo Vantagem).
- **Checagem do INSS Mensal (mesmo cuidado da 22.2):** aqui **não há** risco de dupla contagem — diferente do Vencimento Básico, a INSS Mensal não recebe `abono_emergencia` como campo direto, só soma `vencimento_basico` + `valor_outras_vantagens` (soma do histórico) + `outras_verbas`. Logo o valor dessa verba entra na base do INSS Mensal uma única vez, via a soma automática — comportamento correto, sem necessidade de excluir em `NOMES_EXCLUIDOS_INSS` nem abrir dúvida nova.
- `abono_emergencia` continua sendo usado como campo manual direto em 7 outras calculadoras (13º Salário, Faltas — Dias, Faltas — Horas, 1/3 de Férias, Férias Indenizadas, IPSEMG, Licença Maternidade) — nenhuma delas é afetada pela nova verba independente.

### 22.4 ✅ Concluído — GRS: campo de risco (selectbox) trocado por valor livre (fecha a pendência 4.17)

- **Pedido:** trocar o campo GRS de seleção de risco (Médio/Alto/Não faz jus) por um campo de valor numérico livre, com texto de ajuda (`help=`) lembrando os valores de referência ("Risco Médio: R$ 160,20 · Risco Alto: R$ 320,40 (valores 2026) · Se não fizer jus, deixe R$ 0,00.").
- **Levantamento:** a pendência 4.17 (aberta em sessão anterior) listava 10 calculadoras afetadas — o levantamento estava incompleto, faltava `decimo_terceiro.py`. Total real: **11 calculadoras** (`grs_dias`, `grs_meses`, `grs_13`, `grs_desconto_horas`, `decimo_terceiro`, `faltas_dias`, `faltas_horas`, `ferias_terco`, `ferias_indenizadas`, `ipsemg`, `licenca_maternidade`).
- **Implementado:**
  - `ui/config.py`: campo `grs_risco` (tipo `select_risco`) virou `valor_grs` (tipo `moeda`, com `help`).
  - `ui/selecao_verba.py`: removida a lógica de `opcoes_grs`/`indice_default_grs` (que variava entre 2 e 3 opções conforme a verba) e o `st.selectbox` dedicado — o campo passou a cair no fluxo genérico de campo monetário. Adicionado suporte a `help=config.get("help")` no `number_input` genérico, reutilizável por qualquer campo que declare esse atributo no `CONFIG_CAMPOS`.
  - Nas 11 calculadoras: parâmetro `grs_risco: str` → `valor_grs: float`; removida a chamada a `ProvedorDadosFhemig.obter_valor_grs(...)` (e o import, onde só servia pra isso); linha da memória de cálculo `f"GRS ({grs_risco}): ..."` → `f"GRS: ..."`.
  - Removido o código morto associado: método `ProvedorDadosFhemig.obter_valor_grs` (`data/provedor_dados.py`) e a tabela `tabela_grs` (`data/tabelas.json`), ambos sem uso após a mudança.
- Testadas isoladamente as 11 calculadoras com a nova assinatura — todas OK.
- Fecha a pendência **4.17**.

### 22.5 ✅ Concluído — GIEFS — Meses: campo "Nº de Meses" que faltava

- **Problema:** `calculadoras/giefs_meses.py` só recebia `valor_giefs` e devolvia o próprio valor sem multiplicar por nada — faltava o campo de número de meses.
- **Contexto:** a fórmula real da GIEFS é mais complexa e nunca foi localizada na planilha (dúvida já registrada, então em `duvidas.md`, hoje consolidada na seção 6) — por isso a decisão, já tomada antes, de manter o usuário informando `valor_giefs` já calculado externamente. O que faltava era só a multiplicação pelo período.
- **Implementado:** adicionado `numero_meses` a `campos_necessarios` (campo genérico já existente, reaproveitado — default 1, mesmo padrão de GRS — Meses/GRS — 13º/13º Salário, sem mudança nenhuma na UI). Fórmula: `valor_giefs × numero_meses`. Atualizados `descricao_formula` e a memória de cálculo.
- Dúvida marcada como resolvida na seção 6.

### 22.6 ✅ Concluído — Nova verba "Plantão Médico Complementar (PMC)" (2961), como campo livre

- **Pedido:** incluir a verba 2961, com o valor validado com a área se possível; senão, campo livre.
- **Decisão:** não foi possível validar a fórmula com a área nesta sessão — implementada como **campo livre puro** (`calculadoras/plantao_medico_complementar.py`, campo novo `valor_pmc`), sem nenhuma fórmula/multiplicação, só repassando o valor digitado — mesmo padrão do `valor_giefs`.
- Registrada em `calculadoras/__init__.py`, `calculadoras/factory.py`, `ui/config.py` (campo `valor_pmc`) e `data/tabelas.json` (código 2961, tipo Vantagem).
- **Pendência registrada na seção 6** ("Plantão Médico Complementar (PMC)"): validar com a área se existe fórmula de cálculo de fato, e implementá-la se houver.

### 22.7 📋 Plano (não implementado nesta sessão) — Piso Enfermagem como verba(s) independente(s) (3154)

> **Nada foi implementado nesta sessão** — só o plano abaixo, registrado a pedido do usuário pra retomar na próxima sessão, depois de validar as interpretações forçadas com a área. Ver pendência **4.26**. **Atualização (28/09):** plano aprovado e implementado — ver seção 23.1.

**Feedback que originou o pedido** (Leudmarlen Rubia Gusmao Figueiredo — mesma servidora da sessão de ajustes de regras de negócio):
- 3154 — COMPLEMENTO PISO ENFERMAGEM: *"preciso informar quantos dias tenho que pagar. Então valor do PISO ÷ 30 × quant. dias ="* → pedido explícito: inserir o piso como verba independente.
- Falas adicionais da servidora sobre o piso (ver seção 6, "Piso Enfermagem", pra detalhamento completo): confirma que falta previsão de complemento do piso fora do 13º; pergunta sobre pré-preenchimento a partir do cabeçalho; pergunta se existe regra vinculando o piso ao vencimento básico.

**Interpretações do usuário que precisam de validação com a área antes de implementar (ele mesmo sinalizou como "forçadas"):**
1. **"Complemento Piso Enfermagem" (3154) = "Piso Enfermagem — Dias"?** A fórmula descrita (`valor_piso ÷ 30 × dias`) bate com o padrão das outras verbas "— Dias" (Vencimento Básico — Dias, Abono de Emergência — Dias, GRS — Dias, GIEFS — Dias), mas não há confirmação de que "complemento" seja sinônimo de "dias" nesse contexto — pode ser outra coisa.
2. **"Piso Enfermagem — Meses" também seria necessária?** Puramente por espelhamento do padrão de outras verbas que têm as três variantes (Dias/Meses/13º — ex.: GRS, GIEFS) — hoje só existe "Piso Enfermagem — 13º Salário". Não há nenhum pedido explícito de usuário pedindo a variante "Meses"; é suposição do usuário (Marcel) a confirmar.

**Plano de implementação, quando validado** (mesmo padrão já usado nesta sessão para Vencimento Básico — Dias e Abono de Emergência — Dias):
1. `calculadoras/piso_enfermagem_dias.py` (novo) — `campos_necessarios = ["valor_piso", "dias_trabalhados"]`, fórmula `valor_piso ÷ 30 × dias_trabalhados`. Reaproveita os dois campos, já existentes — nenhuma mudança em `ui/config.py` ou `ui/selecao_verba.py`.
2. Se confirmada a variante Meses: `calculadoras/piso_enfermagem_meses.py` (novo) — `campos_necessarios = ["valor_piso", "numero_meses"]`, fórmula `valor_piso × numero_meses` (padrão de GRS — Meses).
3. Registro em `calculadoras/__init__.py`, `calculadoras/factory.py` e `data/tabelas.json` — código **3154** pra "Piso Enfermagem — Dias" (a confirmar); código da variante Meses ainda **não informado pelo usuário**, precisa perguntar.
4. **Checagem de efeito colateral a fazer** (mesmo cuidado das verbas anteriores): conferir se `valor_piso` entrando no histórico como Vantagem afeta a soma de `valor_outras_vantagens` do INSS Mensal — hoje `valor_piso` já é usado direto em Faltas — Dias/Horas e Piso Enfermagem — 13º, mas nenhuma delas soma automaticamente do histórico, então o risco de duplicação (como o caso do Vencimento Básico — Dias, pendência 4.25) precisa ser reavaliado nesse momento.
5. **Não responde ainda** às perguntas em aberto da servidora sobre pré-preenchimento a partir do cabeçalho e vinculação ao vencimento básico (seção 6) — isso é uma decisão de UX/regra de negócio separada da simples criação da verba, e também depende de validação com a área.

### 22.8 🟡 Pendências para a próxima sessão

- **4.25** — confirmar com a área se "Vencimento Básico — Dias" deve ser excluída da soma de "Outras Vantagens" do INSS Mensal.
- Validar com a área a fórmula do Plantão Médico Complementar (PMC) — ver seção 6.
- **Ajuda de Custo — fixa vs. variável** (registrada em 25/09, nada implementado): validar com a área se o cálculo de "Ajuda de Custo Mensal" precisa mesmo ser desmembrado em fixa/variável, incluindo a nova verba 3198 (AJ.CUST/ALIMENT.FIXA) — ver seção 6.
- **4.26** (nova) — validar com a área o plano de "Piso Enfermagem — Dias" (e possivelmente "— Meses") descrito na seção 22.7, antes de implementar.
- Continuar o levantamento de verbas que devem virar independentes (feedback ainda chegando aos poucos — próximos itens já visíveis em `feedback_servidores.md`: 9154 REPOSIÇÃO COMP.PISO ENFERMAGEM, 7810 PERDA SEXTO/OITAVO, IPSEMG filho 21-39 anos, 7701 IPSEMG ASSIST. MÉD. 13º, desconto de IPSEMG para dependente).
- Demais pendências das sessões anteriores continuam em aberto: **4.21**, **4.22**, **4.23**.

---

## 23. Plano de desenvolvimento — sessão 28/09

> **Sessão:** implementação do plano da seção 22.7 (Piso Enfermagem), aprovado pelo usuário com ajustes.

### 23.1 ✅ Concluído — Novas verbas independentes "Piso Enfermagem — Dias" e "Piso Enfermagem — Meses" (ambas código 3154)

- **Implementado:** `calculadoras/piso_enfermagem_dias.py` (`valor_piso ÷ 30 × dias_trabalhados`) e `calculadoras/piso_enfermagem_meses.py` (`valor_piso × numero_meses`) — mesmo padrão das verbas "— Dias"/"— Meses" já existentes, reaproveitando campos já existentes (`valor_piso`, `dias_trabalhados`, `numero_meses`). Registradas em `calculadoras/__init__.py`, `calculadoras/factory.py` e `data/tabelas.json`.
- **Código duplicado, de propósito, por ora:** o usuário só tinha o código 3154 (do feedback original "COMPLEMENTO PISO ENFERMAGEM") e pediu pra usar o mesmo nas duas verbas — deixei registrado como achado na pendência 4.26 que isso provavelmente não é o código real da variante Meses, já que um sistema de folha normalmente não repete código entre verbas diferentes.
- **Persistência entre verbas — esclarecimento (não gerou mudança de código):** o pedido original era acerca do mecanismo genérico de persistência por sessão (`persistidos[campo]`), não da lógica mais específica de "puxar do histórico" usada por outros campos (`grat_final_semana`, `valor_ajuda_custo`, etc.). Como `valor_piso` já cai no branch genérico de campo monetário em `ui/selecao_verba.py` (linha ~185), o valor digitado numa verba de Piso já reaparece pré-preenchido nas demais que usam o mesmo campo (Faltas — Dias/Horas, Piso Enfermagem — 13º) dentro da mesma sessão — confirmado pelo usuário testando antes de eu mexer em qualquer código. **Nenhuma mudança foi necessária em `ui/selecao_verba.py`.**
- **INSS Mensal — decisão tomada:** as duas novas verbas **não** foram excluídas de `NOMES_EXCLUIDOS_INSS` — continuam entrando na soma de "Outras Vantagens". Registrada como pendência **4.27**, motivo: essa regra de "o que entra no INSS Mensal e como evitar dupla contagem" precisa de uma revisão completa (já acumulando com a 4.25), não só decisões pontuais verba a verba — combinado fazer esse redesenho com calma numa sessão futura dedicada.
- Testadas isoladamente as duas calculadoras — valores conferem (R$ 1.500 ÷ 30 × 15 dias = R$ 750,00; R$ 1.500 × 2 meses = R$ 3.000,00).
- Fecha a parte de implementação da pendência **4.26** — resta só a validação com a área (código real de Meses, e se as interpretações fazem sentido).

### 23.2 🟡 Pendências para a próxima sessão

- **4.25** e **4.27** — juntas, formam a revisão completa (ainda não agendada) da regra de "Outras Vantagens" do INSS Mensal.
- **4.26** — validar com a área as interpretações forçadas de Piso Enfermagem — Dias/Meses, e o código real da variante Meses.
- **4.28** (nova) — investigar com a área se existe vinculação formal entre o valor do Piso Enfermagem e o Vencimento Básico.
- **4.29** (nova) — confirmar com a área a interpretação de "Piso Enfermagem — Desconto" (9154) como desconto sobre o mesmo `valor_piso`.
- **4.30** (nova) — confirmar com a área se "Faltas — Horas" corresponde mesmo à verba 7810 (PERDA SEXTO/OITAVO).
- **4.31** (nova) — descobrir o código real e a fórmula (se houver) de "IPSEMG Filho 21 a 39 anos", hoje campo livre com código placeholder "----".
- **4.32** (nova) — confirmar se "IPSEMG Assist. Méd. 13º Salário" (7701) é a mesma verba/fórmula do "Desconto de IPSEMG (3,2%)".
- **4.33** (nova) — esclarecer com a servidora/área o que é o "desconto de IPSEMG para dependente" (sem detalhamento ainda).
- Validar com a área a fórmula do Plantão Médico Complementar (PMC) — ver seção 6.
- **Ajuda de Custo — fixa vs. variável** — validar com a área, nada implementado ainda.
- Todo o backlog de `feedback_servidores.md` já foi processado nesta sessão (25 e 28/09) — próximo passo é aguardar as respostas da área pras pendências 4.25 a 4.33, e/ou receber uma nova leva de feedback.
- Demais pendências das sessões anteriores continuam em aberto: **4.21**, **4.22**, **4.23**.

### 23.3 ✅ Concluído — Nova verba "Piso Enfermagem — Desconto" (9154), como Desconto e campo livre

- **Pedido original da servidora:** "pode deixar livre por enquanto, pra inserir só o valor (verba negativa)" — verba 9154 (REPOSIÇÃO COMP.PISO ENFERMAGEM).
- **Implementado inicialmente** como "Reposição Comp. Piso Enfermagem" com campo próprio (`valor_reposicao_piso`).
- **Renomeada e ajustada logo em seguida (mesma sessão), a pedido do usuário, forçando uma interpretação:** virou **"Piso Enfermagem — Desconto"** (nome seguindo o padrão das demais verbas de Piso Enfermagem — Dias/Meses/13º), e o campo próprio foi **trocado pelo `valor_piso` já existente** — o mesmo reaproveitado pelas outras verbas de Piso Enfermagem (Dias, Meses, 13º, Faltas — Dias/Horas). Arquivo renomeado pra `calculadoras/piso_enfermagem_desconto.py`; a entrada antiga em `ui/config.py` (`valor_reposicao_piso`) foi removida por não ter mais uso.
- **Interpretação forçada, não confirmada:** que "Reposição Comp. Piso Enfermagem" (9154) é de fato um **desconto sobre o mesmo valor do Piso Enfermagem** (por isso reaproveitar `valor_piso`), e não algo com valor independente — ver pendência **4.29** (nova).
- Testada isoladamente: R$ 300,00 → R$ 300,00 ✓.

### 23.4 🐛 Achado (verba 7810) e ✅ Concluído (verba IPSEMG Filho)

- **7810 — PERDA SEXTO/OITAVO:** servidora suspeita que essa verba é a mesma que já implementamos como "Faltas — Horas". Checado no código: `data/tabelas.json` já usa o código 7810 pra "Faltas — Horas" — bate com a suspeita, mas não implementei nada, só registrei como pendência **4.30** (nada muda até confirmação da área).
- **"IPSEMG Filho 21 a 39 anos" — implementada:** `calculadoras/ipsemg_filho.py` (novo) — campo livre puro (`valor_ipsemg_filho`), sem fórmula, código placeholder **"----"** (mesmo recurso do "Aumento Salarial"). Registrada em `calculadoras/__init__.py`, `calculadoras/factory.py`, `ui/config.py` e `data/tabelas.json`, tipo Desconto.
- Motivo do campo livre: a própria servidora não sabe o código nem se existe fórmula de fato ("acho que não é padrão"). Registrado como pendência **4.31**: descobrir código real e fórmula (se houver) posteriormente.
- Testada isoladamente: R$ 45,50 → R$ 45,50 ✓.

### 23.5 ✅ Concluído — Reordenação do select de verbas

- A pedido do usuário: as verbas "Piso Enfermagem — Dias/Meses/Desconto" passaram a aparecer logo depois de "Licença Maternidade"; "IPSEMG Filho 21 a 39 anos" passou a aparecer logo depois de "Desconto de IPSEMG (3,2%)".
- **Implementação:** só reordenei as chaves dentro de `data/tabelas.json` (`verbas`) — a ordem do select em `ui/selecao_verba.py` vem diretamente de `list(verbas_json.keys())`, então não foi preciso mexer em nenhum código Python.

### 23.6 🟡 Duas novas pendências — verbas de IPSEMG a esclarecer com a área

- **4.32** (nova) — "IPSEMG Assist. Méd. 13º Salário" (7701): a servidora disse que "a fórmula é a mesma" do "Desconto de IPSEMG (3,2%)" já implementado, mas não ficou claro se é a mesma verba (só que sobre a base do 13º) ou uma verba distinta que compartilha a fórmula. Nada implementado.
- **4.33** (nova) — "Desconto de IPSEMG para dependente": mencionado pela servidora sem detalhamento — não está claro se é uma das verbas já citadas/previstas ou uma verba própria, nem qual seria o cálculo. Nada implementado, precisa de mais informação antes de qualquer ação.

---

## 24. Plano de desenvolvimento — sessão 30/09

> **Motivação:** acesso via Streamlit Community Cloud instável. Avaliada (com Claude) a viabilidade de empacotar a aplicação como executável Windows local (PyInstaller), que sobe um servidor Streamlit em `localhost` e abre o navegador — sem depender do hosting na nuvem.

### 24.1 ✅ Concluído — Esqueleto do build PyInstaller (`desktop/`)

- **Criado `desktop/launcher.py`:** ponto de entrada do `.exe`. Sobe o Streamlit via API interna (`streamlit.web.cli`), escolhe porta livre automaticamente e abre o navegador padrão em `localhost`.
- **Criado `desktop/calculadora.spec`:** spec do PyInstaller — empacota `app.py`, `ui/`, `data/`, `calculadoras/`, `utils/`, `assets/` e `.streamlit/config.toml` dentro do `.exe`. Ícone precisa ser convertido pra `.ico` antes do build (passo 3 em `desktop/build_exe.md`).
- **`pyinstaller` adicionado ao `requirements.txt`:** o `desktop/requirements-build.txt` (que era `requirements.txt` + `pyinstaller`) foi removido; o build usa `pip install -r requirements.txt`.
- **Criado `desktop/build_exe.md`** (movido de `docs/`; reescrito em 30/09 — ver 24.6): passo a passo completo de build (precisa rodar em **Windows**, não no WSL/Linux — PyInstaller gera binário pra a plataforma onde roda), preparação da pasta de distribuição e problemas comuns.
- **`.gitignore` atualizado:** `build/`, `dist/`, `venv-build/` (legado), `desktop/*.ico` — artefatos de build não entram no repositório.

### 24.2 ⚠️ Decisão de segurança (SUPERADA no mesmo dia) — `secrets.toml` NÃO vai dentro do `.exe`

> **Atualização:** o responsável pelo projeto decidiu depois **empacotar** o `secrets.toml` dentro do `.exe` (commit `34843b6`). O texto abaixo registra o raciocínio original e o risco, que **continua valendo** — ver 24.4 e pendência 4.34.

- **Problema identificado:** `.streamlit/secrets.toml` tem a chave admin do Supabase (`supabase_admin`) e a senha SMTP. Um `.exe` do PyInstaller é trivialmente extraível (7-zip, `pyinstxtractor`), então qualquer coisa embutida nele deve ser tratada como pública.
- **Decisão:** o build **não** empacota `secrets.toml`. Em vez disso, `launcher.py` aponta `STREAMLIT_SECRETS_FILES` pra um `.streamlit/secrets.toml` que precisa existir **ao lado do `.exe`** (não dentro dele) — se não existir, o launcher avisa e encerra.
- **Consequência prática, ainda não resolvida:** cada pessoa que for rodar o `.exe` precisa receber esse `secrets.toml` por canal separado e confiável — não escala pra "qualquer um baixa o exe". Ver pendência **4.34**.

### 24.3 ✅ Concluído (30/09) — Build corrigido no Windows

- **Build executado no Windows** e iterado até o `.exe` subir (commit `34843b6`, `3d3a7c7`): `SPECPATH` no lugar de `__file__` (não existe em `.spec`), `copy_metadata` de streamlit/supabase (evita `PackageNotFoundError`), `collect_data_files("tzdata")`, `collect_submodules("reportlab")` e stdlib usada só pelo código da app (que entra como dado) em `hiddenimports`.
- **Erro `No such component directory ...streamlit_cookies_controller\frontend\build`:** o pacote tem frontend próprio (HTML/JS) que o PyInstaller não empacota sozinho. Corrigido com `collect_data_files("streamlit_cookies_controller")` no `calculadora.spec`.
- **`secrets.toml` agora é empacotado** (build aborta se não existir em `.streamlit/`); um `secrets.toml` ao lado do `.exe` tem prioridade sobre o embutido (`localizar_secrets` em `launcher.py`).

### 24.4 ✅ Concluído (30/09) — Experiência do usuário final no `.exe`

- **Janela de app sem barra de endereço:** `launcher.py` abre `chrome --app=URL` (fallback: Edge; fallback final: navegador padrão) com perfil temporário (`--user-data-dir`). Fechar a janela encerra o servidor (`os._exit(0)` após o `wait()` do processo do navegador). Ordem de busca: **Chrome → Edge → `webbrowser`**.
- **Console escondido:** `console=False` no spec. Como sem console `stdout/stderr/stdin` são `None` (quebra o Streamlit e o `print`/`input`), o launcher redireciona a saída para `%LOCALAPPDATA%\CalculadoraFhemig\app.log` (`redirecionar_saida_para_log`, só no `.exe`) e mostra erros por caixa de diálogo do Windows (`mostrar_erro`, via `ctypes`).
- ⚠️ **Não testado após essas duas mudanças** (feitas depois do último build testado pelo usuário): rebuild com `--clean` e teste ainda pendentes — ver 4.35.

### 24.5 ✅ Concluído (30/09) — Reset de senha por **código** (em vez de só link)

- **Problema:** o link do e-mail (`url_base/?token_reset=...`) abre o navegador comum, exige o app já aberto e aponta para `localhost:8501` fixo (o launcher pode usar outra porta). Protocolo próprio (`calculadora-fhemig://`) descartado — Gmail/Outlook removem links não-http.
- **Fluxo novo:** e-mail traz um **código `XXXXX-XXXXX`** (10 caracteres, alfabeto sem `I/O/0/1`); o usuário volta à janela do app, em "Esqueci minha senha" informa **e-mail + código + nova senha**. O link continua no e-mail como alternativa (versão web).
- `data/provedor_usuarios.py`: `_gerar_codigo_redefinicao()`, `normalizar_codigo()` (aceita hífen/espaço/minúscula), `validar_codigo_redefinicao(email, codigo)` (**código só vale para o usuário daquele e-mail** — o que torna seguro um código curto) e novo texto do e-mail. `redefinir_senha`/`validar_token_redefinicao` inalterados.
- `ui/login.py`: expander "Esqueci minha senha" com 2 passos (solicitar código / informar código); `MAX_TENTATIVAS_CODIGO = 5` por sessão.
- **Sem migração de banco:** o código é gravado na própria coluna `token` (PK) de `redefinicoes_senha`. Tokens longos antigos ainda funcionam pelo link, mas não pelo campo de código.
- ⚠️ Só sintaxe e normalização foram verificadas localmente; **fluxo ponta a ponta (Supabase + SMTP) não testado**.

### 24.6 ✅ Concluído (30/09) — Documentação do build

- `desktop/build_exe.md` **reescrito** para o modelo atual (secrets embutido, janela de app, sem console, log em `%LOCALAPPDATA%`, `--clean --noconfirm`, o que zipar, aviso de segurança, problemas comuns).

### 24.7 🟡 Pendências para a próxima sessão

- **4.34** (em aberto, **agravada**) — com o `secrets.toml` embutido, qualquer pessoa que receba o `.exe` extrai a chave **admin (`service_role`) do Supabase** e a senha SMTP. Decidir antes de distribuir além de um grupo pequeno e de confiança: credenciais de permissão restrita (ex.: chave publishable + RLS, ou uma camada intermediária) e, se for o caso, **rotacionar** a chave/senha atuais. Relacionada à pendência já registrada de remoção pontual de credencial do histórico do Git (commit `9594e39`).
- **4.35** (atualizada) — **rebuild com `--clean` e teste** no Windows (e idealmente numa VM limpa) após as mudanças de 24.4 e 24.5: janela sem console abre? fechar encerra o processo? login, **reset por código**, geração de PDF e persistência (Supabase) funcionam? Em caso de falha, ver `app.log`.
- **4.36** — avaliar assinatura digital do `.exe` (custo + processo) p/ evitar o SmartScreen; hoje o plano é orientar os usuários a ignorar o aviso.
- **4.37** (nova) — **sem Chrome nem Edge**, o launcher cai no navegador padrão e **fechar a aba não encerra o servidor** (agora invisível, sem console). Sugestão: caixa de diálogo avisando e encerrar, ou encerramento automático por inatividade.
- **4.38** (nova) — **login não persiste entre aberturas** do `.exe`: o perfil temporário do navegador (e o cookie de sessão) é apagado ao fechar a janela. Se a persistência deve sobreviver, trocar por pasta fixa em `%LOCALAPPDATA%\CalculadoraFhemig`.
- **4.39** (nova) — limite de tentativas do código de reset é **só por sessão** (reabrir o app zera). Limite real exige coluna `tentativas` em `redefinicoes_senha` (migração manual no Supabase). Risco prático baixo (código + e-mail + ~10¹⁵ combinações), mas não é à prova de script.
- **4.40** (nova) — `app.log` cresce sem limite (modo append); considerar rotação. E `url_base` no `secrets.toml` é `http://localhost:8501`, inútil para o link do e-mail no `.exe` — avaliar remover o link do e-mail no build desktop.
- Demais pendências de calculadoras/verbas das sessões anteriores continuam em aberto e não têm relação com esta frente: **4.21** a **4.33**.


---

## 25. Plano de desenvolvimento — sessão 01/10

### 25.1 ✅ Concluído — Fim do login e do Supabase; SQLite local no `.exe`

- **Motivação:** o `.exe` falhava nas redes das unidades (`httpx.ConnectTimeout`/`ProxyError 504` ao Supabase): saída direta bloqueada, proxy corporativo (PAC + NTLM, e redes diferentes por unidade). Diagnóstico completo em conversa: o login só existia para salvar o histórico, e a tabela `servidores` também dependia da rede.
- **Decisão:** abandonar login, Supabase e SMTP. Histórico e base de servidores passam a viver num **SQLite local** (`%LOCALAPPDATA%\CalculadoraFhemig\calculadora.db`, um por usuário do Windows). Funciona sem rede/proxy e o `.exe` **não embute mais credenciais** (resolve também a pendência 4.34).
- **`data/armazenamento_local.py` (novo):** conexão + esquema (`servidores`, `analise_ativa` com linha única, `meta`). `CALCULADORA_DB` sobrescreve o caminho (testes).
- **`data/provedor_servidores.py`:** `ProvedorServidoresLocal` (substitui `ProvedorServidoresSupabase`) — `buscar_servidor` (mesmo formato de retorno, nível romano→arábico, **sem cache** pois a base pode ser reimportada), `info_base` e `importar_planilha` (CSV ou XLSX; substitui a base inteira numa transação; valida as 11 colunas obrigatórias; ignora linhas sem MASP/admissão e zera datas inválidas, informando a contagem).
- **`data/provedor_analises.py`:** agora grava/lê a análise ativa no SQLite, sem `usuario_id`. `app.py` só grava quando o conteúdo muda.
- **`ui/base_servidores.py` (novo):** painel "Base de servidores" (situação + upload + "Importar base"), aberto sozinho quando não há base.
- **Removidos:** `ui/login.py`, `data/provedor_usuarios.py`, dependências `supabase`, `bcrypt`, `streamlit-cookies-controller`; no `launcher.py` o `secrets.toml` e toda a lógica de proxy/Px (experimento da mesma sessão, funcionou nas redes PRODEMGE mas não numa unidade — e deixou de ser necessário). `calculadora.spec` sem `secrets.toml`; `openpyxl` e `sqlite3` em hiddenimports. `requirements.txt` enxuto (+`openpyxl`).
- **Testado (fora do `.exe`):** provedores com CSV/XLSX de exemplo, rollback com planilha inválida, e `app.py` via `AppTest` (busca → preenchimento → persistência → restauração em nova sessão).
- **Fluxo mensal:** gerar a planilha (ideal: só os servidores da unidade), enviar à unidade, importar pelo painel — sem novo build. Documentado em `desktop/build_exe.md`.

### 25.2 🟡 Pendências

- **4.35** (atualizada) — rebuild com `--clean` e teste do `.exe` numa máquina de unidade: abrir, importar planilha `.csv`/`.xlsx`, buscar servidor, gerar PDF, fechar e reabrir (análise restaurada).
- **4.41** ✅ Resolvido (17/12, script removido) — `scripts/populate_servidores.py` ficou obsoleto (envia para o Supabase). Remover ou transformar em gerador da planilha mensal por unidade.
- **4.42** (nova) — a **versão web (Streamlit Cloud) deixa de fazer sentido** nesta base de código: com SQLite local, todos os visitantes compartilhariam a mesma análise/base no servidor. Se a web continuar, manter um branch separado com login.
- **4.43** (nova) — planilha de servidores = dados pessoais (LGPD): definir canal e quem pode receber; o `.db` local não é criptografado.
- **4.36** a **4.40** — as de login/e-mail/cookie (4.38, 4.39 e o link de e-mail em 4.40) ficam **sem objeto**; 4.37 (sem Chrome/Edge) e a rotação do `app.log` continuam valendo.
- **Credenciais antigas:** a chave admin do Supabase e a senha SMTP já circularam em `.exe` anteriores e a senha do proxy foi colada em conversa — considerar **rotacionar** todas.

---

## 26. Retorno da reunião com a unidade HEM (Hospital Eduardo de Menezes) — pendências resolvidas e em aberto

> Registro, a pedido do usuário, da lista de itens tratados a partir da última reunião do projeto com a unidade HEM. Os itens "resolvidos" foram implementados e testados no app (via `AppTest`, fora do `.exe`); o **`.exe` ainda precisa de novo build** para trazê-los (pendência **4.35**). O projeto será retomado a partir das pendências da seção 26.3.

### 26.1 ✅ Resolvidas — regras de negócio e interface

- **Ajuda de Custo dividida em duas verbas** (antes: "Ajuda de Custo Mensal"). Mesma fórmula (**Valor Diário × Dias Trabalhados**):
  - **Ajuda de Custo Fixa — código 3198:** valor diário pré-preenchido com **R$ 50,00** (editável).
  - **Ajuda de Custo Variável — código 2070:** valor diário em **campo aberto** (começa em R$ 0,00).
  - Implementação: `calculadoras/ajuda_custo.py` com base comum e duas subclasses; **cada parcela tem o próprio campo** (`ajuda_custo_fixa_diario` / `ajuda_custo_variavel_diario`) para o valor digitado numa não vazar para a outra e o default de R$ 50,00 não se perder. Default da fixa em `ui/selecao_verba.py`. O nome antigo "Ajuda de Custo Mensal" foi removido por completo (o histórico agora é SQLite, criado em 01/10: nenhum usuário tem esse nome salvo).
  - **Interpretações adotadas:** a base da "Devolução Custeio Ajuda de Custo" (ver renomeação abaixo) é a **soma de todos os lançamentos** de Fixa e Variável no histórico, não só o último de cada (definido pelo usuário); e **ambas as parcelas ficam fora** da soma de "Outras Vantagens" do INSS Mensal (`NOMES_EXCLUIDOS_INSS`), como a ajuda de custo já era (decisão minha, não confirmada com a unidade).
- **GIEFS — Meses:** removido o campo de meses; ficou só o campo aberto "Valor da GIEFS (R$)" e o resultado é o próprio valor lançado (`calculadoras/giefs_meses.py`). O nome "GIEFS — Meses" já não descreve a verba — avaliar renomear. As demais GIEFS não mudaram (Dias: valor + dias; 13º: valor + meses, ÷12; 1/3 de Férias: valor).
- **Aumento Salarial — reajuste acumulado:** em **2024** aplica as duas alíquotas em sequência (**composto**: 4,62% de 2024 e depois 5,40% de 2026 sobre o valor já reajustado); em **2026** aplica só a de 2026. O resultado continua sendo só o valor do aumento (novo valor − atual). Ex.: R$ 2.000,00 → 2024: **R$ 205,39**; 2026: **R$ 108,00**. Composição (e não soma das alíquotas) escolhida pelo usuário. A regra é dirigida pela tabela `tabela_reajustes` do `tabelas.json`: o ano escolhido **e todos os posteriores** entram (`ProvedorDadosFhemig.obter_reajustes_a_partir_de`) — um reajuste de 2027 passaria a valer sozinho. A explicação da regra ficou no balão (`help`) do campo, que agora tem chave própria **`ano_referencia_aumento`** em `CONFIG_CAMPOS` (o `ano_referencia` continua compartilhado pelos INSS).
- **Select de verbas em ordem alfabética** (ignora acentos e maiúsculas).
- **Filtro "Tipo de verba" antes do select:** Todas (padrão) / Vantagens / Descontos (`FILTROS_TIPO_VERBA` em `ui/selecao_verba.py`). Só encurta a lista; se a verba selecionada não pertencer ao tipo escolhido, o select volta ao placeholder.
- **Connection timeout error:** resolvido pela refatoração para app e banco locais — ver seção **25.1**.

### 26.2 ✅ Resolvidas — códigos e nomes das verbas (`data/tabelas.json`)

| Verba | Código antigo | Código novo |
|---|---|---|
| Aumento Salarial (AS) | `----` | **2400** |
| Ajuda de Custo Fixa | — (nova) | **3198** |
| Ajuda de Custo Variável | 2070 (era "Mensal") | **2070** |
| Gratificação de Final de Semana (GFS) | 416 | **2416** |
| Adicional Noturno (AN) | 773 | **2773** |
| Hora Extra (HE) | 2412 | **2094** |
| Licença Maternidade (LM) | 1200 | **3200** |
| Piso Enfermagem — Dias / Meses | 3154 | **3154** (já estava assim) |
| 13º Salário | 491 | **2491** |
| GIEFS — 13º Salário | 417 | **3171** |
| Piso Enfermagem — 13º Salário | 1164 | **3164** |
| GIEFS — Dias | 417 | **2417** |
| GIEFS — Meses | 417 | **2417** |
| GRS — Dias | 774 | **2774** |
| GRS — Meses | 774 | **2774** |
| 1/3 de Férias | 492 | **2492** |
| GIEFS — 1/3 de Férias | 3242 | **3242** (já estava assim) |
| Férias Indenizadas | 2432 | **1324** |
| Faltas — Dias | 7811 | **7803** |
| Desconto de IPSEMG (3,2%) | 7700 | **7801** |

**Renomeações (o registro em `calculadoras/factory.py` acompanha o nome):**
- "Desconto de Ajuda de Custo" → **"Devolução Custeio Ajuda de Custo"**, código 9018 → **8070**.
- "Faltas — Horas" → **"Perda Sexto/Oitavo"** (código 7810, inalterado). Isso resolve a pendência **4.30** (o nome agora segue a verba 7810 PERDA SEXTO/OITAVO).

**Observações:**
- "Verba Aumento Salarial: 2400" e "AS: 2400" da lista eram o mesmo item. O código 2400 é igual ao de "Vencimento Básico — Dias"; foi aplicado como informado pela unidade.
- **Itens já salvos no histórico guardam nome e código da época do lançamento** — continuam aparecendo com o nome/código antigo (inclusive no PDF) até serem lançados de novo.
- **Não alteradas porque não constavam na lista:** Piso Enfermagem — Desconto (9154), GRS — 13º Salário (774), GRS — Desconto de Horas (7820), IPSEMG Filho (`----`).

### 26.3 🟡 Pendentes (a retomar)

Todas ainda sem definição de regra/detalhamento pela unidade (marcadas com "???" na lista original).

- **4.44** (nova) — **Código de verba "atual" — corrigir para as atrasadas.** Sem detalhamento; ligar à observação da unidade sobre "código das verbas em atraso" (ver `gestao/feedback_servidores.md`, "Código das verbas"): confirmar se as verbas lançadas em atraso usam código diferente das do mês corrente e, se sim, como a calculadora deve escolher (por competência? por seleção do técnico?).
- **4.45** (nova) — **Competência:** avaliar se é possível abrir **mais de um campo de competência** durante o preenchimento (hoje há um mês/ano único por item — ver `_render_competencia` em `ui/selecao_verba.py`). Ligado à 4.44 se a competência passar a definir o código.
- **4.46** (nova) — **Conferir os valores dos cargos.** `tabela_cargos` em `data/tabelas.json` tem hoje só **4 registros** (PENF 2/4, TOS 1, AGAS 1, 40 h). A migração para o Supabase prevista na **4.21** fica **sem objeto** (Supabase abandonado — seção 25); o que resta é validar os valores com a unidade e **completar a tabela local**.
- **4.47** (nova) — **GRS — Desconto de Horas (7820):** definir o ponto em aberto (a lista original não detalha). Hoje: `(valor_grs ÷ carga_horária_mensal) × horas de falta`.
- **4.48** (nova) — **GRS — 13º Salário:** avaliar **remover a verba** (hoje código 774, entra em `NOMES_EXCLUIDOS_INSS`, competência só por ano, usada na base do INSS sobre 13º). Se remover: tirar de `tabelas.json`, `factory.py`, `__init__`, README e das listas em `ui/selecao_verba.py`.
- **4.49** (atualiza a **4.32**) — **Desconto de IPSEMG sobre o 13º (código 7701):** a unidade indicou que **incide sobre GIEFS 13º, 13º e Piso 13º** — falta confirmar fórmula e alíquota (igual ao 3,2% do mensal?) e se vira verba própria; nada implementado.
- **4.50** (nova) — **Regras do piso:** consolidar com a unidade. Reúne as pendências antigas **4.26** (interpretações de Piso — Dias/Meses), **4.28** (vínculo do valor do piso com o vencimento básico) e **4.29** (Desconto 9154 sobre o mesmo `valor_piso`).

### 26.4 Atualização do status de pendências anteriores

- **4.30** — ✅ resolvida: "Faltas — Horas" renomeada para "Perda Sexto/Oitavo" (7810).
- **4.21** — ❎ sem objeto (Supabase abandonado); substituída pela **4.46**.
- **4.22** (modularizar a restauração da análise do `app.py`) — segue em aberto, agora com `ProvedorAnalises.carregar()` sem `usuario_id`.
- **4.23**, **4.34**, **4.38**, **4.39** e o link de e-mail da **4.40** — ❎ sem objeto (login/Supabase/SMTP removidos — seção 25).
- **4.35** (rebuild e teste do `.exe`) — **segue em aberto e agora cobre também** as mudanças desta seção (filtro de tipo, ajuda de custo, aumento salarial, códigos).
- **4.25**, **4.27** (revisão da base do INSS Mensal), **4.31** (código/fórmula do IPSEMG Filho), **4.33** (IPSEMG de dependente), **4.36**, **4.37**, **4.41**, **4.42**, **4.43** — inalteradas.

## 27. Sessão 02/10 — competência por mês, tabela de cargos/piso e reposições das verbas em atraso

### 27.1 ✅ Concluído — Competência mês a mês nas verbas "Meses"

- Em `ui/selecao_verba.py`, as verbas listadas em `VERBAS_COMPETENCIA_POR_MES` (valor mensal fixo), com `numero_meses > 1`, abrem um seletor de mês/ano por mês de direito (sugestão de meses consecutivos; mudar um mês reajusta os seguintes). "Adicionar à lista" gera **um lançamento por mês**, com valor dividido igualmente (a última parcela absorve os centavos) e memória de cálculo com a competência. Meses repetidos bloqueiam o botão.
- Hoje a lista contém: GRS — Meses (Atraso/Reposição), Vencimento Básico — Meses (Atraso/Reposição), Abono de Emergência — Meses (Atraso/Reposição) e Piso Enfermagem — Meses (Atraso/Reposição). **GIEFS — Meses fica de fora** (o valor muda de mês a mês). Os 13º não usam isso (competência só por ano).

### 27.2 ✅ Concluído — Tabela de cargos e piso de enfermagem pré-preenchido

- `tabela_cargos` (`data/tabelas.json`) substituída pela tabela de 20 linhas (TOS, PENF, AGAS e MED; níveis em arábico). PENF nível II/IV (CH 30 e 40) ganharam `piso_enfermagem`, que pré-preenche `valor_piso` em todas as verbas de piso. Detalhes e regra da planilha de verificação do piso na pendência resolvida **4.28**.

### 27.3 ✅ Concluído — Reposições das verbas em atraso (lista da unidade)

Cada vantagem "em atraso" da lista ganhou o desconto de "reposição" correspondente, mantendo os códigos oficiais e renomeando as duas verbas para "(Atraso)" e "(Reposição)". Em geral, mesma fórmula e mesma calculadora (só mudam tipo e código em `data/tabelas.json`).

| Verba | Atraso (Vantagem) | Reposição (Desconto) | Observação |
|---|---|---|---|
| Vencimento Básico — Dias | 2400 | 7400 | |
| Vencimento Básico — Meses (nova) | 2400 | 7400 | ver 4.52 |
| 13º Salário | 2491 | 7491 | ver 4.51 |
| Piso Enfermagem — 13º Salário | 3164 | 9164 | |
| Piso Enfermagem — Dias e Meses | 3154 | 9154 | **9154 duplicado** com "Piso Enfermagem — Desconto" (mantida intocada); ver 4.57 |
| GIEFS — 13º Salário | 3171 | 9171 | ver 4.51 |
| 1/3 de Férias | 2492 | 7492 | |
| GIEFS — 1/3 de Férias | 3242 | 9242 | |
| GIEFS — Dias e Meses | 2417 | 5812 | mesmo código nas duas variantes |
| GRS — Dias e Meses | 2774 | 7774 | |
| Gratificação de Final de Semana | 2416 | 7416 | ver 4.51 |
| Adicional Noturno | 2773 | 7773 | ver 4.51 |
| Abono de Emergência — Dias | 2435 | 7435 | |
| Abono de Emergência — Meses (nova) | 2435 | 7435 | ver 4.52 |
| Ajuda de Custo Fixa | 3198 | 9198 | ver 4.53 |
| Ajuda de Custo Variável | 2070 | 8070 | **8070 duplicado** com a Devolução Custeio — ver 4.53 |
| Auxílio Transporte (nova, campo livre) | 2979 | 7979 | ver 4.54 |
| Desconto Auxílio Transporte Restituição (Atraso) / Desconto Auxílio Transporte (Reposição) (novas, campo livre) | 948 | 8849 | linhas distintas da tabela da unidade (não são a mesma verba em atraso e reposição); ver 4.54 e 4.55 |
| Custeio Alimentação Restituição (Atraso) / Custeio Alimentação (Reposição) (novas, campo livre) | 3018 | 9018 | mesmo padrão de nomes das verbas 948/8849; ver 4.55 e 4.56 |
| IPSEMG 13º Salário Restituição (Atraso) / IPSEMG 13º Salário (Reposição) (novas, campo livre) | 1549 | 7701 | mesmo padrão de nomes; ver 4.32, 4.55 e 4.58 |
| IPSEMG (antes "Desconto de IPSEMG (3,2%)") | 1411 (nova, "IPSEMG Restituição (Atraso)") | 7801 ("IPSEMG (Reposição)", renomeada) | mesma calculadora (base × 3,2%); ver 4.60 |
| INSS Mensal (antes "INSS Mensal (tabela progressiva)") | 408 (nova, "INSS Mensal Restituição (Atraso)") | 7808 ("INSS Mensal (Reposição)", renomeada) | mesma calculadora (tabela progressiva); ver 4.61 |
| INSS sobre 13º Salário | 548 (nova, "INSS sobre 13º Salário Restituição (Atraso)") | 7708 ("INSS sobre 13º Salário (Reposição)", renomeada) | mesma calculadora; competência só por ano nas duas; ver 4.61 |
| Faltas — Dias | 839 (nova, "Faltas Restituição (Atraso)") | 7803 ("Faltas (Reposição)", renomeada) | mesma calculadora (base ÷ 30 × dias); ver 4.62 |
| Plantão Médico Complementar (campo livre) | 2961 (renomeada para "PMC (Atraso)") | 8961 ("PMC (Reposição)", nova) | mesma calculadora (campo livre `valor_pmc`); ver 4.63 |
| Perda Sexto/Oitavo | — | 7810 (renomeada para "Perda Sexto Oitavo (Reposição)") | sem par de Vantagem na lista da unidade; ver 4.62 |

- **Referências por nome em `ui/selecao_verba.py`** atualizadas para os nomes "(Atraso)": exclusão da base do INSS Mensal (`NOMES_EXCLUIDOS_INSS`), busca no histórico (`nome_alvo_dict`: gratificação de final de semana, adicional noturno, 13º e GIEFS 13º), base da Devolução Custeio (`NOMES_AJUDA_CUSTO`) e competência só por ano dos 13º. Efeito: lançamentos "(Reposição)" **não** alimentam esses campos nem abatem essas bases (pendência 4.51).
- Novos arquivos de calculadora: `vencimento_basico_meses.py`, `abono_emergencia_meses.py` e `auxilio_transporte.py`.

### 27.3b ✅ Concluído (05/10) — Remoção de lançamentos específicos do histórico

- Ver 4.35 (resolvida). Tabela do histórico com seleção de linhas e botão "Remover selecionadas"; exige Streamlit com `on_select` no `st.dataframe` (>= 1.35; o ambiente usa 1.64).

### 27.4 🟡 Próximos passos (retomar daqui)

**Linhas da lista da unidade ainda não implementadas** (seguir o mesmo padrão: renomear "(Atraso)"/"(Reposição)", checar referências por nome e registrar pendência quando houver efeito colateral):

1. ~~3154 / 9154 — Piso Enfermagem~~ ✅ feito (05/10): "Piso Enfermagem — Dias" e "— Meses" ganharam "(Atraso)" (3154, Vantagem) e "(Reposição)" (9154, Desconto), mesma calculadora; "Piso Enfermagem — Meses (Atraso/Reposição)" entraram em `VERBAS_COMPETENCIA_POR_MES`. "Piso Enfermagem — Desconto" foi mantida intocada (ver 4.57).
2. ✅ **2961 / 8961 — Plantão Médico Complementar (PMC):** "PMC (Atraso)" (2961, Vantagem) e "PMC (Reposição)" (8961, Desconto), feitas em 05/10, campo livre.
3. ~~948 / 8849~~ ✅ feito (02/10, retomado em 05/10): "Desconto Auxílio Transporte Restituição (Atraso)" (948, Vantagem) e "Desconto Auxílio Transporte (Reposição)" (8849, Desconto), como campo livre.
4. ~~3018 / 9018~~ ✅ feito (05/10): "Custeio Alimentação Restituição (Atraso)" (3018, Vantagem) e "Custeio Alimentação (Reposição)" (9018, Desconto), como campo livre (`calculadoras/custeio_alimentacao.py`).
5. ~~1549 / 7701~~ ✅ feito (05/10): "IPSEMG 13º Salário Restituição (Atraso)" (1549, Vantagem) e "IPSEMG 13º Salário (Reposição)" (7701, Desconto), como campo livre (`calculadoras/ipsemg_13.py`); regra pendente (4.32 e 4.58).
6. ✅ **Restituições (Vantagem) dos descontos já existentes:** 1411 (IPSEMG), 408 (INSS), 548 (INSS 13º) e 839 (Falta), feitas em 05/10 (os descontos 7801, 7808, 7708 e 7803 foram renomeados para "(Reposição)").
7. ✅ **7810 (Perda Sexto/Oitavo):** renomeada para "Perda Sexto Oitavo (Reposição)" (Desconto, por ser débito); ver 4.62.

**Pendências abertas desta sessão:** 4.64 (verbas sem par atraso/reposição), 4.63 (PMC), 4.62 (faltas e perda sexto/oitavo), 4.61 (restituições de INSS e a base do INSS), 4.60 (IPSEMG restituição/reposição), 4.58 (IPSEMG 13º como campo livre), 4.57 (piso: validação do modelo atraso/reposição e possível remoção do "Piso Enfermagem — Desconto"), 4.56 (regra do custeio de alimentação), 4.55 (nomenclatura das verbas 948/8849 e 3018/9018), 4.59 (GRS 13º e Desconto de Horas fora da lista; relacionada às 4.47 e 4.48 da seção 26.3), 4.51 (reposições × bases/pré-preenchimentos do histórico), 4.52 (variantes "Meses" de vencimento/abono), 4.53 (Devolução Custeio Ajuda de Custo e código 8070 duplicado) e 4.54 (regra do Auxílio Transporte e INSS).

**Antes de entregar:** (a) testar no app o fluxo de competência mês a mês e o pré-preenchimento do piso (nada disso foi aberto no navegador nesta sessão, só validado por script); (b) rebuild e teste do `.exe` (pendência 4.35 cobre também estas mudanças); (c) **nenhuma alteração desta sessão foi commitada**; o arquivo `Verificação do PISO 1.XLSX` na raiz está sem versionar (decidir se entra no repositório).

## 28. Sessão 06-07/10 — regras de IPSEMG e análise da nova consulta de dados funcionais

### 28.1 ✅ Concluído (06/10, commit `4140063`) — regras de IPSEMG

- Detalhes, fórmulas e dúvidas para a área na pendência **4.65** (bases do IPSEMG mensal e do 13º, regras da Lei 25.143/2025 não aplicadas). Material de referência da conversa com a área (Leud), print da calculadora e a lei ficam em `gestao/ipsemg/` (a pasta foi movida para `gestao/`).
- Resumo do implementado: IPSEMG titular (1411/7801) = base × 3,2% **sem o 13º**; dependentes 3,2% (816/8116) com a mesma calculadora; IPSEMG 13º (1549/7701) = (13º + GIEFS 13º + Piso 13º) × 3,2%, campos pré-preenchidos do histórico e editáveis; filhos menores de 21 (1419/9619) e de 21 a 39 anos (815/8115) como campo editável com R$ 60 / R$ 90 de default e help; a verba "IPSEMG Filho 21 a 39 anos" (sem código) foi removida. Arquivos: `calculadoras/ipsemg.py`, `ipsemg_13.py`, `ipsemg_filho.py`, `factory.py`, `data/tabelas.json`, `ui/config.py`, `ui/selecao_verba.py`.

### 28.2 Análise do CSV novo (`data/dados_funcionais_calculadora_verbas.csv`)

- **Tamanho:** ~37,7 mil linhas, 34.782 vínculos (MASP + admissão), 22.784 servidores. Todas as datas fim são anteriores a 24/09/2026: **não há servidores ativos** (inverso da consulta antiga). Datas em `dd/mm/aaaa`.
- **Formato:** cabeçalho `Data Início` (com acento); MASP vem como `1172928/2` (com `/` antes do dígito verificador) e com zero à esquerda (`0616904/9`), enquanto a coluna `Masp/Admissão` já vem sem zeros (`61690492`). O campo de MASP do app é só dígitos (a UI formata com `-`).
- **Linhas malformadas (versão de 07/10 17:55):** as linhas 27434-27435 (NAELIA FERREIRA ROSA LIMA) têm o código de carreira como `74 305,"PENF"` (valor sem aspas + outro valor), gerando 12 campos; o importador (pandas) recusa o arquivo inteiro ("Expected 11 fields in line 27435, saw 12"). A última linha também vem vazia.
- **Vários registros por vínculo:** 2.539 vínculos (5.425 linhas) têm 2 a 9 linhas, nunca idênticas. Dois padrões:
  - **Prorrogação/renovação do mesmo contrato:** mesma data de início e **só a data fim muda** (760 combinações MASP+admissão+início; cargo, símbolo, nível, grau e CH iguais em todas, exceto uma). Exemplos: gaps de ~1 dia (ajuste de data), de ~365 dias (prorrogação anual, ex.: 04/02/2024 com fim 03/02/2025 e 03/02/2026) e vínculos com 4 a 9 prorrogações (início 01/02/2021, fins de 31/01/2022 a 03/06/2025).
  - **Períodos diferentes** (data de início diferente) dentro da mesma admissão: renovações após intervalo (ex.: mesma admissão com 2016-2021 e 2023-2025) ou mudança de nível/símbolo (~170 vínculos). Em alguns casos o **número de admissão é reaproveitado para outro cargo** (ex.: AUAS em 2009 e PENF em 2021 na mesma admissão). 758 vínculos têm períodos sobrepostos.
  - O importador antigo guardava uma linha por `masp_admissao` ("a última do arquivo vale"), escolha **arbitrária**.
- **Carga horária (CH):** 53% vazia (19.843) e 1.496 linhas com `#MULTIVALUE` (exibidas como CH 0 no app).
  - `#MULTIVALUE` é erro do **SAP BusinessObjects (Web Intelligence)**: a fórmula esperava um valor e encontrou vários no contexto (hipótese: o mesmo cargo/período pago com mais de uma CH). Concentrado em PENF (1.027), MED (311), AGAS (78) e TOS (49); em nenhum vínculo com `#MULTIVALUE` há outra linha com CH válida.
  - CH vazia: carreiras antigas (C056, C049, C088, C043, C095, C120, AUAS...) têm **0%** de CH; por ano de início do contrato, só ~4% em 2009, ~30% em 2013, ~76% em 2015 e ~90-95% de 2016 em diante. Parece não existir CH registrada para registros antigos.

### 28.3 Tentativa de implementação (revertida) — vinculação MASP + admissão + data de admissão

- **Desenho testado (via script, sem navegador) e depois revertido a pedido do usuário** (o código voltou ao último commit; o usuário vai trabalhar numa melhor visualização dos dados antes de decidir):
  - MASP e nº de admissão normalizados (só dígitos, sem zeros à esquerda; `1172928/2`, `1172928-2` e `11729282` iguais); cabeçalhos normalizados (acento/caixa); coluna `Masp/Admissão` deixa de ser obrigatória.
  - Tabela `servidor_periodos` com chave (MASP, admissão, data de início); na importação, mesmo vínculo e mesma data de início ficam com a linha de **maior data fim**. Resultado com o CSV de 06/10: 36.856 períodos de 22.784 servidores.
  - Fluxo na tela (**comportamento escolhido**): MASP + admissão preenchem **só o nome**; os demais campos (datas, cargo, nível, grau, CH) ficam vazios até o técnico **escolher o período** no **seletor de datas de admissão** (ex.: `26/08/2023 → 25/08/2025 · PENF4`) **ou informar a data** no campo **Data de Admissão** (continua editável). Data que existe na base preenche cargo, nível, grau, CH e data fim; o seletor tem a opção **"Outra data (digite abaixo)"** para o **preenchimento manual** quando nenhum período corresponde; data inexistente mostra aviso com as datas disponíveis e mantém os demais campos como digitados.
  - Cuidado técnico: seletor com `key` incluindo a data atual (reposiciona ao mudar a data) e callbacks `on_change` que aplicam o período e incrementam `servidor_nonce`.
- **Ponto de atenção:** manter a maior data fim é suficiente para o cálculo (cargo/nível/grau/CH são iguais nas prorrogações), mas a data fim exibida é a da última prorrogação; para competências intermediárias poderia ser útil listar as prorrogações no seletor (ex.: quando a diferença de data fim passar de ~31 dias).

### 28.4 Filtrar a consulta por carreira?

- A `tabela_cargos` do app só cobre **PENF, MED, TOS e AGAS**; para as demais carreiras (MEDRE e as antigas) o app não acha o vencimento, filtrando ou não.
- Filtrando o CSV atual por essas 4 carreiras: 20.831 de 37.666 linhas (55%), 12.894 servidores, e a CH válida sobe de 47% para 69%. Sairiam as carreiras antigas e MEDRE (3.008 linhas).
- **Decisão pendente:** se os técnicos pagam atrasos de servidores dessas outras carreiras. Se sim, melhor **não filtrar** (o app ainda preenche nome, datas e cargo) e corrigir `#MULTIVALUE`/CH nas 4 carreiras; se não, filtrar na consulta do BO.

### 28.5 O que pedir à equipe da consulta (SAP BusinessObjects)

1. Resolver o `#MULTIVALUE` da carga horária (uma CH por período, ou uma linha por CH).
2. Informar qual CH vale para as carreiras antigas/anos sem CH registrada.
3. Corrigir o código de carreira que veio com dois valores (`74 305` + `PENF`) e a linha final vazia.
4. Incluir uma coluna que identifique o contrato (ou a data de admissão original) para separar contratos que reaproveitam o número de admissão, e confirmar que as repetições só com data fim diferente são prorrogações e não duplicidade.
5. Confirmar se a consulta deve trazer ativos e inativos juntos.
- **Acesso ao SAP:** discutida a possibilidade de integrar o Claude ao BO. Como o acesso é pelo navegador (BI Launchpad), o caminho mais simples é a extensão Claude in Chrome para ler as fórmulas da consulta (somente leitura, evitando dados pessoais na tela; confirmar antes a política de uso/LGPD com a TI). Nada configurado ainda.

### 28.6 🟡 Próximos passos

- Concluir a decisão da 4.66 (vinculação, filtro por carreira, ativos + inativos) e, então, reaplicar o desenho da 28.3 seguindo a receita da **28.7** (inclui importação tolerante a linhas malformadas). Inconsistências da consulta já filtrada (`data/Relatório 1.csv`) na **28.8**.
- Pendências 4.65 (bases do IPSEMG) e 4.35 (rebuild e teste do `.exe` com as mudanças recentes).

### 28.7 🟡 Plano de reaplicação (alterações revertidas em 07/10) — receita para retomar

O código foi revertido com `git checkout` (nada foi commitado, não há branch/stash com ele). Esta é a receita para refazer; depende da decisão da 4.66. Todos os cenários abaixo já foram validados uma vez via `streamlit.testing.v1.AppTest`, com a base importada num banco temporário (`CALCULADORA_DB`).

**Arquivos e mudanças**

1. `data/armazenamento_local.py` (esquema SQLite)
   - `DROP TABLE IF EXISTS servidores;` (esquema antigo, a base precisa ser reimportada; `analise_ativa` é preservada) e nova tabela `servidor_periodos (masp, numero_admissao, data_inicio NOT NULL, nome, data_fim_efetiva, cod_carreira, simbolo_vencimento, nivel, grau, carga_horaria, PRIMARY KEY (masp, numero_admissao, data_inicio))`. `data_inicio` vazio = `''`.
2. `data/provedor_servidores.py`
   - `normalizar_identificador(valor)`: só dígitos e sem zeros à esquerda (`0616904/9`, `0616904-9` e `6169049` → `6169049`; trata `1234567.0` do Excel). Usado na importação **e** na busca.
   - `_normalizar_cabecalho`: NFKD sem acento + casefold + espaços; `_ler_planilha` renomeia as colunas para os nomes canônicos (aceita "Data Início"). `COLUNAS_OBRIGATORIAS` passa a ter `Data Início` e **perde** `Masp/Admissão`.
   - Importação: chave `(masp, admissão, data_inicio)`; repetida → fica a de **maior data fim** (sem data fim vence). `info_base` passa a contar `COUNT(DISTINCT masp)`.
   - `buscar_servidor` vira `buscar_periodos(masp, admissao) -> list[dict]`, ordenada por `COALESCE(NULLIF(data_fim_efetiva,''),'9999-12-31') DESC, data_inicio DESC`; `nivel` romano → arábico como antes (`NIVEL_ROMANO_PARA_ARABICO`).
   - **Melhoria nova (não feita antes):** tolerar linhas com número de campos diferente (ignorar e **listar** as ignoradas em vez de recusar o arquivo; hoje o pandas aborta com "Expected 11 fields"). Aceitar CSV com espaços antes das aspas (`skipinitialspace`), pois o arquivo foi reformatado no editor.
3. `ui/form_servidor.py`
   - Helpers de módulo: `_rotulo_periodo` (`início → fim · símbolo`), `_aplicar_periodo(ds, p)` / `_limpar_periodo(ds)` (preenchem nome, `dt_admissao`, `dt_fim_efetiva`, cargo, nível, grau e `ch_semanal`), callbacks `_ao_escolher_periodo(key)` e `_ao_digitar_data_admissao(key)` (re-consultam os períodos, aplicam e fazem `servidor_nonce += 1`).
   - `bloco_periodo = st.container()` criado entre a linha MASP/Admissão/Nome e a linha das datas, para o seletor aparecer acima das datas.
   - A busca roda `buscar_periodos` a cada render (sem cache; também faz o seletor aparecer ao restaurar a análise); se `busca_atual != ultima_busca_servidor`: nonce++, `servidor_encontrado = bool(periodos)`, preenche **só o nome** (`periodos[0]["nome"]`) e limpa o restante (datas, cargo, nível, grau, CH) ou limpa tudo se não achar. O `_aplicar_periodo` (todos os campos) só roda a partir do seletor ou da data digitada.
   - Seletor sempre que houver ao menos um período (com a opção "Outra data (digite abaixo)" ao final); `key = f"{nonce}::periodo::{data_atual}"` (a data na key recria o seletor posicionado no período certo; sem match → "Outra data"). Campo `Data de Admissão` com `on_change`. Aviso (`st.warning`) quando a data não existe entre os períodos, listando as datas disponíveis; mensagem de sucesso informa a quantidade de períodos e orienta a escolher a data.
4. `desktop/build_exe.md`: colunas obrigatórias novas, múltiplos períodos por vínculo, e o aviso de que a base antiga é descartada (reimportar a planilha).

**Testes que passaram (AppTest, MASP `1242103-8`, admissão 2)**: (1) busca → 2 períodos (versão testada preenchia o período mais recente; na versão escolhida os campos ficam vazios até escolher a data); (2) escolher o período 13/09/2016 → data fim 31/01/2021; (3) digitar 26/08/2023 → volta ao período de 2023; (4) digitar 01/01/2020 → aviso, demais campos mantidos; (5) vínculo com um período só (`0616904-9`, adm. 3) → na versão testada preenchia direto; na escolhida também exige escolher a data; (6) MASP inexistente → limpa o cabeçalho e mostra "não encontrado".

**Comportamento de preenchimento (decidido em 07/10)**
- MASP + nº de admissão preenchem **apenas o nome**. O restante (datas, cargo, nível, grau, CH) só é preenchido depois que o técnico **escolhe o período do contrato** no seletor de datas de admissão **ou informa a data** no campo editável; se nenhum período corresponder, vale a opção "Outra data" e o **preenchimento manual** (com aviso listando as datas existentes). Evita preencher um período que pode não ser o do pagamento, ao custo de um passo a mais mesmo quando há um período só.
- A versão testada em 07/10 (revertida) preenchia tudo com o período mais recente já na busca; para chegar ao comportamento acima, basta não aplicar `periodos[0]` na busca além do nome (ajuste refletido na receita).

**Pontos em aberto para a retomada**
- Seletor das prorrogações (mesma data de início, só a data fim muda): hoje fica só a de maior data fim; avaliar mostrar todas quando a diferença passar de ~31 dias.
- Não foi aberto no navegador; validar o visual (seletor entre as linhas de campos).
- `scripts/populate_servidores.py` ainda usa o Supabase (obsoleto desde a seção 25) e a chave `masp_admissao`; não foi tocado.
- Reimportação obrigatória ao atualizar (esquema novo). Avisar os técnicos.

### 28.8 Inconsistências na consulta filtrada (`data/Relatório 1.csv`, 07/10)

Filtro aplicado: só as carreiras PENF, TOS, AGAS e MED (sem variações de código). 20.833 linhas, 12.894 servidores, 18.142 vínculos. As linhas malformadas (12 campos) sumiram; datas todas válidas; MASP sempre `dddddd/d`; nenhum MASP com dois nomes. (O arquivo está reformatado com espaços antes das aspas, o que quebra o importador atual.)

1. **Só 69% das linhas acham o vencimento no app** (carreira + nível + grau + CH): 4.500 com CH vazia, 1.467 `#MULTIVALUE`, 568 com grau fora da tabela, 5 com nível fora.
2. A **CH é atributo do vínculo, não do período**: nenhum vínculo tem CH em estados mistos nem duas CH válidas (hipótese: `#MULTIVALUE` = vínculo com várias CH cadastradas).
3. **37% dos servidores (4.796 de 12.894) não têm nenhuma CH válida**; contratos de 2009-2013 têm CH válida em 10-40% das linhas; de 2016 em diante ~93%, caindo a 86-90% em 2022+ por causa do `#MULTIVALUE`.
4. **Símbolo `CMED7` (671 linhas, MED nível I, graus C e H, início 2009-2013)** é de plano de carreira médica antigo; grau C/H não existe em `tabela_cargos`. Risco: se o técnico informar nível 1/grau A, o app mostra o vencimento de outro plano. **Perguntar à unidade qual a tabela do CMED7.**
5. 6 linhas MED com CH 36 (todas CMED7, 2009), que a tabela não conhece (só 12 e 24).
6. 17 vínculos com **carreira diferente na mesma admissão** (número reaproveitado; ex.: PENF em 2009 e AGAS em 2023).
7. **144 períodos com duração de 0 dias** (início = fim; ex.: 06/12/2017 a 06/12/2017); a conferir com a área (cancelamento? data fim errada?).
8. 2.348 vínculos com mais de uma linha: em 604 só a data fim muda (prorrogações), em 606 há períodos sobrepostos; 37 períodos com mais de 10 anos e 1.076 com mais de 5.
9. PENF nível 1 (3 linhas) e nível T (2 linhas) não existem na tabela de cargos.
10. 3.556 servidores têm mais de uma admissão (normal; relevante para a vinculação da 28.7).

## 29. Sessão 09/10 — mesclagem das duas abas da nova consulta (`data/Novo_documento.xlsx`)

### 29.1 Contexto

A consulta passou a ser entregue em **uma planilha com dois relatórios (abas)**, com as mesmas colunas de dados funcionais. A aba 2 ("Relatório 3") acrescenta `Ano/Mês Referência` (competência paga) e traz a **carga horária (CH) sempre numérica**. A aba 1 ("Relatório 1", 15.567 linhas) tem 1.445 linhas com `#MULTIVALUE` e 53 com CH vazia. A aba 2 (11.854 linhas) deve ser **mesclada à aba 1** para corrigir a CH. O resultado **popula a tabela `servidores` do SQLite local** e continua sendo a única referência do pré-preenchimento do cabeçalho (`buscar_servidor`). Nada foi implementado nesta sessão (só análise e decisão de regra).

### 29.2 Regra de identidade do contrato (decidida em 09/10)

> **Mesmo MASP + mesmo Nº de Admissão + mesma Data de Início = o mesmo contrato**, independentemente da Data Fim Efetiva.

- A chave de mesclagem entre as abas é, portanto, **(MASP, Nº Admissão, Data Início)**, com MASP e admissão normalizados (ver 28.7). A **Data Fim não entra na chave**.
- **Por quê:** a mesma data de início aparece com data fim diferente por **prorrogação** (prazos maiores, como 1 ano) ou por **inconsistência/ajuste de lançamento** (prazos menores, de um a poucos dias). Em ambos os casos é o mesmo contrato, com a mesma carga horária.
- **Evidência (testada em 09/10):** das 1.445 linhas `#MULTIVALUE`, a chave de 3 colunas resolve **1.146** e a de 4 colunas (com data fim) só **1.134**. As 12 de diferença têm exatamente o mesmo MASP, admissão e início nas duas abas, e só a data fim muda (ex.: 13803945/6, início 21/05/2024: fim 21/05/2025 na aba 1 × 20/05/2025 na aba 2; 15323744/1, início 27/09/2022: fim 26/09/2024 × 26/09/2023; 13053434/3, início 15/04/2021: fim 03/05/2021 × 30/06/2021). A aba 2 traz a data fim vigente na competência paga, por isso há 322 chaves de 3 colunas com mais de uma data fim nela.
- **A CH é atributo do contrato (início), não da prorrogação:** na aba 2 nenhuma chave de 3 colunas tem mais de uma CH distinta; nos períodos `#MULTIVALUE` resolvidos, também nenhum tem CH ambígua.
- **Consequência para o registro final:** a Data Fim (e demais campos) vêm da **aba 1**, que é a base de referência; a aba 2 contribui só com a CH. Entre prorrogações do mesmo contrato, vale a de maior data fim (já previsto na 28.7). Se algum dia a aba 2 trouxer mais de uma CH para a mesma chave, deixar a CH vazia e contar a linha como ambígua no resumo da importação.

### 29.3 Resultado esperado da mesclagem (com `Novo_documento.xlsx`)

- **1.146 de 1.445** `#MULTIVALUE` corrigidos pela chave de 3 colunas (~79%).
- **299 restantes** têm um período (data de início) que não existe na aba 2: 124 sem nenhum registro do vínculo na aba 2; 157 com o vínculo presente e CH única em outro período; 18 com CH diferentes entre os períodos do vínculo. Decisão proposta: **não inferir pela CH do vínculo**; deixar a CH vazia, contar no resumo da importação e avisar o técnico na tela para informar manualmente (a inferência seria opcional, só para os 157, por não ser segura).
- As 53 linhas com CH vazia na aba 1 não são resolvidas pela aba 2 (nenhuma delas aparece lá).
- Nome, carreira, símbolo, nível e grau não divergem entre as abas.

### 29.4 ✅ Implementado (09/10) — mesclagem das abas na importação

- **Leitura (`data/provedor_servidores.py`):** `.xlsx` lido com todas as abas (`sheet_name=None`); a aba com a coluna `Ano/Mês Referência` é o relatório de CH, a outra é a base. Cabeçalhos aceitam variação de acento/caixa ("Data Início" = "Data Inicio"). `Masp/Admissão` deixou de ser obrigatória (conferido: é sempre MASP + Nº Admissão; o app recalcula). CSV simples continua aceito (sem correção de CH), agora também com espaços antes das aspas (`skipinitialspace`) e **tolerante a linhas malformadas** (descartadas e contadas, em vez de recusar o arquivo; a contagem é linhas do arquivo − linhas lidas, porque o pandas descarta algumas, como as de aspas quebradas, sem avisar).
- **Mesclagem:** mapa `(MASP, Nº Admissão, Data Início) → CHs numéricas` da aba de CH; para cada linha da base com CH `#MULTIVALUE`/vazia: 1 CH → preenche (**corrigida**); mais de 1 → fica sem CH (**ambígua**, failsafe: 0 casos hoje); chave inexistente → fica sem CH (**indefinida**). Linhas com CH válida não mudam; o resto da linha vem da base. MASP e demais chaves **não são normalizados** na importação (as abas vêm no mesmo formato); só a regra já existente que tira o `.0`.
- **Gravação:** a base guarda as linhas da consulta **como vieram, um registro por contrato** (inclusive vários para o mesmo MASP + admissão). `servidores` ganhou `id` autoincremento e `masp_admissao` virou coluna comum (recalculada); `_migrar` em `data/armazenamento_local.py` descarta a tabela do esquema antigo (a base precisa ser **reimportada**; `analise_ativa` é preservada).
- **Resultado com `Novo_documento.xlsx`:** 15.567 registros (8.308 servidores); 1.146 CH corrigidas, 352 sem correspondência (299 `#MULTIVALUE` + 53 vazias), 0 ambíguas; 15.215 registros (97,7%) com CH válida.
- **Resumo da importação:** `ResultadoImportacao` ganhou `servidores`, `linhas_malformadas`, `tem_aba_ch`, `ch_corrigida`, `ch_ambigua`, `ch_indefinida`; é mostrado na mensagem após importar e **guardado na tabela `meta`** (`base_resumo`), aparecendo como "Última importação" no painel da base. Não há colunas novas na base: CH 0 já indica "sem CH".
- **Busca provisória (substituída em 14/10 — ver 29.5):** `buscar_servidor` devolvia **um** registro (o de maior data fim); agora é `buscar_contratos`.
- **MASP no cabeçalho:** o campo normaliza ao sair (`on_change_normalizar_masp` / `FormatadorCampos.masp_digitado`): só dígitos e sem zeros à esquerda (`0847104-7` → `8471047`); o help avisa que o MASP pode ter 7 ou 8 dígitos. Motivo: 139 + 107 linhas das abas têm MASP de 7 dígitos (zero à esquerda perdido na exportação para número); decidido **não** completar com zero (`zfill`).
- **Validado:** importação do xlsx real, do `Relatório 1.csv` (espaços antes das aspas), CSV com linha malformada, planilha inválida (base mantida), migração do esquema antigo e AppTest do cabeçalho (`0847104-7` + admissão 3 encontra o servidor). Não foi aberto no navegador.

### 29.5 ✅ Implementado (14/10) — escolha do contrato no cabeçalho

**Como ficou** (o plano original segue abaixo, para histórico):

- `data/provedor_servidores.py`: `buscar_servidor` foi substituído por **`buscar_contratos(masp, admissão)`**, que devolve uma lista (mais recente primeiro). Um contrato = uma data de início; linhas com o mesmo início (prorrogações) viram **um só**, com a maior data fim (sem data fim = a mais recente) — decisão adotada para o ponto em aberto do item 4. Se a linha escolhida estiver sem CH e outra do mesmo início tiver, usa a CH da outra. Nível romano → arábico como antes.
- `ui/form_servidor.py`: ao preencher MASP + admissão, só o **nome** é preenchido; datas, cargo, nível, grau e CH ficam vazios. Surge o seletor **"Contrato (data de admissão)"** (`01/02/2020 → sem data fim · TOS1`), com "Selecione o contrato..." e "Outra data (digite abaixo)". Escolher um contrato preenche datas, cargo, nível, grau e CH; "Outra data" esvazia só as datas e deixa o resto para edição manual; "Selecione..." limpa tudo.
- Digitar no campo **Data de Admissão** uma data que é início de um contrato da base seleciona e aplica esse contrato; data inexistente vira "Outra data".
- Contrato escolhido com CH 0 mostra aviso sob o campo de CH semanal ("informe manualmente").
- Mecânica: callbacks `_ao_escolher_contrato` e `_ao_digitar_data_admissao` aplicam o contrato em `dados_servidor` e incrementam `servidor_nonce`; a key do seletor inclui o nonce e o callback já grava a opção na key nova. Na primeira renderização (análise restaurada) a posição do seletor vem da data de admissão do cabeçalho. A consulta roda a cada renderização (sem cache), pois a base pode ser reimportada.
- **Validado via `streamlit.testing.v1.AppTest`** (banco temporário): busca com 2 contratos (+ prorrogação colapsada), escolha de cada contrato, contrato sem CH (aviso), data digitada existente e inexistente, "Outra data", troca de servidor e MASP inexistente. **Não foi aberto no navegador.**
- Ainda em aberto: mostrar as prorrogações quando a diferença de data fim for grande (hoje só a maior data fim aparece); `date_input` tem `max_value=hoje`, então data fim futura na base lançaria exceção (já era assim).

**Plano original:**

Hoje, com mais de um contrato para o mesmo MASP + admissão (1.638 vínculos na planilha de 09/10, ex.: 12421038/2 com 13/09/2016 e 26/08/2023), o cabeçalho recebe o de maior data fim, sem o técnico saber. Plano:

1. Buscar **todos** os contratos do MASP + admissão (`buscar_contratos`, ordenados por data fim) e puxar o **nome** do servidor assim que MASP e admissão forem preenchidos.
2. Exibir o **seletor de contratos** pelo conjunto de datas (ex.: `13/09/2016 → 31/01/2021 · PENF4`), com a opção "Outra data (digite abaixo)" para o preenchimento manual, e o campo Data de Admissão continuando editável (digitar uma data existente seleciona o contrato).
3. Só ao escolher o contrato preencher datas, cargo, nível, grau e CH (comportamento decidido em 07/10; ver 28.3 e a receita 28.7, que vale como base: `key` do seletor com a data atual, callbacks `on_change` e incremento de `servidor_nonce`).
4. Prorrogações (mesma data de início, só a fim muda): decidir se aparecem todas no seletor ou só a de maior data fim (hoje a base guarda todas).
5. Aviso na tela quando o contrato escolhido ficar sem CH (CH 0), orientando a informar manualmente; testar via AppTest e abrir no navegador.

### 29.6 🟡 Pendente

- Testar o seletor de contrato no navegador (só AppTest até aqui) e rebuild do `.exe`.
- Confirmar com a equipe da consulta: 299 `#MULTIVALUE` sem correspondência na aba de CH + 53 CH vazias (item 1 da 28.5, restante) e se a entrega será sempre `.xlsx` de duas abas.
- Reimportar a planilha em todas as unidades ao atualizar o app (esquema novo); rebuild e teste do `.exe` (4.35).
- `scripts/populate_servidores.py` segue obsoleto (Supabase).

## 30. Revisão guiada das últimas implementações (em andamento — iniciada em 14/10)

Revisão feita pelo usuário, aos poucos, do fluxo de importação e tratamento da base de servidores (seções 25, 28 e 29; commit `2d1e4ab`). Ordem planejada: **top-down**, seguindo a ordem de chamada.

### 30.1 Progresso

| Etapa | Arquivo / trecho | Status |
|---|---|---|
| 1 | `ui/base_servidores.py` (`_formatar_resumo`, `render`, upload + botão "Importar base", `session_state` + `st.rerun()`) | ✅ revisado (14/10) |
| 2 | `data/provedor_servidores.py` → `importar_planilha`, em duas passadas: (a) esqueleto, com as chamadas como caixa-preta; (b) aprofundar cada helper | 🟡 **próximo (15/10)** |
| 3 | `data/armazenamento_local.py` (`conexao()`, esquema, `_migrar`, `caminho_banco`) | ⏳ |
| 4 | `buscar_contratos` (antes `buscar_servidor`; substituído em 14/10, ver 29.5) + `NIVEL_ROMANO_PARA_ARABICO` | ⏳ |
| 5 | `ui/form_servidor.py` (uso da base no cabeçalho **e seletor de contrato novo, ver 30.4**), `utils/formatador_campos.py` e `utils/ui_callbacks.py` (MASP) | ⏳ |
| 6 | `data/tabelas.json` (`tabela_cargos`) + `ProvedorDadosFhemig.buscar_cargo` | ⏳ |

### 30.2 Roteiro da etapa 2 (aprofundamento dos helpers, na ordem em que aparecem)

1. `_ler_planilha` (abas do xlsx, CSV tolerante, `_padronizar_colunas`)
2. `_validar_colunas`
3. `_mapa_carga_horaria` (por que o mapa usa `set`)
4. `_chave_contrato` (regra MASP + admissão + data de início; ver 29.2)
5. `_parse_data`, `_parse_carga_horaria`, `_numero_inteiro_como_texto`
6. Loop de `importar_planilha` e a correção da CH (corrigida / ambígua / indefinida)
7. Gravação: transação (`DELETE` + `INSERT`) e a tabela `meta`

### 30.3 Anotações da revisão da etapa 1

- `info_base()["total"]` = servidores (MASPs distintos); `["registros"]` = linhas/contratos. `registros` não é usado em nenhum lugar hoje.
- Mensagem de sucesso (`_mensagem_importacao`) é de uso único (`pop`) e sobrevive ao `st.rerun()` via `session_state`. **Possível melhoria:** ela é desenhada dentro do expander, que fica recolhido após a importação (`expanded=vazia` e a base já existe); o técnico pode não vê-la. Opções: manter o expander aberto enquanto houver mensagem pendente ou exibi-la fora dele. Não implementado; não conferido no navegador.
- O banco fica em `data/calculadora.db` (código-fonte) ou `%LOCALAPPDATA%\CalculadoraFhemig\calculadora.db` (`.exe`); são bases separadas.

### 30.4 Alterações feitas em 14/10 para revisar (seletor de contrato — plano 29.5, ainda sem commit)

Implementadas **depois** do commit `2d1e4ab`, no working tree. Rever junto com as etapas 4 e 5 do roteiro (30.1). Detalhes de comportamento na seção 29.5.

**Arquivos alterados**
- `data/provedor_servidores.py`: `buscar_servidor` (um registro) → **`buscar_contratos`** (lista). Agrupa por `data_inicio` (prorrogações viram um contrato só, com a maior data fim; sem data fim = a mais recente); se a linha escolhida está sem CH e outra do mesmo início tem, usa a CH da outra; nível romano → arábico como antes. Ordena do mais recente ao mais antigo.
- `ui/form_servidor.py`:
  - helpers de módulo: `_rotulo_contrato`, `_contrato_da_data`, `_aplicar_contrato`, `_limpar_contrato`, `_trocar_contrato`, `_ao_escolher_contrato`, `_ao_digitar_data_admissao` (constantes `SEM_CONTRATO` e `OUTRA_DATA`);
  - `bloco_contrato = st.container()` criado entre a linha MASP/Admissão/Nome e a linha das datas, para o seletor aparecer acima delas;
  - a consulta agora roda **a cada renderização** (antes só quando MASP/admissão mudavam); a busca nova preenche só o nome e limpa o resto;
  - `date_input` de Data de Admissão ganhou `on_change`; aviso de CH ausente sob a CH semanal.
- `contexto.md`: seção 29.5 marcada como implementada; seção 30 (este roteiro); contagens de verbas corrigidas (36 módulos, 41 classes, 71 verbas) nas seções 1 e 2.

**Pontos de atenção**
1. **Mecânica de estado (a parte mais delicada):** os callbacks alteram `dados_servidor` e incrementam `servidor_nonce`; a key do seletor é `"{nonce}::contrato"` e o callback já grava a opção escolhida na key **nova**. Na primeira renderização (ex.: análise restaurada) a posição do seletor vem de `ds["dt_admissao"]`. Se algo ficar "preso" ou o seletor voltar para "Selecione...", olhar primeiro essa troca de nonce.
2. **Prorrogações:** hoje só a de maior data fim aparece. Decidir com a área se vale listar todas quando a diferença de data fim for grande (regra de corte a definir).
3. **Sem CH na base (CH = 0):** o contrato é aplicado normalmente e só aparece o aviso para informar manualmente. Não há coluna de status: CH 0 significa "sem CH".
4. ✅ **Corrigido em 17/12 (limite agora é 2100):** `date_input` com `max_value=hoje` lança exceção se a base tiver data fim futura (contrato ativo com data fim posterior a hoje).
5. **Colunas de data:** "Outra data" esvazia só as datas (cargo, nível, grau e CH ficam para edição); "Selecione o contrato..." limpa tudo menos o nome.
6. **`scripts/populate_servidores.py`** segue obsoleto (Supabase) e usa a chave antiga `masp_admissao`.

**Validação feita:** `streamlit.testing.v1.AppTest` com banco temporário (`CALCULADORA_DB`), 8 cenários (busca com 2 contratos e prorrogação colapsada, escolha de cada contrato, contrato sem CH, data digitada existente e inexistente, "Outra data", troca de servidor, MASP inexistente). **Não foi aberto no navegador** — conferir o visual do seletor entre as linhas de campos ao revisar.

### 30.5 Filtro "Piso Enfermagem" no radio de tipo de verba (14/10)

- `ui/selecao_verba.py`: `FILTROS_TIPO_VERBA` deixou de mapear rótulo → tipo e passou a mapear rótulo → regra `(nome, meta) → entra na lista?`. Nova opção **"Piso Enfermagem"** no radio (Todas / Vantagens / Descontos / Piso Enfermagem): lista as 7 verbas cujo nome começa com "Piso Enfermagem" (Dias, Meses e 13º, Atraso/Reposição, e Desconto). Só filtra o select; o cálculo não muda. Validado via AppTest. Padrão pronto para replicar a outras famílias (Vencimento Básico, Abono, GRS, GIEFS) se pedirem.

---

## 31. Sessão 17/12 — valores que sobravam de lançamentos e servidores anteriores

> **Origem:** teste da equipe central de taxação.

**Corrigido**
- **Lista de cálculos → campos das verbas** (`ui/selecao_verba.py`): o valor puxado da lista era regravado em `valores_digitados` e reaparecia após "Limpar lista". Agora só o que foi digitado sem lançamento de origem é guardado. Vale para adicional noturno, gratificação de final de semana, 13º, GIEFS 13º, Piso 13º, ajuda de custo e "Outras Vantagens" do INSS.
- **"Limpar lista", "Remover último" e "Remover selecionadas"** passam por `_substituir_historico`: se o valor de origem de algum campo mudou, ele é descartado e, com a verba aberta, os campos são recriados e o resultado já calculado sai da tela.
- **Vencimento básico** (`ui/form_servidor.py`): zerado quando cargo, nível, grau ou CH estão incompletos (antes ficava o do servidor/contrato anterior, sem aparecer na tela).
- **Troca de servidor** (nova busca por MASP/admissão): limpa todos os valores digitados nas verbas (GIEFS, GRS, dias...) e o resultado na tela. Informar o primeiro MASP não limpa nada. Mudança de vencimento/CH/piso no cabeçalho também tira o resultado da tela.

- **Aviso na troca de servidor** (`_render_aviso_troca_servidor`): se a lista de cálculos pertence a outro MASP/admissão, aparece um aviso com "Limpar lista" e "Manter lista". Nada é apagado automaticamente, pois o técnico pode estar só corrigindo o MASP. O dono da lista fica em `dados_servidor["servidor_da_lista"]`, salvo com a análise; voltar ao MASP anterior remove o aviso.
- **Vencimento básico digitado à mão** (`_campo_vencimento`): sobrevive ao F5. Fica em `dados_servidor["vencimento_manual"]` com o cargo/nível/grau/CH a que pertence; é descartado ao trocar de servidor, contrato ou cargo.

- **Data fim futura** (`ui/form_servidor.py`): os campos de data iam só até hoje e quebravam ao selecionar um contrato ativo com data fim posterior. O limite passou para 2100.
- **Documentação:** README reescrito (distribuição pelo `.exe`, lista de verbas, aviso de não publicar na web); árvore da seção 1 sem arquivos que não existem mais; `scripts/` removido (4.41).

**Validação:** AppTest com banco temporário: 18 cenários e abertura/cálculo das 71 verbas. "Remover selecionadas" não foi exercitado (AppTest não simula a seleção de linhas) e nada foi aberto no navegador.

---

## 32. Sessão 17/12 (continuação) — executável e entrega da versão

**Executável**
- Gerado a partir da `main`, com o `.venv` do projeto (Python 3.12, PyInstaller 6.22, Streamlit 1.68), pelos passos de `desktop/build_exe.md`. O arquivo para as unidades é **só** `desktop/dist/CalculadoraVerbasFhemig.zip` (~83 MB, fora do Git); `desktop/build/` é temporário.
- `desktop/calculadora.spec`: `console=True` (resto de depuração do commit `8eb0331`) voltou para `False`.
- `desktop/launcher.py` (`porta_livre`): só tentava o bind em 127.0.0.1, que no Windows funciona mesmo com outro programa ocupando a 8501 em IPv6, e a janela abria nesse outro programa (aconteceu com um `streamlit run` de desenvolvimento aberto). Agora testa conectando em `localhost` e, se ocupada, usa outra porta.
- **Testado no `.exe`** (banco temporário via `CALCULADORA_DB`, dados fictícios, navegador headless): abre em janela, fechar encerra o processo, importação de `.xlsx`, data fim futura, aviso de troca de servidor, vencimento manual restaurado e geração do PDF sem erro (conteúdo do PDF não conferido). `.zip` íntegro e sem planilha, banco ou credencial. **Não testado** em máquina sem Python.

**Entrega**
- Sugestões da CCPT (`gestao/SUGESTÕES_CALCULADORA (1).pdf`, fora do Git por conter MASP): (1) Referência/Vigência, aguardando a lista de verbas; (2) mesmo MASP com várias admissões sem interstício, validado lançar com a consulta atual, mapeando formas de trazer todos os contratos (`BACKLOG.md`, item 3); (3) limpeza dos campos, implementada na seção 31.
- Versão web (Streamlit Cloud) desativada: os apps foram excluídos; uso só pelo executável.
- Branch `feature/executavel-windows-pyinstaller` integrada à `main` pelo PR #3 e removida.

**Pendente**
- 🟡 **Referência e Vigência** (`BACKLOG.md`, item 6): aguardando a lista de verbas da área.
- 🟡 **Limpeza após incluir uma verba:** o item 3 da CCPT pede limpar os campos após a inclusão. O implementado limpa ao remover lançamentos, ao limpar a lista e ao trocar de servidor; depois de "Adicionar à lista", os valores digitados continuam (para reaproveitar entre verbas do mesmo servidor). Confirmar com a área se atende.
- Esconder o botão "Deploy" (`BACKLOG.md`, item 7) na próxima geração do `.exe`.
- Testar o `.zip` em computador sem Python e publicar o link de download no e-mail.
