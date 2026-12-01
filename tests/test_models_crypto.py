"""Testes da criptografia de campo (RNF04) e dos modelos do DER."""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal

import pytest
from cryptography.fernet import Fernet
from sqlalchemy import select, text

from app.core.config import Settings
from app.core.crypto import (
    ConteudoCifradoInvalido,
    CriptografiaNaoConfigurada,
    chave_efetiva,
    criptografar,
    descriptografar,
    verificar_configuracao_criptografia,
)
from app.core.db import SessionLocal
from app.models import (
    Crianca,
    Documento,
    Familia,
    Papel,
    Usuario,
)
from app.models.documento import TIPO_CPF, TIPO_LAUDO_MEDICO


def _familia(db) -> tuple[Usuario, Familia]:
    usuario = Usuario(
        email=f"crypto-{uuid.uuid4().hex[:12]}@exemplo.test",
        senha_hash="hash-de-teste",
        papel=Papel.CUIDADOR,
        sessao_versao=0,
    )
    db.add(usuario)
    db.flush()
    familia = Familia(
        usuario_responsavel_id=usuario.id,
        municipio="Município de Teste",
        renda_mensal=Decimal("900.00"),
        num_membros=3,
    )
    db.add(familia)
    db.flush()
    return usuario, familia


def test_criptografia_ida_e_volta() -> None:
    token = criptografar("F84.0")

    assert token is not None
    assert token != "F84.0"
    assert "F84.0" not in token
    assert descriptografar(token) == "F84.0"


def test_criptografia_de_campo_opcional() -> None:
    assert criptografar(None) is None
    assert criptografar("") is None
    assert descriptografar(None) is None
    assert descriptografar("") is None


def test_token_adulterado_falha_alto_sem_vazar_conteudo() -> None:
    token = criptografar("texto sensível")
    assert token is not None
    with pytest.raises(ConteudoCifradoInvalido) as erro:
        descriptografar(token[:-2] + "AA")
    assert "texto sensível" not in str(erro.value)


def test_producao_sem_chave_falha_na_subida() -> None:
    config = Settings(app_env="production", secret_key="z" * 48)

    with pytest.raises(CriptografiaNaoConfigurada):
        verificar_configuracao_criptografia(config)


def test_aplicacao_recusa_subir_em_producao_sem_chave() -> None:
    from app.main import create_app

    with pytest.raises(CriptografiaNaoConfigurada):
        create_app(Settings(app_env="production", secret_key="z" * 48))


def test_producao_com_chave_valida_sobe() -> None:
    chave = Fernet.generate_key().decode()
    config = Settings(app_env="production", secret_key="z" * 48, field_encryption_key=chave)

    verificar_configuracao_criptografia(config)  # não levanta


def test_desenvolvimento_deriva_chave_do_secret() -> None:
    config = Settings(app_env="test", secret_key="segredo-de-teste")

    assert chave_efetiva(config)


def test_cid_da_crianca_e_cifrado_no_banco() -> None:
    with SessionLocal() as db:
        _, familia = _familia(db)
        crianca = Crianca(
            familia_id=familia.id,
            iniciais="M.S.",
            data_nascimento=date(2018, 5, 20),
            cid_criptografado="F84.0",
        )
        db.add(crianca)
        db.commit()
        crianca_id = crianca.id

    with SessionLocal() as db:
        bruto = db.execute(text("SELECT cid_criptografado FROM criancas")).scalar_one()
        assert bruto != "F84.0"
        assert "F84.0" not in bruto
        lido = db.get(Crianca, crianca_id)
        assert lido is not None
        assert lido.cid_criptografado == "F84.0"


def test_identificador_e_observacoes_do_documento_sao_cifrados() -> None:
    with SessionLocal() as db:
        _, familia = _familia(db)
        documento = Documento(
            familia_id=familia.id,
            tipo=TIPO_LAUDO_MEDICO,
            nome_arquivo="laudo.pdf",
            mime="application/pdf",
            tamanho_bytes=123,
            hash_arquivo="a" * 64,
            caminho_armazenado="private/laudo.pdf",
            identificador_criptografado="12345678909",
            cid_criptografado="F84.0",
            observacoes_criptografadas="Observação clínica fictícia",
        )
        db.add(documento)
        db.flush()
        db.add(
            Documento(
                familia_id=familia.id,
                tipo=TIPO_CPF,
                nome_arquivo="cpf.pdf",
                mime="application/pdf",
                tamanho_bytes=10,
                hash_arquivo="b" * 64,
                caminho_armazenado="private/cpf.pdf",
                identificador_criptografado="12345678909",
            )
        )
        db.commit()
        documento_id = documento.id

    with SessionLocal() as db:
        linha = db.execute(
            text(
                "SELECT identificador_criptografado, cid_criptografado, "
                "observacoes_criptografadas FROM documentos "
                "WHERE nome_arquivo = 'laudo.pdf'"
            )
        ).one()
        assert all("12345678909" not in valor for valor in linha if valor)
        assert all("F84.0" not in valor for valor in linha if valor)
        assert all("fictícia" not in valor for valor in linha if valor)

        lido = db.get(Documento, documento_id)
        assert lido is not None
        assert lido.cid_criptografado == "F84.0"
        assert lido.observacoes_criptografadas == "Observação clínica fictícia"


def test_restricoes_de_unicidade_do_der() -> None:
    """E-mail único e código de benefício único estão no banco, não só na aplicação."""
    from sqlalchemy.exc import IntegrityError

    from app.models import Beneficio

    with SessionLocal() as db:
        db.add(
            Usuario(
                email="unico@exemplo.test",
                senha_hash="hash",
                papel=Papel.CUIDADOR,
            )
        )
        db.commit()
        db.add(
            Usuario(
                email="unico@exemplo.test",
                senha_hash="outro-hash",
                papel=Papel.CUIDADOR,
            )
        )
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()

        db.add(Beneficio(codigo="BPC", nome="Um", orgao="INSS"))
        db.commit()
        db.add(Beneficio(codigo="BPC", nome="Dois", orgao="INSS"))
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()

        assert db.scalar(select(Beneficio).where(Beneficio.codigo == "BPC")) is not None
