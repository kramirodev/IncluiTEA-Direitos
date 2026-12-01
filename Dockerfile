# Imagem da aplicação IncluiTEA-Direitos (FastAPI + Jinja2 + HTMX).
# Build: docker compose build   |   Execução: docker compose up
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /srv/app

# Só o necessário para instalar o pacote; docs/ e legacy/ não entram na imagem.
COPY pyproject.toml README.md ./
COPY app ./app
COPY migrations ./migrations
COPY seeds ./seeds

RUN python -m pip install --upgrade pip \
    && python -m pip install .

# Diretórios graváveis (instance/ recebe o SQLite local e os uploads privados).
RUN useradd --create-home --uid 1000 incluitea \
    && mkdir -p /srv/app/instance/uploads \
    && chown -R incluitea:incluitea /srv/app

USER incluitea

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import sys, urllib.request; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3).status == 200 else 1)"]

# Aplica as migrations pendentes e sobe o servidor. O serviço db sobe antes (depends_on healthy).
CMD ["sh", "-c", "alembic -c migrations/alembic.ini upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
