"""
toc_pages.py: calcula en que pagina cae cada titulo del .docx renderizandolo
con LibreOffice (headless) a PDF y buscando el texto de los titulos en cada
pagina (pdftotext). Lo usa md_to_docx_v2.py para dejar el indice (campo TOC)
con contenido cacheado: entradas + numeros de pagina, sin tener que pulsar F9.
El campo sigue siendo un TOC real y actualizable en Word.
"""
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


def available():
    return shutil.which('soffice') is not None and shutil.which('pdftotext') is not None


def _norm(s):
    return re.sub(r'\s+', ' ', s.replace('­', '')).strip()


def render_pdf(docx_path, workdir):
    workdir = Path(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    profile = workdir / 'lo_profile'
    subprocess.run(
        ['soffice', f'-env:UserInstallation=file://{profile}', '--headless',
         '--convert-to', 'pdf', '--outdir', str(workdir), str(docx_path)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
    pdf = workdir / (Path(docx_path).stem + '.pdf')
    if not pdf.exists():
        raise RuntimeError('LibreOffice no genero el PDF')
    return pdf


def page_texts(pdf):
    out = subprocess.run(['pdftotext', str(pdf), '-'], check=True,
                         capture_output=True, text=True).stdout
    return [_norm(p) for p in out.split('\f')[:-1]] if '\f' in out else [_norm(out)]


def compute_page_map(docx_path, headings, body_marker, workdir=None):
    """headings: lista de (numero_str o '', titulo). body_marker: texto del
    titulo repetido que abre el cuerpo (la busqueda empieza en esa pagina, para
    no confundir las entradas del propio indice con los titulos).
    Devuelve lista de paginas (1-based), una por titulo."""
    workdir = workdir or tempfile.mkdtemp(prefix='toc_')
    pdf = render_pdf(docx_path, workdir)
    pages = page_texts(pdf)
    marker = _norm(body_marker)[:60]
    start = next((i for i in range(1, len(pages)) if marker in pages[i]), 1)
    result = []
    cur = start
    for num, title in headings:
        needle = _norm(f'{num} {title}')[:70]
        found = None
        for i in range(cur, len(pages)):
            if needle in pages[i]:
                found = i
                break
        if found is None:   # reintento sin numero (p. ej. numeracion renderizada distinto)
            t = _norm(title)[:50]
            found = next((i for i in range(cur, len(pages)) if t in pages[i]), None)
        if found is None:
            raise RuntimeError(f'No se encontro el titulo en el PDF: {num} {title}')
        cur = found
        result.append(found + 1)
    return result
