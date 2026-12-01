"""Fluxo do requerimento: RN01, RN05, RN14 e bloqueio do PDF sem documentos."""

from __future__ import annotations

import pytest
from seeds.seed import semear
from sqlalchemy import select

from app.core.db import SessionLocal
from app.models import StatusAvaliacao, Usuario
from app.services import elegibilidade, familia, pdf


def _demo(db):
    semear(db)
    usuario = db.scalar(select(Usuario).where(Usuario.email == "demo@incluitea.local"))
    assert usuario is not None
    return usuario


def test_requerimento_ativo_e_unico_por_crianca_e_beneficio() -> None:
    with SessionLocal() as db:
        usuario = _demo(db)
        familia_demo = familia.obter_familia_do_usuario(db, usuario=usuario)
        crianca = familia.criar_crianca(
            db, usuario=usuario, familia_id=familia_demo.id,
            iniciais="A. C.", data_nascimento="2019-05-10",
        )
        primeiro = elegibilidade.criar_requerimento(
            db, usuario=usuario, crianca_id=crianca.id, codigo_beneficio="TERAPIAS_SUS"
        )
        segundo = elegibilidade.criar_requerimento(
            db, usuario=usuario, crianca_id=crianca.id, codigo_beneficio="TERAPIAS_SUS"
        )
        assert segundo.id == primeiro.id


def test_avaliacao_explicavel_e_pdf_bloqueado_sem_documentos() -> None:
    with SessionLocal() as db:
        usuario = _demo(db)
        familia_demo = familia.obter_familia_do_usuario(db, usuario=usuario)
        crianca = familia.criar_crianca(
            db, usuario=usuario, familia_id=familia_demo.id,
            iniciais="B. R.", data_nascimento="2018-02-03",
        )
        requerimento = elegibilidade.criar_requerimento(
            db, usuario=usuario, crianca_id=crianca.id, codigo_beneficio="TERAPIAS_SUS"
        )

        avaliacao = elegibilidade.avaliar(db, usuario=usuario, requerimento=requerimento)
        assert avaliacao.status == StatusAvaliacao.NAO_ELEGIVEL
        assert avaliacao.resultados, "a avaliação precisa registrar cada critério (RN14)"

        itens = elegibilidade.montar_checklist(db, usuario=usuario, requerimento=requerimento)
        assert len(itens) == 4
        assert not elegibilidade.checklist_completo(requerimento)

        with pytest.raises(elegibilidade.ErroRequerimento):
            pdf.gerar_declaracao(db, usuario=usuario, requerimento=requerimento)
