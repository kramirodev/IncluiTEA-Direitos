"""Serviço de documentos e armazenamento privado (RF07; RN11, RN15, RN18).

O arquivo é validado pelo conteúdo real (magic bytes), não pela extensão; o
nome no disco é aleatório (UUID); o diretório vem de ``UPLOAD_DIR`` e fica fora
de ``app/static``. Toda operação de documento verifica o vínculo com a família
do usuário (RN09). Mensagens de erro são curtas, específicas e nunca contêm
stack trace ou PII.
"""

from __future__ import annotations

import hashlib
import uuid as uuidlib
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import Crianca, Documento, StatusDocumento
from app.models.documento import (
    TIPO_CARTAO_SUS,
    TIPO_COMPROVANTE_CADUNICO,
    TIPO_COMPROVANTE_RESIDENCIA,
    TIPO_CPF,
    TIPO_DOCUMENTO_FOTO,
    TIPO_ENCAMINHAMENTO,
    TIPO_LAUDO_MEDICO,
    TIPOS_DOCUMENTO,
)
from app.services.auth import AcessoNegadoError, ErroDeValidacao, exigir_acesso_familia

_ERRO_RECURSO = "Recurso não encontrado."
_ORGAO_MAX = 120
_IDENTIFICADOR_MAX = 40
_CID_MAX = 20
_OBSERVACOES_MAX = 2000
_NOME_ARQUIVO_MAX = 120

#: Assinaturas mínimas aceitas. A extensão do nome original é ignorada.
ASSINATURAS: tuple[tuple[bytes, str, str], ...] = (
    (b"%PDF-", "application/pdf", ".pdf"),
    (b"\xff\xd8\xff", "image/jpeg", ".jpg"),
    (b"\x89PNG\r\n\x1a\n", "image/png", ".png"),
)

ROTULOS_TIPO: dict[str, str] = {
    TIPO_LAUDO_MEDICO: "Laudo médico",
    TIPO_COMPROVANTE_RESIDENCIA: "Comprovante de residência",
    TIPO_COMPROVANTE_CADUNICO: "Comprovante do CadÚnico",
    TIPO_CARTAO_SUS: "Cartão SUS",
    TIPO_DOCUMENTO_FOTO: "Documento com foto do responsável",
    TIPO_CPF: "CPF da criança",
    TIPO_ENCAMINHAMENTO: "Encaminhamento da UBS/CER",
}

#: Ordem de exibição no formulário.
TIPOS_DOCUMENTO_ORDENADOS: tuple[str, ...] = (
    TIPO_LAUDO_MEDICO,
    TIPO_COMPROVANTE_RESIDENCIA,
    TIPO_COMPROVANTE_CADUNICO,
    TIPO_CARTAO_SUS,
    TIPO_DOCUMENTO_FOTO,
    TIPO_CPF,
    TIPO_ENCAMINHAMENTO,
)

ROTULOS_STATUS: dict[str, str] = {
    StatusDocumento.PENDENTE.value: "Pendente",
    StatusDocumento.VALIDO.value: "Válido",
    StatusDocumento.VENCIDO.value: "Vencido",
    StatusDocumento.REJEITADO.value: "Rejeitado",
}


class ErroDocumento(ErroDeValidacao):
    """Falha de validação de documento com mensagem segura para o usuário."""


class ArquivoVazio(ErroDocumento):
    """Nenhum byte recebido."""


class ArquivoMuitoGrande(ErroDocumento):
    """Arquivo acima de ``MAX_UPLOAD_MB``."""


class TipoArquivoNaoPermitido(ErroDocumento):
    """Conteúdo real não é PDF, JPG nem PNG."""


class ArquivoCorrompido(ErroDocumento):
    """Assinatura reconhecida, mas arquivo curto demais para uso."""


@dataclass(frozen=True, slots=True)
class ArquivoValidado:
    """Resultado do upload já validado e gravado no diretório privado."""

    mime: str
    extensao: str
    tamanho_bytes: int
    hash_arquivo: str
    nome_armazenado: str
    caminho_armazenado: str


def detectar_tipo(conteudo: bytes) -> tuple[str, str] | None:
    """Devolve ``(mime, extensão)`` pela assinatura real, ignorando o nome do arquivo."""
    for assinatura, mime, extensao in ASSINATURAS:
        if conteudo.startswith(assinatura):
            return mime, extensao
    return None


def validar_conteudo(
    conteudo: bytes,
    *,
    max_bytes: int | None = None,
    max_mb: int | None = None,
) -> tuple[str, str]:
    """Valida tamanho e tipo real. Levanta erro específico, sem stack trace para o usuário."""
    limite = max_bytes if max_bytes is not None else settings.max_upload_bytes
    limite_mb = max_mb if max_mb is not None else settings.max_upload_mb
    if not conteudo:
        raise ArquivoVazio("Escolha um arquivo para enviar.")
    if len(conteudo) > limite:
        raise ArquivoMuitoGrande(
            f"O arquivo tem mais de {limite_mb} MB. Escolha um arquivo menor."
        )
    tipo = detectar_tipo(conteudo)
    if tipo is None:
        raise TipoArquivoNaoPermitido(
            "Este arquivo não é PDF, JPG ou PNG. Escolha outro."
        )
    if len(conteudo) < 8:
        raise ArquivoCorrompido(
            "Não conseguimos abrir este arquivo. Tente outro ou tire uma foto nova."
        )
    return tipo


def _nome_seguro(nome_original: str | None, extensao: str) -> str:
    nome = Path(nome_original or "").name.strip()
    if not nome:
        nome = f"documento{extensao}"
    return nome[:_NOME_ARQUIVO_MAX]


def _diretorio_upload(upload_dir: Path | str | None = None) -> Path:
    destino = Path(upload_dir) if upload_dir is not None else Path(settings.upload_dir)
    destino.mkdir(parents=True, exist_ok=True)
    return destino


def salvar_arquivo(
    conteudo: bytes,
    *,
    nome_original: str | None,
    upload_dir: Path | str | None = None,
    max_bytes: int | None = None,
    max_mb: int | None = None,
) -> ArquivoValidado:
    """Valida e grava o arquivo com nome aleatório fora de diretório público (RN11)."""
    mime, extensao = validar_conteudo(conteudo, max_bytes=max_bytes, max_mb=max_mb)
    diretorio = _diretorio_upload(upload_dir)
    nome_armazenado = f"{uuidlib.uuid4().hex}{extensao}"
    destino = diretorio / nome_armazenado
    # ``xb`` evita sobrescrever um arquivo existente (nomes são UUID, mas a checagem é barata).
    with destino.open("xb") as arquivo:
        arquivo.write(conteudo)
    return ArquivoValidado(
        mime=mime,
        extensao=extensao,
        tamanho_bytes=len(conteudo),
        hash_arquivo=hashlib.sha256(conteudo).hexdigest(),
        nome_armazenado=nome_armazenado,
        caminho_armazenado=nome_armazenado,
    )


def remover_arquivo(
    caminho_armazenado: str | None, *, upload_dir: Path | str | None = None
) -> bool:
    """Remove o binário do diretório privado. Caminho é reduzido ao nome do arquivo."""
    if not caminho_armazenado:
        return False
    base = _diretorio_upload(upload_dir).resolve()
    destino = (base / Path(caminho_armazenado).name).resolve()
    if destino.parent != base:
        return False
    try:
        destino.unlink()
    except FileNotFoundError:
        return False
    return True


def calcular_status(
    validade: date | None,
    *,
    referencia: date | None = None,
    tem_arquivo: bool = True,
) -> StatusDocumento:
    """RN15: sem arquivo é PENDENTE; validade anterior à referência é VENCIDO."""
    if not tem_arquivo:
        return StatusDocumento.PENDENTE
    hoje = referencia or date.today()
    if validade is not None and validade < hoje:
        return StatusDocumento.VENCIDO
    return StatusDocumento.VALIDO


def atualizar_status(documento: Documento, *, referencia: date | None = None) -> Documento:
    """Recalcula o status a partir da validade, preservando ``REJEITADO``."""
    if documento.status == StatusDocumento.REJEITADO:
        return documento
    documento.status = calcular_status(documento.validade, referencia=referencia)
    return documento


def _como_uuid(valor: uuidlib.UUID | str | None) -> uuidlib.UUID | None:
    if isinstance(valor, uuidlib.UUID):
        return valor
    if isinstance(valor, str):
        try:
            return uuidlib.UUID(valor)
        except ValueError:
            return None
    return None


def _como_data(valor: date | datetime | str | None, *, campo: str) -> date | None:
    if valor is None or valor == "":
        return None
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    texto = str(valor).strip()
    for formato in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(texto, formato).date()
        except ValueError:
            continue
    raise ErroDocumento(f"Informe {campo} no formato aaaa-mm-dd.")


def _validar_tipo(tipo: str) -> str:
    normalizado = (tipo or "").strip().upper()
    if normalizado not in TIPOS_DOCUMENTO:
        raise ErroDocumento("Escolha um tipo de documento válido.")
    return normalizado


def _validar_datas(
    emitido_em: date | datetime | str | None,
    validade: date | datetime | str | None,
) -> tuple[date | None, date | None]:
    emitido = _como_data(emitido_em, campo="a data do documento")
    vencimento = _como_data(validade, campo="a validade")
    if emitido is not None and emitido > date.today():
        raise ErroDocumento("A data do documento não pode ser depois de hoje.")
    if emitido is not None and vencimento is not None and vencimento < emitido:
        raise ErroDocumento("A validade não pode ser antes da data do documento.")
    return emitido, vencimento


def _limpar(valor: str | None, limite: int) -> str | None:
    limpo = (valor or "").strip()
    if not limpo:
        return None
    return limpo[:limite]


def _resolver_crianca(
    db: Session,
    *,
    familia_id: uuidlib.UUID,
    crianca_id: uuidlib.UUID | str | None,
) -> Crianca | None:
    if crianca_id is None or str(crianca_id).strip() == "":
        return None
    alvo = _como_uuid(crianca_id)
    if alvo is None:
        raise ErroDocumento("Escolha uma criança da família.")
    crianca = db.get(Crianca, alvo)
    if crianca is None or crianca.familia_id != familia_id:
        # Não revela se a criança existe em outra família (RN09).
        raise AcessoNegadoError(_ERRO_RECURSO)
    return crianca


def obter_documento(
    db: Session, *, usuario, documento_id: uuidlib.UUID | str
) -> Documento:
    """Documento por identificador, apenas com vínculo com a família (RN09)."""
    alvo = _como_uuid(documento_id)
    if alvo is None:
        raise AcessoNegadoError(_ERRO_RECURSO)
    documento = db.get(Documento, alvo)
    if documento is None:
        raise AcessoNegadoError(_ERRO_RECURSO)
    exigir_acesso_familia(db, usuario=usuario, familia_id=documento.familia_id)
    return documento


def listar_documentos(
    db: Session, *, usuario, familia_id: uuidlib.UUID | str
) -> list[Documento]:
    """Documentos da família, mais recentes primeiro, após verificar o vínculo."""
    familia = exigir_acesso_familia(db, usuario=usuario, familia_id=familia_id)
    return list(
        db.scalars(
            select(Documento)
            .where(Documento.familia_id == familia.id)
            .order_by(Documento.criado_em.desc(), Documento.id.desc())
        ).all()
    )


def registrar_documento(
    db: Session,
    *,
    usuario,
    familia_id: uuidlib.UUID | str,
    tipo: str,
    conteudo: bytes,
    nome_original: str | None,
    crianca_id: uuidlib.UUID | str | None = None,
    orgao_emissor: str | None = None,
    emitido_em: date | datetime | str | None = None,
    validade: date | datetime | str | None = None,
    identificador: str | None = None,
    cid: str | None = None,
    observacoes: str | None = None,
) -> Documento:
    """Registra um documento novo. O vínculo é checado antes de qualquer gravação."""
    familia = exigir_acesso_familia(db, usuario=usuario, familia_id=familia_id)
    crianca = _resolver_crianca(db, familia_id=familia.id, crianca_id=crianca_id)
    tipo_normalizado = _validar_tipo(tipo)
    emitido, vencimento = _validar_datas(emitido_em, validade)
    arquivo = salvar_arquivo(conteudo, nome_original=nome_original)

    documento = Documento(
        familia_id=familia.id,
        crianca_id=crianca.id if crianca is not None else None,
        tipo=tipo_normalizado,
        status=calcular_status(vencimento),
        orgao_emissor=_limpar(orgao_emissor, _ORGAO_MAX),
        emitido_em=emitido,
        validade=vencimento,
        nome_arquivo=_nome_seguro(nome_original, arquivo.extensao),
        mime=arquivo.mime,
        tamanho_bytes=arquivo.tamanho_bytes,
        hash_arquivo=arquivo.hash_arquivo,
        caminho_armazenado=arquivo.caminho_armazenado,
        identificador_criptografado=_limpar(identificador, _IDENTIFICADOR_MAX),
        cid_criptografado=_limpar(cid, _CID_MAX),
        observacoes_criptografadas=_limpar(observacoes, _OBSERVACOES_MAX),
    )
    db.add(documento)
    try:
        db.commit()
    except Exception:
        db.rollback()
        remover_arquivo(arquivo.caminho_armazenado)
        raise
    db.refresh(documento)
    return documento


def substituir_documento(
    db: Session,
    *,
    usuario,
    documento_id: uuidlib.UUID | str,
    tipo: str,
    conteudo: bytes,
    nome_original: str | None,
    crianca_id: uuidlib.UUID | str | None = None,
    orgao_emissor: str | None = None,
    emitido_em: date | datetime | str | None = None,
    validade: date | datetime | str | None = None,
    identificador: str | None = None,
    cid: str | None = None,
    observacoes: str | None = None,
) -> Documento:
    """Substitui arquivo e metadados de um documento existente, mantendo o identificador."""
    documento = obter_documento(db, usuario=usuario, documento_id=documento_id)
    crianca = _resolver_crianca(
        db, familia_id=documento.familia_id, crianca_id=crianca_id
    )
    tipo_normalizado = _validar_tipo(tipo)
    emitido, vencimento = _validar_datas(emitido_em, validade)
    arquivo = salvar_arquivo(conteudo, nome_original=nome_original)
    caminho_antigo = documento.caminho_armazenado

    documento.tipo = tipo_normalizado
    documento.crianca_id = crianca.id if crianca is not None else None
    documento.status = calcular_status(vencimento)
    documento.orgao_emissor = _limpar(orgao_emissor, _ORGAO_MAX)
    documento.emitido_em = emitido
    documento.validade = vencimento
    documento.nome_arquivo = _nome_seguro(nome_original, arquivo.extensao)
    documento.mime = arquivo.mime
    documento.tamanho_bytes = arquivo.tamanho_bytes
    documento.hash_arquivo = arquivo.hash_arquivo
    documento.caminho_armazenado = arquivo.caminho_armazenado
    documento.identificador_criptografado = _limpar(identificador, _IDENTIFICADOR_MAX)
    documento.cid_criptografado = _limpar(cid, _CID_MAX)
    documento.observacoes_criptografadas = _limpar(observacoes, _OBSERVACOES_MAX)
    try:
        db.commit()
    except Exception:
        db.rollback()
        remover_arquivo(arquivo.caminho_armazenado)
        raise
    db.refresh(documento)
    # Só apaga o binário antigo depois do commit que apontou para o novo.
    remover_arquivo(caminho_antigo)
    return documento


def remover_documento(
    db: Session, *, usuario, documento_id: uuidlib.UUID | str
) -> None:
    """Remove o registro e o binário. Documento usado como evidência não é apagado."""
    documento = obter_documento(db, usuario=usuario, documento_id=documento_id)
    caminho = documento.caminho_armazenado
    db.delete(documento)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ErroDocumento(
            "Este documento está vinculado a um checklist e não pode ser removido."
        ) from exc
    remover_arquivo(caminho)
