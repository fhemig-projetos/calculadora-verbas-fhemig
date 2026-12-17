# Backlog — Calculadora de Verbas Remuneratórias (FHEMIG / DIGEPE)

Melhorias possíveis e trabalho técnico em aberto. As dúvidas de regra de negócio que dependem da área continuam em `contexto.md` (seções 4 e 6) e não são repetidas aqui.

**Situação:** 💡 ideia, depende de avaliação · 📋 definido, pode ser feito · 🔗 tratado em outro projeto · 🚧 em andamento · ✅ concluído

| # | Item | Tipo | Situação |
|---|---|---|---|
| 1 | [Enviar o PDF diretamente ao SEI](#1-enviar-o-pdf-diretamente-ao-sei) | Melhoria | 🔗 |
| 2 | [Importar a base de servidores automaticamente](#2-importar-a-base-de-servidores-automaticamente) | Melhoria | 💡 |
| 3 | [Incluir todos os contratos na consulta do BO](#3-incluir-todos-os-contratos-na-consulta-do-bo) | Melhoria | 💡 |
| 4 | [Remover o script antigo do Supabase](#4-remover-o-script-antigo-do-supabase) | Limpeza | 📋 |
| 5 | [Corrigir o comando de execução no README](#5-corrigir-o-comando-de-execução-no-readme) | Documentação | 📋 |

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

**Ajuste relacionado na calculadora:** os campos de data do cabeçalho aceitam no máximo a data de hoje. Se a consulta trouxer contratos ativos com data fim futura, selecionar um deles causa erro. Corrigir em `ui/form_servidor.py` antes de usar a consulta ampliada.

Ver `contexto.md`, 4.66, 28.5 e 30.4.

## 4. Remover o script antigo do Supabase

`scripts/populate_servidores.py` enviava a base de servidores para o Supabase, que foi substituído pelo banco local e pela importação de planilha na tela. O aplicativo não usa esse script, e ele não roda mais com as dependências atuais.

Apagar o arquivo e as instruções que ainda mandam executá-lo (`contexto.md`, seção 7). Nada muda para o usuário.

## 5. Corrigir o comando de execução no README

O README manda rodar `streamlit run main.py`, mas o arquivo é `app.py`.
