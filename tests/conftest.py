"""Configuração comum dos testes.

O ambiente é fixado ANTES de importar a aplicação: SQLite em diretório
temporário, segredo de teste e uploads isolados. Nenhum serviço externo é
necessário, e nada toca o ``instance/`` do desenvolvedor.
"""

from __future__ import annotations

import os
import tempfile
from collections.abc import Iterator
from pathlib import Path

_TMP = Path(tempfile.mkdtemp(prefix="incluitea-tests-"))

os.environ["APP_ENV"] = "test"
os.environ["SECRET_KEY"] = "test-only-secret-key-never-used-in-production"
os.environ["DATABASE_URL"] = f"sqlite:///{(_TMP / 'test.db').as_posix()}"
os.environ["UPLOAD_DIR"] = str(_TMP / "uploads")
os.environ["MAX_UPLOAD_MB"] = "5"
os.environ["SESSION_MAX_AGE"] = "3600"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import app.models  # noqa: E402,F401  (registra as tabelas no metadata)
from app.core.db import Base, engine  # noqa: E402
from app.main import create_app  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def _esquema_de_teste() -> Iterator[None]:
    """Cria o schema no SQLite temporário uma vez por sessão de testes."""
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


@pytest.fixture(autouse=True)
def _banco_limpo(_esquema_de_teste: None) -> Iterator[None]:
    """Isola cada teste: após executar, apaga as linhas na ordem inversa das FKs."""
    yield
    with engine.begin() as conexao:
        for tabela in reversed(Base.metadata.sorted_tables):
            conexao.execute(tabela.delete())


@pytest.fixture()
def client() -> Iterator[TestClient]:
    """Cliente HTTP com o ciclo de vida da aplicação ativo (startup/shutdown)."""
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client
