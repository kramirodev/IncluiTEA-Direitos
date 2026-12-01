"""Monta o artigo completo em .docx a partir de docs/ e da prosa autoral."""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

RAIZ = Path(__file__).resolve().parent.parent
DOCS = RAIZ / "docs"
SAIDA = DOCS / "10-artigo" / "IAS_Artigo_Completo.docx"

_FIG = {"n": 0, "ultimo": "Diagrama"}

TITULO = (
    "ACESSO A TERAPIAS E JUDICIALIZAÇÃO DA SAÚDE: UM INSTRUMENTO DIGITAL DE APOIO A "
    "MÃES E CUIDADORES DE CRIANÇAS AUTISTAS EM ÁREAS PERIFÉRICAS"
)
AUTOR = "KAUÃ RAMIRO OLIVEIRA"

RESUMO = (
    "O direito à saúde e à assistência social está previsto na Constituição de 1988 e em leis "
    "específicas, mas o acesso de famílias de crianças com Transtorno do Espectro Autista (TEA) "
    "depende de informação sobre documentos, órgãos, prazos e consequências do indeferimento. "
    "Este trabalho descreve o IncluiTEA-Direitos, instrumento digital que organiza o requerimento "
    "de terapias no SUS, Passe Livre e Benefício de Prestação Continuada (BPC). A pesquisa é "
    "aplicada, de abordagem qualitativa, com desenvolvimento guiado por Kanban e modelagem em "
    "regras de negócio, requisitos, casos de uso, classes, atividades, BPMN e DER. O protótipo foi "
    "construído em Python, FastAPI e PostgreSQL, com autenticação, minimização de dados sensíveis "
    "e motor de elegibilidade versionado. Os resultados incluem 19 regras de negócio, 18 requisitos "
    "funcionais, 12 não funcionais, 17 tabelas e um fluxo funcional até a emissão do checklist em "
    "PDF. A contribuição é tornar explícito o caminho entre o laudo e o benefício, sem substituir "
    "laudo, perícia ou orientação jurídica."
)

ABSTRACT = (
    "The right to health and social assistance is established by the 1988 Brazilian Constitution "
    "and specific laws, yet access for families of children with Autism Spectrum Disorder (ASD) "
    "depends on information about documents, agencies, deadlines and the consequences of denial. "
    "This paper describes IncluiTEA-Direitos, a digital instrument that organizes applications for "
    "SUS therapies, free public transport and the BPC disability benefit. The research is applied "
    "and qualitative, guided by Kanban and modelled through business rules, requirements, use cases, "
    "class, activity, BPMN and ER diagrams. The prototype uses Python, FastAPI and PostgreSQL, with "
    "authentication, data minimisation and a versioned eligibility engine. Results include 19 "
    "business rules, 18 functional and 12 non-functional requirements, 17 tables and a working flow "
    "up to PDF checklist generation. The contribution is to make the path from medical report to "
    "benefit explicit, without replacing diagnosis, assessment or legal advice."
)

PALAVRAS = "Transtorno do Espectro Autista; acesso à saúde; judicialização; BPC; software público."
KEYWORDS = "Autism Spectrum Disorder; access to health; judicialization; social benefits; public software."

INTRODUCAO = [
    "A Constituição de 1988 faz da saúde direito de todos e dever do Estado (art. 196), inclui a "
    "assistência social entre os deveres de proteção (art. 203) e impõe prioridade absoluta à criança "
    "(art. 227). A Lei nº 12.764/2012 equipara a pessoa com TEA à pessoa com deficiência e a Lei nº "
    "13.146/2015 reforça acessibilidade e não discriminação. O direito, portanto, existe no plano "
    "normativo. O que falha é a implementação.",
    "O obstáculo raramente é apenas a ausência do direito. É a assimetria de informação: quais "
    "documentos são exigidos, em qual órgão protocolar, em qual ordem, com qual prazo e o que fazer "
    "diante de um indeferimento. Laudos se perdem, exigências são cumpridas pela metade e o "
    "atendimento depende do conhecimento prévio de cada família.",
    "Quando a informação falta, o acesso migra para o Judiciário. Estudo sobre a atuação do "
    "Ministério Público de São Paulo mostra 14.840 procedimentos na área da saúde e 53% das ações "
    "civis públicas voltadas a interesses individuais (RODRIGUES; OLIVEIRA, 2022). A judicialização "
    "resolve casos isolados, mas convive com fila, custo e desigualdade de acesso à própria Justiça.",
    "A dimensão territorial agrava o quadro. Sete dos oito estados avaliados ficaram na faixa "
    "intermediária de implantação da Rede de Cuidados à Pessoa com Deficiência, sem contratualização "
    "em grau avançado em nenhum deles (RIBEIRO et al., 2023). No CadÚnico, quase 3 milhões de famílias "
    "atendiam ao critério de renda e apenas cerca de 660 mil estavam habilitadas, por travas "
    "administrativas (SOUZA; OSÓRIO, 2024). O Rio de Janeiro concentra quase 40% da pobreza excedente "
    "do país.",
    "O recorte deste trabalho é a família de baixa renda, em periferia urbana, com baixo letramento "
    "digital e acesso a celular. A proposta é um assistente que organiza documentos, explica "
    "pendências e gera checklist e declaração, sem diagnosticar, sem prometer deferimento e sem "
    "substituir o serviço social ou a Defensoria.",
]

OBJETIVO_GERAL = (
    "Desenvolver um instrumento digital que apoie mães e cuidadores de crianças com TEA na "
    "organização documental e no requerimento de terapias no SUS, Passe Livre e BPC."
)

OBJETIVOS = [
    "Identificar as barreiras informacionais e territoriais que levam à judicialização do acesso.",
    "Modelar regras de negócio, requisitos, casos de uso, classes, atividades, BPMN e DER do domínio.",
    "Implementar um protótipo web com autenticação, checklist personalizado e motor de elegibilidade explicável.",
    "Aplicar princípios de minimização de dados e acessibilidade compatíveis com a LGPD e a LBI.",
    "Documentar a implantação e as limitações do instrumento para uso em política pública.",
]

JUSTIFICATIVA = [
    "A judicialização da saúde é sintoma de um problema de fluxo, não apenas de escassez. Cada "
    "requerimento devolvido por falta de documento consome tempo da família e do órgão, e reduz a "
    "chance de o direito se efetivar dentro do prazo.",
    "Ferramentas digitais de triagem e organização já são usadas em serviços públicos, mascostumam "
    "pressupor letramento e conectividade que a população periférica não tem. Um instrumento útil "
    "precisa funcionar em 3G, sem instalação, com linguagem simples e sem exigir que a família "
    "compreenda siglas do Estado.",
    "O trabalho também contribui academicamente ao tornar explícita a passagem entre evidência "
    "científica e decisão de projeto: cada requisito é rastreável a uma regra, a um caso de uso e a "
    "uma fonte. Isso reduz o risco de um sistema bonito que não resolve o problema real.",
]

METODOLOGIA = [
    "A pesquisa é aplicada, de abordagem qualitativa, com procedimento próximo à pesquisa-ação: o "
    "problema foi delimitado a partir da literatura, o artefato foi construído e o próprio artefato "
    "foi usado para revisar a modelagem.",
    "O gerenciamento seguiu Kanban, com colunas de a fazer, em andamento, em revisão e concluído. "
    "Cada entrega exigia critério de aceite verificável, o que manteve o escopo controlado.",
    "O levantamento bibliográfico selecionou seis fontes: duas internacionais (JMIR e PLOS Digital "
    "Health) e quatro nacionais (Cadernos de Saúde Pública, Revista Direito GV, W3C e Ipea). Os "
    "critérios foram acesso aberto, revisão por pares, publicação a partir de 2019 e aderência a um "
    "de quatro eixos: iniquidade territorial, saúde digital, judicialização e ética/acessibilidade.",
    "A modelagem partiu das regras de negócio e avançou para requisitos, casos de uso, classes, "
    "atividades, BPMN e DER. O protótipo foi implementado em Python com FastAPI, SQLAlchemy e "
    "PostgreSQL, usando Jinja2 no front-end e ReportLab na geração de PDF.",
]

FERRAMENTAS = [
    "Python 3.12, FastAPI e SQLAlchemy 2 para a aplicação; Alembic para migrações; PostgreSQL 16 "
    "como banco de produção e SQLite no ambiente de demonstração.",
    "Jinja2 e HTMX para interface server-rendered; Tailwind conceitual substituído por CSS com "
    "tokens próprios; ReportLab para PDF; Docker Compose para empacotamento; Git para versionamento; "
    "Mermaid e PlantUML para diagramas versionados como texto.",
]

PROTOTIPO = [
    "O protótipo implementa o fluxo completo: cadastro do responsável, família, criança, escolha do "
    "benefício, checklist, avaliação de elegibilidade e emissão do PDF. O sistema não armazena nome "
    "completo da criança: usa iniciais, nascimento e CID opcional, e criptografa os campos sensíveis.",
    "A elegibilidade é um dado, não um conjunto de condições no código. Cada benefício tem uma versão "
    "de regra com vigência, critérios e parâmetros. O requerimento guarda a versão aplicada, de modo "
    "que uma mudança legal não reescreva o histórico.",
    "A autorização é por recurso: toda leitura de família, criança, documento ou pedido verifica o "
    "vínculo com o usuário. O teste de acesso indevido retorna 404, sem revelar a existência do "
    "registro. O perfil administrativo não acessa dados de famílias.",
    "A interface segue um design system com paleta em OKLCH, contraste mínimo de 4,5:1, alvos de "
    "toque de 44 px e uma única ação principal por tela. O login usa imagem de fundo e tipografia "
    "grande; as telas internas priorizam leitura e preenchimento.",
    "A suíte tem 101 testes automatizados, cobrindo autenticação, sessão, CSRF, consentimento, "
    "autorização por recurso, upload, seed e o fluxo do requerimento até o bloqueio do PDF sem "
    "documentos.",
]

CONSIDERACOES = [
    "O trabalho entregou um instrumento funcional e uma modelagem rastreável. O sistema organiza o "
    "que hoje se descobre no balcão: documento, órgão, pendência e prazo. A contribuição principal "
    "não é a tela, mas a estrutura que permite explicar por que um pedido está pendente.",
    "Há limites claros. Não houve teste com usuários reais, nem avaliação de impacto sobre "
    "deferimentos ou tempo de espera. O sistema não integra e-SUS, CadÚnico ou gov.br, e a renda é "
    "autodeclarada. Os valores legais do seed são provisórios e precisam de conferência antes de uso.",
    "Também não se mediu redução de judicialização. A hipótese é plausível e coerente com a "
    "literatura, mas permanece hipótese. Declará-la como resultado seria transformar expectativa em "
    "evidência.",
]

FUTURO = [
    "Integração com gov.br e e-SUS para conferência de dados e redução de digitação.",
    "Leitura assistida de laudos (OCR) para preencher campos, com revisão obrigatória do responsável.",
    "Funcionamento offline com sincronização posterior, para territórios com conexão instável.",
    "Estudo de campo com CRAS e Defensoria, medindo tempo até o protocolo e taxa de retorno por "
    "pendência documental.",
    "Ampliação da acessibilidade para pessoas surdas e com baixa visão, incluindo PDF acessível.",
]

DECISOES = [
    "A aplicação foi dividida em três camadas: as rotas recebem a requisição, os serviços "
    "concentram a regra de negócio e os modelos cuidam da persistência. Nenhuma decisão sobre "
    "documento, prazo ou elegibilidade fica na tela.",
    "A regra de elegibilidade é armazenada como dado. Cada benefício tem uma versão com data de "
    "início de vigência, um conjunto de critérios e os parâmetros que eles usam. Quando a lei "
    "muda, cria-se uma versão nova; o pedido antigo continua apontando para a versão com que foi "
    "avaliado. Isso permite explicar, meses depois, por que uma família foi considerada apta ou "
    "pendente.",
    "O acesso é feito por sessão em cookie e senha protegida com Argon2id. Toda leitura de "
    "família, criança, documento ou pedido verifica se o usuário pertence àquela família. O perfil "
    "administrativo enxerga o catálogo de benefícios, nunca os dados das famílias.",
    "O banco é PostgreSQL em produção e SQLite na demonstração, sem alteração de código. A escolha "
    "permite apresentar o sistema sem depender de servidor, mantendo o caminho de implantação real.",
]

TELAS = [
    "A entrada é simples: e-mail, senha e, no cadastro, o consentimento do responsável. O painel "
    "reúne as crianças da família e os três benefícios, mostrando em que etapa cada pedido está.",
    "Dentro do pedido, a tela se organiza em três passos: documentos, análise e PDF. Cada documento "
    "exigido aparece com o órgão de destino e o motivo da pendência. A análise lista critério por "
    "critério o que foi atendido e o que falta.",
    "O histórico registra abertura, avaliação, emissão de PDF e mudança de status. A área "
    "administrativa permite consultar e versionar benefícios e modelos, sem acesso a dados pessoais.",
    "A linguagem evita sigla sem explicação e frase longa. A paleta tem contraste mínimo de 4,5:1, "
    "alvos de toque de 44 px e uma única ação principal por tela.",
]

IMPLANTACAO = [
    "A implantação prevê três ambientes: local, demonstração e produção. A demonstração usa dados "
    "fictícios, recriados a cada carga inicial; produção usa PostgreSQL e nunca recebe o seed de "
    "demonstração.",
    "A ordem é sempre migrar o banco, subir a aplicação e validar o fluxo crítico. O backup é "
    "diário, criptografado, e a restauração é testada periodicamente. Se algo falhar, a aplicação "
    "volta para a versão anterior e, se necessário, o banco é restaurado do backup.",
    "Em produção, o acesso é por HTTPS, os cookies são seguros, o login tem limite de tentativas e "
    "os registros não guardam nome, CPF, CID ou conteúdo de laudo. A exclusão de dados a pedido do "
    "responsável remove registros e arquivos, mantendo apenas o evento de auditoria sem identificação.",
]


def _estilo_base(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.first_line_indent = Cm(1.25)
    for sec in doc.sections:
        sec.page_height = Cm(29.7)
        sec.page_width = Cm(21)
        sec.top_margin = Cm(3)
        sec.left_margin = Cm(3)
        sec.right_margin = Cm(2)
        sec.bottom_margin = Cm(2)


def _rodape(doc: Document) -> None:
    for sec in doc.sections:
        p = sec.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.left_indent = Cm(0)
        p.paragraph_format.space_after = Pt(0)
        fld = OxmlElement("w:fldSimple")
        fld.set(qn("w:instr"), "PAGE")
        r = OxmlElement("w:r")
        rpr = OxmlElement("w:rPr")
        fonte = OxmlElement("w:rFonts")
        fonte.set(qn("w:ascii"), "Times New Roman")
        tam = OxmlElement("w:sz")
        tam.set(qn("w:val"), "20")
        rpr.append(fonte)
        rpr.append(tam)
        r.append(rpr)
        t = OxmlElement("w:t")
        t.text = "1"
        r.append(t)
        fld.append(r)
        p._p.append(fld)


def _numeracao_abnt(sec) -> None:
    """ABNT: número no canto superior direito, contado da capa e impresso a partir do texto."""
    sec.header.is_linked_to_previous = False
    sec.footer.is_linked_to_previous = False
    sec.footer.paragraphs[0].text = ""
    p = sec.header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_after = Pt(0)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)
    p._p.append(fld)


def _h(doc, texto, nivel=1, quebra=False):
    if quebra:
        doc.add_page_break()
    p = doc.add_paragraph(style=f"Heading {min(nivel, 3)}")
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(18 if nivel == 1 else 12)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.keep_with_next = True
    r = p.add_run(_limpar(texto.upper() if nivel == 1 else texto))
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(14 if nivel == 1 else 12)
    r.font.color.rgb = RGBColor(0, 0, 0)
    return p


def _limpar(texto: str) -> str:
    texto = texto.replace("<br>", " ").replace("<br/>", " ").replace("<br />", " ")
    texto = texto.replace("`", "")
    texto = re.sub(r"T-\d{3}", "", texto)
    texto = texto.replace("**", "")
    return re.sub(r"\s{2,}", " ", texto).strip()


def _p(doc, texto, recuo=True, italico=False, centro=False, tamanho=12):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(1.25) if recuo else Cm(0)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if centro else WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(_limpar(texto))
    r.font.name = "Times New Roman"
    r.font.size = Pt(tamanho)
    r.italic = italico
    return p


def _bullet(doc, texto):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(2)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(_limpar(texto))
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)


def _tabela(doc, linhas):
    if not linhas:
        return
    colunas = len(linhas[0])
    t = doc.add_table(rows=0, cols=colunas)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, linha in enumerate(linhas):
        cells = t.add_row().cells
        for j, valor in enumerate(linha[:colunas]):
            cells[j].text = ""
            cells[j].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cells[j].paragraphs[0]
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after = Pt(0)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(_limpar(valor))
            r.font.name = "Times New Roman"
            r.font.size = Pt(9)
            r.bold = i == 0
            if i == 0:
                shd = OxmlElement("w:shd")
                shd.set(qn("w:fill"), "EDEDED")
                cells[j]._tc.get_or_add_tcPr().append(shd)
    if t.rows:
        tr_pr = t.rows[0]._tr.get_or_add_trPr()
        cabecalho = OxmlElement("w:tblHeader")
        cabecalho.set(qn("w:val"), "true")
        tr_pr.append(cabecalho)
        for row in t.rows:
            sem_quebra = OxmlElement("w:cantSplit")
            row._tr.get_or_add_trPr().append(sem_quebra)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def _plantuml_6bit(b):
    if b < 10:
        return chr(48 + b)
    b -= 10
    if b < 26:
        return chr(65 + b)
    b -= 26
    if b < 26:
        return chr(97 + b)
    b -= 26
    return "-" if b == 0 else "_"


def _plantuml_triplo(b1, b2, b3):
    c1 = b1 >> 2
    c2 = ((b1 & 0x3) << 4) | (b2 >> 4)
    c3 = ((b2 & 0xF) << 2) | (b3 >> 6)
    c4 = b3 & 0x3F
    return (
        _plantuml_6bit(c1 & 0x3F) + _plantuml_6bit(c2 & 0x3F)
        + _plantuml_6bit(c3 & 0x3F) + _plantuml_6bit(c4 & 0x3F)
    )


def _plantuml_codificar(texto: str) -> str:
    import zlib

    dados = zlib.compress(texto.encode("utf-8"))[2:-4]
    saida = []
    for i in range(0, len(dados), 3):
        pedaco = dados[i:i + 3]
        if len(pedaco) == 3:
            saida.append(_plantuml_triplo(*pedaco))
        elif len(pedaco) == 2:
            saida.append(_plantuml_triplo(pedaco[0], pedaco[1], 0))
        else:
            saida.append(_plantuml_triplo(pedaco[0], 0, 0))
    return "".join(saida)


def _mermaid_para_plantuml(fonte: str) -> str:
    linhas = fonte.splitlines()
    saida = ["@startuml", "skinparam shadowing false", "hide circle", "skinparam classAttributeIconSize 0"]
    i = 0
    while i < len(linhas):
        s = linhas[i].strip()
        if s.startswith("class ") and s.endswith("{"):
            nome = s[6:-1].strip()
            corpo, estereotipo = [], None
            i += 1
            while i < len(linhas) and linhas[i].strip() != "}":
                c = linhas[i].strip()
                if c.startswith("<<"):
                    estereotipo = c
                elif c:
                    corpo.append("  " + c)
                i += 1
            i += 1
            if estereotipo and "Abstract" in estereotipo:
                saida.append(f"abstract class {nome} {{")
            elif estereotipo and "Enumeration" in estereotipo:
                saida.append(f"enum {nome} {{")
            else:
                saida.append(f"class {nome} {{")
            saida.extend(corpo)
            saida.append("}")
            continue
        if any(marca in s for marca in ("-->", "..>", "<|--", "..|>")):
            saida.append(s)
        i += 1
    saida.append("@enduml")
    return "\n".join(saida)


def _render_class_plantuml(fonte: str, destino: Path) -> Path | None:
    import urllib.request

    url = (
        "https://www.plantuml.com/plantuml/png/~1"
        + _plantuml_codificar(_mermaid_para_plantuml(fonte))
    )
    req = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Accept": "image/*"}
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resposta:
            destino.write_bytes(resposta.read())
        return destino
    except Exception:
        return None


def _render_mermaid(fonte: str) -> Path | None:
    """Renderiza Mermaid via mermaid.ink e devolve o arquivo local."""
    import base64
    import json
    import urllib.request

    pasta = DOCS / "10-artigo" / "figuras"
    pasta.mkdir(parents=True, exist_ok=True)
    _FIG["n"] += 1
    eh_classe = fonte.lstrip().startswith("classDiagram")
    destino = pasta / f"fig-{_FIG['n']:02d}.{'png' if eh_classe else 'jpg'}"
    if destino.exists():
        return destino
    if eh_classe:
        return _render_class_plantuml(fonte, destino)

    cabecalhos = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Accept": "image/*",
    }
    tentativas = [
        (
            "https://mermaid.ink/img?width=1600&bgColor=FFFFFF",
            json.dumps({"code": fonte}).encode("utf-8"),
            {**cabecalhos, "Content-Type": "application/json"},
        ),
        (
            "https://mermaid.ink/img/"
            + base64.urlsafe_b64encode(fonte.encode("utf-8")).decode("ascii")
            + "?width=1600&bgColor=FFFFFF",
            None,
            cabecalhos,
        ),
    ]
    for url, corpo, headers in tentativas:
        try:
            req = urllib.request.Request(url, data=corpo, headers=headers)
            with urllib.request.urlopen(req, timeout=60) as resposta:
                destino.write_bytes(resposta.read())
            return destino
        except Exception:
            continue
    return None


def _md(doc, texto: str, pular_primeiro_h1=True):
    linhas = texto.splitlines()
    i = 0
    primeiro_h1 = pular_primeiro_h1
    while i < len(linhas):
        linha = linhas[i].lstrip("\ufeff").strip()
        if not linha:
            i += 1
            continue
        if ("**Versão**" in linha and "**Data**" in linha) or (
            "**Dono**" in linha and "**Status**" in linha
        ):
            i += 1
            continue
        if linha.startswith("**Arquivos desta entrega**") or linha.startswith("**Escopo**"):
            i += 1
            continue
        if linha.startswith("```") or linha.startswith("~~~"):
            marca = linha[:3]
            bloco = []
            i += 1
            while i < len(linhas) and not linhas[i].startswith(marca):
                bloco.append(linhas[i]); i += 1
            i += 1
            fonte = "\n".join(bloco).strip()
            if re.match(r"(graph|flowchart|classDiagram|erDiagram|stateDiagram|sequenceDiagram)", fonte):
                imagem = _render_mermaid(fonte)
                if imagem is not None:
                    legenda = _p(
                        doc, f"Figura {_FIG['n']} — {_FIG['ultimo']}",
                        recuo=False, centro=True, tamanho=10,
                    )
                    legenda.runs[0].bold = True
                    legenda.paragraph_format.keep_with_next = True
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.first_line_indent = Cm(0)
                    p.paragraph_format.space_before = Pt(2)
                    p.paragraph_format.space_after = Pt(2)
                    inline = p.add_run().add_picture(str(imagem), width=Cm(15.5))
                    if inline.height > Cm(18.5):
                        fator = Cm(18.5) / inline.height
                        inline.height = int(inline.height * fator)
                        inline.width = int(inline.width * fator)
                    _p(doc, "Fonte: elaborado pelo autor (2026).", recuo=False, centro=True, tamanho=9)
                    continue
            _p(doc, fonte, recuo=False, tamanho=8)
            continue
        if linha.startswith("|"):
            tabela = []
            while i < len(linhas) and linhas[i].strip().startswith("|"):
                bruta = linhas[i].strip().strip("|")
                if not re.match(r"^[\s:\-|]+$", bruta):
                    tabela.append([c.strip() for c in bruta.split("|")])
                i += 1
            _tabela(doc, tabela)
            continue
        if linha.startswith("#"):
            nivel = len(linha) - len(linha.lstrip("#"))
            titulo = linha.lstrip("#").strip()
            if nivel == 1 and primeiro_h1:
                primeiro_h1 = False
                i += 1
                continue
            limpo = re.sub(r"^\d+(\.\d+)*[\.\s)\-–—]+", "", titulo).strip()
            if limpo.lower().startswith("como ler"):
                i += 1
                while i < len(linhas):
                    if linhas[i].startswith("#"):
                        novo = len(linhas[i]) - len(linhas[i].lstrip("#"))
                        if novo <= nivel:
                            break
                    i += 1
                continue
            _FIG["ultimo"] = limpo
            if nivel + 1 <= 3:
                _h(doc, limpo, nivel=nivel + 1)
            else:
                _p(doc, limpo, recuo=False, italico=True)
            i += 1
            continue
        if linha.startswith("- ") or linha.startswith("* "):
            _bullet(doc, linha[2:].strip())
            i += 1
            continue
        if re.match(r"^\d+\.\s", linha):
            _p(doc, linha, recuo=False)
            i += 1
            continue
        if linha.startswith(">"):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(4)
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            r = p.add_run(_limpar(linha.lstrip("> ").strip()))
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)
            i += 1
            continue
        if linha.strip() == "---":
            i += 1
            continue
        if linha.startswith("Versão:") or linha.startswith("Formato:") or linha.startswith("Fontes:"):
            i += 1
            continue
        _p(doc, linha)
        i += 1


def _arquivo(rel: str) -> str:
    return (DOCS / rel).read_text(encoding="utf-8")


def _espaco(doc, n=1, tamanho=6):
    for _ in range(n):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.first_line_indent = Cm(0)
        r = p.add_run("")
        r.font.size = Pt(tamanho)


def capa(doc):
    _espaco(doc, 3)
    _p(doc, "FACULDADE DE EDUCAÇÃO TECNOLÓGICA DO ESTADO DO RIO DE JANEIRO – FAETERJ-RIO", recuo=False, centro=True, tamanho=11)
    _p(doc, "CURSO SUPERIOR DE TECNOLOGIA EM ANÁLISE E DESENVOLVIMENTO DE SISTEMAS", recuo=False, centro=True, tamanho=11)
    _espaco(doc, 3)
    _p(doc, AUTOR, recuo=False, centro=True)
    _espaco(doc, 4)
    _p(doc, TITULO, recuo=False, centro=True, tamanho=14)
    _espaco(doc, 7)
    _p(doc, "Rio de Janeiro", recuo=False, centro=True)
    _p(doc, "2026", recuo=False, centro=True)
    doc.add_page_break()

    _p(doc, AUTOR, recuo=False, centro=True)
    _espaco(doc, 3)
    _p(doc, TITULO, recuo=False, centro=True, tamanho=13)
    _espaco(doc, 4)
    _p(doc, "Trabalho apresentado à disciplina IAS-1 como requisito parcial para avaliação do "
            "projeto de software e do artigo científico.", recuo=True)
    _p(doc, "Orientador: Prof. Dr. Ricardo Marciano dos Santos", recuo=False)
    _espaco(doc, 6)
    _p(doc, "Rio de Janeiro", recuo=False, centro=True)
    _p(doc, "2026", recuo=False, centro=True)
    doc.add_page_break()


def resumo(doc):
    _h(doc, "RESUMO", 1)
    _p(doc, RESUMO, recuo=False)
    _p(doc, "Palavras-chave: " + PALAVRAS, recuo=False)
    doc.add_page_break()
    _h(doc, "ABSTRACT", 1)
    _p(doc, ABSTRACT, recuo=False)
    _p(doc, "Keywords: " + KEYWORDS, recuo=False)
    doc.add_page_break()


def sumario(doc):
    _h(doc, "SUMÁRIO", 1)
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-2" \\h \\z \\u '
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    texto = OxmlElement("w:t")
    texto.text = "O sumário é atualizado pelo Word."
    fim = OxmlElement("w:fldChar")
    fim.set(qn("w:fldCharType"), "end")
    for elemento in (begin, instr, sep, texto, fim):
        run._r.append(elemento)


def main():
    doc = Document()
    _estilo_base(doc)

    capa(doc)
    resumo(doc)
    sumario(doc)
    secao_texto = doc.add_section(WD_SECTION.NEW_PAGE)
    _numeracao_abnt(secao_texto)

    _h(doc, "1 INTRODUÇÃO", 1)
    for par in INTRODUCAO:
        _p(doc, par)
    _h(doc, "1.1 Objetivo geral", 2)
    _p(doc, OBJETIVO_GERAL)
    _h(doc, "1.2 Objetivos específicos", 2)
    for item in OBJETIVOS:
        _bullet(doc, item)
    _h(doc, "1.3 Justificativa", 2)
    for par in JUSTIFICATIVA:
        _p(doc, par)

    _h(doc, "2 METODOLOGIA", 1, quebra=True)
    for par in METODOLOGIA:
        _p(doc, par)
    _h(doc, "2.1 Gerenciamento do projeto", 2)
    _p(doc, "O quadro Kanban foi mantido com quatro colunas e revisão semanal. Cada tarefa exigia "
            "critério de aceite verificável e evidência de execução, o que permitiu cortar escopo sem "
            "comprometer a modelagem.")
    _h(doc, "2.2 Levantamento bibliográfico", 2)
    _p(doc, "O levantamento reuniu seis fontes, escolhidas por aderência ao problema e por "
            "representarem os dois lados que o trabalho articula: o acesso à saúde e o direito. "
            "Duas são internacionais e de acesso aberto: o Journal of Medical Internet Research, "
            "com um inquérito sobre uso e demanda de serviços digitais para TEA, e a PLOS Digital "
            "Health, com uma revisão sistemática sobre avaliação remota de autismo.")
    _p(doc, "As fontes nacionais cobrem o território e o Judiciário. Os Cadernos de Saúde Pública "
            "trazem a avaliação da Rede de Cuidados à Pessoa com Deficiência em oito estados; a "
            "Revista Direito GV analisa a atuação do Ministério Público paulista na judicialização "
            "da saúde. Completam o conjunto a recomendação WCAG 2.2, que fundamenta as decisões de "
            "acessibilidade, e um texto para discussão do Ipea sobre famílias pobres e CadÚnico.")
    _p(doc, "A seleção priorizou publicação a partir de 2019, revisão por pares — ou norma técnica "
            "oficial, no caso da WCAG — e acesso ao texto integral. Estudos sem dados primários ou "
            "sem aderência ao fluxo do requerimento foram descartados. O detalhamento de cada fonte "
            "está no Apêndice A, e a análise crítica no Capítulo 3.")
    _h(doc, "2.3 Regras de negócio", 2)
    _md(doc, _arquivo("01-requisitos/regras-de-negocio.md"))
    _h(doc, "2.4 Requisitos funcionais", 2)
    _md(doc, _arquivo("01-requisitos/requisitos-funcionais.md"))
    _h(doc, "2.5 Requisitos não funcionais", 2)
    _md(doc, _arquivo("01-requisitos/requisitos-nao-funcionais.md"))
    _h(doc, "2.6 Casos de uso e especificações", 2)
    _md(doc, _arquivo("02-modelagem/casos-de-uso.md"))
    _h(doc, "2.7 Diagrama de classes", 2)
    _md(doc, _arquivo("02-modelagem/classes.md"))
    _h(doc, "2.8 Diagramas de atividade", 2)
    _md(doc, _arquivo("02-modelagem/atividades.md"))
    _h(doc, "2.9 BPMN — AS-IS e TO-BE", 2)
    _md(doc, _arquivo("02-modelagem/bpmn.md"))
    _h(doc, "2.10 DER e dicionário de dados", 2)
    _md(doc, _arquivo("02-modelagem/der.md"))
    _h(doc, "2.11 Ferramentas utilizadas", 2)
    for par in FERRAMENTAS:
        _p(doc, par)

    _h(doc, "3 ANÁLISE CRÍTICA E ADERÊNCIA", 1, quebra=True)
    _md(doc, _arquivo("09-fichamento/analise-critica.md"))
    _md(doc, _arquivo("09-fichamento/matriz.md"))

    _h(doc, "4 PROTÓTIPO", 1, quebra=True)
    for par in PROTOTIPO:
        _p(doc, par)
    _h(doc, "4.1 Como o sistema funciona", 2)
    for par in DECISOES:
        _p(doc, par)
    _h(doc, "4.2 Telas e experiência", 2)
    for par in TELAS:
        _p(doc, par)
    _h(doc, "4.3 Implantação", 2)
    for par in IMPLANTACAO:
        _p(doc, par)

    _h(doc, "5 CONSIDERAÇÕES FINAIS", 1, quebra=True)
    for par in CONSIDERACOES:
        _p(doc, par)
    _h(doc, "6 PROPOSTAS FUTURAS", 1)
    for item in FUTURO:
        _bullet(doc, item)

    _h(doc, "REFERÊNCIAS", 1, quebra=True)
    _md(doc, _arquivo("09-fichamento/referencias.md"))

    _h(doc, "APÊNDICE A — FICHAS BIBLIOGRÁFICAS", 1, quebra=True)
    for n in range(1, 7):
        _h(doc, f"Ficha {n:02d}", 2)
        _md(doc, _arquivo(f"09-fichamento/ficha-0{n}.md"))
        if n < 6:
            doc.add_page_break()

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    doc.save(SAIDA)
    print("OK", SAIDA, SAIDA.stat().st_size)


if __name__ == "__main__":
    main()
