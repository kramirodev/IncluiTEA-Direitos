"""Ambiente de migrations do Alembic.

Regras desta configuração:
- a URL vem de ``DATABASE_URL`` (app/core/config.py), nunca do alembic.ini;
- SQLite usa ``render_as_batch`` (RNF10), porque o ALTER TABLE do SQLite é limitado;
- ``target_metadata`` é ``Base.metadata``; os modelos são importados quando existirem.
"""

from __future__ import annotations

import sys
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import engine_from_config, pool

# Garante `import app` mesmo com o comando rodando de outro diretório.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import app.models  # noqa: E402,F401  (registra as 17 tabelas em Base.metadata)
from app.core.config import get_settings  # noqa: E402
from app.core.crypto import TextoCriptografado  # noqa: E402
from app.core.db import Base  # noqa: E402

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

target_metadata = Base.metadata


def render_item(type_, obj, autogen_context):
    """Renderiza o tipo cifrado como ``sa.Text()`` — o banco vê texto, não o TypeDecorator.

    Sem isto o autogenerate emite ``app.core.crypto.TextoCriptografado()`` e a
    migration não importa o símbolo. A criptografia é responsabilidade da
    aplicação; a coluna física é ``TEXT``.
    """
    del autogen_context
    if type_ == "type" and isinstance(obj, TextoCriptografado):
        return "sa.Text()"
    return False


def get_url() -> str:
    """Prioriza ``-x db_url=...``; caso contrário, usa a configuração da aplicação."""
    override = context.get_x_argument(as_dictionary=True).get("db_url")
    return override if override else get_settings().database_url


def _configurar_contexto(**kwargs) -> None:
    context.configure(
        target_metadata=target_metadata,
        compare_type=True,
        compare_server_default=True,
        include_schemas=False,
        render_item=render_item,
        **kwargs,
    )


def run_migrations_offline() -> None:
    """Gera SQL sem conectar (``alembic upgrade head --sql``)."""
    _configurar_contexto(
        url=get_url(),
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        render_as_batch=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Conecta e aplica as migrations pendentes."""
    conexao_externa = config.attributes.get("connection")

    if conexao_externa is not None:
        _configurar_contexto(
            connection=conexao_externa,
            render_as_batch=conexao_externa.dialect.name == "sqlite",
        )
        with context.begin_transaction():
            context.run_migrations()
        return

    secao = config.get_section(config.config_ini_section, {})
    secao["sqlalchemy.url"] = get_url()
    connectable = engine_from_config(secao, prefix="sqlalchemy.", poolclass=pool.NullPool)

    with connectable.connect() as connection:
        _configurar_contexto(
            connection=connection,
            render_as_batch=connection.dialect.name == "sqlite",
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
