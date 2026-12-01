"""Usuário: raiz de autenticação e autorização (classes.md §3.1)."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.base import novo_uuid
from app.models.enums import Papel, coluna_enum

if TYPE_CHECKING:
    from app.models.auditoria import Auditoria
    from app.models.familia import Consentimento, Familia
    from app.models.requerimento import (
        AvaliacaoElegibilidade,
        Declaracao,
        EventoRequerimento,
    )


class Usuario(Base):
    """Conta de acesso. O hash é Argon2id (RNF01); a senha em claro nunca existe aqui."""

    __tablename__ = "usuarios"
    __table_args__ = (UniqueConstraint("email", name="ux_usuarios_email"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=novo_uuid)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    senha_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    papel: Mapped[Papel] = mapped_column(
        coluna_enum(Papel, name="papel"),
        nullable=False,
        default=Papel.CUIDADOR,
        server_default=Papel.CUIDADOR.value,
    )
    sessao_versao: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    familias: Mapped[list[Familia]] = relationship("Familia", back_populates="usuario_responsavel")
    consentimentos: Mapped[list[Consentimento]] = relationship(
        "Consentimento", back_populates="usuario"
    )
    avaliacoes: Mapped[list[AvaliacaoElegibilidade]] = relationship(
        "AvaliacaoElegibilidade", back_populates="usuario"
    )
    declaracoes: Mapped[list[Declaracao]] = relationship("Declaracao", back_populates="gerado_por")
    eventos: Mapped[list[EventoRequerimento]] = relationship(
        "EventoRequerimento", back_populates="usuario"
    )
    auditorias: Mapped[list[Auditoria]] = relationship("Auditoria", back_populates="ator")

    def incrementar_sessao_versao(self) -> int:
        """Logout global (RF02): invalida todo cookie emitido antes."""

        self.sessao_versao += 1
        return self.sessao_versao
