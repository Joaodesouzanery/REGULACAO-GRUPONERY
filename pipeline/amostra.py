"""Conferência por amostra. Uso: amostra.py sortear | comparar
sortear: sorteia (semente fixa) 6 reuniões por ano (2019-2024) e 3 itens por reunião; grava data/qualidade/amostra_cega.json (sem votos) e amostra_gabarito.json.
comparar: lê data/qualidade/respostas/*.json (re-extração independente) e compara com o gabarito."""
import json, glob, random, os, re, sys, collections
# Rodadas: amostra.py sortear|comparar [rodada]. Padrão = 2019_2024 (original, caminhos antigos).
RODADAS = {"2019_2024": dict(anos="2019 2020 2021 2022 2023 2024", reun=6, seed=20261103, dir="data/qualidade", rel="conferencia_amostra"),
           "2025_2026": dict(anos="2025 2026", reun=8, seed=20261105, dir="data/qualidade/2025_2026", rel="conferencia_2025_2026"),
           "2019_2024_b": dict(anos="2019 2020 2021 2022 2023 2024", reun=2, seed=20261106, dir="data/qualidade/2019_2024_b", rel="conferencia_2019_2024_b", excluir="data/qualidade/amostra_cega.json")}
RODADAS["antt_c_2019_2026"] = dict(anos="2019 2020 2021 2022 2023 2024 2025 2026", reun=2, seed=20261110, dir="data/qualidade/antt_c", rel="conferencia_antt_c_2019_2026", excluir="data/qualidade/amostra_cega.json")
RODADAS["anm_2019_2026"] = dict(anos="2019 2020 2021 2022 2023 2024 2025 2026", reun=3, seed=20261108, dir="data/qualidade/anm_2019_2026", rel="conferencia_anm_2019_2026")
RODADAS["antaq_2019_2026"] = dict(anos="2019 2020 2021 2022 2023 2024 2025 2026", reun=2, seed=20261110, dir="data/qualidade/antaq_2019_2026", rel="conferencia_antaq_2019_2026")
RODADAS["antaq_2015_2018"] = dict(anos="2015 2016 2017 2018", reun=4, seed=20261111, dir="data/qualidade/antaq_2015_2018", rel="conferencia_antaq_2015_2018")
RODADAS["aneel_2024_2026"] = dict(anos="2024 2025 2026", reun=5, seed=20261117, dir="data/qualidade/aneel_2024_2026", rel="conferencia_aneel_2024_2026")
RODADAS["aneel_2018_2023"] = dict(anos="2018 2019 2020 2021 2022 2023", reun=2, seed=20261118, dir="data/qualidade/aneel_2018_2023", rel="conferencia_aneel_2018_2023")
RODADAS["aneel_clipes_2018"] = dict(anos="2018", reun=30, seed=20261207, dir="data/qualidade/aneel_clipes_2018", rel="conferencia_aneel_clipes_2018", minv=1, nitens=1, somente="data/qualidade/aneel_clipes_2018/ids.txt")
RODADAS["anatel_2021_22_lote"] = dict(mapa_v2=True, anos="2021 2022", reun=10, seed=20261208, dir="data/qualidade/anatel_2021_22_lote", rel="conferencia_anatel_2021_22_lote", minv=3, nitens=2, somente="data/qualidade/anatel_2021_22_lote/ids.txt")
RODADAS["anatel_2021_22_b"] = dict(mapa_v2=True, anos="2021 2022", reun=20, seed=20261209, dir="data/qualidade/anatel_2021_22_b", rel="conferencia_anatel_2021_22_b", minv=3, nitens=2, somente="data/qualidade/anatel_2021_22_b/ids.txt", excluir="data/qualidade/anatel_2021_22_lote/amostra_cega.json")
RODADAS["anatel_2021_22_c"] = dict(mapa_v2=True, sem_bloco=True, anos="2021 2022", reun=8, seed=20261210, dir="data/qualidade/anatel_2021_22_c", rel="conferencia_anatel_2021_22_c", minv=3, nitens=2, somente="data/qualidade/anatel_2021_22_b/ids.txt", excluir_itens=["data/qualidade/anatel_2021_22_lote/amostra_cega.json", "data/qualidade/anatel_2021_22_b/amostra_cega.json", "data/qualidade/anatel_piloto_2021_22/amostra_cega.json"])
RODADAS["anatel_onda1"] = dict(mapa_v2=True, sem_bloco=True, anos="2023 2024", reun=8, seed=20261211, dir="data/qualidade/anatel_onda1", rel="conferencia_anatel_onda1", minv=3, nitens=2, somente="data/qualidade/anatel_onda1/ids.txt")
RODADAS["anvisa_onda1"] = dict(mapa_v2=True, sem_bloco=True, anos="2025", reun=8, seed=20261211, dir="data/qualidade/anvisa_onda1", rel="conferencia_anvisa_onda1", minv=3, nitens=2, somente="data/qualidade/anvisa_onda1/ids.txt")
RODADAS["ans_onda1"] = dict(mapa_v2=True, sem_bloco=True, anos="2025", reun=8, seed=20261211, dir="data/qualidade/ans_onda1", rel="conferencia_ans_onda1", minv=3, nitens=2, somente="data/qualidade/ans_onda1/ids.txt")
RODADAS["anvisa_2018_22"] = dict(mapa_v2=True, sem_bloco=True, anos="2018 2019 2020 2021 2022", reun=2, seed=20261218, dir="data/qualidade/anvisa_2018_22", rel="conferencia_anvisa_2018_22", minv=3, nitens=2, somente="data/qualidade/anvisa_2018_22/ids.txt")
RODADAS["anvisa_onda2"] = dict(mapa_v2=True, sem_bloco=True, anos="2023 2024", reun=8, seed=20261208, dir="data/qualidade/anvisa_onda2", rel="conferencia_anvisa_onda2", minv=3, nitens=2, somente="data/qualidade/anvisa_onda2/ids.txt")
RODADAS["ans_onda2"] = dict(mapa_v2=True, sem_bloco=True, anos="2023 2024", reun=8, seed=20261208, dir="data/qualidade/ans_onda2", rel="conferencia_ans_onda2", minv=3, nitens=2, somente="data/qualidade/ans_onda2/ids.txt")
RODADAS["ans_2018_22"] = dict(mapa_v2=True, sem_bloco=True, anos="2018 2019 2020 2021 2022", reun=2, seed=20261222, dir="data/qualidade/ans_2018_22", rel="conferencia_ans_2018_22", minv=3, nitens=2, somente="data/qualidade/ans_2018_22/ids.txt")
RODADAS["anatel_lote60"] = dict(mapa_v2=True, sem_bloco=True, anos="2018 2019 2020 2025", reun=3, seed=20261213, dir="data/qualidade/anatel_lote60", rel="conferencia_anatel_lote60", minv=3, nitens=2, somente="data/qualidade/anatel_lote60/ids.txt")
RODADAS["anatel_lote60_b"] = dict(mapa_v2=True, sem_bloco=True, anos="2018 2019", reun=6, seed=20261214, dir="data/qualidade/anatel_lote60_b", rel="conferencia_anatel_lote60_b", minv=3, nitens=2, somente="data/qualidade/anatel_lote60/ids.txt", excluir_itens=["data/qualidade/anatel_lote60/amostra_cega.json"])
RODADAS["anatel_piloto_2021_22"] = dict(anos="2021 2022", reun=8, seed=20261207, dir="data/qualidade/anatel_piloto_2021_22", rel="conferencia_anatel_piloto_2021_22", minv=3, nitens=2, somente="data/qualidade/anatel_piloto_2021_22/ids.txt")
for _a in ("anp", "ana", "anac", "anvisa", "ans", "anatel"): RODADAS[f"{_a}_teste"] = dict(anos="2024 2025 2026", reun=3, seed=20261130, dir=f"data/qualidade/{_a}_teste", rel=f"conferencia_{_a}_teste")
RD = sys.argv[2] if len(sys.argv) > 2 else "2019_2024"; CFG = RODADAS[RD]; D = CFG["dir"]; os.makedirs(D + "/respostas", exist_ok=True)
random.seed(CFG["seed"])
CAT = lambda s: ("relator" if re.match(r"\s*(voto[- ])?relator|\s*relatora|\s*relator[, ]", s or "", re.I) else "nao_votou" if re.search(r"n[ãa]o vot[ao]u|sem voto|ainda n[ãa]o vot|aguarda o voto", s or "", re.I) and not re.search(r"voto[- ]vista", s or "", re.I) else ("diverge" if re.search(r"diverg|vencid|contr[aá]rio", s or "", re.I) else "acompanha") if re.search(r"voto[- ]vista", s or "", re.I) else "vista" if re.search(r"\bpede vista\b|\bpedido de vista\b|\bconcede vista\b", s or "", re.I) else "diverge" if re.search(r"diverg|vencid|contr[aá]rio", s or "", re.I) else "acompanha" if re.search(r"acompanh|de acordo|adere|segue|sigo|voto com|aprov", s or "", re.I) else "outro")
SOMENTE = set(open(CFG["somente"]).read().split()) if CFG.get("somente") and os.path.exists(CFG["somente"]) else set()
def sortear():
    EXC = {c["video_id"] for c in json.load(open(CFG["excluir"]))} if CFG.get("excluir") else set()
    EXI = {(c["video_id"], str(c["item_id"])) for f in CFG.get("excluir_itens", []) for c in json.load(open(f))}  # 07/12: exclui só o item já visto
    por_ano = collections.defaultdict(list)
    for f in glob.glob("data/analise/*.analise.json"):
        d = json.load(open(f)); r = d["reuniao"]; y = (r.get("data") or "")[:4]
        its = [i for i in d["itens"] if len(i.get("votos", [])) >= CFG.get("minv", 3) and i.get("ts") and re.match(r"\d+:\d\d:\d\d", i["ts"]) and (d["meta"]["video_id"], str(i["id"])) not in EXI and not (CFG.get("sem_bloco") and (re.search(r"bloco", str(i["id"]) + " " + (i.get("assunto") or "")[:40], re.I) or "," in (i.get("relator") or "")))]
        if y in CFG["anos"].split() and len(its) >= CFG.get("nitens", 3) and d["meta"]["video_id"] not in EXC and (not CFG.get("somente") or d["meta"]["video_id"] in SOMENTE): por_ano[y].append((d["meta"]["video_id"], r, its))
    cego, gab = [], []
    for y in sorted(por_ano):
        for vid, r, its in random.sample(sorted(por_ano[y], key=lambda x: x[0]), min(CFG["reun"], len(por_ano[y]))):
            for i in random.sample(its, CFG.get("nitens", 3)):
                cego.append({"video_id": vid, "reuniao": r.get("numero"), "data": r.get("data"), "item_id": i["id"], "ts_aprox": i["ts"], "assunto": i["assunto"][:160], "diretores_a_conferir": sorted(v["diretor"] for v in i["votos"])})
                gab.append({"video_id": vid, "item_id": i["id"], "relator": i.get("relator"), "resultado": i.get("resultado"), "votos": {v["diretor"]: {"cat": CAT(v.get("voto")), "voto": v.get("voto"), "ts": v.get("ts")} for v in i["votos"]}})
    json.dump(cego, open(f"{D}/amostra_cega.json", "w"), ensure_ascii=False, indent=1); json.dump(gab, open(f"{D}/amostra_gabarito.json", "w"), ensure_ascii=False, indent=1)
    print(len(cego), "itens em", len({c['video_id'] for c in cego}), "reuniões")
def norm(s): return re.sub(r"\W+", "", (s or "").lower())
def comparar():
    gab = {(g["video_id"], g["item_id"]): g for g in json.load(open(f"{D}/amostra_gabarito.json"))}
    n = collections.Counter(); rows = []
    for f in glob.glob(f"{D}/respostas/*.json"):
        for r in json.load(open(f)):
            g = gab.get((r["video_id"], r["item_id"]))
            if not g: continue
            ano = (g.get("video_id") and next((c["data"] for c in json.load(open(f"{D}/amostra_cega.json")) if c["video_id"] == g["video_id"]), "") or "")[:4]
            if r.get("item_nao_encontrado"): n["item_nao_encontrado"] += 1; rows.append([ano, r["video_id"], r["item_id"], "item", "-", "nao_encontrado"]); continue
            ok_rel = norm(r.get("relator", "")).startswith(norm(g["relator"])[:6]) or norm(g["relator"])[:6] in norm(r.get("relator", "")) if g.get("relator") else True
            n["relator_total"] += 1; n["relator_ok"] += bool(ok_rel); rows.append([ano, r["video_id"], r["item_id"], "relator", g.get("relator"), r.get("relator")])
            _r = g.get("resultado") or ""
            _div = any((v or {}).get("cat") == "diverge" for v in (g.get("votos") or {}).values())
            rg = ("unanim" if re.search(r"unanim", _r, re.I) else "maioria" if re.search(r"maioria|vencid|\d\s*x\s*\d|\d\s*a\s*\d", _r, re.I) else "vista" if re.search(r"vista", _r, re.I)
                  else "outro" if re.search(r"retirad|sobrestad|dilig|sigilo|adiad", _r, re.I)
                  else ("maioria" if _div else "unanim") if re.search(r"aprovad|referendad|deferid|indeferid|homologad|nos termos do voto|consenso|sem diverg", _r, re.I) else "outro")
            if CFG.get("mapa_v2"):   # 07/12/2026: «voto-vista», «provido», «nega provimento», «empate» e «sem deliberação» eram lidos errado
                _s = re.sub(r"voto[- ]vista|ajustes? do voto[- ]vista", "", _r, flags=re.I)
                rg = ("vista" if re.search(r"pedido de vista|pede vista|pediu vista|concede vista|vista concedida", _s, re.I)
                      else "outro" if re.search(r"retirad|sobrestad|dilig|sigilo|adiad|sem delibera|empate|n[ãa]o localizad|n[ãa]o conclu[ií]d", _s, re.I)
                      else "unanim" if re.search(r"unanim", _s, re.I)
                      else "maioria" if re.search(r"maioria|vencid|\b\d\s*x\s*\d\b|\b\d\s*a\s*\d\b", _s, re.I) or _div
                      else "unanim" if re.search(r"aprovad|referendad|deferid|homologad|provid|provimento|conhec|nos termos|decidid|consenso|sem diverg", _s, re.I) else "outro")
            rr = {"unanime": "unanim", "unânime": "unanim"}.get(r.get("resultado_tipo", "outro"), r.get("resultado_tipo", "outro"))
            n["resultado_total"] += 1; n["resultado_ok"] += (rg == rr); rows.append([ano, r["video_id"], r["item_id"], "resultado", rg, rr])
            for dn, gv in g["votos"].items():
                rv = r.get("votos", {}).get(dn)
                n["voto_total"] += 1
                if rv is None: n["voto_nao_localizado"] += 1; rows.append([ano, r["video_id"], r["item_id"], f"voto:{dn}", CAT(gv.get("voto")), "nao_localizado"]); continue
                ok = rv.get("cat") == CAT(gv.get("voto")); n["voto_ok"] += ok; rows.append([ano, r["video_id"], r["item_id"], f"voto:{dn}", CAT(gv.get("voto")), rv.get("cat")])
    QD = f"agencias/{os.environ.get("AGENCIA", "antt")}/qualidade"; os.makedirs(QD, exist_ok=True)
    import csv
    with open(f"{QD}/{CFG['rel']}.csv", "w", newline="") as f: w = csv.writer(f); w.writerow(["ano", "video_id", "item", "campo", "original", "conferencia"]); w.writerows(rows)
    pa = collections.defaultdict(lambda: [0, 0])
    for r_ in rows:
        if r_[3].startswith("voto:"): pa[r_[0]][1] += 1; pa[r_[0]][0] += r_[4] == r_[5]
    tipos = collections.Counter(f"{r_[4]}→{r_[5]}" for r_ in rows if r_[3].startswith("voto:") and r_[4] != r_[5])
    POR_ANO_DIV = "; ".join(f"{k}: {v}" for k, v in tipos.most_common())
    cego = {(x["video_id"], x["item_id"]): x for x in json.load(open(f"{D}/amostra_cega.json"))}
    pdir = collections.defaultdict(list)
    for r_ in rows:
        if r_[3].startswith("voto:") and r_[4] != r_[5]:
            cx = cego.get((r_[1], r_[2]), {}); pdir[r_[3][5:]].append(f"RD {cx.get('reuniao')} ({cx.get('data')}) item {r_[2]}: {r_[4]}→{r_[5]}")
    POR_DIR = ["", "## Discordâncias por diretor", ""] + [f"- **{k}** ({len(v)}): " + "; ".join(v) for k, v in sorted(pdir.items(), key=lambda x: -len(x[1]))]
    POR_ANO = ", ".join(f"{a}: {100*k/t:.0f}% ({k}/{t})" for a, (k, t) in sorted(pa.items()))
    pc = lambda a, b: f"{100*n[a]/n[b]:.1f}% ({n[a]}/{n[b]})" if n[b] else "n/d"
    md = [f"# Conferência por amostra das análises ({RD.replace('_','–',1)})", "", f"Método: sorteio com semente fixa ({CFG['reun']} reuniões por ano, 3 itens por reunião com ≥ 3 votos); subagentes independentes releram a transcrição **sem ver a análise original** e extraíram relator, tipo de resultado e voto por diretor. Concordância:", "",
          f"- Relator: **{pc('relator_ok','relator_total')}**", f"- Resultado (unânime/maioria/vista/outro): **{pc('resultado_ok','resultado_total')}**", f"- Voto por diretor (categoria): **{pc('voto_ok','voto_total')}** · não localizado na conferência: {n['voto_nao_localizado']}", f"- Itens não encontrados na conferência: {n['item_nao_encontrado']}", "",
          "Divergências por item em `conferencia_amostra.csv`. Concordância baixa em votos de quem apenas «acompanha o relator» é esperada: a legenda não identifica falantes. Use estes números como taxa de concordância ao responder sobre os anos desta rodada.", "", "**Limites do método:** a conferência usa a mesma legenda automática e o mesmo tipo de modelo da análise original, então mede consistência (reprodutibilidade), não verdade absoluta; erros de ASR que enganam os dois leitores passam. A maior fonte de discordância é «acompanha» na análise × «voto não localizado» na conferência (a legenda não registra a fala do diretor), e os pedidos de vista/«outros» classificados de forma diferente.", "", "Taxa de voto por ano: " + POR_ANO, "", "Tipos de discordância (análise→conferência): " + POR_ANO_DIV + ". «vista→acompanha» = diretor que pediu vista e depois apresentou voto-vista convergente: a análise registra «vista», a conferência «acompanha». Desde 06/11/2026 o gabarito trata «voto-vista» como acompanha/diverge (convenção única); só quem apenas pediu vista fica «vista»."]
    open(f"{QD}/{CFG['rel']}.md", "w").write("\n".join(md + POR_DIR) + "\n"); print("\n".join(md[4:9]))
{"sortear": sortear, "comparar": comparar}[sys.argv[1]]()
