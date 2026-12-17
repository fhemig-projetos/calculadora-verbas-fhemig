# Backlog — Calculadora de Verbas Remuneratórias (FHEMIG / DIGEPE)

Melhorias possíveis e trabalho técnico em aberto. As dúvidas de regra de negócio que dependem da área continuam em `contexto.md` (seções 4 e 6) e não são repetidas aqui.

**Situação:** 💡 ideia, depende de avaliação · ⏳ aguardando a área · 📋 definido, pode ser feito · 🔗 tratado em outro projeto · 🚧 em andamento · ✅ concluído

| # | Item | Tipo | Situação |
|---|---|---|---|
| 6 | [Campos Referência e Vigência](#6-campos-referência-e-vigência) | Melhoria | ⏳ |
| 7 | [Esconder o botão Deploy do Streamlit](#7-esconder-o-botão-deploy-do-streamlit) | Melhoria | 📋 |
| 1 | [Enviar o PDF diretamente ao SEI](#1-enviar-o-pdf-diretamente-ao-sei) | Melhoria | 🔗 |
| 2 | [Importar a base de servidores automaticamente](#2-importar-a-base-de-servidores-automaticamente) | Melhoria | 💡 |
| 3 | [Incluir todos os contratos na consulta do BO](#3-incluir-todos-os-contratos-na-consulta-do-bo) | Melhoria | 💡 |
| 4 | [Remover o script antigo do Supabase](#4-remover-o-script-antigo-do-supabase) | Limpeza | ✅ |
| 5 | [Corrigir o comando de execução no README](#5-corrigir-o-comando-de-execução-no-readme) | Documentação | ✅ |

---

## 1. Enviar o PDF diretamente ao SEI

Incluir no processo do SEI o PDF gerado pela calculadora, sem que o técnico precise baixar e anexar o arquivo.

A integração com o SEI está sendo desenvolvida **em outro projeto**, por meio de endpoint próprio. Aqui cabe apenas chamar esse endpoint a partir da calculadora quando ele estiver disponível.

## 2. Importar a base de servidores automaticamente

**Hoje:** em cada computador, a pessoa abre a calculadora, seleciona a planilha e clica em "Importar base".

**Proposta:** se a planilha estiver na mesma pasta do executável, a calculadora a importa sozinha ao abrir.

**Pronto quando:**
- a planilha colocada na pasta é importada na abertura seguinte, sem nenhum clique;
- a mesma planilha não é importada de novo a cada abertura, só quando o arquivo mudar;
- a tela informa qual arquivo foi importado e quando;
- se o arquivo for inválido ou estiver aberto no Excel, a base anterior é mantida e a tela explica o problema;
- a importação manual continua disponível.

**A definir:** o nome esperado do arquivo (fixo, ou a planilha mais recente da pasta).

## 3. Incluir todos os contratos na consulta do BO

Verificar se a geração da consulta no BO (SAP BusinessObjects) pode ser melhorada para trazer **todos os contratos de cada servidor**, com suas datas de início e fim. A calculadora já permite escolher entre vários contratos do mesmo MASP e admissão, mas só mostra os que vierem na consulta.

**A verificar com a equipe da consulta:**
- [ ] Há filtros que deixam contratos de fora (ativos, inativos, encerrados, período)?
- [ ] É possível incluir um identificador do contrato, para separar contratos distintos de prorrogações?
- [ ] É possível corrigir as cargas horárias vazias ou com `#MULTIVALUE`?

A calculadora já aceita contratos ativos com data fim futura (corrigido em 17/12/2026).

Ver `contexto.md`, 4.66, 28.5 e 30.4.

## 4. Remover o script antigo do Supabase

Concluído em 17/12/2026: `scripts/populate_servidores.py` e as instruções para executá-lo foram removidos. A base de servidores é importada pela própria tela.

## 5. Corrigir o comando de execução no README

Concluído em 17/12/2026: o README agora indica `streamlit run app.py`.

## 6. Campos Referência e Vigência

Sugestão da equipe central de taxação (CCPT), item 1 do documento de sugestões: renomear o campo "Competência" para "Referência" e incluir o campo "Vigência", nos moldes do SISAP (no SISAP a vigência é uma data, ex.: 01/02/2022).

**Aguardando:** a lista de verbas que devem ter o campo "Vigência", a ser enviada pela área.

**Onde mexer:**
- `ui/selecao_verba.py`: `_render_competencia` (mês/ano, ou só ano nas verbas de 13º), `_render_competencias_meses` (lançamento mês a mês), montagem dos itens da lista (chave `"competencia"`) e coluna "Competência" da tabela.
- `utils/exportador_pdf.py`: coluna "Competência" da tabela de verbas.
- `data/tabelas.json`: lugar natural para marcar quais verbas têm vigência, como já é feito com tipo e código.

**Cuidados:** análises salvas guardam a chave `"competencia"` em cada lançamento. Se a chave for renomeada, ler também a antiga, para não sumir a referência da lista salva nos computadores das unidades.

**Pronto quando:** a tela, a lista e o PDF dizem "Referência"; as verbas da lista pedem a vigência, que aparece na lista e no PDF; uma análise salva antes da mudança abre com as referências preservadas.

## 7. Esconder o botão Deploy do Streamlit

O canto superior do app mostra o botão "Deploy" e o menu do Streamlit, que não servem aos técnicos. Passar `--client.toolbarMode viewer` (ou `minimal`) nos argumentos do `desktop/launcher.py`. Exige gerar o `.exe` de novo, então vale incluir na próxima versão.
