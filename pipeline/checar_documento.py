#!/usr/bin/env python3
"""Testes automáticos de documento de cliente/demo (HTML ou PDF). Exit 1 se algum teste GRAVE falhar.
Uso: python3 pipeline/checar_documento.py <arquivo.html|.pdf> [...] [--demo] [--paginas 6-7]
Catálogo dos erros: docs/erros_documentos.md."""
import json, re, sys, html as H

def texto_de(caminho):
    if caminho.lower().endswith(".pdf"):
        from pypdf import PdfReader
        return [p.extract_text() or "" for p in PdfReader(caminho).pages], None
    raw = open(caminho, encoding="utf-8", errors="ignore").read()
    raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    t = H.unescape(re.sub(r"<[^>]+>", " ", raw))
    return [t], raw

PROC = re.compile(r"\b\d{5}\.\d{6}/\d{4}-\d{2}\b|\b\d{5}\.\d{3}\d{3}/\d{4}-\d{2}\b")

def checar(caminho, demo=False, paginas=None):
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
        # rótulos antigos de «desfecho» (inferência por palavra-chave, juízo de ganho/perda): usar os factuais de desfecho.ROT_CLASSE
        for m in re.finditer(r"(?<![\w«])(Favor[aá]vel|Desfavor[aá]vel|Neutro)(?![\w»])(?=\s*(?:$|[|·•]|\d))|\b(a favor da empresa|contra a empresa|favor[aá]vel [àa] empresa|desfavor[aá]vel [àa] empresa)\b", t if pdf else tt, re.M):
            err(i, f"rótulo antigo de desfecho: «{m.group(0)}» (usar «Provido», «Negado», «Aprovado», «Retirado de pauta»…)")
            break
        if re.search(r"[Nn]enhum item", tt) and re.search(PROC, tt) and len(PROC.findall(tt)) >= 1:
            err(i, "contradição: «Nenhum item» com processos listados na mesma página")
    if raw:
        # fonte mínima: nada abaixo de 9 pt fora de rodapé/legenda (skill tamanho-minimo-fonte; CSS de design.py)
        _css = " ".join(re.findall(r"(?is)<style[^>]*>(.*?)</style>", open(caminho, encoding="utf-8", errors="ignore").read()))
        _peq = sorted({float(x) for x in re.findall(r"font-size:\s*([\d.]+)pt", _css) if float(x) < 9.0})
        if _peq: aviso(1, f"font-size abaixo de 9 pt no CSS: {_peq} (aceitável só em rodapé/legenda; meta: texto corrido 12 pt, tabela 10,5 pt)")
        # logo do cliente: sem fundo (canto transparente) e sem caixa branca na capa escura
        if re.search(r'class="lcli"', raw):
            aviso(1, "capa: logo do cliente dentro de caixa branca (falta <logo>_claro.png; rode pipeline/tirar_fundo.py)")
        import base64, io
        for m in re.finditer(r'(?:class="(?:lcli(?: lclib)?)"><img src|<img src)="data:image/(?:png|jpeg|jpg|webp);base64,([A-Za-z0-9+/=]+)"(?: class="(hcli)")?', raw):
            if not (m.group(0).startswith('class="lcli') or m.group(2) == "hcli"): continue
            try:
                from PIL import Image
                im = Image.open(io.BytesIO(base64.b64decode(m.group(1)))).convert("RGBA")
                w, h = im.size
                cantos = [im.getpixel(xy)[3] for xy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))]
                if min(cantos) > 16 and max(cantos) > 16:
                    err(1, "logo do cliente com fundo opaco (canto sem transparência): gerar _semfundo/_claro com pipeline/tirar_fundo.py")
                    break
            except Exception:
                pass
        for tab in re.findall(r"(?is)<table.*?</table>", raw):
            txt = re.sub(r"<[^>]+>", " ", tab)
            if re.search(r"(?i)<th[^>]*>\s*(voto|fala no minuto)", tab): continue  # quadro de votos de um item: ordem = relator primeiro, não é o quadro da diretoria
            if re.search(r"Diretor[- ]Geral|Diretor[- ]Presidente", txt) and re.search(r"(?i)diretor", txt):
                linhas = [re.sub(r"<[^>]+>", " ", l) for l in re.findall(r"(?is)<tr.*?</tr>", tab)]
                dados = [l for l in linhas if re.search(r"(?i)diretor", l) and not re.search(r"(?is)<th", l)]
                corpo = [l for l in re.findall(r"(?is)<tr.*?</tr>", tab) if "<th" not in l.lower()]
                if corpo:
                    primeira = re.sub(r"<[^>]+>", " ", corpo[0])
                    if not re.search(r"Diretor[- ](Geral|Presidente)", primeira):
                        err(1, "tabela de diretoria: Diretor-Geral não é a primeira linha")
    if paginas and pdf and not (paginas[0] <= len(pags) <= paginas[1]):
        aviso(1, f"{len(pags)} páginas; meta {paginas[0]}–{paginas[1]} (skill pagina-cheia)")
    if demo and pdf and not any(re.search(r"DEMONSTRA[CÇ][AÃ]O", t, re.I) for t in pags):
        err(1, "selo DEMONSTRAÇÃO ausente (--demo)")
    if demo and caminho.lower().endswith(".pdf"):
        sem = [i for i, t in enumerate(pags, 1) if not re.search(r"DEMONSTRA[CÇ][AÃ]O", t, re.I)]
        if sem: err(sem[0], f"selo ausente em {len(sem)} página(s): {sem[:10]}")
    # 08/12/2026: setor errado (ex.: Copa Energia é GLP, não geração de energia). --empresa clientes/.../empresa.json com perfil.palavras_proibidas
    if "--empresa" in sys.argv:
        _emp = json.load(open(sys.argv[sys.argv.index("--empresa") + 1], encoding="utf-8"))
        for w in (_emp.get("perfil") or {}).get("palavras_proibidas", []):
            for i, t in enumerate(pags[:3], 1):
                if re.search(w, re.sub(r"\s+", " ", t), re.I): err(i, f"setor errado para a empresa: «{w}» (perfil.nao_e)")
    return erros, avisos

def main():
    pg = None
    if "--paginas" in sys.argv:  # --paginas 6-7
        _a, _b = sys.argv[sys.argv.index("--paginas") + 1].split("-"); pg = (int(_a), int(_b))
    args = [a for a in sys.argv[1:] if not a.startswith("--") and not re.fullmatch(r"\d+-\d+", a) and not a.endswith(".json")]
    demo = "--demo" in sys.argv
    if not args: print(__doc__); sys.exit(2)
    falhou = False
    for a in args:
        e, av = checar(a, demo, pg)
        print(f"{'FALHA' if e else 'OK   '} {a}")
        for x in e + av: print("   ", x)
        falhou |= bool(e)
    sys.exit(1 if falhou else 0)

if __name__ == "__main__":
    main()
