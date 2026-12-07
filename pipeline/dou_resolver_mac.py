#!/usr/bin/env python3
"""Resolve NO MAC o link CERTO (in.gov.br/web/dou/-/<slug>) de cada ato do DOU salvo em data/fontes_dou/<ag>/*.txt.
Por quê: os links «pesquisa.in.gov.br/imprensa/jsp/visualiza…» (visualizador antigo, só http) hoje dão «Não foi possível encontrar a página» (404).
Como: abre a busca oficial do DOU (in.gov.br/consulta) pelo título + dia do ato; a página traz um JSON («jsonArray») com o campo urlTitle
(= slug da matéria) e classPK (= idMateria do ZIP). Casa por idMateria (ou título+data) e grava data/fontes_dou/links_resolvidos.json {idMateria: url}.
Uso (só Terminal do Mac, sem senha): python3 pipeline/dou_resolver_mac.py [--agencia anm] [--max 300]
Depois, na nuvem: python3 pipeline/provas_mandatos.py  (prefere o link resolvido ao visualizador antigo).
NÃO TESTADO da nuvem (rede bloqueada). Se a página mudar de formato, o status fica «sem_json» e o link antigo permanece."""
import glob, json, os, re, sys, time, urllib.parse, urllib.request, argparse, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument("--agencia"); ap.add_argument("--max", type=int, default=400); a = ap.parse_args()
OUT = f"{R}/data/fontes_dou/links_resolvidos.json"; res = json.load(open(OUT)) if os.path.exists(OUT) else {}
import csv
USADOS = {r["url"] for r in csv.DictReader(open(f"{R}/documentos/agencias/provas_mandatos.csv")) if "pesquisa.in.gov" in r["url"]}  # só os atos que as provas citam
fs = sorted(glob.glob(f"{R}/data/fontes_dou/{a.agencia or '*'}/*.txt")); feitos = 0; cont = collections.Counter()
for f in fs:
    t = open(f, encoding="utf-8", errors="ignore").read()
    if not any(u in t for u in USADOS): continue
    h = re.search(r"DOU (\d{4})-(\d\d)-(\d\d) \| (\w+) \| pág\. \d+ \|.*idMateria (\d+)", t.split("\n", 1)[0])
    if not h: continue
    ano, mes, dia, sec, idm = h.groups()
    if idm in res and res[idm].get("url"): continue
    if feitos >= a.max: break
    corpo = t.split("\n\n", 1)[1] if "\n\n" in t else t
    m = re.match(r"\s*(.{8,140}?\b20\d\d)\b", corpo); titulo = (m.group(1) if m else corpo[:80]).strip()
    d = f"{dia}-{mes}-{ano}"
    q = urllib.parse.urlencode({"q": f'"{titulo}"', "s": "todos", "exactDate": "personalizado", "sortType": "0", "publishFrom": d, "publishTo": d})
    busca = "https://www.in.gov.br/consulta/-/buscar/dou?" + q
    try:
        raw = urllib.request.urlopen(urllib.request.Request(busca, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read().decode("utf-8", "ignore")
        i = raw.find('"jsonArray"'); arr = []
        if i >= 0: arr = json.JSONDecoder().raw_decode(raw[raw.find("[", i):])[0]
        achou = next((x for x in arr if str(x.get("classPK")) == idm), None) or next((x for x in arr if x.get("pubDate", "")[:10] == f"{dia}/{mes}/{ano}" and titulo[:30].lower() in x.get("title", "").lower()), None)
        if achou and achou.get("urlTitle"):
            res[idm] = dict(url="https://www.in.gov.br/web/dou/-/" + achou["urlTitle"], titulo=titulo, data=f"{ano}-{mes}-{dia}", status="resolvido")
        else:
            res[idm] = dict(url="", busca=busca, titulo=titulo, data=f"{ano}-{mes}-{dia}", status="sem_json" if i < 0 else "nao_achou")
    except Exception as e:
        res[idm] = dict(url="", busca=busca, titulo=titulo, data=f"{ano}-{mes}-{dia}", status="erro", erro=str(e)[:100])
    cont[res[idm]["status"]] += 1; feitos += 1; print(res[idm]["status"], dia + "/" + mes, titulo[:60]); time.sleep(1.5)
    if feitos % 25 == 0: json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1)
json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1); print(dict(cont), "total", len(res))
