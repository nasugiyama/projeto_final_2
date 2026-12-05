"""Testa uma connection string PostgreSQL sem exibir credenciais."""

from __future__ import annotations

import logging
import os
import socket

import psycopg
from psycopg.conninfo import conninfo_to_dict
from dotenv import load_dotenv

LOGGER = logging.getLogger(__name__)
CONNECTION_VARIABLES = ("SUPABASE_DB_URL", "DATABASE_URL", "POSTGRES_URL")


def main() -> int:
    """Testa variáveis conhecidas e imprime somente nome e status."""
    load_dotenv(override=True)
    configured = [name for name in CONNECTION_VARIABLES if os.getenv(name)]
    if not configured:
        LOGGER.error(
            "Connection string não encontrada. Variáveis verificadas: %s",
            ", ".join(CONNECTION_VARIABLES),
        )
        return 2

    for name in configured:
        dsn = os.environ[name]
        try:
            connection_info = conninfo_to_dict(dsn)
        except psycopg.ProgrammingError as exc:
            LOGGER.error("DSN inválida em %s (%s).", name, type(exc).__name__)
            return 1

        host = connection_info.get("host")
        port = int(connection_info.get("port") or 5432)
        try:
            socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        except OSError as exc:
            LOGGER.error("Falha de DNS em %s (%s).", name, type(exc).__name__)
            return 1

        try:
            with socket.create_connection((host, port), timeout=8):
                LOGGER.info("Host e porta do pooler acessíveis para %s.", name)
        except OSError as exc:
            LOGGER.error(
                "Host resolvido, mas porta do pooler inacessível para %s "
                "(%s, errno=%s).",
                name,
                type(exc).__name__,
                getattr(exc, "errno", "indisponível"),
            )
            return 1

        try:
            with psycopg.connect(dsn, connect_timeout=10) as connection:
                connection.execute("select 1")
            LOGGER.info("Conexão PostgreSQL bem-sucedida usando %s.", name)
            return 0
        except psycopg.Error as exc:
            # Mensagens do driver podem incluir a DSN; registre apenas a classe.
            cause = type(exc.__cause__).__name__ if exc.__cause__ else "nenhuma"
            LOGGER.error(
                "Conexão recusada para %s (%s, SQLSTATE=%s, causa=%s).",
                name,
                type(exc).__name__,
                exc.sqlstate or "indisponível",
                cause,
            )
    return 1


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    raise SystemExit(main())
