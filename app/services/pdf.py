"""Geração do PDF de checklist e declaração (RN05, RN06, RN12, D10).

O PDF guarda o snapshot da versão da regra e do modelo aplicado. Nunca inclui
nome completo, CPF ou CID: a declaração é um modelo para preenchimento e
assinatura (ADR-002 D10).
"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from io import BytesIO
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import Declaracao, EventoRequerimento, Requerimento, TipoEvento, Usuario
from app.services.elegibilidade import ErroRequerimento, checklist_completo

AZUL = colors.HexColor("#035350")
AREIA = colors.HexColor("#F1EDE5")
TEXTO = colors.HexColor("#241C17")
LINHA = colors.HexColor("#DCD7CD")


def _estilos():
    base = getSampleStyleSheet()
    return {
        "titulo": ParagraphStyle(
            "titulo", parent=base["Title"], fontName="Helvetica-Bold", fontSize=18,
            leading=22, textColor=AZUL, alignment=0, spaceAfter=2,
        ),
        "sub": ParagraphStyle(
            "sub", parent=base["Normal"], fontName="Helvetica", fontSize=10,
            leading=14, textColor=colors.HexColor("#594F47"),
        ),
        "h2": ParagraphStyle(
            "h2", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=11.5,
            leading=15, textColor=AZUL, spaceBefore=14, spaceAfter=6,
        ),
        "corpo": ParagraphStyle(
            "corpo", parent=base["Normal"], fontName="Helvetica", fontSize=10,
            leading=15, textColor=TEXTO,
        ),
        "pequeno": ParagraphStyle(
            "pequeno", parent=base["Normal"], fontName="Helvetica", fontSize=8,
            leading=11, textColor=colors.HexColor("#594F47"),
        ),
    }


def _rodape(pdf: canvas.Canvas, doc) -> None:
    pdf.saveState()
    pdf.setStrokeColor(LINHA)
    pdf.setLineWidth(0.5)
    pdf.line(20 * mm, 18 * mm, 190 * mm, 18 * mm)
    pdf.setFont("Helvetica", 7.5)
    pdf.setFillColor(colors.HexColor("#594F47"))
    pdf.drawString(
        20 * mm, 13 * mm,
        "Documento orientativo. Não substitui laudo, perícia ou orientação jurídica.",
    )
    pdf.drawRightString(190 * mm, 13 * mm, f"Página {doc.page}")
    pdf.restoreState()


def _tabela(dados: list[list[str]], larguras: list[float], cabecalho: bool) -> Table:
    tabela = Table(dados, colWidths=larguras, repeatRows=1 if cabecalho else 0)
    estilo = [
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TEXTCOLOR", (0, 0), (-1, -1), TEXTO),
        ("GRID", (0, 0), (-1, -1), 0.4, LINHA),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    if cabecalho:
        estilo += [
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("BACKGROUND", (0, 0), (-1, 0), AZUL),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ]
    else:
        estilo += [
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("TEXTCOLOR", (0, 0), (0, -1), AZUL),
            ("BACKGROUND", (0, 0), (0, -1), AREIA),
        ]
    tabela.setStyle(TableStyle(estilo))
    return tabela


def _gerar_bytes(requerimento: Requerimento) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
        topMargin=18 * mm, bottomMargin=24 * mm,
        title=f"Checklist — {requerimento.beneficio.nome}",
        author="IncluiTEA-Direitos",
    )
    s = _estilos()
    historia = [
        Paragraph("Checklist e declaração", s["titulo"]),
        Paragraph(
            f"{requerimento.beneficio.nome} · {requerimento.beneficio.orgao}", s["sub"]
        ),
        Spacer(1, 4 * mm),
    ]

    dados = [
        ["Criança", f"Iniciais {requerimento.crianca.iniciais}"],
        ["Município", requerimento.familia.municipio],
        ["Versão da regra", f"v{requerimento.versao_regra.numero}"],
        ["Emitido em", datetime.now().strftime("%d/%m/%Y %H:%M")],
    ]
    historia.append(_tabela(dados, [45 * mm, 120 * mm], cabecalho=False))

    historia.append(Paragraph("1. Documentos", s["h2"]))
    linhas = [["#", "Documento", "Obrigatório", "Situação"]]
    for indice, item in enumerate(requerimento.itens_checklist, start=1):
        linhas.append([
            str(indice), item.descricao,
            "Sim" if item.obrigatorio else "Não",
            "Anexado" if item.concluido() else "Pendente",
        ])
    historia.append(_tabela(linhas, [10 * mm, 90 * mm, 28 * mm, 37 * mm], cabecalho=True))

    historia.append(Paragraph("2. Declaração", s["h2"]))
    historia.append(Paragraph(
        "Declaro, para os fins de instrução do requerimento acima identificado, que as "
        "informações prestadas são verdadeiras e que os documentos apresentados correspondem "
        "ao original. Estou ciente de que a concessão depende da análise do órgão competente e "
        "do cumprimento dos requisitos legais vigentes na data do protocolo.", s["corpo"]
    ))
    historia.append(Spacer(1, 14 * mm))
    historia.append(Paragraph("_______________________________________________", s["corpo"]))
    historia.append(Paragraph("Assinatura do responsável legal", s["pequeno"]))
    historia.append(Spacer(1, 8 * mm))
    historia.append(Paragraph(
        "Em caso de indeferimento, peça a decisão por escrito e procure a Defensoria Pública "
        "ou o Ministério Público. Este documento não garante deferimento.", s["pequeno"]
    ))

    doc.build(historia, onFirstPage=_rodape, onLaterPages=_rodape)
    return buffer.getvalue()


def gerar_declaracao(
    db: Session, *, usuario: Usuario, requerimento: Requerimento
) -> Declaracao:
    """Gera, grava e registra o PDF; exige checklist completo (RN05)."""
    if not checklist_completo(requerimento):
        raise ErroRequerimento("Anexe todos os documentos obrigatórios antes de gerar o PDF.")

    conteudo = _gerar_bytes(requerimento)
    settings = get_settings()
    destino = Path(settings.upload_dir).parent / "declaracoes"
    destino.mkdir(parents=True, exist_ok=True)
    nome = f"{uuid.uuid4().hex}.pdf"
    caminho = destino / nome
    caminho.write_bytes(conteudo)

    declaracao = Declaracao(
        requerimento_id=requerimento.id,
        versao_regra_id=requerimento.versao_regra_id,
        caminho_arquivo=str(caminho),
        hash_arquivo=hashlib.sha256(conteudo).hexdigest(),
        gerado_por_id=usuario.id,
    )
    db.add(declaracao)
    db.add(
        EventoRequerimento(
            requerimento_id=requerimento.id,
            tipo=TipoEvento.EMISSAO_PDF,
            status_novo=requerimento.status,
            usuario_id=usuario.id,
        )
    )
    db.commit()
    db.refresh(declaracao)
    return declaracao


def ler_pdf(declaracao: Declaracao) -> bytes:
    return Path(declaracao.caminho_arquivo).read_bytes()
