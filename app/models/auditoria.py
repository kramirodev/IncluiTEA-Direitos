"""Auditoria: única classe persistente da infraestrutura (RN08, RN09, RN17, RNF12).

Nunca recebe PII: identificadores, ação, recurso e detalhe operacional.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.base import agora, novo_uuid


class Auditoria(Base):
    """Registro de ação relevante, com origem pseudonimizada por hash."""

    __tablename__ = "auditoria"
    __table_args__ = (Index("ix_auditoria_ocorrido", "ocorrido_em"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=novo_uuid)
    acao: Mapped[str] = mapped_column(String(60), nullable=False)
    recurso: Mapped[str] = mapped_column(String(40), nullable=False)
    recurso_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    ator_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("usuarios.id"), nullable=True)
    origem_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    detalhe: Mapped[str | None] = mapped_column(Text, nullable=True)
    ocorrido_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=agora,
        server_default=func.now(),
    )

    ator: Mapped[Usuario | None] = relationship(  # noqa: F821
        "Usuario", back_populates="auditorias"
    )
