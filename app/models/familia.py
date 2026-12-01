"""Família, criança e consentimento (classes.md §3.1 e §3.2; ADR-003 D14)."""

from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.crypto import TextoCriptografado
from app.core.db import Base
from app.models.base import agora, novo_uuid
from app.models.enums import StatusConsentimento, coluna_enum


class Familia(Base):
    """Núcleo familiar — unidade de autorização por recurso (RN09, RN16)."""

    __tablename__ = "familias"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=novo_uuid)
    usuario_responsavel_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("usuarios.id"), nullable=False
    )
    municipio: Mapped[str] = mapped_column(String(120), nullable=False)
    renda_mensal: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    num_membros: Mapped[int | None] = mapped_column(Integer, nullable=True)
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    usuario_responsavel: Mapped[Usuario] = relationship(  # noqa: F821
        "Usuario", back_populates="familias"
    )
    criancas: Mapped[list[Crianca]] = relationship("Crianca", back_populates="familia")
    documentos: Mapped[list[Documento]] = relationship(  # noqa: F821
        "Documento", back_populates="familia"
    )
    consentimentos: Mapped[list[Consentimento]] = relationship(
        "Consentimento", back_populates="familia"
    )
    requerimentos: Mapped[list[Requerimento]] = relationship(  # noqa: F821
        "Requerimento", back_populates="familia"
    )

    def renda_per_capita(self) -> Decimal | None:
        """Renda mensal dividida pelo número de membros (RN02); ``None`` se incompleto."""
        if self.renda_mensal is None or not self.num_membros:
            return None
        return (self.renda_mensal / Decimal(self.num_membros)).quantize(Decimal("0.01"))

    def possui_municipio(self) -> bool:
        """RN19: município é obrigatório para orientação local."""
        return bool(self.municipio and self.municipio.strip())


class Crianca(Base):
    """Dados mínimos da criança (RN18, D10): iniciais, nascimento e CID opcional."""

    __tablename__ = "criancas"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=novo_uuid)
    familia_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("familias.id"), nullable=False)
    iniciais: Mapped[str] = mapped_column(String(20), nullable=False)
    data_nascimento: Mapped[date] = mapped_column(Date, nullable=False)
    #: Texto claro no ORM, token Fernet no banco (RNF04).
    cid_criptografado: Mapped[str | None] = mapped_column(TextoCriptografado, nullable=True)
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    atualizado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=agora,
    )

    familia: Mapped[Familia] = relationship("Familia", back_populates="criancas")
    documentos: Mapped[list[Documento]] = relationship(  # noqa: F821
        "Documento", back_populates="crianca"
    )
    consentimentos: Mapped[list[Consentimento]] = relationship(
        "Consentimento", back_populates="crianca"
    )
    requerimentos: Mapped[list[Requerimento]] = relationship(  # noqa: F821
        "Requerimento", back_populates="crianca"
    )

    def idade_em(self, referencia: date) -> int:
        """Idade completa em anos na data de referência."""
        return (
            referencia.year
            - self.data_nascimento.year
            - (
                (referencia.month, referencia.day)
                < (self.data_nascimento.month, self.data_nascimento.day)
            )
        )


class Consentimento(Base):
    """Aceite/revogação do termo pelo responsável legal (RN07, D14).

    O consentimento é da família; ``crianca_id`` é opcional para consentimentos
    específicos. A revogação mantém o histórico.
    """

    __tablename__ = "consentimentos"
    __table_args__ = (Index("ix_consentimentos_usuario", "usuario_id", "aceito_em"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=novo_uuid)
    usuario_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("usuarios.id"), nullable=False)
    familia_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("familias.id"), nullable=False)
    crianca_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("criancas.id"), nullable=True)
    versao_termo: Mapped[str] = mapped_column(String(30), nullable=False)
    aceito_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=agora, server_default=func.now()
    )
    revogado_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[StatusConsentimento] = mapped_column(
        coluna_enum(StatusConsentimento, name="status_consentimento"),
        nullable=False,
        default=StatusConsentimento.ACEITO,
        server_default=StatusConsentimento.ACEITO.value,
    )

    usuario: Mapped[Usuario] = relationship(  # noqa: F821
        "Usuario", back_populates="consentimentos"
    )
    familia: Mapped[Familia] = relationship("Familia", back_populates="consentimentos")
    crianca: Mapped[Crianca | None] = relationship("Crianca", back_populates="consentimentos")

    def registrar_aceite(self, quando: datetime | None = None) -> None:
        self.aceito_em = quando or agora()
        self.revogado_em = None
        self.status = StatusConsentimento.ACEITO

    def revogar(self, quando: datetime | None = None) -> None:
        self.revogado_em = quando or agora()
        self.status = StatusConsentimento.REVOGADO
