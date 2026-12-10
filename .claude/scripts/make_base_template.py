"""
Crea un documento base .docx con:
- Tamano de pagina A4, margenes 3.5 cm (izq/der/sup) y 3 cm (inf) -- estimado a partir
  de medicion fisica de ptfg_ieee.pdf (no hay especificacion escrita de margenes en el
  Reglamento ni en el Formato IEEE-resumido).
- Estilo Normal: Times New Roman 12pt, interlineado simple, justificado, sangria de
  primera linea 1.25 cm, espacio posterior 6pt.
- Estilos Heading 1-5 y Title: Times New Roman, en negrita, jerarquia de tamanos.
- Estilo Caption: Times New Roman 11pt, centrado.
- Estilo de tabla "Table Grid" como base para las tablas.
Este documento sirve como "original" para md_to_docx_v2.py (que preserva el sectPr
final del body al limpiarlo).
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
import copy

doc = Document()

# ---- Pagina A4 + margenes ----
section = doc.sections[0]
section.page_width = Cm(21.0)
section.page_height = Cm(29.7)
section.left_margin = Cm(3.5)
section.right_margin = Cm(3.5)
section.top_margin = Cm(3.5)
section.bottom_margin = Cm(3.0)
section.header_distance = Cm(1.25)
section.footer_distance = Cm(1.25)

FONT = 'Times New Roman'

def set_font(style, name=FONT, size=12, bold=None, italic=None, color=None):
    style.font.name = name
    style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    if italic is not None:
        style.font.italic = italic
    if color is not None:
        style.font.color.rgb = color
    # asegurar que tambien se aplique a texto de script complejo / asiatico (rFonts eastasia etc.)
    rpr = style.element.get_or_add_rPr()
    rFonts = rpr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = rpr.makeelement(qn('w:rFonts'), {})
        rpr.append(rFonts)
    for attr in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rFonts.set(qn(attr), name)
    # Los estilos Title/Heading de la plantilla de python-docx traen fuentes de
    # tema (asciiTheme=majorHAnsi, ...) que en Word PREVALECEN sobre el nombre
    # explicito: se eliminan para que quede solo Times New Roman.
    for attr in ('w:asciiTheme', 'w:hAnsiTheme', 'w:eastAsiaTheme', 'w:cstheme'):
        if rFonts.get(qn(attr)) is not None:
            del rFonts.attrib[qn(attr)]

# ---- Normal ----
normal = doc.styles['Normal']
set_font(normal, size=12)
pf = normal.paragraph_format
pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
pf.first_line_indent = Cm(1.25)
pf.space_after = Pt(6)
pf.space_before = Pt(0)
pf.line_spacing = 1.0

# ---- Headings ----
heading_sizes = {1: 16, 2: 13, 3: 12, 4: 12, 5: 12}
for lvl, size in heading_sizes.items():
    st = doc.styles[f'Heading {lvl}']
    set_font(st, size=size, bold=True, color=RGBColor(0, 0, 0))
    st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    st.paragraph_format.first_line_indent = Cm(0)
    st.paragraph_format.space_before = Pt(18 if lvl == 1 else 12)
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.keep_with_next = True
    st.paragraph_format.line_spacing = 1.0
    # Niveles 3 a 5: sin cursiva, alineados a la izquierda y sin sangria
    # (como en ptfg_ieee.pdf); el numero va pegado al texto (ver la sangria
    # francesa de la numeracion multinivel en md_to_docx_v2.py).
    st.font.italic = False

# ---- Title (portada / titulo repetido antes de la seccion 1) ----
title_style = doc.styles['Title']
# Quitar el borde inferior tematico y el color azul tematico que trae por
# defecto el estilo "Title" de la plantilla de python-docx; debe verse en
# negro, sin bordes, como el resto del documento (misma familia tipografica).
title_pPr = title_style.element.find(qn('w:pPr'))
if title_pPr is not None:
    pbdr = title_pPr.find(qn('w:pBdr'))
    if pbdr is not None:
        title_pPr.remove(pbdr)
    contextual_spacing = title_pPr.find(qn('w:contextualSpacing'))
    if contextual_spacing is not None:
        title_pPr.remove(contextual_spacing)
title_rPr = title_style.element.find(qn('w:rPr'))
if title_rPr is not None:
    for tag in ('w:color', 'w:spacing', 'w:kern', 'w:sz', 'w:szCs'):
        el = title_rPr.find(qn(tag))
        if el is not None:
            title_rPr.remove(el)

set_font(title_style, size=18, bold=True, color=RGBColor(0, 0, 0))
title_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
title_style.paragraph_format.first_line_indent = Cm(0)
title_style.paragraph_format.space_before = Pt(0)
title_style.paragraph_format.space_after = Pt(18)
title_style.paragraph_format.line_spacing = 1.0

# ---- Caption ----
caption = doc.styles['Caption']
# Quitar el color azul tematico ("accent1") que trae por defecto el estilo
# "Caption" de la plantilla de python-docx.
caption_rPr = caption.element.find(qn('w:rPr'))
if caption_rPr is not None:
    for tag in ('w:color', 'w:b', 'w:bCs'):
        el = caption_rPr.find(qn(tag))
        if el is not None:
            caption_rPr.remove(el)
set_font(caption, size=11, bold=False, italic=False, color=RGBColor(0, 0, 0))
caption.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
caption.paragraph_format.first_line_indent = Cm(0)
caption.paragraph_format.space_before = Pt(6)
caption.paragraph_format.space_after = Pt(12)
caption.paragraph_format.line_spacing = 1.0

# ---- Estilo propio para la portada (centrado, sin sangria, sin justificar) ----
if 'TFG Portada' not in doc.styles:
    cover = doc.styles.add_style('TFG Portada', WD_STYLE_TYPE.PARAGRAPH)
    cover.base_style = normal
    set_font(cover, size=12)
    cover.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cover.paragraph_format.first_line_indent = Cm(0)
    cover.paragraph_format.space_after = Pt(6)
    cover.paragraph_format.line_spacing = 1.0

# ---- Estilo para subtitulos sin numerar (Tipo de investigacion / Enfoque) ----
if 'TFG Subtitulo sin numerar' not in doc.styles:
    sub = doc.styles.add_style('TFG Subtitulo sin numerar', WD_STYLE_TYPE.PARAGRAPH)
    sub.base_style = normal
    set_font(sub, size=12, bold=True)
    sub.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    sub.paragraph_format.first_line_indent = Cm(0)
    sub.paragraph_format.space_before = Pt(10)
    sub.paragraph_format.space_after = Pt(6)
    sub.paragraph_format.keep_with_next = True
    sub.paragraph_format.line_spacing = 1.0

# ---- Estilo para elementos de lista (vinetas / numeracion / tareas) ----
if 'TFG Lista' not in doc.styles:
    lst = doc.styles.add_style('TFG Lista', WD_STYLE_TYPE.PARAGRAPH)
    lst.base_style = normal
    set_font(lst, size=12)
    lst.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    lst.paragraph_format.first_line_indent = Cm(0)
    lst.paragraph_format.space_after = Pt(3)
    lst.paragraph_format.line_spacing = 1.0

# ---- Estilo para referencias bibliograficas (sangria francesa) ----
if 'TFG Referencia' not in doc.styles:
    ref = doc.styles.add_style('TFG Referencia', WD_STYLE_TYPE.PARAGRAPH)
    ref.base_style = normal
    set_font(ref, size=12)
    # Alineadas a la izquierda (no justificadas): evita huecos grandes en
    # "[En linea]. Disponible en:" y en las URL largas.
    ref.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    ref.paragraph_format.first_line_indent = Cm(-1.0)
    ref.paragraph_format.left_indent = Cm(1.0)
    ref.paragraph_format.space_after = Pt(8)
    ref.paragraph_format.line_spacing = 1.0

# ---- Estilos del indice (TOC 1-5): sangria por nivel, numero + tab + titulo,
# tabulador derecho con puntos para el numero de pagina ----
from docx.oxml import parse_xml
_W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
_RIGHT_TAB = 7938   # 14 cm = ancho util (21 - 3.5 - 3.5)
_NUM_W = 907        # 1.6 cm: ancho reservado para el numero de seccion
for lvl in range(1, 6):
    base = (lvl - 1) * 284      # 0.5 cm por nivel
    xml = (
        f'<w:style {_W} w:type="paragraph" w:styleId="TOC{lvl}">'
        f'<w:name w:val="toc {lvl}"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/>'
        f'<w:autoRedefine/><w:uiPriority w:val="39"/><w:unhideWhenUsed/>'
        f'<w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="{_RIGHT_TAB}"/></w:tabs>'
        f'<w:spacing w:before="0" w:after="60" w:line="240" w:lineRule="auto"/>'
        f'<w:ind w:left="{base + _NUM_W}" w:right="567" w:hanging="{_NUM_W}"/><w:jc w:val="left"/></w:pPr>'
        # entradas de primer nivel en negrita (como en el PDF)
        + (f'<w:rPr><w:b/><w:bCs/><w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr></w:style>' if lvl == 1
           else f'<w:rPr><w:sz w:val="22"/><w:szCs w:val="22"/></w:rPr></w:style>')
    )
    doc.styles.element.append(parse_xml(xml))

# ---- Numero de pagina centrado al pie; portada (primera pagina) sin numero ----
from docx.oxml import OxmlElement
section.different_first_page_header_footer = True
section.first_page_footer.is_linked_to_previous = False   # pie de portada: vacio
footer = section.footer
footer.is_linked_to_previous = False
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fp.paragraph_format.first_line_indent = Cm(0)
fp.paragraph_format.space_after = Pt(0)
for kind, text in (('begin', None), ('instr', ' PAGE '), ('separate', None), ('text', '2'), ('end', None)):
    r = fp.add_run()
    if kind == 'instr':
        el = OxmlElement('w:instrText')
        el.set(qn('xml:space'), 'preserve')
        el.text = text
        r._r.append(el)
    elif kind == 'text':
        r.text = text
    else:
        el = OxmlElement('w:fldChar')
        el.set(qn('w:fldCharType'), kind)
        r._r.append(el)

from pathlib import Path
_out = Path(__file__).resolve().parent / 'templates' / 'base_template.docx'
_out.parent.mkdir(parents=True, exist_ok=True)
doc.save(_out)
print('OK base template saved')
