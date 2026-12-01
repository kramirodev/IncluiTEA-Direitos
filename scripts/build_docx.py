# -*- coding: utf-8 -*-
"""Monta o documento final da entrega IAS-1 em .docx (ABNT).

Lê os arquivos de docs/09-fichamento/ e gera docs/09-fichamento/IAS1_Fichamento.docx.
Uso: python scripts/build_docx.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "09-fichamento"
OUT = SRC / "IAS1_Fichamento.docx"

FONT = "Times New Roman"
TEXT_WIDTH = Cm(16.0)  # 21 - 3 - 2

PROJETO = (
    "IncluiTEA-Direitos — Assistente de Rastreio e Requerimento de "
    "Direitos Sociais e Terapias no SUS"
)
ARTIGO = (
    "Acesso a Terapias e Judicialização da Saúde: um instrumento digital "
    "de apoio a mães e cuidadores de crianças autistas em áreas periféricas"
)

FICHAS = [
    ("ficha-01.md", "3.1 Ficha 01 — Journal of Medical Internet Research (Zou et al., 2025)"),
    ("ficha-02.md", "3.2 Ficha 02 — PLOS Digital Health (Katakis et al., 2025)"),
    ("ficha-03.md", "3.3 Ficha 03 — Cadernos de Saúde Pública (Ribeiro et al., 2023)"),
    ("ficha-04.md", "3.4 Ficha 04 — Revista Direito GV (Rodrigues; Oliveira, 2022)"),
    ("ficha-05.md", "3.5 Ficha 05 — W3C, Web Content Accessibility Guidelines (WCAG) 2.2"),
    ("ficha-06.md", "3.6 Ficha 06 — Ipea, Texto para Discussão n. 3071 (Souza; Osório, 2024)"),
]

# ---------------------------------------------------------------- utilidades XML


def _strip_theme_fonts(rpr):
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.insert(0, fonts)
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        fonts.set(qn("w:" + attr), FONT)
    for attr in ("asciiTheme", "hAnsiTheme", "cstheme", "eastAsiaTheme"):
        key = qn("w:" + attr)
        if fonts.get(key) is not None:
            del fonts.attrib[key]


def _force_black(rpr):
    color = rpr.find(qn("w:color"))
    if color is None:
        color = OxmlElement("w:color")
        rpr.append(color)
    color.set(qn("w:val"), "000000")
    for attr in ("themeColor", "themeShade", "themeTint"):
        key = qn("w:" + attr)
        if color.get(key) is not None:
            del color.attrib[key]


def force_style_font(style, size=12, bold=False, italic=False, color="000000"):
    style.font.name = FONT
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = italic
    style.font.color.rgb = RGBColor.from_string(color)
    rpr = style.element.get_or_add_rPr()
    _strip_theme_fonts(rpr)
    _force_black(rpr)
    # remove realce e sublinhado herdados (estilos de título do template)
    for tag in ("w:highlight", "w:u"):
        el = rpr.find(qn(tag))
        if el is not None:
            rpr.remove(el)


def shade_cell(cell, fill="D9D9D9"):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcpr.append(shd)


def repeat_header(row):
    trpr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trpr.append(el)


def cant_split(row):
    trpr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    trpr.append(el)


def add_field(paragraph, instr, placeholder=""):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    run._r.append(begin)

    run = paragraph.add_run()
    instr_el = OxmlElement("w:instrText")
    instr_el.set(qn("xml:space"), "preserve")
    instr_el.text = f" {instr} "
    run._r.append(instr_el)

    run = paragraph.add_run()
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    run._r.append(sep)

    if placeholder:
        run = paragraph.add_run(placeholder)

    run = paragraph.add_run()
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(end)


def set_update_fields(doc):
    settings = doc.settings.element
    el = settings.find(qn("w:updateFields"))
    if el is None:
        el = OxmlElement("w:updateFields")
        settings.append(el)
    el.set(qn("w:val"), "true")


# ---------------------------------------------------------------- execução


class Builder:
    def __init__(self):
        self.doc = Document()
        self._setup_page()
        self._setup_styles()

    # ------------------------------------------------------------ página/estilos
    def _setup_page(self):
        sec = self.doc.sections[0]
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(3.0)
        sec.left_margin = Cm(3.0)
        sec.right_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.header_distance = Cm(1.5)
        sec.footer_distance = Cm(1.0)
        sec.different_first_page_header_footer = True

        # rodapé com número de página (some na capa, aparece da 2ª página em diante)
        footer = sec.footer
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        add_field(p, "PAGE", "2")
        for run in p.runs:
            run.font.name = FONT
            run.font.size = Pt(12)
            _strip_theme_fonts(run._r.get_or_add_rPr())

        first = sec.first_page_footer
        fp = first.paragraphs[0]
        fp.text = ""

    def _setup_styles(self):
        normal = self.doc.styles["Normal"]
        force_style_font(normal)
        normal.font.color.rgb = RGBColor(0, 0, 0)
        pf = normal.paragraph_format
        pf.line_spacing = 1.5
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf.first_line_indent = Cm(1.25)
        pf.widow_control = True

        # sumário (gerado pelo Word) herda a fonte do corpo
        for level in (1, 2, 3):
            self._toc_style(f"toc {level}", f"Sumrio{level}")
            self._toc_style(f"TOC {level}", f"TOC{level}")

        self._default_fonts()

        for name in ("Heading 1", "Heading 2", "Heading 3"):
            st = self.doc.styles[name]
            force_style_font(st, size=12, bold=True)
            hpf = st.paragraph_format
            hpf.first_line_indent = Cm(0)
            hpf.left_indent = Cm(0)
            hpf.alignment = WD_ALIGN_PARAGRAPH.LEFT
            hpf.line_spacing = 1.5
            hpf.space_before = Pt(18 if name == "Heading 1" else 12)
            hpf.space_after = Pt(12 if name == "Heading 1" else 6)
            hpf.keep_with_next = True

    def _toc_style(self, name, style_id):
        for st in self.doc.styles:
            if st.element.get(qn("w:styleId")) == style_id:
                break
        else:
            try:
                st = self.doc.styles[name]
            except KeyError:
                st = self.doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
                st.base_style = self.doc.styles["Normal"]
            st.element.set(qn("w:styleId"), style_id)
        force_style_font(st, size=12, bold=False)
        pf = st.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.line_spacing = 1.5
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        return st

    def _default_fonts(self):
        styles_el = self.doc.styles.element
        rpr = styles_el.find(qn("w:docDefaults"))
        if rpr is None:
            return
        rpr_default = rpr.find(qn("w:rPrDefault"))
        if rpr_default is None:
            return
        run_props = rpr_default.find(qn("w:rPr"))
        if run_props is None:
            return
        _strip_theme_fonts(run_props)
        _force_black(run_props)

    # ------------------------------------------------------------ primitivas
    def para(
        self,
        text="",
        *,
        style=None,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
        size=12,
        bold=False,
        italic=False,
        first_indent=Cm(1.25),
        left_indent=Cm(0),
        line_spacing=1.5,
        before=0,
        after=0,
        page_break=False,
        keep_next=False,
    ):
        p = self.doc.add_paragraph(style=style)
        pf = p.paragraph_format
        pf.alignment = align
        pf.first_line_indent = first_indent
        pf.left_indent = left_indent
        pf.line_spacing = line_spacing
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        pf.keep_with_next = keep_next
        pf.page_break_before = page_break
        if text:
            self._runs(p, text, size=size, bold=bold, italic=italic)
        return p

    def _runs(self, p, text, size=12, bold=False, italic=False):
        # remove referências a artefatos internos de projeto/produção
        text = text.replace("PROMPT_MESTRE", "escopo do projeto")
        for chunk, is_bold, is_italic in parse_inline(text):
            run = p.add_run(chunk)
            run.font.name = FONT
            run.font.size = Pt(size)
            run.bold = bool(is_bold or bold)
            run.italic = bool(is_italic or italic)
            _strip_theme_fonts(run._r.get_or_add_rPr())

    def heading(self, text, level, *, page_break=False, upper=False):
        if upper:
            text = text.upper()
        p = self.doc.add_paragraph(style=f"Heading {level}")
        p.paragraph_format.page_break_before = page_break
        run = p.add_run(text)
        run.font.name = FONT
        run.font.size = Pt(12)
        run.bold = True
        run.italic = False
        _strip_theme_fonts(run._r.get_or_add_rPr())
        return p

    # ------------------------------------------------------------ tabelas
    def table(self, rows):
        header, body = rows[0], rows[1:]
        ncols = len(header)
        table = self.doc.add_table(rows=0, cols=ncols)
        table.style = "Table Grid"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        tblPr = table._tbl.tblPr
        tblW = OxmlElement("w:tblW")
        tblW.set(qn("w:type"), "dxa")
        tblW.set(qn("w:w"), str(int(16 / 2.54 * 1440)))
        tblPr.append(tblW)
        layout = OxmlElement("w:tblLayout")
        layout.set(qn("w:type"), "fixed")
        tblPr.append(layout)

        widths = column_widths(ncols)

        def fill(row_cells, values, bold=False):
            for idx, (cell, value) in enumerate(zip(row_cells, values)):
                cell.width = widths[idx]
                cell.vertical_alignment = 1  # top
                p = cell.paragraphs[0]
                pf = p.paragraph_format
                pf.first_line_indent = Cm(0)
                pf.left_indent = Cm(0)
                pf.space_before = Pt(1)
                pf.space_after = Pt(1)
                pf.line_spacing = 1.0
                pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
                pieces = value.replace("/", "/\u200b").split("<br>")
                for j, piece in enumerate(pieces):
                    if j:
                        br_run = p.add_run()
                        br_run.add_break(WD_BREAK.LINE)
                    self._runs(p, piece.strip(), size=9, bold=bold)

        hrow = table.add_row()
        cant_split(hrow)
        repeat_header(hrow)
        header = [h.replace("/", "/\u200b") for h in header]
        fill(hrow.cells, header, bold=True)
        for cell in hrow.cells:
            shade_cell(cell)

        for values in body:
            row = table.add_row()
            cant_split(row)
            fill(row.cells, values)

        for idx, w in enumerate(widths):
            table.columns[idx].width = w
        self.para("", size=6, before=0, after=0, first_indent=Cm(0))
        return table

    # ------------------------------------------------------------ markdown
    def render(self, md_text, *, h1_transform=None, h2_transform=None,
               h3_transform=None, drop_h1=False, refs=False):
        lines = md_text.splitlines()
        i, n = 0, len(lines)
        first_par = True
        while i < n:
            raw = lines[i].rstrip()
            s = raw.strip()
            if not s:
                i += 1
                continue
            if re.fullmatch(r"-{3,}|\*{3,}|_{3,}", s):
                i += 1
                continue

            if s.startswith("#"):
                level = len(s) - len(s.lstrip("#"))
                text = s[level:].strip()
                if level == 1 and drop_h1:
                    i += 1
                    continue
                fn = {1: h1_transform, 2: h2_transform, 3: h3_transform}.get(level)
                if fn:
                    text, level, action = fn(text, level)
                    if action == "skip":
                        i += 1
                        continue
                if level == 1:
                    self.heading(text, 1, upper=True)
                elif level == 2:
                    self.heading(text, 2)
                else:
                    self.heading(text, 3)
                    if text.strip().lower().startswith("referência abnt"):
                        self._ref_next = True
                first_par = False
                i += 1
                continue

            if s.startswith("|"):
                block = []
                while i < n and lines[i].strip().startswith("|"):
                    block.append(lines[i].strip())
                    i += 1
                rows = parse_table(block)
                if rows:
                    self.table(rows)
                first_par = False
                continue

            if s.startswith(">"):
                while i < n and lines[i].strip().startswith(">"):
                    text = lines[i].strip()[1:].strip()
                    i += 1
                    if not text:
                        continue
                    self.para(
                        text,
                        size=10,
                        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                        first_indent=Cm(0),
                        left_indent=Cm(4.0),
                        line_spacing=1.0,
                        before=4,
                        after=4,
                    )
                first_par = False
                continue

            if re.match(r"^[-*+]\s+", s):
                text = re.sub(r"^[-*+]\s+", "", s)
                p = self.para(
                    text,
                    style="List Bullet",
                    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                    size=12,
                    first_indent=Cm(-0.5),
                    left_indent=Cm(1.25),
                    before=0,
                    after=0,
                )
                for run in p.runs:
                    run.font.name = FONT
                    run.font.size = Pt(12)
                first_par = False
                i += 1
                continue

            # parágrafo comum: linhas consecutivas formam um bloco de campos
            block = [s]
            i += 1
            while i < n:
                nxt = lines[i].strip()
                if not nxt or nxt.startswith(("#", "|", ">")) or re.match(r"^[-*+]\s+", nxt):
                    break
                block.append(nxt)
                i += 1
            if len(block) > 1:
                p = self.para(
                    "",
                    align=WD_ALIGN_PARAGRAPH.LEFT,
                    first_indent=Cm(0),
                    line_spacing=1.5,
                    before=0,
                    after=6,
                )
                for j, line in enumerate(block):
                    if j:
                        p.add_run().add_break(WD_BREAK.LINE)
                    self._runs(p, line)
                first_par = False
                continue
            text = block[0]

            if re.match(r"^\*\*(?:Tabela|Quadro)\s+\d+", text):
                self.para(
                    text,
                    size=10,
                    bold=True,
                    align=WD_ALIGN_PARAGRAPH.LEFT,
                    first_indent=Cm(0),
                    line_spacing=1.0,
                    before=6,
                    after=2,
                    keep_next=True,
                )
                first_par = False
                continue

            if text.startswith("Fonte:"):
                # nota de fonte logo abaixo da tabela/quadro
                self.para(
                    text,
                    size=9,
                    align=WD_ALIGN_PARAGRAPH.LEFT,
                    first_indent=Cm(0),
                    line_spacing=1.0,
                    before=4,
                    after=12,
                )
                first_par = False
                continue

            is_ref = text.lstrip("*").startswith("Referência ABNT") or getattr(
                self, "_ref_next", False
            )
            if is_ref:
                self._ref_next = False

            if refs:
                self.para(
                    text,
                    align=WD_ALIGN_PARAGRAPH.LEFT,
                    first_indent=Cm(0),
                    line_spacing=1.0,
                    before=0,
                    after=12,
                )
                first_par = False
                continue

            if is_ref:
                self.para(text, align=WD_ALIGN_PARAGRAPH.LEFT)
            else:
                self.para(text)
            first_par = False

    # ------------------------------------------------------------ montagem
    def capa(self, autor=""):
        for _ in range(5):
            self.para("", align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=Cm(0))

        self.para(
            PROJETO,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            size=16,
            bold=True,
            first_indent=Cm(0),
            line_spacing=1.5,
            after=18,
        )
        self.para(
            ARTIGO,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            size=12,
            bold=True,
            first_indent=Cm(0),
            line_spacing=1.5,
            after=48,
        )
        self.para(
            "Disciplina: IAS-1",
            align=WD_ALIGN_PARAGRAPH.CENTER,
            size=12,
            first_indent=Cm(0),
            after=6,
        )
        self.para(
            f"Autor: {autor}" if autor else "Autor: ______________________________________",
            align=WD_ALIGN_PARAGRAPH.CENTER,
            size=12,
            first_indent=Cm(0),
            after=6,
        )
        for _ in range(6):
            self.para("", align=WD_ALIGN_PARAGRAPH.CENTER, first_indent=Cm(0))
        self.para(
            "Dezembro de 2026",
            align=WD_ALIGN_PARAGRAPH.CENTER,
            size=12,
            first_indent=Cm(0),
        )

    def sumario(self):
        self.para(
            "SUMÁRIO",
            align=WD_ALIGN_PARAGRAPH.CENTER,
            size=12,
            bold=True,
            first_indent=Cm(0),
            before=0,
            after=18,
            page_break=True,
        )
        p = self.doc.add_paragraph()
        pf = p.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.line_spacing = 1.5
        add_field(
            p,
            'TOC \\o "1-2" \\h \\z \\u',
            "Sumário: clique sobre este campo e pressione F9 para gerar a lista de seções.",
        )
        for run in p.runs:
            run.font.name = FONT
            run.font.size = Pt(12)
            _strip_theme_fonts(run._r.get_or_add_rPr())

    def build(self):
        ident = read("00-identificacao.md")
        self.capa(parse_autor(ident))
        self.sumario()

        # 1 IDENTIFICAÇÃO
        self.heading("1 IDENTIFICAÇÃO", 1, page_break=True, upper=True)
        self.render(ident, drop_h1=True, h1_transform=lambda t, l: (t, l, "skip"))

        # 2 METODOLOGIA DO LEVANTAMENTO
        self.heading("2 METODOLOGIA DO LEVANTAMENTO", 1, page_break=True, upper=True)
        self.render(read("01-metodologia-levantamento.md"), drop_h1=True)

        # 3 FICHAMENTO BIBLIOGRÁFICO
        self.heading("3 FICHAMENTO BIBLIOGRÁFICO", 1, page_break=True, upper=True)
        self.para(
            "As seis fichas seguem o mesmo padrão de campos: referência ABNT, tipo de "
            "estudo, pergunta do estudo, território e população, método e métricas, "
            "principais achados, limitações declaradas, citações diretas, aderência ao "
            "projeto e força da evidência. Cada ficha começa em página nova."
        )
        for idx, (arquivo, titulo) in enumerate(FICHAS):
            self.ficha(arquivo, titulo, page_break=idx > 0)

        # 4 ANÁLISE CRÍTICA
        self.heading("4 ANÁLISE CRÍTICA", 1, page_break=True, upper=True)
        self.render(
            read("analise-critica.md"),
            drop_h1=True,
            h2_transform=analise_h2,
            h3_transform=analise_h3,
        )

        # 5 MATRIZ DE ADERÊNCIA
        self.heading("5 MATRIZ DE ADERÊNCIA", 1, page_break=True, upper=True)
        self.render(read("matriz.md"), drop_h1=True)

        # 6 REFERÊNCIAS
        self.heading("6 REFERÊNCIAS", 1, page_break=True, upper=True)
        self.referencias(read("referencias.md"))

        self.doc.core_properties.title = "IAS-1 — Fichamento bibliográfico"
        self.doc.core_properties.subject = ARTIGO
        self.doc.core_properties.author = ""
        self.doc.core_properties.comments = ""
        set_update_fields(self.doc)
        return self.doc

    def ficha(self, arquivo, titulo, page_break=True):
        md = read(arquivo)
        self.heading(titulo, 2, page_break=page_break)
        self.render(
            md,
            drop_h1=True,
            h2_transform=lambda t, l: (t.strip(), 3, "keep"),
        )

    def referencias(self, md):
        lines = [l.strip() for l in md.splitlines()]
        blocks = []
        cur = []
        for line in lines:
            if not line or re.fullmatch(r"-{3,}", line):
                if cur:
                    blocks.append(" ".join(cur))
                    cur = []
                continue
            if line.startswith("#"):
                continue
            cur.append(line)
        if cur:
            blocks.append(" ".join(cur))

        corpo = True
        for block in blocks:
            if corpo and is_reference(block):
                corpo = False
            if corpo:
                # notas iniciais da seção: texto corrido normal
                self.para(block)
            else:
                self.para(
                    block,
                    align=WD_ALIGN_PARAGRAPH.LEFT,
                    first_indent=Cm(0),
                    line_spacing=1.0,
                    before=0,
                    after=12,
                )


# ---------------------------------------------------------------- parsing


def read(name):
    return (SRC / name).read_text(encoding="utf-8-sig")


def parse_inline(text):
    """Devolve [(texto, negrito, italico)] sem marcadores markdown."""
    text = text.replace("`", "").replace("->", "\u2192")
    out = []
    pattern = re.compile(r"(\*\*.+?\*\*|\*[^*\n]+?\*)")
    pos = 0
    for m in pattern.finditer(text):
        if m.start() > pos:
            out.append((text[pos:m.start()], False, False))
        token = m.group(0)
        if token.startswith("**") or token.startswith("__"):
            inner = token[2:-2]
            out.append((strip_inner(inner), True, False))
        else:
            inner = token[1:-1]
            out.append((strip_inner(inner), False, True))
        pos = m.end()
    if pos < len(text):
        out.append((text[pos:], False, False))
    return [x for x in out if x[0]]


def strip_inner(inner):
    return inner.replace("**", "").replace("__", "").strip()


def parse_table(block):
    rows = []
    for idx, line in enumerate(block):
        if idx == 1 and re.fullmatch(r"\|[\s:\-\|]+\|", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        rows.append(cells)
    if not rows:
        return rows
    ncols = max(len(r) for r in rows)
    rows = [r + [""] * (ncols - len(r)) for r in rows]
    return rows


def column_widths(ncols):
    if ncols == 2:
        return [Cm(4.0), Cm(12.0)]
    if ncols == 3:
        return [Cm(3.4), Cm(4.6), Cm(8.0)]
    if ncols == 6:
        return [Cm(1.9), Cm(4.0), Cm(2.6), Cm(2.8), Cm(2.8), Cm(1.9)]
    total = 16.0
    return [Cm(total / ncols)] * ncols


def parse_autor(ident_md):
    """Lê o campo **Autor:** da identificação para repetir na capa."""
    m = re.search(r"\*\*Autor:\*\*\s*(.+)", ident_md)
    if not m:
        return ""
    autor = m.group(1).replace("**", "").strip()
    if not autor or set(autor) <= {"_", "-", "."}:
        return ""
    return autor


def is_reference(block):
    """Entrada ABNT começa por sobrenome em caixa alta (BRASIL., KATAKIS, ...)."""
    parts = block.split()
    if not parts:
        return False
    token = parts[0].strip(".,;:")
    return len(token) > 1 and token.isupper()


def analise_h2(text, level):
    t = text.strip()
    if re.match(r"^Viabilidade$", t, re.I):
        return ("4.4 Viabilidade", 2, "keep")
    return (t, 2, "keep")


def analise_h3(text, level):
    return (text.strip(), 3, "keep")


def fix_theme(path):
    """Troca as fontes do tema por Times New Roman (afeta estilos gerados pelo Word)."""
    import os
    import shutil
    import zipfile

    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if re.match(r"word/theme/theme\d+\.xml$", item.filename):
                txt = data.decode("utf-8")
                txt = re.sub(
                    r'(<a:majorFont>.*?<a:latin typeface=")[^"]*(")',
                    r"\1Times New Roman\2",
                    txt,
                    count=1,
                    flags=re.S,
                )
                txt = re.sub(
                    r'(<a:minorFont>.*?<a:latin typeface=")[^"]*(")',
                    r"\1Times New Roman\2",
                    txt,
                    count=1,
                    flags=re.S,
                )
                data = txt.encode("utf-8")
            zout.writestr(item, data)
    shutil.move(tmp, path)


def main():
    builder = Builder()
    doc = builder.build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    fix_theme(OUT)
    print(f"gerado: {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
