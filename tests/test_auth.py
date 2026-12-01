"""Testes de autenticação, consentimento, CSRF, sessão e autorização por família.

Cobrem RF01, RF02, RF04 e as regras RN07, RN09, RN16 e RN17.
"""

from __future__ import annotations

import re
import uuid

import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.db import SessionLocal
from app.core.security import ARGON2ID_PREFIX, CSRF_FORM_FIELD, verificar_senha
from app.main import create_app
from app.models import Familia, Papel, StatusConsentimento, Usuario
from app.routers.auth import UsuarioLogado
from app.services import auth

SENHA = "cafe-com-leite-2026"

_TOKEN_RE = re.compile(rf'name="{CSRF_FORM_FIELD}"\s+value="([^"]+)"')


def _token_de(html: str) -> str:
    encontrado = _TOKEN_RE.search(html)
    assert encontrado is not None, "formulário sem token CSRF"
    return encontrado.group(1)


def _email() -> str:
    return f"cuidador-{uuid.uuid4().hex[:12]}@exemplo.test"


def _dados_cadastro(email: str, *, aceite: bool = True) -> dict[str, str]:
    dados = {
        "email": email,
        "senha": SENHA,
        "municipio": "Município de Teste",
    }
    if aceite:
        dados["aceite"] = "1"
    return dados


def _novo_cliente() -> TestClient:
    return TestClient(create_app())


# --------------------------------------------------------------------------- #
# Cadastro e hash
# --------------------------------------------------------------------------- #


def test_cadastro_guarda_hash_argon2id_e_familia(client: TestClient) -> None:
    email = _email()
    token = _token_de(client.get("/cadastro").text)

    resposta = client.post(
        "/cadastro",
        data={**_dados_cadastro(email), CSRF_FORM_FIELD: token},
        follow_redirects=False,
    )

    assert resposta.status_code == 303
    with SessionLocal() as db:
        usuario = db.scalar(select(Usuario).where(Usuario.email == email))
        assert usuario is not None
        assert usuario.senha_hash.startswith(ARGON2ID_PREFIX)
        assert usuario.senha_hash != SENHA
        assert verificar_senha(SENHA, usuario.senha_hash) is True
        assert usuario.papel is Papel.CUIDADOR
        assert usuario.sessao_versao == 0
        familia = db.scalar(select(Familia).where(Familia.usuario_responsavel_id == usuario.id))
        assert familia is not None
        assert familia.municipio == "Município de Teste"
    assert token  # o formulário original tinha CSRF


def test_cadastro_duplicado_e_recusado() -> None:
    email = _email()

    with _novo_cliente() as primeiro:
        token = _token_de(primeiro.get("/cadastro").text)
        assert (
            primeiro.post(
                "/cadastro",
                data={**_dados_cadastro(email), CSRF_FORM_FIELD: token},
                follow_redirects=False,
            ).status_code
            == 303
        )

    with _novo_cliente() as segundo:
        token = _token_de(segundo.get("/cadastro").text)
        resposta = segundo.post(
            "/cadastro",
            data={**_dados_cadastro(email), CSRF_FORM_FIELD: token},
            follow_redirects=False,
        )

    assert resposta.status_code == 400
    assert "já está cadastrado" in resposta.text
    with SessionLocal() as db:
        total = len(db.scalars(select(Usuario).where(Usuario.email == email)).all())
    assert total == 1


def test_cadastro_sem_consentimento_nao_grava_nada(client: TestClient) -> None:
    email = _email()
    token = _token_de(client.get("/cadastro").text)

    resposta = client.post(
        "/cadastro",
        data={**_dados_cadastro(email, aceite=False), CSRF_FORM_FIELD: token},
        follow_redirects=False,
    )

    assert resposta.status_code == 400
    assert "termo de consentimento" in resposta.text
    with SessionLocal() as db:
        assert db.scalar(select(Usuario).where(Usuario.email == email)) is None


def test_servico_recusa_consentimento_ausente() -> None:
    with SessionLocal() as db, pytest.raises(auth.ConsentimentoObrigatorio):
        auth.cadastrar(
            db,
            email=_email(),
            senha=SENHA,
            municipio="Município de Teste",
            aceitou_termo=False,
        )


# --------------------------------------------------------------------------- #
# Login
# --------------------------------------------------------------------------- #


def test_login_invalido_nao_autentica_e_nao_vaza_pii(caplog) -> None:
    email = _email()
    with SessionLocal() as db:
        auth.cadastrar(
            db,
            email=email,
            senha=SENHA,
            municipio="Município de Teste",
            aceitou_termo=True,
        )

    with _novo_cliente() as cliente:
        token = _token_de(cliente.get("/entrar").text)
        senha_errada = "senha-errada-mas-longa-2026"
        resposta = cliente.post(
            "/entrar",
            data={
                "email": email,
                "senha": senha_errada,
                CSRF_FORM_FIELD: token,
            },
            follow_redirects=False,
        )

    assert resposta.status_code == 401
    assert "E-mail ou senha incorretos." in resposta.text
    assert email not in caplog.text
    assert senha_errada not in caplog.text


def test_login_com_senha_correta_cria_sessao() -> None:
    email = _email()
    with SessionLocal() as db:
        auth.cadastrar(
            db,
            email=email,
            senha=SENHA,
            municipio="Município de Teste",
            aceitou_termo=True,
        )

    with _novo_cliente() as cliente:
        token = _token_de(cliente.get("/entrar").text)
        resposta = cliente.post(
            "/entrar",
            data={"email": email, "senha": SENHA, CSRF_FORM_FIELD: token},
            follow_redirects=False,
        )
        cookie = cliente.cookies.get("incluitea_session")

    assert resposta.status_code == 303
    assert cookie


# --------------------------------------------------------------------------- #
# CSRF
# --------------------------------------------------------------------------- #


def test_todo_post_exige_csrf(client: TestClient) -> None:
    assert client.post("/cadastro", data=_dados_cadastro(_email())).status_code == 403
    assert client.post("/entrar", data={"email": _email(), "senha": SENHA}).status_code == 403
    assert client.post("/sair").status_code == 403


def test_formularios_trazem_token_csrf(client: TestClient) -> None:
    for caminho in ("/cadastro", "/entrar"):
        resposta = client.get(caminho)
        assert resposta.status_code == 200
        assert _TOKEN_RE.search(resposta.text) is not None


# --------------------------------------------------------------------------- #
# Logout global e sessão antiga
# --------------------------------------------------------------------------- #


def test_logout_global_invalida_cookie_antigo() -> None:
    app = create_app()

    @app.get("/_teste/csrf", include_in_schema=False)
    def _csrf(request: Request) -> dict[str, str]:
        from app.core.security import obter_token_csrf

        return {"csrf_token": obter_token_csrf(request)}

    @app.get("/_teste/protegido", include_in_schema=False)
    def _protegido(usuario: UsuarioLogado) -> dict[str, str]:
        return {"usuario_id": str(usuario.id)}

    email = _email()
    with TestClient(app) as cliente:
        token = _token_de(cliente.get("/cadastro").text)
        assert (
            cliente.post(
                "/cadastro",
                data={**_dados_cadastro(email), CSRF_FORM_FIELD: token},
                follow_redirects=False,
            ).status_code
            == 303
        )
        cookie_antigo = cliente.cookies.get("incluitea_session")
        assert cookie_antigo
        assert cliente.get("/_teste/protegido").status_code == 200

        token_sair = cliente.get("/_teste/csrf").json()["csrf_token"]
        assert (
            cliente.post(
                "/sair", data={CSRF_FORM_FIELD: token_sair}, follow_redirects=False
            ).status_code
            == 303
        )

        # Recoloca o cookie anterior: a versão de sessão no banco já mudou.
        cliente.cookies.set("incluitea_session", cookie_antigo, domain="testserver", path="/")
        assert cliente.get("/_teste/protegido").status_code == 401

        token_entrar = _token_de(cliente.get("/entrar").text)
        assert (
            cliente.post(
                "/entrar",
                data={
                    "email": email,
                    "senha": SENHA,
                    CSRF_FORM_FIELD: token_entrar,
                },
                follow_redirects=False,
            ).status_code
            == 303
        )
        assert cliente.get("/_teste/protegido").status_code == 200

    with SessionLocal() as db:
        usuario = db.scalar(select(Usuario).where(Usuario.email == email))
        assert usuario is not None
        assert usuario.sessao_versao == 1


# --------------------------------------------------------------------------- #
# Consentimento e termo
# --------------------------------------------------------------------------- #


def test_termo_exibe_versao_e_aviso(client: TestClient) -> None:
    resposta = client.get("/termo")

    assert resposta.status_code == 200
    assert auth.VERSAO_TERMO_ATUAL in resposta.text
    assert "não garante deferimento" in resposta.text


def test_consentimento_registrado_por_familia() -> None:
    email = _email()
    with SessionLocal() as db:
        resultado = auth.cadastrar(
            db,
            email=email,
            senha=SENHA,
            municipio="Município de Teste",
            aceitou_termo=True,
        )
        vigente = auth.consentimento_vigente(db, familia_id=resultado.familia.id)

        assert vigente is not None
        assert vigente.status is StatusConsentimento.ACEITO
        assert vigente.versao_termo == auth.VERSAO_TERMO_ATUAL
        assert vigente.crianca_id is None

        auth.revogar_consentimento(db, vigente)
        assert auth.consentimento_vigente(db, familia_id=resultado.familia.id) is None


# --------------------------------------------------------------------------- #
# IDOR — autorização por recurso, preparada para as rotas de família
# --------------------------------------------------------------------------- #


def test_idor_cuidador_nao_acessa_familia_de_outro() -> None:
    with SessionLocal() as db:
        alice = auth.cadastrar(
            db,
            email=_email(),
            senha=SENHA,
            municipio="Município A",
            aceitou_termo=True,
        )
        bruno = auth.cadastrar(
            db,
            email=_email(),
            senha=SENHA,
            municipio="Município B",
            aceitou_termo=True,
        )
        admin = Usuario(
            email=_email(),
            senha_hash="hash-de-teste",
            papel=Papel.ADMIN,
            sessao_versao=0,
        )
        db.add(admin)
        db.commit()

        assert auth.pode_acessar_familia(db, usuario=alice.usuario, familia_id=alice.familia.id)
        assert not auth.pode_acessar_familia(db, usuario=alice.usuario, familia_id=bruno.familia.id)
        assert not auth.pode_acessar_familia(db, usuario=bruno.usuario, familia_id=alice.familia.id)
        # RN17: ADMIN não acessa dados de família.
        assert not auth.pode_acessar_familia(db, usuario=admin, familia_id=alice.familia.id)

        with pytest.raises(auth.AcessoNegadoError) as erro:
            auth.exigir_acesso_familia(db, usuario=alice.usuario, familia_id=bruno.familia.id)
        assert str(erro.value) == "Recurso não encontrado."

        with pytest.raises(auth.AcessoNegadoError):
            auth.exigir_acesso_familia(db, usuario=admin, familia_id=alice.familia.id)


def test_idor_identificador_invalido_nao_autoriza() -> None:
    with SessionLocal() as db:
        alice = auth.cadastrar(
            db,
            email=_email(),
            senha=SENHA,
            municipio="Município A",
            aceitou_termo=True,
        )
        assert not auth.pode_acessar_familia(db, usuario=alice.usuario, familia_id="nao-e-uuid")
