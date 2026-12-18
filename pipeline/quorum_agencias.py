#!/usr/bin/env python3
"""Quórum, vacâncias e empates nas agências: o que a base de votos mostra (somente leitura).

Uso: python3 pipeline/quorum_agencias.py [--desde 2023-01-01] [--md documentos/agencias/quorum_medido.md]

Por agência com regulacao.db (ANPD e ARTESP não têm base de votos):
 - reuniões por nº de diretores PRESENTES (tabela presenca; inclui substitutos, que votam);
 - itens com divergência em reunião de nº par de presentes (risco de empate) e empates reais
   (votos a favor = contra, ≥ 2 de cada lado, fora de vista/retirada/adiamento);
 - itens em que a sessão diz «voto de qualidade/desempate/Minerva» (trecho literal + link no minuto);
 - taxa de itens que NÃO foram decididos na sessão (retirado, vista, adiado) com 4 presentes × 5 presentes.
«Presente» e «votou» vêm da leitura da legenda automática: contagens, não verdade absoluta.
"""
import argparse, collections, datetime, glob, os, re, sqlite3, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RAIZ)
ap = argparse.ArgumentParser(); ap.add_argument("--desde", default="2023-01-01"); ap.add_argument("--md", default="documentos/agencias/quorum_medido.md"); a = ap.parse_args()
PRO = {"relator", "acompanha", "revisor_acompanha"}; CON = {"diverge", "revisor_diverge", "vencido"}
VQ = re.compile(r"voto de qualidade|desempate|voto minerva|empate", re.I)
EMP = re.compile(r"empate|voto de qualidade|desempate|voto minerva", re.I)
DESEMP = re.compile(r"voto de qualidade|desempate|voto minerva|empate[^.;]{0,40}(desfeito|resolvido|decidido|superado)", re.I)
SEMDEL = re.compile(r"(sem decis|sobrest|aguarda|n[ãa]o conclu[ií]d|sem delibera|pendente|suspens|adiad|retorna|permanece o empate|n[ãa]o proclamad)", re.I)
NAO_DEC = re.compile(r"retirad|pedid[oa] de vista|\bvista\b|adiad|sobrestad|suspens", re.I)

def bancos():
    yield "antt", "data/regulacao.db"
    for db in sorted(glob.glob("data/*/regulacao.db")): yield db.split("/")[1], db

def seg(ts):
    try:
        p = [int(x) for x in str(ts).split(":")]
        return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]
    except Exception:
        return None

def link(vid, ts):
    s = seg(ts)
    return f"https://www.youtube.com/watch?v={vid}" + (f"&t={s}s" if s is not None else "") if vid else ""

def medir(ag, db):
    c = sqlite3.connect(db); c.row_factory = sqlite3.Row
    reun = {r["id"]: r for r in c.execute("select id, data, numero, video_id from reunioes where data>=?", (a.desde,))}
    pres = collections.Counter(); tem_pres = set()
    for r in c.execute("select reuniao_id, presente from presenca"):
        if r["reuniao_id"] in reun:
            tem_pres.add(r["reuniao_id"]); pres[r["reuniao_id"]] += 1 if r["presente"] else 0
    por_n = collections.Counter(pres[i] for i in tem_pres)
    itens = {r["id"]: dict(r) for r in c.execute("select id, reuniao_id, item, ts, processo, assunto, resultado, resumo from itens where reuniao_id in (%s)" % ",".join(map(str, reun)) )} if reun else {}
    voto = collections.defaultdict(lambda: [0, 0])
    trechos = collections.defaultdict(list)
    for r in c.execute("select item_id, categoria, trecho, justificativa from votos"):
        if r["item_id"] not in itens: continue
        if r["categoria"] in PRO: voto[r["item_id"]][0] += 1
        elif r["categoria"] in CON: voto[r["item_id"]][1] += 1
    byp = collections.defaultdict(list)
    for r in c.execute("select i.id, r.data, i.processo from itens i join reunioes r on r.id=i.reuniao_id where i.processo is not null and i.processo != ''"):
        d = re.sub(r"\D", "", r["processo"])[:15]
        if len(d) >= 10: byp[d].append(r["data"])
    out = dict(ag=ag, reunioes=len(reun), com_presenca=len(tem_pres), por_n=dict(sorted(por_n.items())), itens=len(itens),
               risco=0, vq=[], dec={4: [0, 0], 5: [0, 0]})
    for iid, it in itens.items():
        r = reun[it["reuniao_id"]]; n = pres.get(it["reuniao_id"]); p, k = voto[iid]
        texto = f"{it['resultado'] or ''} {it['resumo'] or ''}"
        nao = bool(NAO_DEC.search(it["resultado"] or ""))
        if n in (4, 5):
            out["dec"][n][0] += 1; out["dec"][n][1] += nao
        if n and n % 2 == 0 and p and k: out["risco"] += 1
        tx = f"{it['resultado'] or ''} {it['resumo'] or ''}"
        res = it['resultado'] or ''
        # resultado unânime sem menção a empate: o termo no resumo é contexto, não empate
        if EMP.search(tx) and not (re.search(r'unanim|sem diverg', res, re.I) and not EMP.search(res)):
            tipo = "sem deliberação por empate" if SEMDEL.search(tx) else ("desempatado (voto de qualidade/desempate)" if DESEMP.search(tx) and not re.search(r"sem uso do voto de qualidade|sem desempate por sorteio", tx, re.I) else "empate citado")
            out["vq"].append(dict(data=r["data"], reuniao=r["numero"], item=it["item"], assunto=(it["assunto"] or "")[:110], resultado=(it["resultado"] or "")[:140], tipo=tipo,
                                  trecho=re.sub(r"\s+", " ", tx)[:260], presentes=n, p=p, k=k, link=link(r["video_id"], it["ts"]), dias=None))
            if tipo == "sem deliberação por empate":
                pr = re.sub(r"\D", "", it["processo"] or "")[:15]
                prox = sorted(d for d in byp.get(pr, []) if d > r["data"]) if len(pr) >= 10 else []
                if prox: out["vq"][-1]["dias"] = (datetime.date.fromisoformat(prox[0]) - datetime.date.fromisoformat(r["data"])).days
    return out

R = [medir(ag, db) for ag, db in bancos()]
pct = lambda x, y: f"{100 * x / y:.0f}%" if y else "—"
md = [f"# Quórum medido na base de votos (desde {a.desde})", "",
      f"Gerado por `python3 pipeline/quorum_agencias.py` em {datetime.date.today():%d/%m/%Y}. Somente reuniões analisadas e transmitidas; ANPD e ARTESP não têm base de votos. «Presentes» inclui substitutos (que votam). Conta a legenda automática.", "",
      "## 1. Reuniões por número de diretores presentes", "", "| Agência | reuniões | 5 | 4 | 3 | 2 ou menos | com número par (4 ou 2) |", "|---|---:|---:|---:|---:|---:|---:|"]
for r in R:
    n = r["por_n"]; t = r["com_presenca"]
    par = sum(v for k, v in n.items() if k and k % 2 == 0)
    md.append(f"| {r['ag'].upper()} | {t} | {n.get(5, 0) + sum(v for k, v in n.items() if k > 5)} | {n.get(4, 0)} | {n.get(3, 0)} | {sum(v for k, v in n.items() if k <= 2)} | {par} ({pct(par, t)}) |")
md += ["", "## 2. Empates e voto de qualidade (a própria sessão diz que houve empate), por agência", "",
       "| Agência | itens no período | divergência em reunião de nº par de presentes | empates citados | desempatados (voto de qualidade) | sem deliberação por empate |", "|---|---:|---:|---:|---:|---:|"]
for r in R:
    cnt = collections.Counter(x["tipo"] for x in r["vq"])
    md.append(f"| {r['ag'].upper()} | {r['itens']} | {r['risco']} | {len(r['vq'])} | {cnt['desempatado (voto de qualidade/desempate)']} | {cnt['sem deliberação por empate']} |")
md += ["", "Por ano (empates citados): " + "; ".join(f"{r['ag'].upper()} " + ", ".join(f"{y}: {n}" for y, n in sorted(collections.Counter(x['data'][:4] for x in r['vq']).items())) for r in R if r["vq"]), ""]
md += ["", "## 3. Itens que não foram decididos na sessão (retirado, vista ou adiado): 4 presentes × 5 presentes", "",
       "| Agência | itens com 5 presentes | % não decididos | itens com 4 presentes | % não decididos |", "|---|---:|---:|---:|---:|"]
for r in R:
    d5, d4 = r["dec"][5], r["dec"][4]
    md.append(f"| {r['ag'].upper()} | {d5[0]} | {pct(d5[1], d5[0])} | {d4[0]} | {pct(d4[1], d4[0])} |")
md += ["", "### Itens sem deliberação por empate: quando voltaram à pauta", "", "| Agência | itens sem deliberação por empate | com nova aparição rastreada pelo nº do processo | dias até a nova aparição (mediana · máx.) |", "|---|---:|---:|---|"]
for r in R:
    sd = [x for x in r["vq"] if x["tipo"] == "sem deliberação por empate"]
    if not sd: continue
    ds = sorted(x["dias"] for x in sd if x["dias"] is not None)
    md.append(f"| {r['ag'].upper()} | {len(sd)} | {len(ds)} | " + (f"{ds[len(ds)//2]} · {ds[-1]} (valores: {', '.join(map(str, ds))})" if ds else "—") + " |")
md += ["", "A nova aparição só é achada quando o número do processo foi lido na legenda; «não rastreada» não quer dizer que o processo continuou parado. É um piso, não o total.", "", "Leitura: porcentagens com n pequeno (< 30 itens) não permitem comparar; vista e retirada têm várias causas (não só a composição do colegiado).", "", "## 4. Empates citados na sessão (mais recentes de cada agência; resultado/resumo, com link no minuto)", ""]
for r in R:
    for x in sorted(r["vq"], key=lambda z: z["data"], reverse=True)[:5]:
        md.append(f"- **{r['ag'].upper()}** {x['data']}, reunião {x['reuniao']}, item {x['item']} ({x['presentes']} presentes) · {x['tipo']}: {x['assunto']} → «{x['trecho']}»" + (f" [vídeo]({x['link']})" if x["link"] else ""))
os.makedirs(os.path.dirname(a.md), exist_ok=True)
open(a.md, "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md[:50]))
