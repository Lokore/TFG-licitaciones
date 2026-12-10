#!/usr/bin/env bash
# Regenera los entregables del anteproyecto a partir de trabajo/anteproyecto_borrador.md:
#   trabajo/Anteproyecto_TFG_licitaciones.docx  (Word, python-docx)
#   trabajo/Anteproyecto_TFG_licitaciones.tex   (LaTeX)
#   trabajo/Anteproyecto_TFG_licitaciones.pdf   (latexmk -pdf)
# Los archivos intermedios (body.tex, tablas, .aux/.log/.toc/...) van a
# TFG_BUILD_DIR (por defecto una carpeta temporal), nunca a trabajo/.
# Uso: TFG_BUILD_DIR=<scratchpad>/build bash .claude/scripts/generar_entregables.sh
set -euo pipefail

SCRIPTS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$SCRIPTS/../.." && pwd)"
export TFG_BUILD_DIR="${TFG_BUILD_DIR:-${TMPDIR:-/tmp}/tfg_build}"
mkdir -p "$TFG_BUILD_DIR"
NAME=Anteproyecto_TFG_licitaciones

# Word (md_to_docx_v2.py renderiza el .docx con LibreOffice headless (soffice + pdftotext)
# para calcular las paginas y dejar el indice TOC ya poblado; usa TFG_BUILD_DIR/toc como
# carpeta de trabajo, nunca trabajo/. Sin soffice el indice sale sin numeros de pagina.)
[ -f "$SCRIPTS/templates/base_template.docx" ] || python3 "$SCRIPTS/make_base_template.py"
python3 "$SCRIPTS/md_to_docx_v2.py"

# LaTeX
python3 "$SCRIPTS/md_to_tex.py"
python3 "$SCRIPTS/build_tables.py"
python3 "$SCRIPTS/assemble.py"

# PDF (compilado fuera de trabajo/; solo se copia el .pdf final)
# pdflatex -outdir busca imágenes primero en TFG_BUILD_DIR: una copia vieja ahí taparía la de trabajo/img
rm -rf "$TFG_BUILD_DIR/img"
cd "$REPO/trabajo"
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir="$TFG_BUILD_DIR" "$NAME.tex"
cp "$TFG_BUILD_DIR/$NAME.pdf" "$REPO/trabajo/$NAME.pdf"
echo "OK: entregables regenerados en $REPO/trabajo/"
