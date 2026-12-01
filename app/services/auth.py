"""Serviço de autenticação, consentimento e autorização por família.

Regra de negócio vive aqui (ADR-001 D3): cadastro, login, logout global (RF02)
e vínculo usuário↔família (RN07, RN09, RN16, RN17). Nenhum log carrega PII.
"""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass
from datetime import datetime
from functools import lru_cache

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import (
    SenhaFracaError,
    gerar_hash_senha,
    validar_forca_senha,
    verificar_senha,
)
from app.models import Consentimento, Familia, Papel, StatusConsentimento, Usuario
from app.models.base import agora

#: Versão do termo de consentimento vigente. Muda quando o texto muda (RN07).
VERSAO_TERMO_ATUAL = "1.0"

_EMAIL_MAX = 255
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_MUNICIPIO_MAX = 120


class ErroDeValidacao(ValueError):
    """Entrada recusada com mensagem segura para exibição (sem ecoar segredo)."""


class EmailJaCadastrado(ErroDeValidacao):
    """Tentativa de cadastro com e-mail existente."""


class ConsentimentoObrigatorio(ErroDeValidacao):
    """RN07: não se cadastra família sem aceite explícito do termo."""


class AcessoNegadoError(PermissionError):
    """RN09: acesso a recurso de outra família. Mensagem não revela existência."""


@dataclass(frozen=True, slots=True)
class ResultadoCadastro:
    usuario: Usuario
    familia: Familia
    consentimento: Consentimento


def normalizar_email(email: str) -> str:
    return (email or "").strip().lower()


def validar_email(email: str) -> str:
    normalizado = normalizar_email(email)
    if not normalizado or len(normalizado) > _EMAIL_MAX or not _EMAIL_RE.match(normalizado):
        raise ErroDeValidacao("Informe um e-mail válido, como nome@exemplo.com.")
    return normalizado


def _validar_municipio(municipio: str) -> str:
    limpo = (municipio or "").strip()
    if not limpo:
        raise ErroDeValidacao("Informe o município da família.")
    if len(limpo) > _MUNICIPIO_MAX:
        raise ErroDeValidacao(f"Use no máximo {_MUNICIPIO_MAX} caracteres no município.")
    return limpo


@lru_cache(maxsize=1)
def _hash_para_comparacao_ficticia() -> str:
    """Hash descartável para gastar o mesmo tempo quando o e-mail não existe."""
    return gerar_hash_senha("comparacao-ficticia-sem-usuario-2026")


def registrar_consentimento(
    db: Session,
    *,
    usuario_id: uuid.UUID,
    familia_id: uuid.UUID,
    crianca_id: uuid.UUID | None = None,
    versao_termo: str = VERSAO_TERMO_ATUAL,
    quando: datetime | None = None,
) -> Consentimento:
    """Registra acepte explícito (RN07). Idempotente para o mesmo termo vigente."""
    existente = db.scalar(
        select(Consentimento).where(
            Consentimento.usuario_id == usuario_id,
            Consentimento.familia_id == familia_id,
            Consentimento.crianca_id.is_(None)
            if crianca_id is None
            else Consentimento.crianca_id == crianca_id,
            Consentimento.versao_termo == versao_termo,
            Consentimento.status == StatusConsentimento.ACEITO,
            Consentimento.revogado_em.is_(None),
        )
    )
    if existente is not None:
        return existente

    consentimento = Consentimento(
        usuario_id=usuario_id,
        familia_id=familia_id,
        crianca_id=crianca_id,
        versao_termo=versao_termo,
        aceito_em=quando or agora(),
        status=StatusConsentimento.ACEITO,
    )
    db.add(consentimento)
    db.flush()
    return consentimento


def cadastrar(
    db: Session,
    *,
    email: str,
    senha: str,
    municipio: str,
    aceitou_termo: bool,
    versao_termo: str = VERSAO_TERMO_ATUAL,
) -> ResultadoCadastro:
    """Cria usuário CUIDADOR, família e consentimento em uma única transação.

    O consentimento é da família (ADR-003 D14). Sem aceite, nada é gravado.
    """
    email_normalizado = validar_email(email)
    municipio_limpo = _validar_municipio(municipio)
    if not aceitou_termo:
        raise ConsentimentoObrigatorio("Para continuar, leia e aceite o termo de consentimento.")
    try:
        validar_forca_senha(senha)
    except SenhaFracaError as exc:
        raise ErroDeValidacao(str(exc)) from exc

    if db.scalar(select(Usuario.id).where(Usuario.email == email_normalizado)) is not None:
        raise EmailJaCadastrado("Este e-mail já está cadastrado. Entre na sua conta.")

    usuario = Usuario(
        email=email_normalizado,
        senha_hash=gerar_hash_senha(senha),
        papel=Papel.CUIDADOR,
        sessao_versao=0,
    )
    db.add(usuario)
    try:
        db.flush()
        familia = Familia(
            usuario_responsavel_id=usuario.id,
            municipio=municipio_limpo,
        )
        db.add(familia)
        db.flush()
        consentimento = registrar_consentimento(
            db,
            usuario_id=usuario.id,
            familia_id=familia.id,
            versao_termo=versao_termo,
        )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise EmailJaCadastrado("Este e-mail já está cadastrado. Entre na sua conta.") from exc
    except Exception:
        db.rollback()
        raise

    db.refresh(usuario)
    db.refresh(familia)
    return ResultadoCadastro(usuario=usuario, familia=familia, consentimento=consentimento)


def autenticar(db: Session, *, email: str, senha: str) -> Usuario | None:
    """Confere credenciais. Devolve ``None`` sem distinguir e-mail de senha errada."""
    try:
        email_normalizado = validar_email(email)
    except ErroDeValidacao:
        return None
    usuario = db.scalar(select(Usuario).where(Usuario.email == email_normalizado))
    if usuario is None:
        # Gasta tempo equivalente e evita enumeração de contas por latência.
        verificar_senha(senha, _hash_para_comparacao_ficticia())
        return None
    if not verificar_senha(senha, usuario.senha_hash):
        return None
    return usuario


def _como_uuid(valor: uuid.UUID | str | None) -> uuid.UUID | None:
    if isinstance(valor, uuid.UUID):
        return valor
    if isinstance(valor, str):
        try:
            return uuid.UUID(valor)
        except ValueError:
            return None
    return None


def carregar_usuario_da_sessao(
    db: Session,
    *,
    usuario_id: uuid.UUID | str,
    versao_do_cookie: int,
) -> Usuario | None:
    """Valida o cookie contra o banco; versão divergente = sessão revogada (RF02)."""
    alvo = _como_uuid(usuario_id)
    if alvo is None:
        return None
    usuario = db.get(Usuario, alvo)
    if usuario is None:
        return None
    if usuario.sessao_versao != versao_do_cookie:
        return None
    return usuario


def incrementar_sessao_versao(db: Session, usuario: Usuario) -> int:
    """Incrementa a versão e persiste. Invalida todos os cookies anteriores."""
    usuario.incrementar_sessao_versao()
    db.commit()
    return usuario.sessao_versao


def logout_global(db: Session, usuario: Usuario) -> int:
    """Logout global (RF02): o cookie atual e todos os demais deixam de valer."""
    return incrementar_sessao_versao(db, usuario)


def consentimento_vigente(db: Session, *, familia_id: uuid.UUID) -> Consentimento | None:
    """Último consentimento aceito e não revogado da família (D14)."""
    return db.scalar(
        select(Consentimento)
        .where(
            Consentimento.familia_id == familia_id,
            Consentimento.status == StatusConsentimento.ACEITO,
            Consentimento.revogado_em.is_(None),
        )
        .order_by(Consentimento.aceito_em.desc())
        .limit(1)
    )


def revogar_consentimento(
    db: Session, consentimento: Consentimento, *, quando: datetime | None = None
) -> None:
    """Mantém o histórico e bloqueia novos tratamentos a partir da data (RN07)."""
    consentimento.revogar(quando)
    db.commit()


def pode_acessar_familia(db: Session, *, usuario: Usuario, familia_id: uuid.UUID | str) -> bool:
    """RN09/RN16/RN17: só o responsável da própria família; ADMIN nunca acessa."""
    if usuario.papel != Papel.CUIDADOR:
        return False
    alvo = _como_uuid(familia_id)
    if alvo is None:
        return False
    return (
        db.scalar(
            select(Familia.id).where(
                Familia.id == alvo,
                Familia.usuario_responsavel_id == usuario.id,
            )
        )
        is not None
    )


def exigir_acesso_familia(db: Session, *, usuario: Usuario, familia_id: uuid.UUID | str) -> Familia:
    """Devolve a família ou nega sem revelar se o recurso existe (RN09)."""
    alvo = _como_uuid(familia_id)
    if alvo is None or not pode_acessar_familia(db, usuario=usuario, familia_id=alvo):
        raise AcessoNegadoError("Recurso não encontrado.")
    familia = db.get(Familia, alvo)
    if familia is None:  # pragma: no cover - corrida entre checagem e leitura
        raise AcessoNegadoError("Recurso não encontrado.")
    return familia
