"""Carga da dimensão de estados a partir dos códigos municipais do IBGE."""

from typing import Any

import psycopg

from src.transformacao.silver_common import (
    STATE_REGION,
    execute_many,
    iter_bronze_rows,
    municipality_parts,
)


def refresh(connection: psycopg.Connection[Any]) -> int:
    """Extrai siglas de UF dos rótulos SIDRA e relaciona cada UF à região."""
    state_uf: dict[str, str] = {}
    for payload, _ingested_at, _parameters in iter_bronze_rows(connection, "bronze_populacao"):
        if not isinstance(payload, list):
            continue
        for row in payload[1:]:
            if not isinstance(row, dict):
                continue
            parts = municipality_parts(row.get("D1C"), row.get("D1N"))
            if parts and parts[3]:
                state_uf[parts[2]] = parts[3]
    missing_states = set(STATE_REGION).difference(state_uf)
    if missing_states:
        raise RuntimeError(
            "Não foi possível obter siglas de todas as UFs na Bronze: "
            + ", ".join(sorted(missing_states))
        )
    execute_many(
        connection,
        """
        insert into public.silver_dim_estado (codigo_estado, sigla_uf, codigo_regiao)
        values (%s, %s, %s)
        on conflict (codigo_estado) do update set
            sigla_uf = excluded.sigla_uf,
            codigo_regiao = excluded.codigo_regiao
        """,
        [
            (code, state_uf[code], region)
            for code, region in STATE_REGION.items()
        ],
    )
    connection.commit()
    return len(state_uf)
