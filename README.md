# Radar de Expansão

Projeto de treino para apoiar a Diretoria de uma rede de escolas de idiomas na identificação de municípios que merecem análise complementar para expansão. O ranking usa dados públicos e não representa previsão de receita nem garante retorno.

## Situação atual

O projeto está na fase de documentação. Os diretórios de código (`src/`) e o arquivo de dependências (`pyproject.toml`) ainda não foram criados; por isso, a instalação e os comandos de execução ainda não estão disponíveis.

## Como o ranking será calculado

O score municipal será composto por percentis de 0 a 100 para:

- População: 38,89%
- Crescimento populacional acumulado nos últimos cinco anos: 27,78%
- PIB per capita: 33,33%

Selic e IPCA serão apresentados como contexto econômico nacional no dashboard e não entram no score. O dólar também pode aparecer como contexto, fora do ranking.

A classificação do resultado por faixas de prioridade está sugerida no PRD, mas ainda não foi aprovada como regra.

## Fontes de dados

- IBGE: [estimativas populacionais municipais](https://www.ibge.gov.br/estatisticas/sociais/populacao/9103-estimativas-de-populacao) e [PIB dos Municípios](https://www.ibge.gov.br/estatisticas/economicas/contas-nacionais/9088-produto-interno-bruto-dos-municipios.html).
- Banco Central: SGS — meta Selic (série 432), IPCA mensal (série 433) e dólar para venda (série 1, apenas como contexto).

O SPEC prevê usar o ano mais recente com cobertura para todos os municípios em cada indicador. Os anos de referência devem ser exibidos, pois população e PIB podem corresponder a períodos diferentes.

## Arquitetura prevista

`APIs públicas → Bronze → Silver → Gold → Dashboard Streamlit`

Os dados das camadas Bronze, Silver e Gold serão persistidos em tabelas no Supabase PostgreSQL. O SPEC descreve as camadas, tabelas e componentes previstos.

## Documentação

- [PRD](prd.md): objetivo, escopo e regras de negócio.
- [SPEC](spec.md): fontes, arquitetura, dados e fórmula técnica.
- [AGENTS](agents.md): orientações para agentes de IA que atuarem no projeto.
- `prompts/`: registro dos principais prompts, entregas da IA e ajustes realizados.
