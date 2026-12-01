"""Peças comuns dos modelos: chave UUID e carimbos de data/hora."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime


def novo_uuid() -> uuid.UUID:
    """Chave primária UUIDv4 (DER: toda tabela usa ``uuid`` como PK)."""
    return uuid.uuid4()


def agora() -> datetime:
    """Instante atual em UTC, com fuso (``timestamptz`` no PostgreSQL)."""
    return datetime.now(UTC)
