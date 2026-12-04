"""Carimba «DEMONSTRAÇÃO» num PDF pronto: selo grande na capa (página 1) e faixa no rodapé de todas as páginas.
Uso: python3 pipeline/selo_demo.py arquivo.pdf [...]   (sobrescreve o arquivo; usado por pipeline/pacote_demo.sh)"""
import sys, io
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color

def overlay(w, h, capa):
    b = io.BytesIO(); cv = canvas.Canvas(b, pagesize=(w, h))
    txt = "DEMONSTRAÇÃO · dados públicos · processos citados são exemplo · nenhum dado de cliente"
    if capa:  # capa escura: sem retângulo branco (parecia «caixa» atrás de logo); pílula azul translúcida e texto claro
        cv.setFillColor(Color(0, 0.23, 0.30, alpha=0.88)); cv.roundRect(w / 2 - 80, h - 22, 160, 16, 8, stroke=0, fill=1)
        cv.setFillColor(Color(1, 1, 1)); cv.setFont("Helvetica-Bold", 10.5); cv.drawCentredString(w / 2, h - 17.5, "DEMONSTRAÇÃO")
        cv.setFillColor(Color(1, 1, 1, alpha=0.85)); cv.setFont("Helvetica-Bold", 7.5); cv.drawCentredString(w / 2, 4, txt)
    else:
        cv.setFillColor(Color(1, 1, 1)); cv.rect(w / 2 - 210, 0, 420, 13, stroke=0, fill=1)  # faixa própria: não encavala na nota de fonte
        cv.setFillColor(Color(0.85, 0.1, 0.1, alpha=0.9)); cv.setFont("Helvetica-Bold", 7.5); cv.drawCentredString(w / 2, 4, txt)
    cv.save(); b.seek(0); return PdfReader(b).pages[0]

for f in sys.argv[1:]:
    r = PdfReader(f); w = PdfWriter()
    for k, p in enumerate(r.pages):
        p.merge_page(overlay(float(p.mediabox.width), float(p.mediabox.height), k == 0)); w.add_page(p)
    w.write(f); print(f, len(r.pages), "páginas (selo DEMONSTRAÇÃO)")
