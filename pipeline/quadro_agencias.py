"""QUADRO COMPARATIVO das 12 agências: coleta, texto, análise, o que falta, última coleta, mandatos e calendário. Skill quadro-agencias.
Grava documentos/agencias/quadro_agencias.md e .csv (versionados). Somente leitura dos dados.
Uso: python3 pipeline/quadro_agencias.py
Colunas: Diretoria = vídeos de reunião de diretoria (2018+) | com texto | analisadas | FALTA analisar (texto sem análise) | sem texto (legenda indisponível: Whisper no Mac);
Eventos = audiências/workshops/participativas (idem). Alerta de coleta: sem vídeo novo há 14+ dias ou vídeos crescendo sem texto."""
import os, json, glob, csv, datetime, collections, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(RAIZ)
HOJE = datetime.date.today(); DESDE = "2018-01-01"
AGS = ["antt", "aneel", "antaq", "anm", "anp", "ana", "anac", "anatel", "anvisa", "ans", "anpd", "artesp"]
def pasta(ag): return "data" if ag == "antt" else f"data/{ag}"
def lerj(p, d=None):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d
tempos = collections.defaultdict(list)
if os.path.exists("data/tempos_coleta.jsonl"):
    for l in open("data/tempos_coleta.jsonl"):
        try: x = json.loads(l); tempos[x["agencia"]].append(x)
        except Exception: pass
linhas = []
for ag in AGS:
    d = pasta(ag); vp = f"{d}/videos.jsonl"
    r = {"agencia": ag.upper()}
    if not os.path.exists(vp): r["situacao"] = "sem coleta ainda"; linhas.append(r); continue
    V = [json.loads(l) for l in open(vp) if l.strip()]
    V = [v for v in V if not v.get("duplicata_de") and v.get("tipo") != "outro" and (not v.get("data") or v["data"] >= {"aneel": "2019-01-01"}.get(ag, DESDE))]
    tx = lambda v: os.path.exists(f"{d}/transcricoes/{v['id']}.json")
    an = lambda v: os.path.exists(f"{d}/analise/{v['id']}.analise.json") or os.path.exists(f"{d}/analise_eventos/{v['id']}.evento.json")
    sl = {json.loads(l)["id"] for l in open(f"{d}/sem_legenda.jsonl") if l.strip()} if os.path.exists(f"{d}/sem_legenda.jsonl") else set()
    for k, grupo in (("dir", [v for v in V if v["tipo"] == "diretoria"]), ("ev", [v for v in V if v["tipo"] != "diretoria"])):
        r[k + "_n"] = len(grupo); r[k + "_texto"] = sum(map(tx, grupo)); r[k + "_analisadas"] = sum(map(an, grupo))
        r[k + "_falta"] = sum(1 for v in grupo if tx(v) and not an(v)); r[k + "_sem_texto"] = sum(1 for v in grupo if not tx(v))
        r[k + "_sem_legenda"] = sum(1 for v in grupo if not tx(v) and v["id"] in sl)
    datas = [v["data"] for v in V if v.get("data") and v["data"] <= HOJE.isoformat()]; r["ultimo_video"] = max(datas) if datas else ""
    ult = max((x["data"][:10] for x in tempos.get(ag, [])), default=""); r["ultima_coleta"] = ult
    anos = collections.defaultdict(lambda: [0, 0])
    for v in V:
        if v["tipo"] == "diretoria" and v.get("data"): anos[v["data"][:4]][0] += 1; anos[v["data"][:4]][1] += an(v)
    r["anos_sem_analise"] = ",".join(a for a in sorted(anos) if anos[a][0] and anos[a][1] == 0) or "—"
    cal = lerj(f"{d}/calendario.json", []) or []; prox = sorted(c["data"] for c in cal if c.get("data", "") >= HOJE.isoformat())
    r["proxima_reuniao"] = prox[0] if prox else "não localizada"
    alertas = []
    if r["ultimo_video"] and (HOJE - datetime.date.fromisoformat(r["ultimo_video"])).days > 45: alertas.append(f"sem vídeo novo desde {r['ultimo_video']}")
    if ult and (HOJE - datetime.date.fromisoformat(ult)).days > 14: alertas.append(f"coleta de {ult} (>14 dias)")
    if not ult: alertas.append("sem registro de coleta em tempos_coleta")
    r["alertas"] = "; ".join(alertas) or "ok"
    mand = lerj(f"{d}/mandatos.json" if ag != "antt" else "data/mandatos.json", [])
    r["mandatos"] = len(mand); r["mandatos_sem_dou"] = sum(1 for m in mand if not m.get("dou_conferido"))
    linhas.append(r)
cols = ["agencia", "dir_n", "dir_texto", "dir_analisadas", "dir_falta", "dir_sem_texto", "dir_sem_legenda", "ev_n", "ev_texto", "ev_analisadas", "ev_falta", "ev_sem_texto", "ultimo_video", "ultima_coleta", "proxima_reuniao", "anos_sem_analise", "mandatos", "mandatos_sem_dou", "alertas"]
with open("documentos/agencias/quadro_agencias.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, cols, extrasaction="ignore"); w.writeheader(); [w.writerow(r) for r in linhas]
T = lambda r, k: r.get(k, "—")
md = [f"# Quadro comparativo das agências (gerado em {HOJE:%d/%m/%Y})", "", "Gerado por `python3 pipeline/quadro_agencias.py` (skill **quadro-agencias**). Recorte: vídeos de 2018 em diante, sem duplicatas.", "",
      "**Diretoria** = reuniões de diretoria. **Falta analisar** = tem texto e não tem análise. **Sem texto** = legenda indisponível (Whisper no Mac) ou ainda não baixada.", "",
      "| Agência | Diretoria | com texto | analisadas | **falta analisar** | sem texto | Eventos | com texto | analisados | **falta analisar** | Último vídeo | Última coleta | Próxima reunião | Anos sem análise | Mandatos sem DOU | Alertas |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|---:|---|"]
for r in linhas:
    md.append(f"| {r['agencia']} | " + " | ".join(str(T(r, k)) for k in ["dir_n", "dir_texto", "dir_analisadas", "dir_falta", "dir_sem_texto", "ev_n", "ev_texto", "ev_analisadas", "ev_falta", "ultimo_video", "ultima_coleta", "proxima_reuniao", "anos_sem_analise"]) + f" | {T(r,'mandatos_sem_dou')}/{T(r,'mandatos')} | {r.get('alertas', r.get('situacao','—'))} |")
S = lambda k: sum(r.get(k, 0) for r in linhas)
md += ["", f"**Totais:** diretoria {S('dir_n')} vídeos, {S('dir_texto')} com texto, {S('dir_analisadas')} analisadas, **{S('dir_falta')} faltam analisar**, {S('dir_sem_texto')} sem texto; eventos {S('ev_n')}, {S('ev_analisados') or S('ev_analisadas')} analisados, **{S('ev_falta')} faltam analisar**.", "",
       "## Fila de análise (prioridade comercial e custo)", "", "| Ordem | Agência | Reuniões de diretoria a analisar | Eventos a analisar |", "|---:|---|---:|---:|"]
prio = ["aneel", "anp", "antaq", "antt", "anm", "anac", "ana", "anatel", "ans", "anvisa", "anpd", "artesp"]
for i, ag in enumerate(sorted([r for r in linhas if r.get("dir_falta") or r.get("ev_falta")], key=lambda r: prio.index(r["agencia"].lower())), 1):
    md.append(f"| {i} | {ag['agencia']} | {ag['dir_falta']} | {ag['ev_falta']} |")
open("documentos/agencias/quadro_agencias.md", "w", encoding="utf-8").write("\n".join(md) + "\n"); print("\n".join(md))
