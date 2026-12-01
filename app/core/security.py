"""Primitivas de segurança: senha (Argon2id), CSRF, sessão e usuário atual.

Requisitos atendidos aqui: RNF01 (Argon2id) e RNF02 (cookie de sessão, CSRF,
logout global por versão de sessão). Regra de negócio não mora neste módulo.
"""

from __future__ import annotations

import secrets
import uuid
from dataclasses import dataclass
from typing import Annotated, Literal, cast

from fastapi import Depends, HTTPException, Request, status
from passlib.context import CryptContext

#: Único esquema aceito; ``argon2__type="ID"`` fixa Argon2id (RNF01).
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto", argon2__type="ID")

ARGON2ID_PREFIX = "$argon2id$"

SENHA_MIN_CARACTERES = 12
SENHA_MAX_CARACTERES = 128

#: Lista curta de bloqueio. Não substitui um serviço de senhas vazadas; evita o óbvio.
SENHAS_PROIBIDAS = frozenset(
    {
        "123456789012",
        "senha1234567",
        "senha12345678",
        "password1234",
        "qwertyuiop12",
        "abcdefghijkl",
        "incluitea123",
        "incluitea2025",
        "incluitea2026",
    }
)


class SenhaFracaError(ValueError):
    """Senha reprovada pela política mínima de força (RNF01)."""


def gerar_hash_senha(senha: str) -> str:
    """Devolve o hash Argon2id. O texto puro nunca é armazenado nem logado."""
    return pwd_context.hash(senha)


def verificar_senha(senha: str, senha_hash: str) -> bool:
    """Confere a senha. Hash corrompido/desconhecido resulta em ``False``, nunca exceção."""
    if not senha or not senha_hash:
        return False
    try:
        return pwd_context.verify(senha, senha_hash)
    except (ValueError, TypeError):
        return False


def senha_e_argon2id(senha_hash: str) -> bool:
    """True apenas para hash Argon2id — usado no teste de conformidade do RNF01."""
    return bool(senha_hash) and senha_hash.startswith(ARGON2ID_PREFIX)


def validar_forca_senha(senha: str) -> None:
    """Aplica a política mínima. Levanta :class:`SenhaFracaError` com mensagem sem PII.

    A política é baseada em comprimento (SC 3.3.8 da WCAG 2.2: sem teste
    cognitivo, compatível com gerenciador de senhas).
    """
    problemas: list[str] = []
    if len(senha) < SENHA_MIN_CARACTERES:
        problemas.append(f"Use pelo menos {SENHA_MIN_CARACTERES} caracteres.")
    if len(senha) > SENHA_MAX_CARACTERES:
        problemas.append(f"Use no máximo {SENHA_MAX_CARACTERES} caracteres.")
    if senha.strip() != senha:
        problemas.append("Não comece nem termine a senha com espaço.")
    if senha.lower() in SENHAS_PROIBIDAS:
        problemas.append("Essa senha é fácil de adivinhar. Escolha outra.")
    if senha and senha.lower() == senha and senha.isalpha():
        problemas.append("Misture letras maiúsculas, minúsculas ou números.")
    if problemas:
        raise SenhaFracaError(" ".join(problemas))


# --------------------------------------------------------------------------- #
# CSRF
# --------------------------------------------------------------------------- #

CSRF_SESSION_KEY = "csrf_token"
CSRF_HEADER = "X-CSRF-Token"
CSRF_FORM_FIELD = "csrf_token"

_TIPOS_FORM = ("application/x-www-form-urlencoded", "multipart/form-data")


def gerar_token_csrf() -> str:
    """Token imprevisível, um por sessão."""
    return secrets.token_urlsafe(32)


def csrf_esta_valido(esperado: str | None, enviado: str | None) -> bool:
    """Comparação em tempo constante; ausência de qualquer lado é inválida."""
    if not esperado or not enviado:
        return False
    return secrets.compare_digest(esperado, enviado)


def obter_token_csrf(request: Request) -> str:
    """Token da sessão atual, criado na primeira chamada (idempotente)."""
    token = request.session.get(CSRF_SESSION_KEY)
    if not isinstance(token, str) or not token:
        token = gerar_token_csrf()
        request.session[CSRF_SESSION_KEY] = token
    return token


async def exigir_csrf(request: Request) -> None:
    """Dependência para todo método não seguro: exige token no cabeçalho ou no formulário."""
    enviado = request.headers.get(CSRF_HEADER)
    if not enviado:
        content_type = request.headers.get("content-type", "")
        if content_type.startswith(_TIPOS_FORM):
            # ``request.form()`` guarda o corpo em cache; o endpoint lê depois sem problema.
            form = await request.form()
            valor = form.get(CSRF_FORM_FIELD)
            enviado = str(valor) if valor else None
    if not csrf_esta_valido(request.session.get(CSRF_SESSION_KEY), enviado):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Token de segurança inválido ou ausente. Recarregue a página e tente de novo.",
        )


# --------------------------------------------------------------------------- #
# Sessão e usuário atual
# --------------------------------------------------------------------------- #

SESSION_USER_ID = "user_id"
SESSION_PAPEL = "papel"
SESSION_VERSION = "session_version"

Papel = Literal["CUIDADOR", "ADMIN"]
PAPEIS: frozenset[str] = frozenset({"CUIDADOR", "ADMIN"})


@dataclass(frozen=True, slots=True)
class UsuarioAtual:
    """Identidade mínima da requisição, derivada do cookie assinado.

    O identificador é UUID nos modelos de domínio; ``int`` continua aceito para
    compatibilidade com as rotas de teste da Fase 0. A validação da
    ``session_version`` contra o banco (logout global do RNF02) é feita pelo
    serviço de autenticação, que é o dono da regra.
    """

    id: int | uuid.UUID
    papel: Papel
    session_version: int = 0


def _serializar_usuario_id(usuario_id: int | uuid.UUID) -> int | str:
    """UUID vira string no cookie JSON; inteiro permanece inteiro (compatibilidade)."""
    if isinstance(usuario_id, uuid.UUID):
        return str(usuario_id)
    return int(usuario_id)


def iniciar_sessao(
    request: Request,
    *,
    usuario_id: int | uuid.UUID,
    papel: str,
    session_version: int = 0,
) -> None:
    """Rotaciona a sessão (previne fixação) e emite um token CSRF novo."""
    if papel not in PAPEIS:
        raise ValueError(f"Papel inválido: {papel!r}. Esperado um de {sorted(PAPEIS)}.")
    request.session.clear()
    request.session[SESSION_USER_ID] = _serializar_usuario_id(usuario_id)
    request.session[SESSION_PAPEL] = papel
    request.session[SESSION_VERSION] = int(session_version)
    obter_token_csrf(request)


def encerrar_sessao(request: Request) -> None:
    request.session.clear()


def _desserializar_usuario_id(valor: object) -> int | uuid.UUID | None:
    if isinstance(valor, int) and not isinstance(valor, bool):
        return valor
    if isinstance(valor, str):
        try:
            return uuid.UUID(valor)
        except ValueError:
            return None
    return None


def obter_usuario_atual(request: Request) -> UsuarioAtual | None:
    """Usuário da sessão, ou ``None`` quando não há login válido."""
    dados = request.session
    usuario_id = _desserializar_usuario_id(dados.get(SESSION_USER_ID))
    papel = dados.get(SESSION_PAPEL)
    versao = dados.get(SESSION_VERSION, 0)
    if usuario_id is None or papel not in PAPEIS:
        return None
    if not isinstance(versao, int):
        return None
    return UsuarioAtual(id=usuario_id, papel=cast("Papel", papel), session_version=versao)


def exigir_usuario(
    usuario: Annotated[UsuarioAtual | None, Depends(obter_usuario_atual)],
) -> UsuarioAtual:
    """Dependência de rota protegida. Usuário anônimo recebe 401."""
    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Entre na sua conta para continuar.",
        )
    return usuario


UsuarioOpcional = Annotated[UsuarioAtual | None, Depends(obter_usuario_atual)]
UsuarioObrigatorio = Annotated[UsuarioAtual, Depends(exigir_usuario)]
ExigirCsrf = Annotated[None, Depends(exigir_csrf)]
