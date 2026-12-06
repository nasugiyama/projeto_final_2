create schema if not exists gold;

create table if not exists gold.indicadores_municipio (
    codigo_municipio text primary key,
    municipio text not null,
    populacao_atual bigint,
    ano_referencia_populacao integer,
    crescimento_populacional_pct double precision,
    ano_inicio_crescimento integer,
    ano_fim_crescimento integer,
    pib_total double precision,
    pib_per_capita double precision,
    ano_referencia_pib integer
);

create table if not exists gold.ranking_expansao (
    codigo_municipio text primary key,
    municipio text not null,
    score_populacao double precision not null,
    score_crescimento double precision not null,
    score_renda double precision not null,
    score_final double precision not null,
    ranking integer not null
);

create table if not exists gold.contexto_macro (
    periodo date primary key,
    selic double precision,
    cambio double precision,
    ipca double precision
);

alter table gold.indicadores_municipio enable row level security;
alter table gold.ranking_expansao enable row level security;
alter table gold.contexto_macro enable row level security;
