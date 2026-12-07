"""Estatísticas de vacância de cadeira titular a partir de data/vacancias.json. Uso: python3 pipeline/vacancias.py [agencia]
Gera agencias/<agencia>/mandatos/{README.md,vacancias.csv}."""
import json, sys, os, csv, datetime, statistics
ag = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("AGENCIA", "antt")
hoje = datetime.date.today()
d = lambda s: datetime.date.fromisoformat(s)
BASE = "data" if (ag == "antt" or os.environ.get("AGENCIA") == ag) else f"data/{ag}"  # ANTT (piloto) fica em data/; demais agências em data/<sigla>/
V = json.load(open(f"{BASE}/vacancias.json"))
for v in V:
    v["dias"] = ((d(v["fim"]) if v["fim"] else hoje) - d(v["inicio"])).days + 1; v["aberta"] = v["fim"] is None
os.makedirs(f"agencias/{ag}/mandatos", exist_ok=True)
with open(f"agencias/{ag}/mandatos/vacancias.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["id", "cadeira", "inicio", "fim", "dias", "aberta", "preenchida_por", "interinos", "confianca", "fonte"])
    for v in V: w.writerow([v["id"], v["cadeira"], v["inicio"], v["fim"] or "", v["dias"], v["aberta"], v["preenchida_por"], v["interinos"], v["confianca"], v["fonte"]])
def est(vs):
    ds = [v["dias"] for v in vs]
    return f"{len(ds)} vacâncias · média {statistics.mean(ds):.0f} dias · mediana {statistics.median(ds):.0f} · máx {max(ds)}" if ds else "—"
rec = [v for v in V if v["inicio"] >= "2023-01-01"]; fech = [v for v in V if not v["aberta"]]
# dias-cadeira vagos / dias-cadeira possíveis (5 cadeiras) em 2023-01-01..hoje
ini = datetime.date(2023, 1, 1); tot = (hoje - ini).days * 5
vag = sum(((d(v["fim"]) if v["fim"] else hoje) - max(d(v["inicio"]), ini)).days + 1 for v in rec)
md = [f"# Mandatos e vacâncias — {ag.upper()}", "", f"Atualizado em {hoje}. **Estimativas**: as datas vêm de resultados de busca (Senado, Agência iNFRA, gov.br/ANTTlegis; as páginas oficiais não puderam ser abertas diretamente) e dos votos nas transcrições. Cada linha tem confiança e fonte; confirmar no DOU.", "",
      f"- Todas as vacâncias estimadas (2020–2026): {est(V)}", f"- Só vacâncias encerradas: {est(fech)}", f"- A partir de 2023 (maior confiança): {est(rec)}",
      f"- Fração do tempo com cadeira titular vaga desde 01/01/2023: **{100*vag/tot:.1f}%** dos dias-cadeira ({vag} de {tot}).", "",
      "| Id | Cadeira | Início | Fim | Dias | Preenchida por | Interinos / substitutos | Confiança |", "|---|---|---|---|---|---|---|---|"]
for v in V: md.append(f"| {v['id']} | {v['cadeira']} | {v['inicio']} | {v['fim'] or 'em aberto'} | {v['dias']} | {v['preenchida_por']} | {v['interinos']} | {v['confianca']} |")
md += ["", "## Mandatos (resumo)", "", "Ver `data/mandatos.json` (campos: nomeação no DOU, aprovação no Senado, início/fim estimados, confirmado, fonte). Mandato de diretor da ANTT: 5 anos, sem recondução (Lei 13.848/2019; antes, 4 anos com término escalonado em 18/02); substituto convocado por até 180 dias ou até a nomeação de novo titular.", "",
       "| Diretor | Nome completo | Cargo | Senado (plenário) | Nomeação DOU | Posse | 1º voto/início | Fim legal | Fim efetivo (último voto/estimado) | Confiança | Fontes |", "|---|---|---|---|---|---|---|---|---|---|---|"] + [
       f"| {m['diretor']} | {m.get('nome_completo') or ''} | {m.get('cargo') or ''} | {m.get('senado') or '—'} | {m.get('nomeacao_dou') or '—'} | {m.get('posse') or 'não confirmada'} | {m.get('inicio') or '—'} | {m.get('fim_legal') or '—'} | {m.get('fim') or '—'} | {m.get('confianca')} | " + " ".join(f"[{i+1}]({u})" for i, u in enumerate(m.get('fontes_pesquisa_2026_11') or ([m['fonte_url']] if m.get('fonte_url') else []))) + " |"
       for m in json.load(open(f"{BASE}/mandatos.json"))] + ["",
       "", "## Para outras agências", "Repita com `data/<agencia>/vacancias.json` no mesmo formato e rode `python3 pipeline/vacancias.py <agencia>`; a média de vacância por agência fica em `agencias/<agencia>/mandatos/README.md`."]
open(f"agencias/{ag}/mandatos/README.md", "w").write("\n".join(md) + "\n"); print("\n".join(md[4:9]))

RR = os.environ.get("REPO_ROOT", "."); os.chdir(RR)
# Comparativo entre agências (todas com data/[<sigla>/]vacancias.json): agencias/VACANCIA_AGENCIAS.md
linhas = ["# Vacância de diretoria por agência (comparativo)", "", f"Atualizado em {hoje} (vacâncias em aberto contam até hoje). Gerado por `pipeline/vacancias.py`.", "",
          "| Agência | Vacâncias | Média (dias) | Mediana | Máx | Em aberto hoje | % dias-cadeira vagos desde 2023 |", "|---|---|---|---|---|---|---|"]
for sig in sorted({"antt"} | {x for x in os.listdir("data") if os.path.exists(f"data/{x}/vacancias.json")}):
    VV = json.load(open("data/vacancias.json" if sig == "antt" else f"data/{sig}/vacancias.json"))
    for v in VV: v["dias"] = ((d(v["fim"]) if v["fim"] else hoje) - d(v["inicio"])).days + 1
    ds = [v["dias"] for v in VV]; rr = [v for v in VV if v["inicio"] >= "2023-01-01"]
    if not ds: linhas.append(f"| {sig.upper()} | 0 | — | — | — | 0 | — (vacâncias ainda não levantadas) |"); continue  # arquivo vazio: sem estatística (statistics.mean([]) quebrava o comparativo)
    vg = sum(((d(v["fim"]) if v["fim"] else hoje) - max(d(v["inicio"]), ini)).days + 1 for v in rr)
    linhas.append(f"| {sig.upper()} | {len(ds)} | {statistics.mean(ds):.0f} | {statistics.median(ds):.0f} | {max(ds)} | {sum(1 for v in VV if not v['fim'])} | {100*vg/tot:.1f}% |")
open("agencias/VACANCIA_AGENCIAS.md", "w").write("\n".join(linhas) + "\n")
