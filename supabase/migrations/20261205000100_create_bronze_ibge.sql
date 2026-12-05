create table if not exists public.bronze_populacao (
    id bigint generated always as identity primary key,
    payload_json jsonb not null,
    fonte text not null check (fonte = 'IBGE'),
    endpoint text not null,
    parametros jsonb not null default '{}'::jsonb,
    data_ingestao timestamptz not null
);

create table if not exists public.bronze_pib (
    id bigint generated always as identity primary key,
    payload_json jsonb not null,
    fonte text not null check (fonte = 'IBGE'),
    endpoint text not null,
    parametros jsonb not null default '{}'::jsonb,
    data_ingestao timestamptz not null
);

alter table public.bronze_populacao enable row level security;
alter table public.bronze_pib enable row level security;

create index if not exists bronze_populacao_data_ingestao_idx
    on public.bronze_populacao (data_ingestao);
create index if not exists bronze_pib_data_ingestao_idx
    on public.bronze_pib (data_ingestao);
