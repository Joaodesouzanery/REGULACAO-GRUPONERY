#!/usr/bin/env python3
"""Extrai concessões rodoviárias das páginas oficiais da ANTT baixadas em data/concessoes/mac/
(antt_rodovias__*.html) e acrescenta a data/concessoes/contratos_f1.json sem duplicar nem apagar.
Uso: python3 pipeline/concessoes_extrair.py [--data-coleta AAAA-MM-DD] [--seco]"""
import re, html, json, sys, glob, os, datetime
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = f"{RAIZ}/data/concessoes/mac"; SAIDA = f"{RAIZ}/data/concessoes/contratos_f1.json"
UFS = set("AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split())
NL = "não localizado na página"
DC = sys.argv[sys.argv.index("--data-coleta") + 1] if "--data-coleta" in sys.argv else "2026-12-13"
CAMPOS = ["Empresas Controladoras", "Trecho Objeto da Concessão", "Extensão do Trecho Concedido", "Data da Assinatura",
          "In[ií]cio da Concessão", "Prazo da Concessão", "Início da Cobrança de Pedágio", "Compromissos assumidos",
          "Edital", "Data de reajuste[^:]*", "Término da Concessão", "Fim da Concessão", "Vig[êe]ncia[^:]*"]

def texto(t):
    i = t.find('id="content"'); b = t[i:] if i >= 0 else t
    j = b.find("<footer"); b = b[:j] if j > 0 else b
    b = re.sub(r"<script.*?</script>|<style.*?</style>", "", b, flags=re.S)
    s = html.unescape(re.sub(r"<[^>]+>", "\n", b)).replace("\xa0", " ")
    return [l.strip() for l in s.split("\n") if l.strip() and l.strip() != 'id="content">']

def campo(linhas, rot):
    for k, l in enumerate(linhas):
        m = re.match(rf"^({rot})\s*:\s*(.*)$", l, re.I)
        if m:
            v = m.group(2).strip()
            if not v and k + 1 < len(linhas) and not linhas[k + 1].rstrip().endswith(":"): v = linhas[k + 1]
            return v.strip() or None
    return None

def data_iso(s):
    m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", s or "")
    return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else None

def extrai(f):
    t = open(f, encoding="utf-8", errors="ignore").read()
    can = re.search(r'<link rel="canonical" href="([^"]+)"', t)
    url = can.group(1) if can else None
    if not url or "/lista-de-concessoes/" not in url: return None  # lista geral, histórico etc.
    L = texto(t); nome = L[0] if L else NL
    g = {c: campo(L, c) for c in CAMPOS}
    if not g["Trecho Objeto da Concessão"]: return None
    trecho = g["Trecho Objeto da Concessão"]
    ufs = sorted(set(re.findall(r"\b([A-Z]{2})\b", trecho)) & UFS)
    br = set()
    for m in re.finditer(r"BR[\s-]?(\d{3}(?:\s*/\s*\d{3})*)", trecho):
        br |= {f"BR-{n}" for n in re.findall(r"\d{3}", m.group(1))}
    br = sorted(br)
    ext = g["Extensão do Trecho Concedido"]
    objeto = f"{trecho} | extensão: {ext or NL} | rodovias: {', '.join(br) or NL} | UFs: {', '.join(ufs) or NL}"
    ini = g["In[ií]cio da Concessão"]; ini_iso = data_iso(ini); prazo = g["Prazo da Concessão"]
    fim_txt = g["Término da Concessão"] or g["Fim da Concessão"] or g["Vig[êe]ncia[^:]*"]
    if data_iso(fim_txt):
        fim, rot = data_iso(fim_txt), "data de término publicada na página da ANTT"
    elif ini_iso and prazo and re.search(r"(\d+)\s*anos", prazo):
        n = int(re.search(r"(\d+)\s*anos", prazo).group(1)); y, m, d = map(int, ini_iso.split("-"))
        try: fd = datetime.date(y + n, m, d)
        except ValueError: fd = datetime.date(y + n, m, 28)
        fim = (fd - datetime.timedelta(days=1)).isoformat()
        rot = f"estimado: início da concessão ({ini_iso}) + prazo de {n} anos informado na página; a página não traz data de término nem prorrogações"
    else:
        fim, rot = NL, "a página não traz data de término nem prazo calculável"
    u = url.lower()
    if "caducidade" in u: sit = "caducidade declarada (conforme endereço/título da página da ANTT)"
    elif "encerrad" in u: sit = "encerrada (listada em contratos encerrados na página da ANTT)"
    elif fim != NL and fim < datetime.date.today().isoformat():
        sit = "vigente segundo a lista da ANTT; prazo estimado já vencido (conferir prorrogação/aditivo)"
    else: sit = "vigente (listada na lista de concessões da ANTT)"
    comp = g["Compromissos assumidos"] or ""
    num = re.search(r"(PG[-\s]?\d+/\d+(?:-\d+)?|n[ºo°]\s*[\d./-]+)", comp)
    return dict(agencia="antt", setor="rodovia", objeto=objeto, concessionaria=nome,
                grupo=g["Empresas Controladoras"] or NL, numero_contrato=num.group(1) if num else NL,
                edital=g["Edital"] or NL, data_assinatura=data_iso(g["Data da Assinatura"]) or NL,
                inicio_concessao=(f"{ini_iso} ({prazo})" if ini_iso and prazo else ini_iso or NL),
                fim_vigencia=fim, fim_vigencia_rotulo=rot, situacao=sit, url_fonte=url, url_fonte_pagina=url,
                data_coleta=DC)

def main():
    base = json.load(open(SAIDA, encoding="utf-8"))
    vistos = {c.get("url_fonte_pagina") or c.get("url_fonte") for c in base["contratos"]}
    vistos |= {(c.get("agencia"), c.get("setor"), c.get("concessionaria", "").lower()) for c in base["contratos"]}
    novos = []
    for f in sorted(glob.glob(f"{D}/antt_rodovias__*.html")):
        r = extrai(f)
        if not r: continue
        k = (r["agencia"], r["setor"], r["concessionaria"].lower())
        if r["url_fonte"] in vistos or k in vistos: continue
        vistos |= {r["url_fonte"], k}; novos.append(r)
    sit = lambda s: "vigentes" if s.startswith("vigente") else "encerradas/caducidade"
    print(f"novos: {len(novos)}", {x: sum(sit(r['situacao']) == x for r in novos) for x in ("vigentes", "encerradas/caducidade")},
          "sem fim:", sum(r["fim_vigencia"] == NL for r in novos), "fim estimado:", sum(r["fim_vigencia_rotulo"].startswith("estimado") for r in novos))
    if "--seco" in sys.argv: print(json.dumps(novos[:2], ensure_ascii=False, indent=1)); return
    base["contratos"] += novos
    json.dump(base, open(SAIDA, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("gravado", SAIDA)

if __name__ == "__main__": main()
