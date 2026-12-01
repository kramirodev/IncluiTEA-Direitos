"""Jinja2 compartilhado, com filtros de apresentação em pt-BR.

Regra de formatação fica aqui (não nos templates) para ser testável sem HTTP.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from fastapi.templating import Jinja2Templates

APP_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = APP_DIR / "templates"

_ESPACO_INQUEBRavel = "\u00a0"


def formatar_moeda(valor: Any) -> str:
    """Formata em Real brasileiro: ``1234.5`` → ``"R$ 1.234,50"``.

    Entrada vazia ou não numérica devolve string vazia (o template decide o
    texto de ausência), evitando ``NaN`` na tela.
    """
    if valor is None or valor == "":
        return ""
    try:
        numero = Decimal(str(valor))
    except (InvalidOperation, ValueError, TypeError):
        return ""
    if not numero.is_finite():
        return ""
    texto = f"{numero:,.2f}"  # 1,234.50 (padrão en-US)
    texto = texto.replace(",", _ESPACO_INQUEBRavel).replace(".", ",")
    texto = texto.replace(_ESPACO_INQUEBRavel, ".")
    return f"R$ {texto}"


def formatar_data(valor: Any) -> str:
    """Formata data/hora como ``dd/mm/aaaa``. Aceita ``date``, ``datetime`` ou ISO ``str``."""
    if valor is None or valor == "":
        return ""
    if isinstance(valor, datetime):
        return valor.strftime("%d/%m/%Y")
    if isinstance(valor, date):
        return valor.strftime("%d/%m/%Y")
    if isinstance(valor, str):
        try:
            return date.fromisoformat(valor[:10]).strftime("%d/%m/%Y")
        except ValueError:
            return ""
    return ""


templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
templates.env.filters["moeda"] = formatar_moeda
templates.env.filters["data"] = formatar_data
