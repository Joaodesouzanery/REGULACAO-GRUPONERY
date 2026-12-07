#!/usr/bin/env python3
"""Provas dos mandatos: para cada diretor, TODOS os links que sustentam as datas (DOU na página certa, Senado, agência, imprensa, PDF IRIS).
Zero token. Saída: documentos/agencias/provas_mandatos.csv e .md  (uma linha por link; sem link = «sem link»).
Links do DOU de 3 origens: (1) ato salvo do ZIP do DOU em data/fontes_dou/<ag>/*.txt (link «pesquisa.in.gov.br ... pagina=N» = página impressa do DOU), (2) campos *_url já na base,
(3) candidatos do PDF IRIS de 10/11/2026 (data/fontes_dou/iris_2026-11-10.json; ainda sem conferência: o Mac confere com dou_links_mac.py)."""
import json, csv, os, re, glob, unicodedata, datetime as dt
from mandatos_docs import AGS, carrega, br, NL, HOJE
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFKD", (s or "").lower()).encode("ascii", "ignore").decode()).strip()

def tipo(u):
    if "in.gov.br" in u or "pesquisa.in.gov.br" in u: return "DOU"
    if "senado" in u: return "Senado"
    if "gov.br" in u or "antt.gov.br" in u: return "agência"
    return "imprensa/outro"

def urls(m):
    out = []
    def rec(k, v):
        if isinstance(v, str) and v.startswith("http"): out.append((k, v))
        elif isinstance(v, list):
            for x in v: rec(k, x)
        elif isinstance(v, dict):
            for kk, x in v.items(): rec(f"{k}.{kk}", x)
    for k, v in m.items(): rec(k, v)
    return out

# atos locais do DOU (ZIP do INLABS)
ATOS = {}
for ag in AGS:
    L = []
    for f in glob.glob(f"{R}/data/fontes_dou/{ag}/*.txt"):
        t = open(f, encoding="utf-8", errors="ignore").read()
        h = t.split("\n", 2)
        mm = re.search(r"DOU (\d{4}-\d\d-\d\d) \| (\w+) \| pág\. (\d+) \| ([^|]*)\|", h[0])
        pdf = re.search(r"(http\S+visualiza\S+)", t)
        if not (mm and pdf): continue
        if not re.search(r"nomear|nomeia|exonerar|exonera|designar|reconduzir|reconduz|mandato|posse|renuncia|declarar vag|convoc", norm(t)) or re.search(r"diaria|viagem|ferias|pensao|aposentadoria|auxilio", norm(t[:3000])): continue
        corpo = norm(t)
        im = re.search(r"idMateria (\d+)", h[0]); L.append(dict(idm=(im.group(1) if im else ""), data=mm.group(1), pag=mm.group(3), tit=(t.split("\n\n", 1)[1][:70].strip() if "\n\n" in t else ""), url=pdf.group(1), corpo=corpo))
    ATOS[ag] = L
RES = json.load(open(f"{R}/data/fontes_dou/links_resolvidos.json")) if os.path.exists(f"{R}/data/fontes_dou/links_resolvidos.json") else {}
VER = json.load(open(f"{R}/data/fontes_dou/links_atos.json")) if os.path.exists(f"{R}/data/fontes_dou/links_atos.json") else {}
IRIS = json.load(open(f"{R}/data/fontes_dou/iris_2026-11-10.json"))["links"]

linhas = []; resumo = {}
for ag in AGS:
    for m in carrega(ag):
        nome = m.get("nome_completo") or m.get("diretor"); nn = norm(nome)
        itens = []
        for k, u in urls(m):
            itens.append((tipo(u), f"campo da base: {k}", u, "salvo na base"))
        for a in ATOS[ag]:
            if nn and nn in a["corpo"]:
                itens.append(("DOU", f"ato de {br(a['data'])}, pág. {a['pag']}: {a['tit']}", a["url"], "texto do ZIP cita o nome"))
        sob = norm(m.get("diretor")).split()[-1] if m.get("diretor") else ""
        for l in IRIS:
            if l["agencia"].lower() == ag and sob and sob in norm(l["linha"]):
                itens.append(("DOU", f"link do PDF IRIS (linha «{l['linha'][:60]}»)", l["url"], "candidato do PDF IRIS; a conferir no Mac"))
        itens = [(t, c, u, (VER.get(u + "|" + nome, {}).get("status") and "conferido no Mac: " + VER[u + "|" + nome]["status"]) or s) for t, c, u, s in itens]
        seen = set(); u2 = []
        for t, c, u, s in itens:
            if u in seen: continue
            seen.add(u); u2.append((t, c, u, s))
        dou = [x for x in u2 if x[0] == "DOU"]
        resumo[(ag, nome)] = (len(u2), len(dou))
        em = "em exercício" if (not m.get("fim") or m["fim"] > HOJE) else "encerrado"
        if not u2: linhas.append([ag.upper(), nome, m.get("cargo"), em, br(m.get("inicio")), br(m.get("fim_legal") or m.get("fim")), "sem link", "", "", "sem link"])
        for t, c, u, s in u2: linhas.append([ag.upper(), nome, m.get("cargo"), em, br(m.get("inicio")), br(m.get("fim_legal") or m.get("fim")), t, c, u, s])
os.makedirs(f"{R}/documentos/agencias", exist_ok=True)
with open(f"{R}/documentos/agencias/provas_mandatos.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["agencia", "nome", "cargo", "situacao", "inicio", "fim", "tipo", "o que sustenta", "url", "status"]); w.writerows(linhas)
tot = len(resumo); sem = sum(1 for v in resumo.values() if v[0] == 0); semdou = sum(1 for v in resumo.values() if v[1] == 0)
atu = [(k, v) for k, v in resumo.items()]
print(f"mandatos {tot}; sem nenhum link {sem}; sem link do DOU {semdou}; linhas {len(linhas)}")

# Markdown: só os em exercício (para conferência rápida)
L = ["# Provas dos mandatos (em exercício): links por pessoa", f"Posição {br(HOJE)}. Status «candidato do PDF IRIS» = link ainda não aberto; o Mac confere com `dou_links_mac.py`.", ""]
cur = None
for r in linhas:
    if r[3] != "em exercício": continue
    if r[0] != cur: cur = r[0]; L += ["", f"## {cur}", "", "| Nome | Cargo | Início | Fim legal | Tipo | O que sustenta | Link | Status |", "|---|---|---|---|---|---|---|---|"]
    L.append(f"| {r[1]} | {(r[2] or '')[:30]} | {r[4]} | {r[5]} | {r[6]} | {r[7][:50]} | {r[8]} | {r[9]} |")
open(f"{R}/documentos/agencias/provas_mandatos.md", "w", encoding="utf-8").write("\n".join(L))
