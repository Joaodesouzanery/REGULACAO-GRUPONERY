#!/usr/bin/env python3
"""Quanto das análises tem informação útil? Por agência: itens, % com relator, % com voto por diretor (≥2),
% com justificativa, % com trecho literal, % procedimentais (informe/retirada/homologação sem debate), % com divergência ou vista.
Uso: python3 pipeline/valor_analises.py  → documentos/agencias/valor_analises.md"""
import glob, json, os, re, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC = re.compile(r"informe|extrapauta|retirad|homolog|referend|ata da|aprova[çc][ãa]o da ata|sem delibera|adiad|sobrestad", re.I)
linhas = ["# Valor das análises (o que cada item traz)", "", "| Agência | reuniões | itens | relator | votos ≥2 | justificativa | fala literal com minuto | procedimental | divergência ou vista |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
tot = collections.Counter()
for ag in ["antt"] + sorted(x for x in os.listdir(f"{R}/data") if os.path.isdir(f"{R}/data/{x}/analise")):
    fs = glob.glob(f"{R}/data/{ag}/analise/*.analise.json") or (glob.glob(f"{R}/data/analise/*.analise.json") if ag == "antt" else [])
    if not fs: continue
    c = collections.Counter(); c["reun"] = len(fs)
    for f in fs:
        try: d = json.load(open(f))
        except Exception: continue
        for i in d.get("itens", []):
            c["it"] += 1; vs = i.get("votos", []) or []
            c["rel"] += bool(i.get("relator")); c["vot"] += len(vs) >= 2
            c["jus"] += bool(i.get("justificativa") or i.get("argumentos") or any(len(str(v.get("justificativa", ""))) > 20 for v in vs))
            c["tre"] += bool(re.search(r"[«“\"][^»”\"]{15,}[»”\"]", json.dumps(vs, ensure_ascii=False).replace('\\"', '"')) and any(v.get("ts") for v in vs))
            c["pro"] += bool(PROC.search((i.get("assunto") or "") + " " + (i.get("resultado") or "")))
            c["div"] += bool(re.search(r"diverg|vencid|vista|maioria", json.dumps(i, ensure_ascii=False)[:4000], re.I))
    if not c["it"]: continue
    tot.update(c); p = lambda k: f"{100*c[k]/c['it']:.0f}%"
    linhas.append(f"| {ag.upper()} | {c['reun']} | {c['it']} | {p('rel')} | {p('vot')} | {p('jus')} | {p('tre')} | {p('pro')} | {p('div')} |")
p = lambda k: f"{100*tot[k]/tot['it']:.0f}%"
linhas.append(f"| **Total** | {tot['reun']} | {tot['it']} | {p('rel')} | {p('vot')} | {p('jus')} | {p('tre')} | {p('pro')} | {p('div')} |")
open(f"{R}/documentos/agencias/valor_analises.md", "w").write("\n".join(linhas) + "\n"); print("\n".join(linhas))
