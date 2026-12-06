"""Carga da dimensão municipal e chave para códigos usados pelo IBGE Pesquisas."""

import logging
from typing import Any

import psycopg

from src.transformacao.silver_common import execute_many, iter_bronze_rows, municipality_parts

LOGGER = logging.getLogger(__name__)


def refresh(connection: psycopg.Connection[Any]) -> dict[str, str]:
    """Atualiza municípios e retorna mapa do código de seis para sete dígitos."""
    municipalities: dict[str, tuple[str, str]] = {}
    for payload, _ingested_at, _parameters in iter_bronze_rows(connection, "bronze_populacao"):
        if not isinstance(payload, list):
            continue
        for row in payload[1:]:
            if not isinstance(row, dict):
                continue
            parts = municipality_parts(row.get("D1C"), row.get("D1N"))
            if parts:
                code, municipality, state_code, _sigla_uf = parts
                municipalities[code] = (municipality, state_code)
    if not municipalities:
        raise RuntimeError("Nenhum município válido foi encontrado na Bronze de população.")

    execute_many(
        connection,
        """
        insert into public.silver_dim_municipio
            (codigo_municipio, municipio, codigo_estado)
        values (%s, %s, %s)
        on conflict (codigo_municipio) do update set
            municipio = excluded.municipio,
            codigo_estado = excluded.codigo_estado
        """,
        [
            (code, municipality, state_code)
            for code, (municipality, state_code) in municipalities.items()
        ],
    )
    connection.commit()

    prefix_to_code: dict[str, str] = {}
    ambiguous: set[str] = set()
    for code in municipalities:
        prefix = code[:6]
        existing = prefix_to_code.get(prefix)
        if existing and existing != code:
            ambiguous.add(prefix)
        else:
            prefix_to_code[prefix] = code
    for prefix in ambiguous:
        prefix_to_code.pop(prefix, None)
        LOGGER.warning("Prefixo municipal IBGE ambíguo ignorado: %s", prefix)
    LOGGER.info("Dimensão municipal atualizada: %s municípios.", len(municipalities))
    return prefix_to_code
