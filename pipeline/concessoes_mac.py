#!/usr/bin/env python3
"""Mac (só leitura pública, sem senha): baixa as páginas/listas oficiais de concessões e arrendamentos para data/concessoes/mac/,
com data e URL. A nuvem depois extrai as datas de fim e completa data/concessoes/contratos_f1.json.
Uso: python3 pipeline/concessoes_mac.py [--teste]   (--teste só lista as URLs)"""
import json, os, re, sys, time, datetime, urllib.request, urllib.parse
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = f"{R}/data/concessoes/mac"
URLS = {
 "antt_rodovias": "https://www.gov.br/antt/pt-br/assuntos/rodovias/concessionarias",
 "antt_ferrovias": "https://www.gov.br/antt/pt-br/assuntos/ferrovias/concessoes-ferroviarias",
 "antaq_arrendamentos": "https://www.gov.br/antaq/pt-br/assuntos/instalacoes-portuarias/portos/arrendamentos-portuarios",
 "antaq_tup": "https://www.gov.br/antaq/pt-br/assuntos/instalacoes-portuarias/instalacoes-privadas/instrumentos-de-autorizacao-registro",  # redireciona ao sistema aquarela.antaq.gov.br
 # obs.: o site da ANTAQ é renderizado em JS; o conteúdo vem em https://www.gov.br/antaq/++api++/pt-br/<caminho> (JSON)
}
PNCP = "https://pncp.gov.br/api/consulta/v1/contratos?" 
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
if "--teste" in sys.argv:
    for k, u in URLS.items(): print(k, u)
    sys.exit()
os.makedirs(D, exist_ok=True); hoje = datetime.date.today().isoformat(); idx = {}
for k, u in URLS.items():
    try:
        b = get(u); open(f"{D}/{k}.html", "wb").write(b); idx[k] = dict(url=u, data=hoje, status="ok", bytes=len(b))
        # segue links internos de cada concessionária (1 nível), máx. 60
        links = sorted(set(re.findall(r'href="(https://www\.gov\.br/(?:antt|antaq)/pt-br/assuntos/[^"#?]+)"', b.decode("utf-8", "ignore"))))
        for i, l in enumerate([x for x in links if x.rstrip("/") != u.rstrip("/") and x.startswith(u.rstrip("/"))][:60]):
            try:
                open(f"{D}/{k}__{re.sub(r'[^a-z0-9]+', '_', l.lower())[-80:]}.html", "wb").write(get(l)); time.sleep(1)
            except Exception as e: idx[f"{k}#{i}"] = dict(url=l, status="erro", erro=str(e)[:100])
    except Exception as e:
        idx[k] = dict(url=u, data=hoje, status="erro", erro=str(e)[:100])
    print(k, idx[k]["status"])
json.dump(idx, open(f"{D}/indice.json", "w"), ensure_ascii=False, indent=1); print("arquivos em", D)
