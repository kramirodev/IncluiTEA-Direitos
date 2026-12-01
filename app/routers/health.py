"""Rotas de infraestrutura: saúde da aplicação.

Sem regra de negócio: o router só serializa a resposta (ADR-001, D3).
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.services.health import verificar_banco

router = APIRouter(tags=["infra"])


@router.get(
    "/health",
    summary="Verificação de saúde",
    description="Confirma que o processo responde e que o banco aceita consultas.",
    responses={
        200: {"description": "Aplicação e banco operacionais."},
        503: {"description": "Aplicação responde, mas o banco não está disponível."},
    },
)
def health(db: Annotated[Session, Depends(get_db)]) -> JSONResponse:
    if verificar_banco(db):
        return JSONResponse({"status": "ok", "db": "ok"})
    return JSONResponse({"status": "degraded", "db": "error"}, status_code=503)
