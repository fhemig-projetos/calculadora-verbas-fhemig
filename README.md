# Calculadora de Verbas Remuneratórias — FHEMIG / DIGEPE

Aplicação para cálculo e conferência de verbas remuneratórias nos Resumos Funcionais da FHEMIG. Feita em Python e Streamlit, roda no computador de cada técnico, sem precisar de rede.

## Distribuição

A calculadora é entregue como executável para Windows (`CalculadoraVerbasFhemig.zip`): basta descompactar e abrir o `.exe`, sem instalar Python. Para gerar uma nova versão, siga [`desktop/build_exe.md`](desktop/build_exe.md).

> **Não publique esta versão na web** (ex.: Streamlit Cloud). Ela não tem login e guarda uma única análise por computador: em um servidor, todos os visitantes veriam e sobrescreveriam os mesmos dados.

## Funcionalidades

- Preenchimento dos dados do servidor por MASP e nº de admissão, com escolha do contrato
- Cálculo das verbas com memória de cálculo
- Lista de cálculos com totais de vantagens, descontos e líquido
- Exportação da análise em PDF
- Análise salva automaticamente no computador e restaurada ao reabrir

## Verbas implementadas

Na maioria dos casos há um par: **Atraso** ou **Restituição** (vantagem) e **Reposição** (desconto).

| Grupo | Verbas |
|---|---|
| Vencimento e reajuste | Vencimento Básico (dias e meses), Aumento Salarial |
| Adicionais | Adicional Noturno, Hora Extra, Gratificação de Final de Semana, Abono de Emergência (dias e meses), PMC |
| GIEFS | Dias, meses, 13º e 1/3 de férias |
| GRS | Dias, meses, 13º e desconto de horas |
| Piso Enfermagem | Dias, meses, 13º e desconto |
| 13º e férias | 13º Salário, 1/3 de Férias, Férias Indenizadas |
| INSS | Mensal e sobre o 13º (tabelas de 2024 a 2026) |
| IPSEMG | Titular, dependentes (3,2%), filhos e 13º |
| Auxílios e custeios | Ajuda de Custo (fixa e variável), Devolução do Custeio da Ajuda de Custo, Auxílio Transporte, Custeio de Alimentação |
| Faltas e licenças | Faltas, Perda Sexto/Oitavo, Licença Maternidade |

Os códigos e tipos de cada verba estão em `data/tabelas.json`.

## Como rodar localmente

No PowerShell, na pasta do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

O app abre em http://localhost:8501. Nas próximas vezes, basta ativar o ambiente e rodar o último comando.

## Base de servidores

A busca por MASP usa uma planilha (`.csv` ou `.xlsx`) importada no painel "Base de servidores", no topo da tela. Sem ela, os dados são preenchidos manualmente. As colunas exigidas estão em [`desktop/build_exe.md`](desktop/build_exe.md).

A planilha e o banco local (`calculadora.db`) contêm dados pessoais e **não devem ser versionados**. O `.gitignore` já exclui `*.csv`, `*.xlsx` e `*.db`.

## Documentação

- [`contexto.md`](contexto.md): arquitetura, regras de negócio, decisões e dúvidas em aberto com a área
- [`BACKLOG.md`](BACKLOG.md): melhorias e trabalho técnico em aberto
- [`desktop/build_exe.md`](desktop/build_exe.md): geração e distribuição do executável
