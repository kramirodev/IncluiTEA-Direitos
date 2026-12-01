"""Testes do seed: dados de referência versionados e idempotência (ADR-002 D9)."""

from __future__ import annotations

from seeds.seed import ADMIN_EMAIL, DEMO_EMAIL, VIGENCIA_INICIO, semear
from sqlalchemy import select

from app.core.db import SessionLocal
from app.models import (
    Beneficio,
    Consentimento,
    CriterioElegibilidade,
    Familia,
    Papel,
    Parametro,
    StatusConsentimento,
    StatusVersao,
    Usuario,
    VersaoRegra,
)


def test_seed_cria_beneficios_versoes_criterios_e_parametros() -> None:
    with SessionLocal() as db:
        contagens = semear(db)

        codigos = set(db.scalars(select(Beneficio.codigo)).all())
        assert codigos == {"BPC", "PASSE_LIVRE", "TERAPIAS_SUS"}
        assert contagens["beneficios"] == 3
        assert contagens["versoes_regra"] == 3
        assert contagens["criterios"] == 15
        assert contagens["parametros"] >= 7

        versoes = db.scalars(select(VersaoRegra)).all()
        assert len(versoes) == 3
        assert all(v.status is StatusVersao.VIGENTE for v in versoes)
        assert all(v.vigencia_inicio == VIGENCIA_INICIO for v in versoes)

        salario = db.scalar(select(Parametro).where(Parametro.chave == "salario_minimo"))
        assert salario is not None
        assert salario.tipo == "moeda"
        assert "[VERIFICAR]" in (salario.descricao or "")

        criterios = db.scalars(select(CriterioElegibilidade)).all()
        assert all(criterio.motivo for criterio in criterios)
        assert any(criterio.parametro_id is not None for criterio in criterios)


def test_seed_e_idempotente() -> None:
    with SessionLocal() as db:
        primeira = semear(db)
        segunda = semear(db)

    assert primeira == segunda
    assert segunda["beneficios"] == 3
    assert segunda["usuarios"] == 2
    assert segunda["familias"] == 1
    assert segunda["versoes_regra"] == 3
    assert segunda["parametros"] == 7
    assert segunda["criterios"] == 15


def test_seed_cria_os_15_criterios_com_documentos_por_beneficio() -> None:
    with SessionLocal() as db:
        semear(db)

        beneficios = {
            beneficio.codigo: beneficio
            for beneficio in db.scalars(select(Beneficio)).all()
        }
        campos_por_beneficio: dict[str, set[str]] = {}
        for codigo, beneficio in beneficios.items():
            versao = beneficio.versoes[0]
            campos_por_beneficio[codigo] = {criterio.campo for criterio in versao.criterios}

        assert len(campos_por_beneficio["BPC"]) == 6
        assert {
            "renda_per_capita",
            "cadunico_atualizado_em",
            "documento_LAUDO_MEDICO",
            "documento_CPF",
            "documento_COMPROVANTE_RESIDENCIA",
            "documento_DOCUMENTO_FOTO",
        } == campos_por_beneficio["BPC"]

        assert len(campos_por_beneficio["PASSE_LIVRE"]) == 5
        assert {
            "documento_LAUDO_MEDICO",
            "documento_DOCUMENTO_FOTO",
            "documento_COMPROVANTE_RESIDENCIA",
            "cadunico_atualizado_em",
            "documento_CARTAO_SUS",
        } == campos_por_beneficio["PASSE_LIVRE"]

        assert len(campos_por_beneficio["TERAPIAS_SUS"]) == 4
        assert {
            "documento_LAUDO_MEDICO",
            "documento_ENCAMINHAMENTO",
            "documento_CARTAO_SUS",
            "documento_COMPROVANTE_RESIDENCIA",
        } == campos_por_beneficio["TERAPIAS_SUS"]

        total = sum(len(campos) for campos in campos_por_beneficio.values())
        assert total == 15


def test_seed_cria_admin_e_demo_com_consentimento() -> None:
    with SessionLocal() as db:
        semear(db)

        admin = db.scalar(select(Usuario).where(Usuario.email == ADMIN_EMAIL))
        demo = db.scalar(select(Usuario).where(Usuario.email == DEMO_EMAIL))
        assert admin is not None and admin.papel is Papel.ADMIN
        assert demo is not None and demo.papel is Papel.CUIDADOR
        assert admin.id != demo.id

        familia = db.scalar(select(Familia).where(Familia.usuario_responsavel_id == demo.id))
        assert familia is not None
        assert familia.municipio

        consentimento = db.scalar(
            select(Consentimento).where(Consentimento.familia_id == familia.id)
        )
        assert consentimento is not None
        assert consentimento.status is StatusConsentimento.ACEITO
        assert consentimento.aceito_em is not None
