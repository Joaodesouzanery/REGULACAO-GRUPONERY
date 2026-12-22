#!/usr/bin/env python3
"""Separa, por agência, os itens sem decisão final desde 2023 e marca os que têm indício de falta de diretor
(no resumo ou no trecho falado do item). Uso: python3 pipeline/varrer_sem_decisao.py <ag> <pasta_saida>"""
import sys, os, re, json, sqlite3, random
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
ag, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
base = "data/" if ag == "antt" else f"data/{ag}/"
SEM = ("retir", "adia", "sobrest", "suspens", "vista", "não delib", "nao delib", "sem delib", "empat", "prejudic", "não conclu", "nao conclu", "sem decis")
KW = re.compile(r"qu[oó]rum|\bvaga\b|vac[aâ]ncia|quint[oa] (diretor|voto|integrante|membro)|empat|composi[cç][aã]o (completa|plena|d[oa] (colegiado|diretoria))|recomposi|colegiado (completo|incompleto)|diretoria (completa|incompleta)|minerva|tr[eê]s votos|voto de qualidade|apenas (tr[eê]s|dois|quatro) diretores|s[oó] (tr[eê]s|dois|quatro) diretores|falta de diretor|sem diretor", re.I)
def seg(ts):
    n = 0
    for p in str(ts or "0").split(":"):
        n = n * 60 + float(p or 0)
    return n
c = sqlite3.connect(base + "regulacao.db")
rows = c.execute("select i.id, r.id, r.video_id, r.data, r.numero, i.item, i.ts, i.processo, i.interessado, i.assunto, i.relator, i.resultado, i.resumo from itens i join reunioes r on r.id=i.reuniao_id where r.data>='2023' order by r.data, r.id").fetchall()
por_reu = {}
for x in rows:
    try: por_reu.setdefault(x[1], []).append(seg(x[6]))
    except ValueError: pass
TR, com, sem = {}, [], []
for x in rows:
    iid, rid, vid, data, num, item, ts, proc, inte, ass, rel, res, resumo = x
    if not any(t in (res or "").lower() for t in SEM): continue
    if vid not in TR:
        p = f"{base}transcricoes/{vid}.json"; TR[vid] = json.load(open(p)) if os.path.exists(p) else []
    try: ini = seg(ts)
    except ValueError: ini = 0
    fim = min([t for t in por_reu.get(rid, []) if t > ini + 30] + [ini + 3600])
    falas = [s for s in TR[vid] if ini - 30 <= s["t"] < fim]
    hits, ult = [], -999
    for k, s in enumerate(falas):
        janela = s["x"] + " " + (falas[k + 1]["x"] if k + 1 < len(falas) else "")
        if KW.search(janela) and s["t"] - ult > 60:
            ult = s["t"]; hits.append((int(s["t"]), " ".join(y["x"] for y in falas[max(0, k - 8):k + 14])))
    d = dict(id=iid, data=data, reuniao=num, item=item, video=vid, t=int(ini), processo=proc, interessado=inte, assunto=ass, relator=rel, resultado=res, resumo=resumo,
             trechos=[dict(t=t, texto=tx) for t, tx in hits[:4]])
    (com if hits or KW.search(f"{res} {resumo}") else sem).append(d)
json.dump(com, open(f"{out}/{ag}_com_indicio.json", "w"), ensure_ascii=False, indent=0)
json.dump(sem, open(f"{out}/{ag}_sem_indicio.json", "w"), ensure_ascii=False, indent=0)
random.seed(22)
json.dump(random.sample(sem, min(40, len(sem))), open(f"{out}/{ag}_amostra_sem_indicio.json", "w"), ensure_ascii=False, indent=0)
print(ag, "sem decisão:", len(com) + len(sem), "| com indício:", len(com), "| caracteres:", len(json.dumps(com, ensure_ascii=False)))
