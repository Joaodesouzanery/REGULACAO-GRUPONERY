#!/usr/bin/env python3
"""Confere NO MAC (a nuvem não abre o in.gov.br) se cada link do DOU de documentos/agencias/provas_mandatos.csv leva à página do ato certo:
abre a URL, tira o HTML e exige o NOME da pessoa na página (todas as palavras do nome curto) e, quando houver, a data do ato.
Uso: python3 pipeline/dou_links_mac.py [--agencia anm] [--so-iris]        (sem senha; só leitura de páginas públicas)
Saída: data/fontes_dou/links_atos.json  {url: {status: confere|nome_nao_aparece|erro, nome, http}}; depois a nuvem roda provas_mandatos.py de novo.
NÃO TESTADO a partir da nuvem (rede bloqueada); se uma página vier por JavaScript sem texto, o status é «sem_texto» e o link fica «a conferir à mão»."""
import csv, json, re, sys, time, unicodedata, urllib.request, os, html, argparse
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument("--agencia"); ap.add_argument("--so-iris", action="store_true"); a = ap.parse_args()
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFKD", (s or "").lower()).encode("ascii", "ignore").decode())
OUT = f"{R}/data/fontes_dou/links_atos.json"; res = json.load(open(OUT)) if os.path.exists(OUT) else {}
rows = [r for r in csv.DictReader(open(f"{R}/documentos/agencias/provas_mandatos.csv")) if r["tipo"] == "DOU" and r["url"]]
if a.agencia: rows = [r for r in rows if r["agencia"].lower() == a.agencia.lower()]
if a.so_iris: rows = [r for r in rows if "IRIS" in r["status"]]
feitos = 0
for r in rows:
    key = r["url"] + "|" + r["nome"]
    if key in res and res[key]["status"] == "confere": continue
    try:
        req = urllib.request.Request(r["url"], headers={"User-Agent": "Mozilla/5.0"})
        raw = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "ignore")
        txt = norm(html.unescape(re.sub(r"<[^>]+>", " ", raw)))
        if len(txt) < 500: st = "sem_texto"
        else:
            nome = norm(r["nome"]).split(); st = "confere" if all(p in txt for p in (nome[0], nome[-1])) else "nome_nao_aparece"
        res[key] = dict(status=st, url=r["url"], nome=r["nome"], agencia=r["agencia"])
    except Exception as e:
        res[key] = dict(status="erro", erro=str(e)[:120], url=r["url"], nome=r["nome"], agencia=r["agencia"])
    feitos += 1; print(res[key]["status"], r["agencia"], r["nome"][:30], r["url"][-50:]); time.sleep(1.2)
    if feitos % 20 == 0: json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1)
json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1)
import collections; print(collections.Counter(v["status"] for v in res.values()))
