"""Geração de gold.ranking_expansao com percentis e pesos aprovados."""

from __future__ import annotations

import logging
import os
from typing import Any

import psycopg
from dotenv import load_dotenv

LOGGER = logging.getLogger(__name__)
WEIGHTS = {
    "score_populacao": 0.3889,
    "score_crescimento": 0.2778,
    "score_renda": 0.3333,
}
INSERT = """
insert into gold.ranking_expansao (
    codigo_municipio, municipio, score_populacao, score_crescimento,
    score_renda, score_final, ranking
)
values (%s, %s, %s, %s, %s, %s, %s)
"""


def _percentile_scores(rows: list[tuple[Any, ...]], value_index: int) -> dict[str, float]:
    """Calcula percentis lineares, usando rank médio para empates."""
    count = len(rows)
    if count == 0:
        return {}
    ordered = sorted(rows, key=lambda row: (float(row[value_index]), row[0]))
    scores: dict[str, float] = {}
    start = 0
    while start < count:
        value = float(ordered[start][value_index])
        end = start + 1
        while end < count and float(ordered[end][value_index]) == value:
            end += 1
        average_rank = ((start + 1) + end) / 2
        percentile = 50.0 if count == 1 else (average_rank - 1) / (count - 1) * 100
        for row in ordered[start:end]:
            scores[row[0]] = percentile
        start = end
    return scores


def _competition_positions(
    rows: list[tuple[Any, ...]],
) -> list[tuple[Any, ...]]:
    """Ordena por score e compartilha posições iguais (rank competitivo)."""
    ordered = sorted(rows, key=lambda row: (-row[5], row[0]))
    output: list[tuple[Any, ...]] = []
    previous_score: float | None = None
    previous_rank = 0
    for index, row in enumerate(ordered, start=1):
        score = row[5]
        rank = previous_rank if previous_score == score else index
        output.append((*row, rank))
        previous_score = score
        previous_rank = rank
    return output


def refresh(connection: psycopg.Connection[Any]) -> int:
    """Gera score apenas para municípios com os três indicadores disponíveis."""
    indicators = connection.execute(
        """
        select codigo_municipio, municipio, populacao_atual,
               crescimento_populacional_pct, pib_per_capita
        from gold.indicadores_municipio
        where populacao_atual is not null
          and crescimento_populacional_pct is not null
          and pib_per_capita is not null
        """
    ).fetchall()
    if not indicators:
        raise RuntimeError("Não há municípios com cobertura completa para calcular o ranking.")

    population = _percentile_scores(indicators, 2)
    growth = _percentile_scores(indicators, 3)
    income = _percentile_scores(indicators, 4)
    scored: list[tuple[Any, ...]] = []
    for code, municipality, *_ in indicators:
        population_score = population[code]
        growth_score = growth[code]
        income_score = income[code]
        final_score = (
            WEIGHTS["score_populacao"] * population_score
            + WEIGHTS["score_crescimento"] * growth_score
            + WEIGHTS["score_renda"] * income_score
        )
        scored.append(
            (
                code,
                municipality,
                population_score,
                growth_score,
                income_score,
                final_score,
            )
        )
    ranked = _competition_positions(scored)

    with connection.transaction():
        connection.execute("delete from gold.ranking_expansao")
        with connection.cursor() as cursor:
            cursor.executemany(INSERT, ranked)
    LOGGER.info(
        "Gold ranking atualizado: %s municípios completos, fórmula de percentis linear.",
        len(ranked),
    )
    return len(ranked)


def main() -> int:
    """Permite executar somente a geração da tabela de ranking Gold."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    load_dotenv()
    dsn = os.getenv("SUPABASE_DB_URL", "")
    if not dsn:
        LOGGER.error("SUPABASE_DB_URL não está configurada no ambiente local.")
        return 1
    try:
        with psycopg.connect(dsn, connect_timeout=10) as connection:
            refresh(connection)
    except (psycopg.Error, RuntimeError) as exc:
        LOGGER.error("Falha em gold.ranking_expansao (%s).", type(exc).__name__)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
