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

O banco de dados gerenciado pelo Supabase (PostgreSQL) será o destino persistente das camadas Bronze, Silver e Gold. Cada camada será armazenada em tabelas correspondentes aos nomes e esquemas definidos nesta especificação. As tabelas Gold usam o schema `gold`, por exemplo, `gold.indicadores_municipio`, `gold.ranking_expansao` e `gold.contexto_macro`.

Parquet não é o formato de persistência principal. A exportação de dados em Parquet não está definida neste escopo.

---

# 5. Camada Bronze

Objetivo:

Armazenar exatamente o conteúdo retornado pelas APIs.

As chamadas serão feitas com a biblioteca Python `requests`. A coleta do IBGE deve dividir consultas grandes em lotes (por exemplo, por ano ou por estado), persistindo cada lote. Falhas simples de timeout e respostas HTTP com erro devem ser tratadas com `try/except` e registradas; uma falha em um lote não deve apagar nem sobrescrever respostas já coletadas.

Cada registro Bronze representa uma resposta original da API e deve preservar o JSON completo, sem transformação. Todas as tabelas Bronze devem incluir os campos abaixo:

| campo | tipo | descrição |
|---|---|---|
| payload_json | jsonb | Resposta JSON original completa. |
| fonte | text | Identificação da fonte: `IBGE` ou `BCB`. |
| endpoint | text | Endpoint chamado. |
| parametros | jsonb | Parâmetros enviados na chamada. |
| data_ingestao | timestamptz | Data e hora da ingestão. |

O destino é o Supabase PostgreSQL. Cada resposta/lote deve ser preservado como veio da API, sem achatamento, conversão de tipos ou outra transformação nesta camada.

Tabelas:

## bronze_populacao

Armazena respostas da API do IBGE relativas à população, incluindo os campos comuns definidos acima.

---

## bronze_pib

Armazena respostas da API do IBGE relativas ao PIB municipal, incluindo os campos comuns definidos acima.

---

## bronze_macroeconomia

Armazena respostas da API SGS do BCB relativas à Selic, ao IPCA e ao câmbio, incluindo os campos comuns definidos acima.

---

# 6. Camada Silver

Objetivo:

Transformar os JSONs brutos da Bronze em tabelas organizadas em modelo estrela, sem alterar os registros originais da Bronze.

## Modelo estrela

Dimensões:

- `silver_dim_regiao`
- `silver_dim_estado`
- `silver_dim_municipio`
- `silver_dim_calendario`

Fatos:

- `silver_fato_indicador_municipal`, para população e PIB;
- `silver_fato_indicador_macro`, para Selic, câmbio e IPCA.

As tabelas fato devem se relacionar às dimensões aplicáveis por chaves padronizadas. Códigos de município, estado e região devem seguir uma representação consistente entre fontes, permitindo a conexão dos dados. A granularidade de cada linha deve corresponder a uma combinação de localidade, período e valor; para indicadores nacionais, a localidade não se aplica.

## Regras de transformação Bronze → Silver

- Achatar o JSON aninhado do IBGE, gerando registros por localidade, período e valor.
- Converter datas/períodos para tipos de data e valores numéricos para tipos numéricos.
- Converter os marcadores de ausência `-` e `...` para nulo.
- Padronizar códigos de município, estado e região para permitir relacionamentos entre fontes.
- Remover registros duplicados na Silver.

### Organização dos módulos de transformação

Cada tabela Silver e Gold deve ter seu próprio módulo Python em `src/transformacao/`, usando o nome da tabela como nome do arquivo (`silver_dim_municipio.py`, `silver_fato_indicador_macro.py`, `gold_indicadores_municipio.py`, por exemplo). Utilitários compartilhados devem ficar em módulo separado. `bronze_to_silver.py` e `silver_to_gold.py` atuam somente como orquestradores das transformações de suas camadas.

Como as fontes municipais fornecem alguns indicadores apenas por ano, a chave de calendário desses períodos usa 1º de janeiro como âncora técnica; o ano de referência permanece em coluna própria. Essa data não representa a data de publicação ou medição do PIB.

As definições de campo existentes abaixo descrevem os atributos dos indicadores tratados. Sua organização física deve respeitar o modelo estrela definido nesta seção.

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

Aplicar as regras de transformação e o modelo estrela definidos na seção 6.

---

## Silver → Gold

Processos:

- Calcular o crescimento populacional acumulado entre a população de cinco anos antes e a observação mais recente disponível, pela fórmula `((populacao_final / populacao_inicial) - 1) × 100`.
- Converter os indicadores municipais em percentis de 0 a 100 dentro do conjunto comparado. Valores maiores de população, crescimento e PIB per capita devem resultar em percentis maiores.
- Aplicar pesos definidos no PRD.
- Calcular score geral.
- Gerar ranking.

Municípios sem valor de PIB per capita permanecem em `gold.indicadores_municipio` com campos ausentes nulos e não recebem posição em `gold.ranking_expansao` até terem os três indicadores do ranking. Na carga atual, a cobertura completa de população é 2026; o crescimento compara 2021 a 2026; PIB total e per capita usam o último ano comum com cobertura completa.

O ano de referência deve acompanhar cada valor municipal. Como o PIB municipal é divulgado com defasagem em relação às estimativas populacionais, a proposta é usar o ano mais recente com cobertura para todos os municípios em cada indicador, sem exigir que população e PIB tenham o mesmo ano. Para o crescimento, comparar a população desse ano com a população de cinco anos antes. Mostrar os anos de referência no dashboard; assim, os dados mais novos de população não são descartados e a diferença de períodos fica visível para a Diretoria.

---

# 8. Camada Gold

Cada tabela Gold deve responder a uma necessidade definida no PRD e ter um propósito claro. As tabelas previstas são:

## `gold.indicadores_municipio`

Uma linha por município, reunindo os indicadores municipais para comparação e consulta.

| coluna | tipo |
|---|---|
| codigo_municipio | string |
| municipio | string |
| populacao_atual | bigint |
| ano_referencia_populacao | int |
| crescimento_populacional_pct | double |
| ano_inicio_crescimento | int |
| ano_fim_crescimento | int |
| pib_total | double |
| pib_per_capita | double |
| ano_referencia_pib | int |

## `gold.ranking_expansao`

Uma linha por município, ordenada pelo ranking de expansão. Deve apresentar a nota de cada critério, a nota final e a posição, usando exclusivamente os critérios e pesos definidos no PRD.

| coluna | tipo |
|---|---|
| codigo_municipio | string |
| municipio | string |
| score_populacao | double |
| score_crescimento | double |
| score_renda | double |
| score_final | double |
| ranking | int |

## `gold.contexto_macro`

Uma linha por período mensal, para apresentar a evolução de Selic, câmbio e IPCA como contexto econômico nacional. Esses indicadores não entram no score municipal, conforme o PRD.

| coluna | tipo |
|---|---|
| periodo | date |
| selic | double |
| cambio | double |
| ipca | double |

Por decisão do responsável, Selic e câmbio diários são consolidados pela média aritmética das observações disponíveis em cada mês. O IPCA permanece com sua observação mensal. `periodo` é armazenado como o primeiro dia do mês para identificar o mês consolidado.

---

# 9. Fórmula do Ranking

Score Final =

(0.3889 × Score População)

+

(0.2778 × Score Crescimento Populacional)

+

(0.3333 × Score PIB per Capita)

Para cada indicador, o percentil é calculado pela posição percentual linear: `((rank_médio - 1) / (n - 1)) × 100`, com valores empatados recebendo o mesmo percentil. Empates no score final compartilham posição no ranking (classificação competitiva; por exemplo, 1, 1, 3). Com um único município elegível, o percentil é 50.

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

Supabase PostgreSQL para persistência das camadas Bronze, Silver e Gold.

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
