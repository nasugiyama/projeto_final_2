"""Carga da dimensão geográfica de regiões brasileiras."""

from typing import Any

import psycopg

from src.transformacao.silver_common import REGIONS, execute_many


def refresh(connection: psycopg.Connection[Any]) -> int:
    """Insere ou atualiza as cinco regiões oficiais identificadas pelo IBGE."""
    execute_many(
        connection,
        """
        insert into public.silver_dim_regiao (codigo_regiao, nome_regiao)
        values (%s, %s)
        on conflict (codigo_regiao) do update set nome_regiao = excluded.nome_regiao
        """,
        list(REGIONS.items()),
    )
    connection.commit()
    return len(REGIONS)
