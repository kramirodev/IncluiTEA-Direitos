"""Modelos versionados de documento (ADR-003 D15; RF17).

Os modelos são entidade de cadastro do administrador — sem PII e sem vínculo
com família (RN17). Cada versão é um registro; não se edita versão publicada.
"""

from __future__ import annotations

import uuid
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Integer, String, Text, UniqueConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.base import novo_uuid


class ModeloDocumento(Base):
    """Modelo de PDF/texto orientativo, versionado e com vigência."""

    __tablename__ = "modelos_documento"
    __table_args__ = (UniqueConstraint("tipo", "versao", name="ux_modelos_documento_tipo_versao"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=novo_uuid)
    tipo: Mapped[str] = mapped_column(String(40), nullable=False)
    versao: Mapped[int] = mapped_column(Integer, nullable=False)
    conteudo: Mapped[str] = mapped_column(Text, nullable=False)
    vigencia_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    vigencia_fim: Mapped[date | None] = mapped_column(Date, nullable=True)
    ativo: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=text("true")
    )
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    declaracoes: Mapped[list[Declaracao]] = relationship(  # noqa: F821
        "Declaracao", back_populates="modelo"
    )

    def vigente_em(self, referencia: date) -> bool:
        if not self.ativo:
            return False
        if self.vigencia_inicio > referencia:
            return False
        return self.vigencia_fim is None or self.vigencia_fim >= referencia
