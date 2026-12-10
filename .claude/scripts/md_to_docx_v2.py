"""
md_to_docx_v2.py (version extendida por tfg-format-ieee)

Convierte el borrador Markdown del anteproyecto a un .docx con:
 - Portada centrada, salto de pagina, Indice con campo TOC real, salto de
   pagina, cuerpo con numeracion multinivel automatica de Heading 1-5,
   parrafos de cuerpo justificados con sangria de primera linea, tablas
   Word reales (con fila de encabezado en negrita), figuras con epigrafe
   "Figura N:" debajo e imagen, tablas con epigrafe "Tabla N:" encima,
   referencias con sangria francesa y coma dentro de las comillas.
 - Elimina los comentarios HTML internos (notas de trabajo entre agentes).

Uso: python .claude/scripts/md_to_docx_v2.py [<borrador.md> <base_template.docx> <salida.docx>]
Sin argumentos usa trabajo/anteproyecto_borrador.md,
.claude/scripts/templates/base_template.docx y genera
trabajo/Anteproyecto_TFG_licitaciones.docx.

Requiere que <base_template.docx> ya tenga definidos: tamano de pagina,
margenes y los estilos Normal/Heading 1-5/Title/Caption/TFG Portada/
TFG Subtitulo sin numerar/TFG Referencia (ver make_base_template.py).
"""
import sys
import re
import copy
from docx import Document
from docx.shared import Pt, Cm, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION, WD_ORIENT
from docx.oxml import parse_xml
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from pathlib import Path
import os
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parent))
import toc_pages

REPO = Path(__file__).resolve().parents[2]
# TFG_MD_SRC / TFG_OUT_DIR permiten probar con otra copia del .md y otra carpeta
# de salida sin tocar trabajo/ (por defecto: trabajo/).
OUT_DIR = Path(os.environ.get('TFG_OUT_DIR', REPO / 'trabajo'))
DEFAULT_MD = Path(os.environ.get('TFG_MD_SRC', REPO / 'trabajo' / 'anteproyecto_borrador.md'))
DEFAULT_TEMPLATE = Path(__file__).resolve().parent / 'templates' / 'base_template.docx'
DEFAULT_OUT = OUT_DIR / 'Anteproyecto_TFG_licitaciones.docx'

# La Figura 1 es el diagrama de flujo de las 10 fases/tareas del trabajo
# (8.1, coincide con la Tabla 1 y el texto actual): el archivo correcto es
# figura2.png, NO figura_fases.png (version vieja de 5 fases, ya obsoleta,
# que contradice el apartado 8 y se descarta). La Figura 2 es el diagrama
# funcional del prototipo web, archivo figura1.png (nombre historico, no
# se corresponde con el numero de figura actual).
FIGURE_IMAGES = {
    'Figura 1:': str(REPO / 'trabajo' / 'img' / 'figura2.png'),
    'Figura 2:': str(REPO / 'trabajo' / 'img' / 'figura1.png'),
}

NUM_ID = 100  # numId de la lista multinivel de titulos numerados
ABSTRACT_NUM_ID = 100

HEADING_NUMBER_RE = re.compile(r'^(\d+(?:\.\d+)*\.?)\s+(.*)$')
CAPTION_RE = re.compile(r'^(Figura|Tabla)\s+(\d+):\s*(.*)$')


# --------------------------------------------------------------------------
# Utilidades de texto / markdown en linea
# --------------------------------------------------------------------------

def strip_html_comments(text):
    return re.sub(r'<!--.*?-->', '', text, flags=re.S)


def parse_inline(text):
    """Devuelve lista de (texto, bold, italic) interpretando ***negrita
    cursiva***, **negrita** y *cursiva* de markdown (p. ej. el parrafo de
    cierre "Definicion del problema:" de la seccion 1, en cursiva simple)."""
    tokens = []
    pos = 0
    pattern = re.compile(r'(\*\*\*(.+?)\*\*\*)|(\*\*(.+?)\*\*)|(\*(.+?)\*)')
    for m in pattern.finditer(text):
        if m.start() > pos:
            tokens.append((text[pos:m.start()], False, False))
        if m.group(1) is not None:
            tokens.append((m.group(2), True, True))
        elif m.group(3) is not None:
            tokens.append((m.group(4), True, False))
        else:
            tokens.append((m.group(6), False, True))
        pos = m.end()
    if pos < len(text):
        tokens.append((text[pos:], False, False))
    return tokens


def add_runs(paragraph, text):
    for chunk, b, it in parse_inline(text):
        if chunk == '':
            continue
        r = paragraph.add_run(chunk)
        if b:
            r.bold = True
        if it:
            r.italic = True


def fix_reference_punctuation(text):
    """Coma dentro de las comillas de cierre (estilo del Formato
    IEEE-resumido.pdf de la catedra: ...,” en vez de ...”,)."""
    return text.replace('”,', ',”')


# --------------------------------------------------------------------------
# Campo TOC real
# --------------------------------------------------------------------------

TOC_INSTR = ' TOC \\o "1-5" \\h \\z \\u '


def _fld(kind):
    r = OxmlElement('w:r')
    f = OxmlElement('w:fldChar')
    f.set(qn('w:fldCharType'), kind)
    r.append(f)
    return r


def _text_run(text):
    r = OxmlElement('w:r')
    t = OxmlElement('w:t')
    t.set(qn('xml:space'), 'preserve')
    t.text = text
    r.append(t)
    return r


def _tab_run():
    r = OxmlElement('w:r')
    r.append(OxmlElement('w:tab'))
    return r


def compute_heading_numbers(headings):
    """headings: lista de (paragraph, level, numbered, text). Devuelve la lista
    de numeros ('1.', '1.1.', ... o '' si el titulo no esta numerado) replicando
    la numeracion multinivel decimal de la lista de titulos."""
    counters = [0] * 5
    nums = []
    for _p, level, numbered, _t in headings:
        if not numbered:
            nums.append('')
            continue
        lv = min(level, 5) - 1
        counters[lv] += 1
        for k in range(lv + 1, 5):
            counters[k] = 0
        nums.append('.'.join(str(c) for c in counters[:lv + 1]) + '.')
    return nums


def add_heading_bookmarks(headings):
    names = []
    for idx, (p, _l, _n, _t) in enumerate(headings, start=1):
        name = f'_Toc{900000 + idx}'
        bs = OxmlElement('w:bookmarkStart')
        bs.set(qn('w:id'), str(idx))
        bs.set(qn('w:name'), name)
        be = OxmlElement('w:bookmarkEnd')
        be.set(qn('w:id'), str(idx))
        pPr = p._p.find(qn('w:pPr'))
        if pPr is not None:
            pPr.addnext(bs)
        else:
            p._p.insert(0, bs)
        p._p.append(be)
        names.append(name)
    return names


def build_toc(after_paragraph, headings, pages=None):
    """Inserta, tras 'after_paragraph', el campo TOC real con las entradas ya
    generadas como contenido cacheado (estilos TOC 1-5, hipervinculos a los
    titulos y numero de pagina si 'pages' esta disponible). Word puede
    actualizarlo con F9 / clic derecho > Actualizar campos."""
    nums = compute_heading_numbers(headings)
    bookmarks = add_heading_bookmarks(headings)
    prev = after_paragraph._p
    last_idx = len(headings) - 1
    for i, ((_p, level, _n, text), num, bm) in enumerate(zip(headings, nums, bookmarks)):
        p = OxmlElement('w:p')
        pPr = OxmlElement('w:pPr')
        ps = OxmlElement('w:pStyle')
        ps.set(qn('w:val'), f'TOC{min(level, 5)}')
        pPr.append(ps)
        p.append(pPr)
        if i == 0:
            p.append(_fld('begin'))
            ir = OxmlElement('w:r')
            it = OxmlElement('w:instrText')
            it.set(qn('xml:space'), 'preserve')
            it.text = TOC_INSTR
            ir.append(it)
            p.append(ir)
            p.append(_fld('separate'))
        link = OxmlElement('w:hyperlink')
        link.set(qn('w:anchor'), bm)
        link.set(qn('w:history'), '1')
        if num:
            link.append(_text_run(num))
            link.append(_tab_run())
        link.append(_text_run(text))
        if pages:
            link.append(_tab_run())
            link.append(_text_run(str(pages[i])))
        p.append(link)
        if i == last_idx:
            p.append(_fld('end'))
        prev.addnext(p)
        prev = p


def set_update_fields_on_open(doc):
    settings = doc.settings.element
    upd = settings.find(qn('w:updateFields'))
    if upd is None:
        upd = OxmlElement('w:updateFields')
        settings.append(upd)
    upd.set(qn('w:val'), 'true')


# --------------------------------------------------------------------------
# Numeracion multinivel de titulos (Heading 1-5)
# --------------------------------------------------------------------------

# Sangria francesa de cada nivel de titulo: el numero queda pegado al margen
# izquierdo (sin sangria) y el texto arranca tras una tabulacion corta, ajustada
# al ancho del numero ("1." ... "1.1.1.1.1.").
HEADING_HANG_TWIPS = [567, 680, 850, 1020, 1190]

NUM_BULLET = 101      # numId de la lista con vinetas
NUM_TASKS = 103       # numId de la lista de tareas sin vineta (el numero va en el texto)
ABS_BULLET, ABS_DECIMAL, ABS_TASKS = 101, 102, 103
_ordered_num_counter = [200]   # numIds de las listas numeradas (una por lista, para reiniciar)

LIST_LEFT = 1021      # 1.8 cm
LIST_BULLET_HANG = 340
LIST_DECIMAL_HANG = 454
LIST_TASK_HANG = 624


def _insert_abstract_num(numbering_el, abstract_el):
    """Los w:abstractNum deben ir antes que cualquier w:num en numbering.xml."""
    first_num = numbering_el.find(qn('w:num'))
    if first_num is not None:
        first_num.addprevious(abstract_el)
    else:
        numbering_el.append(abstract_el)


_W_NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def _add_num(numbering_el, num_id, abstract_id, start_override=None):
    xml = f'<w:num {_W_NS} w:numId="{num_id}"><w:abstractNumId w:val="{abstract_id}"/>'
    if start_override is not None:
        xml += (f'<w:lvlOverride w:ilvl="0"><w:startOverride w:val="{start_override}"/>'
                f'</w:lvlOverride>')
    xml += '</w:num>'
    numbering_el.append(parse_xml(xml))


def build_list_numbering(doc):
    """Definiciones de lista reales de Word: vinetas, numeracion decimal y
    lista de tareas sin vineta (sangria francesa, el numero esta en el texto)."""
    numbering_el = doc.part.numbering_part.element
    fonts = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
    defs = {
        ABS_BULLET: ('bullet', '\u2022', LIST_BULLET_HANG, 'tab'),
        ABS_DECIMAL: ('decimal', '%1.', LIST_DECIMAL_HANG, 'tab'),
        ABS_TASKS: ('none', '', LIST_TASK_HANG, 'nothing'),
    }
    for abs_id, (fmt, text, hang, suff) in defs.items():
        xml = (
            f'<w:abstractNum {_W_NS} w:abstractNumId="{abs_id}">'
            f'<w:multiLevelType w:val="singleLevel"/>'
            f'<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="{fmt}"/>'
            f'<w:suff w:val="{suff}"/><w:lvlText w:val="{text}"/><w:lvlJc w:val="left"/>'
            f'<w:pPr><w:ind w:left="{LIST_LEFT}" w:hanging="{hang}"/></w:pPr>'
            f'<w:rPr>{fonts}</w:rPr></w:lvl></w:abstractNum>'
        )
        _insert_abstract_num(numbering_el, parse_xml(xml))
    _add_num(numbering_el, NUM_BULLET, ABS_BULLET)
    _add_num(numbering_el, NUM_TASKS, ABS_TASKS)


def new_ordered_num(doc, start):
    """Crea un w:num para una lista numerada nueva que arranca en 'start'."""
    _ordered_num_counter[0] += 1
    _add_num(doc.part.numbering_part.element, _ordered_num_counter[0], ABS_DECIMAL, start)
    return _ordered_num_counter[0]


def apply_list(paragraph, num_id, hang):
    pPr = paragraph._p.get_or_add_pPr()
    numPr = OxmlElement('w:numPr')
    ilvl_el = OxmlElement('w:ilvl')
    ilvl_el.set(qn('w:val'), '0')
    numPr.append(ilvl_el)
    nid = OxmlElement('w:numId')
    nid.set(qn('w:val'), str(num_id))
    numPr.append(nid)
    pPr.append(numPr)
    # sangria explicita (tambien en el parrafo, para que prevalezca sobre el estilo)
    paragraph.paragraph_format.left_indent = Emu(LIST_LEFT * 635)
    paragraph.paragraph_format.first_line_indent = Emu(-hang * 635)


def build_multilevel_numbering(doc):
    numbering_part = doc.part.numbering_part
    numbering_el = numbering_part.element

    abstract_num = OxmlElement('w:abstractNum')
    abstract_num.set(qn('w:abstractNumId'), str(ABSTRACT_NUM_ID))

    multi = OxmlElement('w:multiLevelType')
    multi.set(qn('w:val'), 'multilevel')
    abstract_num.append(multi)

    for ilvl in range(5):
        lvl = OxmlElement('w:lvl')
        lvl.set(qn('w:ilvl'), str(ilvl))
        start = OxmlElement('w:start')
        start.set(qn('w:val'), '1')
        lvl.append(start)
        num_fmt = OxmlElement('w:numFmt')
        num_fmt.set(qn('w:val'), 'decimal')
        lvl.append(num_fmt)
        lvl_text = OxmlElement('w:lvlText')
        lvl_text.set(qn('w:val'), '.'.join(f'%{i + 1}' for i in range(ilvl + 1)) + '.')
        lvl.append(lvl_text)
        lvl_jc = OxmlElement('w:lvlJc')
        lvl_jc.set(qn('w:val'), 'left')
        lvl.append(lvl_jc)
        ppr = OxmlElement('w:pPr')
        ind = OxmlElement('w:ind')
        ind.set(qn('w:left'), str(HEADING_HANG_TWIPS[ilvl]))
        ind.set(qn('w:hanging'), str(HEADING_HANG_TWIPS[ilvl]))
        ppr.append(ind)
        lvl.append(ppr)
        abstract_num.append(lvl)

    _insert_abstract_num(numbering_el, abstract_num)

    num = OxmlElement('w:num')
    num.set(qn('w:numId'), str(NUM_ID))
    abstract_num_id_el = OxmlElement('w:abstractNumId')
    abstract_num_id_el.set(qn('w:val'), str(ABSTRACT_NUM_ID))
    num.append(abstract_num_id_el)
    numbering_el.append(num)
    build_list_numbering(doc)


def apply_heading_numbering(paragraph, ilvl):
    pPr = paragraph._p.get_or_add_pPr()
    numPr = OxmlElement('w:numPr')
    ilvl_el = OxmlElement('w:ilvl')
    ilvl_el.set(qn('w:val'), str(ilvl))
    numPr.append(ilvl_el)
    numId_el = OxmlElement('w:numId')
    numId_el.set(qn('w:val'), str(NUM_ID))
    numPr.append(numId_el)
    pPr.append(numPr)


# --------------------------------------------------------------------------
# Ecuaciones: texto matematico unicode -> objeto nativo de Word (OMML)
# --------------------------------------------------------------------------

_M_NS = ('xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
         'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"')
_SUB_CHARS = dict(zip('₀₁₂₃₄₅₆₇₈₉₊₋₌ⱼᵢₙₘₐₑₒₓ', '0123456789+-=jinmaeox'))
_SUP_CHARS = dict(zip('⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼ᵐⁿⁱ', '0123456789+-=mni'))
_NARY_CHARS = {'Σ': '∑', '∑': '∑', 'Π': '∏', '∏': '∏'}
_STOP_CHARS = ',;=≥≤<>'


def _xml_esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def _m_run(text):
    if not text:
        return ''
    return ('<m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr>'
            f'<m:t xml:space="preserve">{_xml_esc(text)}</m:t></m:r>')


def _fmt_spaces(t):
    # varios espacios seguidos (separadores de la formula) -> espacio largo
    return re.sub(r' {2,}', '\u2003', t)


def _read_scripts(chars, i, table):
    j = i
    out = ''
    while j < len(chars) and chars[j] in table:
        out += table[chars[j]]
        j += 1
    return out, j


def _math_to_omml(chars, i=0, stop_at_op=False):
    """Convierte la expresion unicode 'chars' en el contenido de un m:oMath.
    Soporta sumatorias con limites (Σ + subindice + superindice) e indices/
    exponentes escritos con caracteres unicode. Si stop_at_op, se detiene en
    un separador de nivel 0 (',', '=', '>=') sin consumirlo (operando de Σ)."""
    out = []
    buf = ''
    depth = 0
    n = len(chars)
    while i < n:
        c = chars[i]
        if stop_at_op and depth == 0 and c in _STOP_CHARS:
            break
        if c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
        if c in _NARY_CHARS:
            out.append(_m_run(_fmt_spaces(buf))); buf = ''
            sub, i = _read_scripts(chars, i + 1, _SUB_CHARS)
            sup, i = _read_scripts(chars, i, _SUP_CHARS)
            while i < n and chars[i] == ' ':
                i += 1
            operand, i = _math_to_omml(chars, i, stop_at_op=True)
            out.append(
                f'<m:nary><m:naryPr><m:chr m:val="{_NARY_CHARS[c]}"/><m:limLoc m:val="undOvr"/>'
                f'<m:subHide m:val="{0 if sub else 1}"/><m:supHide m:val="{0 if sup else 1}"/></m:naryPr>'
                f'<m:sub>{_m_run(sub)}</m:sub><m:sup>{_m_run(sup)}</m:sup>'
                f'<m:e>{operand}</m:e></m:nary>')
            continue
        # caracter base seguido de indice / exponente unicode
        if i + 1 < n and (chars[i + 1] in _SUB_CHARS or chars[i + 1] in _SUP_CHARS) \
                and c not in _SUB_CHARS and c not in _SUP_CHARS:
            sub, j = _read_scripts(chars, i + 1, _SUB_CHARS)
            sup, j = _read_scripts(chars, j, _SUP_CHARS)
            out.append(_m_run(_fmt_spaces(buf))); buf = ''
            base = _m_run(c)
            if sub and sup:
                out.append(f'<m:sSubSup><m:e>{base}</m:e><m:sub>{_m_run(sub)}</m:sub>'
                           f'<m:sup>{_m_run(sup)}</m:sup></m:sSubSup>')
            elif sub:
                out.append(f'<m:sSub><m:e>{base}</m:e><m:sub>{_m_run(sub)}</m:sub></m:sSub>')
            else:
                out.append(f'<m:sSup><m:e>{base}</m:e><m:sup>{_m_run(sup)}</m:sup></m:sSup>')
            i = j
            continue
        buf += c
        i += 1
    out.append(_m_run(_fmt_spaces(buf)))
    return ''.join(out), i


def build_equation_paragraph(doc, text, number, content_width):
    """Parrafo con ecuacion nativa (OMML) centrada y numerada '(n)' a la derecha
    (tabulador central + tabulador derecho)."""
    inner, _ = _math_to_omml(text.strip())
    omath = parse_xml(f'<m:oMath {_M_NS}>{inner}</m:oMath>')
    p = doc.add_paragraph(style='Normal')
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.space_before = Pt(6)
    pf.space_after = Pt(10)
    pf.tab_stops.add_tab_stop(Emu(content_width // 2), WD_TAB_ALIGNMENT.CENTER)
    pf.tab_stops.add_tab_stop(Emu(content_width), WD_TAB_ALIGNMENT.RIGHT)
    p.add_run().add_tab()
    p._p.append(omath)
    r = p.add_run()
    r.add_tab()
    r.add_text(f'({number})')
    return p


# --------------------------------------------------------------------------
# Tablas
# --------------------------------------------------------------------------

def parse_table_block(lines, i):
    rows = []
    while i < len(lines) and lines[i].strip().startswith('|'):
        row = lines[i].strip()
        if re.match(r'^\|[\s:|\-]+\|$', row):
            i += 1
            continue
        cells = [c.strip() for c in row.strip('|').split('|')]
        rows.append(cells)
        i += 1
    return rows, i


def _content_width_emu(doc):
    s = doc.sections[0]
    return s.page_width - s.left_margin - s.right_margin


def set_fixed_column_widths(table, widths_emu):
    """Fuerza w:tblLayout fixed y asigna el ancho de columna explicitamente
    en el tblGrid y en cada celda de cada fila (OOXML guarda el ancho de
    columna por celda, no solo en el grid; si no se setea en las celdas,
    Word/LibreOffice puede re-angostar columnas segun el contenido, lo que
    en tablas con muchas columnas (p. ej. el cronograma) produce columnas
    extremadamente angostas con el texto cortado letra por letra)."""
    tbl = table._tbl
    tblPr = tbl.tblPr
    layout = tblPr.find(qn('w:tblLayout'))
    if layout is None:
        layout = OxmlElement('w:tblLayout')
        tblPr.append(layout)
    layout.set(qn('w:type'), 'fixed')

    grid = tbl.find(qn('w:tblGrid'))
    if grid is not None:
        cols = grid.findall(qn('w:gridCol'))
        for col, width in zip(cols, widths_emu):
            col.set(qn('w:w'), str(int(Emu(width).twips)))

    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            width = widths_emu[idx]
            cell.width = Emu(width)
            tcPr = cell._tc.get_or_add_tcPr()
            tcW = tcPr.find(qn('w:tcW'))
            if tcW is None:
                tcW = OxmlElement('w:tcW')
                tcPr.append(tcW)
            tcW.set(qn('w:w'), str(int(Emu(width).twips)))
            tcW.set(qn('w:type'), 'dxa')


def set_cell_margins(cell, l=40, r=40, t=15, b=15):
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement('w:tcMar')
    for tag, val in (('w:left', l), ('w:right', r), ('w:top', t), ('w:bottom', b)):
        el = OxmlElement(tag)
        el.set(qn('w:w'), str(val))
        el.set(qn('w:type'), 'dxa')
        mar.append(el)
    tcPr.append(mar)


LANDSCAPE_W_CM, LANDSCAPE_H_CM = 29.7, 21.0
LANDSCAPE_MARGINS_CM = dict(left=2.5, right=2.5, top=2.0, bottom=2.2)


def landscape_content_width_emu():
    return Cm(LANDSCAPE_W_CM - LANDSCAPE_MARGINS_CM['left'] - LANDSCAPE_MARGINS_CM['right'])


def proportional_widths(rows, ncols, total):
    """Anchos de columna proporcionados al contenido (raiz del largo medio del
    texto de cada columna, con minimo), para tablas de pocas columnas con texto."""
    lens = []
    for c in range(ncols):
        vals = [len(re.sub(r'\*+', '', r[c])) if c < len(r) else 0 for r in rows[1:]] or [10]
        lens.append(max(sum(vals) / len(vals), 12) ** 0.6)
    tot = sum(lens)
    return [int(total * l / tot) for l in lens]


def build_table(doc, rows, font_size=11, landscape=False):
    ncols = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=ncols)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    content_width = landscape_content_width_emu() if landscape else _content_width_emu(doc)
    if ncols >= 6:
        # Tablas anchas (p. ej. cronograma de tareas): primera columna ancha
        # para el nombre de la tarea y columnas angostas e iguales para los
        # meses, con margenes de celda reducidos.
        month_w = Cm(1.7) if landscape else int((content_width * 0.78) // (ncols - 1))
        first_w = content_width - month_w * (ncols - 1)
        col_widths = [int(first_w)] + [int(month_w)] * (ncols - 1)
    else:
        col_widths = proportional_widths(rows, ncols, content_width)
    set_fixed_column_widths(table, col_widths)

    # La fila de encabezado se repite automaticamente si la tabla salta de
    # pagina (equivalente a "repeat header rows" de Word).
    header_trPr = table.rows[0]._tr.get_or_add_trPr()
    header_trPr.append(OxmlElement('w:tblHeader'))
    # Ninguna fila se parte entre dos paginas ("no permitir dividir la fila").
    for row_ in table.rows:
        row_._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))

    for r_idx, row in enumerate(rows):
        for c_idx in range(ncols):
            raw = row[c_idx] if c_idx < len(row) else ''
            cell = table.cell(r_idx, c_idx)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if ncols >= 6:
                set_cell_margins(cell)
            else:
                set_cell_margins(cell, l=80, r=80, t=40, b=40)
            # limpiar el parrafo por defecto y reconstruirlo con runs
            p = cell.paragraphs[0]
            for r in list(p.runs):
                r._r.getparent().remove(r._r)
            # Las celdas de tabla NO deben heredar la sangria de primera
            # linea de 1.25 cm del estilo Normal del cuerpo del documento:
            # en columnas angostas (p. ej. meses del cronograma) esa sangria
            # por si sola supera el ancho de columna y provoca que el texto
            # se corte letra por letra.
            p.paragraph_format.first_line_indent = Cm(0)
            # tablas anchas (cronograma): filas compactas; el resto, algo de aire
            p.paragraph_format.space_after = Pt(0 if ncols >= 6 else 2)
            p.paragraph_format.space_before = Pt(0 if ncols >= 6 else 2)
            is_header_row = (r_idx == 0)
            # Si toda la celda esta en negrita markdown, se interpreta como
            # fila/columna resumen (encabezados de fase en el cronograma).
            whole_bold = bool(re.match(r'^\*\*.*\*\*$', raw.strip())) and raw.strip() != ''
            stripped_text = re.sub(r'^\*\*(.*)\*\*$', r'\1', raw.strip())
            if is_header_row:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = p.add_run(stripped_text)
                run.bold = True
            else:
                if stripped_text in ('X', 'x'):
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                else:
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                add_runs(p, raw)
                if whole_bold:
                    for run in p.runs:
                        run.bold = True
            for run in p.runs:
                run.font.size = Pt(font_size)
                run.font.name = 'Times New Roman'
    return table


# --------------------------------------------------------------------------
# Cuerpo del documento
# --------------------------------------------------------------------------

def clear_body(doc):
    body = doc.element.body
    sectPr = body.find(qn('w:sectPr'))
    for child in list(body):
        if child is not sectPr:
            body.remove(child)


def is_blank(line):
    return line.strip() == ''


def start_section(doc, landscape):
    """Abre una seccion nueva (en pagina nueva), apaisada o vertical A4, con
    los margenes correspondientes. La numeracion del pie se hereda de la
    seccion anterior (sin portada distinta: solo la 1.a seccion la tiene)."""
    first = doc.sections[0]
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    sec.different_first_page_header_footer = False
    if landscape:
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width = Cm(LANDSCAPE_W_CM)
        sec.page_height = Cm(LANDSCAPE_H_CM)
        sec.left_margin = Cm(LANDSCAPE_MARGINS_CM['left'])
        sec.right_margin = Cm(LANDSCAPE_MARGINS_CM['right'])
        sec.top_margin = Cm(LANDSCAPE_MARGINS_CM['top'])
        sec.bottom_margin = Cm(LANDSCAPE_MARGINS_CM['bottom'])
    else:
        sec.orientation = WD_ORIENT.PORTRAIT
        sec.page_width = first.page_width
        sec.page_height = first.page_height
        sec.left_margin = first.left_margin
        sec.right_margin = first.right_margin
        sec.top_margin = first.top_margin
        sec.bottom_margin = first.bottom_margin
    return sec


def next_is_wide_table(lines, i):
    """True si tras la linea i (epigrafe de tabla) viene una tabla Markdown de
    4 o mas columnas, que se coloca en una seccion apaisada propia."""
    j = i + 1
    while j < len(lines) and lines[j].strip() == '':
        j += 1
    if j < len(lines) and lines[j].strip().startswith('|'):
        return len([c for c in lines[j].strip().strip('|').split('|')]) >= 4
    return False


def find_cover_title(lines):
    """El titulo del trabajo es el texto repetido tras el 2.o '---' (antes del
    primer encabezado); en la portada aparece en negrita con ese mismo texto."""
    seps = 0
    for ln in lines:
        if ln.strip() == '---':
            seps += 1
            continue
        if seps >= 2 and ln.strip() and not ln.lstrip().startswith('#'):
            return ln.strip()
    return None


def balanced_two_lines(text):
    """Parte 'text' en dos lineas de largo parecido (corte en un espacio)."""
    words = text.split()
    if len(words) < 4:
        return [text]
    best = min(range(1, len(words)),
               key=lambda k: abs(len(' '.join(words[:k])) - len(' '.join(words[k:]))))
    return [' '.join(words[:best]), ' '.join(words[best:])]


PHONE_RE = re.compile(r'^\+?[\d\s()-]{6,}$')
EMAIL_RE = re.compile(r'^\S+@\S+\.\S+$')


def add_superscript(paragraph, text, size=None):
    r = paragraph.add_run(text)
    r.font.superscript = True
    r.bold = True
    if size:
        r.font.size = Pt(size)
    return r


def build_docx(src_md, src_base_docx, out, pages=None):
    """Genera el .docx. 'pages' (opcional): lista de numeros de pagina, uno por
    titulo, para el contenido cacheado del indice. Devuelve (titulos, marcador)
    para poder calcular las paginas con toc_pages."""
    with open(src_md, encoding='utf-8') as f:
        raw = f.read()
    raw = strip_html_comments(raw)
    lines = raw.split('\n')

    doc = Document(src_base_docx)
    clear_body(doc)
    build_multilevel_numbering(doc)
    set_update_fields_on_open(doc)

    used_images = set()
    equation_counter = [0]
    heading_count = 0
    state = 'cover'          # cover -> frontmatter -> body
    skip_static_index = False
    in_references = False
    pending_title_zone = False  # entre el 2do '---' y el primer heading real
    headings = []               # (parrafo, nivel, numerado, texto) en orden
    toc_anchor = None
    body_marker = ''
    cover_title = find_cover_title(lines)
    author_idx = 0              # superindice de autores en la portada
    contact_idx = 0             # superindice de los datos de contacto
    landscape_open = False      # True mientras la tabla en curso esta en seccion apaisada
    list_kind = None            # None | 'ul' | 'ol' | 'task' (lista Markdown en curso)
    list_num_id = None
    last_list_p = None

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()

        # --- separadores de pagina ("---" en linea propia) ---
        if stripped == '---':
            doc.add_page_break()
            if state == 'cover':
                state = 'frontmatter'
            elif state == 'frontmatter':
                state = 'body'
                pending_title_zone = True
            i += 1
            continue

        # --- PORTADA ---
        if state == 'cover':
            if is_blank(line):
                doc.add_paragraph('', style='TFG Portada')
            elif cover_title and stripped.strip('*').strip() == cover_title.strip('*').strip():
                # Titulo: mas grande y en dos lineas equilibradas (como en ptfg_ieee.pdf)
                p = doc.add_paragraph(style='TFG Portada')
                p.paragraph_format.space_before = Pt(36)
                p.paragraph_format.space_after = Pt(24)
                for k, part in enumerate(balanced_two_lines(cover_title.strip('*').strip())):
                    r = p.add_run(part)
                    r.bold = True
                    r.font.size = Pt(20)
                    if k == 0 and len(balanced_two_lines(cover_title.strip('*').strip())) > 1:
                        r.add_break()
            elif PHONE_RE.match(stripped) and i + 1 < n and EMAIL_RE.match(lines[i + 1].strip()):
                # Contacto de cada autor, vinculado por superindice (como la plantilla):
                # "1Tel: ..., correo electronico: ..."
                contact_idx += 1
                p = doc.add_paragraph(style='TFG Portada')
                p.paragraph_format.space_after = Pt(6)
                add_superscript(p, str(contact_idx), 10).bold = False
                r = p.add_run(f'Tel: {stripped},')
                r.font.size = Pt(10)
                r.add_break()
                r2 = p.add_run(f'correo electrónico: {lines[i + 1].strip()}')
                r2.font.size = Pt(10)
                i += 2
                continue
            else:
                p = doc.add_paragraph(style='TFG Portada')
                add_runs(p, stripped)
                # Portada: los nombres de los autores van solo en negrita
                # (como en la plantilla oficial), nunca en cursiva.
                for r in p.runs:
                    r.italic = None
                # Superindice junto al nombre de cada autor, enlazado con su contacto
                if stripped.startswith('Por:') or re.match(r'^y\s+\*', stripped):
                    author_idx += 1
                    add_superscript(p, str(author_idx))
            i += 1
            continue

        # --- INDICE (frontmatter): se descarta el indice estatico y se
        # inserta un campo TOC real en su lugar ---
        if state == 'frontmatter':
            m = re.match(r'^(#{1,6})\s+(.*)$', line)
            if m and m.group(2).strip() == 'Índice':
                # Estilo "TOC Heading": visualmente igual a Heading 1 (negrita,
                # mismo tamano), pero con outlineLvl=9, de modo que el propio
                # titulo "Indice" no se liste a si mismo dentro del campo TOC.
                h = doc.add_paragraph('Índice', style='TOC Heading')
                toc_anchor = h
                skip_static_index = True
                i += 1
                continue
            # Se ignoran todas las demas lineas de este bloque (lista
            # estatica del indice escrita a mano en el borrador): quedan
            # reemplazadas por el campo TOC de arriba.
            i += 1
            continue

        # --- CUERPO ---
        # Zona entre el 2do '---' y el primer heading real: titulo repetido
        if pending_title_zone:
            if re.match(r'^#{1,6}\s+', line):
                pending_title_zone = False
                # cae al procesamiento normal de headings mas abajo
            elif not is_blank(line):
                p = doc.add_paragraph(style='Title')
                add_runs(p, stripped)
                if not body_marker:
                    body_marker = stripped
                i += 1
                continue
            else:
                i += 1
                continue

        # Listas Markdown ("- ..." y "1. ...") -> listas reales de Word
        ul_m = re.match(r'^- (.*)$', stripped)
        ol_m = re.match(r'^(\d+)\.\s+(.*)$', stripped)
        if not (ul_m or ol_m) and not is_blank(line) and list_kind:
            if last_list_p is not None:
                last_list_p.paragraph_format.space_after = Pt(8)
            list_kind, list_num_id, last_list_p = None, None, None
        if (ul_m or ol_m) and not in_references:
            if ul_m:
                item = ul_m.group(1).strip()
                task_m = re.match(r'^\*\*(\d+(?:\.\d+)+\.?)\*\*\s*(.*)$', item)
                kind = 'task' if task_m else 'ul'
            else:
                item = ol_m.group(2).strip()
                task_m = None
                kind = 'ol'
            if kind != list_kind:
                if last_list_p is not None:
                    last_list_p.paragraph_format.space_after = Pt(8)
                list_kind = kind
                if kind == 'ol':
                    list_num_id = new_ordered_num(doc, int(ol_m.group(1)))
                else:
                    list_num_id = NUM_TASKS if kind == 'task' else NUM_BULLET
            p = doc.add_paragraph(style='TFG Lista')
            hang = {'ul': LIST_BULLET_HANG, 'ol': LIST_DECIMAL_HANG, 'task': LIST_TASK_HANG}[kind]
            apply_list(p, list_num_id, hang)
            if kind == 'task':
                # el numero de tarea (1.1., 1.2., ...) es contenido: va en negrita,
                # seguido de una tabulacion hasta la sangria francesa
                r = p.add_run(task_m.group(1))
                r.bold = True
                p.add_run().add_tab()
                add_runs(p, task_m.group(2))
            else:
                add_runs(p, item)
            last_list_p = p
            i += 1
            continue

        # Tablas Markdown
        if stripped.startswith('|'):
            rows, i = parse_table_block(lines, i)
            if rows:
                font_size = 10 if len(rows[0]) >= 4 else 11
                build_table(doc, rows, font_size=font_size, landscape=landscape_open)
                if landscape_open:
                    # vuelve a vertical tras la tabla apaisada
                    start_section(doc, landscape=False)
                    landscape_open = False
                else:
                    doc.add_paragraph('', style='Normal')
            continue

        # Titulos (headings)
        m = re.match(r'^(#{1,6})\s+(.*)$', line)
        if m:
            level = len(m.group(1))
            text = m.group(2).strip()
            num_m = HEADING_NUMBER_RE.match(text)
            if text.lower() == 'referencias bibliográficas':
                # El texto del titulo sale tal cual del .md ("Referencias bibliográficas")
                h = doc.add_heading(text, level=1)
                h.paragraph_format.keep_with_next = True   # no queda sola al pie de pagina
                headings.append((h, 1, False, text))
                in_references = True
            elif num_m:
                heading_text = num_m.group(2).strip()
                h = doc.add_heading(heading_text, level=min(level, 5))
                apply_heading_numbering(h, ilvl=min(level, 5) - 1)
                headings.append((h, min(level, 5), True, heading_text))
                heading_count += 1
            else:
                # Subtitulo sin numerar dentro del cuerpo (p. ej. "Tipo de
                # investigacion", "Enfoque de la investigacion"): no forma
                # parte de la jerarquia numerada de la plantilla ni del
                # indice estatico original, se muestra como parrafo en
                # negrita, no como Heading (no entra en el TOC).
                h = doc.add_paragraph(style='TFG Subtitulo sin numerar')
                add_runs(h, text)
            i += 1
            continue

        # Epigrafes de figura/tabla
        cap_m = CAPTION_RE.match(stripped)
        if cap_m:
            kind, num, caption_text = cap_m.groups()
            marker = f'{kind} {num}:'
            if kind == 'Figura':
                imgpath = FIGURE_IMAGES.get(marker)
                if imgpath and marker not in used_images:
                    pic_p = doc.add_paragraph()
                    pic_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    run = pic_p.add_run()
                    run.add_picture(imgpath, width=Cm(14))
                    used_images.add(marker)
                else:
                    # No hay imagen disponible / ya se inserto antes: se deja
                    # visible un marcador de comentario para que el equipo lo
                    # revise, en vez de insertar una imagen incorrecta.
                    warn_p = doc.add_paragraph()
                    warn_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    warn_run = warn_p.add_run(f'[[FALTA IMAGEN: {marker} no disponible o repetida]]')
                    warn_run.italic = True
                cap = doc.add_paragraph(style='Caption')
                label = cap.add_run(marker)
                label.bold = True
                add_runs(cap, ' ' + caption_text)
            else:  # Tabla: el epigrafe va ANTES de la tabla (orden normal del md)
                if next_is_wide_table(lines, i):
                    start_section(doc, landscape=True)
                    landscape_open = True
                cap = doc.add_paragraph(style='Caption')
                cap.paragraph_format.keep_with_next = True
                label = cap.add_run(marker)
                label.bold = True
                add_runs(cap, ' ' + caption_text)
            i += 1
            continue

        # Parrafos normales
        if is_blank(line):
            i += 1
            continue
        if in_references and re.match(r'^\[\d+\]', stripped):
            p = doc.add_paragraph(style='TFG Referencia')
            add_runs(p, fix_reference_punctuation(stripped))
        elif 'Σ' in stripped or '∑' in stripped:
            # Ecuacion MAVT: objeto de ecuacion nativo de Word (OMML) a partir
            # del mismo texto matematico del .md, centrada y numerada (n) a la derecha.
            equation_counter[0] += 1
            # si el .md ya trae la numeracion "(n)" al final, se usa como numero
            # de la ecuacion y se quita del texto matematico (no se imprime dos veces)
            eq_text = stripped
            eq_num = equation_counter[0]
            num_m = re.search(r'\s+\((\d+)\)\s*$', eq_text)
            if num_m:
                eq_num = int(num_m.group(1))
                eq_text = eq_text[:num_m.start()]
            build_equation_paragraph(doc, eq_text, eq_num, _content_width_emu(doc))
        else:
            p = doc.add_paragraph(style='Normal')
            add_runs(p, stripped)
            # Parrafo-rotulo en negrita ("**Preguntas secundarias**", "**Tareas:**")
            # que precede a una lista o tabla: "conservar con el siguiente".
            # Igual para el parrafo introductorio que termina en ":" (precede a una lista).
            if re.fullmatch(r'\*\*[^*]+\*\*', stripped) or stripped.endswith(':'):
                p.paragraph_format.keep_with_next = True
        i += 1

    if toc_anchor is not None and headings:
        build_toc(toc_anchor, headings, pages)
    doc.save(out)
    print(f'OK: saved {out}. Images inserted: {used_images}. Headings numbered: {heading_count}')
    nums = compute_heading_numbers(headings)
    return [(n, h[3]) for n, h in zip(nums, headings)], body_marker


def main(src_md, src_base_docx, out):
    """Genera el .docx con el indice ya poblado. Si hay LibreOffice (soffice)
    y pdftotext, renderiza el documento a PDF, lee en que pagina cae cada
    titulo y regenera el .docx con esos numeros (se repite hasta que el
    resultado es estable: el propio indice ocupa paginas). Si no estan
    disponibles, el indice sale con titulos pero sin numeros de pagina."""
    heads, marker = build_docx(src_md, src_base_docx, out)
    if not toc_pages.available():
        print('AVISO: sin soffice/pdftotext; el indice no lleva numeros de pagina (F9 en Word).')
        return
    work = Path(os.environ.get('TFG_BUILD_DIR', Path(tempfile.gettempdir()) / 'tfg_build')) / 'toc'
    pages = None
    for attempt in range(4):
        new_pages = toc_pages.compute_page_map(out, heads, marker, work)
        if new_pages == pages:
            print(f'Indice estable tras {attempt} regeneraciones: {len(new_pages)} entradas con pagina.')
            return
        pages = new_pages
        build_docx(src_md, src_base_docx, out, pages)
    print('AVISO: el indice no se estabilizo; revisar numeros de pagina.')


if __name__ == '__main__':
    if len(sys.argv) == 4:
        main(sys.argv[1], sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 1:
        main(str(DEFAULT_MD), str(DEFAULT_TEMPLATE), str(DEFAULT_OUT))
    else:
        sys.exit('Uso: md_to_docx_v2.py [<borrador.md> <base_template.docx> <salida.docx>]')
