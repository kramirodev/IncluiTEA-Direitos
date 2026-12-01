"""Testes de documentos: tipo real, limite, status, ciclo de vida e IDOR (RF07).

Cobrem RN09, RN11 e RN15. Os arquivos de teste são bytes sintéticos; nenhum
documento real ou dado de pessoa é usado.
"""

from __future__ import annotations

import re
import uuid
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.config import settings
from app.core.db import SessionLocal
from app.core.security import CSRF_FORM_FIELD
from app.main import create_app
from app.models import Documento, StatusDocumento, Usuario
from app.models.documento import (
    TIPO_CPF,
    TIPO_ENCAMINHAMENTO,
    TIPO_LAUDO_MEDICO,
)
from app.services import auth
from app.services import documentos as documentos_service
from app.services.auth import AcessoNegadoError

SENHA = "cafe-com-leite-2026"
_TOKEN_RE = re.compile(rf'name="{CSRF_FORM_FIELD}"\s+value="([^"]+)"')

PDF = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\n%%EOF\n"
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 24
JPG = b"\xff\xd8\xff\xe0" + b"\x00" * 24
EXE = b"MZ\x90\x00\x03\x00\x00\x00" + b"\x00" * 24


def _token(html: str) -> str:
    encontrado = _TOKEN_RE.search(html)
    assert encontrado is not None, "formulário sem token CSRF"
    return encontrado.group(1)


def _email() -> str:
    return f"documento-{uuid.uuid4().hex[:12]}@exemplo.test"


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


def _upload(cliente: TestClient, conteudo: bytes, nome: str = "laudo.pdf", **campos: str):
    token = _token(cliente.get("/documentos").text)
    dados = {"tipo": TIPO_LAUDO_MEDICO, CSRF_FORM_FIELD: token, **campos}
    return cliente.post(
        "/documentos",
        data=dados,
        files={"arquivo": (nome, conteudo, "application/pdf")},
        follow_redirects=False,
    )


# --------------------------------------------------------------------------- #
# Validação de conteúdo (magic bytes) e limite
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    ("conteudo", "mime", "extensao"),
    [
        (PDF, "application/pdf", ".pdf"),
        (PNG, "image/png", ".png"),
        (JPG, "image/jpeg", ".jpg"),
    ],
)
def test_aceita_pdf_jpg_png_pelo_conteudo(
    conteudo: bytes, mime: str, extensao: str, tmp_path
) -> None:
    arquivo = documentos_service.salvar_arquivo(
        conteudo, nome_original="arquivo-com-extensao-errada.bin", upload_dir=tmp_path
    )

    assert arquivo.mime == mime
    assert arquivo.nome_armazenado.endswith(extensao)
    # Nome aleatório, não o nome original.
    assert "arquivo-com-extensao-errada" not in arquivo.nome_armazenado
    assert (tmp_path / arquivo.nome_armazenado).read_bytes() == conteudo


def test_rejeita_executavel_renomeado_para_pdf(tmp_path) -> None:
    with pytest.raises(documentos_service.TipoArquivoNaoPermitido) as erro:
        documentos_service.salvar_arquivo(
            EXE, nome_original="laudo.pdf", upload_dir=tmp_path
        )

    assert "não é PDF, JPG ou PNG" in str(erro.value)
    assert list(tmp_path.iterdir()) == []


def test_rejeita_arquivo_acima_do_limite(tmp_path) -> None:
    limite = len(PDF)
    with pytest.raises(documentos_service.ArquivoMuitoGrande) as erro:
        documentos_service.salvar_arquivo(
            PDF + b"x" * 20,
            nome_original="laudo.pdf",
            upload_dir=tmp_path,
            max_bytes=limite,
            max_mb=1,
        )

    assert "mais de 1 MB" in str(erro.value)
    assert list(tmp_path.iterdir()) == []


def test_rejeita_arquivo_vazio(tmp_path) -> None:
    with pytest.raises(documentos_service.ArquivoVazio):
        documentos_service.salvar_arquivo(
            b"", nome_original="laudo.pdf", upload_dir=tmp_path
        )


# --------------------------------------------------------------------------- #
# Status por validade (RN15)
# --------------------------------------------------------------------------- #


def test_status_por_validade() -> None:
    hoje = date(2026, 12, 1)
    assert (
        documentos_service.calcular_status(date(2026, 11, 30), referencia=hoje)
        is StatusDocumento.VENCIDO
    )
    assert (
        documentos_service.calcular_status(date(2026, 12, 1), referencia=hoje)
        is StatusDocumento.VALIDO
    )
    assert (
        documentos_service.calcular_status(date(2027, 1, 1), referencia=hoje)
        is StatusDocumento.VALIDO
    )
    assert (
        documentos_service.calcular_status(None, referencia=hoje)
        is StatusDocumento.VALIDO
    )
    assert (
        documentos_service.calcular_status(None, tem_arquivo=False)
        is StatusDocumento.PENDENTE
    )


# --------------------------------------------------------------------------- #
# Serviço: registrar, substituir e remover
# --------------------------------------------------------------------------- #


def test_ciclo_de_vida_do_documento() -> None:
    with SessionLocal() as db:
        resultado = auth.cadastrar(
            db,
            email=_email(),
            senha=SENHA,
            municipio="Município A",
            aceitou_termo=True,
        )

        documento = documentos_service.registrar_documento(
            db,
            usuario=resultado.usuario,
            familia_id=resultado.familia.id,
            tipo=TIPO_LAUDO_MEDICO,
            conteudo=PDF,
            nome_original="laudo.pdf",
            orgao_emissor="Hospital Municipal",
            emitido_em="2025-01-10",
            validade="2025-02-10",  # já vencido
            cid="F84.0",
            observacoes="Observação clínica fictícia",
        )
        assert documento.status is StatusDocumento.VENCIDO
        caminho_antigo = settings.upload_dir / documento.caminho_armazenado
        assert caminho_antigo.exists()

        substituido = documentos_service.substituir_documento(
            db,
            usuario=resultado.usuario,
            documento_id=documento.id,
            tipo=TIPO_ENCAMINHAMENTO,
            conteudo=PNG,
            nome_original="encaminhamento.png",
            validade=(date.today() + timedelta(days=30)).isoformat(),
        )
        assert substituido.id == documento.id
        assert substituido.tipo == TIPO_ENCAMINHAMENTO
        assert substituido.mime == "image/png"
        assert substituido.status is StatusDocumento.VALIDO
        assert not caminho_antigo.exists()  # binário antigo foi removido
        caminho_novo = settings.upload_dir / substituido.caminho_armazenado
        assert caminho_novo.exists()

        documentos_service.remover_documento(
            db, usuario=resultado.usuario, documento_id=documento.id
        )
        assert db.get(Documento, documento.id) is None
        assert not caminho_novo.exists()


def test_documento_cpf_guarda_identificador_cifrado() -> None:
    with SessionLocal() as db:
        resultado = auth.cadastrar(
            db,
            email=_email(),
            senha=SENHA,
            municipio="Município A",
            aceitou_termo=True,
        )
        documento = documentos_service.registrar_documento(
            db,
            usuario=resultado.usuario,
            familia_id=resultado.familia.id,
            tipo=TIPO_CPF,
            conteudo=PDF,
            nome_original="cpf.pdf",
            identificador="123.456.789-09",
        )
        assert documento.identificador_criptografado == "123.456.789-09"


def test_servico_idor_documento() -> None:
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
        documento = documentos_service.registrar_documento(
            db,
            usuario=alice.usuario,
            familia_id=alice.familia.id,
            tipo=TIPO_LAUDO_MEDICO,
            conteudo=PDF,
            nome_original="laudo-alice.pdf",
        )

        with pytest.raises(AcessoNegadoError):
            documentos_service.obter_documento(
                db, usuario=bruno.usuario, documento_id=documento.id
            )
        with pytest.raises(AcessoNegadoError):
            documentos_service.remover_documento(
                db, usuario=bruno.usuario, documento_id=documento.id
            )
        with pytest.raises(AcessoNegadoError):
            documentos_service.listar_documentos(
                db, usuario=bruno.usuario, familia_id=alice.familia.id
            )
        with pytest.raises(AcessoNegadoError):
            documentos_service.registrar_documento(
                db,
                usuario=bruno.usuario,
                familia_id=alice.familia.id,
                tipo=TIPO_LAUDO_MEDICO,
                conteudo=PDF,
                nome_original="invasao.pdf",
            )

        assert db.get(Documento, documento.id) is not None


# --------------------------------------------------------------------------- #
# HTTP
# --------------------------------------------------------------------------- #


def test_pagina_de_documentos_exige_login(client: TestClient) -> None:
    assert client.get("/documentos").status_code == 401
    assert client.post("/documentos").status_code == 403


def test_upload_http_aceita_pdf_e_grava_fora_do_publico() -> None:
    with _novo_cliente() as cliente:
        email = _cadastrar(cliente)
        resposta = _upload(cliente, PDF, nome="laudo-2026.pdf")

        assert resposta.status_code == 303
        assert resposta.headers["location"] == "/documentos"

        with SessionLocal() as db:
            usuario = db.scalar(select(Usuario).where(Usuario.email == email))
            assert usuario is not None
            documento = db.scalar(
                select(Documento).where(Documento.familia_id == usuario.familias[0].id)
            )
            assert documento is not None
            assert documento.mime == "application/pdf"
            assert documento.tamanho_bytes == len(PDF)
            assert len(documento.hash_arquivo) == 64
            caminho = settings.upload_dir / documento.caminho_armazenado
            assert caminho.exists()
            assert "static" not in caminho.parts
            assert documento.nome_arquivo == "laudo-2026.pdf"

        lista = cliente.get("/documentos")
        assert "Laudo médico" in lista.text
        assert "Válido" in lista.text


def test_upload_http_rejeita_exe_renomeado_sem_stack_trace() -> None:
    with _novo_cliente() as cliente:
        _cadastrar(cliente)
        resposta = _upload(cliente, EXE, nome="laudo.pdf")

    assert resposta.status_code == 400
    assert "não é PDF, JPG ou PNG" in resposta.text
    assert "Traceback" not in resposta.text


def test_upload_http_rejeita_arquivo_acima_do_limite() -> None:
    with _novo_cliente() as cliente:
        _cadastrar(cliente)
        grande = PDF + b"0" * settings.max_upload_bytes
        resposta = _upload(cliente, grande, nome="laudo-grande.pdf")

    assert resposta.status_code == 400
    assert f"mais de {settings.max_upload_mb} MB" in resposta.text
    assert "Traceback" not in resposta.text


def test_upload_http_sem_csrf_e_rejeitado() -> None:
    with _novo_cliente() as cliente:
        _cadastrar(cliente)
        resposta = cliente.post(
            "/documentos",
            data={"tipo": TIPO_LAUDO_MEDICO},
            files={"arquivo": ("laudo.pdf", PDF, "application/pdf")},
            follow_redirects=False,
        )

    assert resposta.status_code == 403


def test_idor_http_documento_de_outro_usuario() -> None:
    with _novo_cliente() as alice, _novo_cliente() as bruno:
        email_alice = _cadastrar(alice, municipio="Município A")
        _cadastrar(bruno, municipio="Município B")

        assert _upload(alice, PDF, nome="laudo-secreto-alice.pdf").status_code == 303
        with SessionLocal() as db:
            usuario = db.scalar(select(Usuario).where(Usuario.email == email_alice))
            assert usuario is not None
            documento = db.scalar(
                select(Documento).where(Documento.familia_id == usuario.familias[0].id)
            )
            assert documento is not None
            documento_id = documento.id

        # B não vê o documento de A na própria lista.
        lista_b = bruno.get("/documentos")
        assert lista_b.status_code == 200
        assert "laudo-secreto-alice.pdf" not in lista_b.text

        token = _token(lista_b.text)
        resposta = bruno.post(
            f"/documentos/{documento_id}/remover",
            data={CSRF_FORM_FIELD: token},
            follow_redirects=False,
        )
        assert resposta.status_code == 404

    with SessionLocal() as db:
        assert db.get(Documento, documento_id) is not None
