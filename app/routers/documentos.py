"""Rotas server-rendered de documentos (RF07; RN09, RN11, RN15).

O router lê o upload limitado ao tamanho configurado, entrega os bytes ao
serviço e devolve a lista. Validação de tipo real, tamanho, nome aleatório e
gravação privada são responsabilidade de ``app.services.documentos``.
"""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.db import get_db
from app.core.security import CSRF_FORM_FIELD, exigir_csrf, obter_token_csrf
from app.core.templates import templates
from app.models import Usuario
from app.routers.auth import UsuarioLogado
from app.services import documentos as documentos_service
from app.services import familia as familia_service
from app.services.auth import AcessoNegadoError

router = APIRouter(tags=["documentos"])

_DESTINO_DOCUMENTOS = "/documentos"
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


def _valores_formulario(
    *,
    tipo: str = "",
    crianca_id: str = "",
    orgao_emissor: str = "",
    emitido_em: str = "",
    validade: str = "",
) -> dict[str, str]:
    return {
        "tipo": tipo,
        "crianca_id": crianca_id,
        "orgao_emissor": orgao_emissor,
        "emitido_em": emitido_em,
        "validade": validade,
    }


def _render_lista(
    request: Request,
    db: Session,
    usuario: Usuario,
    *,
    erro: str | None = None,
    valores: dict[str, str] | None = None,
    status_code: int = status.HTTP_200_OK,
) -> HTMLResponse:
    try:
        familia = familia_service.obter_familia_do_usuario(db, usuario=usuario)
    except familia_service.FamiliaNaoEncontrada:
        raise _nao_encontrado() from None
    documentos = documentos_service.listar_documentos(
        db, usuario=usuario, familia_id=familia.id
    )
    criancas = familia_service.listar_criancas(
        db, usuario=usuario, familia_id=familia.id
    )
    return templates.TemplateResponse(
        request,
        "documentos/lista.html",
        _contexto(
            request,
            usuario,
            familia=familia,
            documentos=documentos,
            criancas=criancas,
            tipos=documentos_service.TIPOS_DOCUMENTO_ORDENADOS,
            rotulos_tipo=documentos_service.ROTULOS_TIPO,
            rotulos_status=documentos_service.ROTULOS_STATUS,
            max_upload_mb=settings.max_upload_mb,
            erro=erro,
            valores=valores or _valores_formulario(),
        ),
        status_code=status_code,
    )


@router.get("/documentos", response_class=HTMLResponse, summary="Lista de documentos")
def listar_documentos(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    usuario: UsuarioLogado,
) -> HTMLResponse:
    return _render_lista(request, db, usuario)


@router.post(
    "/documentos",
    response_class=HTMLResponse,
    summary="Anexa um documento à própria família",
    dependencies=[Depends(exigir_csrf)],
)
async def anexar_documento(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    usuario: UsuarioLogado,
    tipo: Annotated[str, Form()] = "",
    crianca_id: Annotated[str, Form()] = "",
    orgao_emissor: Annotated[str, Form()] = "",
    emitido_em: Annotated[str, Form()] = "",
    validade: Annotated[str, Form()] = "",
    arquivo: Annotated[UploadFile | None, File()] = None,
) -> HTMLResponse:
    valores = _valores_formulario(
        tipo=tipo,
        crianca_id=crianca_id,
        orgao_emissor=orgao_emissor,
        emitido_em=emitido_em,
        validade=validade,
    )
    try:
        familia = familia_service.obter_familia_do_usuario(db, usuario=usuario)
        # Lê no máximo um byte além do limite: o serviço decide a mensagem específica.
        conteudo = b""
        if arquivo is not None and arquivo.filename:
            conteudo = await arquivo.read(settings.max_upload_bytes + 1)
        documentos_service.registrar_documento(
            db,
            usuario=usuario,
            familia_id=familia.id,
            tipo=tipo,
            conteudo=conteudo,
            nome_original=arquivo.filename if arquivo is not None else None,
            crianca_id=crianca_id,
            orgao_emissor=orgao_emissor,
            emitido_em=emitido_em,
            validade=validade,
        )
    except familia_service.FamiliaNaoEncontrada:
        raise _nao_encontrado() from None
    except AcessoNegadoError:
        raise _nao_encontrado() from None
    except documentos_service.ErroDocumento as exc:
        return _render_lista(
            request,
            db,
            usuario,
            erro=str(exc),
            valores=valores,
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    return RedirectResponse(_DESTINO_DOCUMENTOS, status_code=status.HTTP_303_SEE_OTHER)


@router.post(
    "/documentos/{documento_id}/remover",
    summary="Remove um documento da própria família",
    dependencies=[Depends(exigir_csrf)],
)
def remover_documento(
    request: Request,
    documento_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db)],
    usuario: UsuarioLogado,
) -> Response:
    try:
        documentos_service.remover_documento(
            db, usuario=usuario, documento_id=documento_id
        )
    except AcessoNegadoError:
        raise _nao_encontrado() from None
    except documentos_service.ErroDocumento as exc:
        return _render_lista(
            request,
            db,
            usuario,
            erro=str(exc),
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    return RedirectResponse(_DESTINO_DOCUMENTOS, status_code=status.HTTP_303_SEE_OTHER)
