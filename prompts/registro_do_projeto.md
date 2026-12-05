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

## Etapa: Preparação do Projeto (Etapa 2)

### Prompt

O usuário pediu para conectar o projeto ao Supabase usando o MCP e forneceu os comandos de configuração e autenticação. Em seguida, pediu que a configuração do ambiente Supabase fosse incluída na etapa 2 e que todo esse preparo fosse feito. Também orientou que este registro seja atualizado e que essa obrigação seja documentada se ainda não estivesse prevista.

### Entrega da IA

O servidor MCP do Supabase foi configurado e autenticado. O acesso ao projeto foi confirmado pelo MCP, e não foram encontradas tabelas nos schemas `public` e `gold`. O ambiente foi preparado com `pyproject.toml`, `uv.lock`, dependências da SPEC sincronizadas por UV, `.env.example` e `.gitignore`; o `.env` local recebeu a URL do projeto e mantém vazia a variável da chave secreta para preenchimento local. O README e o plano foram atualizados, e a etapa 2 foi marcada como concluída.

### Ajustes realizados

O escopo da etapa 2 foi ampliado para incluir explicitamente a configuração do ambiente Supabase. A regra de `agents.md` foi detalhada para exigir a atualização deste registro ao concluir cada etapa, incluindo objetivo/resumo do prompt, resposta e ajustes, sem registrar segredos.

## Etapa 3 — Ingestão de dados do IBGE

### Objetivo

Implementar a ingestão dos dados municipais de população e PIB do IBGE, conforme PRD, SPEC e plan.md.

### Prompt ou resumo fiel do prompt

“Começar etapa 3.” A execução deveria ficar restrita à ingestão do IBGE, persistir respostas brutas e metadados nas tabelas Bronze, atualizar os registros da etapa e aguardar autorização antes da etapa seguinte.

### Resposta da IA

Foi criado `src/ingestao/ibge.py` com chamadas `requests` às APIs do SIDRA e de pesquisas do IBGE. População e PIB são consultados por ano e UF, com retry para timeout/erro HTTP, logs, persistência imediata por lote e inserções sem upsert. As respostas completas e os metadados são armazenados nas tabelas Bronze. Uma migration local foi criada e as tabelas `public.bronze_populacao` e `public.bronze_pib` foram aplicadas no Supabase.

### Ajustes realizados

A consulta de PIB per capita usa a API de pesquisas do IBGE (pesquisa 38, indicador 47001), além da tabela SIDRA 5938 para PIB total. Após testes anteriores de autenticação e rede, o session pooler conectou com sucesso. O coletor persistiu 594 lotes de população (2001–2026) e 1.188 lotes de PIB total e per capita (2002–2023) usando `SUPABASE_DB_URL` e `psycopg`; as contagens foram confirmadas no Supabase. O coletor preserva o payload JSON original e acrescenta cada resposta sem sobrescrever registros.
