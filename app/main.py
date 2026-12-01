"""Ponto de entrada da aplicação IncluiTEA-Direitos.

Monta middleware de sessão (cookie HttpOnly/SameSite=Lax — RNF02), arquivos
estáticos, rotas de infraestrutura e o tratamento genérico de erro sem stack
trace para o usuário final.
"""

from __future__ import annotations

import logging
import re
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
from starlette.staticfiles import StaticFiles

from app.core.config import APP_NAME, APP_VERSION, Settings, get_settings
from app.core.crypto import verificar_configuracao_criptografia
from app.core.security import SESSION_PAPEL, SESSION_USER_ID
from app.core.templates import APP_DIR
from app.routers import admin, auth, documentos, familia, health, requerimentos

logger = logging.getLogger(__name__)

STATIC_DIR = APP_DIR / "static"

_ID_REQUISICAO_VALIDO = re.compile(r"^[A-Za-z0-9._-]{8,64}$")


def _identificador_de_requisicao(request: Request) -> str:
    """Correlaciona log e resposta (RNF12) sem carregar PII."""
    recebido = request.headers.get("X-Request-ID", "")
    if _ID_REQUISICAO_VALIDO.match(recebido):
        return recebido
    return uuid.uuid4().hex


def create_app(config: Settings | None = None) -> FastAPI:
    """Fábrica da aplicação (facilita testes e múltiplos ambientes)."""
    settings = config or get_settings()
    settings.preparar_diretorios()
    # RNF04: em produção, subir sem FIELD_ENCRYPTION_KEY é falha de configuração.
    verificar_configuracao_criptografia(settings)

    app = FastAPI(
        title=APP_NAME,
        version=APP_VERSION,
        docs_url=None if settings.is_production else "/docs",
        redoc_url=None,
        openapi_url=None if settings.is_production else "/openapi.json",
    )

    # Sessão assinada por itsdangerous: HttpOnly sempre; Secure em produção.
    # (adicionada depois do middleware de requisição para rodar por fora dele)

    @app.middleware("http")
    async def _middleware_requisicao(request: Request, call_next):
        request_id = _identificador_de_requisicao(request)
        request.state.request_id = request_id

        # ADMIN não acessa área de família (RN17): redireciona para /admin.
        if request.session.get(SESSION_PAPEL) == "ADMIN":
            caminho = request.url.path
            if caminho == "/painel" or caminho.startswith(
                ("/familia", "/documentos", "/historico", "/criancas", "/requerimentos")
            ):
                return RedirectResponse("/admin", status_code=303)

        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("Referrer-Policy", "same-origin")
        return response

    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.secret_key,
        session_cookie=settings.session_cookie_name,
        max_age=settings.session_max_age,
        same_site="lax",
        https_only=settings.cookie_secure,
        path="/",
    )

    STATIC_DIR.mkdir(parents=True, exist_ok=True)
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(familia.router)
    app.include_router(documentos.router)
    app.include_router(requerimentos.router)
    app.include_router(admin.router)

    @app.get("/", include_in_schema=False)
    def raiz(request: Request) -> RedirectResponse:
        destino = "/painel" if request.session.get(SESSION_USER_ID) else "/entrar"
        return RedirectResponse(destino, status_code=303)

    @app.exception_handler(Exception)
    async def _erro_nao_tratado(request: Request, exc: Exception) -> JSONResponse:
        # Log com método/rota e identificador; nenhuma PII nem detalhe interno na resposta.
        logger.exception(
            "Erro não tratado (request_id=%s, %s %s)",
            getattr(request.state, "request_id", "-"),
            request.method,
            request.url.path,
        )
        return JSONResponse(
            status_code=500,
            content={"erro": "Erro interno. Tente novamente em instantes."},
        )

    return app


app = create_app()
