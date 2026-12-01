"""Rotas do painel e do requerimento (RF06, RF08, RF09, RF10, RF11).

Router só orquestra: valida entrada, chama serviço, devolve resposta (ADR-001 D3).
"""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import CSRF_FORM_FIELD, exigir_csrf, obter_token_csrf
from app.core.templates import templates
from app.models import Beneficio, EventoRequerimento, Papel, Usuario
from app.routers.auth import UsuarioLogado
from app.services import elegibilidade as elegibilidade_service
from app.services import familia as familia_service
from app.services import pdf as pdf_service
from app.services.auth import AcessoNegadoError

router = APIRouter(tags=["requerimentos"])

_ROTULOS = {
    "RASCUNHO": "Em preenchimento",
    "PENDENTE": "Aguardando documentos",
    "EM_ANALISE": "Em análise",
    "CONCLUIDO": "Pronto para protocolar",
    "DEFERIDO": "Aprovado (deferido)",
    "INDEFERIDO": "Negado (indeferido)",
}

_ROTULOS_EVENTO = {
    "CRIACAO": "Pedido aberto",
    "AVALIACAO": "Elegibilidade avaliada",
    "EMISSAO_PDF": "PDF emitido",
    "MUDANCA_STATUS": "Status alterado",
    "INDEFERIMENTO": "Pedido negado",
    "RECURSO": "Recurso registrado",
    "EXCLUSAO": "Dados excluídos",
}


def _contexto(request: Request, usuario: Usuario, **extra: object) -> dict[str, object]:
    contexto: dict[str, object] = {
        "usuario": usuario,
        "csrf_token": obter_token_csrf(request),
        "csrf_field": CSRF_FORM_FIELD,
    }
    contexto.update(extra)
    return contexto


def _familia(db: Session, usuario: Usuario):
    try:
        return familia_service.obter_familia_do_usuario(db, usuario=usuario)
    except familia_service.FamiliaNaoEncontrada:
        raise HTTPException(status_code=404, detail="Recurso não encontrado.") from None


@router.get("/painel", response_class=HTMLResponse, summary="Painel do responsável")
def painel(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    usuario: UsuarioLogado,
) -> HTMLResponse:
    if usuario.papel is Papel.ADMIN:
        return RedirectResponse("/admin", status_code=status.HTTP_303_SEE_OTHER)
    familia = _familia(db, usuario)
    criancas = familia_service.listar_criancas(db, usuario=usuario, familia_id=familia.id)
    requerimentos = elegibilidade_service.listar_requerimentos(
        db, usuario=usuario, familia_id=familia.id
    )
    beneficios = list(
        db.scalars(select(Beneficio).where(Beneficio.ativo.is_(True)).order_by(Beneficio.codigo)).all()
    )
    matriz: dict[uuid.UUID, dict[str, object]] = {c.id: {} for c in criancas}
    for requerimento in requerimentos:
        matriz.setdefault(requerimento.crianca_id, {})[requerimento.beneficio.codigo] = requerimento

    return templates.TemplateResponse(
        request,
        "painel.html",
        _contexto(
            request, usuario,
            familia=familia, criancas=criancas, beneficios=beneficios,
            matriz=matriz, rotulos=_ROTULOS,
        ),
    )


@router.post(
    "/requerimentos",
    summary="Abre ou retoma o requerimento da criança",
    dependencies=[Depends(exigir_csrf)],
)
def abrir_requerimento(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    usuario: UsuarioLogado,
    crianca_id: Annotated[str, Form()],
    beneficio: Annotated[str, Form()],
) -> Response:
    try:
        requerimento = elegibilidade_service.criar_requerimento(
            db, usuario=usuario, crianca_id=crianca_id, codigo_beneficio=beneficio
        )
    except AcessoNegadoError:
        raise HTTPException(status_code=404, detail="Recurso não encontrado.") from None
    except elegibilidade_service.ErroRequerimento as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    return RedirectResponse(
        f"/requerimentos/{requerimento.id}", status_code=status.HTTP_303_SEE_OTHER
    )


@router.get(
    "/requerimentos/{requerimento_id}",
    response_class=HTMLResponse,
    summary="Detalhe do requerimento com checklist",
)
def detalhe(
    request: Request,
    requerimento_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
    usuario: UsuarioLogado,
) -> HTMLResponse:
    try:
        requerimento = elegibilidade_service.obter_requerimento(
            db, usuario=usuario, requerimento_id=requerimento_id
        )
    except AcessoNegadoError:
        raise HTTPException(status_code=404, detail="Recurso não encontrado.") from None

    itens = elegibilidade_service.montar_checklist(db, usuario=usuario, requerimento=requerimento)
    ultima = requerimento.avaliacoes[-1] if requerimento.avaliacoes else None
    return templates.TemplateResponse(
        request,
        "requerimentos/detalhe.html",
        _contexto(
            request, usuario,
            requerimento=requerimento,
            itens=itens,
            itens_ok=sum(1 for item in itens if item.concluido()),
            itens_total=len(itens),
            avaliacao=ultima,
            pode_pdf=elegibilidade_service.checklist_completo(requerimento),
            rotulo_status=_ROTULOS.get(str(requerimento.status), requerimento.status),
            erro=request.query_params.get("erro"),
        ),
    )


@router.post(
    "/requerimentos/{requerimento_id}/avaliar",
    summary="Reavalia a elegibilidade",
    dependencies=[Depends(exigir_csrf)],
)
def avaliar(
    request: Request,
    requerimento_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
    usuario: UsuarioLogado,
) -> Response:
    try:
        requerimento = elegibilidade_service.obter_requerimento(
            db, usuario=usuario, requerimento_id=requerimento_id
        )
        elegibilidade_service.avaliar(db, usuario=usuario, requerimento=requerimento)
    except AcessoNegadoError:
        raise HTTPException(status_code=404, detail="Recurso não encontrado.") from None
    except elegibilidade_service.ErroRequerimento as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    return RedirectResponse(
        f"/requerimentos/{requerimento_id}", status_code=status.HTTP_303_SEE_OTHER
    )


@router.get(
    "/requerimentos/{requerimento_id}/pdf",
    summary="Baixa o checklist e a declaração em PDF",
)
def baixar_pdf(
    request: Request,
    requerimento_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
    usuario: UsuarioLogado,
) -> Response:
    try:
        requerimento = elegibilidade_service.obter_requerimento(
            db, usuario=usuario, requerimento_id=requerimento_id
        )
        elegibilidade_service.montar_checklist(db, usuario=usuario, requerimento=requerimento)
        declaracao = pdf_service.gerar_declaracao(db, usuario=usuario, requerimento=requerimento)
    except AcessoNegadoError:
        raise HTTPException(status_code=404, detail="Recurso não encontrado.") from None
    except elegibilidade_service.ErroRequerimento:
        return RedirectResponse(
            f"/requerimentos/{requerimento_id}?erro=pdf",
            status_code=status.HTTP_303_SEE_OTHER,
        )
    conteudo = pdf_service.ler_pdf(declaracao)
    return Response(
        content=conteudo,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="declaracao.pdf"'},
    )


@router.get("/historico", response_class=HTMLResponse, summary="Histórico de pedidos")
def historico(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    usuario: UsuarioLogado,
) -> HTMLResponse:
    familia = _familia(db, usuario)
    requerimentos = elegibilidade_service.listar_requerimentos(
        db, usuario=usuario, familia_id=familia.id
    )
    ids = [requerimento.id for requerimento in requerimentos]
    eventos: list[EventoRequerimento] = []
    if ids:
        eventos = list(
            db.scalars(
                select(EventoRequerimento)
                .where(EventoRequerimento.requerimento_id.in_(ids))
                .order_by(EventoRequerimento.ocorrido_em.desc())
            ).all()
        )
    return templates.TemplateResponse(
        request,
        "historico.html",
        _contexto(
            request, usuario,
            familia=familia,
            requerimentos=requerimentos,
            eventos=eventos,
            por_id={r.id: r for r in requerimentos},
            rotulos_evento=_ROTULOS_EVENTO,
            rotulos=_ROTULOS,
        ),
    )
