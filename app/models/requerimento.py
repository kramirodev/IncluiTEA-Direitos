"""Execução do requerimento (classes.md §3.5; RN01, RN05, RN06, RN10, RN14)."""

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
from app.models.base import agora, novo_uuid
from app.models.enums import (
    STATUS_REQUERIMENTO_ATIVO,
    StatusAvaliacao,
    StatusItem,
    StatusRequerimento,
    TipoEvento,
    coluna_enum,
)

_STATUS_ATIVO_SQL = ", ".join(f"'{status}'" for status in STATUS_REQUERIMENTO_ATIVO)


class Requerimento(Base):
    """Liga família, criança, benefício e a versão da regra congelada (RN06)."""

    __tablename__ = "requerimentos"
    __table_args__ = (
        Index(
            "ux_requerimento_ativo",
            "crianca_id",
            "beneficio_id",
            unique=True,
            postgresql_where=text(f"status IN ({_STATUS_ATIVO_SQL})"),
            sqlite_where=text(f"status IN ({_STATUS_ATIVO_SQL})"),
        ),
        Index("ix_requerimentos_crianca", "crianca_id", "status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=novo_uuid)
    familia_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("familias.id"), nullable=False)
    crianca_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("criancas.id"), nullable=False)
    beneficio_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("beneficios.id"), nullable=False)
    versao_regra_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("versoes_regra.id"), nullable=False
    )
    status: Mapped[StatusRequerimento] = mapped_column(
        coluna_enum(StatusRequerimento, name="status_requerimento"),
        nullable=False,
        default=StatusRequerimento.RASCUNHO,
        server_default=StatusRequerimento.RASCUNHO.value,
    )
    criado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    atualizado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=agora,
    )
    concluido_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    deferido_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    indeferido_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    data_limite_recurso: Mapped[date | None] = mapped_column(Date, nullable=True)
    motivo_indeferimento: Mapped[str | None] = mapped_column(Text, nullable=True)

    familia: Mapped[Familia] = relationship(  # noqa: F821
        "Familia", back_populates="requerimentos"
    )
    crianca: Mapped[Crianca] = relationship(  # noqa: F821
        "Crianca", back_populates="requerimentos"
    )
    beneficio: Mapped[Beneficio] = relationship(  # noqa: F821
        "Beneficio", back_populates="requerimentos"
    )
    versao_regra: Mapped[VersaoRegra] = relationship(  # noqa: F821
        "VersaoRegra", back_populates="requerimentos"
    )
    avaliacoes: Mapped[list[AvaliacaoElegibilidade]] = relationship(
        "AvaliacaoElegibilidade", back_populates="requerimento"
    )
    itens_checklist: Mapped[list[ItemChecklist]] = relationship(
        "ItemChecklist", back_populates="requerimento"
    )
    declaracoes: Mapped[list[Declaracao]] = relationship(
        "Declaracao", back_populates="requerimento"
    )
    eventos: Mapped[list[EventoRequerimento]] = relationship(
        "EventoRequerimento", back_populates="requerimento"
    )

    def editavel(self) -> bool:
        """RN01: só RASCUNHO e PENDENTE permitem edição de conteúdo."""
        return self.status in (
            StatusRequerimento.RASCUNHO,
            StatusRequerimento.PENDENTE,
        )


class AvaliacaoElegibilidade(Base):
    """Avaliação explicável e auditável (RN14), com snapshot da versão (RN06)."""

    __tablename__ = "avaliacoes_elegibilidade"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=novo_uuid)
    requerimento_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("requerimentos.id"), nullable=False
    )
    versao_regra_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("versoes_regra.id"), nullable=False
    )
    usuario_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("usuarios.id"), nullable=False)
    status: Mapped[StatusAvaliacao] = mapped_column(
        coluna_enum(StatusAvaliacao, name="status_avaliacao"),
        nullable=False,
        default=StatusAvaliacao.PENDENTE,
        server_default=StatusAvaliacao.PENDENTE.value,
    )
    avaliado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=agora, server_default=func.now()
    )
    motivo_geral: Mapped[str | None] = mapped_column(Text, nullable=True)

    requerimento: Mapped[Requerimento] = relationship("Requerimento", back_populates="avaliacoes")
    versao_regra: Mapped[VersaoRegra] = relationship(  # noqa: F821
        "VersaoRegra", back_populates="avaliacoes"
    )
    usuario: Mapped[Usuario] = relationship(  # noqa: F821
        "Usuario", back_populates="avaliacoes"
    )
    resultados: Mapped[list[ResultadoCriterio]] = relationship(
        "ResultadoCriterio", back_populates="avaliacao"
    )

    def resultado_agregado(self) -> StatusAvaliacao:
        """ELEGIVEL se todos os obrigatórios atendem; PENDENTE se algum não foi apurado."""
        obrigatorios = [r for r in self.resultados if r.criterio.obrigatorio]
        if any(r.atende is None for r in obrigatorios):
            return StatusAvaliacao.PENDENTE
        if all(r.atende for r in obrigatorios):
            return StatusAvaliacao.ELEGIVEL
        return StatusAvaliacao.NAO_ELEGIVEL


class ResultadoCriterio(Base):
    """Resultado por critério (RN14): valor apurado, limite, atende e motivo."""

    __tablename__ = "resultados_criterio"
    __table_args__ = (
        UniqueConstraint("avaliacao_id", "criterio_id", name="ux_resultados_avaliacao_criterio"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=novo_uuid)
    avaliacao_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("avaliacoes_elegibilidade.id"), nullable=False
    )
    criterio_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("criterios_elegibilidade.id"), nullable=False
    )
    valor_apurado: Mapped[str] = mapped_column(String(120), nullable=False)
    limite_aplicado: Mapped[str | None] = mapped_column(String(120), nullable=True)
    atende: Mapped[bool] = mapped_column(Boolean, nullable=False)
    motivo: Mapped[str | None] = mapped_column(Text, nullable=True)

    avaliacao: Mapped[AvaliacaoElegibilidade] = relationship(
        "AvaliacaoElegibilidade", back_populates="resultados"
    )
    criterio: Mapped[CriterioElegibilidade] = relationship(  # noqa: F821
        "CriterioElegibilidade", back_populates="resultados"
    )


class ItemChecklist(Base):
    """Materialização do checklist por requerimento (RF09, RN04, RN15, RN19)."""

    __tablename__ = "itens_checklist"
    __table_args__ = (Index("ix_itens_checklist_requerimento", "requerimento_id", "ordem"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=novo_uuid)
    requerimento_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("requerimentos.id"), nullable=False
    )
    documento_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("documentos.id"), nullable=True
    )
    descricao: Mapped[str] = mapped_column(String(160), nullable=False)
    obrigatorio: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=text("true")
    )
    status: Mapped[StatusItem] = mapped_column(
        coluna_enum(StatusItem, name="status_item"),
        nullable=False,
        default=StatusItem.PENDENTE,
        server_default=StatusItem.PENDENTE.value,
    )
    orgao_destino: Mapped[str] = mapped_column(String(120), nullable=False)
    ponto_atencao: Mapped[str | None] = mapped_column(Text, nullable=True)
    ordem: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    atualizado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=agora,
    )

    requerimento: Mapped[Requerimento] = relationship(
        "Requerimento", back_populates="itens_checklist"
    )
    documento: Mapped[Documento | None] = relationship(  # noqa: F821
        "Documento", back_populates="itens_checklist"
    )

    def concluido(self) -> bool:
        return self.status in (StatusItem.OK, StatusItem.DISPENSADO)


class Declaracao(Base):
    """PDF gerado, com hash e snapshot da versão da regra (RN05, RN06, RN12)."""

    __tablename__ = "declaracoes"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=novo_uuid)
    requerimento_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("requerimentos.id"), nullable=False
    )
    versao_regra_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("versoes_regra.id"), nullable=False
    )
    caminho_arquivo: Mapped[str] = mapped_column(String(255), nullable=False)
    hash_arquivo: Mapped[str] = mapped_column(String(64), nullable=False)
    gerado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=agora, server_default=func.now()
    )
    gerado_por_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("usuarios.id"), nullable=True
    )
    #: ADR-003 D15: modelo e versão efetivamente aplicados.
    modelo_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("modelos_documento.id"), nullable=True
    )
    modelo_versao: Mapped[int | None] = mapped_column(Integer, nullable=True)

    requerimento: Mapped[Requerimento] = relationship("Requerimento", back_populates="declaracoes")
    versao_regra: Mapped[VersaoRegra] = relationship(  # noqa: F821
        "VersaoRegra", back_populates="declaracoes"
    )
    gerado_por: Mapped[Usuario | None] = relationship(  # noqa: F821
        "Usuario", back_populates="declaracoes"
    )
    modelo: Mapped[ModeloDocumento | None] = relationship(  # noqa: F821
        "ModeloDocumento", back_populates="declaracoes"
    )


class EventoRequerimento(Base):
    """Linha do tempo do requerimento (RF12, RF13, RF18), sem PII."""

    __tablename__ = "eventos_requerimento"
    __table_args__ = (Index("ix_eventos_requerimento", "requerimento_id", "ocorrido_em"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=novo_uuid)
    requerimento_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("requerimentos.id"), nullable=False
    )
    tipo: Mapped[TipoEvento] = mapped_column(
        coluna_enum(TipoEvento, name="tipo_evento", length=30), nullable=False
    )
    status_anterior: Mapped[StatusRequerimento | None] = mapped_column(
        coluna_enum(StatusRequerimento, name="evento_status_anterior"), nullable=True
    )
    status_novo: Mapped[StatusRequerimento | None] = mapped_column(
        coluna_enum(StatusRequerimento, name="evento_status_novo"), nullable=True
    )
    detalhe: Mapped[str | None] = mapped_column(Text, nullable=True)
    ocorrido_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=agora, server_default=func.now()
    )
    usuario_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("usuarios.id"), nullable=True)

    requerimento: Mapped[Requerimento] = relationship("Requerimento", back_populates="eventos")
    usuario: Mapped[Usuario | None] = relationship(  # noqa: F821
        "Usuario", back_populates="eventos"
    )
