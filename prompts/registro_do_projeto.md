# Registro do Processo com IA

Este arquivo resume os principais prompts, entregas e ajustes feitos durante a revisão da documentação do projeto. Pedidos rotineiros e mensagens intermediárias não foram transcritos integralmente.

## Etapa: PRD

### Prompt

“Vamos aplicar as melhorias sugeridas em cada documento, começando pelo PRD. Faça as alterações necessárias. Não invente nada. Se não souber responder, me pergunte primeiro. Assim que terminarmos esse arquivo .md, vamos fazer os outros.”

### Entrega da IA

O PRD foi atualizado para identificar a Diretoria como usuária principal; definir os próximos 12 meses como horizonte de planejamento e os últimos cinco anos como período de análise do crescimento; esclarecer que o ranking é uma triagem e não uma previsão de receita; e registrar uma proposta de classificação por quintis, explicitamente pendente de aprovação. Os critérios de sucesso existentes foram mantidos.

### Ajustes realizados

O usuário confirmou a Diretoria, os períodos de 12 meses e cinco anos, e a manutenção dos critérios de sucesso. Depois, decidiu que Selic e IPCA devem servir como contexto econômico, sem entrar no score municipal. A IA atualizou o PRD para redistribuir proporcionalmente os pesos originais entre os três indicadores municipais: população 38,89%, crescimento 27,78% e PIB per capita 33,33%.

## Etapa: SPEC

### Prompt

“Vamos ao próximo arquivo.” O trabalho deveria seguir o PRD atualizado e não presumir decisões ausentes.

### Entrega da IA

O SPEC foi atualizado com referências oficiais das fontes, definições das séries macroeconômicas, unidades, cálculo acumulado do crescimento em cinco anos, normalização por percentis e anos de referência nos dados Gold. A fórmula e o esquema Gold foram alinhados ao PRD, sem score macroeconômico municipal.

### Ajustes realizados

O usuário escolheu percentis para a normalização e a variação acumulada para o crescimento. O dólar ficou fora do ranking, podendo aparecer apenas como contexto. Para a defasagem do PIB, ficou registrada como proposta a utilização do ano mais recente com cobertura municipal em cada indicador, exibindo os anos de referência no dashboard.

## Etapa: AGENTS

### Prompt

“Próximo arquivo.”

### Entrega da IA

O AGENTS foi atualizado para instruir a IA a perguntar quando faltar uma decisão de produto ou metodologia, marcar recomendações como propostas até aprovação, preservar o histórico bruto da camada Bronze e registrar prompts relevantes sem incluir segredos.

### Ajustes realizados

Nenhum ajuste adicional solicitado nesta etapa.

## Etapa: README

### Prompt

“Criei a pasta, você pode criar o arquivo e preencher o que já foi feito? Mas primeiro, vamos seguir com o arquivo README.”

### Entrega da IA

O README foi alinhado ao PRD e ao SPEC. Informa que o projeto está na fase de documentação, resume a fórmula aprovada, identifica as fontes e evita oferecer comandos de execução para código e dependências que ainda não existem.

### Ajustes realizados

Nenhum ajuste adicional solicitado nesta etapa até o momento.
