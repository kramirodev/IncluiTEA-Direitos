"""Rotas server-rendered de família e criança (RF05; RN09, RN16, RN18, RN19).

O router só recebe o formulário, chama ``app.services.familia`` e devolve a
resposta. Nenhuma regra de negócio é decidida aqui. Toda rota é protegida por
sessão e por verificação de vínculo dentro do serviço.
"""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import CSRF_FORM_FIELD, exigir_csrf, obter_token_csrf
from app.core.templates import templates
from app.models import Crianca, Familia, Usuario
from app.routers.auth import UsuarioLogado
from app.services import familia as familia_service
from app.services.auth import AcessoNegadoError, ErroDeValidacao

router = APIRouter(tags=["familia"])

_DESTINO_FAMILIA = "/familia"
_ERRO_RECURSO = "Recurso não encontrado."


def _nao_encontrado() -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=_ERRO_RECURSO)


def _contexto(request: Request, usuario: Usuario, **extra: object) -> dict[str, object]:
    contexto: dict[str, object] = {
        "usuario": usuario,
        "csrf_token": obter_token_csrf(request),
        "csrf_field": CSRF_FORM_FIELD,
    }
    contexto.update(extra)
    return contexto


def _valores_familia(familia: Familia) -> dict[str, str]:
    return {
        "municipio": familia.municipio or "",
        "renda_mensal": "" if familia.renda_mensal is None else str(familia.renda_mensal),
        "num_membros": "" if familia.num_membros is None else str(familia.num_membros),
    }


def _valores_crianca(crianca: Crianca | None) -> dict[str, str]:
    if crianca is None:
        return {"iniciais": "", "data_nascimento": "", "cid": ""}
    return {
        "iniciais": crianca.iniciais,
        "data_nascimento": crianca.data_nascimento.isoformat(),
        "cid": crianca.cid_criptografado or "",
    }


def _render_familia(
    request: Request,
    db: Session,
    usuario: Usuario,
    familia: Familia,
    *,
    erro: str | None = None,
    valores: dict[str, str] | None = None,
    status_code: int = status.HTTP_200_OK,
) -> HTMLResponse:
    criancas = familia_service.listar_criancas(
        db, usuario=usuario, familia_id=familia.id
    )
    return templates.TemplateResponse(
        request,
        "familia/editar.html",
        _contexto(
            request,
            usuario,
            familia=familia,
            criancas=criancas,
            erro=erro,
            valores=valores or _valores_familia(familia),
        ),
        status_code=status_code,
    )


def _render_form_crianca(
    request: Request,
    usuario: Usuario,
    *,
    titulo: str,
    acao: str,
    crianca: Crianca | None = None,
    erro: str | None = None,
    valores: dict[str, str] | None = None,
    status_code: int = status.HTTP_200_OK,
) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "criancas/formulario.html",
        _contexto(
            request,
            usuario,
            titulo=titulo,
            acao=acao,
            crianca=crianca,
            erro=erro,
            valores=valores or _valores_crianca(crianca),
        ),
        status_code=status_code,
    )


@router.get("/familia", response_class=HTMLResponse, summary="Dados da família")
def ver_familia(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    usuario: UsuarioLogado,
) -> HTMLResponse:
    try:
        familia = familia_service.obter_familia_do_usuario(db, usuario=usuario)
    except familia_service.FamiliaNaoEncontrada:
        raise _nao_encontrado() from None
    return _render_familia(request, db, usuario, familia)


@router.get(
    "/familia/{familia_id}",
    response_class=HTMLResponse,
    summary="Dados de uma família com vínculo",
)
def ver_familia_por_id(
    request: Request,
    familia_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
    usuario: UsuarioLogado,
) -> HTMLResponse:
    try:
        familia = familia_service.obter_familia(
            db, usuario=usuario, familia_id=familia_id
        )
    except AcessoNegadoError:
        raise _nao_encontrado() from None
    return _render_familia(request, db, usuario, familia)


@router.post(
    "/familia",
    response_class=HTMLResponse,
    summary="Atualiza a própria família",
    dependencies=[Depends(exigir_csrf)],
)
def atualizar_familia(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    usuario: UsuarioLogado,
    municipio: Annotated[str, Form()] = "",
    renda_mensal: Annotated[str, Form()] = "",
    num_membros: Annotated[str, Form()] = "",
) -> HTMLResponse:
    try:
        familia = familia_service.atualizar_familia_do_usuario(
            db,
            usuario=usuario,
            municipio=municipio,
            renda_mensal=renda_mensal,
            num_membros=num_membros,
        )
    except familia_service.FamiliaNaoEncontrada:
        raise _nao_encontrado() from None
    except AcessoNegadoError:
        raise _nao_encontrado() from None
    except ErroDeValidacao as exc:
        familia = familia_service.obter_familia_do_usuario(db, usuario=usuario)
        return _render_familia(
            request,
            db,
            usuario,
            familia,
            erro=str(exc),
            valores={
                "municipio": municipio,
                "renda_mensal": renda_mensal,
                "num_membros": num_membros,
            },
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    return RedirectResponse(
        f"{_DESTINO_FAMILIA}/{familia.id}",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get(
    "/criancas/nova",
    response_class=HTMLResponse,
    summary="Formulário de nova criança",
)
def form_nova_crianca(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    usuario: UsuarioLogado,
) -> HTMLResponse:
    try:
        familia_service.obter_familia_do_usuario(db, usuario=usuario)
    except familia_service.FamiliaNaoEncontrada:
        raise _nao_encontrado() from None
    return _render_form_crianca(
        request,
        usuario,
        titulo="Cadastrar criança",
        acao="/criancas/nova",
    )


@router.post(
    "/criancas/nova",
    response_class=HTMLResponse,
    summary="Cadastra criança na própria família",
    dependencies=[Depends(exigir_csrf)],
)
def criar_crianca(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    usuario: UsuarioLogado,
    iniciais: Annotated[str, Form()] = "",
    data_nascimento: Annotated[str, Form()] = "",
    cid: Annotated[str, Form()] = "",
) -> HTMLResponse:
    try:
        familia = familia_service.obter_familia_do_usuario(db, usuario=usuario)
        familia_service.criar_crianca(
            db,
            usuario=usuario,
            familia_id=familia.id,
            iniciais=iniciais,
            data_nascimento=data_nascimento,
            cid=cid,
        )
    except familia_service.FamiliaNaoEncontrada:
        raise _nao_encontrado() from None
    except AcessoNegadoError:
        raise _nao_encontrado() from None
    except ErroDeValidacao as exc:
        return _render_form_crianca(
            request,
            usuario,
            titulo="Cadastrar criança",
            acao="/criancas/nova",
            erro=str(exc),
            valores={
                "iniciais": iniciais,
                "data_nascimento": data_nascimento,
                "cid": cid,
            },
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    return RedirectResponse(_DESTINO_FAMILIA, status_code=status.HTTP_303_SEE_OTHER)


@router.get(
    "/criancas/{crianca_id}/editar",
    response_class=HTMLResponse,
    summary="Formulário de edição da criança",
)
def form_editar_crianca(
    request: Request,
    crianca_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
    usuario: UsuarioLogado,
) -> HTMLResponse:
    try:
        crianca = familia_service.obter_crianca(
            db, usuario=usuario, crianca_id=crianca_id
        )
    except AcessoNegadoError:
        raise _nao_encontrado() from None
    return _render_form_crianca(
        request,
        usuario,
        titulo="Editar criança",
        acao=f"/criancas/{crianca.id}/editar",
        crianca=crianca,
    )


@router.post(
    "/criancas/{crianca_id}/editar",
    response_class=HTMLResponse,
    summary="Edita a criança da própria família",
    dependencies=[Depends(exigir_csrf)],
)
def editar_crianca(
    request: Request,
    crianca_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
    usuario: UsuarioLogado,
    iniciais: Annotated[str, Form()] = "",
    data_nascimento: Annotated[str, Form()] = "",
    cid: Annotated[str, Form()] = "",
) -> HTMLResponse:
    try:
        familia_service.editar_crianca(
            db,
            usuario=usuario,
            crianca_id=crianca_id,
            iniciais=iniciais,
            data_nascimento=data_nascimento,
            cid=cid,
        )
    except AcessoNegadoError:
        raise _nao_encontrado() from None
    except ErroDeValidacao as exc:
        crianca = familia_service.obter_crianca(
            db, usuario=usuario, crianca_id=crianca_id
        )
        return _render_form_crianca(
            request,
            usuario,
            titulo="Editar criança",
            acao=f"/criancas/{crianca_id}/editar",
            crianca=crianca,
            erro=str(exc),
            valores={
                "iniciais": iniciais,
                "data_nascimento": data_nascimento,
                "cid": cid,
            },
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    return RedirectResponse(_DESTINO_FAMILIA, status_code=status.HTTP_303_SEE_OTHER)
