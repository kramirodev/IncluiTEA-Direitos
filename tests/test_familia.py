"""Testes de família e criança: validação, rotas e autorização por recurso (RF05).

Cobrem RN09, RN16, RN18 e RN19, inclusive o teste de IDOR no nível HTTP e no
serviço. Nenhum teste usa dado real de pessoa.
"""

from __future__ import annotations

import re
import uuid
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.db import SessionLocal
from app.core.security import CSRF_FORM_FIELD
from app.main import create_app
from app.models import Crianca, Familia, Papel, Usuario
from app.services import auth
from app.services import familia as familia_service
from app.services.auth import AcessoNegadoError, ErroDeValidacao

SENHA = "cafe-com-leite-2026"
_TOKEN_RE = re.compile(rf'name="{CSRF_FORM_FIELD}"\s+value="([^"]+)"')


def _token(html: str) -> str:
    encontrado = _TOKEN_RE.search(html)
    assert encontrado is not None, "formulário sem token CSRF"
    return encontrado.group(1)


def _email() -> str:
    return f"familia-{uuid.uuid4().hex[:12]}@exemplo.test"


def _novo_cliente() -> TestClient:
    return TestClient(create_app())


def _cadastrar(cliente: TestClient, *, municipio: str = "Município A") -> str:
    email = _email()
    token = _token(cliente.get("/cadastro").text)
    resposta = cliente.post(
        "/cadastro",
        data={
            "email": email,
            "senha": SENHA,
            "municipio": municipio,
            "aceite": "1",
            CSRF_FORM_FIELD: token,
        },
        follow_redirects=False,
    )
    assert resposta.status_code == 303
    return email


def _familia_de(email: str) -> Familia:
    with SessionLocal() as db:
        usuario = db.scalar(select(Usuario).where(Usuario.email == email))
        assert usuario is not None
        familia = db.scalar(
            select(Familia).where(Familia.usuario_responsavel_id == usuario.id)
        )
        assert familia is not None
        db.expunge(familia)
        return familia


# --------------------------------------------------------------------------- #
# Serviço
# --------------------------------------------------------------------------- #


def test_criar_familia_exige_municipio() -> None:
    with SessionLocal() as db:
        usuario = Usuario(
            email=_email(), senha_hash="hash-de-teste", papel=Papel.CUIDADOR
        )
        db.add(usuario)
        db.flush()

        with pytest.raises(ErroDeValidacao, match="município"):
            familia_service.criar_familia(db, usuario=usuario, municipio="   ")
        assert db.scalar(select(Familia).where(Familia.usuario_responsavel_id == usuario.id)) is None


def test_criar_e_editar_familia_com_renda_per_capita() -> None:
    with SessionLocal() as db:
        usuario = Usuario(
            email=_email(), senha_hash="hash-de-teste", papel=Papel.CUIDADOR
        )
        db.add(usuario)
        db.flush()

        familia = familia_service.criar_familia(
            db,
            usuario=usuario,
            municipio="Município A",
            renda_mensal="1200,00",
            num_membros="3",
        )
        assert familia.municipio == "Município A"
        assert familia.renda_per_capita() == 400

        atualizada = familia_service.atualizar_familia(
            db,
            usuario=usuario,
            familia_id=familia.id,
            municipio="Município B",
            renda_mensal="900.00",
            num_membros="2",
        )
        assert atualizada.municipio == "Município B"
        assert atualizada.renda_per_capita() == 450

        with pytest.raises(ErroDeValidacao, match="município"):
            familia_service.atualizar_familia(
                db,
                usuario=usuario,
                familia_id=familia.id,
                municipio="",
            )


def test_crianca_exige_iniciais_e_data_valida() -> None:
    with SessionLocal() as db:
        resultado = auth.cadastrar(
            db,
            email=_email(),
            senha=SENHA,
            municipio="Município A",
            aceitou_termo=True,
        )

        with pytest.raises(ErroDeValidacao, match="iniciais"):
            familia_service.criar_crianca(
                db,
                usuario=resultado.usuario,
                familia_id=resultado.familia.id,
                iniciais="  ",
                data_nascimento="2018-05-20",
            )

        with pytest.raises(ErroDeValidacao, match="futuro"):
            familia_service.criar_crianca(
                db,
                usuario=resultado.usuario,
                familia_id=resultado.familia.id,
                iniciais="M.S.",
                data_nascimento=(date.today() + timedelta(days=1)).isoformat(),
            )

        crianca = familia_service.criar_crianca(
            db,
            usuario=resultado.usuario,
            familia_id=resultado.familia.id,
            iniciais="M.S.",
            data_nascimento="2018-05-20",
            cid="f84.0",
        )
        assert crianca.iniciais == "M.S."
        assert crianca.cid_criptografado == "F84.0"  # texto claro no ORM, cifrado no banco

        editada = familia_service.editar_crianca(
            db,
            usuario=resultado.usuario,
            crianca_id=crianca.id,
            iniciais="M.S.",
            data_nascimento="2018-05-21",
            cid=None,
        )
        assert editada.data_nascimento == date(2018, 5, 21)
        assert editada.cid_criptografado is None


def test_servico_idor_familia_crianca() -> None:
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
        crianca = familia_service.criar_crianca(
            db,
            usuario=alice.usuario,
            familia_id=alice.familia.id,
            iniciais="A.L.",
            data_nascimento="2017-03-01",
        )

        with pytest.raises(AcessoNegadoError):
            familia_service.obter_familia(
                db, usuario=bruno.usuario, familia_id=alice.familia.id
            )
        with pytest.raises(AcessoNegadoError):
            familia_service.obter_crianca(
                db, usuario=bruno.usuario, crianca_id=crianca.id
            )
        with pytest.raises(AcessoNegadoError):
            familia_service.editar_crianca(
                db,
                usuario=bruno.usuario,
                crianca_id=crianca.id,
                iniciais="B.R.",
                data_nascimento="2017-03-01",
            )


# --------------------------------------------------------------------------- #
# HTTP
# --------------------------------------------------------------------------- #


def test_pagina_de_familia_exige_login(client: TestClient) -> None:
    assert client.get("/familia").status_code == 401
    assert client.get("/criancas/nova").status_code == 401


def test_editar_familia_renderiza_e_salva() -> None:
    with _novo_cliente() as cliente:
        email = _cadastrar(cliente, municipio="Município A")

        pagina = cliente.get("/familia")
        assert pagina.status_code == 200
        assert "Município A" in pagina.text
        assert 'name="municipio"' in pagina.text

        token = _token(pagina.text)
        resposta = cliente.post(
            "/familia",
            data={
                "municipio": "Município C",
                "renda_mensal": "1500,00",
                "num_membros": "3",
                CSRF_FORM_FIELD: token,
            },
            follow_redirects=False,
        )
        assert resposta.status_code == 303

        pagina = cliente.get("/familia")
        assert "Município C" in pagina.text
        assert "R$ 500,00" in pagina.text or "500.00" in pagina.text

    assert _familia_de(email).municipio == "Município C"


def test_editar_familia_sem_municipio_mostra_erro_sem_stack_trace() -> None:
    with _novo_cliente() as cliente:
        _cadastrar(cliente)
        token = _token(cliente.get("/familia").text)

        resposta = cliente.post(
            "/familia",
            data={"municipio": "  ", CSRF_FORM_FIELD: token},
            follow_redirects=False,
        )

    assert resposta.status_code == 400
    assert "Informe o município" in resposta.text
    assert "Traceback" not in resposta.text


def test_fluxo_de_criar_e_editar_crianca() -> None:
    with _novo_cliente() as cliente:
        email = _cadastrar(cliente)

        formulario = cliente.get("/criancas/nova")
        assert formulario.status_code == 200
        token = _token(formulario.text)
        resposta = cliente.post(
            "/criancas/nova",
            data={
                "iniciais": "M.S.",
                "data_nascimento": "2018-05-20",
                "cid": "F84.0",
                CSRF_FORM_FIELD: token,
            },
            follow_redirects=False,
        )
        assert resposta.status_code == 303
        assert "M.S." in cliente.get("/familia").text

        with SessionLocal() as db:
            usuario = db.scalar(select(Usuario).where(Usuario.email == email))
            assert usuario is not None
            familia = db.scalar(
                select(Familia).where(Familia.usuario_responsavel_id == usuario.id)
            )
            assert familia is not None
            crianca = db.scalar(
                select(Crianca).where(Crianca.familia_id == familia.id)
            )
            assert crianca is not None
            crianca_id = crianca.id

        pagina = cliente.get(f"/criancas/{crianca_id}/editar")
        assert pagina.status_code == 200
        token = _token(pagina.text)
        resposta = cliente.post(
            f"/criancas/{crianca_id}/editar",
            data={
                "iniciais": "M.S.",
                "data_nascimento": "2018-05-21",
                "cid": "",
                CSRF_FORM_FIELD: token,
            },
            follow_redirects=False,
        )
        assert resposta.status_code == 303

    with SessionLocal() as db:
        crianca = db.get(Crianca, crianca_id)
        assert crianca is not None
        assert crianca.data_nascimento == date(2018, 5, 21)
        assert crianca.cid_criptografado is None


def test_idor_http_familia_e_crianca_de_outro_usuario() -> None:
    with _novo_cliente() as alice, _novo_cliente() as bruno:
        email_alice = _cadastrar(alice, municipio="Município A")
        _cadastrar(bruno, municipio="Município B")
        familia_alice = _familia_de(email_alice)

        with SessionLocal() as db:
            usuario = db.get(Usuario, familia_alice.usuario_responsavel_id)
            assert usuario is not None
            crianca = familia_service.criar_crianca(
                db,
                usuario=usuario,
                familia_id=familia_alice.id,
                iniciais="A.L.",
                data_nascimento="2017-03-01",
            )
            crianca_id = crianca.id

        assert alice.get(f"/familia/{familia_alice.id}").status_code == 200
        assert bruno.get(f"/familia/{familia_alice.id}").status_code == 404
        assert bruno.get(f"/criancas/{crianca_id}/editar").status_code == 404

        token = _token(bruno.get("/familia").text)
        resposta = bruno.post(
            f"/criancas/{crianca_id}/editar",
            data={
                "iniciais": "B.R.",
                "data_nascimento": "2017-03-01",
                CSRF_FORM_FIELD: token,
            },
            follow_redirects=False,
        )
        assert resposta.status_code == 404

        # B enxerga só o próprio município, nunca o de A.
        pagina_b = bruno.get("/familia").text
        assert "Município B" in pagina_b
        assert "Município A" not in pagina_b

    with SessionLocal() as db:
        crianca = db.get(Crianca, crianca_id)
        assert crianca is not None
        assert crianca.iniciais == "A.L."
