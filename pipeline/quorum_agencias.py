#!/usr/bin/env python3
"""Quórum, vacâncias e empates nas agências: o que a base de votos mostra (somente leitura).

Uso: python3 pipeline/quorum_agencias.py [--desde 2023-01-01] [--md documentos/agencias/quorum_medido.md]

Por agência com regulacao.db (ANPD e ARTESP não têm base de votos):
 - SESSÕES por nº de diretores PRESENTES (tabela presenca, que inclui substitutos). Vídeos da mesma sessão
   (ANEEL publica Parte 1, Parte 2 e a gravação integral) entram uma vez, com o maior nº de presentes;
 - CASOS de empate (não registros): a sessão diz «empate/desempate/voto de qualidade» no resultado ou no resumo;
   o mesmo processo lido em dois vídeos ou em duas reuniões é um caso só; rótulos conferidos na auditoria de 20/12/2026;
 - taxa de itens NÃO decididos na sessão (retirado, vista pedida, adiado, sobrestado, votação suspensa), critério estrito;
 - dias até a nova aparição do processo nos casos «sem deliberação» (piso: só quando o nº do processo foi lido).
«Presente» e «votou» vêm da leitura da legenda automática: contagens, não verdade absoluta.
Auditoria: documentos/agencias/auditoria_quorum.md.
"""
import argparse, collections, datetime, glob, os, re, sqlite3, statistics
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RAIZ)
ap = argparse.ArgumentParser(); ap.add_argument("--desde", default="2023-01-01"); ap.add_argument("--md", default="documentos/agencias/quorum_medido.md"); a = ap.parse_args()

EMP = re.compile(r"empat\w*|desempat\w*|voto de qualidade|voto minerva", re.I)
SEMDEL = re.compile(r"(sem decis|sobrest|aguarda|n[ãa]o conclu[ií]d|sem delibera|pendente|suspens|adiad|retorna|permanece\w* empatad|n[ãa]o proclamad)", re.I)
VQ_TXT = re.compile(r"voto de qualidade", re.I)
VQ_NEG = re.compile(r"sem (uso do )?voto de qualidade|sem desempate por sorteio", re.I)
EVITADO = re.compile(r"para evitar (o )?empate", re.I)
# estrito: tira «voto-vista» já consumado e «suspensão» de sanção; conta só o que deixou o item sem decisão na sessão
NAO_DEC = re.compile(r"retirad|pedid[oa] de vista|vista (pedida|concedida)|pediu vista|adiad|sobrestad|(vota[çc][ãa]o|julgamento|delibera[çc][ãa]o|decis[ãa]o|processo|item)\s+(foi\s+|ficou\s+)?(suspens|sobrest|adiad)", re.I)
# agências cuja LEI/DECRETO prevê voto de qualidade (docs/leis/quorum_agencias.md)
VQ_NORMA = {"antt", "antaq", "anm", "anac", "ana"}
# conferidos na auditoria de 20/12/2026 (ag, data, item): não são empate novo
NAO_EMPATE = {("aneel", "2024-07-09", "10"): "3 presentes, relator vencido por 2×1 sem 3 votos convergentes",
              ("aneel", "2024-10-29", "bloco"): "bloco-espelho (itens 6 e 17 já contados)",
              ("aneel", "2024-10-30", "bloco"): "bloco-espelho (itens 6 e 17 já contados)",
              ("aneel", "2024-11-19", "bloco"): "bloco de 8 itens; placar 1×2, não 2×2",
              ("aneel", "2024-10-01", "R-2RPE-1"): "ratificação de votos da 2ª RPE (27/09)", ("aneel", "2024-10-01", "R-2RPE-2"): "ratificação de votos da 2ª RPE (27/09)",
              ("aneel", "2024-10-02", "RPE2-item1"): "ratificação de votos da 2ª RPE (27/09)", ("aneel", "2024-10-02", "RPE2-item2"): "ratificação de votos da 2ª RPE (27/09)",
              ("aneel", "2025-09-16", "9"): "conclusão de julgamento já empatado em sessão anterior (resolve caso antigo, não é caso novo)"}
# mesmo caso, nº de processo lido de forma diferente na legenda
MESMO_CASO = {("aneel", "2026-06-30", "8"): "sao-francisco", ("aneel", "2026-07-28", "9"): "sao-francisco", ("aneel", "2026-08-11", "16"): "sao-francisco",
              ("aneel", "2023-07-11", "5"): "pch-2005-88", ("aneel", "2023-10-17", "12"): "pch-2005-88",
              ("aneel", "2025-02-12", "12"): "abradee-cautelar", ("aneel", "2025-02-18", "7"): "abradee-cautelar",
              ("aneel", "2024-09-03", "3.2"): "pch-cazuza", ("aneel", "2024-09-04", "3"): "pch-cazuza",
              ("anvisa", "2023-07-19", "2.5.5"): "portaria-488", ("anvisa", "2023-08-02", "2.5.2"): "portaria-488"}
TIPO_FIXO = {("aneel", "2026-06-30", "6"): "empate evitado (o relator mudou o voto e houve maioria)",
             ("aneel", "2026-08-11", "16"): "desfeito pelo voto do último votante (diretora Agnes da Costa ao retornar)",
             ("aneel", "2026-11-17", "11"): "desfeito pelo voto do último votante (Diretor-Geral; sem 3 votos convergentes antes)",
             ("aneel", "2023-10-17", "12"): "desfeito pelo voto do último votante (Diretor-Geral)",
             ("anm", "2026-03-25", "2.7.2"): "desfeito pelo voto ordinário do último votante (Fábio Borges; não é voto de qualidade)"}


def bancos():
    yield "antt", "data/regulacao.db"
    for db in sorted(glob.glob("data/*/regulacao.db")): yield db.split("/")[1], db


def seg(ts):
    try:
        p = [int(x) for x in str(ts).split(":")]
        return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]
    except Exception:
        return None


def link(vid, s):
    return f"https://www.youtube.com/watch?v={vid}" + (f"&t={int(s)}s" if s is not None else "") if vid else ""


def chave_sessao(r):
    """Vídeos da mesma sessão: nº da reunião (sem «parte N») + tipo + ano; senão data+título."""
    n = re.sub(r"\(.*?\)|parte\s*\d+", "", r["numero"] or "", flags=re.I).strip()
    m = re.match(r"\s*(\d+)\D", n)
    if m and re.search(r"RPO|RPE|Ordin|Extra|Reuni", n, re.I):
        return (r["data"][:4], m.group(1), "E" if re.search(r"xtra|RPE", n) else "O")
    return (r["data"][:4], n or r["data"])


def tipo_de(ag, tx):
    if SEMDEL.search(tx) and re.search(r"sem delibera|sem decis|sobrest|n[ãa]o proclamad|aguarda|pendente|retorna|n[ãa]o conclu|permanece\w* empatad", tx, re.I): return "sem deliberação por empate"
    if VQ_TXT.search(tx) and not VQ_NEG.search(tx):
        return "desfeito por voto de qualidade (previsto em norma)" if ag in VQ_NORMA else "desfeito pelo desempate do último votante (sem voto de qualidade em norma localizada)"
    if re.search(r"desempat\w*", tx, re.I) and not VQ_NEG.search(tx): return "desfeito pelo desempate do último votante" + (" (voto de qualidade em norma)" if ag in VQ_NORMA else "")
    if EVITADO.search(tx): return "empate evitado (o relator mudou o voto e houve maioria)"
    return "empate citado"


def medir(ag, db):
    c = sqlite3.connect(db); c.row_factory = sqlite3.Row
    reun = {r["id"]: r for r in c.execute("select id, data, numero, video_id from reunioes where data>=? and data glob '[0-9][0-9][0-9][0-9]-*'", (a.desde,))}
    pres = collections.Counter(); tem_pres = set()
    for r in c.execute("select reuniao_id, presente from presenca"):
        if r["reuniao_id"] in reun:
            tem_pres.add(r["reuniao_id"]); pres[r["reuniao_id"]] += 1 if r["presente"] else 0
    sess = {}
    for i in tem_pres:
        k = chave_sessao(reun[i]); sess[k] = max(sess.get(k, 0), pres[i])
    por_n = collections.Counter(pres[i] for i in tem_pres); por_n_sess = collections.Counter(sess.values())
    itens = {r["id"]: dict(r) for r in c.execute("select id, reuniao_id, item, ts, processo, assunto, resultado, resumo from itens where reuniao_id in (%s)" % ",".join(map(str, reun)))} if reun else {}
    maxt = collections.defaultdict(lambda: None); desemp_votos = set()
    for r in c.execute("select item_id, voto, justificativa, trecho_t from votos"):
        if r["item_id"] not in itens: continue
        if r["trecho_t"] and (maxt[r["item_id"]] is None or r["trecho_t"] > maxt[r["item_id"]]): maxt[r["item_id"]] = r["trecho_t"]
        if re.search(r"desempat\w*", f"{r['voto'] or ''} {r['justificativa'] or ''}", re.I): desemp_votos.add(r["item_id"])
    byp = collections.defaultdict(set)
    for r in c.execute("select r.data, i.processo from itens i join reunioes r on r.id=i.reuniao_id where i.processo is not null and i.processo != ''"):
        d = re.sub(r"\D", "", r["processo"])[:15]
        if len(d) >= 12: byp[d].add(r["data"])
    out = dict(ag=ag, videos=len(tem_pres), sessoes=len(sess), por_n=dict(sorted(por_n.items())), por_n_sess=dict(sorted(por_n_sess.items())), itens=len(itens), reg=0, casos=[], dec={4: [0, 0], 5: [0, 0]})
    regs = []
    for iid, it in itens.items():
        r = reun[it["reuniao_id"]]; n = pres.get(it["reuniao_id"]); res = it["resultado"] or ""
        if n in (4, 5):
            out["dec"][n][0] += 1; out["dec"][n][1] += bool(NAO_DEC.search(re.sub(r"voto[- ]vista", "", res, flags=re.I)))
        k3 = (ag, r["data"], str(it["item"]))
        tx = f"{res} {it['resumo'] or ''}"
        if k3 in NAO_EMPATE: continue
        if re.search(r"unanim|sem diverg", res, re.I) and not EMP.search(res) and iid not in desemp_votos: continue
        if not (EMP.search(tx) or iid in desemp_votos): continue
        if ag == "aneel" and not EMP.search(res) and k3 not in TIPO_FIXO and k3 not in MESMO_CASO: continue  # ANEEL: os resumos citam empates antigos; vale o resultado
        tipo = TIPO_FIXO.get(k3) or (tipo_de(ag, tx) if EMP.search(tx) else "desfeito pelo desempate do último votante" + (" (voto de qualidade em norma)" if ag in VQ_NORMA else ""))
        pr = re.sub(r"\D", "", it["processo"] or "")[:15]
        sem_pr = (r["data"],) if ag == "anatel" else (r["data"], str(it["item"]))
        chave = MESMO_CASO.get(k3) or (sem_pr if ag == "anatel" else (pr if len(pr) >= 12 else sem_pr))  # ANATEL: 1 desempate por sessão (3 linhas «pedido de vista» = 1 decisão)
        t = maxt[iid] if maxt[iid] else seg(it["ts"])
        regs.append(dict(chave=chave, data=r["data"], reuniao=r["numero"], item=it["item"], assunto=(it["assunto"] or "")[:110], resultado=res[:140], tipo=tipo,
                         trecho=re.sub(r"\s+", " ", tx)[:240], presentes=n, link=link(r["video_id"], t), pr=pr))
    out["reg"] = len(regs)
    casos = {}
    for g in sorted(regs, key=lambda x: x["data"]): casos.setdefault(g["chave"], []).append(g)
    for ch, v in casos.items():
        p = dict(v[0]); p["registros"] = len(v); p["dias"] = None
        d0 = datetime.date.fromisoformat(p["data"])
        if p["tipo"] == "sem deliberação por empate":
            outras = set(d for d in byp.get(p["pr"], []) if len(p["pr"]) >= 12) | {x["data"] for x in v}
            prox = sorted(d for d in outras if datetime.date.fromisoformat(d) > d0 + datetime.timedelta(days=1))
            if prox: p["dias"] = (datetime.date.fromisoformat(prox[0]) - d0).days
        out["casos"].append(p)
    return out


R = [medir(ag, db) for ag, db in bancos()]
pct = lambda x, y: f"{100 * x / y:.0f}%" if y else "—"
md = [f"# Quórum medido na base de votos (desde {a.desde})", "",
      f"Gerado por `python3 pipeline/quorum_agencias.py` em {datetime.date.today():%d/%m/%Y} e conferido pela auditoria de 20/12/2026 (`documentos/agencias/auditoria_quorum.md`). Só reuniões analisadas e transmitidas; ANPD e ARTESP não têm base de votos. «Presentes» inclui substitutos (que votam, leitura da Lei 9.986 art. 10: não há regra expressa). Legenda automática: placar e nomes podem errar.", "",
      "## 1. Sessões por número de diretores presentes", "",
      "A unidade é a **sessão**: vídeos da mesma sessão (Parte 1, Parte 2 e gravação integral, comuns na ANEEL) entram uma vez, com o maior número de presentes. A ANS tem uma sessão com 6 presentes, contada em «5 ou mais».", "",
      "| Agência | vídeos | sessões | 5 ou mais | 4 | 3 | 2 ou menos | com número par (4 ou 2) |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
for r in R:
    n = r["por_n_sess"]; t = r["sessoes"]
    par = sum(v for k, v in n.items() if k and k % 2 == 0)
    md.append(f"| {r['ag'].upper()} | {r['videos']} | {t} | {sum(v for k, v in n.items() if k >= 5)} | {n.get(4, 0)} | {n.get(3, 0)} | {sum(v for k, v in n.items() if k <= 2)} | {par} ({pct(par, t)}) |")
md += ["", "## 2. Empates: casos distintos (não registros)", "",
       "Um **caso** é um processo (ou item) que a sessão descreve como empate, desempate ou voto de qualidade; o mesmo processo lido em dois vídeos ou em duas reuniões conta uma vez. **Voto de qualidade** só nas agências em que a norma o prevê (ANTT, ANTAQ, ANM, ANAC, ANA); nas demais, o empate se desfaz pelo voto do último votante (na ANATEL, o presidente), sem norma de voto de qualidade localizada.", "",
       "| Agência | registros que citam empate | casos distintos | sem deliberação | desfeito por voto de qualidade (norma) | desfeito pelo último votante / desempate | evitado ou só citado |", "|---|---:|---:|---:|---:|---:|---:|"]
for r in R:
    c = r["casos"]
    sd = sum(x["tipo"] == "sem deliberação por empate" for x in c); vq = sum(x["tipo"].startswith("desfeito por voto de qualidade") for x in c)
    ud = sum(x["tipo"].startswith("desfeito pel") for x in c); ot = len(c) - sd - vq - ud
    md.append(f"| {r['ag'].upper()} | {r['reg']} | {len(c)} | {sd} | {vq} | {ud} | {ot} |")
md += ["", "Por ano (casos): " + "; ".join(f"{r['ag'].upper()} " + ", ".join(f"{y}: {n}" for y, n in sorted(collections.Counter(x['data'][:4] for x in r['casos']).items())) for r in R if r["casos"]), "",
       "Limite: a detecção depende de o resultado, o resumo ou a justificativa dizerem «empate», «empatado», «desempate» ou «voto de qualidade»; empates descritos de outro jeito não entram, e a contagem de casos é por nº de processo lido da legenda (erro de leitura pode separar um caso em dois)."]
md += ["", "## 3. Itens que não foram decididos na sessão: 4 presentes × 5 presentes", "",
       "Critério estrito: retirado de pauta, vista pedida ou concedida, adiado, sobrestado e votação suspensa. «Voto-vista» já consumado e suspensão de sanção ou efeito suspensivo **não** contam (o critério anterior contava e inflava, sobretudo na ANAC).", "",
       "| Agência | itens com 5 presentes | % não decididos | itens com 4 presentes | % não decididos |", "|---|---:|---:|---:|---:|"]
for r in R:
    d5, d4 = r["dec"][5], r["dec"][4]
    md.append(f"| {r['ag'].upper()} | {d5[0]} | {pct(d5[1], d5[0])} | {d4[0]} | {pct(d4[1], d4[0])} |")
md += ["", "Leitura: n pequeno (< 30 itens) não permite comparar; vista e retirada têm várias causas, não só a composição do colegiado.", "",
       "### Casos «sem deliberação por empate»: quando o processo voltou", "", "| Agência | casos sem deliberação | com nova aparição rastreada | dias até voltar (mediana · máx.) |", "|---|---:|---:|---|"]
for r in R:
    sd = [x for x in r["casos"] if x["tipo"] == "sem deliberação por empate"]
    if not sd: continue
    ds = sorted(x["dias"] for x in sd if x["dias"] is not None)
    md.append(f"| {r['ag'].upper()} | {len(sd)} | {len(ds)} | " + (f"{statistics.median(ds):g} · {ds[-1]} (valores: {', '.join(map(str, ds))})" if ds else "—") + " |")
md += ["", "A nova aparição só é achada quando o número do processo foi lido na legenda, e a data de volta pode ser a da próxima sessão em que o item reaparece (não prova decisão). É um piso, não o total; «não rastreada» não quer dizer que o processo continuou parado.", "",
       "## 4. Casos de empate (os 5 mais recentes de cada agência; o link abre no minuto do último voto registrado do item)", ""]
for r in R:
    for x in sorted(r["casos"], key=lambda z: z["data"], reverse=True)[:5]:
        md.append(f"- **{r['ag'].upper()}** {x['data']}, reunião {x['reuniao']}, item {x['item']} ({x['presentes']} presentes na lista) · {x['tipo']}: {x['assunto']} → «{x['trecho']}»" + (f" [vídeo]({x['link']})" if x["link"] else ""))
md += ["", "## 5. Itens que a auditoria tirou da contagem", ""] + [f"- {k[0].upper()} {k[1]}, item {k[2]}: {v}" for k, v in NAO_EMPATE.items()]
os.makedirs(os.path.dirname(a.md), exist_ok=True)
open(a.md, "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md[:60]))
