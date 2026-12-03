# Especificação Técnica
## Radar de Expansão para Rede de Escolas de Idiomas

---

# 1. Objetivo

Construir uma plataforma de inteligência territorial baseada em dados públicos para identificar municípios com maior potencial para expansão de uma rede de escolas de idiomas.

A solução será construída utilizando arquitetura Lakehouse com camadas Bronze, Silver e Gold.

---

# 2. Arquitetura

Fluxo de dados:

APIs Públicas

(IBGE + Banco Central)

↓

Camada Bronze

(Dados Brutos)

↓

Camada Silver

(Dados Tratados)

↓

Camada Gold

(Indicadores e Ranking)

↓

Dashboard Streamlit

---

# 3. Fontes de Dados

## IBGE

Fontes oficiais:

- [Estimativas da população dos municípios](https://www.ibge.gov.br/estatisticas/sociais/populacao/9103-estimativas-de-populacao): estimativa anual com referência em 1º de julho.
- [Produto Interno Bruto dos Municípios](https://www.ibge.gov.br/estatisticas/economicas/contas-nacionais/9088-produto-interno-bruto-dos-municipios.html): divulgação anual, com PIB municipal a preços correntes e PIB per capita.

Os indicadores municipais devem manter o ano de referência informado pela fonte. A disponibilidade e o ano mais recente de cada indicador podem diferir.

Indicadores utilizados:

### População Municipal

Campos:

- código município
- município
- ano
- população

### PIB Municipal

Campos:

- código município
- município
- ano
- PIB total

### PIB per Capita

Campos:

- código município
- município
- ano
- PIB per capita

---

## Banco Central

API do Sistema Gerenciador de Séries Temporais (SGS). O endpoint segue o formato `https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados`, com parâmetros de formato e, quando aplicável, período de consulta.

Indicadores:

### Meta Selic

Código SGS: 432. Série diária, expressa em percentual ao ano. [Metadados oficiais](https://dadosabertos.bcb.gov.br/dataset/432-taxa-de-juros---meta-selic-definida-pelo-copom).

### IPCA

Código SGS: 433. Variação percentual mensal do IPCA. [Consulta oficial da série](https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados/ultimos/12?formato=json).

### Dólar Comercial

Código SGS: 1. Cotação diária de venda do dólar americano em moeda corrente por dólar. [Metadados oficiais](https://dadosabertos.bcb.gov.br/dataset/1-taxa-de-cambio---livre---dolar-americano-venda---diario).

O dólar pode ser exibido como contexto no dashboard, mas fica fora do score do ranking.

---

# 4. Estrutura de Armazenamento

data/

├── bronze/

├── silver/

└── gold/

Formato padrão:

Parquet

---

# 5. Camada Bronze

Objetivo:

Armazenar exatamente o conteúdo retornado pelas APIs.

Tabelas:

## bronze_populacao

| campo | tipo |
|---------|---------|
| data_carga | timestamp |
| payload_json | string |

---

## bronze_pib

| campo | tipo |
|---------|---------|
| data_carga | timestamp |
| payload_json | string |

---

## bronze_macroeconomia

| campo | tipo |
|---------|---------|
| data_carga | timestamp |
| payload_json | string |

---

# 6. Camada Silver

Objetivo:

Limpar, normalizar e padronizar os dados.

## silver_populacao

| coluna | tipo |
|----------|----------|
| codigo_municipio | string |
| municipio | string |
| ano | int |
| populacao | bigint |

---

## silver_pib

| coluna | tipo |
|----------|----------|
| codigo_municipio | string |
| municipio | string |
| ano | int |
| pib_total | double |
| pib_per_capita | double |

---

## silver_indicadores_macro

| coluna | tipo |
|----------|----------|
| data | date |
| selic | double |
| ipca | double |
| cambio | double |

Unidades de referência: `selic` em percentual ao ano, `ipca` em variação percentual mensal e `cambio` em moeda corrente por dólar americano. O campo `data` deve preservar a data/período informado pela série de origem.

---

# 7. Transformações

## Bronze → Silver

Processos:

- Explodir JSON aninhado do IBGE.
- Converter tipos numéricos.
- Padronizar datas.
- Remover registros duplicados.
- Converter "-", "...", "" para NULL.

---

## Silver → Gold

Processos:

- Calcular o crescimento populacional acumulado entre a população de cinco anos antes e a observação mais recente disponível, pela fórmula `((populacao_final / populacao_inicial) - 1) × 100`.
- Converter os indicadores municipais em percentis de 0 a 100 dentro do conjunto comparado. Valores maiores de população, crescimento e PIB per capita devem resultar em percentis maiores.
- Aplicar pesos definidos no PRD.
- Calcular score geral.
- Gerar ranking.

O ano de referência deve acompanhar cada valor municipal. Como o PIB municipal é divulgado com defasagem em relação às estimativas populacionais, a proposta é usar o ano mais recente com cobertura para todos os municípios em cada indicador, sem exigir que população e PIB tenham o mesmo ano. Para o crescimento, comparar a população desse ano com a população de cinco anos antes. Mostrar os anos de referência no dashboard; assim, os dados mais novos de população não são descartados e a diferença de períodos fica visível para a Diretoria.

---

# 8. Camada Gold

## gold_ranking_expansao

| coluna | tipo |
|----------|----------|
| codigo_municipio | string |
| municipio | string |
| populacao_atual | bigint |
| ano_referencia_populacao | int |
| crescimento_populacional_pct | double |
| ano_inicio_crescimento | int |
| ano_fim_crescimento | int |
| pib_per_capita | double |
| ano_referencia_pib | int |
| score_populacao | double |
| score_crescimento | double |
| score_renda | double |
| score_final | double |
| ranking | int |

---

# 9. Fórmula do Ranking

Score Final =

(0.3889 × Score População)

+

(0.2778 × Score Crescimento Populacional)

+

(0.3333 × Score PIB per Capita)

Selic e IPCA são mantidos como contexto macroeconômico no dashboard. Como são indicadores nacionais, não geram `score_macroeconomia` por município nem entram na fórmula do ranking.

---

# 10. Tratamento de Limites da API do IBGE

Problema:

Grandes volumes de municípios e períodos podem causar falhas.

Estratégia:

- Consultar um indicador por vez.
- Dividir períodos quando necessário.
- Implementar retry automático.
- Persistir lotes imediatamente após cada coleta.
- Registrar falhas em logs.

---

# 11. Atualizações Incrementais

## IBGE

Periodicidade: anual.

Estratégia:

Buscar somente anos ainda não carregados.

---

## Banco Central

Periodicidade: diária.

Estratégia:

Buscar registros posteriores à última data disponível.

---

# 12. Dashboard

Página 1

Visão geral:

- Total de municípios
- Score médio
- Top 10 municípios

Página 2

Ranking:

- Filtro por UF
- Filtro de população
- Ranking completo

Página 3

Macroeconomia:

- Selic
- IPCA
- Dólar

---

# 13. Stack Tecnológica

## Linguagem

Python 3.11+

## Ambiente e Dependências

UV

Documentação:
https://docs.astral.sh/uv/

## Bibliotecas

- pandas
- numpy
- requests
- pyarrow
- streamlit
- plotly
- python-dotenv

## Armazenamento

Parquet

## Orquestração

n8n

## Versionamento

Git + GitHub

---

# 14. Gerenciamento de Ambiente

Arquivos utilizados:

- pyproject.toml
- uv.lock

Não utilizar requirements.txt.

Todas as dependências devem ser gerenciadas por UV.

---

# 15. Execução do Projeto

Instalar uv:

pip install uv

Criar ambiente virtual:

uv venv

Sincronizar dependências:

uv sync

Executar ingestão:

uv run python src/ingestao/main.py

Executar transformações:

uv run python src/transformacao/bronze_to_silver.py

uv run python src/transformacao/silver_to_gold.py

Executar dashboard:

uv run streamlit run src/app/app.py
