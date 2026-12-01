"""Testes das primitivas de segurança e dos filtros de apresentação.

Cobrem o que o RNF01 (Argon2id) e o RNF02 (cookie HttpOnly/SameSite=Lax,
CSRF) exigem comprovar já na Fase 0.
"""

from __future__ import annotations

from datetime import date, datetime

import pytest
from fastapi import Depends, Request
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.config import DEV_SECRET_KEY, Settings
from app.core.security import (
    ARGON2ID_PREFIX,
    CSRF_HEADER,
    CSRF_SESSION_KEY,
    SenhaFracaError,
    csrf_esta_valido,
    exigir_csrf,
    gerar_hash_senha,
    gerar_token_csrf,
    iniciar_sessao,
    obter_token_csrf,
    obter_usuario_atual,
    senha_e_argon2id,
    validar_forca_senha,
    verificar_senha,
)
from app.core.templates import formatar_data, formatar_moeda
from app.main import create_app

SENHA_FORTE = "cafe-com-leite-2026"


# --------------------------------------------------------------------------- #
# RNF01 — senha
# --------------------------------------------------------------------------- #


def test_hash_de_senha_e_argon2id() -> None:
    hash_gerado = gerar_hash_senha(SENHA_FORTE)

    assert hash_gerado.startswith(ARGON2ID_PREFIX)
    assert senha_e_argon2id(hash_gerado)


def test_hash_nao_contem_a_senha_em_claro() -> None:
    assert SENHA_FORTE not in gerar_hash_senha(SENHA_FORTE)


def test_verificacao_de_senha_correta_e_incorreta() -> None:
    hash_gerado = gerar_hash_senha(SENHA_FORTE)

    assert verificar_senha(SENHA_FORTE, hash_gerado) is True
    assert verificar_senha("outra-senha-qualquer", hash_gerado) is False


def test_verificacao_com_hash_invalido_nao_levanta_excecao() -> None:
    assert verificar_senha(SENHA_FORTE, "isto-nao-e-um-hash") is False
    assert verificar_senha(SENHA_FORTE, "") is False
    assert verificar_senha("", gerar_hash_senha(SENHA_FORTE)) is False


@pytest.mark.parametrize(
    "senha_fraca",
    [
        "curta1",  # menos de 12 caracteres
        "incluitea2026",  # senha proibida
        "senhafacilizada",  # só minúsculas, 15 caracteres
        " cafe-com-leite-2026",  # espaço nas pontas
    ],
)
def test_politica_rejeita_senhas_fracas(senha_fraca: str) -> None:
    with pytest.raises(SenhaFracaError):
        validar_forca_senha(senha_fraca)


def test_politica_aceita_senha_forte() -> None:
    validar_forca_senha(SENHA_FORTE)  # não levanta


def test_mensagem_de_senha_fraca_nao_ecoa_a_senha() -> None:
    with pytest.raises(SenhaFracaError) as erro:
        validar_forca_senha("senhafacilizada")

    assert "senhafacilizada" not in str(erro.value)


# --------------------------------------------------------------------------- #
# RNF02 — CSRF
# --------------------------------------------------------------------------- #


def test_token_csrf_e_imprevisivel_e_longo() -> None:
    tokens = {gerar_token_csrf() for _ in range(50)}

    assert len(tokens) == 50
    assert all(len(token) >= 32 for token in tokens)


@pytest.mark.parametrize(
    ("esperado", "enviado", "resultado"),
    [
        ("abc123", "abc123", True),
        ("abc123", "abc124", False),
        ("abc123", "", False),
        (None, "abc123", False),
        ("abc123", None, False),
        (None, None, False),
    ],
)
def test_comparacao_de_token_csrf(
    esperado: str | None, enviado: str | None, resultado: bool
) -> None:
    assert csrf_esta_valido(esperado, enviado) is resultado


def test_cookie_de_sessao_e_httponly_e_samesite_lax() -> None:
    app = create_app()

    @app.get("/_teste/sessao", include_in_schema=False)
    def _grava_sessao(request: Request) -> dict[str, str]:
        iniciar_sessao(request, usuario_id=1, papel="CUIDADOR")
        return {"csrf": obter_token_csrf(request)}

    with TestClient(app) as cliente:
        resposta = cliente.get("/_teste/sessao")

    cabecalho_cookie = resposta.headers["set-cookie"].lower()
    assert "httponly" in cabecalho_cookie
    assert "samesite=lax" in cabecalho_cookie
    assert "incluitea_session=" in cabecalho_cookie
    # Ambiente de teste roda em HTTP: Secure desligado (RNF02 exige Secure sob HTTPS).
    assert "secure" not in cabecalho_cookie


def test_sessao_guarda_usuario_e_csrf() -> None:
    app = create_app()

    @app.get("/_teste/entrar", include_in_schema=False)
    def _entrar(request: Request) -> dict[str, bool]:
        iniciar_sessao(request, usuario_id=7, papel="CUIDADOR")
        return {"ok": True}

    @app.get("/_teste/quem", include_in_schema=False)
    def _quem(request: Request) -> dict[str, object]:
        usuario = obter_usuario_atual(request)
        return {
            "id": usuario.id if usuario else None,
            "papel": usuario.papel if usuario else None,
            "tem_csrf": bool(request.session.get(CSRF_SESSION_KEY)),
        }

    with TestClient(app) as cliente:
        antes = cliente.get("/_teste/quem").json()
        cliente.get("/_teste/entrar")
        depois = cliente.get("/_teste/quem").json()

    assert antes == {"id": None, "papel": None, "tem_csrf": False}
    assert depois == {"id": 7, "papel": "CUIDADOR", "tem_csrf": True}


def test_iniciar_sessao_valida_papel() -> None:
    app = create_app()

    @app.get("/_teste/papel_invalido", include_in_schema=False)
    def _papel_invalido(request: Request) -> dict[str, str]:
        try:
            iniciar_sessao(request, usuario_id=1, papel="ROOT")
        except ValueError:
            return {"erro": "papel rejeitado"}
        return {"erro": "aceitou papel invalido"}

    with TestClient(app) as cliente:
        assert cliente.get("/_teste/papel_invalido").json() == {"erro": "papel rejeitado"}


def test_post_sem_csrf_e_rejeitado_e_com_csrf_e_aceito() -> None:
    app = create_app()

    @app.get("/_teste/token", include_in_schema=False)
    def _token(request: Request) -> dict[str, str]:
        return {"csrf_token": obter_token_csrf(request)}

    @app.post(
        "/_teste/protegido",
        include_in_schema=False,
        dependencies=[Depends(exigir_csrf)],
    )
    def _protegido() -> dict[str, str]:
        return {"ok": "sim"}

    with TestClient(app) as cliente:
        token = cliente.get("/_teste/token").json()["csrf_token"]

        sem_token = cliente.post("/_teste/protegido")
        token_errado = cliente.post("/_teste/protegido", headers={CSRF_HEADER: "token-invalido"})
        por_cabecalho = cliente.post("/_teste/protegido", headers={CSRF_HEADER: token})
        por_formulario = cliente.post("/_teste/protegido", data={"csrf_token": token})

    assert sem_token.status_code == 403
    assert token_errado.status_code == 403
    assert por_cabecalho.status_code == 200
    assert por_formulario.status_code == 200
    assert sem_token.json()["detail"].startswith("Token de segurança inválido")


# --------------------------------------------------------------------------- #
# Configuração
# --------------------------------------------------------------------------- #


def test_producao_recusa_secret_de_desenvolvimento() -> None:
    with pytest.raises(ValidationError):
        Settings(app_env="production", secret_key=DEV_SECRET_KEY)


def test_producao_recusa_cookie_sem_secure() -> None:
    with pytest.raises(ValidationError):
        Settings(app_env="production", secret_key="x" * 48, session_cookie_secure=False)


def test_producao_aceita_configuracao_segura() -> None:
    config = Settings(app_env="production", secret_key="y" * 48)

    assert config.cookie_secure is True
    assert config.is_production is True


def test_url_postgres_normalizada_para_psycopg() -> None:
    config = Settings(database_url="postgres://u:p@localhost:5432/db")

    assert config.database_url == "postgresql+psycopg://u:p@localhost:5432/db"


# --------------------------------------------------------------------------- #
# Filtros de template
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    ("valor", "esperado"),
    [
        ("1234.5", "R$ 1.234,50"),
        (1234.5, "R$ 1.234,50"),
        ("0", "R$ 0,00"),
        ("-12.3", "R$ -12,30"),
        (None, ""),
        ("", ""),
        ("abc", ""),
    ],
)
def test_filtro_moeda(valor: object, esperado: str) -> None:
    assert formatar_moeda(valor) == esperado


@pytest.mark.parametrize(
    ("valor", "esperado"),
    [
        (date(2026, 12, 1), "01/12/2026"),
        (datetime(2026, 1, 9, 14, 30), "09/01/2026"),
        ("2026-07-04", "04/07/2026"),
        ("2026-07-04T10:00:00", "04/07/2026"),
        (None, ""),
        ("", ""),
        ("data-invalida", ""),
    ],
)
def test_filtro_data(valor: object, esperado: str) -> None:
    assert formatar_data(valor) == esperado
