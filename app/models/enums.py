"""Enumerações do domínio (docs/02-modelagem/classes.md, seção 1).

Gravadas como ``varchar`` com restrição ``CHECK`` no banco — portável entre
PostgreSQL 16 e SQLite (ADR-001 D2), conforme der.md.
"""

from __future__ import annotations

from enum import StrEnum

from sqlalchemy import Enum as SAEnum


class Papel(StrEnum):
    CUIDADOR = "CUIDADOR"
    ADMIN = "ADMIN"


class StatusRequerimento(StrEnum):
    RASCUNHO = "RASCUNHO"
    PENDENTE = "PENDENTE"
    EM_ANALISE = "EM_ANALISE"
    CONCLUIDO = "CONCLUIDO"
    DEFERIDO = "DEFERIDO"
    INDEFERIDO = "INDEFERIDO"


class StatusDocumento(StrEnum):
    PENDENTE = "PENDENTE"
    VALIDO = "VALIDO"
    VENCIDO = "VENCIDO"
    REJEITADO = "REJEITADO"


class StatusItem(StrEnum):
    PENDENTE = "PENDENTE"
    OK = "OK"
    DISPENSADO = "DISPENSADO"


class StatusAvaliacao(StrEnum):
    ELEGIVEL = "ELEGIVEL"
    NAO_ELEGIVEL = "NAO_ELEGIVEL"
    PENDENTE = "PENDENTE"


class StatusVersao(StrEnum):
    RASCUNHO = "RASCUNHO"
    VIGENTE = "VIGENTE"
    ENCERRADA = "ENCERRADA"


class StatusConsentimento(StrEnum):
    ACEITO = "ACEITO"
    REVOGADO = "REVOGADO"


class TipoEvento(StrEnum):
    CRIACAO = "CRIACAO"
    AVALIACAO = "AVALIACAO"
    EMISSAO_PDF = "EMISSAO_PDF"
    MUDANCA_STATUS = "MUDANCA_STATUS"
    INDEFERIMENTO = "INDEFERIMENTO"
    RECURSO = "RECURSO"
    EXCLUSAO = "EXCLUSAO"


#: Status que caracterizam requerimento ativo (RN01).
STATUS_REQUERIMENTO_ATIVO: tuple[str, ...] = (
    StatusRequerimento.RASCUNHO.value,
    StatusRequerimento.PENDENTE.value,
    StatusRequerimento.EM_ANALISE.value,
)


def coluna_enum(enum_cls: type[StrEnum], *, name: str, length: int = 20) -> SAEnum:
    """Coluna enumerada como ``VARCHAR`` + ``CHECK``, com valores estáveis em pt-BR."""
    return SAEnum(
        enum_cls,
        name=name,
        native_enum=False,
        create_constraint=True,
        length=length,
        validate_strings=True,
        values_callable=lambda cls: [membro.value for membro in cls],
    )
