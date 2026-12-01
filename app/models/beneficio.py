"""Direitos: benefício, versão da regra, critérios e parâmetros (classes.md §3.4)."""

from __future__ import annotations

import uuid
from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.base import novo_uuid
from app.models.enums import StatusVersao, coluna_enum


class Beneficio(Base):
    """Direito requerível. ``orgao`` é a única fonte do destino no checklist (RN19)."""

    __tablename__ = "beneficios"
    __table_args__ = (UniqueConstraint("codigo", name="ux_beneficios_codigo"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=novo_uuid)
    codigo: Mapped[str] = mapped_column(String(30), nullable=False)
    nome: Mapped[str] = mapped_column(String(120), nullable=False)
    orgao: Mapped[str] = mapped_column(String(120), nullable=False)
    ponto_atencao: Mapped[str | None] = mapped_column(Text, nullable=True)
    descricao: Mapped[str | None] = mapped_column(Text, nullable=True)
    ativo: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=text("true")
    )
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    versoes: Mapped[list[VersaoRegra]] = relationship("VersaoRegra", back_populates="beneficio")
    requerimentos: Mapped[list[Requerimento]] = relationship(  # noqa: F821
        "Requerimento", back_populates="beneficio"
    )

    def versao_vigente(self, referencia: date | None = None) -> VersaoRegra | None:
        """Versão com status VIGENTE cuja janela cobre a data (RN13)."""
        referencia = referencia or date.today()
        for versao in self.versoes:
            if versao.vigente_em(referencia):
                return versao
        return None


class VersaoRegra(Base):
    """Cabeçalho versionado do benefício (RN06, RN13). Uma VIGENTE por benefício."""

    __tablename__ = "versoes_regra"
    __table_args__ = (
        UniqueConstraint("beneficio_id", "numero", name="ux_versoes_regra_beneficio_numero"),
        Index(
            "ux_versoes_regra_vigente",
            "beneficio_id",
            unique=True,
            postgresql_where=text("status = 'VIGENTE'"),
            sqlite_where=text("status = 'VIGENTE'"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=novo_uuid)
    beneficio_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("beneficios.id"), nullable=False)
    numero: Mapped[int] = mapped_column(Integer, nullable=False)
    vigencia_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    vigencia_fim: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[StatusVersao] = mapped_column(
        coluna_enum(StatusVersao, name="status_versao"),
        nullable=False,
        default=StatusVersao.RASCUNHO,
        server_default=StatusVersao.RASCUNHO.value,
    )
    fonte_legal: Mapped[str | None] = mapped_column(Text, nullable=True)
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    beneficio: Mapped[Beneficio] = relationship("Beneficio", back_populates="versoes")
    criterios: Mapped[list[CriterioElegibilidade]] = relationship(
        "CriterioElegibilidade", back_populates="versao_regra"
    )
    parametros: Mapped[list[Parametro]] = relationship("Parametro", back_populates="versao_regra")
    requerimentos: Mapped[list[Requerimento]] = relationship(  # noqa: F821
        "Requerimento", back_populates="versao_regra"
    )
    avaliacoes: Mapped[list[AvaliacaoElegibilidade]] = relationship(  # noqa: F821
        "AvaliacaoElegibilidade", back_populates="versao_regra"
    )
    declaracoes: Mapped[list[Declaracao]] = relationship(  # noqa: F821
        "Declaracao", back_populates="versao_regra"
    )

    def vigente_em(self, referencia: date) -> bool:
        if self.status != StatusVersao.VIGENTE:
            return False
        if self.vigencia_inicio > referencia:
            return False
        return self.vigencia_fim is None or self.vigencia_fim >= referencia


class CriterioElegibilidade(Base):
    """Critério como dado (RN02, RN03, RN13, RN14). Nunca um ``if`` com nome de benefício."""

    __tablename__ = "criterios_elegibilidade"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=novo_uuid)
    versao_regra_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("versoes_regra.id"), nullable=False
    )
    campo: Mapped[str] = mapped_column(String(60), nullable=False)
    operador: Mapped[str] = mapped_column(String(20), nullable=False)
    valor: Mapped[str | None] = mapped_column(Text, nullable=True)
    parametro_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("parametros.id"), nullable=True
    )
    obrigatorio: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=text("true")
    )
    motivo: Mapped[str] = mapped_column(Text, nullable=False)
    ordem: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    versao_regra: Mapped[VersaoRegra] = relationship("VersaoRegra", back_populates="criterios")
    parametro: Mapped[Parametro | None] = relationship("Parametro", back_populates="criterios")
    resultados: Mapped[list[ResultadoCriterio]] = relationship(  # noqa: F821
        "ResultadoCriterio", back_populates="criterio"
    )


class Parametro(Base):
    """Limite, prazo ou valor nomeado da versão (RN02, RN03, RN10)."""

    __tablename__ = "parametros"
    __table_args__ = (
        UniqueConstraint("versao_regra_id", "chave", name="ux_parametros_versao_chave"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=novo_uuid)
    versao_regra_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("versoes_regra.id"), nullable=False
    )
    chave: Mapped[str] = mapped_column(String(60), nullable=False)
    valor: Mapped[str] = mapped_column(Text, nullable=False)
    tipo: Mapped[str] = mapped_column(String(20), nullable=False)
    descricao: Mapped[str | None] = mapped_column(Text, nullable=True)

    versao_regra: Mapped[VersaoRegra] = relationship("VersaoRegra", back_populates="parametros")
    criterios: Mapped[list[CriterioElegibilidade]] = relationship(
        "CriterioElegibilidade", back_populates="parametro"
    )
