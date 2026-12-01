"""Configuração da aplicação, lida de variáveis de ambiente (12-factor).

Nenhum segredo real mora no código: o valor padrão de ``SECRET_KEY`` é um
marcador de desenvolvimento e a aplicação se recusa a iniciar com ele em
``APP_ENV=production``.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

#: Raiz do repositório (…/app/core/config.py → …/).
BASE_DIR = Path(__file__).resolve().parents[2]

APP_NAME = "IncluiTEA-Direitos"
APP_VERSION = "0.1.0"

#: Marcador público de desenvolvimento. Nunca é um segredo real.
DEV_SECRET_KEY = "dev-insecure-change-me"

Ambiente = Literal["development", "test", "production"]


class Settings(BaseSettings):
    """Configuração tipada, validada na inicialização do processo."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_env: Ambiente = "development"
    secret_key: str = DEV_SECRET_KEY
    #: Chave Fernet (base64, 32 bytes) para criptografia de campo (RNF04).
    #: Em produção é obrigatória; em desenvolvimento/teste é derivada de ``secret_key``.
    field_encryption_key: str | None = None
    #: SQLite por padrão (RNF10: funciona sem Docker); PostgreSQL 16 via ``DATABASE_URL``.
    database_url: str = f"sqlite:///{(BASE_DIR / 'instance' / 'app.db').as_posix()}"
    #: Diretório privado de uploads — fora de ``app/static``, portanto não é servido.
    upload_dir: Path = BASE_DIR / "instance" / "uploads"
    max_upload_mb: int = Field(default=5, ge=1, le=25)
    session_max_age: int = Field(default=3600, ge=300, le=86_400)

    session_cookie_name: str = "incluitea_session"
    #: ``None`` significa "decidir pela ambiente": Secure em produção, não em dev/test.
    session_cookie_secure: bool | None = None

    @field_validator("database_url")
    @classmethod
    def _normalizar_database_url(cls, valor: str) -> str:
        """Aceita URLs no formatoHeroku/psql e fixa o driver psycopg (v3)."""
        url = valor.strip()
        if not url:
            raise ValueError("DATABASE_URL não pode ser vazia.")
        for prefixo in ("postgres://", "postgresql://"):
            if url.startswith(prefixo):
                return "postgresql+psycopg://" + url[len(prefixo) :]
        return url

    @field_validator("secret_key")
    @classmethod
    def _sem_espacos(cls, valor: str) -> str:
        return valor.strip()

    @model_validator(mode="after")
    def _validar_producao(self) -> Settings:
        if self.is_production:
            if self.secret_key == DEV_SECRET_KEY or len(self.secret_key) < 32:
                raise ValueError(
                    "SECRET_KEY insegura para produção: defina uma chave aleatória com pelo menos "
                    '32 caracteres (python -c "import secrets; print(secrets.token_urlsafe(48))").'
                )
            if not self.cookie_secure:
                raise ValueError("SESSION_COOKIE_SECURE deve ser true quando APP_ENV=production.")
        return self

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def cookie_secure(self) -> bool:
        """Atributo ``Secure`` do cookie de sessão (RNF02)."""
        if self.session_cookie_secure is None:
            return self.is_production
        return self.session_cookie_secure

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    def preparar_diretorios(self) -> None:
        """Garante o diretório privado de uploads antes de a aplicação aceitar requests."""
        self.upload_dir.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Instância única por processo (``.env`` lido uma vez)."""
    return Settings()


settings = get_settings()
