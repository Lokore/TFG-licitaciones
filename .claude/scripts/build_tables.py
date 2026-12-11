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
# Tabla 1: Cronograma de tareas (longtable vertical, ancho de texto)
# ---------------------------------------------------------------------------
with open(f"{BASE}/table1_raw.txt", encoding="utf-8") as f:
    raw1 = f.read()
rows1 = parse_pipe_table(raw1)
header1 = rows1[0]
data1 = rows1[1:]

ncols = len(header1)
assert ncols == 9, ncols

# Ancho de texto 14 cm: columna de tarea + 8 meses; con \tabcolsep=2pt cada
# columna ocupa su ancho + 4pt, de modo que el total no excede el texto.
colspec = ">{\\raggedright\\arraybackslash}p{6.26cm}" + "".join([" >{\\centering\\arraybackslash}p{0.81cm}"] * 8)

out = []
out.append("\\begingroup")
out.append("\\fontsize{9}{10.5}\\selectfont")
out.append("\\setlength{\\tabcolsep}{2pt}")
out.append("\\renewcommand{\\arraystretch}{1.0}")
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

prev_phase = False
for row in data1:
    is_phase = row[0].startswith("**")
    first = conv(row[0])
    cells = []
    for c in row[1:]:
        c2 = conv(c)
        cells.append(c2 if c2 else "")
    # La fila de fase y su primera tarea no se separan en el salto de pagina
    nobreak = is_phase or prev_phase
    line = first + " & " + " & ".join(cells) + (" \\\\*" if nobreak else " \\\\")
    out.append(line)
    prev_phase = is_phase

out.append("\\end{longtable}")
out.append("\\endgroup")

table1_tex = "\n".join(out)
with open(f"{BASE}/table1.tex", "w", encoding="utf-8") as f:
    f.write(table1_tex)

# ---------------------------------------------------------------------------
# Tabla 2: Operacionalizacion de variables (longtable vertical)
# ---------------------------------------------------------------------------
with open(f"{BASE}/table2_raw.txt", encoding="utf-8") as f:
    raw2 = f.read()
rows2 = parse_pipe_table(raw2)
header2 = rows2[0]
data2 = rows2[1:]
assert len(header2) == 4, header2

colspec2 = (
    ">{\\raggedright\\arraybackslash}p{3.12cm} "
    ">{\\raggedright\\arraybackslash}p{2.62cm} "
    ">{\\raggedright\\arraybackslash}p{2.62cm} "
    ">{\\raggedright\\arraybackslash}p{4.52cm}"
)

out2 = []
out2.append("\\begingroup")
out2.append("\\fontsize{8.5}{10}\\selectfont")
out2.append("\\setlength{\\tabcolsep}{4pt}")
out2.append("\\sloppy\\emergencystretch=2em")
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
out2.append("\\endgroup")

table2_tex = "\n".join(out2)
with open(f"{BASE}/table2.tex", "w", encoding="utf-8") as f:
    f.write(table2_tex)

print("Tablas generadas: table1.tex, table2.tex")
print("ncols t1:", ncols, "nrows t1:", len(data1))
print("nrows t2:", len(data2))
