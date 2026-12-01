"""Conexão com o banco: engine, sessão, ``Base`` declarativa e dependência ``get_db``.

Portável entre PostgreSQL 16 e SQLite (ADR-001, D2; RNF10): nada aqui usa
recurso exclusivo de SGBD.
"""

from __future__ import annotations

import logging
from collections.abc import Iterator
from pathlib import Path

from sqlalchemy import MetaData, create_engine, event
from sqlalchemy.engine import URL, make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

logger = logging.getLogger(__name__)

#: Convenção de nomes estável — mantém migrations iguais em SQLite e PostgreSQL.
NAMING_CONVENTION = {
    "ix": "ix_%(table_name)s_%(column_0_name)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


def _url_do_banco() -> URL:
    try:
        return make_url(settings.database_url)
    except Exception as exc:  # pragma: no cover - erro de configuração
        raise RuntimeError("DATABASE_URL inválida: verifique o formato da URL.") from exc


def _garantir_diretorio_sqlite(url: URL) -> None:
    """SQLite não cria pastas: cria o diretório do arquivo antes de abrir o engine."""
    if url.get_backend_name() != "sqlite" or not url.database or url.database == ":memory:":
        return
    Path(url.database).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)


_URL = _url_do_banco()
_garantir_diretorio_sqlite(_URL)

#: SQLite em processo multi-thread exige ``check_same_thread=False``.
_CONNECT_ARGS = {"check_same_thread": False} if _URL.get_backend_name() == "sqlite" else {}

engine = create_engine(
    _URL,
    connect_args=_CONNECT_ARGS,
    pool_pre_ping=True,
    future=True,
)

if _URL.get_backend_name() == "sqlite":

    @event.listens_for(engine, "connect")
    def _ativar_chaves_estrangeiras(dbapi_connection, _connection_record) -> None:
        """SQLite ignora FKs por padrão; sem isso a integridade referencial não vale (RNF10)."""
        cursor = dbapi_connection.cursor()
        try:
            cursor.execute("PRAGMA foreign_keys=ON")
        finally:
            cursor.close()


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
    future=True,
)


class Base(DeclarativeBase):
    """Base declarativa. Os modelos de domínio entram em ``app/models`` (fase seguinte)."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def get_db() -> Iterator[Session]:
    """Dependência do FastAPI: uma sessão por request, sempre fechada."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
