"""Verificação de saúde da aplicação (RNF09)."""

from __future__ import annotations

import logging

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


def verificar_banco(db: Session) -> bool:
    """Executa um round-trip trivial no banco.

    Devolve ``False`` em qualquer falha de conexão/SQL. O log não recebe
    mensagem de exceção bruta nem dados do usuário (RNF12).
    """
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        logger.warning("Verificação de saúde do banco falhou.")
        return False
    return True
