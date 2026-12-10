#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re

import os
import tempfile
from pathlib import Path

# Rutas: el repositorio se ubica a partir de este archivo (.claude/scripts/).
# Los archivos intermedios (body.tex, table*.tex, table*_raw.txt) van a
# TFG_BUILD_DIR (por defecto, una carpeta temporal), nunca a trabajo/.
REPO = Path(__file__).resolve().parents[2]
BUILD = Path(os.environ.get("TFG_BUILD_DIR", Path(tempfile.gettempdir()) / "tfg_build"))
BUILD.mkdir(parents=True, exist_ok=True)
BASE = BUILD


def escape_specials(s):
    s = s.replace("%", r"\%")
    s = s.replace("&", r"\&")
    s = s.replace("#", r"\#")
    return s


def convert_emphasis(s):
    s = re.sub(r"\*\*\*(.+?)\*\*\*", r"\\textbf{\\textit{\1}}", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
    s = re.sub(r"\*(.+?)\*", r"\\textit{\1}", s)
    return s


def conv(s):
    return convert_emphasis(escape_specials(s))


# Paginas apaisadas reales (cambio de geometria con pagina fisica A4 horizontal):
# el pie de pagina con el numero queda abajo, centrado, como en el resto del
# documento (pdflscape rotaba el pie y lo dejaba en el margen izquierdo).
LANDSCAPE_BEGIN = (
    "\\clearpage\n"
    "\\setlength{\\paperwidth}{29.7cm}\\setlength{\\paperheight}{21cm}%\n"
    "\\setlength{\\pdfpagewidth}{\\paperwidth}\\setlength{\\pdfpageheight}{\\paperheight}%\n"
    "\\newgeometry{left=2.5cm,top=2.2cm,width=24.7cm,height=16.6cm}"
)
LANDSCAPE_END = (
    "\\clearpage\n"
    "\\restoregeometry\n"
    "\\setlength{\\paperwidth}{21cm}\\setlength{\\paperheight}{29.7cm}%\n"
    "\\setlength{\\pdfpagewidth}{\\paperwidth}\\setlength{\\pdfpageheight}{\\paperheight}%"
)


def parse_pipe_table(raw):
    lines = [l for l in raw.split("\n") if l.strip() != ""]
    rows = []
    for i, line in enumerate(lines):
        if i == 1:
            continue  # separator row (---, :-:)
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        rows.append(cells)
    return rows  # rows[0] = header


# ---------------------------------------------------------------------------
# Tabla 1: Cronograma de tareas (landscape longtable)
# ---------------------------------------------------------------------------
with open(f"{BASE}/table1_raw.txt", encoding="utf-8") as f:
    raw1 = f.read()
rows1 = parse_pipe_table(raw1)
header1 = rows1[0]
data1 = rows1[1:]

ncols = len(header1)
assert ncols == 9, ncols

colspec = ">{\\raggedright\\arraybackslash}p{9.2cm}" + "".join([" >{\\centering\\arraybackslash}p{1.35cm}"] * 8)

out = []
out.append(LANDSCAPE_BEGIN)
out.append("\\begin{center}")
out.append("\\small")
out.append(f"\\begin{{longtable}}{{{colspec}}}")
out.append("\\caption{Cronograma de tareas.}\\label{tab:cronograma}\\\\")
out.append("\\toprule")
out.append(
    "\\textbf{" + conv(header1[0]) + "} & "
    + " & ".join(f"\\textbf{{{conv(h)}}}" for h in header1[1:])
    + " \\\\"
)
out.append("\\midrule")
out.append("\\endfirsthead")
out.append(f"\\multicolumn{{{ncols}}}{{l}}{{\\textit{{Tabla 1 (continuación): Cronograma de tareas.}}}}\\\\")
out.append("\\toprule")
out.append(
    "\\textbf{" + conv(header1[0]) + "} & "
    + " & ".join(f"\\textbf{{{conv(h)}}}" for h in header1[1:])
    + " \\\\"
)
out.append("\\midrule")
out.append("\\endhead")
out.append("\\midrule")
out.append(f"\\multicolumn{{{ncols}}}{{r}}{{\\textit{{Continúa en la página siguiente}}}}\\\\")
out.append("\\endfoot")
out.append("\\bottomrule")
out.append("\\endlastfoot")

for row in data1:
    is_phase = row[0].startswith("**")
    first = conv(row[0])
    cells = []
    for c in row[1:]:
        c2 = conv(c)
        cells.append(c2 if c2 else "")
    line = first + " & " + " & ".join(cells) + " \\\\"
    out.append(line)

out.append("\\end{longtable}")
out.append("\\end{center}")
out.append(LANDSCAPE_END)

table1_tex = "\n".join(out)
with open(f"{BASE}/table1.tex", "w", encoding="utf-8") as f:
    f.write(table1_tex)

# ---------------------------------------------------------------------------
# Tabla 2: Operacionalizacion de variables (longtable portrait)
# ---------------------------------------------------------------------------
with open(f"{BASE}/table2_raw.txt", encoding="utf-8") as f:
    raw2 = f.read()
rows2 = parse_pipe_table(raw2)
header2 = rows2[0]
data2 = rows2[1:]
assert len(header2) == 4, header2

colspec2 = (
    ">{\\raggedright\\arraybackslash}p{5.6cm} "
    ">{\\raggedright\\arraybackslash}p{4.6cm} "
    ">{\\raggedright\\arraybackslash}p{3.6cm} "
    ">{\\raggedright\\arraybackslash}p{9.6cm}"
)

out2 = []
out2.append(LANDSCAPE_BEGIN)
out2.append("\\begin{center}")
out2.append("\\footnotesize")
out2.append("\\setlength{\\tabcolsep}{4pt}")
out2.append(f"\\begin{{longtable}}{{{colspec2}}}")
out2.append("\\caption{Operacionalización de variables.}\\label{tab:operacionalizacion}\\\\")
out2.append("\\toprule")
out2.append(
    " & ".join(f"\\textbf{{{conv(h)}}}" for h in header2) + " \\\\"
)
out2.append("\\midrule")
out2.append("\\endfirsthead")
out2.append(f"\\multicolumn{{4}}{{l}}{{\\textit{{Tabla 2 (continuación): Operacionalización de variables.}}}}\\\\")
out2.append("\\toprule")
out2.append(
    " & ".join(f"\\textbf{{{conv(h)}}}" for h in header2) + " \\\\"
)
out2.append("\\midrule")
out2.append("\\endhead")
out2.append("\\midrule")
out2.append("\\multicolumn{4}{r}{\\textit{Continúa en la página siguiente}}\\\\")
out2.append("\\endfoot")
out2.append("\\bottomrule")
out2.append("\\endlastfoot")

for k, row in enumerate(data2):
    cells = [conv(c) for c in row]
    out2.append(" & ".join(cells) + " \\\\")
    if k < len(data2) - 1:
        out2.append("\\midrule[\\lightrulewidth]")

out2.append("\\end{longtable}")
out2.append("\\end{center}")
out2.append(LANDSCAPE_END)

table2_tex = "\n".join(out2)
with open(f"{BASE}/table2.tex", "w", encoding="utf-8") as f:
    f.write(table2_tex)

print("Tablas generadas: table1.tex, table2.tex")
print("ncols t1:", ncols, "nrows t1:", len(data1))
print("nrows t2:", len(data2))
