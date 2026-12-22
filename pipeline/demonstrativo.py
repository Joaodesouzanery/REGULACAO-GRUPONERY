"""DEMONSTRATIVO DE INTELIGÊNCIA REGULATÓRIA — documento padrão de 6 páginas (16:9) para empresa nova (skill demonstrativo-regulatorio, comando /demo).
Uso: python3 pipeline/demonstrativo.py <slug> [--ag aneel] [--marca iris|circle|nery] [--exportar-secoes x.json | --importar-secoes x.json]
  duas agências: rode a 2ª com --exportar-secoes e a 1ª com --importar-secoes (empresa.json "por_agencia" e "paginas_extras").
  lê clientes/_prospeccao/<slug>/empresa.json (nome, aliases, agencias, logo, setor, foto_capa, regex_entidade, regex_tema, regex_excluir)
  grava clientes/_prospeccao/<slug>/demonstrativo/DEMO_<EMPRESA>_Demonstrativo.pdf (+ .html) — fora do git.
Páginas: 1 capa + 4 números · 2 Controle da diretoria (5 cadeiras: Diretoria-Geral, 2, 3, 4, 5) · 3 Diretoria em exercício ·
         4 Onde a empresa está hoje (Painel 01 decidiu · 02 em aberto · 03 a seguir) · 5 Desfechos, falas e calendário · 6 Cobertura e conferência.
Tudo aberto; só a PREVISÃO DE VOTO fica de fora. Rótulos factuais (desfecho.ROT_CURTO), nunca «a favor/contra a empresa». Links: diretores_lib.link_video/seg_link."""
import unicodedata
import sys, os, re, json, subprocess, datetime, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(RAIZ)
os.environ["MARCA_PARCEIRO"] = sys.argv[sys.argv.index("--marca") + 1] if "--marca" in sys.argv else "iris"  # antes do import: design.py lê a marca ao carregar
import previsao, design as d, desfecho as DF, recorte_entidade as RE, notas_cliente as nc, pacote_mandatos as pm
from diretores_lib import link_video, seg_link
E = d.E
arg = lambda k, dv=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else dv
SLUG = sys.argv[1]; HOJE = datetime.date.today()
PAST = f"clientes/_prospeccao/{SLUG}"; EMP = json.load(open(f"{PAST}/empresa.json", encoding="utf-8"))
AG = (arg("--ag") or (EMP.get("agencias") or ["aneel"])[0]).lower(); MARCA = arg("--marca") or "iris"
os.environ["MARCA_PARCEIRO"] = MARCA
EMP.update((EMP.get("por_agencia") or {}).get(AG, {}))   # chaves que valem só para uma agência (empresa em duas agências)
if MARCA in ("iris",): os.environ["LOGO_PARCEIRO_B"] = f"docs/marca/{MARCA}/logo_{MARCA}_branco.png"; os.environ["LOGO_PARCEIRO_P"] = f"docs/marca/{MARCA}/logo_{MARCA}_azul.png"
NOME = d.NOME_AG.get(AG, AG.upper()); SETOR = d.SETOR_AG.get(AG); D = "data" if AG == "antt" else f"data/{AG}"
nome_curto = re.sub(r"\s*\(DEMONSTRA[CÇ][AÃ]O\)", "", EMP["nome"]).split("(")[0].strip()
LOGO = EMP.get("logo") if EMP.get("logo") and os.path.exists(EMP["logo"]) else None
if EMP.get("foto_capa") and os.path.exists(EMP["foto_capa"]): os.environ["FOTO_CAPA"] = EMP["foto_capa"]
KIT = d.kit(EMP.get("setor") or SETOR)
fmtd = lambda s: datetime.date.fromisoformat(str(s)[:10]).strftime("%d/%m/%Y") if s and re.match(r"\d{4}-\d\d-\d\d", str(s)) else str(s or "—")
ld = lambda p, x: json.load(open(p, encoding="utf-8")) if os.path.exists(p) else x
c = previsao.conn(AG)
# ---- 1) páginas de diretoria vindas do gerador da diretoria (mesma fonte do Doc 1A: cadeiras em ordem fixa, atos do DOU, Diretor-Geral primeiro)
frag = f"{PAST}/demonstrativo/_frag.json"; os.makedirs(f"{PAST}/demonstrativo", exist_ok=True)
subprocess.run([sys.executable, "pipeline/relatorio_diretoria.py", AG, f"{PAST}/demonstrativo", "--fragmentos", frag], check=True, capture_output=True)
F = json.load(open(frag, encoding="utf-8")); d.CSS += F["css"]
import pdf_leve
_MAND = pm.carregar(AG)["mand"]
pdf_leve.EX_ANOS = {n: pm.anos(max([x for x in _MAND if x["diretor"] == n], key=lambda x: str(x.get("inicio") or ""))) for n in {x["diretor"] for x in _MAND} if " " in n}
def nome_rel(r):
    r = (r or "").strip()
    if not r or " " in r: return r
    for x in _MAND:
        if x["diretor"] == r or r.lower() in (x.get("nome_completo") or x["diretor"]).lower().split(): return x["diretor"] if " " in x["diretor"] else (x.get("nome_completo") or r)
    return r
# ---- 2) itens da empresa (recorte = mesma regra dos dossiês), do mais recente ao mais antigo
ITS = RE.itens(c, EMP)
if EMP.get("incluir_se_parte"):   # empresa nomeada como interessada (interveniente, anuente) entra mesmo sem o tema do recorte
    _ids = {i["id"] for i in ITS}; _rxe = RE.regras(EMP)[0]
    _extra = [r for r in c.execute("select i.*, r.numero, r.data, r.video_id from itens i join reunioes r on r.id=i.reuniao_id where r.data>='2018-01-01' and i.interessado is not null order by r.data, i.id")
              if r["id"] not in _ids and _rxe.search(RE.nucleo(r["interessado"]))]
    ITS = RE.dedup(sorted(ITS + _extra, key=lambda r: (r["data"], r["id"])))
SO_TEMA = False; PARTE = list(ITS)   # itens em que a entidade é parte (podem ser poucos)
if (not ITS or EMP.get("modo_tema")) and EMP.get("regex_tema"):   # empresa nunca é parte: o demo mostra o TEMA dela, rotulado «a empresa não é parte»
    _RXT = re.compile(EMP["regex_tema"], re.I); SO_TEMA = True
    ITS = [i for i in RE.itens(c, {"regex_entidade": ".*"}) if i["data"] >= EMP.get("tema_desde", "2023-01-01") and _RXT.search(i["assunto"] or "") and not (EMP.get("regex_tema_excluir") and re.search(EMP["regex_tema_excluir"], i["assunto"] or "", re.I))]
    _ids = {i["id"] for i in ITS}; ITS = sorted(ITS + [i for i in PARTE if i["id"] not in _ids], key=lambda r: (r["data"], r["id"]))
ITS = list(reversed(ITS))
NPL = (f"(a entidade é parte de {len(PARTE)} {'item' if len(PARTE) == 1 else 'itens'})" if PARTE else "(a empresa não é parte)")
if not ITS and not EMP.get("regex_tema"): sys.exit(f"Nenhum item da empresa em {AG}: confira regex_entidade/aliases em empresa.json")
PREP = {"de", "da", "do", "das", "dos", "e", "a", "o", "as", "os", "para", "por", "em", "na", "no", "nas", "nos", "com", "ao", "à", "que", "ou", "um", "uma", "sobre", "pela", "pelo", "via"}
CORR = ld(f"{D}/correcoes_legenda.json", {}) if "ld" in globals() else {}
def corta(t, n):
    """corta em palavra inteira, sem deixar parêntese aberto nem terminar em preposição/artigo; marca com «…»"""
    t = " ".join((t or "").split())
    for a_, b_ in CORR.items(): t = re.sub(rf"\b{re.escape(a_)}\b", b_, t)   # correção de legenda (exibição; transcrição intacta)
    if len(t) <= n: return t
    t = t[:n].rsplit(" ", 1)[0]
    if len(t.split()) > 6:  # prefere terminar em palavra comum (evita palavra truncada ou errada da legenda)
        while len(t.split()) > 6 and len(t.split()[-1]) < 7 and t.split()[-1].lower() not in PREP: t = t.rsplit(" ", 1)[0]
    if t.count("(") > t.count(")"): t = t[:t.rfind("(")]
    p = t.rstrip(",;:( ").split(" ")
    while len(p) > 1 and p[-1].lower() in PREP: p.pop()
    return " ".join(p).rstrip(",;:( ") + "…"
def classe(i): return DF.classe(i["resultado"])
def rot(i):
    r = DF.ROT_CURTO.get(classe(i), "Sem resultado registrado")
    if re.search(r"indefer|n[ãa]o conhecid|mantida a", i["resultado"] or "", re.I) and not re.search(r"parcial", i["resultado"] or "", re.I): return "Pedido indeferido"
    if classe(i) in ("unan", "maioria") and re.search(r"em vez de|com ajuste|abertura de consulta", i["resultado"] or "", re.I): return r + " com ajuste"
    return r
import difflib, unicodedata
_TR = {}
def _norm(t): return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode())).strip()
def achar_seg(vid, trecho):
    """segundo em que o trecho começa na transcrição (casamento ≥ 0,85) ou None"""
    if vid not in _TR:
        p = f"{D}/transcricoes/{vid}.json"; _TR[vid] = json.load(open(p)) if os.path.exists(p) else None
    seg = _TR[vid]
    if not seg: return None
    alvo = _norm(trecho)[:140]; pal = alvo.split()
    if len(pal) < 4: return None
    toks = [(w, s_["t"]) for s_ in seg for w in _norm(s_["x"]).split()]; melhor = (None, 0.0)
    for k, (w, t) in enumerate(toks):
        if w != pal[0]: continue
        r = difflib.SequenceMatcher(None, alvo, " ".join(x for x, _ in toks[k:k + len(pal) + 3])[:len(alvo) + 20]).ratio()
        if r > melhor[1]: melhor = (t, r)
    return int(melhor[0]) if melhor[1] >= .85 else None
def minuto(i, v=None):
    if v is not None and v["trecho"]:
        t = achar_seg(i["video_id"], v["trecho"])
        if t is not None: return link_video(i["video_id"], max(t - 2, 0))
    ts = (v["ts"] if v is not None and v["ts"] else i["ts"]); return link_video(i["video_id"], seg_link(ts))
RXE = RE.regras(EMP)[0]
def _w5(t): return set(re.findall(r"\w{5,}", (t or "").lower()))
def pontos(v, i):
    t = (v["trecho"] or "").strip()
    if not (70 <= len(t) <= 400) or re.match(r"(>>|obrigad|bom dia|boa tarde|senhor|então, senhor)", t, re.I): return -1
    if ">>" in t[:80]: return -1   # troca de orador no começo do trecho (fala de condução, não do voto)
    if len(re.findall(r"\d", t)) > 10 or re.search(r"\binfarto\b|\bzé\b", t, re.I): return -1   # valores e números ilegíveis da legenda
    ent = bool(RXE.search(t)); sob = len(_w5(t) & _w5(i["assunto"])) >= 2
    if not ent and not sob: return -1                      # trecho sem ligação com a empresa nem com o assunto do item
    return (3 if ent else 0) + (2 if sob else 0) + (1 if v["eh_relator"] else 0) + (1 if 100 <= len(t) <= 300 else 0)
def janela(v):
    """trecho longo que nomeia a entidade no meio: recorta do início da frase em que ela aparece (≈320 caracteres, palavra inteira)"""
    t = v["trecho"] or ""; m = RXE.search(t)
    if not m or len(t) <= 400: return v
    a = t.rfind(". ", 0, m.start()); a = a + 2 if a != -1 and m.start() - a < 220 else max(0, t.find(" ", max(0, m.start() - 120)) + 1)
    x = dict(v); x["trecho"] = t[a:a + 320].rsplit(" ", 1)[0]; return x
def fala(i, minimo=2):
    """melhor trecho literal do item (pontos: cita a empresa, é do relator, tamanho útil); None se nenhum chega ao mínimo."""
    vs = [(pontos(v, i), v) for v in c.execute("select * from votos where item_id=? and trecho is not null and trecho!=''", (i["id"],))]
    vs = [x for x in vs if x[0] >= minimo]
    return max(vs, key=lambda x: x[0])[1] if vs else None
def sessao(i):
    n = re.sub(r"Reuni[aã]o P[uú]blica Ordin[aá]ria( de)?", "RPO", str(i["numero"])).replace("Reunião Pública Extraordinária de", "RPE"); n = re.sub(r"^(\d+)\s*\(extraordin[aá]ria\)$", r"Reunião extraordinária nº \1", n); return (n if re.search(r"[A-Za-z]", n) else f"{n}ª reunião") + f" · item {i['item']}"
def chave_proc(i): return (i["processo"] or "").strip()[:22] or (i["assunto"] or "")[:40]
decididos = [i for i in ITS if DF.eh_decisao(i["resultado"])]
ult_por_proc = collections.OrderedDict()
for i in ITS: ult_por_proc.setdefault(chave_proc(i), i)       # mais recente de cada processo
def nproc(t):
    m = re.search(r"(\d{5})\.(\d{6})/(\d{4})", t or "") or re.search(r"(\d{3,6})/(\d{4})", t or "")
    return "/".join(m.groups()) if m else None
_TODOS = [dict(r) for r in c.execute("select i.id, i.processo, i.assunto, i.resultado, r.data from itens i join reunioes r on r.id=i.reuniao_id")]
def _cp(t):
    m = re.search(r"\b(?:CP|consulta p[uú]blica)\s*(?:n[º°o.]*\s*)?(\d{1,3})\s*/\s*(\d{4})", t or "", re.I); return m.groups() if m else None
def _refs(t):
    """referências citadas no assunto (REH nº, auto de infração nº/ano, CP nº/ano): a legenda erra o nº do processo, mas costuma acertar a referência"""
    t = t or ""; out = set()
    for m in re.finditer(r"\bREHs?\s*(?:n[º°o.]*\s*)?(\d[\d.]*)", t, re.I): out.add(("reh", m.group(1).replace(".", "")))
    for m in re.finditer(r"auto de infra[cç][aã]o\s*(?:n[º°o.]*\s*)?(\d+)\s*/\s*(\d{4})", t, re.I): out.add(("ai", m.group(1), m.group(2)))
    cp = _cp(t)
    if cp: out.add(("cp",) + cp)
    return out
def _transp(a, b):
    """mesmo processo com dígitos trocados pela legenda: mesmo sufixo e mesmos dígitos do número, em outra ordem"""
    if not a or not b or a == b: return False
    pa, pb = a.split("/"), b.split("/")
    return len(pa) == len(pb) and pa[1:] == pb[1:] and sorted(pa[0]) == sorted(pb[0]) and len(pa[0]) >= 5
def decidido_depois(i):
    """há item POSTERIOR da agência (qualquer interessado) com decisão no mesmo processo (número normalizado) ou no mesmo assunto?"""
    np_ = nproc(i["processo"]); wa = _w5(i["assunto"]); cp = _cp(i["assunto"]); ra = _refs(i["assunto"])
    for x in _TODOS:
        if x["data"] <= i["data"] or not DF.eh_decisao(x["resultado"]): continue
        if np_ and nproc(x["processo"]) == np_: return True
        if np_ and _transp(np_, nproc(x["processo"])): return True       # legenda troca dígitos do processo
        if cp and cp == _cp(x["assunto"]): return True
        if ra and ra & _refs(x["assunto"]): return True
        if len(wa) >= 5 and len(wa & _w5(x["assunto"])) >= 0.7 * len(wa): return True
    return False
def fmt_merc(v):
    """5801 → «5.801»; «~3.300» → «c. 3.300 (estimativa)»."""
    t = str(v).strip(); est = t.startswith("~"); t = t.lstrip("~").replace(".", "")
    try: t = f"{int(t):,}".replace(",", ".")
    except ValueError: return str(v)
    return f"c. {t} (estimativa)" if est else t
abertos = [i for i in ult_por_proc.values() if classe(i) in DF.SEM_DECISAO and not decidido_depois(i)]
_corte_ab = (HOJE - datetime.timedelta(days=730)).isoformat()   # > 24 meses sem desfecho = histórico, não pendência atual
ABERTOS_ANTIGOS = [i for i in abertos if (i["data"] or "") < _corte_ab]
abertos = [i for i in abertos if (i["data"] or "") >= _corte_ab]
cal = [x for x in ld(f"{D}/calendario.json", []) if max(nc.dias_reuniao(x)) >= HOJE.isoformat()][:3]
fins = [(o["nome"], o.get("fim_legal")) for cd in pm.cadeiras(AG, HOJE) for o in cd["ocupantes"] if not o.get("saida") and o.get("fim_legal") and HOJE.isoformat() <= o["fim_legal"] <= (HOJE + datetime.timedelta(days=1200)).isoformat()][:4]
unan = sum(1 for i in decididos if not c.execute("select 1 from votos where item_id=? and categoria in ('vencido','revisor_diverge')", (i["id"],)).fetchone())
def pauta_da_empresa():
    out = []; semfonte = None
    for f in sorted((__import__("glob").glob(f"{D}/pautas/*.json")), reverse=True)[:6]:
        p = ld(f, {})
        if p.get("data", "") < HOJE.isoformat(): continue
        for it in p.get("itens", []):
            if RE.da_entidade(EMP, it.get("interessado"), it.get("assunto")): out.append((p, it))
    return out
PAUTA = pauta_da_empresa()
# ---- 3) páginas
S = []
PERFIL = EMP.get("perfil") or {}   # 08/12/2026: etapa 0 obrigatória (atividade real da empresa, com fonte)
if not PERFIL: print("AVISO: empresa.json sem «perfil» (etapa 0 do /demo: agente pesquisador-empresa)")
S.append(d.capa(os.environ.get("FOTO_CAPA") or KIT["capa"], EMP.get("foco", "50% 55%"), EMP.get("eyebrow") or f"Demonstrativo de Inteligência Regulatória · {NOME}", nome_curto, EMP.get("subtitulo") or f"Diretoria e decisões da {NOME} que envolvem a empresa", (E(PERFIL["resumo_capa"]) + " · " if PERFIL.get("resumo_capa") else "") + "Exemplo com dados públicos: reuniões da diretoria, atos do Diário Oficial e páginas oficiais da agência.",
                [(len(decididos), f"{'decisão' if len(decididos) == 1 else 'decisões'} da diretoria{(' no tema da entidade ' + NPL) if SO_TEMA else ''} desde {fmtd(ITS[-1]['data'])[-4:]}" + (" (n baixo)" if len(decididos) < 20 else "")), (f"{100 * unan / max(len(decididos), 1):.0f}%" if len(decididos) >= 5 else f"{unan} de {len(decididos)}", "decididas sem voto divergente" + (f" ({unan} de {len(decididos)})" if len(decididos) >= 5 else "") + (" (n baixo)" if len(decididos) < 20 else "")),
                 ((" · ".join(fmtd(x["data"])[:5] for x in cal), "próximas reuniões da diretoria") if cal else (fmtd(c.execute("select max(data) from reunioes").fetchone()[0]), "última reunião analisada (base atualizada até ela)")), (len(abertos), "processos " + ("do tema " if SO_TEMA else "") + "sem decisão posterior localizada (vista, retirada ou adiamento)")], LOGO))
def renum(h, n, de, para):  # número da pílula e rótulo do cabeçalho da página
    return re.sub(r'<span class="tnum">\d+</span>', f'<span class="tnum">{n:02d}</span>', h.replace(de, para), count=1)
S.append(renum(F["cadeiras"], 1, "02 · Mandatos", "01 · Controle da diretoria"))
S.append(renum(F["quem"].replace("Diretoria em exercício em ", "Diretoria na última reunião analisada, "), 2, "01 · Quem decide", "02 · Quem decide"))
# Painel 01/02/03
def interessado_txt(i):
    """linha «Interessado» do item: só quando ajuda o leitor (parte diferente da empresa, citada, ato da agência, grafia incerta)"""
    it = i["interessado"] or ""
    if not it: return ""
    prim = re.sub(r"\s*\([^)]*\)?", "", it.split(";")[0]).strip()
    rxn = re.compile(r"(?i)" + re.escape(nome_curto.split()[0]))
    if re.match(r"(?i)(superintend|ag[eê]ncia|diretoria|comiss[aã]o|ger[eê]ncia|procuradoria)", prim): t = f"Ato da {NOME}"
    elif rxn.search(prim): t = ""
    elif rxn.search(it): t = f"Interessado: {corta(prim, 40)}; {nome_curto} citada"
    else: t = f"Interessado: {corta(prim, 40)}"
    if EMP.get("regex_grafia_incerta") and re.search(EMP["regex_grafia_incerta"], it): t = (t + "; " if t else "") + "grafia do nome na legenda a confirmar"
    return t
def linha_dec(i):
    v = fala(i, 3); tr = f'«{E(corta(v["trecho"], 78))}»' if v else ""
    extra = interessado_txt(i)
    if classe(i) in DF.SEM_DECISAO and re.search(r"consulta p[uú]blica", i["assunto"] or "", re.I) and re.search(r"\d\d/\d\d a \d\d/\d\d", i["assunto"] or ""): extra = (extra + "; " if extra else "") + "datas previstas na pauta; abertura não confirmada"
    if classe(i) in DF.SEM_DECISAO and i["data"] < (HOJE - datetime.timedelta(days=730)).isoformat(): extra = (extra + "; " if extra else "") + f"item de {i['data'][:4]}: desfecho possivelmente fora da base"
    return [f'{fmtd(i["data"])}<br><span style="color:#6B7780">{E(sessao(i))}</span>', E(corta(i["assunto"], EMP.get("assunto_max", 62))) + (f'<br><span style="color:#6B7780">{E(extra)}</span>' if extra else ""), E(nome_rel(i["relator"]) or "—"), f"<b>{E(rot(i))}</b>", (f"<i>{tr}</i> " if tr else "") + f'<a href="{minuto(i, v)}">▶ minuto</a>']
cab5 = ["Sessão", "Assunto", "Relator", "Resultado", "Trecho e vídeo"]; l5 = ["17%", "31%", "11%", "11%", "30%"]
p1 = d.tabela(cab5, [linha_dec(i) for i in decididos[:EMP.get("n_decididos") or (1 if SO_TEMA and PARTE else 2)]], l5)   # "n_decididos": página com mais linhas quando não há itens em aberto
TEMA_ITS = []; TEMA_TAB = ""
if len(decididos) < 6 and EMP.get("regex_tema") and not SO_TEMA:   # poucos itens da empresa: mostra também as últimas decisões da diretoria no TEMA dela (rotulado)
    vistos = {i["id"] for i in ITS}; RXT = re.compile(EMP["regex_tema"], re.I)
    TEMA_ITS = [i for i in reversed(RE.itens(c, {"regex_entidade": ".*"})) if i["id"] not in vistos and RXT.search(i["assunto"] or "") and DF.eh_decisao(i["resultado"])][:(1 if PERFIL else 2)]
    TEMA_TAB = (f'<h3 class="h3s">No tema da empresa (a empresa não é parte)</h3>' + d.tabela(cab5, [linha_dec(x) for x in TEMA_ITS], l5)) if TEMA_ITS else ""
p2 = d.tabela(cab5, [linha_dec(i) for i in abertos[:(1 if SO_TEMA and PARTE else 2)]], l5) if abertos else "<p>Nenhum processo da empresa ficou sem decisão posterior localizada nas reuniões analisadas.</p>"
if PAUTA:
    p3 = d.agenda_cards(cal, 3) + d.tabela(["Reunião", "Item", "Assunto", "Relator"], [[f'{E(str(p.get("reuniao")))}ª · {fmtd(p.get("data"))}', E(str(it.get("item"))), E(corta(it.get("assunto"), 130)), E(it.get("relator") or "—")] for p, it in PAUTA[:3]], ["17%", "7%", "60%", "16%"])
else:
    ult_cal = max((p for p in ld(f"{D}/calendario.json", [])), key=lambda x: x["data"], default=None)
    p3 = (d.agenda_cards(cal, 3) if cal else "<p>Calendário das próximas reuniões ainda não divulgado pela agência.</p>") + (f"<p>Pauta com item da entidade ou do tema: <b>não localizada</b> em {NOME} até {fmtd(HOJE.isoformat())}.</p>" if __import__("glob").glob(f"{D}/pautas/*.json") else "<p>Pauta da próxima reunião ainda não conferida: a agência a publica poucos dias antes.</p>")
QUEM = (f'<p style="margin:0 0 6px"><b>Quem é:</b> {E(PERFIL.get("atividade",""))}' + (f' · <b>Onde regula:</b> ' + E("; ".join(f'{a["sigla"]} ({a["por_que"]})' for a in PERFIL.get("agencias", [])[:3])) if PERFIL.get("agencias") else "") + "</p>") if PERFIL else ""
S.append(d.tecnica("03 · " + ("O tema da entidade na diretoria " + NPL if SO_TEMA else "Onde a empresa está hoje na diretoria"), "O que decidiu, o que está em aberto e o que vem a seguir",
                   d.whitepaper("", [("O que a diretoria decidiu", '<div class="dense">' + ((f'<p style="margin:0"><b>Onde a entidade é parte</b></p>' + d.tabela(cab5, [linha_dec(x) for x in reversed(PARTE)][:2], l5) + '<p style="margin:.04in 0 0"><b>No tema</b></p>') if SO_TEMA and PARTE else "") + p1 + (TEMA_TAB if PERFIL else "") + "</div>"), ("O que está em aberto" + (f" ({min(2, len(abertos))} de {len(abertos)})" if len(abertos) > 2 else ""), '<div class="dense">' + p2 + "</div>"), ("O que vem a seguir", p3)]), AG,
                   "Resultado = o que consta na reunião, sem juízo de ganho ou perda. Em aberto = última etapa é vista, retirada ou adiamento, sem decisão posterior localizada. Legenda automática: nomes e valores podem errar.", LOGO))
# Desfechos, falas, calendário
RANK = (f'<h3 class="h3s">{E(EMP.get("ranking_titulo", "Empresas que mais aparecem"))}</h3>' + d.tabela(["Empresa (interessada)", "Itens na diretoria"], [[E(a), str(b)] for a, b in EMP["ranking"]])) if EMP.get("ranking") else ""
cont = collections.Counter(rot(i) for i in ITS)
cand = []
for i in ITS[:80]:
    v = fala(i, 3)
    if not (v and RXE.search(v["trecho"])):   # prefere o trecho que nomeia a entidade, se houver um com pontuação suficiente
        v = max([x for x in map(janela, c.execute("select * from votos where item_id=? and trecho is not null and trecho!=''", (i["id"],))) if RXE.search(x["trecho"]) and pontos(x, i) >= 3], key=lambda x: pontos(x, i), default=v)
    _rc = EMP.get("recortar_trecho"); _rc = [_rc] if isinstance(_rc, str) else (_rc or [])
    if not (v and any(re.search(r_, v["trecho"]) for r_ in _rc)):   # recorte configurado: procura entre todos os votos do item
        v = next((x for x in c.execute("select * from votos where item_id=? and trecho is not null and trecho!=''", (i["id"],)) for r_ in _rc if re.search(r_, x["trecho"])), v)
    for r_ in _rc:   # recorta a frase limpa dentro de um trecho com ruído (texto literal da fala)
        if v and re.search(r_, v["trecho"]):
            v = dict(v); v["_pts"] = 9; _m = re.search(r_, v["trecho"]); v["trecho"] = _m.group(1) if _m.re.groups else _m.group(0); break
    if v and EMP.get("excluir_trecho") and re.search(EMP["excluir_trecho"], v["trecho"], re.I): continue   # trecho com ruído da fala (configurado por empresa)
    if v and (RXE.search(v["trecho"]) or (SO_TEMA and len(v["trecho"]) >= 50)): cand.append(((v["_pts"] if isinstance(v, dict) and "_pts" in v else pontos(v, i)), i["data"], i, v))
falas = []
for _, _, i, v in sorted(cand, key=lambda x: (x[0], x[1]), reverse=True)[:2]:
    falas.append(d.citacao(corta(v["trecho"], 260), v["diretor"], f'{sessao(i)} · {fmtd(i["data"])}', minuto(i, v)))
datas = d.tabela(["Data", "Evento", "Observação"], [[nc.periodo(x) + "/" + x["data"][:4], f'{E(str(x["reuniao"]))}ª reunião da diretoria', ("<b>virtual, " + str(len(nc.dias_reuniao(x))) + " dias, sem transmissão</b>") if x.get("formato") == "virtual" else (E(x["formato"]) + ", transmitida") if x.get("formato") else "formato e transmissão a confirmar"] for x in cal] +
                 [[fmtd(f_), "fim de mandato", E(n_)] for n_, f_ in sorted(fins, key=lambda t: t[1])])
try: notas = d.notas_box(nc.notas(AG, EMP, list(reversed(ITS)), cal, pm.cadeiras(AG, HOJE), HOJE))
except Exception as e: notas = ""; print("aviso: notas_cliente falhou:", e, file=sys.stderr)
S.append(d.tecnica("04 · Desfechos, falas e calendário", ("Como terminam os processos do tema da empresa" if SO_TEMA else "Como terminam os processos da empresa") + " e o que vem pela frente",
                   d.grade(d.conceito("", "Desfechos desde " + fmtd(ITS[-1]["data"])[-4:], f"{len(ITS)} {'item' if len(ITS) == 1 else 'itens'} {'no tema da empresa' if SO_TEMA else 'da empresa'}", texto=d.rosca(dict(cont.most_common()), "itens")),
                           d.conceito("", "O que foi dito", "trechos literais, com link no minuto", texto="".join(falas) or "<p>Nas reuniões analisadas, nenhum diretor comentou estes itens em fala própria (foram votados com o relator). Os links no minuto de cada decisão estão na página anterior.</p>"),
                           d.conceito("", "Datas", "calendário oficial e fins de mandato", texto=datas or "<p>Sem datas futuras registradas.</p>"), cols=3) + TEMA_TAB + notas, AG,
                   "Rótulos são o resultado registrado na reunião; «Aprovado» inclui decisões unânimes. Votos e trechos conferidos por amostra contra a transcrição (≈94–95% de concordância nos votos por diretor).", LOGO))
if EMP.get("monitor_setor"):   # no lugar de «Desfechos, falas»: monitoramento do setor (temas, linha do tempo, recentes, próximas reuniões)
    _dec = [i for i in ITS if DF.eh_decisao(i["resultado"])]
    _anos = collections.Counter(i["data"][:4] for i in ITS); _anos_d = collections.Counter(i["data"][:4] for i in _dec)
    tab_anos = d.tabela(["Ano", "Itens no tema", "Com decisão"], [[a, str(_anos[a]), str(_anos_d.get(a, 0))] for a in sorted(_anos, reverse=True)])
    _tm = [(k, sum(1 for i in ITS if re.search(rx, i["assunto"] or "", re.I))) for k, rx in EMP["monitor_setor"].items()]
    tab_tm = d.tabela(["Tema", "Itens"], [[E(k), str(n)] for k, n in sorted(_tm, key=lambda x: -x[1]) if n])
    _prox = d.tabela(["Data", "Reunião"], [[nc.periodo(x) + "/" + x["data"][:4], f'{E(str(x["reuniao"]))}ª reunião da diretoria'] for x in cal]) if cal else "<p>Calendário das próximas reuniões ainda não divulgado.</p>"
    S[-1] = d.tecnica("04 · Monitoramento do setor", "O que a diretoria decide no setor, ano a ano, e o que vem pela frente",
                      d.grade(d.conceito("", "Linha do tempo", "itens do tema por ano", texto=tab_anos),
                              d.conceito("", "Temas mais decididos", "contagem pelo assunto do item", texto=tab_tm),
                              d.conceito("", "Próximas reuniões", "o que vamos acompanhar", texto=_prox + "<p>Toda pauta nova é lida no dia da publicação; itens do setor viram alerta no mesmo dia.</p>"), cols=3)
                      + '<div class="dense">' + d.tabela(cab5, [linha_dec(i) for i in _dec[:3]], l5) + "</div>", AG,
                      "Contagens pelo assunto registrado de cada item (um item pode entrar em mais de um tema). Links levam ao minuto da decisão no vídeo da reunião.", LOGO)
if RANK:   # página própria: quem são as empresas do setor (documento setorial)
    S.append(d.tecnica("04b · Quem são as empresas", EMP.get("ranking_titulo", "Empresas que mais aparecem"), '<div class="dense">' + (d.grade(d.conceito("", "Na diretoria da ANTT", "itens em que a empresa é interessada", texto=d.tabela(["Empresa", "Itens"], [[E(a), str(b)] for a, b in EMP["ranking"]])),
                       d.conceito("", EMP.get("ranking2_titulo", ""), EMP.get("ranking2_nota", ""), texto=d.tabela(["Grupo", "Mercados"], [[E(a), E(fmt_merc(b))] for a, b in EMP["ranking2"]])), cols=2) if EMP.get("ranking2") and EMP.get("ranking2_nota") else d.tabela(["Empresa (interessada)", "Itens na diretoria"], [[E(a), str(b)] for a, b in EMP["ranking"]])) + "</div>", AG,
                       EMP.get("ranking_nota", "Contagem de itens da diretoria em que a empresa é interessada (legenda automática: grafias podem variar; grupos não somados)."), LOGO))
# Cobertura
V_ = [json.loads(l) for l in open(f"{D}/videos.jsonl") if l.strip()]
FALTA = sum(1 for v in V_ if v.get("tipo") == "diretoria" and not v.get("duplicata_de") and (v.get("data") or "9") >= "2018" and os.path.exists(f"{D}/transcricoes/{v['id']}.json")
            and not os.path.exists(f"{D}/analise/{v['id']}.analise.json"))
ds = [i["data"] for i in ITS]; n_reun = len({i["data"] for i in ITS})
ult_base = c.execute("select max(data) from reunioes").fetchone()[0]; ini_base = c.execute("select min(data) from reunioes").fetchone()[0]
reun_ano = dict(c.execute("select substr(data,1,4), count(distinct data) from reunioes group by 1").fetchall())
it_ano = collections.Counter(i["data"][:4] for i in ITS); dec_ano = collections.Counter(i["data"][:4] for i in decididos)
ab_ano = collections.Counter(i["data"][:4] for i in abertos)
anos = sorted(set(reun_ano) | set(it_ano), reverse=True)   # mais recente primeiro
tab_ano = d.tabela(["Ano", "Datas de reunião analisadas na agência", ("Itens no tema" if SO_TEMA else "Itens (parte ou citada)"), "Com decisão", "Vista, retirada ou adiamento", "dos quais sem decisão posterior localizada"],
                   [[a + ("*" if 0 < it_ano.get(a, 0) < 5 else ""), str(reun_ano.get(a, 0)), str(it_ano.get(a, 0)), str(dec_ano.get(a, 0)), str(it_ano.get(a, 0) - dec_ano.get(a, 0)), str(ab_ano.get(a, 0))] for a in anos if a >= "2018"], ["10%", "26%", "16%", "14%", "18%", "16%"])
# ---- 8ª página: o que o cliente recebe depois (miniaturas com dados reais da empresa; sem preço e sem cota)
_fins = sorted(fins, key=lambda x: x[1]); _ult = ITS[0] if ITS else None; _ret = [i for i in ITS if classe(i) in ("retirado", "adiado", "vista")]
rd_it = [f"<b>Retirada de pauta, vista e adiamento:</b> {len(_ret)} de {len(ITS)} {"itens do tema " + NPL if SO_TEMA else "itens da empresa"} na base" + (f"; o último em {fmtd(_ret[0]['data'])}" if _ret else ""),
         "<b>Sucessão da diretoria:</b> " + (f"o primeiro mandato a vencer é o de {E(nome_rel(_fins[0][0]))}, em {fmtd(_fins[0][1])}" if _fins else "mandatos, vagas e substitutos acompanhados cadeira por cadeira"),
         "<b>Prazo real × esperado:</b> quanto tempo cada processo leva, comparado ao histórico da agência",
         "<b>Consultas e audiências abertas</b> no setor, com a data limite"]
al_it = ["<b>No dia em que o item entra em pauta:</b> relator, número da reunião e transmissão",
         "<b>Casos parecidos:</b> como a diretoria decidiu antes, com o minuto do vídeo",
         ("<b>Exemplo com o item mais recente:</b> " + f"{fmtd(_ult['data'])}, {E(corta(_ult['assunto'], 70))}: {E(rot(_ult)).lower()}") if _ult else "<b>Exemplo:</b> o item mais recente da empresa"]
bo_it = ["O que a diretoria decidiu no mês sobre os temas da empresa", "Quem relatou e como cada diretor votou", "O que ficou em aberto e o que vem na pauta", "Mudanças na diretoria e mandatos que vencem", "Cobertura da base e limites da análise"]
cal_sem = d.tabela(["Quando", "O que chega", "Para que serve"], [["Toda semana", "Radar de Previsibilidade", "ver o que pode mudar antes de acontecer"], ["No dia em que o item entra em pauta", "Alerta pré-pauta", "chegar à reunião sabendo relator e precedentes"], ["Dia 1 de cada mês", "Boletim mensal e checagem da diretoria", "fechar o mês e revisar mandatos"]], ["26%", "30%", "44%"])
S.append(d.tecnica("05 · O que você recebe depois", "Radar, alerta e boletim: o acompanhamento depois deste documento",
                   d.grade(d.conceito("Toda semana", "Radar de Previsibilidade", "4 sinais sobre a empresa", rd_it), d.conceito("No dia da pauta", "Alerta pré-pauta", "o que saber antes da reunião", al_it), d.conceito("Todo mês", "Boletim mensal", "5 perguntas respondidas com evidência", bo_it), cols=3) + '<div class="dense" style="margin-top:16px">' + cal_sem + "</div>", AG,
                   ("Miniaturas montadas com os dados do tema" if SO_TEMA else "Miniaturas montadas com os dados desta empresa")+". Os documentos do acompanhamento seguem o mesmo padrão de conferência: trechos literais com link no minuto e limites da base."))
S.append(d.tecnica("06 · Cobertura e conferência", "Até onde vai a base e o que ainda falta",
                   '<div class="dense">' + d.tabela(["Item", "Situação"], [["<b>" + ("Itens no tema " + NPL if SO_TEMA else "Itens em que a empresa é parte ou citada") + "</b>", f"{len(ITS)} em {n_reun} datas de reunião, de {fmtd(min(ds))} a {fmtd(max(ds))}; {len(decididos)} com decisão; {len(abertos)} processos sem decisão posterior localizada"],
                                                 ["<b>Como o recorte foi feito</b>", (((("a entidade é parte de " + str(len(PARTE)) + " item(ns), incluído(s); ") if PARTE else "a empresa não é parte de nenhum item; ") + EMP.get("recorte_texto", "entram as decisões no tema dela, pelo assunto do item, com exclusões")) if SO_TEMA else "empresa como parte (interessado) ou citada no assunto, com regras de exclusão; itens em bloco não entram") + (f"; nome anterior: {EMP['nota_nome_anterior']}" if EMP.get("nota_nome_anterior") else "")],
                                                 ["<b>Conferência</b>", "amostra cega de votos por diretor ≈94–95% de concordância (2019–2026); trechos literais 100% encontrados na transcrição; links testados: minuto a até 15 s da fala"],
                                                 ["<b>Limites</b>", "legenda automática (nomes e valores podem errar); votos escritos completos (SEI) e itens sigilosos não estão nos vídeos; reuniões virtuais não têm vídeo" + (f"; {FALTA} vídeos de reunião da agência (a maioria clipes de 2018) ainda aguardam análise e não entram nos números" if FALTA else "")],
                                                 ["<b>Não incluído nesta peça</b>", "previsão de voto e placar (faz parte do serviço contratado)"]], ["22%", "78%"]) + "</div>" +
                   '<h3 class="h3s">Cobertura por ano (do mais recente ao mais antigo)</h3><div class="dense">' + tab_ano + "</div>", AG,
                   ("* menos de 5 itens no ano: amostra pequena. " if any(0 < v_ < 5 for v_ in it_ano.values()) else "") + f"Reuniões da agência analisadas de {fmtd(ini_base)} a {fmtd(ult_base)}; último item da empresa em {fmtd(max(ds))}. Fontes: vídeos oficiais, pautas e calendário da agência, Senado e Diário Oficial."))
S.append(d.fim("Demonstrativo com dados públicos. Previsões de voto, alertas no dia da pauta, raio-X dos processos e boletim mensal fazem parte do serviço contratado.", EMP.get("contato", "Grupo Nery"), KIT["capa"]))
saida = f"{PAST}/demonstrativo/DEMO_{re.sub(r'[^A-Z0-9]+', '_', unicodedata.normalize('NFKD', nome_curto.upper()).encode('ascii', 'ignore').decode()).strip('_')}_Demonstrativo" + (f"_{arg('--versao')}" if arg("--versao") else "")
# páginas opcionais por empresa (empresa.json "sem_pagina": ["desfechos"]): remove e renumera as seções seguintes
if "desfechos" in (EMP.get("sem_pagina") or []):
    S = [h for h in S if "04 · Desfechos, falas e calendário" not in h]
    S = [renum(h, 4, "05 · O que você recebe depois", "04 · O que você recebe depois") if "05 · O que você recebe depois" in h else
         renum(h, 5, "06 · Cobertura e conferência", "05 · Cobertura e conferência") if "06 · Cobertura e conferência" in h else h for h in S]
# duas agências num documento (ex.: EPE = ANEEL + ANP): a 2ª agência roda com --exportar-secoes e a 1ª com --importar-secoes.
# páginas próprias da empresa (empresa.json "paginas_extras": [{secao, titulo, corpo, rodape}]) entram antes de «O que você recebe depois».
if arg("--exportar-secoes"):
    _keep = [h for h in S[1:] if "O que você recebe depois" not in h and 'class="pg fim"' not in h]
    json.dump({"ag": AG, "css": F["css"], "secoes": _keep}, open(arg("--exportar-secoes"), "w", encoding="utf-8")); print("seções exportadas:", len(_keep)); sys.exit(0)
_ix = lambda k: next((n for n, h in enumerate(S) if k in h), len(S) - 1)
if arg("--importar-secoes"):
    _X = json.load(open(arg("--importar-secoes"), encoding="utf-8"))
    if _X["css"] not in d.CSS: d.CSS += _X["css"]
    _cob = [h for h in _X["secoes"] if "Cobertura e conferência" in h]; _sec = [h for h in _X["secoes"] if h not in _cob]
    _k = _ix("Cobertura e conferência") + 1; S[_k:_k] = _cob
    _k = _ix("O que você recebe depois"); S[_k:_k] = _sec
if EMP.get("paginas_extras") and not arg("--exportar-secoes"):
    _k = _ix("O que você recebe depois")
    S[_k:_k] = [d.tecnica(p_["secao"], p_["titulo"], p_.get("antes", "") + ('<div class="dense">' + d.tabela(p_["tabela"]["cab"], p_["tabela"]["linhas"], p_["tabela"].get("larg")) + "</div>" if p_.get("tabela") else "") + p_.get("corpo", ""),
                             p_.get("ag", nome_curto), p_.get("rodape", ""), LOGO) for p_ in EMP["paginas_extras"]]
if arg("--importar-secoes") or EMP.get("paginas_extras"):   # numeração contínua das seções no documento montado
    _n = 0
    for _j, _h in enumerate(S):
        if '<span class="tnum">' not in _h: continue
        _n += 1; S[_j] = re.sub(r'(<span class="hs">[^<]*? · )\d\d( · )', rf"\g<1>{_n:02d}\2", re.sub(r'<span class="tnum">\d+</span>', f'<span class="tnum">{_n:02d}</span>', _h, count=1), count=1)
d.SUBST.update({"a agência a pública": "a agência a publica", " (ex-diretor, )": ""}); d.SUBST.update(EMP.get("substituir") or {})
_pdf = d.documento(S, f"Demonstrativo de Inteligência Regulatória: {nome_curto}", saida)
try:   # meta < 1 MB: deduplica logos repetidos e recomprime fotos grandes (JPEG q72)
    import pypdf, logging; logging.getLogger("pypdf").setLevel(logging.ERROR)
    _w = pypdf.PdfWriter(clone_from=_pdf)
    for _p in _w.pages:
        _p.compress_content_streams()
    _w.compress_identical_objects(); _w.write(_pdf)
except Exception as _e: print("aviso: compressão do PDF falhou:", _e)
print(_pdf, len(S), "páginas", f"{os.path.getsize(_pdf)//1024} KB")
