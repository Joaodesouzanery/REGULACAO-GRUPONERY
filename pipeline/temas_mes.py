"""Documento «Temas mais votados do mês» de uma agência (doc 2 do pacote demo/Ouro): ranking de temas decididos no mês,
votos e divergências por tema, e o item mais recente de cada tema com relator, resultado e link no minuto.
Uso: python3 pipeline/temas_mes.py <ag> AAAA-MM <saida_dir> --marca iris|circle|nery [--logo arquivo] [--nome "Cliente"] [--empresa <pasta>/empresa.json]
--empresa: recorte por entidade (regex_entidade/regex_tema do empresa.json, mesma regra do dossie_entidade.py)."""
import sys, os, re, collections, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, previsao, mapa_tema, recorte_entidade as RE_, design as d
E = d.E; arg = lambda k, x=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else x
AG, MES, OUT = sys.argv[1].lower(), sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
d.MARCA = arg("--marca") or sys.exit("Informe --marca (pergunte ao usuário).")
c = previsao.conn(AG); KIT = d.kit(d.SETOR_AG.get(AG, "energia")); NAG = d.NOME_AG.get(AG, AG.upper())
fmtd = lambda s: datetime.date.fromisoformat(str(s)[:10]).strftime("%d/%m/%Y")
rot = lambda t: d.rotulo_tema(t)
IT = list(c.execute("select i.*, r.data, r.numero, r.video_id from itens i join reunioes r on r.id=i.reuniao_id where r.data like ? order by r.data desc, i.id", (MES + "%",)))
if not IT:  # mês sem reunião analisada: usa o último mês com dados
    MES = c.execute("select substr(max(data),1,7) from reunioes").fetchone()[0]
    IT = list(c.execute("select i.*, r.data, r.numero, r.video_id from itens i join reunioes r on r.id=i.reuniao_id where r.data like ? order by r.data desc, i.id", (MES + "%",)))
EMP = json.load(open(arg("--empresa"))) if arg("--empresa") else None
NENT = EMP["nome"].split("(")[0].strip() if EMP else None
if EMP:  # recorte por entidade; mês sem item da entidade: último mês em que ela passou pela diretoria
    TODOS = RE_.itens(c, EMP, "2018-01-01")
    _RET0 = lambda i: bool(re.search(r"retirad[oa]s? de pauta|retirou de pauta|\badiad[oa]\b|sobrestad", i["resultado"] or "", re.I)) and not re.search(r"\b(aprovad|negad|deferid|indeferid|provid)", i["resultado"] or "", re.I)
    TODOS = [i for k, i in enumerate(TODOS) if not any(j["data"][:10] == i["data"][:10] and str(j["item"]) == str(i["item"]) for j in TODOS[:k])]  # mesmo (data, item) gravado duas vezes: um só
    _DEC = [i for i in TODOS if not _RET0(i) and not d.eh_bloco(i)]
    IT = [i for i in TODOS if i["data"].startswith(MES)] if any(i["data"].startswith(MES) for i in _DEC) else ([i for i in TODOS if i["data"].startswith(_DEC[-1]["data"][:7])] if _DEC else [])  # mês sem decisão da entidade: último mês com decisão (não só retirada)
    if IT: MES = IT[0]["data"][:7]
    IT = sorted(IT, key=lambda i: (i["data"], i["id"]), reverse=True)
else:
    IT = RE_.dedup(sorted(IT, key=lambda i: (i["data"], i["id"])))[::-1]
RET = lambda i: bool(re.search(r"retirad[oa]s? de pauta|retirou de pauta|\badiad[oa]\b|sobrestad", i["resultado"] or "", re.I)) and not re.search(r"\b(aprovad|negad|deferid|indeferid|provid)", i["resultado"] or "", re.I)
RETIRADOS = [i for i in IT if RET(i)]
IT = [i for i in IT if not RET(i)]  # retirado de pauta / adiado não é decisão: fora das contagens e dos casos (vai em nota)
IT = [i for i in IT if not d.eh_bloco(i)]  # bloco (votos disponibilizados previamente) não é item: não entra em contagem nem em caso
TEM = collections.defaultdict(list)
for i in IT:
    for (t,) in c.execute("select tema from item_temas where item_id=?", (i["id"],)):
        if t != "outros": TEM[t].append(i)
VOT = {i["id"]: list(c.execute("select * from votos where item_id=?", (i["id"],))) for i in IT}
DIV = lambda i: any(v["categoria"] in ("vencido", "diverge", "revisor_diverge") for v in VOT[i["id"]])  # pedido de vista NÃO é divergência
VIS = lambda i: any(v["categoria"] == "vista" for v in VOT[i["id"]])
rank = sorted(TEM.items(), key=lambda kv: -len(kv[1]))
reun = sorted({(r[0], r[1]) for r in c.execute("select substr(data,1,10), numero from reunioes where data like ?", (MES + "%",))}, reverse=True)  # todas as reuniões gravadas do mês, não só as com item da entidade
import datetime as _dtm
_rr = []
for a_, n_ in sorted(reun):  # mesma reunião em 2 vídeos (nº igual, datas a ≤ 2 dias): uma só; rótulo padronizado «Nª RPO AAAA»
    k_ = (re.match(r"\d+", str(n_) or "") or [None])[0]
    if k_ and _rr and _rr[-1][2] == k_ and (_dtm.date.fromisoformat(a_) - _dtm.date.fromisoformat(_rr[-1][0])).days <= 2:
        _rr[-1] = (_rr[-1][0], _rr[-1][1] + " e " + fmtd(a_)[:5] + ", 2 registros", k_); continue
    _rr.append((a_, (f"{k_}ª RPO {a_[:4]}" if k_ else str(n_)), k_))
reun = [(a_, n_) for a_, n_, _ in sorted(_rr, reverse=True)]
ULT = c.execute("select max(data) from reunioes").fetchone()[0]
S = [d.capa(KIT["capa"], "50% 55%", f"Temas do mês · {NAG}", (f"{NENT} na diretoria da {NAG}: temas de {MES[5:]}/{MES[:4]}" if EMP else f"O que a diretoria da {NAG} mais decidiu em {MES[5:]}/{MES[:4]}"),
            ("Só itens em que a entidade é parte (recorte do dossiê): temas, votos, divergências e o caso mais recente" if EMP else "Ranking de temas, votos, divergências e o caso mais recente de cada tema"), (f"{len(reun)} {'reunião gravada' if len(reun) == 1 else 'reuniões gravadas'} no mês" if reun else "nenhuma reunião gravada no mês") + f"; base até a reunião de {fmtd(ULT)}; só fontes públicas.",
            [(len(IT), "itens no mês"), (len(rank), f"temas ({len(IT)} {'item' if len(IT) == 1 else 'itens'}; um item pode ter vários temas)"), (sum(1 for i in IT if DIV(i)), "itens com voto divergente"), (len(reun), "reuniões")], logo_cliente=arg("--logo"))]
S.append(d.tecnica("01 · Ranking", "Temas mais votados no mês", d.tabela(["Tema", "Itens", "Com divergência", "Com vista", "Sem divergência nem vista", "Relatores"],
         [[E(rot(t)), len(v), sum(1 for i in v if DIV(i)), sum(1 for i in v if VIS(i)), sum(1 for i in v if not DIV(i) and not VIS(i)), E(", ".join(f"{n} ({k})" for n, k in collections.Counter(i["relator"] or "—" for i in v).most_common(3)))] for t, v in rank[:12]], ["24%", "7%", "12%", "9%", "14%", "34%"])
         + (f"<p><b>Amostra pequena (n={len(IT)} {'item' if len(IT) == 1 else 'itens'}): o ranking descreve o mês, não indica padrão.</b></p>" if len(IT) < 5 else "") + "<p>" + ("Reuniões do mês: " + E("; ".join(f"{fmtd(a)} ({n})" for a, n in reun)) + ". " if reun else "") + f"Um item pode ter mais de um tema{f' (a soma da coluna Itens, {sum(len(v) for v in TEM.values())}, é maior que o total de itens do mês, {len(IT)})' if sum(len(v) for v in TEM.values()) > len(IT) else ''}; itens votados em bloco não contam; pedido de vista não conta como divergência" + (f"; {len(RETIRADOS)} item(ns) retirado(s) de pauta ou adiado(s) no mês não conta(m) como decisão" if RETIRADOS else "") + ".</p>", AG, "Temas atribuídos na análise de cada item; legenda automática pode errar nomes e números."))
rows = []; USADOS = set()
for t, v in rank:
    if len(rows) >= 8: break
    i = next((x for x in v if x["id"] not in USADOS), None)  # cada item aparece uma vez só no quadro de casos
    if i is None: continue
    USADOS.add(i["id"]); rel = next((x for x in VOT[i["id"]] if x["eh_relator"] and x["trecho"]), None)
    lk = f' <a href="{mapa_tema.link(i["video_id"], (rel["ts"] if rel else None) or i["ts"], rel["trecho_t"] if rel else None)}">▶ minuto</a>'
    rows.append([E(rot(t)), f"{fmtd(i['data'])} · item {E(str(i['item']))}", E(d.corte(i["assunto"], 170)), E(i["relator"] or "—"), E(d.corte(i["resultado"], 140)) + " · " + lk])
S.append(d.tecnica("02 · Casos", "O item mais recente de cada tema, sem repetir item (exemplo)", d.tabela(["Tema", "Sessão", "Assunto (processo público, exemplo)", "Relator", "Resultado"], rows, ["16%", "12%", "40%", "12%", "20%"]), AG,
                   "Processos públicos citados apenas como exemplo. Minuto do link aproximado para quem só acompanhou o relator."))
S.append(d.fim("Feito só com fontes públicas: reuniões gravadas da diretoria e pautas oficiais.", "Grupo Nery · inteligência regulatória", KIT["capa"]))
print(d.documento(S, f"Temas do mês · {NAG}", f"{OUT}/temas_mes_{AG}_{MES}"))
