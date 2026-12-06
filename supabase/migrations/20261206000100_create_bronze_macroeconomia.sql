create table if not exists public.bronze_macroeconomia (
    id bigint generated always as identity primary key,
    payload_json jsonb not null,
    fonte text not null check (fonte = 'BCB'),
    endpoint text not null,
    parametros jsonb not null default '{}'::jsonb,
    data_ingestao timestamptz not null
);

alter table public.bronze_macroeconomia enable row level security;

create index if not exists bronze_macroeconomia_data_ingestao_idx
    on public.bronze_macroeconomia (data_ingestao);
create index if not exists bronze_macroeconomia_serie_idx
    on public.bronze_macroeconomia ((parametros->>'serie'));
