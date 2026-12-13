#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Construye la presentación oral del anteproyecto de TFG con el diseño de
`plantilla_presentacion_diseno.pptx` (16:9, tarjetas, tablas y cronograma con
formas nativas, plantilla institucional de la Facultad Politécnica).

Uso:
    python3 .claude/scripts/construir_presentacion.py [--plantilla RUTA] [--salida RUTA]

Fuente de verdad del contenido: trabajo/anteproyecto_borrador.md. De allí se leen
literalmente la pregunta principal y las secundarias, los objetivos, la hipótesis,
la lista de tareas y el cronograma (Tabla 1), la operacionalización (Tabla 2) y las
referencias. La numeración de las citas es la del documento (1 a 42); en las
diapositivas de referencias figuran solo las fuentes citadas en la presentación,
ordenadas por su número del documento.

Se conservan de la plantilla de diseño la portada, el índice y la diapositiva de
cierre (se editan sus textos); el resto se construye con formas que replican el
estilo del diseño (mismos colores de tema, esquinas, bordes y tipografía).
"""
import argparse
import re
from functools import lru_cache
from pathlib import Path
from xml.sax.saxutils import escape

from lxml import etree
from PIL import ImageFont
from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.util import Pt

REPO = Path(__file__).resolve().parents[2]
MD = REPO / "trabajo" / "anteproyecto_borrador.md"
SALIDA = REPO / "trabajo" / "Presentacion_TFG_licitaciones.pptx"
PLANTILLA = Path(__file__).resolve().parent / "plantilla_presentacion_diseno.pptx"

NSA = "http://schemas.openxmlformats.org/drawingml/2006/main"
NSP = "http://schemas.openxmlformats.org/presentationml/2006/main"
NSDECL = f'xmlns:a="{NSA}" xmlns:p="{NSP}"'

X0, W0 = 0.98, 11.35          # margen izquierdo y ancho útil del diseño
RIGHT = X0 + W0               # 12.33
Y0 = 1.55                     # inicio del contenido bajo el título
YMAX = 6.25                   # el logo ocupa x > 9.77 desde y = 6.34
YMAX_LEFT = 6.85              # a la izquierda del logo se puede bajar más

AVISOS = []

# ------------------------------------------------------------ medición de texto
_FONTS = {
    False: "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
    True: "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
}
_F = {}


def _font(b):
    if b not in _F:
        try:
            _F[b] = ImageFont.truetype(_FONTS[b], 100)
        except OSError:                      # sin Inter: aproximación con otra fuente
            _F[b] = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
                                       % ("-Bold" if b else ""), 100)
    return _F[b]


@lru_cache(maxsize=None)
def _w(word, b):
    return _font(b).getlength(word)


def n_lineas(texto, ancho_in, pt, bold=False):
    """Líneas que ocupa `texto` en `ancho_in` pulgadas a `pt` puntos (Inter, conservador)."""
    W = ancho_in * 72 / pt * 100
    sp = _font(bold).getlength(" ")
    n, cur = 0, 0.0
    for par in texto.split("\n"):
        n += 1
        cur = 0.0
        for w in par.split():
            x = _w(w, bold)
            if cur and cur + sp + x > W:
                n += 1
                cur = 0.0
            elif cur:
                cur += sp + x
                continue
            if x > W:                      # palabra más larga que la línea (URL): se corta
                n += int(x // W)
                cur = x % W
            else:
                cur = x
    return n


def alto_texto(texto, ancho_in, pt, bold=False, interl=1.21):
    return n_lineas(texto, ancho_in, pt, bold) * pt * interl / 72


# ----------------------------------------------------------------- lectura del .md
def leer_md():
    return MD.read_text(encoding="utf-8").split("\n")


def seccion(lines, inicio, fin):
    i = next(k for k, l in enumerate(lines) if l.startswith(inicio))
    j = next(k for k, l in enumerate(lines) if k > i and l.startswith(fin))
    return lines[i + 1:j]


def siguiente_parrafo(bloque, marcador):
    i = next(k for k, l in enumerate(bloque) if l.strip() == marcador)
    return next(l.strip() for l in bloque[i + 1:] if l.strip())


def celdas(l):
    return [c.strip() for c in l.strip().strip("|").split("|")]


def datos_md(lines):
    d = {}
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
    d["refs"] = {int(m.group(1)): l.strip() for l in lines
                 for m in [re.match(r"^\[(\d+)\] (.*)", l)] if m}
    # Tabla 1: fases (meses) y tareas (número y nombre)
    crono = seccion(lines, "## 8.2.", "## 8.3.")
    fases, tareas = {}, {}
    for l in crono:
        if not l.startswith("|"):
            continue
        c = celdas(l)
        if len(c) != 9:
            continue
        m = re.match(r"^\*\*(\d)\. (.*)\*\*$", c[0])
        if m:
            f = int(m.group(1))
            fases[f] = {"nombre": m.group(2), "meses": [k for k, x in enumerate(c[1:]) if "X" in x]}
            continue
        m = re.match(r"^(\d)\.(\d)\. (.*)$", c[0])
        if m:
            tareas.setdefault(int(m.group(1)), []).append(
                (f"{m.group(1)}.{m.group(2)}", m.group(3), [k for k, x in enumerate(c[1:]) if "X" in x]))
    d["fases"], d["tareas"] = fases, tareas
    # Tabla 2
    ope = seccion(lines, "## 8.3.", "# Referencias")
    filas = [celdas(l) for l in ope if l.startswith("|")]
    filas = [f for f in filas if len(f) == 4 and not set("".join(f)) <= set("-: ")]
    d["tabla2_cab"] = filas[0]
    d["tabla2"] = filas[1:]
    # variables de 8.3 (nombre y definición) para controles
    d["variables"] = [re.match(r"^\d+\. \*\*(.*?):\*\*", l).group(1)
                      for l in ope if re.match(r"^\d+\. \*\*", l)]
    return d


# ------------------------------------------------------------------ XML de formas
def emu(x):
    return int(round(x * 914400))


def _clr(c):
    if c is None:
        return ""
    if re.fullmatch(r"[0-9A-Fa-f]{6}", c):
        return f'<a:solidFill><a:srgbClr val="{c}"/></a:solidFill>'
    return f'<a:solidFill><a:schemeClr val="{c}"/></a:solidFill>'


def rpr(sz, b=False, i=False, color="tx1"):
    return (f'<a:rPr lang="es-PY" sz="{int(round(sz * 100))}"{" b=\"1\"" if b else ""}'
            f'{" i=\"1\"" if i else ""} dirty="0">{_clr(color)}</a:rPr>')


def trozos(texto, sz, color, bold, italic=False):
    """`**negrita**` y `__cursiva__` dentro del texto -> lista (texto, b, i)."""
    out = []
    for k, parte in enumerate(re.split(r"(\*\*.+?\*\*)", texto)):
        if not parte:
            continue
        if k % 2 == 1:
            out.append((parte[2:-2], True, italic))
        else:
            out.append((parte, bold, italic))
    return out


class Par:
    """Un párrafo: runs ya troceados, tamaño, color y formato."""

    def __init__(self, texto, sz=16, color="tx1", bold=False, italic=False, bullet=False,
                 algn=None, aft=0, bef=0, runs=None, marl=None, ind=None):
        self.texto, self.sz, self.color, self.bold, self.italic = texto, sz, color, bold, italic
        self.bullet, self.algn, self.aft, self.bef = bullet, algn, aft, bef
        self.runs = runs      # lista explícita de (texto, sz, color, bold)
        self.marl, self.ind = marl, ind

    def xml(self):
        ppr = []
        if self.bullet:
            ml, ind = 203200, -203200
        elif self.marl is not None:
            ml, ind = emu(self.marl), emu(self.ind or 0)
        else:
            ml, ind = 0, 0
        attrs = f'{" algn=\"%s\"" % self.algn if self.algn else ""} marL="{ml}" indent="{ind}"'
        inner = ""
        if self.bef:
            inner += f'<a:spcBef><a:spcPts val="{int(self.bef * 100)}"/></a:spcBef>'
        if self.aft:
            inner += f'<a:spcAft><a:spcPts val="{int(self.aft * 100)}"/></a:spcAft>'
        if self.bullet:
            inner += '<a:buSzPct val="100000"/><a:buChar char="&#8226;"/>'
        else:
            inner += "<a:buNone/>"
        ppr = f"<a:pPr{attrs}>{inner}</a:pPr>"
        runs = ""
        if self.runs:
            for t, sz, color, b in self.runs:
                runs += f'<a:r>{rpr(sz, b, False, color)}<a:t>{escape(t)}</a:t></a:r>'
        else:
            for t, b, i in trozos(self.texto, self.sz, self.color, self.bold, self.italic):
                runs += f'<a:r>{rpr(self.sz, b, i, self.color)}<a:t>{escape(t)}</a:t></a:r>'
        return f'<a:p>{ppr}{runs}<a:endParaRPr lang="es-PY" sz="{int(self.sz * 100)}" dirty="0"/></a:p>'

    def alto(self, ancho_in):
        ancho = ancho_in - (0.222 if self.bullet else (self.marl or 0))
        if self.runs:
            texto = "".join(r[0] for r in self.runs)
            bold = sum(len(r[0]) for r in self.runs if r[3]) > 0.6 * len(texto)
        else:
            texto = self.texto.replace("**", "")
            bold = self.bold
        return alto_texto(texto, ancho, self.sz, bold) + (self.aft + self.bef) / 72


def alto_pars(pars, ancho_in):
    return sum(p.alto(ancho_in) for p in pars)


class Lienzo:
    """Contenedor de formas de una diapositiva."""

    def __init__(self, slide):
        self.slide = slide
        self.tree = slide.shapes._spTree
        self.nid = max([int(e.get("id")) for e in self.tree.iter() if e.tag.endswith("}cNvPr")] + [1]) + 1

    def _add(self, xml):
        el = etree.fromstring(xml)
        self.tree.append(el)
        self.nid += 1
        return el

    def forma(self, nombre, x, y, w, h, prst="roundRect", radio=0.2, fill="bg2", linea="accent3"):
        adj = ""
        if prst == "roundRect":
            v = min(50000, int(radio / min(w, h) * 100000))
            adj = f'<a:avLst><a:gd name="adj" fmla="val {v}"/></a:avLst>'
        else:
            adj = "<a:avLst/>"
        ln = (f'<a:ln w="12700">{_clr(linea)}<a:prstDash val="solid"/></a:ln>' if linea else "<a:ln/>")
        fl = _clr(fill) if fill else "<a:noFill/>"
        return self._add(
            f'<p:sp {NSDECL}><p:nvSpPr><p:cNvPr id="{self.nid}" name="{nombre}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="{prst}">{adj}</a:prstGeom>{fl}{ln}</p:spPr></p:sp>')

    def texto(self, x, y, w, h, pars, anchor="t", nombre="Texto"):
        if isinstance(pars, Par):
            pars = [pars]
        if alto_pars(pars, w) > h + 0.03:
            AVISOS.append(f"desborde {alto_pars(pars, w):.2f} > {h:.2f}: {(pars[0].texto or pars[0].runs[0][0])[:50]}")
        cuerpo = "".join(p.xml() for p in pars)
        return self._add(
            f'<p:sp {NSDECL}><p:nvSpPr><p:cNvPr id="{self.nid}" name="{nombre}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln/></p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" rtlCol="0" anchor="{anchor}"/>'
            f'<a:lstStyle/>{cuerpo}</p:txBody></p:sp>')

    def linea(self, x, y1, y2, color="accent3", w=9525):
        return self._add(
            f'<p:sp {NSDECL}><p:nvSpPr><p:cNvPr id="{self.nid}" name="Línea"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{emu(x)}" y="{emu(y1)}"/><a:ext cx="0" cy="{emu(y2 - y1)}"/></a:xfrm>'
            f'<a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:noFill/>'
            f'<a:ln w="{w}">{_clr(color)}<a:prstDash val="solid"/></a:ln></p:spPr></p:sp>')

    # ---- componentes del diseño
    def tarjeta(self, x, y, w, h, fill="bg2", radio=0.2):
        return self.forma("Tarjeta", x, y, w, h, "roundRect", radio, fill, "accent3")

    def recuadro(self, x, y, w, h, radio=0.2):
        return self.forma("Recuadro", x, y, w, h, "roundRect", radio, "accent4", None)

    def numero(self, x, y, txt, w=0.71, h=0.63):
        self.forma("Número", x, y, w, h, "roundRect", 0.1, "tx2", None)
        self.texto(x, y, w, h, Par(txt, 20, "bg1", True, algn="ctr"), "ctr", "Número texto")

    def tabla(self, x, y, anchos, filas, altos):
        """filas: lista de listas de celdas; celda = dict(pars, fill, rowspan, vmerge, anchor)."""
        grid = "".join(f'<a:gridCol w="{emu(a)}"/>' for a in anchos)
        borde = "".join(
            f'<a:{t} w="12700" cap="flat" cmpd="sng" algn="ctr"><a:solidFill><a:srgbClr val="DAE4EF"/></a:solidFill>'
            f'<a:prstDash val="solid"/><a:round/><a:headEnd type="none" w="med" len="med"/>'
            f'<a:tailEnd type="none" w="med" len="med"/></a:{t}>' for t in ("lnL", "lnR", "lnT", "lnB"))
        trs = ""
        for fila, h in zip(filas, altos):
            tcs = ""
            for c in fila:
                if c.get("vmerge"):
                    tcs += ('<a:tc vMerge="1"><a:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="es-PY"/></a:p>'
                            '</a:txBody><a:tcPr/></a:tc>')
                    continue
                rs = f' rowSpan="{c["rowspan"]}"' if c.get("rowspan") else ""
                cuerpo = "".join(p.xml() for p in c["pars"])
                tcs += (f'<a:tc{rs}><a:txBody><a:bodyPr/><a:lstStyle/>{cuerpo}</a:txBody>'
                        f'<a:tcPr marL="64008" marR="64008" marT="27432" marB="27432" anchor="{c.get("anchor", "ctr")}">'
                        f'{borde}<a:solidFill><a:srgbClr val="{c["fill"]}"/></a:solidFill></a:tcPr></a:tc>')
            trs += f'<a:tr h="{emu(h)}">{tcs}</a:tr>'
        return self._add(
            f'<p:graphicFrame {NSDECL}><p:nvGraphicFramePr><p:cNvPr id="{self.nid}" name="Tabla"/>'
            f'<p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
            f'<p:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(sum(anchos))}" cy="{emu(sum(altos))}"/></p:xfrm>'
            f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
            f'<a:tbl><a:tblPr/><a:tblGrid>{grid}</a:tblGrid>{trs}</a:tbl></a:graphicData></a:graphic></p:graphicFrame>')


# ------------------------------------------------------------- utilidades de pptx
class Deck:
    def __init__(self, plantilla):
        self.prs = Presentation(str(plantilla))
        self.layout = next(l for l in self.prs.slide_layouts if l.name == "CONTENIDO")
        self.originales = list(self.prs.slides._sldIdLst)
        self.nuevas = []
        self.notas = {}          # slide_id -> (segundos, texto)
        self.titulos = {}

    def slide(self, titulo, segundos, notas):
        s = self.prs.slides.add_slide(self.layout)
        t = s.placeholders[104]
        t.text_frame.text = titulo
        bp = t.text_frame._txBody.find(qn("a:bodyPr"))
        for k, v in (("wrap", "square"), ("lIns", "0"), ("tIns", "0"), ("rIns", "0"), ("bIns", "0"), ("anchor", "ctr")):
            bp.set(k, v)
        self.notas[s.slide_id] = (segundos, notas)
        self.titulos[s.slide_id] = titulo
        self.nuevas.append(s)
        return s, Lienzo(s)


def poner_texto(shape, texto, sz=None):
    """Reemplaza el texto del primer párrafo conservando el formato de su primer run."""
    p = shape.text_frame.paragraphs[0]
    p.runs[0].text = texto
    for r in p.runs[1:]:
        r._r.getparent().remove(r._r)
    if sz:
        p.runs[0].font.size = Pt(sz)


def forma_con_texto(slide, txt):
    return next(sh for sh in slide.shapes if sh.has_text_frame and sh.text_frame.text.strip() == txt)


def ref_ieee(d, n):
    return d["refs"][n]


# ============================================================= CONTENIDO (por diapositiva)
CITADAS = set()


def cita(*ns):
    CITADAS.update(ns)
    return ", ".join(f"[{n}]" for n in ns)


def s_problema(D, d):
    s, L = D.slide("Planteamiento del problema", 45,
        "Las compras públicas se evalúan con varios criterios, escalas y ponderaciones, y la ley exige "
        "eficiencia, imparcialidad, transparencia y valor por dinero. Eso es un problema multicriterio, y el "
        "método elegido puede cambiar el orden de las ofertas. La brecha: los antecedentes no determinan la "
        "adecuación de los métodos a las contrataciones paraguayas ni comprueban mejoras de una implementación "
        "informática frente a lo manual.")
    izq = [f"Ley N.º 7021/2022: eficiencia, imparcialidad, transparencia y valor por dinero {cita(1)}",
           f"Varios criterios, escalas y ponderaciones: decisión multicriterio {cita(3)}",
           f"El método elegido puede cambiar el orden de las ofertas {cita(4)}"]
    der = ["Los antecedentes no determinan la adecuación de los métodos a las contrataciones paraguayas",
           "No comprueban mejoras de una implementación informática frente al procedimiento manual"]
    h = 4.3
    for sz in (22, 21, 20, 19, 18, 17):
        pi = [Par(t, sz, bullet=True, aft=10) for t in izq]
        pd = [Par(t, sz, bullet=True, aft=10) for t in der]
        if max(alto_pars(pi, 5.0), alto_pars(pd, 5.0)) <= h - 0.95:
            break
    L.tarjeta(X0, Y0, 5.55, h, "bg2", 0.15)
    L.texto(X0 + 0.27, Y0 + 0.25, 5.0, 0.3, Par("EL PROBLEMA", 14, "accent2", True))
    L.texto(X0 + 0.27, Y0 + 0.8, 5.0, h - 0.95, pi)
    L.tarjeta(X0 + 5.8, Y0, 5.55, h, "bg1", 0.15)
    L.texto(X0 + 6.07, Y0 + 0.25, 5.0, 0.3, Par("LA BRECHA", 14, "accent1", True))
    L.texto(X0 + 6.07, Y0 + 0.8, 5.0, h - 0.95, pd)
    return s


def s_pregunta_principal(D, d):
    s, L = D.slide("Pregunta principal", 20,
        "Es la pregunta que guía todo el trabajo; decirla con palabras propias. Aclarar que optimizar la decisión "
        "comparativa significa reducir el tiempo y los errores de cálculo y aumentar la trazabilidad, no mejorar "
        "la calidad de la adjudicación.")
    L.recuadro(X0, 1.75, W0, 3.7, 0.15)
    L.texto(X0 + 0.45, 2.05, 6.0, 0.3, Par("PREGUNTA PRINCIPAL", 14, "accent2", True))
    L.texto(X0 + 0.45, 2.6, W0 - 0.9, 2.7, Par(d["principal"], 30, "tx2", True))
    return s


def s_preguntas(D, d):
    s, L = D.slide("Preguntas secundarias", 40,
        "La pregunta principal se abre en cuatro secundarias que siguen el orden del trabajo: qué reglas hay que "
        "representar, qué métodos conviene usar, cómo implementarlos y qué diferencia hay, en tiempo de "
        "evaluación y errores de cálculo, entre evaluar a mano y con el prototipo. Resumir cada una en una frase, "
        "sin leer.")
    sec = d["secundarias"]
    assert len(sec) == 4
    anc = 9.7
    for sz in (18, 17, 16):
        alts = [max(0.95, alto_texto(t, anc, sz) + 0.3) for t in sec]
        if sum(alts) + 3 * 0.1 <= YMAX - Y0 + 0.05:
            break
    y = Y0 - 0.05
    gap = (YMAX - y - sum(alts)) / 3
    gap = min(max(gap, 0.08), 0.3)
    for i, (t, a) in enumerate(zip(sec, alts), 1):
        L.tarjeta(X0, y, W0, a, "bg2" if i % 2 else "bg1", 0.15)
        L.numero(X0 + 0.2, y + (a - 0.63) / 2, f"{i:02d}")
        L.texto(X0 + 1.15, y, anc, a, Par(t, sz), "ctr")
        y += a + gap
    assert y - gap <= YMAX + 0.05, f"preguntas: {y - gap:.2f}"
    return s


def s_delimitacion(D, d):
    s, L = D.slide("Delimitación", 45,
        "Cuatro límites. Temático y temporal: licitaciones de Paraguay de distintos sectores, con adjudicaciones "
        "de 2023 a 2026, del portal de la DNCP y del PTI. Casos: varias ofertas admisibles y comparables por unidad "
        "de adjudicación; el conjunto está abierto y se fija en la tarea 6.5. Métodos: solo multicriterio, más de "
        "uno, con enfoques de agregación distintos, y el conjunto no queda cerrado. Prototipo: registra, calcula y "
        "consulta. Detenerse en el recuadro de no alcance: no gestiona la contratación completa, no adjudica "
        "automáticamente y las conclusiones valen solo para los casos seleccionados.")
    filas = [
        ("Temática y temporal", "Licitaciones de Paraguay de distintos sectores y objetos, con adjudicaciones de 2023 a 2026: "
                                "portal de la DNCP y documentación pública del PTI (régimen propio)"),
        ("Casos", "Según los pliegos, ofertas e informes disponibles; varias ofertas admisibles y comparables por unidad "
                  "de adjudicación. Casos abiertos hasta fijarse en la tarea 6.5"),
        ("Métodos", "Solo métodos de decisión multicriterio, elegidos según el problema y la información; más de uno, "
                    "con enfoques de agregación distintos; el conjunto no queda cerrado"),
        ("Prototipo web", "Registra ofertas, criterios y parámetros, calcula y permite consultar datos y reglas; "
                          "se evalúa con casos reconstruidos y escenarios controlados"),
    ]
    L.tarjeta(X0, Y0 - 0.05, W0, 3.62, "bg2", 0.15)
    for k, (a, b) in enumerate(filas):
        y = Y0 + 0.1 + k * 0.86
        L.forma("Punto", X0 + 0.3, y + 0.1, 0.12, 0.12, "ellipse", fill="accent1", linea=None)
        L.texto(X0 + 0.58, y, 2.6, 0.45, Par(a, 17, "tx2", True))
        L.texto(X0 + 3.3, y, 7.75, 0.85, Par(b, 16))
        assert alto_texto(b, 7.75, 16) <= 0.85, f"delimitación fila {k}"
    y5 = Y0 + 3.75
    L.recuadro(X0, y5, W0, YMAX - y5, 0.2)
    L.texto(X0 + 0.58, y5, 2.6, YMAX - y5, Par("No alcance", 17, "tx2", True), "ctr")
    L.texto(X0 + 3.3, y5, 7.75, YMAX - y5, Par(
        "No gestiona la contratación completa ni adjudica; sin seguimiento longitudinal; "
        "conclusiones solo para los casos seleccionados", 16, "tx2", True), "ctr")
    assert alto_texto("No gestiona la contratación completa ni adjudica; sin seguimiento longitudinal; "
                      "conclusiones solo para los casos seleccionados", 7.75, 16, True) <= YMAX - y5
    return s


def s_objetivo_general(D, d):
    s, L = D.slide("Objetivo general", 20,
        "El objetivo general es desarrollar el prototipo web de soporte a la decisión para evaluar ofertas de "
        "licitación pública en Paraguay con métodos multicriterio. Decir 'soporte', no 'reemplazo'.")
    L.recuadro(X0, 1.75, W0, 3.1, 0.25)
    L.texto(X0 + 0.4, 2.05, 6.0, 0.3, Par("OBJETIVO GENERAL", 14, "accent2", True))
    L.texto(X0 + 0.4, 2.6, 10.55, 2.5, Par(d["general"], 26, "tx2", True))
    return s


def s_obj_esp(D, d, idx, titulo, segundos, notas):
    s, L = D.slide(titulo, segundos, notas)
    anc = 9.7
    for sz in (22, 21, 20, 19, 18, 17):
        alts = [max(1.1, alto_texto(d["especificos"][i], anc, sz) + 0.4) for i in idx]
        if sum(alts) + 0.3 <= YMAX - Y0:
            break
    y = Y0
    for i, a in zip(idx, alts):
        L.tarjeta(X0, y, W0, a, "bg2", 0.15)
        L.numero(X0 + 0.2, y + (a - 0.63) / 2, f"{i + 1:02d}")
        L.texto(X0 + 1.2, y, anc, a, Par(d["especificos"][i], sz), "ctr")
        y += a + 0.15
    assert y - 0.15 <= YMAX, f"objetivos {titulo}: {y - 0.15:.2f}"
    return s


def s_hipotesis(D, d):
    s, L = D.slide("Hipótesis", 35,
        "La hipótesis tiene dos partes que luego se contrastan: el prototipo reduce el tiempo de evaluación, y "
        "apoya la decisión humana con transparencia, trazabilidad y objetividad frente a los métodos manuales. "
        "Decir 'apoya', no 'reemplaza'. Vale para contrataciones con adjudicaciones publicadas entre 2023 y 2026.")
    h = d["hipotesis"]
    marca = "reduce el tiempo de evaluación y apoya la decisión humana en la elección de la mejor oferta con transparencia, trazabilidad y objetividad"
    assert marca in h
    a, b = h.split(marca)
    L.tarjeta(X0, 1.7, W0, 4.2, "bg2", 0.1)
    L.texto(X0 + 0.4, 1.98, 6.0, 0.3, Par("HIPÓTESIS", 14, "accent2", True))
    p = Par("", 22, runs=[(a, 22, "tx1", False), (marca, 22, "tx2", True), (b, 22, "tx1", False)])
    L.texto(X0 + 0.4, 2.5, 10.55, 3.2, p)
    assert alto_pars([p], 10.55) <= 3.2, alto_pars([p], 10.55)
    return s


def s_coherencia(D, d):
    s, L = D.slide("Coherencia del proyecto", 30,
        "Esta tabla muestra la simetría entre preguntas y objetivos: la pregunta 1 cubre los objetivos 1 y 2, la "
        "2 el objetivo 3, la 3 los objetivos 4 y 5 y la 4 el objetivo 6. Cada objetivo tiene su fase y sus "
        "variables, de modo que todo lo que se pregunta se ejecuta y se mide.")
    cab = ["Pregunta secundaria", "Objetivos específicos", "Fases", "Variables"]
    datos = [
        ("P1 Procedimientos de evaluación: requisitos y reglas", "OE1 Identificar licitaciones\nOE2 Identificar requisitos y reglas", "Fases 1–2", "Variables 1–2"),
        ("P2 Métodos más apropiados", "OE3 Comparar métodos", "Fase 3", "Variable 3"),
        ("P3 Diseño e implementación del prototipo web", "OE4 Definir arquitectura y herramientas\nOE5 Implementar prototipo web", "Fases 4–5", "Variables 4–5"),
        ("P4 Tiempo de evaluación y errores de cálculo", "OE6 Evaluar el prototipo web", "Fases 6–8", "Variables 6–11"),
    ]
    anchos = [3.8, 4.1, 1.65, 1.8]
    sz = 17

    def cel(t, fill, bold=False, color="19263A", sz=sz):
        ps = [Par(x, sz, color, bold) for x in t.split("\n")]
        return {"pars": ps, "fill": fill}
    filas = [[cel(c, "062359", True, "FFFFFF") for c in cab]]
    altos = [0.45]
    for k, r in enumerate(datos):
        fill = "F2F7FC" if k % 2 == 0 else "FFFFFF"
        filas.append([cel(r[0], fill, True, "062359"), cel(r[1], fill), cel(r[2], fill), cel(r[3], fill)])
        altos.append(max(alto_texto(r[0], anchos[0] - 0.14, sz, True),
                         sum(alto_texto(x, anchos[1] - 0.14, sz) for x in r[1].split("\n"))) + 0.18)
    L.tabla(X0, Y0, anchos, filas, altos)
    yb = Y0 + sum(altos) * 1.08 + 0.2
    L.recuadro(X0, yb, W0, 0.65, 0.25)
    L.texto(X0 + 0.3, yb, W0 - 0.6, 0.65, Par(
        "Cada pregunta tiene sus objetivos, fases y variables: lo que se pregunta se ejecuta y se mide", 16, "tx2", True), "ctr")
    assert yb + 0.65 <= YMAX, yb + 0.65
    return s


def s_importancia(D, d):
    s, L = D.slide("Importancia del proyecto", 35,
        "Fundamentación: evaluar con varios criterios es un problema multicriterio, el cálculo manual puede "
        "demandar tiempo y errores, y la fórmula elegida puede cambiar la oferta seleccionada. Impacto: "
        "evaluadores, instituciones, sociedad e investigación. Se miden las variables 6 a 11; los demás impactos "
        "son beneficios esperados, no medidos. El prototipo apoya y la adjudicación sigue siendo de la "
        "autoridad competente.")
    h = 3.7
    L.tarjeta(X0, Y0, 5.55, h, "bg2", 0.2)
    L.texto(X0 + 0.27, Y0 + 0.2, 5.0, 0.3, Par("FUNDAMENTACIÓN", 14, "accent2", True))
    L.texto(X0 + 0.27, Y0 + 0.65, 5.0, h - 0.75, [
        Par(f"Evaluar con varios criterios es un problema de decisión multicriterio {cita(3)}", 17, bullet=True, aft=8),
        Par(f"El cálculo manual puede demandar tiempo y presentar errores {cita(7)}", 17, bullet=True, aft=8),
        Par(f"La fórmula de puntuación puede cambiar la oferta seleccionada {cita(9)}", 17, bullet=True, aft=8),
    ])
    L.tarjeta(X0 + 5.8, Y0, 5.55, h, "bg1", 0.2)
    L.texto(X0 + 6.07, Y0 + 0.2, 5.0, 0.3, Par("IMPACTO", 14, "accent1", True))
    L.texto(X0 + 6.07, Y0 + 0.65, 5.0, h - 0.75, [
        Par("**Evaluadores:** menos tiempo y menos errores de cálculo (medido: variables 9\u00a0y\u00a010)", 17, bullet=True, aft=6),
        Par("**Instituciones:** registro de criterios y evidencias (medido: variable 8)", 17, bullet=True, aft=6),
        Par("**Sociedad:** clasificación explicable (beneficio esperado, no medido)", 17, bullet=True, aft=6),
        Par("**Investigación:** comparación documentada (beneficio esperado, no medido)", 17, bullet=True, aft=6),
    ])
    y2 = Y0 + h + 0.2
    L.recuadro(X0, y2, W0, YMAX - y2, 0.2)
    L.texto(X0 + 0.3, y2, W0 - 0.6, YMAX - y2, Par(
        "Se miden las variables 6 a 11; los demás impactos son beneficios esperados. La adjudicación sigue "
        "correspondiendo a las autoridades competentes", 16, "tx2", True), "ctr")
    for tx in (d,):
        pass
    return s


METODOS = [
    ("MAVT", 14, "Funciones de valor aditivas"),
    ("AHP", 17, "Prioridades jerárquicas por comparaciones por pares"),
    ("TOPSIS", 25, "Cercanía a la solución ideal"),
    ("VIKOR", 26, "Solución de compromiso"),
    ("ELECTRE", 18, "Relaciones de sobreclasificación"),
    ("PROMETHEE", 16, "Funciones de preferencia y flujos"),
    ("MOORA", 19, "Análisis de razones"),
]


def s_marco_metodos(D, d):
    s, L = D.slide("Marco teórico: conceptos clave", 35,
        "Siete enfoques de agregación distintos: valor aditivo, prioridades jerárquicas, cercanía a la solución "
        "ideal, compromiso, sobreclasificación, flujos de preferencia y razones. Cada uno exige información "
        "diferente y tiene ventajas y dificultades. Insistir en que no se favorece a ninguno: no hay método "
        "preferido de antemano y la selección se hace en la Fase 3, con los casos y la matriz de comparación.")
    L.recuadro(X0, Y0, W0, 0.8, 0.25)
    L.texto(X0 + 0.3, Y0, W0 - 0.6, 0.8, Par(
        "Análisis de decisiones multicriterio: estructurar alternativas, criterios y preferencias", 17, "tx2", True), "ctr")
    tw, th, gx, gy = 2.7, 1.7, 0.1633, 0.2
    for k, (nom, ref, desc) in enumerate(METODOS + [(None, None, None)]):
        col, fila = k % 4, k // 4
        x = X0 + col * (tw + gx)
        y = Y0 + 0.95 + fila * (th + gy)
        L.tarjeta(x, y, tw, th, "bg2" if k < 7 else "bg1", 0.15)
        if k < 7:
            CITADAS.add(ref)
            L.texto(x + 0.22, y + 0.16, tw - 0.4, 0.4, Par("", 18, runs=[(nom, 18, "tx2", True), (f"  [{ref}]", 14, "accent5", False)]))
            L.texto(x + 0.22, y + 0.7, tw - 0.4, 0.9, Par(desc, 15))
        else:
            L.texto(x + 0.2, y, tw - 0.4, th, Par("Sin método preferido de antemano: se selecciona en la Fase\u00a03", 15, "tx2", True, algn="ctr"), "ctr")
    return s


def s_marco_legal(D, d):
    s, L = D.slide("Marco teórico: marco legal", 25,
        "La Ley 7021/2022 y su Decreto 2264/2024 son el régimen vigente: evaluación según los criterios del pliego, "
        "valor por dinero, criterios ligados al objeto y ponderaciones relativas. La Ley 2051/2003 rigió antes y es "
        "hoy transitoria, y el PTI tiene reglas propias; por eso los casos de ambos se analizan por separado.")
    filas = [
        (f"Ley N.º 7021/2022 {cita(1)}", "Evaluación según los criterios del pliego y el valor por dinero"),
        (f"Decreto N.º 2264/2024 {cita(2)}", "Criterios ligados al objeto contractual y ponderaciones relativas"),
        (f"Ley N.º 2051/2003 {cita(32)}", "Régimen anterior, de aplicación transitoria"),
        ("Parque Tecnológico Itaipu (PTI)", "Régimen propio, distinto de la Ley N.º 7021/2022"),
    ]
    ch, gap = 0.85, 0.12
    for k, (a, b) in enumerate(filas):
        y = Y0 - 0.05 + k * (ch + gap)
        L.tarjeta(X0, y, W0, ch, "bg2" if k % 2 == 0 else "bg1", 0.15)
        L.forma("Punto", X0 + 0.3, y + ch / 2 - 0.06, 0.12, 0.12, "ellipse", fill="accent1", linea=None)
        L.texto(X0 + 0.6, y, 4.3, ch, Par(a, 18, "tx2", True), "ctr")
        L.texto(X0 + 5.0, y, 6.1, ch, Par(b, 18), "ctr")
    y2 = Y0 - 0.05 + 4 * (ch + gap) + 0.1
    L.recuadro(X0, y2, W0, YMAX - y2, 0.25)
    L.texto(X0 + 0.3, y2, W0 - 0.6, YMAX - y2, Par("Casos de la DNCP y del PTI: regímenes distintos, analizados por separado", 17, "tx2", True), "ctr")
    return s


def apellidos_y_anio(ref):
    """'[8] R. Mateus, J. A. Ferreira y J. Carreira, “...”, ... sept. 2010. ...' -> ('Mateus, Ferreira y Carreira', 2010)."""
    cuerpo = re.sub(r"^\[\d+\] ", "", ref)
    autores = cuerpo.split(", “")[0]
    nombres = [a.strip() for a in re.split(r",\s+|\s+y\s+", autores) if a.strip()]
    sur = []
    for n in nombres:
        toks = [t for t in n.split() if not re.fullmatch(r"(?:[A-ZÁÉÍÓÚ]\.(?:-[A-Z]\.)?)", t)]
        sur.append(" ".join(toks))
    resto = re.split(r"\[En línea\]|Accedido", cuerpo)[0]
    anio = int(re.findall(r"\b((?:19|20)\d\d)\b", resto)[-1])
    if len(sur) == 1:
        nom = sur[0]
    elif len(sur) == 2:
        nom = f"{sur[0]} y {sur[1]}"
    elif len(sur) == 3:
        nom = f"{sur[0]}, {sur[1]} y {sur[2]}"
    else:
        nom = f"{sur[0]} et al."
    return nom, anio


# antecedentes de la sección 7.2 del documento, en su orden: (n.º de referencia, aporte en una línea)
ANTECEDENTES = [
    (8, "Transparencia y divulgación del modelo completo de evaluación"),
    (38, "Oferta más ventajosa según criterios de capacidad y porcentaje de honorarios"),
    (33, "Métodos de evaluación desde la economía: relación entre precio y calidad"),
    (39, "AHP y TOPSIS difuso para seleccionar contratistas de infraestructura (Colombia)"),
    (9, "Comparación de 38 fórmulas: la fórmula elegida puede cambiar el resultado"),
    (24, "AHP en la contratación pública italiana, contrastado con una suma ponderada"),
    (40, "Marco para evaluar ofertas y seleccionar contratistas con riesgo"),
    (3, "Oferta más ventajosa con análisis multicriterio y función de valor"),
    (4, "Inversión de orden en licitaciones por cambios en el conjunto de ofertas"),
    (41, "AHP para seleccionar software, fuera de la contratación pública"),
    (34, "Expresividad y robustez de las funciones de valor aditivas"),
    (21, "UTA-poly y UTA-splines: funciones marginales con polinomios y splines"),
]


def s_antecedentes(D, d, parte, items, segundos, notas):
    s, L = D.slide(f"Marco teórico: antecedentes ({parte} de 2)", segundos, notas)
    cw, ch, gx, gy = 5.55, 1.4, 0.25, 0.2
    for k, (n, desc) in enumerate(items):
        CITADAS.add(n)
        nom, anio = apellidos_y_anio(d["refs"][n])
        x = X0 + (k % 2) * (cw + gx)
        y = Y0 - 0.05 + (k // 2) * (ch + gy)
        L.tarjeta(x, y, cw, ch, "bg2" if (k + k // 2) % 2 == 0 else "bg1", 0.12)
        L.texto(x + 0.25, y + 0.2, cw - 0.5, ch - 0.3, [
            Par(f"{nom} ({anio})", 17, "tx2", True, aft=4), Par(desc, 15)])
    return s


# ---------------------------------------------------------------- bloque Método
def s_met_enfoque(D, d):
    s, L = D.slide("Método: enfoque y datos", 55,
        "Qué es: investigación aplicada con componente de desarrollo tecnológico, de enfoque cuantitativo y "
        "alcance descriptivo y comparativo. Por qué: los indicadores se definen antes de medir. Diseño: un "
        "componente documental retrospectivo, sin modificar datos, y una comparación controlada en la que cada "
        "investigador hace las mismas tareas a mano y con el prototipo. Población y muestra: procedimientos de la "
        "DNCP y del PTI, por muestreo no probabilístico intencional. Datos: cada dato se vincula con su fuente y "
        "se verifica de forma cruzada.")
    cards = [
        ("TIPO", "Aplicada, con componente de investigación y desarrollo tecnológico (I+D)"),
        ("ENFOQUE", "Cuantitativo: indicadores numéricos definidos antes de las mediciones"),
        ("ALCANCE", "Descriptivo y comparativo: procedimientos de 2023–2026, métodos y evaluación manual vs. automatizada"),
        ("DISEÑO", "Documental retrospectivo no experimental, más comparación controlada de medidas repetidas"),
        ("POBLACIÓN Y MUESTRA", f"Procedimientos de la DNCP y del PTI {cita(42)}; muestreo no probabilístico intencional"),
        ("TRATAMIENTO DE DATOS", "Matriz de extracción con la fuente de cada dato, verificación cruzada y depuración; análisis descriptivo"),
    ]
    cw, ch = 3.65, 2.15
    for k, (t, c) in enumerate(cards):
        x = X0 + (k % 3) * (cw + 0.2)
        y = Y0 + (k // 3) * (ch + 0.25)
        L.tarjeta(x, y, cw, ch, "bg2" if k % 2 == 0 else "bg1", 0.15)
        L.texto(x + 0.25, y + 0.22, cw - 0.5, 0.3, Par(t, 14, "accent2" if k % 2 == 0 else "accent1", True))
        L.texto(x + 0.25, y + 0.65, cw - 0.5, ch - 0.8, Par(c, 16))
        assert alto_texto(c, cw - 0.5, 16) <= ch - 0.8, (t, alto_texto(c, cw - 0.5, 16))
    return s


def s_met_fases(D, d):
    s, L = D.slide("Método: diseño en 8 fases", 55,
        "Ocho fases predominantemente secuenciales, con superposiciones y retornos, definidas a partir de los "
        "objetivos específicos. Fases 1 y 2: casos y reglas, el componente documental; los casos no son un conjunto "
        "cerrado y, si resultan insuficientes, se vuelve a la tarea 1.1. Fase 3: comparar y seleccionar métodos "
        "antes de programar. Fases 4 y 5: diseño y desarrollo del prototipo. Fases 6 a 8: preparar y ejecutar las "
        "pruebas y analizar los resultados. Si las pruebas exigen correcciones, se vuelve a la Fase 5 y se repiten "
        "las pruebas afectadas.")
    oe = {1: "OE1", 2: "OE2", 3: "OE3", 4: "OE4", 5: "OE5", 6: "OE6", 7: "OE6", 8: "OE6"}
    cw, ch, ax = 2.6, 1.8, 0.32
    for k in range(8):
        f = k + 1
        col, fila = k % 4, k // 4
        x = X0 + col * (cw + ax)
        y = Y0 - 0.05 + fila * (ch + 0.2)
        L.tarjeta(x, y, cw, ch, "bg2", 0.15)
        L.texto(x + 0.22, y + 0.14, 0.6, 0.45, Par(str(f), 25, "accent1", True))
        L.texto(x + cw - 1.0, y + 0.2, 0.8, 0.3, Par(oe[f], 14, "accent5", True, algn="r"))
        nombre = d["fases"][f]["nombre"]
        L.texto(x + 0.22, y + 0.68, cw - 0.4, 1.1, Par(nombre, 15, "tx2", True))
        assert alto_texto(nombre, cw - 0.4, 15, True) <= 1.1, nombre
        if col < 3:
            L.texto(x + cw, y + ch / 2 - 0.25, ax, 0.5, Par("→", 18, "accent1", True, algn="ctr"), "ctr")
    y = Y0 - 0.05 + 2 * ch + 0.35
    L.recuadro(X0, y, W0, YMAX - y, 0.2)
    L.texto(X0 + 0.3, y, W0 - 0.6, YMAX - y, Par(
        "Predominantemente secuenciales, con superposiciones y retornos: las correcciones obligan a volver a la "
        "Fase 5 y a repetir las pruebas afectadas", 16, "tx2", True), "ctr")
    return s


def s_met_arquitectura(D, d):
    s, L = D.slide("Método: arquitectura del prototipo", 50,
        "Arquitectura cliente-servidor en tres capas. El evaluador usa la interfaz: registra el caso, configura "
        "las reglas, incorpora las ofertas, revisa los datos y consulta resultados con su trazabilidad. El motor de "
        "cálculo verifica los requisitos obligatorios, puntúa, agrega, ordena y desempata. La base de datos guarda "
        "procedimientos, ofertas, criterios, reglas, evidencias y resultados, y el registro de cada ejecución. "
        "Por qué: así el motor se verifica aparte de la interfaz y cada resultado se puede reproducir.")

    def capa(y, nombre, sub, cajas, anchos, x0=3.68):
        L.forma("Capa", X0, y, 2.55, 1.0, "roundRect", 0.15, "tx2", None)
        L.texto(X0 + 0.2, y, 2.2, 1.0, [Par(nombre, 16, "bg1", True), Par(sub, 14, "accent4")], "ctr")
        x = x0
        for t, w in zip(cajas, anchos):
            L.forma("Componente", x, y + 0.1, w, 0.8, "roundRect", 0.15, "bg2", "accent3")
            L.texto(x + 0.1, y + 0.1, w - 0.2, 0.8, Par(t, 14, "tx2", True, algn="ctr"), "ctr")
            x += w + 0.1
    capa(Y0 - 0.05, "Capa de presentación", "Interfaz del evaluador",
         ["Registro del caso", "Configuración de reglas", "Incorporación de ofertas", "Revisión de datos", "Resultados y trazabilidad"],
         [1.65] * 5)
    L.texto(3.68, Y0 + 1.03, 8.65, 0.32, Par("↓ datos y reglas configuradas      ↑ puntuaciones y ordenamiento", 14, "accent1", True), "ctr")
    capa(Y0 + 1.36, "Lógica de evaluación", "Motor de cálculo",
         ["Verificación de requisitos obligatorios", "Puntuación por criterio", "Agregación", "Ordenamiento y desempate"],
         [2.09] * 4)
    L.texto(3.68, Y0 + 2.39, 8.65, 0.32, Par("↕ lectura y almacenamiento", 14, "accent1", True), "ctr")
    capa(Y0 + 2.72, "Almacenamiento", "Base de datos",
         ["Procedimientos, ofertas, criterios, reglas, evidencias y resultados", "Registro de cada ejecución: datos, parámetros, fecha y versión"],
         [4.28, 4.28])
    y = Y0 + 3.95
    L.recuadro(X0, y, W0, YMAX - y, 0.25)
    L.texto(X0 + 0.3, y, W0 - 0.6, YMAX - y, Par(
        "El motor de cálculo se verifica de forma independiente de la interfaz; cada ejecución conserva una copia de sus datos, parámetros y versión",
        16, "tx2", True), "ctr")
    return s


def s_met_instrumentos(D, d):
    s, L = D.slide("Método: instrumentos y evaluación", 65,
        "Cómo se mide. La modalidad manual usa una hoja de cálculo de uso general, sin plantillas preprogramadas, "
        "donde el investigador ingresa datos y fórmulas; la automatizada usa el prototipo web con los mismos datos "
        "y reglas. Tiempo y errores de cálculo se miden con los casos reconstruidos, contra valores de referencia; "
        "los escenarios controlados, situaciones construidas e identificadas como tales, se usan para las variables "
        "6 y 7. Expertos externos responden un cuestionario Likert. Se dice que la automatización reduce cuando la "
        "mediana de las diferencias por pares, manual menos automatizada, es positiva y favorable en la mayoría de "
        "los pares; sin pruebas de significación y válido solo para los casos estudiados.")
    cards = [
        ("MODALIDAD MANUAL", "Hoja de cálculo de uso general, sin plantillas preprogramadas: el investigador ingresa datos y fórmulas"),
        ("MODALIDAD AUTOMATIZADA", "Prototipo web, con los mismos datos, reglas y nivel de documentación"),
        ("TIEMPO Y ERRORES", "Medidos con casos reconstruidos (variables 9 y 10) contra valores de referencia"),
        ("ESCENARIOS CONTROLADOS", "Situaciones construidas e identificadas como tales, para las variables 6 y 7"),
        ("EXPERTOS EXTERNOS", "Cuestionario Likert de 1 a 5 (variable 11) sobre reglas, trazabilidad y utilidad"),
        ("CRITERIO «REDUCE»", "Mediana de diferencias por pares (manual − automatizada) positiva y favorable en la mayoría; sin pruebas de significación"),
    ]
    cw, ch = 3.65, 2.15
    for k, (t, c) in enumerate(cards):
        x = X0 + (k % 3) * (cw + 0.2)
        y = Y0 + (k // 3) * (ch + 0.25)
        L.tarjeta(x, y, cw, ch, "bg2" if (k + k // 3) % 2 == 0 else "bg1", 0.15)
        L.texto(x + 0.25, y + 0.2, cw - 0.5, 0.3, Par(t, 14, "accent2" if (k + k // 3) % 2 == 0 else "accent1", True))
        L.texto(x + 0.25, y + 0.6, cw - 0.5, ch - 0.7, Par(c, 15))
        assert alto_texto(c, cw - 0.5, 15) <= ch - 0.7, (t, alto_texto(c, cw - 0.5, 15))
    return s


def s_met_crono(D, d):
    s, L = D.slide("Método: cronograma", 40,
        "El trabajo corre de enero a agosto de 2027, con 45 tareas repartidas en las ocho fases (Tabla 1 del "
        "documento). Hay superposiciones planificadas: la Fase 2 con la 1 y con la 3, la 4 con la 3 y la 5, y la 6 "
        "con la 5 y la 7; la convocatoria de expertos arranca durante el desarrollo. Las Fases 3 y 5 concentran "
        "más tareas. Cada barra muestra los meses que ocupa la fase.")
    meses = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago"]
    cx0, cw = 5.88, 0.8083
    xs = [X0, X0 + 0.15, 4.88]
    L.forma("Encabezado", X0, Y0, W0, 0.48, "rect", fill="tx2", linea=None)
    L.texto(X0 + 0.15, Y0, 3.7, 0.48, Par("Fase", 14, "bg1", True), "ctr")
    L.texto(4.88, Y0, 1.0, 0.48, Par("Tareas", 14, "bg1", True, algn="ctr"), "ctr")
    for m, nm in enumerate(meses):
        L.texto(cx0 + m * cw, Y0, cw, 0.48, Par(nm, 14, "bg1", True, algn="ctr"), "ctr")
    nombres = {1: "1. Recopilación de casos", 2: "2. Extracción y verificación", 3: "3. Comparación de métodos",
               4: "4. Diseño del prototipo", 5: "5. Desarrollo y verificación", 6: "6. Preparación de pruebas",
               7: "7. Ejecución de pruebas", 8: "8. Análisis y resultados"}
    rh = 0.5
    for f in range(1, 9):
        y = Y0 + 0.48 + (f - 1) * rh
        L.forma("Fila", X0, y, W0, rh, "rect", fill="bg2" if f % 2 else "bg1", linea=None)
        L.texto(X0 + 0.15, y, 3.7, rh, Par(nombres[f], 15, "tx2", True), "ctr")
        n = len(d["tareas"][f])
        L.texto(4.88, y, 1.0, rh, Par(str(n), 15, "tx1", False, algn="ctr"), "ctr")
    for m in range(9):
        L.linea(cx0 + m * cw, Y0 + 0.48, Y0 + 0.48 + 8 * rh)
    for f in range(1, 9):
        ms = d["fases"][f]["meses"]
        assert ms == list(range(ms[0], ms[-1] + 1))
        # coherencia con las tareas de la Tabla 1: la fase abarca la unión de los meses de sus tareas
        un = sorted({m for t in d["tareas"][f] for m in t[2]})
        assert un[0] >= ms[0] and un[-1] <= ms[-1], (f, un, ms)
        y = Y0 + 0.48 + (f - 1) * rh + 0.11
        L.forma("Barra", cx0 + ms[0] * cw + 0.05, y, len(ms) * cw - 0.1, 0.28, "roundRect", 0.07, "accent1", None)
    L.texto(X0, Y0 + 0.48 + 8 * rh + 0.12, 8.2, 0.3, Par(
        "45 tareas en 8 fases · enero a agosto de 2027 (Tabla 1)", 14, "accent2", True))
    return s


def _bloque_tareas(d, f, sz, cw):
    nombre = f"Fase {f} · " + d["fases"][f]["nombre"]
    hh = max(0.5, alto_texto(nombre, cw - 0.4, sz + 1, True) + 0.2)
    pars = [Par("", sz, runs=[(f"{n}\t", sz, "accent2", True), (t, sz, "tx1", False)], marl=0.55, ind=-0.55, aft=3)
            for n, t, _ in d["tareas"][f]]
    hb = alto_pars(pars, cw - 0.5) + 0.22
    return nombre, hh, pars, hb


def _alto_col(d, col, sz, cw):
    return sum(_bloque_tareas(d, f, sz, cw)[1] + 0.07 + _bloque_tareas(d, f, sz, cw)[3] + 0.12 for f in col) - 0.12


def tamano_tareas(d, esquemas, cw=5.55):
    for sz in (18, 17, 16, 15, 14):
        if all(_alto_col(d, col, sz, cw) <= (YMAX_LEFT if ci == 0 else YMAX) - (Y0 - 0.05)
               for columnas in esquemas for ci, col in enumerate(columnas)):
            return sz
    raise AssertionError("las tareas no caben a 14 pt")


def s_met_tareas(D, d, parte, columnas, sz, segundos, notas):
    s, L = D.slide(f"Método: tareas por fase ({parte} de 3)", segundos, notas)
    cw = 5.55
    for ci, col in enumerate(columnas):
        x = X0 + ci * (cw + 0.25)
        y = Y0 - 0.05
        for f in col:
            nombre, hh, pars, hb = _bloque_tareas(d, f, sz, cw)
            L.forma("Capa", x, y, cw, hh, "roundRect", 0.1, "tx2", None)
            L.texto(x + 0.2, y, cw - 0.4, hh, Par(nombre, sz + 1, "bg1", True), "ctr")
            L.tarjeta(x, y + hh + 0.07, cw, hb, "bg2", 0.1)
            L.texto(x + 0.25, y + hh + 0.07 + 0.11, cw - 0.5, hb - 0.15, pars)
            y += hh + 0.07 + hb + 0.12
    return s


def s_variables(D, d, parte, bloques, segundos, notas):
    """Tabla 2 literal (cuatro columnas), con las variables 6 a 11 desglosadas en filas."""
    s, L = D.slide(f"Variables e indicadores ({parte} de 3)", segundos, notas)
    ytab = Y0 - 0.12
    for sz in (16, 15, 14):
        filas, altos, anchos = _filas_variables(d, bloques, sz)
        if ytab + sum(altos) * 1.06 <= YMAX - 0.1:
            break
    L.tabla(X0, ytab, anchos, filas, altos)
    assert ytab + sum(altos) <= YMAX + 0.05, f"variables parte {parte}: {ytab + sum(altos):.2f}"
    return s


def _filas_variables(d, bloques, sz):
    cab = d["tabla2_cab"]
    anchos = [2.8, 2.0, 1.95, 4.6]
    M = 0.14
    LH = sz * 1.21 / 72
    pad = 0.06

    def cel(t, fill, bold=False, color="19263A", **kw):
        c = {"pars": [Par(t, sz, color, bold)], "fill": fill}
        c.update(kw)
        return c
    filas = [[cel(c, "062359", True, "FFFFFF") for c in cab]]
    altos = [sz * 1.21 / 72 + 0.12]
    for k, i in enumerate(bloques):
        fila = d["tabla2"][i]
        fill = "F2F7FC" if i % 2 == 0 else "FFFFFF"
        if i < 5:
            filas.append([cel(fila[0], fill, True, "062359"), cel(fila[1], fill),
                          cel(f"{i + 1}. {fila[2]}", fill), cel(fila[3], fill)])
            altos.append(max(n_lineas(fila[0], anchos[0] - M, sz, True), n_lineas(fila[1], anchos[1] - M, sz),
                             n_lineas(f"{i + 1}. {fila[2]}", anchos[2] - M, sz),
                             n_lineas(fila[3], anchos[3] - M, sz)) * LH + pad)
        else:
            vs = [v.strip() for v in re.split(r"(?<=\.)\s+", fila[2]) if v.strip()]
            ins = [v.strip() for v in re.split(r"(?<=\.)\s+", fila[3]) if v.strip()]
            assert len(vs) == len(ins) == 6
            sub = []
            for j in range(6):
                f2 = "F2F7FC" if j % 2 == 0 else "FFFFFF"
                nv = f"{6 + j}. {vs[j]}"
                a = [] if j else [cel(fila[0], "F2F7FC", True, "062359", rowspan=6, anchor="t"),
                                  cel(fila[1], "F2F7FC", rowspan=6, anchor="t")]
                if j:
                    a = [{"vmerge": True}, {"vmerge": True}]
                filas.append(a + [cel(nv, f2), cel(ins[j], f2)])
                h = max(n_lineas(nv, anchos[2] - M, sz), n_lineas(ins[j], anchos[3] - M, sz)) * LH + pad
                altos.append(h)
                sub.append(h)
            need = max(n_lineas(fila[0], anchos[0] - M, sz, True), n_lineas(fila[1], anchos[1] - M, sz)) * LH + pad
            if need > sum(sub):                  # la celda combinada exige más alto que las 6 filas
                extra = (need - sum(sub)) / 6
                for j in range(6):
                    altos[-6 + j] += extra
    return filas, altos, anchos


def s_referencias(D, d, ns, parte, total):
    s, L = D.slide(f"Referencias bibliográficas ({parte} de {total})", 0,
        "Sin tiempo asignado: dejar visible la diapositiva. Las referencias están en formato IEEE y conservan la "
        "numeración del documento; aquí figuran solo las fuentes citadas en la presentación.")
    y = Y0 - 0.05
    gap = 0.1
    for n in ns:
        t = ref_ieee(d, n)
        h = alto_texto(t, 10.85, 14) + 0.24
        L.tarjeta(X0, y, W0, h, "bg2", 0.1)
        m = re.match(r"^(\[\d+\]) (.*)", t)
        L.texto(X0 + 0.2, y + 0.12, 10.9, h - 0.2, Par("", 14, runs=[(m.group(1) + " ", 14, "tx2", True), (m.group(2), 14, "tx1", False)]))
        y += h + gap
    assert y - gap <= YMAX + 0.02, f"referencias parte {parte}: {y - gap:.2f}"
    return s


def partir_referencias(d, citadas, tope=YMAX - Y0 + 0.05):
    pags, cur, h = [], [], 0.0
    for n in sorted(citadas):
        a = alto_texto(ref_ieee(d, n), 10.85, 14) + 0.24 + 0.1
        if cur and h + a > tope:
            pags.append(cur)
            cur, h = [], 0.0
        cur.append(n)
        h += a
    pags.append(cur)
    return pags


# ================================================================== construcción
def construir(plantilla, salida):
    lines = leer_md()
    d = datos_md(lines)
    assert len(d["secundarias"]) == 4 and len(d["especificos"]) == 6
    assert [len(d["tareas"][f]) for f in range(1, 9)] == [5, 5, 8, 6, 8, 5, 5, 3] and sum(map(len, d["tareas"].values())) == 45
    assert len(d["tabla2"]) == 6 and len(d["variables"]) == 11
    D = Deck(plantilla)
    prs = D.prs

    # --- portada, índice y cierre: se conservan de la plantilla de diseño
    o = [prs.slides[0], prs.slides[1], prs.slides[20]]
    D.notas[o[0].slide_id] = (15,
        "Presentarse: nombres, carrera y orientador. Decir el título en una frase: métodos multicriterio para "
        "evaluar licitaciones, con un prototipo web.")
    D.notas[o[1].slide_id] = (12,
        "Anticipar los seis bloques. Avisar que el Método ocupa la mayor parte del tiempo porque es lo que más se evalúa.")
    D.notas[o[2].slide_id] = (15,
        "Agradecer al tribunal y al orientador y abrir la ronda de preguntas. Dejar visibles los correos.")
    D.titulos.update({o[0].slide_id: "Portada", o[1].slide_id: "Índice de contenido", o[2].slide_id: "¡Muchas gracias!"})
    poner_texto(forma_con_texto(o[1], "General, específicos y supuesto de investigación"), "General, específicos e hipótesis")
    poner_texto(forma_con_texto(o[1], "Diseño, prototipo, cronograma y variables"), "Diseño, instrumentos, tareas y variables")
    poner_texto(forma_con_texto(o[1], "ÉNFASIS PRINCIPAL DE EVALUACIÓN"), "ÉNFASIS PRINCIPAL DE EVALUACIÓN", 14)

    # --- 01 Planteamiento y delimitación
    s_problema(D, d)
    s_pregunta_principal(D, d)
    s_preguntas(D, d)
    s_delimitacion(D, d)
    # --- 02 Objetivos e hipótesis
    s_objetivo_general(D, d)
    s_obj_esp(D, d, [0, 1, 2], "Objetivos específicos (1 a 3)", 25,
        "Seis objetivos específicos que siguen el orden del trabajo. Los tres primeros: identificar las "
        "licitaciones (1), identificar los requisitos, criterios y reglas (2) y comparar métodos multicriterio "
        "para justificar los más adecuados (3).")
    s_obj_esp(D, d, [3, 4, 5], "Objetivos específicos (4 a 6)", 55,
        "Los tres últimos: definir la arquitectura y las herramientas (4), implementar el prototipo web (5) y "
        "evaluarlo (6): escenarios controlados para correcta aplicación, reproducibilidad, trazabilidad y "
        "expertos, y casos reconstruidos para comparar tiempo de evaluación y errores de cálculo. Cerrar con la simetría entre preguntas y objetivos: la "
        "pregunta 1 cubre los objetivos 1 y 2 (fases 1 y 2, variables 1 y 2); la 2, el objetivo 3 (fase 3, "
        "variable 3); la 3, los objetivos 4 y 5 (fases 4 y 5, variables 4 y 5); y la 4, el objetivo 6 (fases 6 a "
        "8, variables 6 a 11). Todo lo que se pregunta se ejecuta y se mide.")
    s_hipotesis(D, d)
    # --- 03 Importancia
    s_importancia(D, d)
    # --- 04 Marco teórico
    s_marco_metodos(D, d)
    s_marco_legal(D, d)
    s_antecedentes(D, d, 1, ANTECEDENTES[:6], 20,
        "Seis antecedentes: transparencia del modelo, capacidad y honorarios, precio y calidad, AHP con TOPSIS "
        "difuso en Colombia, comparación de 38 fórmulas y AHP en Italia. Aportan fundamentos, pero ninguno "
        "determina la adecuación a Paraguay.")
    s_antecedentes(D, d, 2, ANTECEDENTES[6:], 20,
        "Los otros seis: evaluación con riesgo, enfoque de valor, inversión de orden, AHP aplicado a software "
        "y robustez de funciones aditivas con UTA-splines. Fundamentan comparar métodos, pero no sustituyen la "
        "interpretación jurídica paraguaya.")
    # --- 05 Método
    s_met_enfoque(D, d)
    s_met_fases(D, d)
    s_met_arquitectura(D, d)
    s_met_instrumentos(D, d)
    s_met_crono(D, d)
    SZ1, SZ2, SZ3 = (tamano_tareas(d, [e]) for e in ([[1, 2], [3]], [[4], [5]], [[6, 7], [8]]))
    print("tamaño de las tareas por diapositiva:", SZ1, SZ2, SZ3, "pt")
    s_met_tareas(D, d, 1, [[1, 2], [3]], SZ1, 34,
        "Lista de tareas, sin leerla: se detallan en el documento. Fase 1, cinco tareas: parámetros de búsqueda, "
        "descarga y organización, ficha documental, revisión de requisitos y registro de casos. Fase 2, cinco "
        "tareas: matriz de extracción, extracción, verificación cruzada, depuración e inclusión definitiva. "
        "Fase 3, ocho tareas: de los métodos candidatos y la matriz de comparación a la sensibilidad y la "
        "selección justificada.")
    s_met_tareas(D, d, 2, [[4], [5]], SZ2, 33,
        "Se detallan en el documento. Fase 4, seis tareas: especificación, requerimientos, arquitectura, base de "
        "datos y registro de ejecuciones, interfaz y herramientas. Fase 5, ocho tareas: cálculos de referencia y "
        "escenarios controlados antes de programar, y luego registro, motor de evaluación, consulta y "
        "trazabilidad, con pruebas unitarias, pruebas de integración y revisión de la interacción.")
    s_met_tareas(D, d, 3, [[6, 7], [8]], SZ3, 33,
        "Se detallan en el documento. Fase 6, cinco tareas: convocatoria de expertos, planificación, "
        "instrumentos, práctica previa y fijación de versión, casos, referencias e instrumentos. Fase 7, cinco "
        "tareas: evaluación en ambas modalidades, recuento de errores, correcta aplicación, reproducibilidad y "
        "sesión con expertos. Fase 8, tres tareas: medidas e indicadores, contraste de la hipótesis y "
        "conclusiones.")
    # --- operacionalización de variables (Tabla 2)
    s_variables(D, d, 1, [0, 1], 15,
        "No leer la tabla. Es la operacionalización del documento: cada objetivo con su tarea, variable e "
        "indicador, definidos antes de medir. Objetivos 1 y 2: casos y reglas.")
    s_variables(D, d, 2, [2, 3], 12,
        "Objetivo 3: compatibilidad y propiedades de los métodos, con análisis de sensibilidad. Objetivo 4: "
        "cobertura técnica de la arquitectura y las herramientas.")
    s_variables(D, d, 3, [4, 5], 20,
        "Objetivo 5: operatividad funcional. Objetivo 6 concentra seis variables: correcta aplicación, "
        "reproducibilidad, trazabilidad, duración, errores y validación de expertos. Destacar duración y errores: "
        "se miden con casos reconstruidos y responden la pregunta 4; las variables 6 y 7 usan además escenarios "
        "controlados.")
    # --- 06 Referencias: solo las citadas en la presentación, con su número del documento
    pags = partir_referencias(d, CITADAS)
    for k, ns in enumerate(pags, 1):
        s_referencias(D, d, ns, k, len(pags))

    # --- orden final: portada, índice, nuevas..., cierre
    lst = prs.slides._sldIdLst
    ids = list(lst)
    for sldId in ids[2:20]:                     # diapositivas de ejemplo del diseño
        prs.part.drop_rel(sldId.rId)
        lst.remove(sldId)
    cierre = ids[20]
    lst.remove(cierre)
    lst.append(cierre)

    # --- notas
    total = 0
    for sl in prs.slides:
        seg, txt = D.notas[sl.slide_id]
        sl.notes_slide.notes_text_frame.text = (f"[{seg} s] " if seg else "[sin tiempo] ") + txt
    prs.save(str(salida))
    return D, d, pags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plantilla", default=str(PLANTILLA))
    ap.add_argument("--salida", default=str(SALIDA))
    a = ap.parse_args()
    D, d, pags = construir(Path(a.plantilla), Path(a.salida))
    print("AVISOS:", *AVISOS, sep="\n  ")
    print("OK", a.salida, "diapositivas:", len(Presentation(a.salida).slides), "referencias citadas:", sorted(CITADAS))


if __name__ == "__main__":
    main()
