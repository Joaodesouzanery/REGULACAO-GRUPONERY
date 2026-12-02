#!/usr/bin/env python3
"""Testes automáticos de documento de cliente/demo (HTML ou PDF). Exit 1 se algum teste GRAVE falhar.
Uso: python3 pipeline/checar_documento.py <arquivo.html|.pdf> [...] [--demo]
Catálogo dos erros: docs/erros_documentos.md."""
import re, sys, html as H

def texto_de(caminho):
    if caminho.lower().endswith(".pdf"):
        from pypdf import PdfReader
        return [p.extract_text() or "" for p in PdfReader(caminho).pages], None
    raw = open(caminho, encoding="utf-8", errors="ignore").read()
    raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    t = H.unescape(re.sub(r"<[^>]+>", " ", raw))
    return [t], raw

PROC = re.compile(r"\b\d{5}\.\d{6}/\d{4}-\d{2}\b|\b\d{5}\.\d{3}\d{3}/\d{4}-\d{2}\b")

def checar(caminho, demo=False):
    pags, raw = texto_de(caminho)
    erros = []
    avisos = []
    def err(p, msg): erros.append(f"GRAVE p.{p}: {msg}")
    def aviso(p, msg): avisos.append(f"MÉDIO p.{p}: {msg}")
    pdf = caminho.lower().endswith(".pdf")
    vistos = {}
    for i, t in enumerate(pags, 1):
        tt = re.sub(r"\s+", " ", t)
        # processo repetido na mesma página (lista/tabela duplicada)
        for m in set(PROC.findall(tt)):
            n = len(re.findall(re.escape(m), tt))
            if n > 2: err(i, f"processo {m} aparece {n} vezes")
            vistos.setdefault(m, []).append(i)
        for m in re.finditer(r"\b(Dr\.|Dra\.|advogad[oa]s?)\s+[A-ZÁÉÍÓÚÂÊÔÃÕ][a-záéíóúâêôãõç]+", tt):
            err(i, f"nome de advogado: «{m.group(0)}»")
        if re.search(r"atribui[cç][aã]o prov[aá]vel", tt, re.I): err(i, "«atribuição provável»")
        # palavra truncada: «…» colado a letra que não termina palavra em português (ex.: «transmiss…», «distribuid…»)
        for m in re.finditer(r"([A-Za-záéíóúâêôãõç]*[a-záéíóúâêôãõç]{2})…", tt):
            ctx = tt[max(0, m.start()-25):m.end()]
            if not re.search(r"[aeiouáéíóúâêôãõslmrzxn]$", m.group(1), re.I):
                err(i, f"texto cortado no meio da palavra: «{ctx}»")
            elif len(m.group(1)) <= 3:
                aviso(i, f"corte logo após preposição/artigo: «{ctx}»")
        if tt.count("(") > tt.count(")"):
            (aviso if pdf else err)(i, f"parêntese aberto não fechado ({tt.count('(')} × {tt.count(')')})")
        if re.search(r"\b0 de 0\b", tt): err(i, "«0 de 0» (percentual/contagem sem denominador)")
        if re.search(r"[Nn]enhum item", tt) and re.search(PROC, tt) and len(PROC.findall(tt)) >= 1:
            err(i, "contradição: «Nenhum item» com processos listados na mesma página")
    if raw:
        for tab in re.findall(r"(?is)<table.*?</table>", raw):
            txt = re.sub(r"<[^>]+>", " ", tab)
            if re.search(r"Diretor[- ]Geral|Diretor[- ]Presidente", txt) and re.search(r"(?i)diretor", txt):
                linhas = [re.sub(r"<[^>]+>", " ", l) for l in re.findall(r"(?is)<tr.*?</tr>", tab)]
                dados = [l for l in linhas if re.search(r"(?i)diretor", l) and not re.search(r"(?is)<th", l)]
                corpo = [l for l in re.findall(r"(?is)<tr.*?</tr>", tab) if "<th" not in l.lower()]
                if corpo:
                    primeira = re.sub(r"<[^>]+>", " ", corpo[0])
                    if not re.search(r"Diretor[- ](Geral|Presidente)", primeira):
                        err(1, "tabela de diretoria: Diretor-Geral não é a primeira linha")
    if demo and pdf and not any(re.search(r"DEMONSTRA[CÇ][AÃ]O", t, re.I) for t in pags):
        err(1, "selo DEMONSTRAÇÃO ausente (--demo)")
    if demo and caminho.lower().endswith(".pdf"):
        sem = [i for i, t in enumerate(pags, 1) if not re.search(r"DEMONSTRA[CÇ][AÃ]O", t, re.I)]
        if sem: err(sem[0], f"selo ausente em {len(sem)} página(s): {sem[:10]}")
    return erros, avisos

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    demo = "--demo" in sys.argv
    if not args: print(__doc__); sys.exit(2)
    falhou = False
    for a in args:
        e, av = checar(a, demo)
        print(f"{'FALHA' if e else 'OK   '} {a}")
        for x in e + av: print("   ", x)
        falhou |= bool(e)
    sys.exit(1 if falhou else 0)

if __name__ == "__main__":
    main()
