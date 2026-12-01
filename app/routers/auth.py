"""Rotas de autenticação e consentimento (RF01, RF02, RF04, RN07).

O router só valida entrada, chama ``app.services.auth`` e devolve resposta.
Nenhuma regra de negócio é decidida aqui.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import (
    CSRF_FORM_FIELD,
    encerrar_sessao,
    exigir_csrf,
    iniciar_sessao,
    obter_token_csrf,
    obter_usuario_atual,
)
from app.core.templates import templates
from app.models import Usuario
from app.services import auth

router = APIRouter(tags=["auth"])

_DESTINO_PADRAO = "/"


def usuario_logado_opcional(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
) -> Usuario | None:
    """Usuário da sessão validado contra o banco; ``None`` se ausente ou revogado."""
    dados = obter_usuario_atual(request)
    if dados is None:
        return None
    return auth.carregar_usuario_da_sessao(
        db, usuario_id=dados.id, versao_do_cookie=dados.session_version
    )


def exigir_usuario_logado(
    usuario: Annotated[Usuario | None, Depends(usuario_logado_opcional)],
) -> Usuario:
    """Dependência de rota protegida (401 quando a sessão morreu)."""
    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Entre na sua conta para continuar.",
        )
    return usuario


UsuarioLogado = Annotated[Usuario, Depends(exigir_usuario_logado)]
UsuarioOpcional = Annotated[Usuario | None, Depends(usuario_logado_opcional)]
ExigirCsrf = Annotated[None, Depends(exigir_csrf)]


def _contexto(request: Request, **extra: object) -> dict[str, object]:
    contexto: dict[str, object] = {
        "csrf_token": obter_token_csrf(request),
        "csrf_field": CSRF_FORM_FIELD,
        "versao_termo": auth.VERSAO_TERMO_ATUAL,
    }
    contexto.update(extra)
    return contexto


@router.get("/termo", response_class=HTMLResponse, summary="Termo de consentimento")
def termo(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "auth/termo.html",
        _contexto(request),
    )


@router.get("/cadastro", response_class=HTMLResponse, summary="Formulário de cadastro")
def form_cadastro(request: Request, usuario: UsuarioOpcional) -> HTMLResponse:
    if usuario is not None:
        return RedirectResponse(_DESTINO_PADRAO, status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(
        request,
        "auth/cadastro.html",
        _contexto(request, erro=None, email="", municipio=""),
    )


@router.post(
    "/cadastro",
    response_class=HTMLResponse,
    summary="Cria conta de cuidador",
    dependencies=[Depends(exigir_csrf)],
)
def cadastrar(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    email: Annotated[str, Form()] = "",
    senha: Annotated[str, Form()] = "",
    municipio: Annotated[str, Form()] = "",
    aceite: Annotated[str | None, Form()] = None,
) -> HTMLResponse:
    aceitou = aceite is not None and aceite.lower() in {"1", "on", "true", "sim"}
    try:
        resultado = auth.cadastrar(
            db,
            email=email,
            senha=senha,
            municipio=municipio,
            aceitou_termo=aceitou,
        )
    except auth.ErroDeValidacao as exc:
        return templates.TemplateResponse(
            request,
            "auth/cadastro.html",
            _contexto(
                request,
                erro=str(exc),
                email=email,
                municipio=municipio,
            ),
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    iniciar_sessao(
        request,
        usuario_id=resultado.usuario.id,
        papel=resultado.usuario.papel.value,
        session_version=resultado.usuario.sessao_versao,
    )
    return RedirectResponse(_DESTINO_PADRAO, status_code=status.HTTP_303_SEE_OTHER)


@router.get("/entrar", response_class=HTMLResponse, summary="Formulário de entrada")
def form_entrar(request: Request, usuario: UsuarioOpcional) -> HTMLResponse:
    if usuario is not None:
        return RedirectResponse(_DESTINO_PADRAO, status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(
        request,
        "auth/entrar.html",
        _contexto(request, erro=None, email=""),
    )


@router.post(
    "/entrar",
    response_class=HTMLResponse,
    summary="Autentica o cuidador",
    dependencies=[Depends(exigir_csrf)],
)
def entrar(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    email: Annotated[str, Form()] = "",
    senha: Annotated[str, Form()] = "",
) -> HTMLResponse:
    usuario = auth.autenticar(db, email=email, senha=senha)
    if usuario is None:
        return templates.TemplateResponse(
            request,
            "auth/entrar.html",
            _contexto(
                request,
                erro="E-mail ou senha incorretos.",
                email=email,
            ),
            status_code=status.HTTP_401_UNAUTHORIZED,
        )
    iniciar_sessao(
        request,
        usuario_id=usuario.id,
        papel=usuario.papel.value,
        session_version=usuario.sessao_versao,
    )
    return RedirectResponse(_DESTINO_PADRAO, status_code=status.HTTP_303_SEE_OTHER)


@router.post(
    "/sair",
    summary="Encerra a sessão em todos os dispositivos",
    dependencies=[Depends(exigir_csrf)],
)
def sair(request: Request, db: Annotated[Session, Depends(get_db)]) -> RedirectResponse:
    usuario = usuario_logado_opcional(request, db)
    if usuario is not None:
        auth.logout_global(db, usuario)
    encerrar_sessao(request)
    return RedirectResponse("/entrar", status_code=status.HTTP_303_SEE_OTHER)
