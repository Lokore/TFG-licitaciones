#!/usr/bin/env python3
# -*- coding: utf-8 -*-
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
OUT_TEX = Path(os.environ.get("TFG_OUT_DIR", REPO / "trabajo")) / "Anteproyecto_TFG_licitaciones.tex"

with open(f"{BASE}/body.tex", encoding="utf-8") as f:
    body = f.read()
with open(f"{BASE}/table1.tex", encoding="utf-8") as f:
    table1 = f.read()
with open(f"{BASE}/table2.tex", encoding="utf-8") as f:
    table2 = f.read()

# Fecha de la portada: se toma del .md (linea "D de <mes> de AAAA" antes del primer '---')
import re
_md_src = Path(os.environ.get("TFG_MD_SRC", REPO / "trabajo" / "anteproyecto_borrador.md"))
_cover = _md_src.read_text(encoding="utf-8").split("\n---", 1)[0]
_dm = re.search(r"^\s*(\d{1,2} de [a-záéíóú]+ de \d{4})\s*$", _cover, re.M | re.I)
COVER_DATE = _dm.group(1) if _dm else "2 de noviembre de 2026"


def _cover_person(label, default):
    """Nombre (con titulo) de la linea '<label>: **Nombre**' de la portada del .md."""
    m = re.search(r"^\s*" + re.escape(label) + r":\s*\*\*(.+?)\*\*\s*$", _cover, re.M)
    name = m.group(1).strip() if m else default
    return name.replace("\\", "").replace("&", r"\&").replace("%", r"\%").replace("_", r"\_")


# Orientador y profesor de la catedra: tambien se leen del .md para que no se desfasen
COVER_ORIENTADOR = _cover_person("Profesor Orientador", "Ing. Mag. Jorge Luis Arrúa Ginés")
COVER_PROFESOR = _cover_person("Profesor de la Cátedra", "Ing. MSc. Gabriela Matilde Bobadilla de Almada")

figure1_block = r"""\begin{figure}[H]
\centering
\includegraphics[height=0.62\textheight]{img/figura2.png}
\caption{Diagrama de flujo de las fases del trabajo.}
\label{fig:fases}
\end{figure}"""

figure2_block = r"""\begin{figure}[H]
\centering
\includegraphics[width=0.95\linewidth]{img/figura1.png}
\caption{Diagrama funcional del prototipo web.}
\label{fig:funcional}
\end{figure}"""

body = body.replace("@@FIGURE_1@@", figure1_block)
body = body.replace("@@FIGURE_2@@", figure2_block)
body = body.replace("@@TABLE_1@@", table1)
# La Tabla 2 (epigrafe incluido) arranca siempre en hoja nueva
body = body.replace("@@TABLE_2@@", "\\clearpage\n" + table2)

PREAMBLE = r"""\documentclass[12pt,a4paper]{article}

% --- Permitir que \url corte en guiones (evita lineas desbordadas en DOIs/URLs largas) ---
\PassOptionsToPackage{hyphens}{url}

% --- Idioma y codificacion ---
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage[spanish]{babel}

% --- Tipografia: Times New Roman (equivalente Nimbus Roman via mathptmx) ---
\usepackage{amsmath}
\usepackage{mathptmx}

% --- Microtipografia: reduce overfull/underfull (protrusion + expansion) ---
\usepackage{microtype}

% --- Geometria de pagina: A4, margenes medidos sobre ptfg_ieee.pdf ---
\usepackage[a4paper,left=3.5cm,right=3.5cm,top=3.5cm,bottom=3.0cm]{geometry}

% --- Figuras y tablas ---
\usepackage{graphicx}
\usepackage{float}
\usepackage{longtable}
\usepackage{booktabs}
\usepackage{array}
% Todas las hojas son A4 vertical con los mismos margenes (sin secciones apaisadas)
\usepackage{caption}
\captionsetup{labelfont=bf,font=normalsize,justification=centering,labelsep=colon}
\captionsetup[longtable]{justification=centering}

% --- Numeracion multinivel real (hasta 5 niveles) y TOC a la misma profundidad ---
\setcounter{secnumdepth}{5}
\setcounter{tocdepth}{5}

\usepackage[nobottomtitles*]{titlesec}
\renewcommand{\bottomtitlespace}{.12\textheight}
\titleformat{\section}{\normalfont\Large\bfseries}{\thesection.}{0.8em}{}
\titleformat{\subsection}{\normalfont\large\bfseries}{\thesubsection.}{0.8em}{}
\titleformat{\subsubsection}{\normalfont\normalsize\bfseries}{\thesubsubsection.}{0.6em}{}
% Niveles 3 a 5: alineados a la izquierda, sin sangria, sin cursiva, numero
% pegado al texto (separacion corta) y salto de linea tras el titulo.
\titleformat{\paragraph}[hang]{\normalfont\normalsize\bfseries}{\theparagraph.}{0.6em}{}
\titlespacing*{\paragraph}{0pt}{2.5ex plus 1ex minus .2ex}{1ex}
\titleformat{\subparagraph}[hang]{\normalfont\normalsize\bfseries}{\thesubparagraph.}{0.6em}{}
\titlespacing*{\subparagraph}{0pt}{2.5ex plus 1ex minus .2ex}{1ex}

% --- Sangria de primera linea tras un encabezado (como en ptfg_ieee.pdf) ---
\usepackage{indentfirst}
\usepackage{needspace}
\setlength{\parindent}{1.25cm}

% --- Lista de referencias con sangria francesa (como en el .docx) ---
\usepackage{enumitem}
\newenvironment{reflist}{%
  \small\sloppy
  \begin{list}{}{%
    \setlength{\leftmargin}{1cm}%
    \setlength{\itemindent}{-1cm}%
    \setlength{\itemsep}{8pt}%
    \setlength{\parsep}{0pt}%
    \setlength{\listparindent}{0pt}%
  }%
}{\end{list}}

% --- Lista de tareas sin vineta: el numero de tarea (1.1., 1.2., ...) es la etiqueta,
%     con sangria francesa (el numero ya es parte del contenido) ---
\newenvironment{tasklist}{%
  \begin{list}{}{%
    \setlength{\leftmargin}{1.7cm}%
    \setlength{\labelwidth}{1.3cm}%
    \setlength{\labelsep}{0.4cm}%
    \setlength{\itemsep}{2pt}%
    \setlength{\parsep}{0pt}%
    \setlength{\topsep}{4pt}%
    \renewcommand{\makelabel}[1]{##1\hfil}%
  }%
}{\end{list}}

% --- Indice con el nombre exacto de la plantilla oficial ---
\renewcommand{\contentsname}{Índice}

% --- Hiperenlaces (se carga al final, como recomienda hyperref) ---
\usepackage[hidelinks]{hyperref}
\hypersetup{
  pdftitle={Implementación de métodos multicriterio para la evaluación de licitaciones},
  pdfauthor={Alex Rafael Benítez Patiño, Roger Iván Domínguez Agüero},
  pdflang={es}
}

\begin{document}

% babel-spanish redefine \tablename a "Cuadro" dentro de \captionsspanish,
% invocado en \begin{document}; se fuerza aqui "Tabla" para que coincida con
% la plantilla oficial y con el .docx ya entregado ("Tabla N:").
\renewcommand{\tablename}{Tabla}

% =============================================================================
% PORTADA (replica el diseño de ptfg_ieee.pdf, con los datos reales del trabajo)
% =============================================================================
\begin{titlepage}
\begin{center}
\textbf{Universidad Nacional del Este}\\[2pt]
\textbf{Facultad Politécnica}
\end{center}
\vspace{-6pt}
\noindent\rule{\linewidth}{0.6pt}

\begin{center}
\textbf{\large Anteproyecto de Trabajo Final de Grado}

\vspace{6pt}
\textbf{Carrera Análisis de Sistemas}\\
\textbf{Cátedra Trabajo Final de Grado I}

\vspace{3.2cm}
{\fontsize{20}{25}\selectfont \textbf{Implementación de métodos multicriterio\\
para la evaluación de licitaciones}}

\vspace{1.2cm}
Por: \textbf{Alex Rafael Benítez Patiño}\textsuperscript{1}\\
y \textbf{Roger Iván Domínguez Agüero}\textsuperscript{2}

\vspace{0.8cm}
Profesor Orientador: \textbf{@@COVER_ORIENTADOR@@}

\vspace{0.6cm}
Profesor de la Cátedra: \textbf{@@COVER_PROFESOR@@}

\vspace{1.5cm}
{\small
\textsuperscript{1}Tel: 0973152159,\\
correo electrónico: alexrafaelbenitez@gmail.com

\vspace{4pt}
\textsuperscript{2}Tel: 0973720964,\\
correo electrónico: indzrs2015@gmail.com
}

\vfill
\textbf{Ciudad del Este, Alto Paraná - Paraguay}

@@COVER_DATE@@
\end{center}
\end{titlepage}
% La portada no lleva numero; titlepage reinicia el contador, asi que se fija en 2
% (la portada es la pagina 1) para coincidir con la numeracion fisica del .docx.
\setcounter{page}{2}

% =============================================================================
% INDICE (campo TOC real de LaTeX; se recalcula solo con cada compilacion)
% =============================================================================
\tableofcontents
\clearpage

% =============================================================================
% TITULO REPETIDO AL INICIO DEL CUERPO (como en ptfg_ieee.pdf, pagina 3)
% =============================================================================
\begin{center}
{\Large Implementación de métodos multicriterio para la evaluación de licitaciones}
\end{center}
\vspace{1.2cm}

"""

CLOSING = r"""
\end{document}
"""

full = ((PREAMBLE + body + CLOSING).replace("@@COVER_DATE@@", COVER_DATE)
        .replace("@@COVER_ORIENTADOR@@", COVER_ORIENTADOR).replace("@@COVER_PROFESOR@@", COVER_PROFESOR))

with open(OUT_TEX, "w", encoding="utf-8") as f:
    f.write(full)

print("Documento ensamblado:", OUT_TEX, len(full), "caracteres")
