"""Documento 2 do pacote «cliente completo»: «Temas mais votados do mês» de uma agência (7 páginas, docs/PACOTE_CLIENTE_SPEC.md).
capa com KPIs do mês · 01 temas mais votados (barras, n) · 02 resultado factual dos itens (desfecho.rotulo_item) · 03 quem relatou e como votou cada diretor ·
04 divergências, votos vencidos e vistas (com o mês frente aos 12 anteriores) · 05 falas literais com link no minuto · 06 cobertura.
Uso: python3 pipeline/temas_mes.py <ag> AAAA-MM <saida_dir> --marca iris|circle|nery [--logo arquivo] [--nome "Cliente"] [--empresa <pasta>/empresa.json]
--empresa: recorte do cliente (regex_entidade, regex_tema, regex_excluir, pares, recorte_rotulo, setor, foto_capa). O documento cobre o mês INTEIRO da agência;
o recorte é a lente (marca ● nos itens do cliente, KPI, prioridade das falas e, se o mês não tem item dele, o último item antes do mês).
Agnóstico de agência: setor, nome e foto vêm de design.SETOR_AG / NOME_AG e do empresa.json (sem fallback fixo); nenhum número fixo: tudo vem da base.
Biblioteca de dados: pacote_temas.py (votos: pacote_votos.py). Saída: <saida_dir>/temas_mes_<ag>_<AAAA-MM>.pdf e .html."""
import sys, os, re, json, math, datetime, collections
_AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _AQUI)
arg = lambda k, x=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv and sys.argv.index(k) + 1 < len(sys.argv) else x
if len(sys.argv) < 4 or sys.argv[1].startswith("--"): sys.exit(__doc__)
_ABS = lambda p: os.path.abspath(p) if p else p
AG, MES0, OUT = sys.argv[1].lower(), sys.argv[2], _ABS(sys.argv[3])
_EMP_P, _LOGO = _ABS(arg("--empresa")), _ABS(arg("--logo"))
os.chdir(os.path.dirname(_AQUI))  # bancos, dados e docs/marca são relativos à raiz do repositório
import design as d, desfecho as DF, mapa_tema, pdf_leve, pacote_temas as T, pacote_votos as PV
E = d.E; os.makedirs(OUT, exist_ok=True)
d.MARCA = arg("--marca") or sys.exit("Informe --marca (pergunte ao usuário: iris, circle ou nery).")
EMP = json.load(open(_EMP_P, encoding="utf-8")) if _EMP_P and os.path.exists(_EMP_P) else None
if EMP: EMP["nome"] = re.sub(r"\s*\(DEMONSTRA[CÇ][AÃ]O\)", "", EMP.get("nome", "")).strip()
NENT = arg("--nome") or (EMP["nome"].split("(")[0].strip() if EMP and EMP.get("nome") else None)
if EMP and NENT and not EMP.get("nome"): EMP["nome"] = NENT
SETOR = (EMP or {}).get("setor") or d.SETOR_AG.get(AG)
if not SETOR: sys.exit(f"Agência {AG} sem setor: acrescente em design.SETOR_AG ou o campo «setor» no empresa.json (sem fallback fixo).")
if EMP and EMP.get("foto_capa") and os.path.exists(EMP["foto_capa"]): os.environ.setdefault("FOTO_CAPA", EMP["foto_capa"])
KIT = d.kit(SETOR); NAG = d.NOME_AG.get(AG, AG.upper())
LOGO = _LOGO or ((EMP or {}).get("logo") if (EMP or {}).get("logo") and os.path.exists(EMP["logo"]) else None)
D = "data" if AG == "antt" else f"data/{AG}"
EXEMPLO = bool(EMP) and ("_prospeccao" in OUT or bool(EMP.get("demo")))

# ------------------------------------------------------------------ dados do mês
c = T.conectar(AG)
MES = T.mes_de_referencia(c, MES0)
if MES != MES0: print(f"AVISO: {MES0} sem item na base de {NAG}; usando {MES}.", file=sys.stderr)
ITS, BLOCOS = T.carregar_itens(c, MES)
if not ITS: sys.exit(f"Sem item analisado na base de {NAG} até {MES0}.")
MAND = T.carregar_mandatos(D); P = T.Pessoas(MAND, c, MES); pdf_leve.EX_ANOS.update(P.ex_anos())
CANON = T.canon_fabrica(c)
VOTOS, POR, REL = T.classificar(c, ITS, MES, CANON)
RC = T.Recorte(EMP)
ULT = c.execute("select max(substr(data,1,10)) from reunioes").fetchone()[0]
PRIM = c.execute("select min(substr(data,1,10)) from reunioes").fetchone()[0]
for i in ITS:
    i["rot"], i["cls"] = DF.rotulo_item(c, i["id"]); i["dec"] = DF.eh_decisao(i["resultado"]); i["rel"] = REL[i["id"]]
    i["sess"] = T.rotulo_sessao(AG, i["numero"], i["data"]); i["temas"] = T.temas_do_item(c, i["id"]); i["rec"] = RC.papel(i)
    i["div"] = T.divergente(i, POR); i["vs"] = [v for v in POR.get(i["id"], []) if v["b"] == "vista"]
    i["dv"] = [v for v in POR.get(i["id"], []) if v["b"] == "divergiu" and i["dec"]]; i["rv"] = [v for v in POR.get(i["id"], []) if v["b"] == "relatou" and v["rel_vencida"] and i["dec"]]
NIT = len(ITS); DEC = [i for i in ITS if i["dec"]]; NDEC = len(DEC)
VISTA = [i for i in ITS if i["cls"] == "vista"]; OUTROSD = [i for i in ITS if not i["dec"] and i["cls"] != "vista"]
DIVI = [i for i in ITS if i["div"]]; NREC = sum(1 for i in ITS if RC.no_recorte(i))
TEMAS = collections.defaultdict(list)
for i in ITS:
    for t in i["temas"]: TEMAS[t].append(i)
RANK = sorted(TEMAS.items(), key=lambda kv: (-len(kv[1]), T.rotulo_tema(kv[0])))
mes_nome = T.mes_extenso(MES); ULT_FMT = T.fmtd(ULT); HOJE_FMT = T.fmtd(T.HOJE.isoformat())
dtm = lambda x: datetime.date.fromisoformat(x[:10])
sessoes = sorted({(i["data"][:10], i["sess"]) for i in ITS}, reverse=True)
por_data = collections.defaultdict(list)
for i in ITS: por_data[i["data"][:10]].append(i)
COB = T.cobertura_mes(c, AG, D, MES, por_data)
NS = len(COB["sessoes"])
tx = lambda n, s, p: f"{n} {s if n == 1 else p}"
curto = lambda n: n  # nomes inteiros (a marca de ex-diretor/substituto entra por pdf_leve)

# ------------------------------------------------------------------ CSS local
d.CSS += f"""
.tec .tb h3{{font-size:11.5pt;margin:.12in 0 .07in}}
.tm .bb .br{{grid-template-columns:2.6in 1fr .4in 3.1in;gap:10px;margin:7px 0}}.tm .br i{{height:10px}}.tm .br span{{font-size:10.5pt}}.tm .br small{{font-size:9.5pt}}
.tmb .bb .br{{grid-template-columns:1.3in 1fr .3in .6in;gap:7px;margin:5px 0}}.tmb .br span{{font-size:10pt}}.tmb .br small{{font-size:9.5pt}}
.c2{{display:grid;grid-template-columns:7.4in 1fr;gap:.4in;align-items:start}}.c3{{display:grid;grid-template-columns:3.55in 3.95in 1fr;gap:.4in;align-items:start}}
.tt.cp td{{font-size:9.5pt;padding:3px 6px;line-height:1.3}}.tt.cp th{{font-size:9pt;padding:5px 6px}}.tt.cp{{margin-bottom:.08in}}
.pc{{display:flex;align-items:center;gap:.1in}}.ib{{display:inline-flex;align-items:center;justify-content:center;width:.36in;height:.36in;border-radius:50%;background:{d.NEVOA};color:{d.AZUL2};font-size:10pt;font-weight:500;flex:none}}
.pc b{{display:block;font-weight:500;font-size:10pt}}.pc .cg{{display:block;color:{d.CINZA};font-size:9.5pt;line-height:1.25}}
.sk{{display:flex;height:11px;width:100%;background:{d.NEVOA}}}.sk i{{display:block;height:100%}}.lg{{font-size:9.5pt;color:{d.CINZA};margin-right:.18in;white-space:nowrap}}.lg i{{display:inline-block;width:11px;height:9px;margin-right:5px}}
.cx{{border-left:3px solid {d.LILAS};background:{d.NEVOA};padding:.08in .14in;font-size:10pt;line-height:1.35}}.cx b{{color:{d.AZUL}}}.cx a,.tt a{{white-space:nowrap}}
.tc{{font-size:10.5pt;line-height:1.4}}.tc li{{margin:.03in 0}}.q2{{display:grid;grid-template-columns:1fr 1fr;gap:.1in .45in}}.q2 blockquote.q{{font-size:11pt;line-height:1.4;margin:.07in 0}}.q2 blockquote.q cite{{font-size:9.5pt;line-height:1.3}}
.nn{{white-space:nowrap}}.mk{{color:{d.AZUL};font-weight:700}}.mo{{color:{d.CINZA}}}.chip b{{font-weight:600}}
.mcs{{display:flex;gap:.06in;align-items:flex-end;margin-top:.05in}}.mc{{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;border-bottom:1px solid {d.TINTA};padding-bottom:3px}}.mc b{{font-size:11pt;font-weight:500;color:{d.AZUL}}}.mc i{{display:block;width:55%;background:{d.AZUL2}}}.mc.cur i{{background:{d.AZUL}}}
.mcl{{display:flex;gap:.06in}}.mcl div{{flex:1;text-align:center;font-size:9.5pt;line-height:1.3}}.mcl small{{display:block;color:{d.CINZA};font-size:9pt}}
"""

# ------------------------------------------------------------------ utilidades de texto
def txt_item(i, n=62): return PV.corte_limpo(re.sub(r"\s+", " ", i["assunto"] or "").strip(), n)
def lk(i, rot="▶ item"): return f'<a href="{mapa_tema.link(i["video_id"], i["ts"])}">{rot}</a>'
def marca_rec(i):
    s, _ = RC.marca(i); return f'<span class="mk">{s}</span> ' if s == "●" else (f'<span class="mo">{s}</span> ' if s else "")
NM = lambda n: f'<span class="nn">{E(n)}</span>'  # nome inteiro numa linha só: a marca «(ex-diretor, período)» entra junto e não quebra no meio
def nome_rel(i): return NM(i["rel"]) if i["rel"] else E(re.sub(r"[()]", "", (i["relator"] or "").strip()) or "relator não identificado")
def pl_item(n): return tx(n, "item", "itens")
HAS_O = any(RC.marca(i)[0] == "○" for i in ITS)
LEG_O = (f"○ {NENT or 'cliente'} citada, ou mesmo tema com outra parte: não conta como item do cliente. " if HAS_O else "")

# ------------------------------------------------------------------ capa
kpis = [(NIT, "itens votados no mês (votação em bloco fora)")]
kpis.append((f"{NDEC} de {NIT}", "itens decididos; os demais: vista, retirada ou adiamento") if NDEC else ("—", "nenhum item decidido: só vista, retirada ou adiamento"))
kpis.append((len(RANK), "temas (um item pode ter vários)"))
kpis.append((f"{len(DIVI)} de {NDEC}", "itens decididos com voto divergente ou vencido") if NDEC else ("—", "sem item decidido para medir divergência"))
sub = (f"{NENT} · diretoria da {NAG}: o que foi decidido, quem relatou e quem divergiu" if NENT else f"Diretoria da {NAG}: o que foi decidido, quem relatou e quem divergiu")
fina = (("Exemplo com dados públicos. " if EXEMPLO else "") + f"{tx(NS, 'sessão', 'sessões')} de diretoria analisada{'s' if NS != 1 else ''} no mês; base até a sessão de {ULT_FMT}; só fontes públicas.")
S = [d.capa(KIT["capa"], "50% 55%", f"Temas mais votados do mês · {NAG}", f"Temas do mês: {mes_nome}", sub, fina, kpis, logo_cliente=LOGO)]

# ------------------------------------------------------------------ 01 · temas
RODAPE_BASE = f"Base {NAG} até a sessão de {ULT_FMT}; só fontes públicas. A legenda do YouTube é automática: nomes e números podem estar errados."
def det_tema(v):
    dec = sum(1 for i in v if i["dec"]); vs = sum(1 for i in v if i["cls"] == "vista"); dv = sum(1 for i in v if i["div"])
    p = [f"{dec} decidido{'s' if dec != 1 else ''}"] if dec else []
    if vs: p.append(f"{vs} com vista")
    if dv: p.append(f"{dv} com divergência")
    ot = len(v) - dec - vs
    if ot > 0: p.append(f"{ot} retirado{'s' if ot != 1 else ''} ou adiado{'s' if ot != 1 else ''}")
    return ", ".join(p) or "sem decisão"
TOP = RANK[:10]
bar = d.barras([(T.rotulo_tema(t), len(v), det_tema(v)) for t, v in TOP])
usados, casos = set(), []
for t, v in RANK:
    if len(casos) >= 3: break
    i = next((x for x in v if x["id"] not in usados), None)
    if i is None: continue
    usados.add(i["id"]); casos.append((t, i))
cx = "".join(f'<div style="border-top:1px solid {d.FIO};padding:.03in 0 .04in"><b style="font-size:10.5pt;color:{d.AZUL}">{E(T.rotulo_tema(t))}</b>'
             f'<div style="font-size:10pt;line-height:1.35">{marca_rec(i)}{E(i["sess"])}, item {E(str(i["item"]))}: {E(txt_item(i, 70))}</div>'
             f'<div style="font-size:9.5pt;color:{d.CINZA}">{E(i["rot"])} · {lk(i)} · relator(a) {nome_rel(i)}</div></div>' for t, i in casos)
chips = [f"{NAG}: {tx(NS, 'sessão', 'sessões')} em {T.MESES[int(MES[5:7]) - 1]}", f"{tx(len(RANK), 'tema', 'temas')} na análise"]
if EMP: chips.append("recorte do cliente: " + RC.curto + f" ({tx(NREC, 'item', 'itens')} no mês)")
leg = d.legenda_visual((NIT, "itens votados no mês"), [(NDEC, "decididos"), (len(VISTA), "vista concedida"), (len(OUTROSD), "retirados, adiados ou sem deliberação")], chips)
soma_t = sum(len(v) for v in TEMAS.values())
rel_tema = ""
if len(TOP) <= 6:  # poucos temas: sobra página; cruza tema × relator (quem relata o quê)
    rel_tema = "<h3>Quem relatou em cada tema (itens)</h3>" + d.tabela(["Tema", "Relatores"], [[E(T.rotulo_tema(t)), ", ".join(f"{NM(n)} ({k})" for n, k in collections.Counter(i["rel"] or "relator não identificado" for i in v).most_common(4))] for t, v in RANK[:3]], ["28%", "72%"]).replace('class="tt"', 'class="tt cp"')
S.append(d.tecnica("01 · Temas", "Temas mais votados no mês", leg + f'<div class="c2 tm"><div><h3>Itens por tema, com o resultado de cada um</h3>{bar}{rel_tema}</div><div><h3>Item mais recente de cada tema</h3>{cx}</div></div>', AG,
    f"{NIT} itens e {len(RANK)} temas (n baixo): um item pode ter vários temas, por isso as barras somam {soma_t}. Vista, retirada e adiamento não são decisão. Itens votados em bloco ficam fora. " + LEG_O + RODAPE_BASE))

# ------------------------------------------------------------------ 02 · resultado
cont_dec = collections.Counter(i["rot"] for i in DEC); cont_sem = collections.Counter(i["rot"] for i in ITS if not i["dec"])
b_dec = d.barras([(r, n, f"{n} de {NDEC}") for r, n in cont_dec.most_common()]) if NDEC else ""
b_sem = d.barras([(r, n, f"{n} de {NIT}") for r, n in cont_sem.most_common()]) if cont_sem else ""
pri = lambda i: (0 if RC.no_recorte(i) else (1 if RC.papel(i) in ("citada", "tema") else 2), 0 if i["div"] else 1, 0 if i["cls"] == "vista" else 1, 0 if i["rot"] != "Aprovado" else 1)
CAP = 9
esc = sorted(ITS, key=pri)[:CAP]; esc_ids = {i["id"] for i in esc}
linhas = [[f'{marca_rec(i)}{E(i["sess"])} · {E(str(i["item"]))}', E(txt_item(i, 84)), nome_rel(i), E(i["rot"]), lk(i)] for i in ITS if i["id"] in esc_ids]
omit = [i for i in ITS if i["id"] not in esc_ids]
tab = d.tabela(["Sessão · item", "Assunto", "Relator(a)", "Resultado", "Vídeo"], linhas, ["15%", "46%", "17%", "15%", "7%"]).replace('class="tt"', 'class="tt cp"')
nota_omit = ""
if omit:
    co = collections.Counter(i["rot"] for i in omit)
    nota_omit = f'<p style="font-size:9.5pt;color:{d.CINZA};margin:0">Mostrados {len(esc)} de {NIT} itens (primeiro o recorte do cliente, depois divergências e vistas). Os outros {len(omit)}, sem divergência nem vista: ' + E("; ".join(f"{r} ({n})" for r, n in co.most_common())) + ".</p>"
if EMP and RC.ativo:
    if NREC:
        rec_its = [i for i in ITS if RC.no_recorte(i)]
        cxr = f'<b>Recorte do cliente ({E(RC.curto)}):</b> {pl_item(NREC)} no mês: ' + "; ".join(f'{E(i["sess"])}, item {E(str(i["item"]))} ({E(i["rot"])})' for i in rec_its[:3]) + ("." if NREC <= 3 else f" e mais {NREC - 3}.")
    else:
        ult = RC.ultimos(c, f"{MES}-01", 1)
        ref = (f'item {E(str(ult[0]["item"]))} da {E(T.rotulo_sessao(AG, ult[0]["numero"], ult[0]["data"]))} ({T.fmtd(ult[0]["data"])}), {lk(ult[0])}: {E(PV.corte_limpo(re.sub(chr(10), " ", ult[0]["assunto"] or ""), 50))}' if ult else f"não localizado na base de {NAG} até {ULT_FMT}.")
        cxr = f'<b>Recorte do cliente ({E(RC.curto)}):</b> sem item com {E(NENT or "o cliente")} como parte em {E(mes_nome)}. Último: {ref}'
else: cxr = ""
sess_tab = d.tabela(["Sessão", "Itens", "Decid.", "Vista ou retirada"], [[E(f"{T.fmtd(a)} · {n}"), len(por_data[a]), sum(1 for i in por_data[a] if i["dec"]), sum(1 for i in por_data[a] if not i["dec"])] for a, n in sessoes], ["46%", "12%", "16%", "26%"]).replace('class="tt"', 'class="tt cp"')
col1 = f'<div class="tmb"><h3>Decididos ({NDEC})</h3>{b_dec}</div>' if NDEC else '<div></div>'
col2 = f'<div class="tmb">' + (f'<h3>Sem decisão ({sum(cont_sem.values())})</h3>{b_sem}' if b_sem else "") + (f'<div class="cx" style="margin-top:.08in">{cxr}</div>' if cxr else "") + '</div>'
col3 = f'<div><h3>Por sessão</h3>{sess_tab}</div>'
S.append(d.tecnica("02 · Resultado", "Como terminaram os itens do mês", f'<div class="c3">{col1}{col2}{col3}</div><h3>Itens, do mais recente ao mais antigo</h3>{tab}{nota_omit}', AG,
    "Resultado conforme a ata da sessão. Vista, retirada e adiamento não são decisão e ficam fora das contagens de decisão e de divergência. " + ("● item do recorte do cliente. " if NREC else "") + LEG_O + RODAPE_BASE))

# ------------------------------------------------------------------ 03 · quem relatou e como votou
pessoas = set(v["diretor"] for v in VOTOS) | {r for r in REL.values() if r and r in {x["diretor"] for x in MAND}}
ORD = P.ordem(pessoas)
CORES = {"relatou": d.AZUL, "acompanhou": d.AZUL2, "divergiu": d.LILAS, "vista": "#8C969C", "outro": d.NEVOA}
rows3 = []
for n in ORD:
    vs = [v for v in VOTOS if v["diretor"] == n]; r = PV.resumo(vs)
    rel_i = [i for i in ITS if i["rel"] == n and i["cls"] != "retirado"]
    rel_venc = sum(1 for i in rel_i if any(v["diretor"] == n for v in i["rv"]))
    nv = len(vs); outro = sum(1 for v in vs if v["b"] in ("outro", "retirada"))
    tc = collections.Counter(T.rotulo_tema(t) for i in rel_i for t in i["temas"])
    temas_rel = ", ".join(f"{t} ({k})" for t, k in sorted(tc.items(), key=lambda kv: (-kv[1], kv[0]))[:2]) or "—"
    base = r["base_pos"]
    seg = [("relatou", len(rel_i)), ("acompanhou", r["acompanhou"]), ("divergiu", r["divergiu"]), ("vista", r["vista"]), ("outro", outro)]
    ssum = sum(k for _, k in seg) or 1
    bar3 = '<div class="sk">' + "".join(f'<i style="width:{100 * k / ssum:.1f}%;background:{CORES[b]}"></i>' for b, k in seg if k) + "</div>"
    mand = P._no_mes(n) or {}
    cargo = P.cargo(n) + (f" · mandato até {T.mm_aaaa(T._fim(mand))}" if P.ex(n) and T._fim(mand) != "9999" else "")
    rows3.append([f'<div class="pc"><span class="ib">{E(P.iniciais(n))}</span><div><b class="nn">{E(n)}</b><span class="cg">{E(cargo)}</span></div></div>',
                  str(nv), f'{len(rel_i)}' + (f" ({rel_venc} vencido)" if rel_venc else ""), (f"{r['acomp_dec']} de {base}" if base else "—"), (f"{r['div_dec']} de {base}" if base else "—"),
                  str(r["vista"]), str(outro), bar3, E(temas_rel)])
n_rel_v = sum(1 for v in VOTOS if v["b"] == "relatou"); n_ac = sum(1 for v in VOTOS if v["b"] == "acompanhou")
leg3 = d.legenda_visual((len(VOTOS), "registros de voto no mês (n)"), [(n_rel_v, "votos do relator no próprio item"), (n_ac, "acompanharam o relator"), (len(VOTOS) - n_rel_v - n_ac, "divergiram, vista ou sem voto")],
                        [tx(len(ORD), "diretor(a) com voto ou relatoria", "diretores com voto ou relatoria"), "n baixo: menos de 20 itens por diretor no mês"])
legc = "".join(f'<span class="lg"><i style="background:{CORES[b]}"></i>{t}</span>' for b, t in (("relatou", "relatou"), ("acompanhou", "acompanhou"), ("divergiu", "divergiu ou vencido"), ("vista", "vista"), ("outro", "sem voto registrado")))
tab3 = d.tabela(["Diretor(a)", "Itens (n)", "Relatou", "Acompanhou o relator", "Divergiu ou vencido", "Vista", "Sem voto", "Distribuição", "Temas que relatou"], rows3, ["28%", "7%", "9%", "10%", "10%", "5%", "6%", "10%", "15%"]).replace('class="tt"', 'class="tt cp"')
sem_linha = [i for i in ITS if i["rel"] and i["rel"] not in {v["diretor"] for v in POR.get(i["id"], [])}]
vnc = [(v, i) for i in ITS for v in POR.get(i["id"], []) if v["b"] == "outro" and v["categoria"] == "vista"]
nota3 = "".join(f'<p style="font-size:9.5pt;color:{d.CINZA};margin:.04in 0 0">{t}</p>' for t in (
    ("Relatoria sem linha de voto do relator na sessão: " + E("; ".join(f"{i['rel']} (item {i['item']}, {i['sess']})" for i in sem_linha)) + ".") if sem_linha else "",
    ("Em «Sem voto» entra vista com autoria não confirmada pela ata: " + E("; ".join(f"{v['diretor']} (item {i['item']}, {i['sess']})" for v, i in vnc)) + ".") if vnc else "") if t)
S.append(d.tecnica("03 · Diretoria", "Quem relatou e como votou cada diretor", leg3 + tab3 + f'<div style="margin-top:.02in">{legc}</div>' + nota3, AG,
    "Relatou = relator do item na ata. Acompanhou e divergiu: x de y itens decididos em que não foi relator(a); vista não é divergência. Diretor-Geral primeiro; substitutos e ex-diretores marcados. " + RODAPE_BASE))

# ------------------------------------------------------------------ 04 · divergências, vencidos e vistas
rv_n = sum(1 for i in ITS if i["rv"]); dv_votos = sum(len(i["dv"]) for i in ITS)
chips4 = [(f"{len(DIVI)} de {NDEC}" if NDEC else "—", "itens decididos com voto divergente ou vencido")] + ([(dv_votos, "votos divergentes ou vencidos nesses itens")] if DIVI else []) + ([(rv_n, "itens com o relator vencido")] if rv_n else []) + [(len(VISTA), "itens com vista concedida")]
chips4 = '<div class="chips" style="margin-top:.02in">' + "".join(f'<span class="chip"><b>{E(str(a))}</b> {E(t if str(a) != "1" else t.replace("itens", "item").replace("votos", "voto").replace("sessões", "sessão"))}</span>' for a, t in chips4) + "</div>"
SELEC = [i for i in ITS if i["div"] or i["cls"] == "vista" or i["vs"]]
CAP4 = 7
def cel_div(i):
    nm = [f"{NM(v['diretor'])} (relatoria vencida)" for v in i["rv"]] + [f"{NM(v['diretor'])} ({E(T.rot_voto(v))})" for v in i["dv"]]
    return "; ".join(nm) if nm else "—"
def cel_vista(i):
    if not i["vs"] and i["cls"] != "vista": return "—"
    if not i["vs"]: return "autoria não confirmada pela ata"
    return "; ".join(f"{NM(v['diretor'])} ({E(T.rot_voto(v))})" for v in i["vs"])
rows4 = [[f"{marca_rec(i)}{E(i['sess'])} · {E(str(i['item']))} {lk(i, '▶')}", E(txt_item(i, 70)), nome_rel(i), E(i["rot"]), cel_div(i), cel_vista(i)] for i in SELEC[:CAP4]]
if rows4:
    tab4 = d.tabela(["Sessão · item", "Assunto", "Relator(a)", "Resultado", "Divergiu ou vencido", "Vista"], rows4, ["15%", "24%", "14%", "10%", "19%", "18%"]).replace('class="tt"', 'class="tt cp"')
    tab4 += (f'<p style="font-size:9.5pt;color:{d.CINZA};margin:0">Mostrados {CAP4} de {len(SELEC)} itens com divergência ou vista.</p>' if len(SELEC) > CAP4 else "")
else:
    tab4 = f'<div class="cx">Entre os {pl_item(NDEC)} decididos em {E(mes_nome)}, {"nenhum teve" if NDEC else "não houve"} voto divergente ou vencido, e não houve vista na base. Cada item vale pelo próprio resultado na sessão.</div>'
CTX = T.contexto(c, CANON, MES, 12)
mnome = lambda m: f"{T.MESES[int(m[5:7]) - 1][:3]}/{m[2:4]}"
def chart(chave, titulo, den, alt=0.42):
    mx = max([x[chave] for x in CTX] + [1]); H = alt * 96
    cols = "".join(f'<div class="mc{" cur" if x["mes"] == MES else ""}"><b>{x[chave]}</b><i style="height:{max(2, H * x[chave] / mx):.0f}px"></i></div>' for x in CTX)
    rotc = "".join(f'<div>{mnome(x["mes"])}<small>{x[chave]} de {x[den]}</small></div>' for x in CTX)
    return f'<h3>{titulo}</h3><div class="mcs">{cols}</div><div class="mcl">{rotc}</div>'
bloco_ctx = chart("div", "Itens decididos com divergência ou vencido, mês a mês (mais recente à esquerda; embaixo: x de y decididos)", "dec")
if len(rows4) <= 3: bloco_ctx += chart("vista", "Itens com vista concedida, mês a mês (embaixo: x de y itens do mês)", "itens", 0.34)
S.append(d.tecnica("04 · Divergências e vistas", "Divergências, votos vencidos e vistas do mês", chips4 + tab4 + bloco_ctx, AG,
    "Divergência = item decidido com voto vencido ou divergente, ou com o relator vencido; vista, retirada e adiamento não contam. n baixo: poucos itens decididos por mês. " + LEG_O + RODAPE_BASE))

# ------------------------------------------------------------------ 05 · falas no minuto
def _score(v, i, cue, f):
    sc = (60 if RC.no_recorte(i) else (30 if RC.papel(i) in ("citada", "tema") else 0)) + {"divergiu": 50, "pediu vista": 45, "voto-vista": 40, "relatou": 0}[cue] + min(len(f), 220) / 10
    if re.match(r"(Diante do exposto|Eh,? )", f) or re.search(r"\b(\w{2,}) \1\b", f): sc -= 18  # abertura de rotina e gagueira da legenda
    if len(f) < 70: sc -= 25
    return sc
def candidatas(its, votos, extra=0):
    out = []
    idx = {i["id"]: i for i in its}
    for v in votos:
        cue = T.cue_do_voto(v)
        i = idx.get(v["item_id"])
        if not cue or i is None: continue
        f = T.fala_propria(v, cue, 250)
        if not f or (re.match(r"Diante do exposto", f) and len(f) < 90): continue  # fórmula de abertura sem conteúdo
        i.setdefault("sess", T.rotulo_sessao(AG, i["numero"], i["data"]))
        out.append((_score(v, i, cue, f) + extra, v, i, cue, f))
    return out
NF = 8
cand = candidatas(ITS, VOTOS, 1000)
if len(cand) < 5:  # mês com poucas falas de posição declarada: completa com os meses anteriores (datas à vista em cada fala)
    for m in T.meses_com_item(c, MES, 6)[1:]:
        its_m, _ = T.carregar_itens(c, m); votos_m, _, _ = T.classificar(c, its_m, m, CANON)
        cand += candidatas(its_m, votos_m)
cand.sort(key=lambda x: -x[0])
def _altura(qs):
    """Altura estimada (pol) da grade de 2 colunas: por linha, a maior fala + a linha de fonte."""
    h = [math.ceil(len(f) / 70) * 0.19 + 0.58 for _, _, _, f in qs]
    return sum(max(h[k:k + 2]) for k in range(0, len(h), 2))
esc5, cd, ci = [], collections.Counter(), collections.Counter()
for sc, v, i, cue, f in cand:
    if cd[v["diretor"]] >= 2 or ci[i["id"]] >= 2 or len(esc5) >= NF: continue
    novo = sorted(esc5 + [(v, i, cue, f)], key=lambda x: (x[1]["data"][:10], x[1]["id"]), reverse=True)
    if _altura(novo) > 4.7: continue  # não cabe na página: tenta uma fala mais curta
    cd[v["diretor"]] += 1; ci[i["id"]] += 1; esc5 = novo
blocos5 = []
for v, i, cue, f in esc5:
    quem = f"{v['diretor']}, {P.cargo(v['diretor']).lower()}"
    onde = f"{i['sess']}, item {i['item']}, {T.fmtd(i['data'])}: {T.rot_voto(v)}. Assunto: {PV.corte_limpo(re.sub(chr(10), ' ', i['assunto'] or ''), 70)}"
    blocos5.append(d.citacao(f, quem, onde, PV.link(v)))
n_mes_f = sum(1 for v, i, cue, f in esc5 if i["data"].startswith(MES)); n_rec_f = sum(1 for v, i, cue, f in esc5 if i["data"].startswith(MES) and RC.no_recorte(i))
if len(blocos5) >= 2:
    corpo5 = f'<div class="q2">{"".join(blocos5)}</div>'
else:
    corpo5 = f'<div class="cx">Fala literal de diretor com posição declarada não localizada nos itens de {E(mes_nome)} (nem nos cinco meses anteriores) na transcrição até {HOJE_FMT}; para ver os votos item a item use a página 03 e abra o vídeo no minuto do item.</div>'
orig5 = ("" if not esc5 else (f"{n_mes_f} de {len(esc5)} falas são de {mes_nome}; as outras são de meses anteriores (o mês teve poucas falas com posição declarada). " if n_mes_f < len(esc5) else "")
         + ("" if not EMP else (f"{n_rec_f} de {n_mes_f} falas do mês são de itens do recorte do cliente. " if NREC else "O recorte do cliente não teve item no mês: as falas vêm de outros itens da pauta. ")))
S.append(d.tecnica("05 · Falas", "O que os diretores disseram ao votar, no minuto", corpo5, AG,
    "Fala do próprio diretor, no minuto em que declarou relato, vista ou divergência; mais recentes primeiro. " + orig5 + RODAPE_BASE))

# ------------------------------------------------------------------ 06 · cobertura
leg6 = d.legenda_visual((COB["total"], f"sessões de diretoria em {mes_nome}"), [(NS, "analisadas: itens, votos e falas na base"), (len(COB["sem_texto"]), "no canal, sem texto: não analisadas"), (len(COB["sem_registro"]), "no calendário oficial, sem vídeo na base")],
                        [f"base de {NAG}: {T.fmtd(PRIM)} a {ULT_FMT}", f"{tx(NIT, 'item', 'itens')} e {tx(len(VOTOS), 'registro', 'registros')} de voto no mês"])
rows6 = []
for sx in COB["sessoes"]:
    its = por_data.get(sx["data"], [])
    vid = its[0]["video_id"] if its else None
    rows6.append((sx["data"], [E(T.fmtd(sx["data"])), E(sx["rotulo"]), "analisada", sx["itens"], sx["decididos"], sx["sem_decisao"], (f'<a href="https://www.youtube.com/watch?v={vid}">▶ vídeo</a>' if vid else "—")]))
for x in COB["sem_texto"]:
    rows6.append((x["data"] or "0", [E(T.fmtd(x["data"]) if x["data"] else "—"), E(PV.corte_limpo(x["titulo"], 46)), "no canal, sem texto", "—", "—", "—", f'<a href="https://www.youtube.com/watch?v={x["id"]}">▶ vídeo</a>']))
def rot_cal(x):
    r = T.rotulo_sessao(AG, x["reuniao"], x["data"]) if x["reuniao"] else ""
    return r if re.search(r"\d", r) else f"{r or x['tipo'] or 'reunião'}, nº não informado"
for x in COB["sem_registro"]:
    rows6.append((x["data"], [E(T.fmtd(x["data"])), E(rot_cal(x)), "só no calendário oficial", "—", "—", "—", "—"]))
tab6 = d.tabela(["Data", "Sessão", "Situação na base", "Itens", "Decididos", "Vista ou retirada", "Vídeo"], [r for _, r in sorted(rows6, key=lambda t: t[0], reverse=True)], ["12%", "28%", "20%", "9%", "11%", "12%", "8%"]).replace('class="tt"', 'class="tt cp"')
fal = []
for x in COB["sem_registro"]:
    fal.append(f"<li><b>Sessão de {T.fmtd(x['data'])}</b> ({E(rot_cal(x))}): consta no calendário oficial da {NAG} e não foi localizada no canal do YouTube até {HOJE_FMT}; fica fora das contagens. Para incluí-la: conferir se foi transmitida (reunião virtual não tem vídeo) e, havendo vídeo, rodar a coleta no Mac e a análise.</li>")
for x in COB["sem_texto"]:
    fal.append(f"<li><b>Vídeo de {T.fmtd(x['data']) if x['data'] else 'data não informada'}</b> ({E(PV.corte_limpo(x['titulo'], 60))}): no canal, sem legenda baixada; não analisado. Para incluí-lo: coleta no Mac com Whisper.</li>")
if COB["repetidos"]:
    fal.append(f"<li>{tx(COB['repetidos'], 'vídeo do canal', 'vídeos do canal')} na mesma data de uma sessão já lida (parte ou repetição), sem texto próprio: a sessão já está na base e não conta duas vezes.</li>")
q = T.qualidade(AG)
try:
    import qualidade_lib as QL
    parc = sorted(QL.clipes_sem_analise(AG).items())
except Exception: parc = []
fal.append(f"<li><b>Conferência cega (amostra sem ver a base):</b> {E(q) if q else 'não há conferência cega registrada para esta agência até ' + HOJE_FMT + '; as contagens valem como leitura da análise, não como auditoria externa'}. Mede consistência, não verdade absoluta.</li>")
fal.append(f"<li><b>Período da base:</b> primeira sessão em {T.fmtd(PRIM)}, última em {ULT_FMT}" + (f"; anos com análise parcial (clipes por item ainda sem análise): {', '.join(a for a, _ in parc)}" if parc else "") + ". Itens votados em bloco e processos sigilosos ficam fora.</li>")
fal.append("<li><b>Limites dos números:</b> n baixo (menos de 20) em quase todos os quadros, porque um mês tem poucas sessões: descrevem o mês, não indicam padrão." + (f" Recorte do cliente ({E(RC.curto)}) por entidade e tema: item «citada» ou «mesmo tema» leva ○ e não conta como item do cliente." if EMP else "") + "</li>")
S.append(d.tecnica("06 · Cobertura", "Cobertura desta análise", leg6 + tab6 + f'<ul class="arr tc">{"".join(fal)}</ul>', AG,
    f"Sessão = reunião de diretoria (um vídeo pode ser parte de uma sessão; duas gravações da mesma sessão contam uma vez). Fontes: transcrição do canal oficial e calendário oficial, verificados em {HOJE_FMT}. " + RODAPE_BASE))

print(d.documento(S, f"Temas do mês · {NAG}", f"{OUT}/temas_mes_{AG}_{MES}"))
