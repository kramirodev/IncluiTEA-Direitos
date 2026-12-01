"""Testes da verificação de saúde (RNF09) — o aceite da Fase 0."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from app.core.db import get_db


class _SessaoComFalha:
    """Sessão que sempre falha — simula banco fora do ar sem derrubar o processo."""

    def execute(self, *_args: Any, **_kwargs: Any) -> Any:
        raise SQLAlchemyError("falha simulada no banco")


def test_health_retorna_ok(client: TestClient) -> None:
    resposta = client.get("/health")

    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok", "db": "ok"}
    assert resposta.headers["content-type"].startswith("application/json")


def test_health_devolve_identificador_de_requisicao(client: TestClient) -> None:
    resposta = client.get("/health")

    assert resposta.headers.get("X-Request-ID")


def test_health_preserva_identificador_enviado(client: TestClient) -> None:
    resposta = client.get("/health", headers={"X-Request-ID": "teste-correlacao-0001"})

    assert resposta.headers["X-Request-ID"] == "teste-correlacao-0001"


def test_health_responde_503_quando_o_banco_falha(client: TestClient) -> None:
    def _db_quebrado() -> Iterator[_SessaoComFalha]:
        yield _SessaoComFalha()

    client.app.dependency_overrides[get_db] = _db_quebrado  # type: ignore[attr-defined]
    try:
        resposta = client.get("/health")
    finally:
        client.app.dependency_overrides.clear()  # type: ignore[attr-defined]

    assert resposta.status_code == 503
    assert resposta.json() == {"status": "degraded", "db": "error"}
    # O detalhe interno não vaza para o cliente.
    assert "falha simulada" not in resposta.text


def test_raiz_responde_sem_template(client: TestClient) -> None:
    resposta = client.get("/")

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["app"] == "IncluiTEA-Direitos"
    assert corpo["saude"] == "/health"


def test_app_tem_titulo_da_aplicacao(client: TestClient) -> None:
    assert client.app.title == "IncluiTEA-Direitos"  # type: ignore[attr-defined]


@pytest.mark.parametrize("caminho", ["/health", "/"])
def test_respostas_nao_expoem_stack_trace(client: TestClient, caminho: str) -> None:
    resposta = client.get(caminho)

    assert "Traceback" not in resposta.text
    assert "Traceback" not in resposta.headers.get("server", "")
