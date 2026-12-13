#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Construye la presentación oral del anteproyecto de TFG a partir de la
plantilla oficial de la Facultad Politécnica.

Uso:
    python3 .claude/scripts/construir_presentacion.py [--plantilla RUTA] [--salida RUTA]

Fuente de verdad del contenido: trabajo/anteproyecto_borrador.md (preguntas,
objetivos, hipótesis, cronograma, referencias y correos se leen de allí).
Salida: trabajo/Presentacion_TFG_licitaciones.pptx
"""
import argparse
import copy
import math
import re
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt
from lxml import etree

REPO = Path(__file__).resolve().parents[2]
MD = REPO / "trabajo" / "anteproyecto_borrador.md"
IMG = REPO / "trabajo" / "img"
SALIDA = REPO / "trabajo" / "Presentacion_TFG_licitaciones.pptx"
PLANTILLA_REPO = Path(__file__).resolve().parent / "plantilla_presentacion_oral.pptx"
PLANTILLA_UPLOAD = Path(
    "/root/.claude/uploads/2f3f387b-c1b6-5a3c-867f-0a053cf1048a/"
    "0d5b6a6f-Plantilla_de_Presentaci_n_Oral.pptx"
)

# Paleta de la plantilla
NAVY = RGBColor(0x00, 0x20, 0x60)
BLUE = RGBColor(0x1B, 0x4F, 0x9C)
TEXT = RGBColor(0x1A, 0x20, 0x2C)
GRAY = RGBColor(0x4A, 0x55, 0x68)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT = RGBColor(0xEE, 0xF3, 0xFB)
LIGHT2 = RGBColor(0xD6, 0xE2, 0xF5)
BORDER = RGBColor(0xB8, 0xC9, 0xE6)

X0, W0 = 0.92, 11.5          # margen y ancho útil de la plantilla
Y0 = 1.62                    # inicio del contenido bajo el título
YMAX = 6.30                  # el logo empieza en y = 6.34 (esquina inferior derecha)


# ----------------------------------------------------------------- lectura del .md
def leer_md():
    return MD.read_text(encoding="utf-8").split("\n")


def seccion(lines, inicio, fin):
    """Líneas entre el encabezado que empieza con `inicio` y el que empieza con `fin`."""
    i = next(k for k, l in enumerate(lines) if l.startswith(inicio))
    j = next(k for k, l in enumerate(lines) if k > i and l.startswith(fin))
    return lines[i + 1:j]


def siguiente_parrafo(bloque, marcador):
    i = next(k for k, l in enumerate(bloque) if l.strip() == marcador)
    return next(l.strip() for l in bloque[i + 1:] if l.strip())


def datos_md(lines):
    d = {}
    d["titulo"] = lines[8].strip("* ")
    d["autores"] = (lines[10].strip("* ").replace("Por: ", "") + " "
                    + lines[11].strip("* "))
    d["autor1"] = lines[10].replace("Por:", "").strip("* ").strip()
    d["autor2"] = lines[11].strip("* ").lstrip("y ").strip("* ").strip()
    d["orientador"] = lines[13].split(":", 1)[1].strip("* ").strip()
    d["fecha"] = "Diciembre de 2026"
    d["mail1"] = lines[18].strip()
    d["mail2"] = lines[21].strip()
    assert "@" in d["mail1"] and "@" in d["mail2"]
    prob = seccion(lines, "# 1.", "# 2.")
    d["principal"] = siguiente_parrafo(prob, "**Pregunta principal**")
    i = next(k for k, l in enumerate(prob) if l.strip() == "**Preguntas secundarias**")
    d["secundarias"] = [re.sub(r"^\d+\.\s*", "", l.strip()) for l in prob[i + 1:]
                        if re.match(r"^\d+\.\s", l.strip())]
    obj = seccion(lines, "# 3.", "# 4.")
    d["general"] = siguiente_parrafo(obj, "## 3.1. Objetivo general")
    i = next(k for k, l in enumerate(obj) if l.startswith("## 3.2"))
    d["especificos"] = [re.sub(r"^\d+\.\s*", "", l.strip()) for l in obj[i + 1:]
                        if re.match(r"^\d+\.\s", l.strip())]
    hip = seccion(lines, "# 4.", "# 5.")
    d["hipotesis"] = next(l.strip() for l in hip if l.strip())
    # referencias
    refs = {}
    for l in lines:
        m = re.match(r"^\[(\d+)\] (.*)", l)
        if m:
            refs[int(m.group(1))] = l.strip()
    d["refs"] = refs
    # cronograma (Tabla 1): meses por fase = unión de los meses de sus tareas
    crono = seccion(lines, "## 8.2.", "## 8.3.")
    fases, tareas = {}, {}
    for l in crono:
        if not l.startswith("|"):
            continue
        celdas = [c.strip() for c in l.strip().strip("|").split("|")]
        if len(celdas) != 9:
            continue
        m = re.match(r"^\*{0,2}(\d)\. ", celdas[0])
        if m and celdas[0].startswith("**"):
            fases[int(m.group(1))] = [i for i, c in enumerate(celdas[1:]) if "X" in c]
            continue
        m = re.match(r"^(\d)\.(\d)\. ", celdas[0])
        if m:
            tareas[int(m.group(1))] = tareas.get(int(m.group(1)), 0) + 1
    d["fases_meses"], d["tareas_fase"] = fases, tareas
    ope = seccion(lines, "## 8.3.", "# Referencias")
    d["n_variables"] = len([l for l in ope if re.match(r"^\d+\. \*\*", l)])
    return d


# ------------------------------------------------------------------ utilidades pptx
def I(x):
    return Inches(x)


def est_lineas(texto, ancho_in, pt, factor=0.5):
    return max(1, math.ceil(len(texto) * pt * factor / 72.0 / ancho_in))


def run_de(p, spec, size, color, bold, italic):
    if isinstance(spec, tuple):
        texto, o = spec
    else:
        texto, o = spec, {}
    r = p.add_run()
    r.text = texto
    f = r.font
    f.size = Pt(o.get("size", size))
    f.bold = o.get("bold", bold)
    f.italic = o.get("italic", italic)
    f.color.rgb = o.get("color", color)
    return r


def P(*runs, size=20, color=TEXT, bold=False, italic=False, bullet=False,
      align=None, before=0, after=0):
    return dict(runs=runs, size=size, color=color, bold=bold, italic=italic,
                bullet=bullet, align=align, before=before, after=after)


def llenar(tf, paras, anchor=MSO_ANCHOR.TOP, margins=(0.1, 0.05, 0.1, 0.05)):
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = [I(m) for m in margins]
    tf.vertical_anchor = anchor
    ps = tf._txBody.findall(qn("a:p"))
    for extra in ps[1:]:
        tf._txBody.remove(extra)
    for ch in list(ps[0]):
        if ch.tag != qn("a:pPr"):
            ps[0].remove(ch)
    primero = True
    for pd in paras:
        p = tf.paragraphs[0] if primero else tf.add_paragraph()
        primero = False
        for r in pd["runs"]:
            run_de(p, r, pd["size"], pd["color"], pd["bold"], pd["italic"])
        p.alignment = pd["align"] if pd["align"] is not None else PP_ALIGN.LEFT
        p.line_spacing = 0.9
        p.space_before = Pt(pd["before"])
        p.space_after = Pt(pd["after"])
        pPr = p._p.get_or_add_pPr()
        for t in ("a:buNone", "a:buChar", "a:buClr", "a:buFont"):
            for e in pPr.findall(qn(t)):
                pPr.remove(e)
        if pd["bullet"]:
            pPr.set("marL", str(int(Inches(0.3))))
            pPr.set("indent", str(-int(Inches(0.3))))
            clr = etree.SubElement(pPr, qn("a:buClr"))
            etree.SubElement(clr, qn("a:srgbClr")).set("val", "1B4F9C")
            bf = etree.SubElement(pPr, qn("a:buFont"))
            bf.set("typeface", "Arial")
            etree.SubElement(pPr, qn("a:buChar")).set("char", "•")
        else:
            pPr.set("marL", "0")
            pPr.set("indent", "0")
            etree.SubElement(pPr, qn("a:buNone"))


def caja(slide, x, y, w, h, paras=None, fill=None, line=None, line_w=1.0,
         anchor=MSO_ANCHOR.TOP, margins=(0.12, 0.06, 0.12, 0.06),
         shape=MSO_SHAPE.RECTANGLE, name=None):
    sh = slide.shapes.add_shape(shape, I(x), I(y), I(w), I(h))
    if name:
        sh.name = name
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_w)
    sh.shadow.inherit = False
    if paras:
        llenar(sh.text_frame, paras, anchor=anchor, margins=margins)
    else:
        llenar(sh.text_frame, [P("", size=20)], anchor=anchor, margins=margins)
    return sh


def texto(slide, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, margins=(0.05, 0.03, 0.05, 0.03),
          name=None):
    tb = slide.shapes.add_textbox(I(x), I(y), I(w), I(h))
    if name:
        tb.name = name
    llenar(tb.text_frame, paras, anchor=anchor, margins=margins)
    return tb


def linea(slide, x1, y1, x2, y2, color=NAVY, w=2.25, flecha=True, dash=False):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(x1), I(y1), I(x2), I(y2))
    c.line.color.rgb = color
    c.line.width = Pt(w)
    ln = c.line._get_or_add_ln()
    if dash:
        d = etree.SubElement(ln, qn("a:prstDash"))
        d.set("val", "dash")
    if flecha:
        te = etree.SubElement(ln, qn("a:tailEnd"))
        te.set("type", "triangle")
        te.set("w", "med")
        te.set("len", "med")
    return c


def titulo(slide, txt):
    t = slide.shapes.title
    tf = t.text_frame
    p = tf.paragraphs[0]
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    r = p.add_run()
    r.text = txt
    r.font.size = Pt(32)
    r.font.bold = True
    r.font.color.rgb = NAVY
    return t


def quitar_marcador_contenido(slide):
    for ph in list(slide.placeholders):
        if ph.placeholder_format.idx == 1:
            ph._element.getparent().remove(ph._element)


def copiar_logo(origen, destino):
    grp = next(s for s in origen.shapes if s.name == "Group 7")
    nuevo = copy.deepcopy(grp._element)
    for blip in nuevo.iter(qn("a:blip")):
        rid = blip.get(qn("r:embed"))
        parte = origen.part.related_part(rid)
        blip.set(qn("r:embed"), destino.part.relate_to(parte, RT.IMAGE))
    destino.shapes._spTree.append(nuevo)


def notas(slide, segundos, txt):
    slide.notes_slide.notes_text_frame.text = f"[{segundos} s] {txt}"


def renumerar_ids(slide):
    n = 1
    for el in slide.shapes._spTree.iter():
        if el.tag in (qn("p:cNvPr"),):
            if n > 1:
                el.set("id", str(n))
            n += 1


CITAS = {}


def c(orig):
    """Número de cita por orden de primera aparición en la presentación."""
    if orig not in CITAS:
        CITAS[orig] = len(CITAS) + 1
    return f"[{CITAS[orig]}]"


def tarjeta_con_titulo(slide, x, y, w, h, encabezado, paras, alto_enc=0.5):
    caja(slide, x, y, w, alto_enc, [P(encabezado, size=22, bold=True, color=WHITE)],
         fill=NAVY, anchor=MSO_ANCHOR.MIDDLE, margins=(0.15, 0.03, 0.1, 0.03))
    caja(slide, x, y + alto_enc, w, h - alto_enc, paras, fill=LIGHT, line=BORDER,
         margins=(0.15, 0.12, 0.12, 0.06))


# --------------------------------------------------------------------- diapositivas
def nueva(prs, plantilla_s, tit):
    s = prs.slides.add_slide(next(l for l in prs.slide_layouts if l.name == "Title and Content"))
    titulo(s, tit)
    quitar_marcador_contenido(s)
    copiar_logo(plantilla_s, s)
    return s


def s_problema(prs, base, d):
    s = nueva(prs, base, "PLANTEAMIENTO DEL PROBLEMA")
    cw = 5.65
    tarjeta_con_titulo(s, X0, Y0, cw, 3.0, "El problema", [
        P("Ley N.º 7021/2022: principios de transparencia, imparcialidad y valor por dinero "
          + c(1), bullet=True, after=5),
        P("Varios criterios, escalas y ponderaciones: decisión multicriterio", bullet=True, after=5),
        P("El método elegido puede cambiar el orden de las ofertas", bullet=True),
    ])
    tarjeta_con_titulo(s, X0 + cw + 0.2, Y0, cw, 3.0, "La brecha", [
        P("Los antecedentes no comprueban su adecuación a las contrataciones paraguayas",
          bullet=True, after=5),
        P("Sin evidencia de mejoras de la implementación informática frente a la "
          "evaluación manual", bullet=True),
    ])
    caja(s, X0, Y0 + 3.15, W0, 1.4, [
        P("Pregunta principal", size=20, bold=True, color=LIGHT2, after=2),
        P(d["principal"], size=20, color=WHITE),
    ], fill=NAVY, anchor=MSO_ANCHOR.MIDDLE, margins=(0.2, 0.06, 0.2, 0.06))
    notas(s, 35, "Las compras públicas se evalúan con varios criterios, escalas y ponderaciones; "
                 "es un problema multicriterio y el método elegido puede cambiar el orden de las ofertas. "
                 "La brecha: no hay comparación documentada para Paraguay ni evidencia de mejora frente a lo manual. "
                 "De ahí surge la pregunta principal (leerla con tus palabras, no textual).")
    return s


def s_preguntas(prs, base, d):
    s = nueva(prs, base, "PREGUNTAS SECUNDARIAS")
    y = Y0
    ancho_txt = 11.3
    for i, q in enumerate(d["secundarias"], 1):
        lin = est_lineas(q, ancho_txt - 0.22, 20, 0.465)
        h = lin * 0.30 + 0.22
        caja(s, X0 - 0.17, y, 0.55, h, [P(str(i), size=24, bold=True, color=WHITE,
                                          align=PP_ALIGN.CENTER)],
             fill=NAVY, anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
        caja(s, X0 + 0.38, y, ancho_txt, h, [P(q, size=20)], fill=LIGHT, line=BORDER,
             anchor=MSO_ANCHOR.MIDDLE, margins=(0.12, 0.03, 0.1, 0.03))
        y += h + 0.14
    print("preguntas fin y =", round(y, 2))
    notas(s, 30, "La principal (diapositiva anterior) se desagrega en cuatro secundarias que siguen la "
                 "secuencia del trabajo: qué reglas hay que representar, qué métodos conviene usar, "
                 "cómo implementarlos y qué diferencia hay entre evaluar a mano y con el prototipo. "
                 "No leer: resumir cada una en una frase.")
    return s


def s_delimitacion(prs, base, d):
    s = nueva(prs, base, "DELIMITACIÓN")
    filas = [
        ("Temática y temporal", "Licitaciones de Paraguay (portal de la DNCP y PTI) con adjudicaciones de 2023 a 2026"),
        ("Casos", "Ofertas admisibles y comparables por unidad de adjudicación; casos abiertos hasta su fijación (tarea 6.5)"),
        ("Métodos", "Solo métodos de decisión multicriterio, elegidos según criterios de comparación: más de uno, con enfoques de agregación distintos"),
        ("Prototipo web", "Registra ofertas, criterios y parámetros; calcula y permite consultar los resultados"),
    ]
    y, h = Y0, 0.78
    for lab, txt in filas:
        caja(s, X0, y, 3.0, h, [P(lab, size=22, bold=True, color=WHITE)], fill=NAVY,
             anchor=MSO_ANCHOR.MIDDLE, margins=(0.18, 0.03, 0.1, 0.03))
        caja(s, X0 + 3.0, y, W0 - 3.0, h, [P(txt, size=20)], fill=LIGHT, line=BORDER,
             anchor=MSO_ANCHOR.MIDDLE, margins=(0.18, 0.03, 0.12, 0.03))
        y += h + 0.08
    caja(s, X0, y + 0.05, 3.0, 1.05, [P("No alcance", size=22, bold=True, color=NAVY)], fill=WHITE, line=NAVY,
         line_w=3.0, anchor=MSO_ANCHOR.MIDDLE, margins=(0.18, 0.03, 0.1, 0.03))
    caja(s, X0 + 3.0, y + 0.05, W0 - 3.0, 1.05, [P("No gestiona la contratación completa ni adjudica; "
                                                  "sin seguimiento longitudinal; conclusiones solo para los casos seleccionados",
                                                  size=20, bold=True, color=NAVY)],
         fill=WHITE, line=NAVY, line_w=3.0, anchor=MSO_ANCHOR.MIDDLE, margins=(0.18, 0.03, 0.12, 0.03))
    assert y + 1.1 <= YMAX + 0.02, y
    return s


def s_obj_hip(prs, base, d):
    s = nueva(prs, base, "OBJETIVO GENERAL E HIPÓTESIS")
    caja(s, X0, Y0, W0, 1.62, [
        P("Objetivo general", size=22, bold=True, color=LIGHT2, after=2),
        P(d["general"], size=22, color=WHITE),
    ], fill=NAVY, anchor=MSO_ANCHOR.MIDDLE, margins=(0.2, 0.06, 0.2, 0.06))
    h = d["hipotesis"]
    # texto exacto; solo se resaltan fragmentos con negrita
    claves = ["reduce el tiempo de evaluación",
              "apoya la decisión humana en la elección de la mejor oferta con transparencia, trazabilidad y objetividad"]
    runs, resto = [], h
    for k in claves:
        a, _, resto = resto.partition(k)
        runs.append(a)
        runs.append((k, {"bold": True, "color": NAVY}))
    runs.append(resto)
    assert "".join(r if isinstance(r, str) else r[0] for r in runs) == h
    caja(s, X0, Y0 + 1.85, W0, 2.78, [
        P("Hipótesis", size=22, bold=True, color=BLUE, after=3),
        P(*runs, size=22),
    ], fill=LIGHT, line=NAVY, line_w=3.0, anchor=MSO_ANCHOR.MIDDLE,
        margins=(0.25, 0.08, 0.25, 0.08))
    notas(s, 35, "El objetivo general es desarrollar el prototipo web de soporte a la decisión. La hipótesis "
                 "tiene dos partes que luego se contrastan: reduce el tiempo de evaluación y apoya la decisión humana "
                 "con transparencia, trazabilidad y objetividad frente al método manual. Decir 'apoya', no 'reemplaza'.")
    return s


def s_obj_esp(prs, base, d):
    s = nueva(prs, base, "OBJETIVOS ESPECÍFICOS")
    esp = d["especificos"]
    assert len(esp) == 6
    cws = (5.0, 6.3)             # columna derecha más ancha: el objetivo 6 es largo
    for col in range(2):
        y = Y0
        x = X0 if col == 0 else X0 + cws[0] + 0.2
        cw = cws[col]
        for i in range(3):
            n = col * 3 + i
            lin = est_lineas(esp[n], cw - 0.3 - 0.45, 20, 0.47)
            h = lin * 0.285 + 0.16
            caja(s, x, y, cw, h, [
                P((f"{n + 1}.  ", {"bold": True, "color": BLUE}), esp[n], size=20)],
                fill=LIGHT, line=BORDER, anchor=MSO_ANCHOR.MIDDLE, margins=(0.14, 0.04, 0.1, 0.04))
            y += h + 0.1
        print("objetivos col", col, round(y, 2))
    notas(s, 35, "Seis objetivos que siguen el orden del trabajo: identificar casos y reglas (1 y 2), comparar métodos "
                 "(3), definir arquitectura e implementar el prototipo (4 y 5) y evaluarlo (6), con escenarios controlados y, para tiempo y errores, casos reconstruidos. "
                 "Señalar que cada uno corresponde a una o más fases del método.")
    return s


def tabla_generica(s, x, y, anchos, rh, encabezado, filas, size=18, size_h=18):
    gf = s.shapes.add_table(len(filas) + 1, len(anchos), I(x), I(y), I(sum(anchos)), I(rh * (len(filas) + 1)))
    tbl = gf.table
    for j, w in enumerate(anchos):
        tbl.columns[j].width = I(w)
    for r in tbl.rows:
        r.height = I(rh)

    def cel(cell, txt, bold, color, fill, sz):
        cell.margin_left = cell.margin_right = I(0.1)
        cell.margin_top = cell.margin_bottom = I(0.04)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        for rr in list(p.runs):
            rr._r.getparent().remove(rr._r)
        r = p.add_run()
        r.text = txt
        r.font.size = Pt(sz)
        r.font.bold = bold
        r.font.color.rgb = color
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill
        tcPr = cell._tc.get_or_add_tcPr()
        for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
            ln = etree.Element(qn(tag), w="9525")
            sf = etree.SubElement(ln, qn("a:solidFill"))
            etree.SubElement(sf, qn("a:srgbClr")).set("val", "B8C9E6")
            tcPr.append(ln)
        for e in [e for e in tcPr if e.tag == qn("a:solidFill")]:
            tcPr.remove(e)
            tcPr.append(e)

    for j, h in enumerate(encabezado):
        cel(tbl.cell(0, j), h, True, WHITE, NAVY, size_h)
    for i, fila in enumerate(filas, 1):
        fondo = LIGHT if i % 2 else WHITE
        for j, t in enumerate(fila):
            cel(tbl.cell(i, j), t, j == 0, NAVY if j == 0 else TEXT, fondo, size)
    tbl._tbl.tblPr.set("bandRow", "0")
    return tbl


def s_coherencia(prs, base, d):
    s = nueva(prs, base, "COHERENCIA DEL PROYECTO")
    filas = [
        ("P1 Procedimientos y reglas", "OE1 Identificar licitaciones\nOE2 Identificar requisitos y reglas", "Fases 1–2", "Variables 1–2"),
        ("P2 Métodos más apropiados", "OE3 Comparar métodos", "Fase 3", "Variable 3"),
        ("P3 Diseño e implementación del prototipo", "OE4 Definir arquitectura\nOE5 Implementar prototipo", "Fases 4–5", "Variables 4–5"),
        ("P4 Diferencias de tiempo de evaluación y errores", "OE6 Evaluar el prototipo", "Fases 6–8", "Variables 6–11"),
    ]
    assert len(d["secundarias"]) == 4 and len(d["especificos"]) == 6
    tabla_generica(s, X0, Y0 + 0.1, (3.7, 4.0, 1.7, 2.1), 0.85, ("Pregunta", "Objetivos", "Fases", "Variables"),
                   filas, size=18, size_h=18)
    return s


def s_importancia(prs, base, d):
    s = nueva(prs, base, "IMPORTANCIA DEL PROYECTO")
    cw = 5.65
    tarjeta_con_titulo(s, X0, Y0, cw, 3.45, "Fundamentación", [
        P("Evaluar con varios criterios es un problema de decisión multicriterio", bullet=True, after=6),
        P("El cálculo manual puede demandar tiempo y arriesgar errores " + c(7), bullet=True, after=6),
        P("Elegir el método exige una comparación fundamentada", bullet=True),
    ])
    tarjeta_con_titulo(s, X0 + cw + 0.2, Y0, cw, 3.45, "Impacto esperado", [
        P(("Evaluadores: ", {"bold": True, "color": NAVY}), "menos tiempo y menos errores de cálculo", bullet=True, after=6),
        P(("Instituciones: ", {"bold": True, "color": NAVY}), "criterios, ponderaciones y evidencias registrados", bullet=True, after=6),
        P(("Sociedad: ", {"bold": True, "color": NAVY}), "clasificación explicable y verificable", bullet=True, after=6),
        P(("Investigación: ", {"bold": True, "color": NAVY}), "comparación documentada de métodos", bullet=True),
    ])
    caja(s, X0, Y0 + 3.55, W0, 1.1, [
        P("La decisión de adjudicación sigue correspondiendo a las autoridades competentes",
          size=20, italic=True, color=NAVY, align=PP_ALIGN.CENTER, after=4),
        P("Se miden trazabilidad, tiempo y errores (variables 8 a 10) y las variables 6, 7 y 11; "
          "los demás impactos son beneficios esperados", size=20, italic=True, color=NAVY,
          align=PP_ALIGN.CENTER)],
         fill=None, line=NAVY, line_w=1.5, anchor=MSO_ANCHOR.MIDDLE)
    notas(s, 30, "Fundamentación: la evaluación manual con varios criterios consume tiempo y es propensa a errores "
                 "de cálculo, y elegir método requiere comparar. Impacto: cuatro beneficiarios. Cerrar con la aclaración "
                 "importante: el prototipo apoya, la adjudicación sigue siendo de la autoridad. Lo que el trabajo mide es trazabilidad, tiempo y errores; el resto son beneficios esperados, no medidos.")
    return s


def s_marco_metodos(prs, base, d):
    s = nueva(prs, base, "MARCO TEÓRICO: CONCEPTOS CLAVE")
    caja(s, X0, Y0, W0, 0.62, [P("Análisis de decisiones multicriterio: estructurar alternativas, criterios y preferencias",
                                  size=20, bold=True, color=WHITE, align=PP_ALIGN.CENTER)],
         fill=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    metodos = [
        ("MAVT", "Funciones de valor aditivas", 14),
        ("AHP", "Prioridades jerárquicas por comparaciones por pares", 17),
        ("TOPSIS", "Cercanía a la solución ideal", 25),
        ("VIKOR", "Solución de compromiso", 26),
        ("ELECTRE", "Relaciones de sobreclasificación", 18),
        ("PROMETHEE", "Funciones de preferencia y flujos", 16),
        ("MOORA", "Análisis de razones", 19),
    ]
    gap = 0.22
    cw = (W0 - 3 * gap) / 4
    ch = 1.78
    for i, (nombre, desc, ref) in enumerate(metodos):
        fila, col = divmod(i, 4)
        x = X0 + col * (cw + gap)
        y = Y0 + 0.82 + fila * (ch + 0.16)
        cita = c(ref)
        caja(s, x, y, cw, ch, [
            P((nombre + " ", {"bold": True, "color": NAVY, "size": 22}), (cita, {"size": 16, "color": GRAY}), after=4),
            P(desc, size=20),
        ], fill=LIGHT, line=BORDER, margins=(0.14, 0.1, 0.1, 0.05))
        caja(s, x, y, 0.07, ch, fill=BLUE)
    x = X0 + 3 * (cw + gap)
    y = Y0 + 0.82 + (ch + 0.16)
    caja(s, x, y, cw, ch, [P("Ninguno se considera preferible hasta aplicar la comparación (Fase 3)",
                              size=20, italic=True, color=NAVY, align=PP_ALIGN.CENTER)],
         fill=None, line=NAVY, line_w=1.5, anchor=MSO_ANCHOR.MIDDLE)
    notas(s, 40, "Siete enfoques de agregación distintos: valor aditivo, prioridades jerárquicas, cercanía a la "
                 "solución ideal, compromiso, sobreclasificación, flujos de preferencia y razones. Cada uno exige "
                 "información diferente. Insistir en que no se favorece a ninguno: la selección se hará en la Fase 3, "
                 "con los casos y la matriz de comparación.")
    return s


def s_marco_legal(prs, base, d):
    s = nueva(prs, base, "MARCO TEÓRICO: LEGAL Y ANTECEDENTES")
    cw = 5.65
    tarjeta_con_titulo(s, X0, Y0, cw, 3.95, "Marco legal", [
        P(("Ley N.º 7021/2022 ", {"bold": True, "color": NAVY}), c(1) + ": Sistema Nacional de Suministro Público",
          bullet=True, after=9),
        P(("Decreto N.º 2264/2024 ", {"bold": True, "color": NAVY}), c(2) + ": reglamenta la ley; exige criterios ligados al objeto y ponderaciones relativas",
          bullet=True, after=9),
        P(("Ley N.º 2051/2003: ", {"bold": True, "color": NAVY}), "régimen anterior, abrogado",
          bullet=True, after=9),
        P(("PTI: ", {"bold": True, "color": NAVY}), "régimen propio, distinto de la Ley N.º 7021/2022",
          bullet=True),
    ])
    tarjeta_con_titulo(s, X0 + cw + 0.2, Y0, cw, 3.95, "Antecedentes", [
        P("Las fórmulas de puntuación pueden cambiar la oferta seleccionada", bullet=True, after=9),
        P("AHP, TOPSIS y funciones de valor aplicados a ofertas", bullet=True, after=9),
        P("Divulgar el modelo completo favorece la transparencia", bullet=True, after=9),
        P("Ningún antecedente revisado compara métodos en contrataciones paraguayas", bullet=True),
    ])
    caja(s, X0, Y0 + 4.12, W0, 0.55, [P("Casos de la DNCP y del PTI: regímenes distintos, analizados por separado",
                                         size=20, italic=True, color=NAVY, align=PP_ALIGN.CENTER)],
         fill=None, line=NAVY, line_w=1.5, anchor=MSO_ANCHOR.MIDDLE)
    notas(s, 35, "Marco legal: la Ley 7021/2022 y su Decreto reglamentario son el régimen vigente; la Ley 2051/2003 "
                 "rigió antes y el PTI tiene reglas propias, por eso se presentan por separado. Antecedentes: muestran "
                 "que la fórmula importa y que la transparencia exige describir el modelo completo, pero ninguno compara "
                 "métodos para Paraguay. Esa es la brecha.")
    return s


def s_metodo_tipo(prs, base, d):
    s = nueva(prs, base, "MÉTODO: ENFOQUE Y DATOS")
    items = [
        ("Tipo", "Aplicada, con componente de I+D tecnológico"),
        ("Enfoque", "Cuantitativo: indicadores definidos antes de medir"),
        ("Alcance", "Descriptivo y comparativo"),
        ("Diseño", "Documental retrospectivo (no experimental) y comparación controlada manual vs. prototipo"),
        ("Población y muestra", "Procedimientos de la DNCP y del PTI; muestreo no probabilístico intencional"),
        ("Tratamiento de datos", "Matriz de extracción con fuente, verificación cruzada y depuración; sin suponer datos"),
    ]
    gap = 0.2
    cw = (W0 - 2 * gap) / 3
    ch = 2.2
    for i, (lab, txt) in enumerate(items):
        fila, col = divmod(i, 3)
        x = X0 + col * (cw + gap)
        y = Y0 + fila * (ch + 0.22)
        caja(s, x, y, cw, 0.5, [P(lab, size=22, bold=True, color=WHITE)], fill=NAVY,
             anchor=MSO_ANCHOR.MIDDLE, margins=(0.15, 0.03, 0.1, 0.03))
        caja(s, x, y + 0.5, cw, ch - 0.5, [P(txt, size=20)], fill=LIGHT, line=BORDER,
             anchor=MSO_ANCHOR.MIDDLE, margins=(0.15, 0.05, 0.12, 0.05))
    notas(s, 50, "Investigación aplicada con desarrollo tecnológico, enfoque cuantitativo y alcance descriptivo y "
                 "comparativo. El diseño combina un componente documental retrospectivo, sin modificar los datos, con una "
                 "comparación controlada: los dos investigadores hacen las mismas tareas a mano, en una hoja de cálculo de uso general sin plantillas preprogramadas, y con el prototipo. "
                 "Casos de la DNCP y del PTI por muestreo intencional; cada dato se vincula con su fuente y se verifica de forma cruzada.")
    return s


def s_metodo_fases(prs, base, d):
    s = nueva(prs, base, "MÉTODO: DISEÑO EN 8 FASES")
    nombres = [
        "Recopilación y preselección de los casos de estudio",
        "Extracción y verificación de los datos y las reglas",
        "Comparación y selección de los métodos multicriterio",
        "Especificación y diseño del prototipo web",
        "Desarrollo y verificación del prototipo web",
        "Preparación de la evaluación comparativa",
        "Ejecución de las pruebas",
        "Análisis y documentación de los resultados",
    ]
    bw, bh, gap = 2.65, 1.7, 0.3
    ys = [Y0 + 0.02, Y0 + 0.02 + bh + 0.5]
    pos = {}
    for i in range(8):
        fila, k = divmod(i, 4)
        col = k if fila == 0 else 3 - k
        x = X0 + col * (bw + gap)
        y = ys[fila]
        pos[i] = (x, y)
        caja(s, x, y, bw, bh, [P((f"{i + 1}. ", {"bold": True}), nombres[i], size=20, color=WHITE)],
             fill=NAVY if i != 4 else BLUE, anchor=MSO_ANCHOR.MIDDLE, margins=(0.14, 0.05, 0.1, 0.05))
    for i in range(7):
        (x1, y1), (x2, y2) = pos[i], pos[i + 1]
        if i < 3:
            linea(s, x1 + bw, y1 + bh / 2, x2, y2 + bh / 2, color=GRAY)
        elif i == 3:
            linea(s, x1 + bw / 2, y1 + bh, x2 + bw / 2, y2, color=GRAY)
        else:
            linea(s, x1, y1 + bh / 2, x2 + bw, y2 + bh / 2, color=GRAY)
    # retorno 7 -> 5
    (x7, y7), (x5, y5) = pos[6], pos[4]
    yb = y7 + bh + 0.27
    linea(s, x7 + bw / 2, y7 + bh, x7 + bw / 2, yb, color=BLUE, flecha=False, dash=True)
    linea(s, x7 + bw / 2, yb, x5 + bw / 2, yb, color=BLUE, flecha=False, dash=True)
    linea(s, x5 + bw / 2, yb, x5 + bw / 2, y5 + bh, color=BLUE, flecha=True, dash=True)
    texto(s, x7 + bw / 2 + 0.1, yb + 0.03, 4.4, 0.75,
          [P("Correcciones: nueva fijación y repetición de las pruebas afectadas", size=20,
             italic=True, color=BLUE)])
    texto(s, X0, yb - 0.08, 4.3, 0.62,
          [P("Predominantemente secuenciales, con superposiciones y retornos", size=20,
             italic=True, color=NAVY)])
    notas(s, 60, "Ocho fases predominantemente secuenciales definidas a partir de los objetivos específicos. Fases 1 y 2: componente "
                 "documental, casos y reglas. Fase 3: comparación y selección de métodos. Fases 4 y 5: diseño y desarrollo del "
                 "prototipo. Fases 6 a 8: preparar y ejecutar las pruebas y analizar resultados. La flecha punteada indica "
                 "que, si las pruebas detectan correcciones, se vuelve a la Fase 5 y se repiten las pruebas afectadas.")
    return s


def s_metodo_proto(prs, base, d):
    s = nueva(prs, base, "MÉTODO: PROTOTIPO Y VALIDACIÓN")
    LX, LW, LH, GAP = 2.2, 10.6, 1.05, 0.32
    ys = [Y0 + k * (LH + GAP) for k in range(3)]

    def capa(y, nombre, cajas, anchos, flechas=True):
        caja(s, LX, y, LW, LH, [P(nombre, size=16, bold=True, color=NAVY)], fill=LIGHT, line=BORDER,
             margins=(0.12, 0.03, 0.1, 0.02))
        x = LX + 0.1
        centros = []
        for k, (t, w) in enumerate(zip(cajas, anchos)):
            caja(s, x, y + 0.36, w, 0.62, [P(t, size=15, color=TEXT, align=PP_ALIGN.CENTER)],
                 fill=WHITE, line=BLUE, line_w=1.25, anchor=MSO_ANCHOR.MIDDLE, margins=(0.04, 0.02, 0.04, 0.02))
            if flechas and k < len(cajas) - 1:
                linea(s, x + w, y + 0.67, x + w + 0.2, y + 0.67, color=GRAY, w=1.5)
            centros.append(x)
            x += w + 0.2

    capa(ys[0], "Capa de presentación (interfaz)",
         ["Registro del caso", "Configuración de reglas", "Incorporación de ofertas", "Revisión de datos",
          "Resultados y trazabilidad"], [1.92] * 5)
    capa(ys[1], "Lógica de evaluación (motor de cálculo)",
         ["Verificación de requisitos obligatorios", "Puntuación por criterio", "Agregación",
          "Ordenamiento y desempate"], [3.1, 2.4, 1.9, 2.4])
    capa(ys[2], "Almacenamiento (base de datos)",
         ["Procedimientos, ofertas, criterios, reglas, evidencias y resultados",
          "Registro de cada ejecución: datos, parámetros, fecha y versión"], [6.3, 3.9], flechas=False)
    # Evaluador
    caja(s, 0.55, ys[0] + 0.25, 1.35, 0.6, [P("Evaluador", size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER)],
         fill=NAVY, anchor=MSO_ANCHOR.MIDDLE, margins=(0.02, 0.02, 0.02, 0.02), shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    c1 = linea(s, 1.9, ys[0] + 0.55, LX, ys[0] + 0.55, color=NAVY, w=2)
    ln = c1.line._get_or_add_ln()
    he = etree.SubElement(ln, qn("a:headEnd"))
    he.set("type", "triangle")
    # flechas entre capas
    def vflecha(x, y1, y2, doble=False, color=NAVY):
        c = linea(s, x, y1, x, y2, color=color, w=2)
        if doble:
            e = etree.SubElement(c.line._get_or_add_ln(), qn("a:headEnd"))
            e.set("type", "triangle")

    y1b = ys[0] + LH
    vflecha(5.0, y1b, ys[1])
    texto(s, 5.1, y1b, 3.6, GAP, [P("datos y reglas configuradas", size=14, color=GRAY)],
          anchor=MSO_ANCHOR.MIDDLE, margins=(0.03, 0, 0, 0))
    vflecha(9.4, ys[1], y1b)
    texto(s, 9.5, y1b, 3.3, GAP, [P("puntuaciones y ordenamiento", size=14, color=GRAY)],
          anchor=MSO_ANCHOR.MIDDLE, margins=(0.03, 0, 0, 0))
    y2b = ys[1] + LH
    vflecha(5.0, y2b, ys[2], doble=True)
    texto(s, 5.1, y2b, 3.6, GAP, [P("lectura y almacenamiento", size=14, color=GRAY)],
          anchor=MSO_ANCHOR.MIDDLE, margins=(0.03, 0, 0, 0))
    caja(s, 0.55, 5.55, 12.2, 0.72, [P(("Instrumentos y validación: ", {"bold": True, "color": NAVY}),
                                        "hoja de cálculo de uso general y prototipo, con los mismos datos y reglas; tiempo y errores "
                                        "con casos reconstruidos; expertos externos con cuestionario Likert de 1 a 5", size=18)],
         fill=LIGHT, line=NAVY, line_w=1.5, anchor=MSO_ANCHOR.MIDDLE, margins=(0.15, 0.03, 0.12, 0.03))
    notas(s, 55, "Arquitectura en tres capas: el evaluador usa la interfaz (registro del caso, reglas, ofertas, revisión y "
                 "resultados con trazabilidad); el motor de cálculo verifica requisitos, puntúa, agrega y ordena; la base de datos "
                 "guarda todo y el registro de cada ejecución para reproducirla. Así el motor se verifica aparte de la interfaz. "
                 "Validación: mismos casos a mano (hoja de cálculo de uso general) y con el prototipo; tiempo y errores se miden con los casos reconstruidos y los escenarios controlados sirven para correcta aplicación y reproducibilidad; cuestionario a expertos externos.")
    return s


def s_metodo_crono(prs, base, d):
    s = nueva(prs, base, "MÉTODO: CRONOGRAMA")
    meses = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago"]
    nombres = ["1. Recopilación de casos", "2. Extracción y verificación", "3. Comparación de métodos",
               "4. Diseño del prototipo", "5. Desarrollo y verificación", "6. Preparación de pruebas",
               "7. Ejecución de pruebas", "8. Análisis y resultados"]
    assert sum(d["tareas_fase"].values()) == 45 and len(d["tareas_fase"]) == 8
    lw, tw, mw = 4.1, 1.1, 0.79
    hh, rh = 0.5, 0.5
    y = Y0
    xm = X0 + lw + tw
    caja(s, X0, y, lw, hh, [P("Fase", size=18, bold=True, color=WHITE)], fill=NAVY, anchor=MSO_ANCHOR.MIDDLE,
         margins=(0.12, 0.02, 0.05, 0.02))
    caja(s, X0 + lw, y, tw, hh, [P("Tareas", size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER)],
         fill=NAVY, anchor=MSO_ANCHOR.MIDDLE, margins=(0.02, 0.02, 0.02, 0.02))
    for j, m in enumerate(meses):
        caja(s, xm + j * mw, y, mw, hh, [P(m, size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER)],
             fill=NAVY, line=WHITE, line_w=0.75, anchor=MSO_ANCHOR.MIDDLE, margins=(0, 0, 0, 0))
    for i in range(8):
        yr = y + hh + i * rh
        fondo = LIGHT if i % 2 == 0 else WHITE
        caja(s, X0, yr, lw + tw + 8 * mw, rh, fill=fondo, line=BORDER, line_w=0.5)
        texto(s, X0, yr, lw, rh, [P(nombres[i], size=18, bold=False)], anchor=MSO_ANCHOR.MIDDLE,
              margins=(0.12, 0.02, 0.05, 0.02))
        texto(s, X0 + lw, yr, tw, rh, [P(str(d["tareas_fase"][i + 1]), size=18, bold=True, color=NAVY,
                                           align=PP_ALIGN.CENTER)], anchor=MSO_ANCHOR.MIDDLE,
              margins=(0, 0, 0, 0))
        ms = d["fases_meses"][i + 1]
        a, b = min(ms), max(ms)
        assert ms == list(range(a, b + 1)), f"fase {i + 1} con meses discontinuos"
        caja(s, xm + a * mw + 0.04, yr + 0.1, (b - a + 1) * mw - 0.08, rh - 0.2, fill=NAVY,
             shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    for j in range(9):
        xg = xm + j * mw
        ln = linea(s, xg, y + hh, xg, y + hh + 8 * rh, color=BORDER, w=0.5, flecha=False)
    texto(s, X0, y + hh + 8 * rh + 0.1, 8.6, 0.45,
          [P("45 tareas en 8 fases · enero a agosto de 2027", size=20, bold=True, color=NAVY)])
    notas(s, 45, "El trabajo se ejecuta entre enero y agosto de 2027, con 45 tareas repartidas en las ocho fases. "
                 "Las primeras fases son consecutivas; hay solapes planificados: por ejemplo, la convocatoria de los expertos "
                 "arranca durante el desarrollo, y la preparación de pruebas se superpone con el final del desarrollo. "
                 "La Fase 5 concentra más tareas junto con la Fase 3.")
    return s


def tabla_ops(prs, base, d):
    s = nueva(prs, base, "MÉTODO: VARIABLES E INDICADORES")
    filas = [
        ("OE1 Identificar casos", "1. Completitud documental",
         "Casos examinados, preseleccionados, descartados e incluidos"),
        ("OE2 Requisitos y reglas", "2. Parámetros y reglas",
         "Cantidad de requisitos y criterios; reglas con su fuente"),
        ("OE3 Comparar métodos", "3. Compatibilidad de métodos",
         "Compatibilidad, propiedades demostradas y sensibilidad"),
        ("OE4 Arquitectura", "4. Cobertura de herramientas",
         "% de requerimientos cubiertos por las herramientas"),
        ("OE5 Implementar", "5. Operatividad funcional",
         "% de funciones verificadas respecto de las previstas"),
        ("OE6 Evaluar el prototipo", "6. Correcta aplicación de métodos",
         "% de pruebas concordantes con la referencia, por método"),
        (None, "7. Reproducibilidad", "% de pares de ejecuciones equivalentes, por método"),
        (None, "8. Nivel de trazabilidad", "% de resultados con trazabilidad completa"),
        (None, "9. Duración de la evaluación", "Minutos por caso y modalidad (casos reconstruidos)"),
        (None, "10. Frecuencia de errores", "Cantidad y proporción de errores (casos reconstruidos)"),
        (None, "11. Validación de expertos", "Mediana por dimensión y % de ítems con valoración ≥ 4"),
    ]
    assert len(filas) == d["n_variables"] == 11
    rh = 0.385
    gf = s.shapes.add_table(len(filas) + 1, 3, I(X0), I(Y0), I(W0), I(rh * (len(filas) + 1)))
    tbl = gf.table
    for j, w in enumerate((2.45, 3.25, 5.8)):
        tbl.columns[j].width = I(w)
    for r in tbl.rows:
        r.height = I(rh)

    def celda(cell, txt, bold=False, color=TEXT, fill=None, size=15):
        cell.margin_left = cell.margin_right = I(0.08)
        cell.margin_top = cell.margin_bottom = I(0.03)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        for rr in list(p.runs):
            rr._r.getparent().remove(rr._r)
        r = p.add_run()
        r.text = txt
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        if fill is not None:
            cell.fill.solid()
            cell.fill.fore_color.rgb = fill
        tcPr = cell._tc.get_or_add_tcPr()
        for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
            ln = etree.Element(qn(tag), w="9525")
            sf = etree.SubElement(ln, qn("a:solidFill"))
            etree.SubElement(sf, qn("a:srgbClr")).set("val", "B8C9E6")
            tcPr.append(ln)
        # el relleno debe ir después de las líneas: reordenar (lnL..lnB antes de solidFill)
        fills = [e for e in tcPr if e.tag in (qn("a:solidFill"), qn("a:noFill"))]
        for e in fills:
            tcPr.remove(e)
            tcPr.append(e)

    for j, h in enumerate(("Objetivo específico", "Variable", "Indicador")):
        celda(tbl.cell(0, j), h, bold=True, color=WHITE, fill=NAVY, size=16)
    for i, (oe, var, ind) in enumerate(filas, 1):
        fondo = LIGHT if i % 2 else WHITE
        celda(tbl.cell(i, 0), oe or "", bold=True, color=NAVY, fill=fondo)
        celda(tbl.cell(i, 1), var, fill=fondo)
        celda(tbl.cell(i, 2), ind, fill=fondo)
    tbl.cell(6, 0).merge(tbl.cell(11, 0))
    tbl.cell(6, 0).vertical_anchor = MSO_ANCHOR.MIDDLE
    # evitar el estilo por defecto con bandas
    tblPr = tbl._tbl.tblPr
    tblPr.set("bandRow", "0")
    tblPr.set("firstRow", "1")
    notas(s, 45, "Cada objetivo específico se mide con variables e indicadores definidos antes de medir: 11 variables en total. "
                 "Los primeros cinco objetivos se verifican con conteos y porcentajes de avance; el objetivo 6 concentra seis variables: "
                 "correcta aplicación, reproducibilidad, trazabilidad, duración, errores y validación de expertos. "
                 "No leer la tabla: destacar duración y errores, que se miden con casos reconstruidos y responden la pregunta secundaria 4; las variables 6 y 7 usan también escenarios controlados.")
    return s


NOTAS_FINAL = [
    (15, "Presentarse: nombres, carrera y orientador. Decir el título en una frase: métodos multicriterio para evaluar licitaciones, con un prototipo web."),
    (15, "Anticipar los seis bloques. Avisar que el Método ocupa la mayor parte del tiempo porque es lo que más se evalúa."),
    (55, "Las compras públicas se evalúan con varios criterios, escalas y ponderaciones, y la ley exige transparencia e imparcialidad. "
         "Eso es un problema multicriterio, y el método elegido puede cambiar el orden de las ofertas. "
         "La brecha: los antecedentes no comprueban su adecuación a Paraguay ni mejoras de una implementación informática frente a lo manual. "
         "De ahí la pregunta principal; decirla con palabras propias."),
    (45, "La pregunta principal se abre en cuatro secundarias que siguen el orden del trabajo: qué reglas hay que representar, "
         "qué métodos conviene usar, cómo implementarlos y qué diferencia hay entre evaluar a mano y con el prototipo. "
         "Resumir cada una en una frase, sin leer."),
    (50, "Cuatro límites: el recorte temático y temporal (DNCP y PTI, 2023 a 2026), los casos que entran (sin número fijo: pueden sumarse hasta su fijación en la tarea 6.5), "
         "que solo se comparan métodos multicriterio, y más de uno, y qué hace el prototipo. Detenerse en el recuadro de no alcance: no gestiona la contratación completa, no adjudica, "
         "no hace seguimiento longitudinal y las conclusiones valen solo para los casos seleccionados."),
    (55, "El objetivo general es desarrollar el prototipo web de soporte a la decisión. La hipótesis tiene dos partes que luego se contrastan: "
         "reduce el tiempo de evaluación y apoya la decisión humana con transparencia, trazabilidad y objetividad frente al método manual. "
         "Decir 'apoya', no 'reemplaza'."),
    (40, "Seis objetivos específicos que siguen el orden del trabajo: identificar casos y reglas (1 y 2), comparar métodos (3), "
         "definir arquitectura e implementar (4 y 5) y evaluar el prototipo (6): escenarios controlados y, para tiempo de evaluación y errores de cálculo, casos reconstruidos. "
         "Cada uno corresponde a una o más fases del método."),
    (35, "Esta tabla muestra la coherencia: las cuatro preguntas se agrupan sobre los seis objetivos. La pregunta 1 cubre los objetivos 1 y 2, "
         "la 2 el objetivo 3, la 3 los objetivos 4 y 5 y la 4 el objetivo 6. Cada objetivo tiene su fase y su variable, "
         "de modo que todo lo que se pregunta se ejecuta y se mide."),
    (40, "Fundamentación: la evaluación manual con varios criterios puede demandar tiempo y errores de cálculo, y elegir método exige comparar. "
         "Impacto: evaluadores, instituciones, sociedad e investigación. Cerrar con dos aclaraciones: el prototipo apoya y la adjudicación sigue siendo de la autoridad; "
         "y el trabajo solo mide trazabilidad, tiempo y errores (variables 8 a 10) más las variables 6, 7 y 11: los demás impactos son beneficios esperados, no medidos."),
    (45, "Siete enfoques de agregación distintos: valor aditivo, prioridades jerárquicas, cercanía a la solución ideal, compromiso, "
         "sobreclasificación, flujos de preferencia y razones. Cada uno exige información diferente. "
         "Insistir en que no se favorece a ninguno: la selección se hace en la Fase 3, con los casos y la matriz de comparación."),
    (45, "Marco legal: la Ley 7021/2022 y su Decreto son el régimen vigente; la Ley 2051/2003 rigió antes y el PTI tiene reglas propias, "
         "por eso los casos de ambos se analizan por separado. Antecedentes: la fórmula de puntuación importa y la transparencia exige "
         "describir el modelo completo, pero ninguno compara métodos para Paraguay."),
    (70, "Qué es: investigación aplicada con componente de desarrollo tecnológico, de enfoque cuantitativo y alcance descriptivo y comparativo. "
         "Por qué: los indicadores se definen antes de medir para no sesgar las conclusiones. "
         "Diseño: un componente documental retrospectivo, sin modificar datos, y una comparación controlada en la que los dos investigadores "
         "hacen las mismas tareas a mano, en una hoja de cálculo de uso general sin plantillas preprogramadas, y con el prototipo. "
         "Datos: casos de la DNCP y del PTI por muestreo intencional; cada dato se vincula con su fuente y se verifica de forma cruzada."),
    (90, "Ocho fases predominantemente secuenciales, con las superposiciones y los retornos que se indican, definidas a partir de los objetivos específicos. Fases 1 y 2: casos y reglas, el componente documental; los casos no son un conjunto cerrado y, si resultan insuficientes, se vuelve a la tarea 1.1. "
         "Fase 3: comparar y seleccionar métodos antes de programar nada; se implementa más de un método, con enfoques de agregación distintos; solo se descartan los incompatibles con los pliegos, los no determinables se mantienen con supuestos explícitos y pueden sumarse otros métodos del marco teórico. Fases 4 y 5: diseño y desarrollo del prototipo, con cálculos de "
         "referencia independientes del código. Fases 6 a 8: preparar y ejecutar las pruebas y analizar los resultados. "
         "La flecha punteada: si las pruebas detectan correcciones, se vuelve a la Fase 5 y se repiten las pruebas afectadas."),
    (85, "Arquitectura en tres capas: el evaluador usa la interfaz; el motor de cálculo verifica requisitos, puntúa, agrega y ordena; "
         "la base guarda los datos y el registro de cada ejecución. Por qué: así el motor se verifica aparte de la interfaz y cada resultado "
         "se puede reproducir. Cómo se mide: los investigadores evalúan los mismos casos a mano (hoja de cálculo de uso general) y con el prototipo, "
         "se comparan tiempo y errores contra un cálculo de referencia con los casos reconstruidos, los escenarios controlados se usan para correcta aplicación y reproducibilidad, y expertos externos responden un cuestionario Likert. "
         "Se dice que la automatización reduce cuando la mediana de las diferencias por pares, manual menos automatizada, es positiva y favorable en la mayoría de los pares; sin pruebas de significación y válido solo para los casos estudiados."),
    (70, "El trabajo corre de enero a agosto de 2027, con 45 tareas repartidas en las ocho fases. Hay solapes planificados: la convocatoria de "
         "expertos arranca durante el desarrollo y la preparación de pruebas se superpone con el final del desarrollo. "
         "Las Fases 3 y 5 concentran más tareas. Cada barra muestra los meses que ocupa la fase."),
    (75, "No leer la tabla. Cada objetivo se mide con variables e indicadores definidos antes de medir: son 11 variables. "
         "Los objetivos 1 a 5 se verifican con conteos y porcentajes; el objetivo 6 concentra seis variables: correcta aplicación, "
         "reproducibilidad, trazabilidad, duración, errores y validación de expertos. Destacar duración y errores: se miden con los casos reconstruidos (variables 9 y 10) y responden la pregunta 4; las variables 6 y 7 usan además escenarios controlados."),
    (15, "No se lee. Dejar visible la diapositiva; las referencias están en formato IEEE, numeradas por orden de cita."),
    (25, "Agradecer al tribunal y al orientador y abrir la ronda de preguntas. Dejar visibles los correos."),
]


def ref_texto(d, orig):
    return d["refs"][orig]


def renumerar_ref(txt, nuevo):
    return re.sub(r"^\[\d+\]", f"[{nuevo}]", txt)


def construir(plantilla, salida):
    d = datos_md(leer_md())
    prs = Presentation(str(plantilla))
    sl = list(prs.slides)
    portada, indice, modelo, refs_s, cierre = sl
    base = indice  # origen del logo

    # ---- portada
    for sh in portada.shapes:
        if sh.name == "TextBox 9":
            sh.top, sh.left, sh.width, sh.height = I(2.55), I(0.92), I(11.5), I(2.0)
            p = sh.text_frame.paragraphs[0]
            p.runs[0].text = d["titulo"]
            p.runs[0].font.size = Pt(40)
            sh.text_frame.word_wrap = True
        if sh.name == "TextBox 10":
            sh.top, sh.left, sh.width, sh.height = I(4.85), I(0.92), I(11.5), I(1.6)
            ps = sh.text_frame.paragraphs
            ps[0].runs[0].text = d["autor1"] + " y " + d["autor2"]
            ps[1].runs[0].text = "Orientador: " + d["orientador"]
            ps[2].runs[0].text = d["fecha"]
            for p in ps[1:]:
                p.runs[0].font.size = Pt(20)
    notas(portada, 15, "Presentarse: nombres, carrera y orientador. Título del trabajo en una frase: métodos "
                       "multicriterio aplicados a la evaluación de licitaciones, con un prototipo web.")
    notas(indice, 15, "Mostrar el orden de la exposición en seis bloques. Anticipar que el mayor tiempo se dedica al Método, "
                      "que es lo que se evalúa con mayor énfasis.")

    # ---- diapositivas nuevas, en orden de exposición
    nuevas = [
        s_problema(prs, base, d), s_preguntas(prs, base, d), s_delimitacion(prs, base, d),
        s_obj_hip(prs, base, d), s_obj_esp(prs, base, d), s_coherencia(prs, base, d), s_importancia(prs, base, d),
        s_marco_metodos(prs, base, d), s_marco_legal(prs, base, d),
        s_metodo_tipo(prs, base, d), s_metodo_fases(prs, base, d), s_metodo_proto(prs, base, d),
        s_metodo_crono(prs, base, d), tabla_ops(prs, base, d),
    ]

    # ---- referencias: solo las citadas, numeradas por primera aparición
    for ph in refs_s.placeholders:
        if ph.placeholder_format.idx == 0:
            tit = ph.text_frame.paragraphs[0].runs[0]
            tit.font.size = Pt(32)
        if ph.placeholder_format.idx == 1:
            cont = ph
    orden = sorted(CITAS, key=CITAS.get)
    lineas = {o: renumerar_ref(ref_texto(d, o), CITAS[o]) for o in orden}
    chars = [len(lineas[o]) for o in orden]
    corte = min(range(1, len(orden)),
                key=lambda k: abs(sum(chars[:k]) - sum(chars[k:])))
    izq, der = orden[:corte], orden[corte:]
    colw = 5.75

    def paras_ref(lst):
        return [P(lineas[o], size=14, color=TEXT, after=4) for o in lst]

    cont.left, cont.top, cont.width, cont.height = I(0.62), I(1.5), I(colw), I(5.6)
    llenar(cont.text_frame, paras_ref(izq), margins=(0.05, 0.03, 0.05, 0.03))
    texto(refs_s, 0.62 + colw + 0.2, 1.5, colw, 4.8, paras_ref(der))
    notas(refs_s, 5, "No se lee. Dejar la diapositiva visible mientras se responde el cierre; las referencias "
                     "siguen el formato IEEE y están numeradas en el orden en que se citan en la presentación.")

    # ---- cierre
    for ph in list(cierre.placeholders):
        if ph.placeholder_format.idx == 0:
            ph.text_frame.paragraphs[0].runs[0].font.size = Pt(32)
        if ph.placeholder_format.idx == 1:
            ph._element.getparent().remove(ph._element)
    for sh in cierre.shapes:
        if sh.name == "TextBox 15":
            sh.left, sh.top, sh.width, sh.height = I(0.92), I(2.6), I(11.5), I(2.6)
            llenar(sh.text_frame, [
                P(d["autor1"], size=28, bold=True, color=NAVY, align=PP_ALIGN.CENTER),
                P(d["mail1"], size=26, color=GRAY, align=PP_ALIGN.CENTER, after=14),
                P(d["autor2"], size=28, bold=True, color=NAVY, align=PP_ALIGN.CENTER),
                P(d["mail2"], size=26, color=GRAY, align=PP_ALIGN.CENTER),
            ], anchor=MSO_ANCHOR.TOP)
    notas(cierre, 15, "Agradecer al tribunal y al orientador y abrir la ronda de preguntas. Dejar visibles los correos.")

    # ---- quitar la diapositiva modelo y ordenar
    lst = prs.slides._sldIdLst
    ids = {id(s): sid for s, sid in zip(prs.slides, list(lst))}
    sid_modelo = ids[id(modelo)]
    prs.part.drop_rel(sid_modelo.get(qn("r:id")))
    lst.remove(sid_modelo)
    orden_final = [portada, indice] + nuevas + [refs_s, cierre]
    elems = [ids[id(s)] for s in orden_final]
    for e in list(lst):
        lst.remove(e)
    for e in elems:
        lst.append(e)

    for sl_, (seg, tx) in zip(orden_final, NOTAS_FINAL):
        sl_.notes_slide.notes_text_frame.text = f"[{seg} s] {tx}"
    assert len(orden_final) == len(NOTAS_FINAL)
    for s in nuevas:
        renumerar_ids(s)
    prs.save(str(salida))
    return d


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--plantilla", default=None)
    ap.add_argument("--salida", default=str(SALIDA))
    a = ap.parse_args()
    pl = Path(a.plantilla) if a.plantilla else (PLANTILLA_REPO if PLANTILLA_REPO.exists() else PLANTILLA_UPLOAD)
    construir(pl, Path(a.salida))
    print("OK:", a.salida)
