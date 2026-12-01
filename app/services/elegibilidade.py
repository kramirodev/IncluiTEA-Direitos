"""Motor de elegibilidade e checklist (RN02, RN03, RN04, RN05, RN06, RN13, RN14, RN15, RN19).

O serviço interpreta critérios versionados do banco; não conhece nome de benefício.
Toda leitura passa por verificação de vínculo (RN09).
"""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal, InvalidOperation

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    AvaliacaoElegibilidade,
    Beneficio,
    CriterioElegibilidade,
    Documento,
    EventoRequerimento,
    ItemChecklist,
    Requerimento,
    ResultadoCriterio,
    StatusAvaliacao,
    StatusItem,
    StatusRequerimento,
    TipoEvento,
    Usuario,
)
from app.services.auth import AcessoNegadoError, exigir_acesso_familia
from app.services.documentos import ROTULOS_TIPO, listar_documentos

_ERRO_RECURSO = "Recurso não encontrado."


class ErroRequerimento(ValueError):
    """Falha de regra de negócio com mensagem segura para o usuário."""


def _uuid(valor: uuid.UUID | str | None) -> uuid.UUID | None:
    if isinstance(valor, uuid.UUID):
        return valor
    try:
        return uuid.UUID(str(valor)) if valor else None
    except ValueError:
        return None


def _documento_valido(documentos: list[Documento], tipo: str, referencia: date) -> Documento | None:
    for doc in documentos:
        if doc.tipo == tipo and doc.valido_em(referencia):
            return doc
    return None


def _parametro(requerimento: Requerimento, chave: str) -> Decimal | None:
    for parametro in requerimento.versao_regra.parametros:
        if parametro.chave == chave:
            try:
                return Decimal(str(parametro.valor))
            except (InvalidOperation, ValueError):
                return None
    return None


def obter_beneficio(db: Session, *, codigo: str) -> Beneficio:
    beneficio = db.scalar(select(Beneficio).where(Beneficio.codigo == codigo))
    if beneficio is None or not beneficio.ativo:
        raise ErroRequerimento("Benefício indisponível.")
    return beneficio


def criar_requerimento(
    db: Session, *, usuario: Usuario, crianca_id: uuid.UUID | str, codigo_beneficio: str
) -> Requerimento:
    """Abre (ou retoma) o requerimento ativo da criança para o benefício (RN01)."""
    from app.services.familia import obter_crianca

    crianca = obter_crianca(db, usuario=usuario, crianca_id=crianca_id)
    beneficio = obter_beneficio(db, codigo=codigo_beneficio)
    versao = beneficio.versao_vigente()
    if versao is None:
        raise ErroRequerimento("Este benefício ainda não tem regra vigente.")

    existente = db.scalar(
        select(Requerimento).where(
            Requerimento.crianca_id == crianca.id,
            Requerimento.beneficio_id == beneficio.id,
            Requerimento.status.in_(
                [
                    StatusRequerimento.RASCUNHO,
                    StatusRequerimento.PENDENTE,
                    StatusRequerimento.EM_ANALISE,
                ]
            ),
        )
    )
    if existente is not None:
        return existente

    requerimento = Requerimento(
        familia_id=crianca.familia_id,
        crianca_id=crianca.id,
        beneficio_id=beneficio.id,
        versao_regra_id=versao.id,
        status=StatusRequerimento.RASCUNHO,
    )
    db.add(requerimento)
    db.flush()
    db.add(
        EventoRequerimento(
            requerimento_id=requerimento.id,
            tipo=TipoEvento.CRIACAO,
            status_novo=StatusRequerimento.RASCUNHO,
            usuario_id=usuario.id,
        )
    )
    db.commit()
    db.refresh(requerimento)
    return requerimento


def obter_requerimento(
    db: Session, *, usuario: Usuario, requerimento_id: uuid.UUID | str
) -> Requerimento:
    alvo = _uuid(requerimento_id)
    requerimento = db.get(Requerimento, alvo) if alvo else None
    if requerimento is None:
        raise AcessoNegadoError(_ERRO_RECURSO)
    exigir_acesso_familia(db, usuario=usuario, familia_id=requerimento.familia_id)
    return requerimento


def listar_requerimentos(db: Session, *, usuario: Usuario, familia_id: uuid.UUID) -> list[Requerimento]:
    exigir_acesso_familia(db, usuario=usuario, familia_id=familia_id)
    return list(
        db.scalars(
            select(Requerimento)
            .where(Requerimento.familia_id == familia_id)
            .order_by(Requerimento.criado_em.desc())
        ).all()
    )


def avaliar(db: Session, *, usuario: Usuario, requerimento: Requerimento) -> AvaliacaoElegibilidade:
    """Avalia cada critério e grava o resultado explicável (RN14)."""
    hoje = date.today()
    familia = requerimento.familia
    documentos = listar_documentos(db, usuario=usuario, familia_id=familia.id)

    avaliacao = AvaliacaoElegibilidade(
        requerimento_id=requerimento.id,
        versao_regra_id=requerimento.versao_regra_id,
        usuario_id=usuario.id,
        status=StatusAvaliacao.PENDENTE,
    )
    db.add(avaliacao)
    db.flush()

    criterios = sorted(requerimento.versao_regra.criterios, key=lambda c: (c.ordem, c.id))
    resultados: list[tuple[CriterioElegibilidade, ResultadoCriterio]] = []
    for criterio in criterios:
        atende, valor_apurado, limite, motivo = _avaliar_criterio(
            criterio, requerimento=requerimento, documentos=documentos, hoje=hoje
        )
        resultado = ResultadoCriterio(
            avaliacao_id=avaliacao.id,
            criterio_id=criterio.id,
            valor_apurado=valor_apurado,
            limite_aplicado=limite,
            atende=bool(atende),
            motivo=motivo,
        )
        db.add(resultado)
        resultados.append((criterio, resultado))

    if all(resultado.atende for criterio, resultado in resultados if criterio.obrigatorio):
        avaliacao.status = StatusAvaliacao.ELEGIVEL
    else:
        avaliacao.status = StatusAvaliacao.NAO_ELEGIVEL

    requerimento.status = (
        StatusRequerimento.CONCLUIDO
        if avaliacao.status == StatusAvaliacao.ELEGIVEL
        else StatusRequerimento.PENDENTE
    )
    db.add(
        EventoRequerimento(
            requerimento_id=requerimento.id,
            tipo=TipoEvento.AVALIACAO,
            status_novo=requerimento.status,
            usuario_id=usuario.id,
        )
    )
    db.commit()
    db.refresh(avaliacao)
    return avaliacao


def _avaliar_criterio(
    criterio: CriterioElegibilidade,
    *,
    requerimento: Requerimento,
    documentos: list[Documento],
    hoje: date,
) -> tuple[bool, str, str | None, str]:
    campo = criterio.campo
    familia = requerimento.familia

    if campo == "renda_per_capita":
        per_capita = familia.renda_per_capita()
        limite = _parametro(requerimento, "limite_renda_per_capita")
        if per_capita is None or limite is None:
            return False, "não informada", None, "Informe a renda mensal e o número de pessoas da família."
        atende = per_capita <= limite
        motivo = (
            "A renda por pessoa está dentro do limite."
            if atende
            else "A renda por pessoa está acima do limite desta regra."
        )
        return atende, f"R$ {per_capita:.2f}", f"R$ {limite:.2f}", motivo

    if campo == "cadunico_atualizado_em":
        doc = _documento_valido(documentos, "COMPROVANTE_CADUNICO", hoje)
        return (
            doc is not None,
            "comprovante anexado" if doc else "sem comprovante",
            None,
            "Anexe o comprovante do CadÚnico." if doc is None else "CadÚnico comprovado.",
        )

    if campo.startswith("documento_"):
        tipo = campo.removeprefix("documento_")
        doc = _documento_valido(documentos, tipo, hoje)
        rotulo = ROTULOS_TIPO.get(tipo, "documento")
        return (
            doc is not None,
            "anexado" if doc else "não anexado",
            None,
            f"Anexe {rotulo.lower()}." if doc is None else f"{rotulo} anexado.",
        )

    return False, "não apurado", None, criterio.motivo


def montar_checklist(db: Session, *, usuario: Usuario, requerimento: Requerimento) -> list[ItemChecklist]:
    """Materializa os documentos exigidos pela versão (RN04, RN05, RN15, RN19)."""
    hoje = date.today()
    documentos = listar_documentos(db, usuario=usuario, familia_id=requerimento.familia_id)
    existentes = {item.descricao: item for item in requerimento.itens_checklist}

    itens: list[ItemChecklist] = []
    for ordem, criterio in enumerate(
        sorted(requerimento.versao_regra.criterios, key=lambda c: (c.ordem, c.id)), start=1
    ):
        if not criterio.campo.startswith("documento_"):
            continue
        tipo = criterio.campo.removeprefix("documento_")
        rotulo = ROTULOS_TIPO.get(tipo, tipo)
        doc = _documento_valido(documentos, tipo, hoje)
        item = existentes.get(rotulo)
        if item is None:
            item = ItemChecklist(
                requerimento_id=requerimento.id,
                descricao=rotulo,
                obrigatorio=criterio.obrigatorio,
                orgao_destino=requerimento.beneficio.orgao,
                ponto_atencao=requerimento.beneficio.ponto_atencao,
                ordem=ordem,
            )
            db.add(item)
        item.status = StatusItem.OK if doc else StatusItem.PENDENTE
        item.documento_id = doc.id if doc else None
        itens.append(item)

    db.commit()
    db.refresh(requerimento, ["itens_checklist"])
    return sorted(itens, key=lambda i: i.ordem)


def checklist_completo(requerimento: Requerimento) -> bool:
    """RN05: emite PDF apenas com 100% dos itens obrigatórios concluídos."""
    return all(
        item.concluido() for item in requerimento.itens_checklist if item.obrigatorio
    )


def status_rotulo(status: str) -> str:
    return {
        StatusRequerimento.RASCUNHO.value: "Em preenchimento",
        StatusRequerimento.PENDENTE.value: "Aguardando documentos",
        StatusRequerimento.EM_ANALISE.value: "Em análise",
        StatusRequerimento.CONCLUIDO.value: "Pronto para protocolar",
        StatusRequerimento.DEFERIDO.value: "Aprovado (deferido)",
        StatusRequerimento.INDEFERIDO.value: "Negado (indeferido)",
    }.get(str(status), str(status))
