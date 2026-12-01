"""Área administrativa (RF16, RF17; RN17: sem acesso a dados de famílias)."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import CSRF_FORM_FIELD, obter_token_csrf
from app.core.templates import templates
from app.models import Beneficio, Papel
from app.routers.auth import UsuarioLogado

router = APIRouter(tags=["admin"])


@router.get("/admin", response_class=HTMLResponse, summary="Área administrativa")
def admin(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    usuario: UsuarioLogado,
) -> HTMLResponse:
    if usuario.papel is not Papel.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Área restrita.")
    beneficios = list(
        db.scalars(select(Beneficio).order_by(Beneficio.codigo)).all()
    )
    return templates.TemplateResponse(
        request,
        "admin/index.html",
        {
            "usuario": usuario,
            "csrf_token": obter_token_csrf(request),
            "csrf_field": CSRF_FORM_FIELD,
            "beneficios": beneficios,
        },
    )
