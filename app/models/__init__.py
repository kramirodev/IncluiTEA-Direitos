"""Modelos de domínio do IncluiTEA-Direitos (SQLAlchemy 2, ``Mapped``/``mapped_column``).

Importar este pacote registra as 17 tabelas do DER no ``Base.metadata``:

- usuarios, consentimentos, familias, criancas, documentos;
- beneficios, versoes_regra, criterios_elegibilidade, parametros;
- requerimentos, avaliacoes_elegibilidade, resultados_criterio;
- itens_checklist, declaracoes, eventos_requerimento;
- modelos_documento (ADR-003 D15) e auditoria.
"""

from app.models.auditoria import Auditoria
from app.models.beneficio import Beneficio, CriterioElegibilidade, Parametro, VersaoRegra
from app.models.documento import Documento
from app.models.enums import (
    Papel,
    StatusAvaliacao,
    StatusConsentimento,
    StatusDocumento,
    StatusItem,
    StatusRequerimento,
    StatusVersao,
    TipoEvento,
)
from app.models.familia import Consentimento, Crianca, Familia
from app.models.modelo_documento import ModeloDocumento
from app.models.requerimento import (
    AvaliacaoElegibilidade,
    Declaracao,
    EventoRequerimento,
    ItemChecklist,
    Requerimento,
    ResultadoCriterio,
)
from app.models.usuario import Usuario

__all__ = [
    "Auditoria",
    "AvaliacaoElegibilidade",
    "Beneficio",
    "Consentimento",
    "Crianca",
    "CriterioElegibilidade",
    "Declaracao",
    "Documento",
    "EventoRequerimento",
    "Familia",
    "ItemChecklist",
    "ModeloDocumento",
    "Papel",
    "Parametro",
    "Requerimento",
    "ResultadoCriterio",
    "StatusAvaliacao",
    "StatusConsentimento",
    "StatusDocumento",
    "StatusItem",
    "StatusRequerimento",
    "StatusVersao",
    "TipoEvento",
    "Usuario",
    "VersaoRegra",
]
