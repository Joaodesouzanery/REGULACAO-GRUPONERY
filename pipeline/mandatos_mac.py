#!/usr/bin/env python3
"""UM comando no Mac para conferir no DOU todos os mandatos sem ato do DOU confirmado (13 agências).
Para cada pessoa de documentos/agencias/provas_mandatos.csv sem linha tipo=DOU confirmada, busca na consulta pública do DOU
(in.gov.br/consulta, sem senha) por «nome completo» + nomeação/recondução/exoneração/designação, e guarda os atos achados
(título, data, link oficial in.gov.br/web/dou/-/<slug>, trecho) em data/fontes_dou/mandatos_mac.json. Retomável.
Depois roda provas_mandatos.py e conferir_mandatos.py. Uso: python3 pipeline/mandatos_mac.py [--agencia ANM] [--max 400] [--teste]"""
import csv, json, os, sys, time, argparse, urllib.parse, urllib.request, subprocess, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument("--agencia"); ap.add_argument("--max", type=int, default=400); ap.add_argument("--teste", action="store_true"); a = ap.parse_args()
OUT = f"{R}/data/fontes_dou/mandatos_mac.json"; res = json.load(open(OUT)) if os.path.exists(OUT) else {}
rows = list(csv.DictReader(open(f"{R}/documentos/agencias/provas_mandatos.csv")))
ok = {(r["agencia"], r["nome"]) for r in rows if r["tipo"] == "DOU" and r["status"] in ("salvo na base", "texto do ZIP cita o nome")}
pessoas = sorted({(r["agencia"], r["nome"]) for r in rows} - ok)
if a.agencia: pessoas = [p for p in pessoas if p[0].lower() == a.agencia.lower()]
print(len(pessoas), "pessoas sem ato do DOU confirmado")
def busca(q):
    u = "https://www.in.gov.br/consulta/-/buscar/dou?" + urllib.parse.urlencode({"q": q, "s": "todos", "exactDate": "all", "sortType": "0"})
    if a.teste: return u, []
    raw = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read().decode("utf-8", "ignore")
    i = raw.find('"jsonArray"')
    return u, (json.JSONDecoder().raw_decode(raw[raw.find("[", i):])[0] if i >= 0 else None)
cont = collections.Counter(); feitos = 0
for ag, nome in pessoas:
    k = f"{ag}|{nome}"
    if k in res and res[k].get("status") in ("achou", "nada"): continue
    if feitos >= a.max: break
    try:
        u, arr = busca(f'"{nome}"')
        if a.teste: print(ag, nome, u); feitos += 1; continue
        if arr is None: res[k] = dict(status="sem_json", busca=u)
        else:
            atos = [dict(titulo=x.get("title", ""), data=x.get("pubDate", ""), secao=x.get("pubName", ""), url="https://www.in.gov.br/web/dou/-/" + x.get("urlTitle", ""),
                         trecho=x.get("content", "")[:400]) for x in arr
                    if any(w in (x.get("content", "") + x.get("title", "")).lower() for w in ("nomear", "reconduzir", "exonerar", "designar", "dispensar", "diretor"))]
            res[k] = dict(status="achou" if atos else "nada", busca=u, atos=atos[:12])
    except Exception as e:
        res[k] = dict(status="erro", erro=str(e)[:120])
    cont[res[k]["status"]] += 1; feitos += 1; print(res[k]["status"], ag, nome, len(res[k].get("atos", [])))
    if feitos % 20 == 0: json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1)
    time.sleep(1.5)
if not a.teste:
    json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1); print(dict(cont), "registros", len(res))
    for s in ("provas_mandatos.py", "conferir_mandatos.py"):
        subprocess.call([sys.executable, f"{R}/pipeline/{s}"])
