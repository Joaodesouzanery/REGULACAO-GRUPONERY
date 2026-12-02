"""Carimba «DEMONSTRAÇÃO» num PDF pronto: selo grande na capa (página 1) e faixa no rodapé de todas as páginas.
Uso: python3 pipeline/selo_demo.py arquivo.pdf [...]   (sobrescreve o arquivo; usado por pipeline/pacote_demo.sh)"""
import sys, io
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color

def overlay(w, h, capa):
    b = io.BytesIO(); cv = canvas.Canvas(b, pagesize=(w, h))
    cv.setFillColor(Color(0.85, 0.1, 0.1, alpha=0.9)); cv.setFont("Helvetica-Bold", 8)
    cv.drawCentredString(w / 2, 6, "DEMONSTRAÇÃO · dados públicos · processos citados são exemplo · nenhum dado de cliente")
    if capa:
        cv.saveState(); cv.translate(w - 150, h - 60); cv.rotate(-8)
        cv.setStrokeColor(Color(0.85, 0.1, 0.1)); cv.setLineWidth(2.5); cv.roundRect(-115, -18, 230, 40, 6)
        cv.setFont("Helvetica-Bold", 22); cv.drawCentredString(0, -6, "DEMONSTRAÇÃO"); cv.restoreState()
    cv.save(); b.seek(0); return PdfReader(b).pages[0]

for f in sys.argv[1:]:
    r = PdfReader(f); w = PdfWriter()
    for k, p in enumerate(r.pages):
        p.merge_page(overlay(float(p.mediabox.width), float(p.mediabox.height), k == 0)); w.add_page(p)
    w.write(f); print(f, len(r.pages), "páginas (selo DEMONSTRAÇÃO)")
