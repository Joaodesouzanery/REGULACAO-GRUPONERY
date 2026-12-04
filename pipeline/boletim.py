"""Boletim mensal da agência (pacote «cliente completo», docs/PACOTE_CLIENTE_SPEC.md): 7 páginas no padrão de pipeline/design.py.
capa com KPIs · 01 o mês em números e as decisões por tema · 02 divergências e vistas · 03 quem relatou · 04 empresas em pauta e diretoria (vagas, mandatos, ato do DOU) ·
05 o que esperar (calendário, pauta, itens que podem voltar; inferência com histórico) · 06 cobertura (legenda visual).
Uso: python3 pipeline/boletim.py <ag> AAAA-MM [saida_dir] [--marca iris|circle|nery] [--empresa <pasta>/empresa.json]
Sem saida_dir: agencias/<ag>/boletins. Com <pasta> que tenha empresa.json (pacote_demo.sh), o recorte do cliente é só uma lente (● nos itens do cliente); o boletim cobre a agência inteira.
Agnóstico de agência: setor, nome e foto vêm de design.SETOR_AG / NOME_AG e do empresa.json (foto_capa, setor); nenhum número fixo: tudo vem da base.
Rótulo de desfecho só por desfecho.rotulo_item; vista, retirada e adiamento não são decisão. Bibliotecas: pacote_temas.py (itens, votos, cobertura), pacote_votos.py, pacote_mandatos.py, pacote_boletim.py.
Saída: <saida_dir>/boletim_<ag>_<AAAA-MM>.pdf e .html. Depois do uso por runpy (boletim_cliente.py) ficam as globais c, yt, R, IT, VT, delib, n_div, n_vista, n_ret, temas, rel, ent, vac, venc, board."""
import sys, os, re, json, math, datetime, collections, statistics
_AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _AQUI)
_ROOT = os.path.dirname(_AQUI)
arg = lambda k, x=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv and sys.argv.index(k) + 1 < len(sys.argv) else x
_pos, _skip = [], False
for _a in sys.argv[1:]:
    if _skip: _skip = False; continue
    if _a in ("--marca", "--empresa", "--logo"): _skip = True; continue
    if not _a.startswith("--"): _pos.append(_a)
if len(_pos) < 2 or not re.match(r"^\d{4}-\d{2}$", _pos[1]): sys.exit(__doc__)
AG, MES0 = _pos[0].lower(), _pos[1]
OUT = os.path.abspath(_pos[2]) if len(_pos) > 2 else os.path.join(_ROOT, "agencias", AG, "boletins")
_EMP_P = os.path.abspath(arg("--empresa")) if arg("--empresa") else os.path.join(OUT, "empresa.json")
os.chdir(_ROOT)  # bancos, dados e docs/marca são relativos à raiz do repositório
import design as d, desfecho as DF, mapa_tema, pdf_leve, pacote_temas as T, pacote_votos as PV, pacote_boletim as B
E = d.E; os.makedirs(OUT, exist_ok=True)
d.MARCA = arg("--marca") or d.MARCA
EMP = json.load(open(_EMP_P, encoding="utf-8")) if os.path.exists(_EMP_P) else None
if EMP: EMP["nome"] = re.sub(r"\s*\(DEMONSTRA[CÇ][AÃ]O\)", "", EMP.get("nome", "")).strip()
NENT = EMP["nome"].split("(")[0].strip() if EMP and EMP.get("nome") else None
SETOR = (EMP or {}).get("setor") or d.SETOR_AG.get(AG)
if not SETOR: sys.exit(f"Agência {AG} sem setor: acrescente em design.SETOR_AG ou o campo «setor» no empresa.json (sem fallback fixo).")
if EMP and EMP.get("foto_capa") and os.path.exists(EMP["foto_capa"]): os.environ.setdefault("FOTO_CAPA", EMP["foto_capa"])
KIT = d.kit(SETOR); NAG = d.NOME_AG.get(AG, AG.upper())
_lg = arg("--logo") or (EMP or {}).get("logo")
LOGO = _lg if _lg and os.path.exists(_lg) else None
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
DIVI = [i for i in ITS if i["div"]]
TEMAS = collections.defaultdict(list)
for i in ITS:
    for t in i["temas"]: TEMAS[t].append(i)
RANK = sorted(TEMAS.items(), key=lambda kv: (-len(kv[1]), T.rotulo_tema(kv[0])))
mes_nome = T.mes_extenso(MES); ULT_FMT = T.fmtd(ULT); HOJE = T.HOJE; HOJE_FMT = T.fmtd(HOJE.isoformat())
dtm = lambda x: datetime.date.fromisoformat(x[:10])
sessoes = sorted({(i["data"][:10], i["sess"]) for i in ITS}, reverse=True)
por_data = collections.defaultdict(list)
for i in ITS: por_data[i["data"][:10]].append(i)
COB = T.cobertura_mes(c, AG, D, MES, por_data)
NS = len(COB["sessoes"])
tx = lambda n, s, p: f"{n} {s if n == 1 else p}"
NM = lambda n: f'<span class="nn">{E(n)}</span>'  # nome inteiro numa linha só (a marca de ex-diretor/substituto entra por pdf_leve)
EVT = [dict(r) for r in c.execute("select video_id, tipo, titulo, data from eventos where data like ? order by data desc", (MES + "%",))]
# votação em bloco (fora dos itens) e retiradas dentro do bloco
def _ret_bloco(b):
    m = re.search(r"\b(?:o|os)\s+(\d+(?:\s*(?:,|e)\s*\d+)*)\s+retirad", b["assunto"] or "", re.I)
    return len(re.findall(r"\d+", m.group(1))) if m else 0
N_RET_BLOCO = sum(_ret_bloco(b) for b in BLOCOS)
lk = lambda i, rot="▶ item": f'<a href="{mapa_tema.link(i["video_id"], i["ts"])}">{rot}</a>'
def txt_item(i, n=62): return PV.corte_limpo(re.sub(r"\s+", " ", i["assunto"] or "").strip(), n)
def marca_rec(i):
    s, _ = RC.marca(i); return f'<span class="mk">{s}</span> ' if s == "●" else (f'<span class="mo">{s}</span> ' if s else "")
def nome_rel(i): return NM(i["rel"]) if i["rel"] else E(re.sub(r"[()]", "", (i["relator"] or "").strip()) or "relator não identificado")
HAS_O = any(RC.marca(i)[0] == "○" for i in ITS)
HAS_M = any(RC.no_recorte(i) for i in ITS)
LEG_REC = (f"● item do recorte de {NENT}. " if (EMP and RC.ativo and HAS_M) else "") + (f"○ {NENT} citada, ou mesmo tema com outra parte: não conta como item do cliente. " if (EMP and RC.ativo and HAS_O) else "")
RODAPE_BASE = f"Base {NAG} até a sessão de {ULT_FMT}; só fontes públicas. A legenda do YouTube é automática: nomes e números podem estar errados."

# ------------------------------------------------------------------ CSS local
d.CSS += f"""
.tec .tb h3{{font-size:11.5pt;margin:.12in 0 .07in}}
.bt .bb .br{{grid-template-columns:2.35in 1fr .35in 2.55in;gap:10px;margin:6px 0}}.bt .br i{{height:10px}}.bt .br span{{font-size:10.5pt}}.bt .br small{{font-size:9.5pt}}
.c2{{display:grid;grid-template-columns:6.9in 1fr;gap:.4in;align-items:start}}.c2b{{display:grid;grid-template-columns:5.0in 1fr;gap:.35in;align-items:start}}
.tt.cp td{{font-size:9.5pt;padding:3px 6px;line-height:1.3}}.tt.cp th{{font-size:9pt;padding:5px 6px}}.tt.cp{{margin-bottom:.08in}}
.pc{{display:flex;align-items:center;gap:.1in}}.ib{{display:inline-flex;align-items:center;justify-content:center;width:.36in;height:.36in;border-radius:50%;background:{d.NEVOA};color:{d.AZUL2};font-size:10pt;font-weight:500;flex:none}}
.pc b{{display:block;font-weight:500;font-size:10pt}}.pc .cg{{display:block;color:{d.CINZA};font-size:9.5pt;line-height:1.25}}
.sk{{display:flex;height:11px;width:100%;background:{d.NEVOA}}}.sk i{{display:block;height:100%}}.lg{{font-size:9.5pt;color:{d.CINZA};margin-right:.18in;white-space:nowrap}}.lg i{{display:inline-block;width:11px;height:9px;margin-right:5px}}
.cx{{border-left:3px solid {d.LILAS};background:{d.NEVOA};padding:.08in .14in;font-size:10pt;line-height:1.35}}.cx b{{color:{d.AZUL}}}.cx a,.tt a{{white-space:nowrap}}
.tc{{font-size:10.5pt;line-height:1.4}}.tc li{{margin:.03in 0}}.nn{{white-space:nowrap}}.mk{{color:{d.AZUL};font-weight:700}}.mo{{color:{d.CINZA}}}.chip b{{font-weight:600}}
.mcs{{display:flex;gap:.06in;align-items:flex-end;margin-top:.05in}}.mc{{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;border-bottom:1px solid {d.TINTA};padding-bottom:3px}}.mc b{{font-size:11pt;font-weight:500;color:{d.AZUL}}}.mc i{{display:block;width:55%;background:{d.AZUL2}}}.mc.cur i{{background:{d.AZUL}}}
.mcl{{display:flex;gap:.06in}}.mcl div{{flex:1;text-align:center;font-size:9.5pt;line-height:1.3}}.mcl small{{display:block;color:{d.CINZA};font-size:9pt}}
.ql{{font-size:9.5pt;line-height:1.35;font-style:italic}}.ql a{{font-style:normal;white-space:nowrap}}.qn{{font-style:normal;color:{d.CINZA};font-size:9pt;display:block}}
.sm3{{font-size:9.5pt;color:{d.CINZA};margin:0 0 .06in}}.ags2 .ag{{min-height:1.0in}}.ags2 .agt a{{white-space:nowrap}}
"""

# ------------------------------------------------------------------ capa
kpis = [(NS, tx(NS, "sessão de diretoria analisada no mês", "sessões de diretoria analisadas no mês")), (NIT, "itens votados no mês (votação em bloco fora)")]
kpis.append((f"{NDEC - len(DIVI)} de {NDEC}", "itens decididos sem voto divergente ou vencido") if NDEC else ("—", "nenhum item decidido: só vista, retirada ou adiamento"))
kpis.append((len(VISTA) + len(OUTROSD), "itens sem decisão: vista, retirada ou adiamento"))
sub = "Decisões por tema, divergências e vistas, relatorias, empresas em pauta, diretoria e o que esperar"
fina = (("Exemplo com dados públicos. " if EXEMPLO else "") + f"{tx(NS, 'sessão', 'sessões')} de diretoria analisada{'s' if NS != 1 else ''} em {mes_nome}; base até a sessão de {ULT_FMT}; só fontes públicas. Emitido em {HOJE_FMT}.")
S = [d.capa(KIT["capa"], "50% 55%", f"Boletim mensal · {NAG}", f"{NAG} em {mes_nome}", sub, fina, kpis, logo_cliente=LOGO)]

# ------------------------------------------------------------------ 01 · o mês em números e as decisões por tema
def det_tema(v):
    dec = sum(1 for i in v if i["dec"]); vs = sum(1 for i in v if i["cls"] == "vista"); dv = sum(1 for i in v if i["div"])
    p = [f"{dec} decidido{'s' if dec != 1 else ''}"] if dec else []
    if vs: p.append(f"{vs} com vista")
    if dv: p.append(f"{dv} com divergência")
    ot = len(v) - dec - vs
    if ot > 0: p.append(f"{ot} retirado{'s' if ot != 1 else ''} ou adiado{'s' if ot != 1 else ''}")
    return ", ".join(p) or "sem decisão"
chips = [f"base {NAG}: {tx(NS, 'sessão', 'sessões')} em {T.MESES[int(MES[5:7]) - 1]}, até {ULT_FMT}", f"{tx(len(RANK), 'tema', 'temas')} (um item pode ter vários)"]
if BLOCOS: chips.append(f"{tx(len(BLOCOS), 'votação em bloco', 'votações em bloco')} fora das contagens" + (f"; {tx(N_RET_BLOCO, 'retirado', 'retirados')} dentro do bloco" if N_RET_BLOCO else ""))
chips.append(f"{tx(len(EVT), 'evento público analisado', 'eventos públicos analisados')} no mês")
leg = d.legenda_visual((NIT, "itens votados no mês"), [(NDEC, "decididos"), (len(VISTA), "vista concedida"), (len(OUTROSD), "retirados, adiados ou sem deliberação")], chips)
TOP = RANK[:7]
bar = d.barras([(T.rotulo_tema(t), len(v), det_tema(v)) for t, v in TOP])
usados, casos = set(), []
for t, v in RANK:  # decisão mais recente de cada tema (itens já ordenados do mais recente ao mais antigo)
    if len(casos) >= 4: break
    i = next((x for x in v if x["id"] not in usados and x["dec"]), None)
    if i is None: continue
    usados.add(i["id"]); casos.append((t, i))
cx = "".join(f'<div style="border-top:1px solid {d.FIO};padding:.03in 0 .05in"><b style="font-size:10.5pt;color:{d.AZUL}">{E(T.rotulo_tema(t))}</b>'
             f'<div style="font-size:10pt;line-height:1.35">{marca_rec(i)}{E(i["sess"])}, item {E(str(i["item"]))}: {E(txt_item(i, 78))}</div>'
             f'<div style="font-size:9.5pt;color:{d.CINZA}">{E(i["rot"])} · {lk(i)} · relator(a) {nome_rel(i)}</div></div>' for t, i in casos) or '<div class="cx">Nenhum item decidido no mês: só vista, retirada ou adiamento.</div>'
rows_s = [[E(T.fmtd(a)), E(n), len(por_data[a]), sum(1 for i in por_data[a] if i["dec"]), sum(1 for i in por_data[a] if not i["dec"]), f'<a href="https://www.youtube.com/watch?v={por_data[a][0]["video_id"]}">▶ vídeo</a>'] for a, n in sessoes]
tab_s = d.tabela(["Data", "Sessão", "Itens", "Decididos", "Vista, retirada ou adiamento", "Vídeo"], rows_s, ["14%", "30%", "10%", "14%", "22%", "10%"]).replace('class="tt"', 'class="tt cp"')
bloco_txt = "".join(f'<div class="cx" style="margin-top:.06in"><b>Votação em bloco (fora dos {NIT} itens):</b> {E(PV.corte_limpo(re.sub(chr(10), " ", b["assunto"] or ""), 190))}. Resultado: {E(PV.corte_limpo(b["resultado"] or "", 70))}. {lk(b, "▶ bloco")}</div>' for b in BLOCOS[:1])
soma_t = sum(len(v) for v in TEMAS.values())
S.append(d.tecnica("01 · Mês e temas", f"{mes_nome[0].upper() + mes_nome[1:]} em números e as decisões por tema", leg
    + f'<div class="c2 bt"><div><h3>Itens por tema (n), com o resultado de cada um</h3>{bar}</div><div><h3>Decisão mais recente de cada tema</h3>{cx}</div></div>'
    + f'<h3>Por sessão (mais recente primeiro)</h3>{tab_s}{bloco_txt}', AG,
    f"{NIT} itens e {len(RANK)} temas (n baixo): as barras somam {soma_t} porque um item pode ter vários temas. Vista, retirada e adiamento não são decisão. " + LEG_REC + RODAPE_BASE))

# ------------------------------------------------------------------ 02 · divergências e vistas
rv_n = sum(1 for i in ITS if i["rv"]); dv_votos = sum(len(i["dv"]) for i in ITS)
chips4 = [(f"{len(DIVI)} de {NDEC}" if NDEC else "—", "itens decididos com voto divergente ou vencido")] + ([(dv_votos, "votos divergentes ou vencidos nesses itens")] if DIVI else []) + ([(rv_n, "itens com o relator vencido")] if rv_n else []) + [(len(VISTA), "itens com vista concedida")]
chips4 = '<div class="chips" style="margin-top:.02in">' + "".join(f'<span class="chip"><b>{E(str(a))}</b> {E(t if str(a) != "1" else t.replace("itens", "item").replace("votos", "voto"))}</span>' for a, t in chips4) + "</div>"
SELEC = [i for i in ITS if i["div"] or i["cls"] == "vista" or i["vs"]]
CAP4 = 6
def fala_do_item(i):
    """Primeira fala literal do próprio diretor (divergência, relatoria vencida ou vista) no minuto do voto; None se a transcrição não traz fala identificável."""
    for v in i["dv"] + i["rv"] + i["vs"]:
        cue = T.cue_do_voto(v)
        f = T.fala_propria(v, cue, 190) if cue else None
        if f: return v, f
    return None, None
def cel_div(i):
    nm = [f"{NM(v['diretor'])} (relatoria vencida)" for v in i["rv"]] + [f"{NM(v['diretor'])} ({E(T.rot_voto(v))})" for v in i["dv"]]
    return "; ".join(nm) if nm else "—"
def cel_vista(i):
    if not i["vs"] and i["cls"] != "vista": return "—"
    if not i["vs"]: return "autoria não confirmada pela ata"
    return "; ".join(f"{NM(v['diretor'])} ({E(T.rot_voto(v))})" for v in i["vs"])
def cel_fala(i):
    v, f = fala_do_item(i)
    if f: return f'<span class="qn">{E(v["diretor"])}, {E(T.rot_voto(v))}:</span><span class="ql">«{E(f)}» <a href="{PV.link(v)}">▶ minuto</a></span>'
    return f'a conferir na gravação (sem fala identificável do próprio diretor) · {lk(i, "▶ item")}'
rows4 = [[f"{marca_rec(i)}{E(i['sess'])} · {E(str(i['item']))}", E(txt_item(i, 66)), E(i["rot"]), cel_div(i), cel_vista(i), cel_fala(i)] for i in SELEC[:CAP4]]
CTX = T.contexto(c, CANON, MES, 12)
mnome = lambda m: f"{T.MESES[int(m[5:7]) - 1][:3]}/{m[2:4]}"
def chart(chave, titulo, den, alt=0.42):
    mx = max([x[chave] for x in CTX] + [1]); H = alt * 96
    cols = "".join(f'<div class="mc{" cur" if x["mes"] == MES else ""}"><b>{x[chave]}</b><i style="height:{max(2, H * x[chave] / mx):.0f}px"></i></div>' for x in CTX)
    rotc = "".join(f'<div>{mnome(x["mes"])}<small>{x[chave]} de {x[den]}</small></div>' for x in CTX)
    return f'<h3>{titulo}</h3><div class="mcs">{cols}</div><div class="mcl">{rotc}</div>'
if rows4:
    tab4 = d.tabela(["Sessão · item", "Assunto", "Resultado", "Divergiu ou vencido", "Vista", "Fala no minuto"], rows4, ["12%", "19%", "9%", "16%", "13%", "31%"]).replace('class="tt"', 'class="tt cp"')
    tab4 += (f'<p class="sm3">Mostrados {CAP4} de {len(SELEC)} itens com divergência ou vista, do mais recente ao mais antigo.</p>' if len(SELEC) > CAP4 else "")
else:
    tab4 = f'<div class="cx">Entre os {tx(NDEC, "item decidido", "itens decididos")} em {E(mes_nome)}, {"nenhum teve" if NDEC else "não houve"} voto divergente ou vencido, e não houve vista na base. Cada item vale pelo próprio resultado na sessão.</div>'
bloco_ctx = chart("div", "Itens decididos com divergência ou vencido, mês a mês (mais recente à esquerda; embaixo: x de y decididos)", "dec", 0.34 if len(rows4) > 3 else 0.42)
if len(rows4) <= 3: bloco_ctx += chart("vista", "Itens com vista concedida, mês a mês (embaixo: x de y itens do mês)", "itens", 0.34)
S.append(d.tecnica("02 · Divergências e vistas", "Divergências, votos vencidos e vistas do mês", chips4 + tab4 + bloco_ctx, AG,
    "Divergência = item decidido com voto vencido ou divergente, ou com o relator vencido; vista, retirada e adiamento não contam. A fala é do próprio diretor, no minuto do voto. n baixo: poucos itens decididos por mês. " + LEG_REC + RODAPE_BASE))

# ------------------------------------------------------------------ 03 · quem relatou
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
    res_rel = ", ".join(f"{rot} ({k})" for rot, k in collections.Counter(i["rot"] for i in rel_i).most_common(3)) or "—"
    base = r["base_pos"]
    seg = [("relatou", len(rel_i)), ("acompanhou", r["acompanhou"]), ("divergiu", r["divergiu"]), ("vista", r["vista"]), ("outro", outro)]
    ssum = sum(k for _, k in seg) or 1
    bar3 = '<div class="sk">' + "".join(f'<i style="width:{100 * k / ssum:.1f}%;background:{CORES[b]}"></i>' for b, k in seg if k) + "</div>"
    mand = P._no_mes(n) or {}
    cargo = P.cargo(n) + (f" · mandato até {T.mm_aaaa(T._fim(mand))}" if P.ex(n) and T._fim(mand) != "9999" else "")
    rows3.append([f'<div class="pc"><span class="ib">{E(P.iniciais(n))}</span><div><b class="nn">{E(n)}</b><span class="cg">{E(cargo)}</span></div></div>',
                  f'{len(rel_i)}' + (f" ({rel_venc} vencido)" if rel_venc else ""), E(res_rel), E(temas_rel), str(nv), (f"{r['acomp_dec']} de {base}" if base else "—"), (f"{r['div_dec']} de {base}" if base else "—"),
                  str(r["vista"]), bar3])
n_rel_v = sum(1 for v in VOTOS if v["b"] == "relatou"); n_ac = sum(1 for v in VOTOS if v["b"] == "acompanhou")
leg3 = d.legenda_visual((len(VOTOS), "registros de voto no mês (n)"), [(n_rel_v, "votos do relator no próprio item"), (n_ac, "acompanharam o relator"), (len(VOTOS) - n_rel_v - n_ac, "divergiram, vista ou sem voto")],
                        [tx(len(ORD), "diretor(a) com voto ou relatoria", "diretores com voto ou relatoria"), "n baixo: menos de 20 itens por diretor no mês"])
legc = "".join(f'<span class="lg"><i style="background:{CORES[b]}"></i>{t}</span>' for b, t in (("relatou", "relatou"), ("acompanhou", "acompanhou"), ("divergiu", "divergiu ou vencido"), ("vista", "vista"), ("outro", "sem voto registrado")))
tab3 = d.tabela(["Diretor(a)", "Relatou (itens)", "Resultado dos itens relatados", "Temas que relatou", "Registros de voto", "Acompanhou o relator", "Divergiu ou vencido", "Vista", "Distribuição"], rows3, ["20%", "8%", "19%", "17%", "7%", "9%", "9%", "5%", "6%"]).replace('class="tt"', 'class="tt cp"')
sem_linha = [i for i in ITS if i["rel"] and i["rel"] not in {v["diretor"] for v in POR.get(i["id"], [])}]
sem_rel = [i for i in ITS if not i["rel"]]
vnc = [(v, i) for i in ITS for v in POR.get(i["id"], []) if v["b"] == "outro" and v["categoria"] == "vista"]
nota3 = "".join(f'<p class="sm3" style="margin:.04in 0 0">{t}</p>' for t in (
    ("Relatoria sem linha de voto do relator na sessão: " + E("; ".join(f"{i['rel']} (item {i['item']}, {i['sess']})" for i in sem_linha)) + ".") if sem_linha else "",
    (f"{tx(len(sem_rel), 'item sem relator identificado', 'itens sem relator identificado')} na ata: " + E("; ".join(f"item {i['item']}, {i['sess']}" for i in sem_rel)) + ".") if sem_rel else "",
    ("Em «Sem voto» entra vista com autoria não confirmada pela ata: " + E("; ".join(f"{v['diretor']} (item {i['item']}, {i['sess']})" for v, i in vnc)) + ".") if vnc else "") if t)
S.append(d.tecnica("03 · Quem relatou", "Quem relatou e como votou cada diretor", leg3 + tab3 + f'<div style="margin-top:.02in">{legc}</div>' + nota3, AG,
    "Relatou = relator do item na ata (item retirado de pauta não conta). Acompanhou e divergiu: x de y itens decididos em que não foi relator(a); vista não é divergência. Diretor-Geral primeiro; substitutos e ex-diretores marcados. " + RODAPE_BASE))

# ------------------------------------------------------------------ 04 · empresas em pauta e diretoria
EMPR, ENTES = B.empresas(ITS)
lista_e = sorted(EMPR.items(), key=lambda kv: (-len(kv[1]), -max(dtm(i["data"]).toordinal() for i in kv[1]), kv[0]))
NE_MAX = 8
def cel_emp(its_):
    ult_ = sorted(its_, key=lambda i: (i["data"][:10], -T._ordem_item(i)), reverse=True)[0]
    return f'{E(ult_["sess"])} · {E(str(ult_["item"]))}', E(ult_["rot"]), lk(ult_, "▶")
rows_e = []
for nome, its_ in lista_e[:NE_MAX]:
    a, b_, l_ = cel_emp(its_)
    rows_e.append([E(nome), str(len(its_)), a, b_, l_])
tab_e = d.tabela(["Empresa ou grupo", "Itens", "Item mais recente", "Resultado", "Vídeo"], rows_e, ["33%", "8%", "27%", "22%", "10%"]).replace('class="tt"', 'class="tt cp"') if rows_e else '<div class="cx">Nenhuma empresa identificada no campo interessado dos itens do mês.</div>'
nota_e = f'<p class="sm3">{len(EMPR)} empresas ou grupos citados como interessados' + (f"; mostradas {NE_MAX}, as de mais itens e as mais recentes" if len(EMPR) > NE_MAX else "") + ". Quem só falou em sustentação oral e as superintendências da própria agência ficam de fora. Nomes vêm da ata e da legenda.</p>"
ente_txt = (f'<p class="sm3">Órgãos, associações e operadores citados: ' + E(", ".join(f"{k} ({v})" if v > 1 else k for k, v in sorted(ENTES.items(), key=lambda kv: (-kv[1], kv[0]))[:9])) + ".</p>") if ENTES else ""
if EMP and RC.ativo:
    NREC = sum(1 for i in ITS if RC.no_recorte(i))
    if NREC:
        rec_its = [i for i in ITS if RC.no_recorte(i)]
        cxr = f'<b>Recorte de {E(NENT or "o cliente")} ({E(RC.curto)}):</b> {tx(NREC, "item", "itens")} no mês: ' + "; ".join(f'{E(i["sess"])}, item {E(str(i["item"]))} ({E(i["rot"])}) {lk(i, "▶")}' for i in rec_its[:3]) + ("." if NREC <= 3 else f" e mais {NREC - 3}.")
    else:
        ult = RC.ultimos(c, f"{MES}-01", 1)
        ref = (f'item {E(str(ult[0]["item"]))} da {E(T.rotulo_sessao(AG, ult[0]["numero"], ult[0]["data"]))} ({T.fmtd(ult[0]["data"])}), {lk(ult[0], "▶ item")}: {E(PV.corte_limpo(re.sub(chr(10), " ", ult[0]["assunto"] or ""), 50))}' if ult else f"não localizado na base de {NAG} até {ULT_FMT}.")
        cxr = f'<b>Recorte de {E(NENT or "o cliente")} ({E(RC.curto)}):</b> sem item com {E(NENT or "o cliente")} como parte em {E(mes_nome)}. Último: {ref}'
    cxr = f'<div class="cx" style="margin-top:.06in">{cxr}</div>'
else: cxr = ""
col_e = f"<div><h3>Empresas em pauta</h3>{tab_e}{nota_e}{ente_txt}{cxr}</div>"
# diretoria: cadeiras (Diretor-Geral primeiro), vagas, mudanças do mês, mandatos que vencem
DIR = B.diretoria(AG, MES, HOJE)
DOU_CONF = max([str(x.get("dou_conferido") or "")[:10] for x in MAND] + [""])
fd = lambda s: T.fmtd(s) if s else "—"
ASTER = False
def linha_cadeira(cd):
    global ASTER
    tit, sub = cd["titular"], cd["substituto"]; oc = tit or sub
    if oc is None:
        return [E(cd["cadeira"]), '<b>vaga, sem ocupante em exercício na base</b>', "—"]
    ato = oc.get("ato") or {}
    ast = " *" if ato.get("incerto") else ""
    ASTER = ASTER or bool(ast)
    ato_h = (f'<a href="{ato["url"]}">{E(ato.get("label") or oc.get("decreto") or "ato a confirmar")}</a>' if ato.get("url") else E(ato.get("label") or oc.get("decreto") or "ato a confirmar")) + ast
    if tit and not sub:
        fim_ = oc.get("fim_legal")
        pap = f'<b>{E(oc["nome"])}</b><br>{E(re.sub(chr(32) + "[(].*", "", str(oc.get("cargo") or "titular")))}'
        mand_ = f'mandato {fd(oc.get("posse") or oc.get("inicio"))} a {fd(fim_)}' + (" (fim a confirmar)" if ato.get("fim_incerto") else "")
    else:  # cadeira sem titular, com substituto ou interino em exercício
        o2 = sub or oc
        ato = o2.get("ato") or {}; ast = " *" if ato.get("incerto") else ""
        ASTER = ASTER or bool(ast)
        ato_h = (f'<a href="{ato["url"]}">{E(ato.get("label") or o2.get("decreto") or "ato a confirmar")}</a>' if ato.get("url") else E(ato.get("label") or o2.get("decreto") or "ato a confirmar")) + ast
        ex_ = next((o for o in reversed(cd["ocupantes"]) if o is not o2 and (o.get("tipo") or "").lower().startswith("tit")), None)
        pap = f'<b>{E(o2["nome"])}</b><br>' + E(str(o2.get("tipo_curto") or o2.get("tipo") or "substituto").replace("cadeira sem titular", "sem titular"))
        mand_ = f'em exercício desde {fd(o2.get("posse") or o2.get("inicio"))}; limite de 180 dias ou posse do titular' + (f'. Cadeira de {E(ex_["nome"])}, mandato até {fd(ex_.get("saida") or ex_.get("fim_legal"))}' if ex_ else "")
    return [E(cd["cadeira"]), pap, f"{mand_}<br>{ato_h}"]
rows_d = [linha_cadeira(cd) for cd in DIR["cadeiras"]]
tab_d = d.tabela(["Cadeira", "Em exercício", "Mandato e ato do DOU"], rows_d, ["15%", "27%", "58%"]).replace('class="tt"', 'class="tt cp"')
vagas = [cd for cd in DIR["cadeiras"] if cd["vaga_desde"]]
vag_txt = ("; ".join(f'{E(cd["cadeira"])} sem titular desde {fd(cd["vaga_desde"])}' + (f' (em exercício: {NM(cd["substituto"]["nome"])})' if cd["substituto"] else "") for cd in vagas)) if vagas else "nenhuma cadeira sem titular"
mud = [f'entrou {NM(o["nome"])} ({E(str(o.get("tipo_curto") or o.get("tipo") or "titular").replace("cadeira sem titular desde", "substituto: cadeira sem titular desde"))}, {fd(o.get("posse") or o.get("inicio"))}, {E(cd)})' for cd, o in DIR["entradas"]] \
    + [f'saiu {NM(o["nome"])} ({fd(o.get("saida"))}, {E(cd)})' for cd, o in DIR["saidas"]]
mud_txt = "; ".join(mud) if mud else "sem mudança de ocupante registrada em mandatos.json no mês"
venc_txt = "; ".join(f'{NM(o["nome"])} ({E(cd)}), até {fd(o.get("fim_legal"))}' + (" *" if (o.get("ato") or {}).get("fim_incerto") else "") for cd, o in DIR["vencem"]) if DIR["vencem"] else "nenhum mandato de titular termina em até 120 dias depois do mês"
cx_d = f'<div class="cx" style="margin-top:.06in"><b>Vagas:</b> {vag_txt}.<br><b>Mudanças em {E(mes_nome)}:</b> {mud_txt}.<br><b>Mandatos que terminam em até 120 dias:</b> {venc_txt}.</div>'
col_d = f"<div><h3>Diretoria em exercício, por cadeira (Diretor-Geral primeiro)</h3>{tab_d}{cx_d}</div>"
S.append(d.tecnica("04 · Empresas e diretoria", "Empresas em pauta e a diretoria: vagas, mandatos e ato do DOU", f'<div class="c2b">{col_e}{col_d}</div>', AG,
    ("* ato citado por fonte secundária, sem link do DOU conferido, ou fim do mandato a confirmar (mandatos.json" + (f", DOU conferido até {T.fmtd(DOU_CONF)}" if DOU_CONF else "") + "). " if ASTER else "")
    + "Substituto: designação com limite de 180 dias ou posse do titular. " + LEG_REC + RODAPE_BASE))

# ------------------------------------------------------------------ 05 · o que esperar
PROX, FUT_CAL = B.proximas_reunioes(AG, D, f"{MES}-31", 3)
fim_mes = T.dt(MES, fim=True) if hasattr(T, "dt") else None
RET = B.retorno_vista(c, MES)
def transm(x):
    t = x.get("transmitida")
    return "transmitida: vídeo no canal (calendário oficial)" if t is True else ("sem transmissão: resultado só na ata" if t is False else "transmissão não informada no calendário")
def rot_reuniao(x):
    r = str(x.get("reuniao") or "").strip(); tp = str(x.get("tipo") or "").lower()
    if r.isdigit(): return (f"RD {r}" if AG == "anp" else f"{r}ª reunião") + (" (extraordinária)" if tp.startswith("extra") else "")
    return {"RPO": "RPO (reunião pública ordinária)", "RPE": "RPE (reunião pública extraordinária)"}.get(r, r or "reunião")
def card(x):
    dt_ = x["data"]; pas = dt_ < HOJE.isoformat(); hoje_ = dt_ == HOJE.isoformat()
    na_base = any(abs((dtm(dt_) - dtm(a)).days) <= 1 for a in {s[0] for s in [(r[0], 0) for r in c.execute("select substr(data,1,10) from reunioes")]})
    p = x.get("_pauta")
    st = ("hoje" if hoje_ else ("já ocorreu; " + ("na base" if na_base else "ainda não coletada na base")) if pas else "próxima reunião")
    pa = (f'pauta publicada em {T.fmtd(p["pauta_publicada_em"])}: {tx(len(B.itens_da_pauta(p)) or (p.get("itens") if isinstance(p.get("itens"), int) else 0), "item", "itens")}' if p and p.get("pauta_publicada_em") else ("pauta publicada" if p else "pauta não localizada até " + HOJE_FMT))
    pl = f' · <a href="{p["pauta"]}">▶ pauta</a>' if p and str(p.get("pauta") or "").startswith("http") else ""
    return (f'<div class="ag"><div class="agd">{E(T.fmtd(dt_)[:5])}{" · " + E(str(x["hora"])) if x.get("hora") else ""}</div><div class="agn">{E(rot_reuniao(x))}</div>'
            f'<div class="agf">● {E(st)}</div><div class="agt">{E(transm(x))}. {E(pa)}{pl}</div></div>')
cards = f'<div class="ags ags2">{"".join(card(x) for x in PROX)}</div>' if PROX else f'<div class="cx">Calendário oficial sem reunião depois de {E(mes_nome)}: não localizada em data/{AG}/calendario.json até {HOJE_FMT}. Para atualizar: rodar a checagem do dia 1 (skill calendario-agencias).</div>'
prox_fut = next((x for x in PROX if x["data"] >= HOJE.isoformat()), None)
pauta_fut = prox_fut.get("_pauta") if prox_fut else None
VOLTAM = [i for i in ITS if i["cls"] in ("vista", "retirado", "adiado")]
def situ(i):
    if not prox_fut: return "calendário sem reunião futura"
    if not pauta_fut: return f"pauta de {T.fmtd(prox_fut['data'])[:5]} não localizada até {HOJE_FMT}"
    n_ = B.pauta_tem(pauta_fut, i)
    return (f"consta na pauta de {T.fmtd(prox_fut['data'])[:5]}, item {E(n_)}" if n_ else f"não consta na pauta de {T.fmtd(prox_fut['data'])[:5]} (por número de processo)")
CAP5 = 6
rows5 = [[f"{marca_rec(i)}{E(i['sess'])} · {E(str(i['item']))} {lk(i, '▶')}", E(txt_item(i, 74)), E(i["rot"]), situ(i)] for i in VOLTAM[:CAP5]]
tab5 = (d.tabela(["Sessão · item", "Assunto", "Situação no mês", "Na próxima pauta publicada"], rows5, ["16%", "40%", "14%", "30%"]).replace('class="tt"', 'class="tt cp"')
        + (f'<p class="sm3">Mostrados {CAP5} de {len(VOLTAM)} itens, do mais recente ao mais antigo.</p>' if len(VOLTAM) > CAP5 else "")) if rows5 else '<div class="cx">Nenhum item do mês ficou com vista, retirada ou adiamento: nada previsto para voltar por esse motivo.</div>'
notas = []
if prox_fut:
    notas.append((0, 0, f"<b>{T.fmtd(prox_fut['data'])[:5]}</b>, {E(rot_reuniao(prox_fut))}: " + E(transm(prox_fut)) + (f"; fecha a pauta em {T.fmtd(prox_fut['fechamento_pauta']['data'])[:5]}" if isinstance(prox_fut.get("fechamento_pauta"), dict) and prox_fut["fechamento_pauta"].get("data") else "") + "."))
if prox_fut and not pauta_fut:
    notas.append((0, 0, f"Pauta da reunião de {T.fmtd(prox_fut['data'])[:5]}: não localizada na página oficial da {NAG} até {HOJE_FMT}. Fazer: rodar pipeline/pautas.py {AG} e regerar este boletim."))
elif pauta_fut:
    ia = B.itens_da_pauta(pauta_fut); n_pt = len(ia) or (pauta_fut["itens"] if isinstance(pauta_fut.get("itens"), int) else 0)
    notas.append((0, 0, f"Pauta publicada para {T.fmtd(prox_fut['data'])[:5]}: {tx(n_pt, 'item', 'itens')}" + (f', {sum(1 for i in VOLTAM if B.pauta_tem(pauta_fut, i))} deles vindos de vista, retirada ou adiamento do mês' if VOLTAM else "") + "."))
if DIR["vencem"]: notas.append((0, 0, "Mandato terminando em até 120 dias: " + "; ".join(f'{E(o["nome"])} ({E(cd)}), até {fd(o.get("fim_legal"))}' for cd, o in DIR["vencem"]) + "."))
if vagas: notas.append((0, 0, "Cadeira sem titular: " + "; ".join(f'{E(cd["cadeira"])} desde {fd(cd["vaga_desde"])}' for cd in vagas) + ". As decisões seguem com substituto ou interino."))
if RET["n"] >= 3:
    notas.append((0, 0, f"<b>Inferência (histórico da base):</b> desde 12/2023, {RET['n']} processos com vista tiveram decisão posterior localizada pelo número do processo; mediana de {RET['mediana']:.0f} dias (faixa de {RET['q1']:.0f} a {RET['q3']:.0f}). Outros {RET['sem_decisao']} com vista não têm decisão localizada na base (número lido diferente pela legenda ou decisão fora da base): vale como ordem de grandeza, não como prazo."))
else:
    notas.append((0, 0, f"<b>Inferência:</b> o histórico da base tem poucos processos com vista e decisão posterior localizada (n = {RET['n']}); sem estimativa de prazo de retorno."))
n5 = d.notas_box(notas, "O que observar")
S.append(d.tecnica("05 · O que esperar", "O que esperar: próximas reuniões e itens que podem voltar à pauta", cards + f'<h3>Itens do mês com vista, retirada ou adiamento</h3>{tab5}{n5}', AG,
    f"Calendário oficial e pautas publicadas coletados até {HOJE_FMT}; reunião posterior à base ainda não foi lida. Previsão é inferência a partir do histórico, não informação oficial. " + LEG_REC + RODAPE_BASE))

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
if EVT:
    fal.append(f"<li><b>Eventos públicos de {E(mes_nome)} analisados ({len(EVT)}):</b> " + "; ".join(f'{E(T.fmtd(e["data"]))}, {E(PV.corte_limpo(e["titulo"] or e["tipo"] or "evento", 70))} <a href=\"https://www.youtube.com/watch?v={e["video_id"]}\">▶ vídeo</a>' for e in EVT[:3]) + ". A maioria das audiências não tem fala de diretor; a análise cobre janelas do resumo, não a sessão inteira.</li>")
else:
    fal.append(f"<li><b>Eventos públicos (audiências, participativas, workshops):</b> nenhum evento de {E(mes_nome)} analisado na base da {NAG} até {HOJE_FMT}; não significa que não houve, e sim que não foi coletado ou analisado.</li>")
q = T.qualidade(AG)
try:
    import qualidade_lib as QL
    parc = sorted(QL.clipes_sem_analise(AG).items())
except Exception: parc = []
fal.append(f"<li><b>Conferência cega (amostra sem ver a base):</b> {E(q) if q else 'não há conferência cega registrada para esta agência até ' + HOJE_FMT + '; as contagens valem como leitura da análise, não como auditoria externa'}. Mede consistência, não verdade absoluta.</li>")
fal.append(f"<li><b>Período da base:</b> primeira sessão em {T.fmtd(PRIM)}, última em {ULT_FMT}" + (f"; anos com análise parcial (clipes por item ainda sem análise): {', '.join(a for a, _ in parc)}" if parc else "") + ". Processos sigilosos ficam fora; a votação em bloco conta à parte.</li>")
fal.append("<li><b>Limites dos números:</b> n baixo (menos de 20) em quase todos os quadros, porque um mês tem poucas sessões: descrevem o mês, não indicam padrão." + (f" Recorte do cliente ({E(RC.curto)}): item citada ou de mesmo tema leva ○ e não conta como item do cliente." if (EMP and RC.ativo and HAS_O) else "") + "</li>")
S.append(d.tecnica("06 · Cobertura", "Cobertura desta edição", leg6 + tab6 + f'<ul class="arr tc">{"".join(fal)}</ul>', AG,
    f"Sessão = reunião de diretoria (um vídeo pode ser parte de uma sessão; duas gravações da mesma sessão contam uma vez). Fontes: transcrição do canal oficial e calendário oficial, verificados em {HOJE_FMT}. " + RODAPE_BASE))

dst = d.documento(S, f"Boletim {NAG} {MES0}", f"{OUT}/boletim_{AG}_{MES0}")
print(dst, len(S), "páginas")

# ------------------------------------------------------------------ globais usadas por boletim_cliente.py (runpy), com a regra antiga (só dados; nada é impresso)
try:
    import previsao
    seg = lambda ts: sum(int(x) * 60 ** k for k, x in enumerate(reversed(re.findall(r"\d+", ts or "")[-3:])))
    yt = lambda vid, ts: f"https://www.youtube.com/watch?v={vid}&t={max(seg(ts) - 3, 0)}s"
    _ini = datetime.date(int(MES[:4]), int(MES[5:]), 1); _fim = (_ini + datetime.timedelta(days=32)).replace(day=1) - datetime.timedelta(days=1)
    R = c.execute("select * from reunioes where data between ? and ? order by data", (_ini.isoformat(), _fim.isoformat())).fetchall()
    _Q = ",".join("?" * len(R)) or "null"; _ids = [r["id"] for r in R]
    IT = c.execute(f"select i.*, r.numero, r.data, r.video_id from itens i join reunioes r on r.id=i.reuniao_id where i.reuniao_id in ({_Q}) order by r.data, i.id", _ids).fetchall()
    VT = c.execute(f"select v.*, i.assunto, i.item, i.resultado, r.numero, r.data, r.video_id from votos v join itens i on i.id=v.item_id join reunioes r on r.id=i.reuniao_id where i.reuniao_id in ({_Q})", _ids).fetchall()
    _res = lambda i: (i["resultado"] or "").lower()
    n_vista = sum("vista" in _res(i) for i in IT); n_ret = sum("retirad" in _res(i) for i in IT)
    delib = [i for i in IT if not any(k in _res(i) for k in ("vista", "retirad", "sigilo", "conhecimento"))]
    n_div = len(DIVI)
    temas = collections.Counter({t: len(v) for t, v in TEMAS.items()}); rel = collections.Counter(i["relator"] for i in IT if i["relator"])
    ent = collections.Counter({k: len(v) for k, v in EMPR.items()})
    vac = [v for v in json.load(open(f"{D}/vacancias.json")) if not v.get("fim")] if os.path.exists(f"{D}/vacancias.json") else []
    venc = [m for m in MAND if (m.get("fim_legal") or m.get("fim") or "") and _fim.isoformat() < (m.get("fim_legal") or m.get("fim")) <= (_fim + datetime.timedelta(days=120)).isoformat()]
    board = d.ordem_diretoria(previsao.colegiado_atual(c)[0], MAND)
except Exception as _e:  # só compatibilidade: o boletim já foi gerado
    print("aviso: globais de compatibilidade (boletim_cliente.py) não montadas:", _e, file=sys.stderr)
