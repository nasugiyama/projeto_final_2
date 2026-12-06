"""Utilitários compartilhados pelas transformações de tabelas Silver."""

from __future__ import annotations

import logging
from collections.abc import Iterable, Iterator
from datetime import date, datetime
from typing import Any

import psycopg

LOGGER = logging.getLogger(__name__)
FETCH_SIZE = 20
WRITE_BATCH_SIZE = 1_000

REGIONS = {
    "1": "Norte",
    "2": "Nordeste",
    "3": "Sudeste",
    "4": "Sul",
    "5": "Centro-Oeste",
}

STATE_REGION = {
    "11": "1", "12": "1", "13": "1", "14": "1", "15": "1", "16": "1", "17": "1",
    "21": "2", "22": "2", "23": "2", "24": "2", "25": "2", "26": "2", "27": "2",
    "28": "2", "29": "2", "31": "3", "32": "3", "33": "3", "35": "3", "41": "4",
    "42": "4", "43": "4", "50": "5", "51": "5", "52": "5", "53": "5",
}

BRONZE_TABLES = {"bronze_populacao", "bronze_pib", "bronze_macroeconomia"}


def iter_bronze_rows(
    connection: psycopg.Connection[Any],
    table: str,
) -> Iterator[tuple[Any, datetime, dict[str, Any]]]:
    """Lê uma tabela Bronze por páginas, limitando memória e transações."""
    if table not in BRONZE_TABLES:
        raise ValueError("Tabela Bronze não permitida.")
    last_id = 0
    while True:
        with connection.cursor() as cursor:
            cursor.execute(
                f"select id, payload_json, data_ingestao, parametros "
                f"from public.{table} where id > %s order by id limit %s",
                (last_id, FETCH_SIZE),
            )
            rows = cursor.fetchall()
        connection.commit()
        if not rows:
            return
        for last_id, payload, ingested_at, parameters in rows:
            yield payload, ingested_at, parameters


def batches(items: Iterable[tuple[Any, ...]], size: int = WRITE_BATCH_SIZE) -> Iterator[list[tuple[Any, ...]]]:
    """Agrupa registros para escritas SQL limitadas em memória."""
    batch: list[tuple[Any, ...]] = []
    for item in items:
        batch.append(item)
        if len(batch) >= size:
            yield batch
            batch = []
    if batch:
        yield batch


def execute_many(
    connection: psycopg.Connection[Any],
    query: str,
    rows: Iterable[tuple[Any, ...]],
) -> None:
    """Executa uma operação repetida através da API de cursor do psycopg."""
    with connection.cursor() as cursor:
        cursor.executemany(query, rows)


def nullable_float(value: Any) -> float | None:
    """Converte números da fonte; marcadores de ausência viram nulo."""
    if value is None:
        return None
    text = str(value).strip()
    if text in {"", "-", "..."}:
        return None
    try:
        return float(text.replace(",", "."))
    except ValueError:
        LOGGER.warning("Valor numérico inválido ignorado: %r", text[:40])
        return None


def municipality_parts(
    code_value: Any,
    label_value: Any,
) -> tuple[str, str, str, str] | None:
    """Normaliza código municipal e separa município, UF, estado e região."""
    code = str(code_value or "").strip()
    if not code.isdigit() or len(code) != 7:
        return None
    state_code = code[:2]
    if state_code not in STATE_REGION:
        return None
    label = str(label_value or "").strip()
    if " - " in label:
        municipality, sigla_uf = label.rsplit(" - ", maxsplit=1)
        if sigla_uf.isalpha():
            return code, municipality.strip(), state_code, sigla_uf.upper()
    return code, label, state_code, ""


def register_calendar_dates(
    connection: psycopg.Connection[Any],
    dates: Iterable[date],
) -> None:
    """Insere datas no calendário sem duplicar registros existentes."""
    rows = [(day, day.year, day.month, day.day) for day in set(dates)]
    if rows:
        execute_many(
            connection,
            """
            insert into public.silver_dim_calendario (data, ano, mes, dia)
            values (%s, %s, %s, %s)
            on conflict (data) do nothing
            """,
            rows,
        )


def annual_reference_date(year: int) -> date:
    """Cria a chave de calendário técnica para um indicador anual.

    A data é o primeiro dia do ano e serve apenas como chave do período anual;
    ano_referencia mantém o período informado pela fonte.
    """
    return date(year, 1, 1)
