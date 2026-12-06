"""Orquestra transformações Bronze → Silver sem consolidar períodos."""

from __future__ import annotations

import logging
import os

import psycopg
from dotenv import load_dotenv

from src.transformacao import (
    silver_dim_calendario,
    silver_dim_estado,
    silver_dim_municipio,
    silver_dim_regiao,
    silver_fato_indicador_macro,
    silver_fato_indicador_municipal,
)

LOGGER = logging.getLogger(__name__)


def main() -> int:
    """Atualiza as seis tabelas Silver na ordem de suas dependências."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    load_dotenv()
    dsn = os.getenv("SUPABASE_DB_URL", "")
    if not dsn:
        LOGGER.error("SUPABASE_DB_URL não está configurada no ambiente local.")
        return 1

    try:
        with psycopg.connect(dsn, connect_timeout=10) as connection:
            region_count = silver_dim_regiao.refresh(connection)
            state_count = silver_dim_estado.refresh(connection)
            code_by_prefix = silver_dim_municipio.refresh(connection)
            calendar_count = silver_dim_calendario.refresh(connection)
            municipal_count, municipal_failures = (
                silver_fato_indicador_municipal.refresh(connection, code_by_prefix)
            )
            macro_count, macro_failures = silver_fato_indicador_macro.refresh(connection)
    except psycopg.Error as exc:
        LOGGER.error("Falha PostgreSQL na transformação Silver (%s).", type(exc).__name__)
        return 1
    except RuntimeError as exc:
        LOGGER.error("Transformação Bronze para Silver não iniciada: %s", exc)
        return 1

    failures = municipal_failures + macro_failures
    LOGGER.info(
        "Silver atualizado: %s regiões, %s UFs, %s municípios, %s datas; "
        "%s fatos municipais, %s observações macro processadas e %s payloads com falha.",
        region_count,
        state_count,
        len(code_by_prefix),
        calendar_count,
        municipal_count,
        macro_count,
        failures,
    )
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
