#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Convierte trabajo/anteproyecto_borrador.md (cuerpo, sin portada ni indice estatico)
a un fragmento LaTeX (body) para ensamblar en el documento final.
Uso exclusivo de maquetacion (tfg-format-ieee): no se altera ninguna palabra del
contenido, solo se traduce la sintaxis Markdown a comandos LaTeX equivalentes.
"""
import re
import sys

import os
import tempfile
from pathlib import Path

# Rutas: el repositorio se ubica a partir de este archivo (.claude/scripts/).
# Los archivos intermedios (body.tex, table*.tex, table*_raw.txt) van a
# TFG_BUILD_DIR (por defecto, una carpeta temporal), nunca a trabajo/.
REPO = Path(__file__).resolve().parents[2]
BUILD = Path(os.environ.get("TFG_BUILD_DIR", Path(tempfile.gettempdir()) / "tfg_build"))
BUILD.mkdir(parents=True, exist_ok=True)
SRC = Path(os.environ.get("TFG_MD_SRC", REPO / "trabajo" / "anteproyecto_borrador.md"))
OUT = BUILD / "body.tex"

with open(SRC, encoding="utf-8") as f:
    text = f.read()

# 1. Quitar comentarios HTML (notas internas de trabajo, no son contenido final)
text = re.sub(r"<!--.*?-->", "", text, flags=re.S)

# 2. Recortar el cuerpo: desde "# 1. Definicion del problema" (inclusive) hasta EOF.
marker = "# 1. Definición del problema"
idx = text.index(marker)
body = text[idx:]

# ---------------------------------------------------------------------------
# 3. Sustituciones puntuales de caracteres/expresiones matematicas en unicode
#    (fieles al contenido: no se inventa ni altera la formula, solo se
#    tipografia con comandos LaTeX nativos).
# ---------------------------------------------------------------------------

EQUATION_LINE = "V(a) = Σⱼ₌₁ᵐ wⱼ · vⱼ(xⱼ(a)),   wⱼ ≥ 0,   Σⱼ₌₁ᵐ wⱼ = 1."
assert EQUATION_LINE in body, "No se encontro la linea de la ecuacion MAVT"
body = body.replace(
    EQUATION_LINE,
    "@@EQUATION_MAVT@@",
)

EXPLANATION_PARA = (
    "En esta expresión, V(a) es el valor global de la alternativa a; m, el número "
    "de criterios; xⱼ(a), su desempeño en el criterio j; vⱼ, la función de valor "
    "correspondiente; y wⱼ, su ponderación. Con funciones marginales normalizadas "
    "entre cero y uno, el peso representa la contribución del cambio entre los "
    "niveles de referencia definidos. La interpretación de las ponderaciones "
    "depende de su función dentro de la regla de agregación [22]. La suma "
    "ponderada de desempeños transformados linealmente constituye un caso "
    "particular de esta representación aditiva."
)
assert EXPLANATION_PARA in body, "No se encontro el parrafo explicativo de la ecuacion"
EXPLANATION_REPLACEMENT = (
    "En esta expresión, $V(a)$ es el valor global de la alternativa $a$; $m$, el "
    "número de criterios; $x_j(a)$, su desempeño en el criterio $j$; $v_j$, la "
    "función de valor correspondiente; y $w_j$, su ponderación. Con funciones "
    "marginales normalizadas entre cero y uno, el peso representa la "
    "contribución del cambio entre los niveles de referencia definidos. La "
    "interpretación de las ponderaciones depende de su función dentro de la "
    "regla de agregación [22]. La suma ponderada de desempeños transformados "
    "linealmente constituye un caso particular de esta representación aditiva."
)
body = body.replace(EXPLANATION_PARA, EXPLANATION_REPLACEMENT)

# V(a) - V(b) (unica aparicion, con signo menos unicode U+2212)
body = body.replace("V(a) − V(b)", "$V(a) - V(b)$")
# Resto de apariciones sueltas de V(a) (ya no hay V(b) sueltos)
body = re.sub(r"(?<!\$)V\(a\)(?!\$)", r"$V(a)$", body)

# "≥4" -> modo matematico
body = body.replace("≥4", "$\\geq 4$")

# Guion unicode restante (por si acaso) fuera de los casos ya tratados
body = body.replace("−", "-")

# Elipsis unicode
body = body.replace("…", r"\ldots{}")

# Comillas curvas -> comillas LaTeX
body = body.replace("“", "``").replace("”", "''")
body = body.replace("‘", "`").replace("’", "'")

# ---------------------------------------------------------------------------
# 4. Extraer bloques especiales (figuras, tablas) y sustituirlos por sentinelas
# ---------------------------------------------------------------------------

body = body.replace(
    "Figura 1: Diagrama de flujo de las fases del trabajo.",
    "@@FIGURE_1@@",
)
body = body.replace(
    "Figura 2: Diagrama funcional del prototipo web.",
    "@@FIGURE_2@@",
)

# Tabla 1 (cronograma): desde la linea de titulo hasta el final del bloque de
# pipes (bloque contiguo de lineas que empiezan con "|").
def extract_table(body, caption_line, sentinel):
    i = body.index(caption_line)
    # Buscar el inicio del bloque de pipes despues del caption
    rest = body[i + len(caption_line):]
    lines = rest.split("\n")
    # saltar lineas en blanco iniciales
    j = 0
    while j < len(lines) and lines[j].strip() == "":
        j += 1
    assert lines[j].lstrip().startswith("|"), f"No se encontro tabla tras '{caption_line}'"
    k = j
    while k < len(lines) and lines[k].lstrip().startswith("|"):
        k += 1
    table_block = "\n".join(lines[j:k])
    consumed = len(caption_line) + len("\n".join(lines[:k])) + 1
    new_body = body[:i] + sentinel + body[i + consumed:]
    return new_body, table_block

body, TABLE1_MD = extract_table(body, "Tabla 1: Cronograma de tareas.", "@@TABLE_1@@")
body, TABLE2_MD = extract_table(body, "Tabla 2: Operacionalización de variables.", "@@TABLE_2@@")

with open(BUILD / "table1_raw.txt", "w", encoding="utf-8") as f:
    f.write(TABLE1_MD)
with open(BUILD / "table2_raw.txt", "w", encoding="utf-8") as f:
    f.write(TABLE2_MD)

# ---------------------------------------------------------------------------
# 5. Funciones de escape / conversion de linea
# ---------------------------------------------------------------------------

def escape_specials(s):
    # Solo aparecen "%" en el cuerpo (verificado); se implementa de forma
    # general por robustez, sin tocar "$" (reservado para las sustituciones
    # matematicas ya aplicadas) ni "\" (no aparece en el texto).
    s = s.replace("%", r"\%")
    s = s.replace("&", r"\&")
    s = s.replace("#", r"\#")
    return s


def convert_emphasis(s):
    # *** negrita+cursiva *** -> **negrita** -> *cursiva*
    s = re.sub(r"\*\*\*(.+?)\*\*\*", r"\\textbf{\\textit{\1}}", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
    s = re.sub(r"\*(.+?)\*", r"\\textit{\1}", s)
    return s


def conv(s):
    # No tocar los sentinelas ni el contenido matematico ya en $...$
    parts = re.split(r"(\$[^$]*\$)", s)
    out = []
    for i, part in enumerate(parts):
        if i % 2 == 1:
            out.append(part)  # ya es matematica, no escapar
        else:
            out.append(convert_emphasis(escape_specials(part)))
    return "".join(out)


NUM_RE = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+(.*)$")

UNNUMBERED_LEVEL3_TITLES = {"Tipo de investigación", "Enfoque de la investigación"}


def strip_number(title_raw):
    m = NUM_RE.match(title_raw)
    if m:
        return m.group(2), True
    return title_raw, False


# ---------------------------------------------------------------------------
# 6. Parser linea a linea
# ---------------------------------------------------------------------------

lines = body.split("\n")
out_lines = []

list_stack = []  # pila de entornos abiertos: 'itemize' | 'enumerate'


def close_lists():
    while list_stack:
        env = list_stack.pop()
        out_lines.append(f"\\end{{{env}}}")


mode_references = False

for raw_line in lines:
    line = raw_line.rstrip()

    if line.strip() == "":
        close_lists()
        out_lines.append("")
        continue

    # Sentinelas
    if line.strip() == "@@EQUATION_MAVT@@":
        close_lists()
        out_lines.append(
            "\\begin{equation}\n"
            "V(a) = \\sum_{j=1}^{m} w_j \\cdot v_j(x_j(a)), \\qquad "
            "w_j \\geq 0, \\qquad \\sum_{j=1}^{m} w_j = 1.\n"
            "\\label{eq:mavt}\n"
            "\\end{equation}"
        )
        continue
    if line.strip() == "@@FIGURE_1@@":
        close_lists()
        out_lines.append("@@FIGURE_1@@")
        continue
    if line.strip() == "@@FIGURE_2@@":
        close_lists()
        out_lines.append("@@FIGURE_2@@")
        continue
    if line.strip() == "@@TABLE_1@@":
        close_lists()
        out_lines.append("@@TABLE_1@@")
        continue
    if line.strip() == "@@TABLE_2@@":
        close_lists()
        out_lines.append("@@TABLE_2@@")
        continue

    # Encabezados Markdown
    hm = re.match(r"^(#{1,5})\s+(.*)$", line)
    if hm:
        close_lists()
        level = len(hm.group(1))
        title_raw = hm.group(2).strip()

        if title_raw.lower() == "referencias bibliográficas":
            mode_references = True
            out_lines.append(
                "\\clearpage\n"
                "\\section*{Referencias bibliográficas}\n"
                "\\addcontentsline{toc}{section}{Referencias bibliográficas}\n"
                "\\begin{reflist}"
            )
            continue

        title, numbered = strip_number(title_raw)
        title_tex = conv(title)

        cmd = {1: "section", 2: "subsection", 3: "subsubsection",
               4: "paragraph", 5: "subparagraph"}[level]

        if not numbered:
            out_lines.append(f"\\{cmd}*{{{title_tex}}}")
        else:
            out_lines.append(f"\\{cmd}{{{title_tex}}}")
        continue

    if mode_references:
        # Cada linea no vacia es una referencia completa (termina en URL)
        m = re.search(r"(Disponible en:\s*)(\S+)\s*$", line)
        # "\item[]" con corchetes vacios evita que LaTeX interprete el "[N]"
        # literal de cada referencia (p. ej. "[1] ...") como el argumento
        # opcional de \item (lo que truncaria el "[1]" a solo "1" sin corchetes).
        if m:
            pre = line[: m.start(1)] + m.group(1)
            url = m.group(2)
            pre_tex = conv(pre)
            out_lines.append(f"\\item[] {pre_tex}\\url{{{url}}}")
        else:
            out_lines.append(f"\\item[] {conv(line)}")
        continue

    # Listas no ordenadas
    # Listas de tareas ("- **1.1.** texto"): el numero de tarea es parte del
    # contenido, asi que se usa una lista sin vineta con el numero como etiqueta
    # (sangria francesa), no un guion/vineta mas el numero.
    tm = re.match(r"^- \*\*(\d+(?:\.\d+)+\.?)\*\*\s*(.*)$", line)
    if tm:
        if not list_stack or list_stack[-1] != "tasklist":
            close_lists()
            out_lines.append("\\begin{tasklist}")
            list_stack.append("tasklist")
        out_lines.append(f"\\item[\\textbf{{{tm.group(1)}}}] {conv(tm.group(2))}")
        continue

    um = re.match(r"^- (.*)$", line)
    if um:
        if not list_stack or list_stack[-1] != "itemize":
            close_lists()
            out_lines.append("\\begin{itemize}")
            list_stack.append("itemize")
        out_lines.append(f"\\item {conv(um.group(1))}")
        continue

    # Listas ordenadas
    om = re.match(r"^(\d+)\.\s+(.*)$", line)
    if om:
        if not list_stack or list_stack[-1] != "enumerate":
            close_lists()
            first_no = int(om.group(1))
            out_lines.append("\\begin{enumerate}" + (f"[start={first_no}]" if first_no != 1 else ""))
            list_stack.append("enumerate")
        out_lines.append(f"\\item {conv(om.group(2))}")
        continue

    # Parrafo normal
    close_lists()
    out_lines.append(conv(line))

close_lists()
if mode_references:
    out_lines.append("\\end{reflist}")

result = "\n".join(out_lines)

with open(OUT, "w", encoding="utf-8") as f:
    f.write(result)

print("OK, escrito", OUT, "(", len(out_lines), "lineas )")
