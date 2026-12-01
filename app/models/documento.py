"""Documentos: herança de tabela única com discriminador ``tipo`` (der.md §1)."""

from __future__ import annotations

import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Index, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.crypto import TextoCriptografado
from app.core.db import Base
from app.models.base import agora, novo_uuid
from app.models.enums import StatusDocumento, coluna_enum

#: Valores do discriminador ``documentos.tipo`` (nomes das subclasses de classes.md).
TIPO_LAUDO_MEDICO = "LAUDO_MEDICO"
TIPO_COMPROVANTE_RESIDENCIA = "COMPROVANTE_RESIDENCIA"
TIPO_COMPROVANTE_CADUNICO = "COMPROVANTE_CADUNICO"
TIPO_CARTAO_SUS = "CARTAO_SUS"
TIPO_DOCUMENTO_FOTO = "DOCUMENTO_FOTO"
TIPO_CPF = "CPF"
#: Encaminhamento da UBS/CER: exigido pela regra de Terapias no SUS e solicitado
#: na correção do seed (T-042). É uma sétima natureza documental sobre a mesma
#: tabela única; não altera o schema (``tipo`` já é ``varchar`` livre).
TIPO_ENCAMINHAMENTO = "ENCAMINHAMENTO"

TIPOS_DOCUMENTO: frozenset[str] = frozenset(
    {
        TIPO_LAUDO_MEDICO,
        TIPO_COMPROVANTE_RESIDENCIA,
        TIPO_COMPROVANTE_CADUNICO,
        TIPO_CARTAO_SUS,
        TIPO_DOCUMENTO_FOTO,
        TIPO_CPF,
        TIPO_ENCAMINHAMENTO,
    }
)


class Documento(Base):
    """Metadados e localização do arquivo. O binário fica fora do banco e do diretório público.

    As seis subclasses do diagrama compartilham esta tabela; as colunas cifradas
    só se aplicam quando o ``tipo`` correspondente exige (RNF04, RN11).
    """

    __tablename__ = "documentos"
    __table_args__ = (Index("ix_documentos_familia", "familia_id", "tipo"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=novo_uuid)
    familia_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("familias.id"), nullable=False)
    crianca_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("criancas.id"), nullable=True)
    tipo: Mapped[str] = mapped_column(String(30), nullable=False)
    status: Mapped[StatusDocumento] = mapped_column(
        coluna_enum(StatusDocumento, name="status_documento"),
        nullable=False,
        default=StatusDocumento.PENDENTE,
        server_default=StatusDocumento.PENDENTE.value,
    )
    orgao_emissor: Mapped[str | None] = mapped_column(String(120), nullable=True)
    emitido_em: Mapped[date | None] = mapped_column(Date, nullable=True)
    validade: Mapped[date | None] = mapped_column(Date, nullable=True)
    nome_arquivo: Mapped[str] = mapped_column(String(120), nullable=False)
    mime: Mapped[str] = mapped_column(String(100), nullable=False)
    tamanho_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    hash_arquivo: Mapped[str] = mapped_column(String(64), nullable=False)
    caminho_armazenado: Mapped[str] = mapped_column(String(255), nullable=False)
    #: Cartão SUS (saúde) e CPF (pessoal) — cifrados na aplicação.
    identificador_criptografado: Mapped[str | None] = mapped_column(
        TextoCriptografado, nullable=True
    )
    #: LaudoMedico — CID.
    cid_criptografado: Mapped[str | None] = mapped_column(TextoCriptografado, nullable=True)
    #: LaudoMedico — observações clínicas.
    observacoes_criptografadas: Mapped[str | None] = mapped_column(
        TextoCriptografado, nullable=True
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

    familia: Mapped[Familia] = relationship(  # noqa: F821
        "Familia", back_populates="documentos"
    )
    crianca: Mapped[Crianca | None] = relationship(  # noqa: F821
        "Crianca", back_populates="documentos"
    )
    itens_checklist: Mapped[list[ItemChecklist]] = relationship(  # noqa: F821
        "ItemChecklist", back_populates="documento"
    )

    def valido_em(self, referencia: date) -> bool:
        """RN15: documento vencido equivale a pendente."""
        if self.status != StatusDocumento.VALIDO:
            return False
        return self.validade is None or self.validade >= referencia
