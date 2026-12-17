Calculadora de Verbas Remuneratórias — Nova versão com ajustes da equipe central de taxação

Prezados, boa tarde!

Segue a nova versão da Calculadora de Verbas Remuneratórias (link de download: [inserir link do novo CalculadoraVerbasFhemig.zip]). Ela traz correções feitas a partir dos testes e do documento de sugestões da equipe central de taxação.

Retorno sobre as sugestões da equipe central
1. Campos "Referência" e "Vigência" (aguardando a área): a proposta é renomear "Competência" para "Referência" e incluir o campo "Vigência", nos moldes do SISAP. Para implementar, aguardamos o envio da lista de verbas que devem ter o novo campo.
2. Mesmo MASP com várias admissões sem interstício (em andamento): foi validado com a área que a calculadora será lançada com os dados no formato atual da consulta. A calculadora já permite escolher entre os contratos que vêm na planilha; os que não vêm continuam com preenchimento manual. Em paralelo, vamos mapear novas formas de trazer todos os contratos na consulta.
3. Limpeza dos campos (implementado nesta versão): valores de lançamentos removidos e de servidores anteriores não permanecem mais nos campos, conforme detalhado abaixo.

Resumo das implementações
Limpeza a partir da lista de cálculos: ao limpar a lista ou remover um lançamento, o valor que ele preenchia em outras verbas também é descartado. Antes, por exemplo, o Adicional Noturno continuava aparecendo no 13º e nas férias mesmo depois de a lista ser limpa.
Limpeza na troca de servidor: ao informar outro MASP ou nº de admissão, os valores digitados nas verbas (GIEFS, GRS, dias etc.) são limpos. O vencimento básico do servidor anterior também deixa de ser usado quando cargo, nível, grau ou carga horária não estão preenchidos.
Aviso de lista de outro servidor: se houver cálculos lançados para outro servidor, a tela avisa e permite limpar ou manter a lista. Isso ajuda a evitar a mistura de lançamentos de servidores diferentes no mesmo PDF.
Vencimento básico digitado manualmente: o valor passa a ser mantido ao fechar e reabrir a calculadora.
Contratos com data fim futura: a seleção desses contratos causava erro na tela, o que foi corrigido.

Orientações de uso
A calculadora passa a ser usada somente pelo aplicativo. O link anterior, pelo navegador (Streamlit), foi desativado.
Quem já importou a planilha de dados funcionais na versão de 14/10 não precisa importá-la de novo. Quem usa uma versão anterior precisa fazer a importação ao abrir esta versão pela primeira vez.

Pontos que precisam de validação
Lista de verbas com o campo "Vigência" (item 1).
Limpeza após incluir uma verba (item 3): depois de "Adicionar à lista", os valores digitados continuam nos campos enquanto o servidor for o mesmo, para evitar redigitação entre verbas. Esse comportamento atende, ou os campos devem ser limpos a cada inclusão?

Agradecemos à equipe central de taxação pelos testes e pelas sugestões.

Fico à disposição para qualquer dúvida.

Att.,
