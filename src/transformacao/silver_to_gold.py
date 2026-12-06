"""Orquestra as três transformações da camada Gold."""

from __future__ import annotations

import logging
import os

import psycopg
from dotenv import load_dotenv

from src.transformacao import (
    gold_contexto_macro,
    gold_indicadores_municipio,
    gold_ranking_expansao,
)

LOGGER = logging.getLogger(__name__)


def main() -> int:
    """Atualiza indicadores, ranking e contexto macro na ordem definida."""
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
            indicator_count, missing_growth, missing_pib = (
                gold_indicadores_municipio.refresh(connection)
            )
            ranking_count = gold_ranking_expansao.refresh(connection)
            macro_count = gold_contexto_macro.refresh(connection)
    except psycopg.Error as exc:
        LOGGER.error("Falha PostgreSQL na transformação Silver para Gold (%s).", type(exc).__name__)
        return 1
    except RuntimeError as exc:
        LOGGER.error("Transformação Silver para Gold não concluída: %s", exc)
        return 1

    LOGGER.info(
        "Gold atualizada: %s municípios em indicadores, %s no ranking, "
        "%s períodos macro; %s sem crescimento e %s sem PIB per capita.",
        indicator_count,
        ranking_count,
        macro_count,
        missing_growth,
        missing_pib,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
