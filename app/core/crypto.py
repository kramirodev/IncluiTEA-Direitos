"""Criptografia de campo com Fernet (RNF04, ADR-001 D2).

Campos sensíveis (CID, identificador do Cartão SUS/CPF e observações clínicas)
nunca chegam em texto claro ao banco. A chave vem de ``FIELD_ENCRYPTION_KEY``;
em produção a ausência dela impede a subida da aplicação. Em desenvolvimento e
teste, a chave é derivada de ``SECRET_KEY`` para não exigir configuração extra.

Este módulo é infraestrutura: não contém regra de negócio.
"""

from __future__ import annotations

import base64
import hashlib
from functools import lru_cache

from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy import Text
from sqlalchemy.types import TypeDecorator

from app.core.config import Settings, get_settings


class CriptografiaNaoConfigurada(RuntimeError):
    """Produção sem ``FIELD_ENCRYPTION_KEY`` válida."""


class ConteudoCifradoInvalido(RuntimeError):
    """Token ilegível: chave trocada, valor corrompido ou texto não cifrado."""


def _derivar_de_secret(secret_key: str) -> str:
    """Deriva uma chave Fernet estável a partir de ``SECRET_KEY`` (uso local)."""
    digest = hashlib.sha256(secret_key.encode("utf-8")).digest()
    return base64.urlsafe_b64encode(digest).decode("ascii")


def chave_efetiva(config: Settings | None = None) -> str:
    """Chave Fernet em uso, validando a presença em produção."""
    config = config or get_settings()
    if config.field_encryption_key:
        return config.field_encryption_key.strip()
    if config.is_production:
        raise CriptografiaNaoConfigurada(
            "FIELD_ENCRYPTION_KEY é obrigatória quando APP_ENV=production. "
            'Gere com: python -c "from cryptography.fernet import Fernet; '
            'print(Fernet.generate_key().decode())"'
        )
    return _derivar_de_secret(config.secret_key)


@lru_cache(maxsize=8)
def _fernet_para(chave: str) -> Fernet:
    """Constrói (e memoriza) o Fernet de uma chave, recusando chave inválida."""
    try:
        return Fernet(chave.encode("ascii"))
    except (ValueError, TypeError) as exc:
        raise CriptografiaNaoConfigurada(
            "FIELD_ENCRYPTION_KEY inválida: use uma chave Fernet de 32 bytes em base64."
        ) from exc


def fernet_atual() -> Fernet:
    """Fernet configurado para o processo atual."""
    return _fernet_para(chave_efetiva())


def verificar_configuracao_criptografia(config: Settings | None = None) -> None:
    """Falha cedo (na subida) se a chave não existir ou for inválida em produção."""
    _fernet_para(chave_efetiva(config))


def criptografar(texto: str | None) -> str | None:
    """Cifra um texto. ``None`` e vazio permanecem ``None`` (campo opcional)."""
    if texto is None or texto == "":
        return None
    return fernet_atual().encrypt(texto.encode("utf-8")).decode("ascii")


def descriptografar(token: str | None) -> str | None:
    """Decifra um token Fernet. Falha alto sem vazar o conteúdo."""
    if token is None or token == "":
        return None
    try:
        return fernet_atual().decrypt(token.encode("ascii")).decode("utf-8")
    except (InvalidToken, ValueError, TypeError) as exc:
        raise ConteudoCifradoInvalido(
            "Conteúdo cifrado ilegível: verifique FIELD_ENCRYPTION_KEY."
        ) from exc


class TextoCriptografado(TypeDecorator[str]):
    """Coluna de texto cifrada na aplicação (RNF04).

    O atributo ORM expõe texto claro; o banco guarda apenas o token Fernet.
    """

    impl = Text
    cache_ok = True

    def process_bind_param(self, value: str | None, dialect) -> str | None:
        del dialect
        return criptografar(value)

    def process_result_value(self, value: str | None, dialect) -> str | None:
        del dialect
        return descriptografar(value)
