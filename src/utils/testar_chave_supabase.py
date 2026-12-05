"""Verifica a chave REST do Supabase sem imprimir credenciais ou resposta."""

from __future__ import annotations

import logging
import os

import requests
from dotenv import load_dotenv

LOGGER = logging.getLogger(__name__)


def main() -> int:
    """Consulta a raiz da Data API e imprime somente o status HTTP."""
    load_dotenv(override=True)
    url = os.getenv("SUPABASE_URL", "").rstrip("/")
    key = os.getenv("SUPABASE_SECRET_KEY", "")
    if not url or not key:
        LOGGER.error("SUPABASE_URL ou SUPABASE_SECRET_KEY ausente.")
        return 2

    headers = {"apikey": key}
    if not key.startswith(("sb_secret_", "sb_publishable_")):
        headers["Authorization"] = f"Bearer {key}"
    try:
        response = requests.get(
            f"{url}/rest/v1/",
            headers=headers,
            timeout=10,
        )
    except requests.RequestException as exc:
        LOGGER.error("Não foi possível alcançar a Data API (%s).", type(exc).__name__)
        return 1

    if response.status_code == 200:
        LOGGER.info("A chave REST foi aceita pela Data API (HTTP 200).")
        return 0
    LOGGER.error("A Data API não aceitou a chave (HTTP %s).", response.status_code)
    return 1


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    raise SystemExit(main())
