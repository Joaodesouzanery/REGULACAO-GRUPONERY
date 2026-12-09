"""Documento 1A «Diretoria e mandatos» de uma agência (pacote «cliente completo», docs/PACOTE_CLIENTE_SPEC.md): 7 páginas no padrão design.py.
 1 capa (KPIs) · 2 Quem decide (todos os retratos, Diretor-Geral primeiro, mandato curto + ato do DOU com link) · 3 controle por cadeira (quadro_mandatos: vagas, substitutos, ex-diretores)
 · 4 quem relata e em quais temas (+ como terminaram as relatorias) · 5 quem diverge, pede vista ou é vencido · 6 como cada diretor votou no tema do cliente + superintendentes · 7 cobertura.
Uso: python3 pipeline/relatorio_diretoria.py <agencia> [pasta_saida] [--miolo] [--perguntas arquivo.json] [--desde AAAA-MM-DD]
  pasta_saida (padrão agencias/<ag>/diretoria): se tiver empresa.json (pacote_demo.sh), o recorte de tema é o do cliente (regex_tema); sem ele, o tema mais frequente da janela.
  Saída: <pasta>/diretoria_<ag>.html e .pdf.
  --miolo: sem capa e sem cobertura (quem decide + cadeiras + comparadores + superintendentes), para encaixar no relatório de perguntas (relatorio_v2.py).
  --perguntas: [{"titulo": "...", "metrica": "relata|desfecho|diverge|tema", "tema": "<slug de item_temas>"}]: uma página por pergunta no lugar das páginas 4 a 6.
Sem número fixo no código: tudo sai da base (mandatos.json, vacancias.json, dirigentes/, regulacao.db). Mandatos e atos: pacote_mandatos.py; votos: pacote_votos.py."""
import sys, os, re, json, glob, datetime, collections, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import previsao, design as d, desfecho as DF, qualidade_lib as QL, recorte_entidade as RE, pdf_leve
import pacote_mandatos as pm, pacote_votos as pv

E = d.E
_CSS0 = d.CSS
arg = lambda k, dv=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else dv
AG = sys.argv[1].lower()
OUT = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else f"agencias/{AG}/diretoria"
MIOLO = "--miolo" in sys.argv
os.makedirs(OUT, exist_ok=True)
D = "data" if AG == "antt" else f"data/{AG}"
NOME = d.NOME_AG.get(AG, AG.upper())
SETOR = d.SETOR_AG.get(AG)
if not SETOR: raise SystemExit(f"agência {AG} sem setor em design.SETOR_AG")
HOJE = datetime.date.today()
ld = lambda p, dv: json.load(open(p, encoding="utf-8")) if os.path.exists(p) else dv
fmtd = pm.fmtd
mm_aaaa = lambda s: f"{str(s)[5:7]}/{str(s)[:4]}"
EMP = ld(os.path.join(OUT, "empresa.json"), {})
EMPRESA = re.sub(r"\s*\(DEMONSTRA[CÇ][AÃ]O\)", "", EMP.get("nome", "")).strip()
LOGO = EMP.get("logo") if EMP.get("logo") and os.path.exists(EMP["logo"]) else None
EXEMPLO = bool(EMP) and ("_prospeccao" in os.path.abspath(OUT) or "demo" in EMP)
SETOR_PROPRIO = EMP.get("setor") or SETOR
if EMP.get("foto_capa") and os.path.exists(EMP["foto_capa"]): os.environ["FOTO_CAPA"] = EMP["foto_capa"]
KIT = d.kit(SETOR_PROPRIO)

# ------------------------------------------------------------------ dados
c = previsao.conn(AG)
board, ULT = previsao.colegiado_atual(c, reunioes=3)
P = pm.carregar(AG)
MAND, VAC, DIRIG = P["mand"], P["vac"], P["dirig"]
board = d.ordem_diretoria(board, MAND)
CAD = pm.cadeiras(AG, HOJE)
DESDE = arg("--desde") or (datetime.date.fromisoformat(ULT) - datetime.timedelta(days=3 * 365)).isoformat()
BASE_INI = c.execute("select min(data) from reunioes").fetchone()[0]
VOTOS = pv.classificar(pv.carregar(c, DESDE, ULT))
VD = {n: [v for v in VOTOS if v["diretor"] == n] for n in board}
RS = {n: pv.resumo(VD[n]) for n in board}
TOT = pv.resumo([v for n in board for v in VD[n]])
DESDE_TXT = mm_aaaa(DESDE)
ATUAIS = {}  # diretor (chave da base) -> (cadeira, ocupante em exercício)
for cd in CAD:
    for o in cd["ocupantes"]:
        if not o.get("saida") and (o.get("posse") or o.get("inicio") or "9") <= HOJE.isoformat() and (o.get("fim_legal") or "9") >= HOJE.isoformat():
            ATUAIS.setdefault(o["nome_chave"], (cd, o))
for n in board:
    if n not in ATUAIS: print(f"AVISO: {n} votou nas últimas reuniões mas não ocupa cadeira em exercício em mandatos.json/vacancias.json", file=sys.stderr)
N_SUB = sum(1 for n in board if n in ATUAIS and not ATUAIS[n][1]["tipo"].lower().startswith("tit") and not ATUAIS[n][1].get("tipo_curto", "").lower().startswith("tit"))
N_TIT = len(board) - N_SUB
VAGAS = [cd for cd in CAD if cd.get("_vaga_desde")]
RT = {"exploracao_producao": "Exploração e produção", "gas_natural": "Gás natural", "regulamentacao": "Regulamentação", "leiloes": "Leilões", "outros": "Outros temas"}
rot_tema = lambda t: RT.get(t) or d.rotulo_tema(t)
d.CSS += f""".tt td small{{display:block;color:{d.CINZA};font-size:9pt;line-height:1.3;margin-top:2px}}.tt td b{{font-weight:600}}.sgs{{display:grid;grid-template-columns:repeat(4,1fr);gap:.2in;margin-top:.06in}}
.sgc{{display:flex;gap:.12in;border-top:2px solid {d.LILAS};padding-top:.09in}}.sgc .av{{width:.78in;height:.78in;border-radius:50%;background-size:cover;background-position:center 20%;flex:none;background-color:{d.NEVOA}}}.sgc .av.ini{{display:flex;align-items:center;justify-content:center;color:{d.AZUL2};font-size:14pt}}
.sgc b{{display:block;font-weight:500;font-size:11.5pt;line-height:1.2}}.sgc span{{display:block;font-size:10pt;color:{d.CINZA};line-height:1.3;margin-top:2px}}.sgc p{{margin:.04in 0 0;font-size:10pt;line-height:1.3}}.fl{{font-size:10pt;line-height:1.4}}.fl a{{white-space:nowrap}}
.h3s{{font-size:11pt;font-weight:500;color:{d.AZUL};margin:.1in 0 .02in}}
.tec .tt td{{padding:3px 8px;font-size:10pt}}.tec .tt th{{padding:5px 8px}}.tec .tt{{margin-bottom:.1in}}
.qmh,.qr{{grid-template-columns:.9in 4.2in 1fr!important}}.qr{{padding:.065in 0!important}}.qa .av{{width:.54in!important;height:.54in!important}}.qa span{{font-size:9pt!important}}.qa b{{font-size:11pt!important}}.qh{{font-size:9pt!important}}
.qd{{gap:.12in .35in!important}}.qdc p{{margin:.02in 0 0!important;font-size:10pt!important;line-height:1.27!important}}.qdc b{{font-size:12.5pt!important;line-height:1.2}}.tec .th{{margin:.12in 0 .16in}}
.mid .tt td{{padding:5px 8px;font-size:10.5pt}}.mid .tt th{{padding:6px 8px}}.roomy .tt td{{padding:7px 8px;font-size:10.5pt}}.roomy .tt th{{padding:7px 8px}}.dense .tt td{{padding:2px 8px;font-size:9pt;line-height:1.2}}.dense .tt th{{padding:2px 8px}}.ln td small{{display:inline;margin:0 0 0 6px}}"""


def leg(total, partes, chips=()):
    """legenda_visual com qualquer número de partes (o grid do design.py é fixo em 3): colunas ajustadas no próprio elemento."""
    h = d.legenda_visual(total, partes, chips)
    cols = " ".join(["1fr"] + ["auto 1fr"] * len(partes))
    return h.replace('<div class="leg">', f'<div class="leg" style="grid-template-columns:{cols}">', 1)

# ------------------------------------------------------------------ helpers de pessoa
def foto_path(chave):
    p = DIRIG.get(chave) or {}
    for f in (p.get("foto"), f"docs/marca/diretores/{AG}/{pm.slug(chave)}.jpg"):
        if f and os.path.exists(f): return f
    return None


def av(chave, nome, px=None):
    """retrato «assado» em círculo (sem transparência CSS) ou iniciais."""
    f = foto_path(chave)
    st = f"width:{px};height:{px};border-radius:50%;background-size:cover;flex:none;" if px else ""
    if f: return f'<div class="av" style="{st}background-image:url({d.b64(f)})"></div>'
    return f'<div class="av ini" style="{st}">' + E("".join(w[0] for w in nome.split()[:2]).upper()) + "</div>"


def nome_de(chave):
    cd, o = ATUAIS.get(chave, (None, None))
    return (o or {}).get("nome") or chave


def _ordem_cadeira(board):
    """cartões na ordem das cadeiras (Diretoria-Geral, 2, 3, 4, 5); quem não está numa cadeira vai ao fim, mantendo a ordem anterior"""
    import unicodedata
    nk = lambda t: unicodedata.normalize("NFKD", (t or "").split("(")[0].lower()).encode("ascii", "ignore").decode().split()
    pos = {}
    for k, cd in enumerate(CAD):
        for o in cd["ocupantes"]:
            if not o.get("saida"): pos.setdefault((nk(o["nome"]) or [""])[0] + " " + (nk(o["nome"]) or [""])[-1], k)
    def chave(n):
        t = nk(nome_de(n)); return pos.get((t[0] + " " + t[-1]) if t else "", 99)
    return sorted(board, key=chave)
board = _ordem_cadeira(board)
def papel(chave):
    cd, o = ATUAIS.get(chave, (None, None))
    if not o: return "Diretor(a)"
    m = o.get("_m") or {}
    fem = o.get("_fem")
    tit = o["tipo"].lower().startswith("tit") or o.get("tipo_curto", "").lower().startswith("tit")
    dg = bool(cd and cd.get("_dg"))
    if tit: return "Diretor-Geral" if dg else ("Diretora" if fem else "Diretor")
    return ("Diretora" if fem else "Diretor") + (" substituta" if fem else " substituto") if "interin" not in o.get("tipo_curto", o["tipo"]) else ("Diretora interina" if fem else "Diretor interino")


def vaga_texto(cd):
    ex = cd.get("_ex_titular")
    return f"sem titular desde {fmtd(cd['_vaga_desde'])}" + (f", vaga de {pm.ex_marca(ex, MAND, completo=False)}" if ex else "")


def fim_motivo(nota):
    n = (nota or "").lower()
    if "não traz" in n or "nao traz" in n: return "o decreto não traz a data de fim"
    if "6 anos" in n: return "o cadastro traz 6 anos; o prazo legal é de 5"
    return "fim ou posse a conferir no DOU"


def ato_html(ato):
    lab = E(ato["label"])
    out = f'<a href="{E(ato["url"])}">{lab}</a>' if ato.get("url") and ato["label"] != "ato a confirmar" else lab
    return out + (" *" if ato.get("incerto") else "")


def eh_tit(o):
    return o["tipo"].lower().startswith("tit") or o.get("tipo_curto", "").lower().startswith("tit")


# ------------------------------------------------------------------ 02 Quem decide
ASTER, FIMPEND, ANTES_VOTOS = [], [], []
def ficha(n):
    cd, o = ATUAIS.get(n, (None, None))
    m = (o or {}).get("_m") or {}
    p = DIRIG.get(n) or {}
    nome_c = re.sub(r"\s*\(substitut[ao]\)", "", m.get("nome_completo") or p.get("nome_completo") or n)
    cargo = re.sub(r"\s*\([^)]*\)|;.*", "", m.get("cargo") or p.get("cargo") or "")
    if not o:
        _ms = [x for x in MAND if x["diretor"] == n and (x.get("fim") or x.get("fim_legal"))]
        if _ms:
            _f = max(str(x.get("fim") or x.get("fim_legal")) for x in _ms)
            return (av(n, n, "1.05in"), nome_c, cargo, [f"<b>Mandato:</b> encerrado em {_f[8:10]}/{_f[5:7]}/{_f[:4]}"])
        return (av(n, n, "1.05in"), nome_c, cargo, ["<b>Mandato:</b> não localizado nas fontes (Senado/DOU)"])
    ato = o["ato"]; linhas = []
    if eh_tit(o):
        rec = ", recondução" if o.get("ordem_mandato") and o["ordem_mandato"] > 1 else ""
        per = [x for x in (m.get("periodos") or []) if x.get("de")]
        if len(per) >= 2 and re.search(r"recondu", str(per[-1].get("tipo", "")), re.I) and per[-1]["de"] > (per[0].get("ate") or ""):
            # recondução com intervalo fora do cargo: mostra os dois períodos, sem juntar
            linhas.append(f"<b>Mandato:</b> recondução desde {fmtd(per[-1]['de'])} a {fmtd(o['fim_legal'])} <i>(1º mandato: {fmtd(per[0]['de'])} a {fmtd(per[0]['ate'])})</i>" + (f" <i>(fim a conferir)</i>" if ato.get("nota") else ""))
            o = dict(o); o["posse"] = None
        else:
            linhas.append(f"<b>Mandato:</b> {fmtd(o['inicio'])} a {fmtd(o['fim_legal'])}{rec}" + (f" <i>(fim a conferir)</i>" if ato.get("nota") else ""))
        if o.get("posse") and o["posse"] != o["inicio"]: linhas[-1] = linhas[-1].replace(f" a {fmtd(o['fim_legal'])}", f" a {fmtd(o['fim_legal'])}, posse {fmtd(o['posse'])}", 1)
    else:
        linhas.append(f"<b>{E(papel(n).split(' ', 1)[1].capitalize())}</b> desde {fmtd(o['inicio'])}"
                      + (f" · <b>Cadeira {E(cd['cadeira'].replace('Diretoria ', ''))}</b> {E(vaga_texto(cd))}" if cd.get("_vaga_desde") else ", sem prazo fixo"))
    linhas.append(f"<b>Ato:</b> {ato_html(ato)}")
    _md = re.search(r"Decreto de (\d\d)/(\d\d)/(\d{4})", str(m.get("ato_dou") or ""))
    if _md and eh_tit(o) and o.get("inicio"):
        _ad = f"{_md.group(3)}-{_md.group(2)}-{_md.group(1)}"
        if (datetime.date.fromisoformat(o["inicio"]) - datetime.date.fromisoformat(_ad)).days > 60: linhas[-1] += f" <i>(nomeação anterior ao exercício, que começa em {fmtd(o['inicio'])})</i>"

    if ato.get("incerto"): ASTER.append((nome_c, ato.get("motivo")))
    if ato.get("nota"): FIMPEND.append((n, fim_motivo(ato["nota"])))
    ant = sorted([(x, c_) for c_ in CAD for x in c_["ocupantes"] if x["nome_chave"] == n and x is not o and x.get("saida")], key=lambda t: t[0]["saida"])
    if ant:
        x, c_ = ant[-1]
        lab = ("diretora" if x["_fem"] else "diretor") if eh_tit(x) else (x.get("tipo_curto") or x["tipo"]).split(",")[0].split(" (")[0]
        linhas.append(f"<b>Antes:</b> {E(lab)} na {E(c_['cadeira'].replace('Diretoria ', ''))}, {fmtd(x['inicio'])} a {fmtd(x['saida'])}")
    vs = RS[n]; vd = VD[n]
    linhas.append(f"<b>Votos desde {mm_aaaa(DESDE)}:</b> {vs['n']}{' (n baixo)' if vs['n'] < 20 else ''} · relatou {vs['relatou']} · divergiu {vs['divergiu']} · vista {vs['vista']}")
    d0 = min((v["data"][:10] for v in vd), default=None)
    ini_oc = min((x["inicio"] for c_ in CAD for x in c_["ocupantes"] if x["nome_chave"] == n), default=None)
    if d0 and ini_oc and d0 < (datetime.date.fromisoformat(ini_oc) - datetime.timedelta(days=30)).isoformat(): ANTES_VOTOS.append((nome_c, d0))
    return (av(n, nome_c, "1.05in"), nome_c, cargo, linhas)


def pg_quem():
    cards = [ficha(n) for n in board]
    fot = [n for n in board if foto_path(n)]
    ini = [nome_de(n) for n in board if not foto_path(n)]
    cred = collections.defaultdict(list)
    for n in fot:
        p = DIRIG.get(n) or {}
        m_ = re.search(r"cr[eé]dito:?\s*([^;]+)$", p.get("foto_licenca") or "")
        fonte = "Flickr oficial da " + NOME + (f", crédito {m_.group(1).strip()}" if m_ else "") if "flickr" in (p.get("foto_fonte") or "") else ("retrato fornecido pelo Grupo Nery; o oficial da agência só existe em baixa resolução" if p.get("foto_busca_oficial") else "retrato fornecido pelo Grupo Nery") if "enviada pelo usuário" in (p.get("foto_nota") or "") or "Foto enviada pelo usuário" in (p.get("foto_nota") or "") else f"gov.br/{AG}"
        cred[fonte].append(nome_de(n))
    notas = ("Fotos: " + "; ".join(f"{k} ({', '.join(v)})" for k, v in cred.items()) + "." if cred else "") + (f" Sem retrato oficial com resolução suficiente (iniciais): {', '.join(ini)}." if ini else "")
    ast = (" * ato sem link do DOU conferido: " + "; ".join(f"{a.split()[0]} {a.split()[-1]}" for a, b in ASTER) + ".") if ASTER else ""
    antes = (" Votos anteriores ao ato (período anterior ainda não cadastrado): " + "; ".join(f"{a.split()[0]} {a.split()[-1]} desde {fmtd(b)}" for a, b in ANTES_VOTOS) + ".") if ANTES_VOTOS else ""
    return d.tecnica("01 · Quem decide", f"Diretoria em exercício em {fmtd(ULT)}", d.quem_decide(cards), AG,
                     (notas + ast + antes).strip() + f" Votos: registros em itens de pauta de {fmtd(DESDE)} a {fmtd(ULT)}, sem itens em bloco.")


# ------------------------------------------------------------------ 03 controle por cadeira
def pg_cadeiras():
    DQ = datetime.date(datetime.date.fromisoformat(ULT).year - 4, 1, 1).isoformat()
    cads = [{**cd, "ocupantes": [dict(o) for o in cd["ocupantes"]]} for cd in CAD]
    for k, cd in enumerate(cads):
        for o in cd["ocupantes"]: o["decreto"] = f"§ATO{k}§"
    html_q = d.quadro_mandatos(cads, desde=DQ, ate=HOJE.isoformat(), foto_fn=lambda ch: av(ch, nome_de(ch) if ch in ATUAIS else ch))
    partes = html_q.split('<div class="qr">')
    fd = lambda x: datetime.date.fromisoformat(str(x)[:10]).strftime("%d/%m/%Y") if x and len(str(x)) >= 10 else (str(x) if x else "—")
    atuais_chaves = {o["nome_chave"] for cd in CAD for o in cd["ocupantes"] if not o.get("saida")}
    chave_de = {o["nome"]: o["nome_chave"] for cd in CAD for o in cd["ocupantes"]}
    ast = []
    def lab_hist(o, ex=True):
        a, b = (o.get("posse") or o["inicio"])[:7], (o.get("saida") or "")[:7]
        if eh_tit(o):
            lab = ("diretora" if o["_fem"] else "diretor") if o["nome_chave"] in atuais_chaves else pm.ex_marca(o["nome_chave"], MAND, completo=False).split(" (", 1)[1].rstrip(")").split(",")[0]
            return lab, (f"{a[:4]}–{b[:4]}" if b else f"desde {a[:4]}")
        base = (o.get("tipo_curto") or o["tipo"]).split(",")[0].split(" (")[0]
        return (base if o["nome_chave"] in atuais_chaves else "ex-" + base), (f"{mm_aaaa(a)} a {mm_aaaa(b)}" if b else f"desde {mm_aaaa(a)}")
    for k, cd in enumerate(CAD):
        if k + 1 >= len(partes): break
        row = partes[k + 1]
        oc = [o for o in cd["ocupantes"] if (o.get("saida") or o.get("fim_legal") or HOJE.isoformat()) >= DQ]
        atual = next((o for o in oc if not o.get("saida") and (o.get("posse") or o.get("inicio") or "9") <= HOJE.isoformat() and (o.get("fim_legal") or "9") >= HOJE.isoformat()), None)
        if atual:
            ato_l = ato_html(atual["ato"]) + (" <i>(fim a conferir)</i>" if atual["ato"].get("nota") else "")
            if atual["ato"].get("incerto"): ast.append(atual["nome"])
            _mm = (atual.get("_m") or {}); _per = [x for x in (_mm.get("periodos") or []) if x.get("de")]
            if eh_tit(atual) and len(_per) >= 2 and re.search(r"recondu", str(_per[-1].get("tipo", "")), re.I) and _per[-1]["de"] > (_per[0].get("ate") or ""):
                info = f"Titular · recondução desde {fd(_per[-1]['de'])} → {fd(atual['fim_legal'])} (1º mandato {fd(_per[0]['de'])} a {fd(_per[0]['ate'])})"
            elif eh_tit(atual):
                info = f"Titular{' · ' + str(atual['ordem_mandato']) + 'º mandato' if atual.get('ordem_mandato') else ''} · mandato {fd(atual['inicio'])} → {fd(atual['fim_legal'])}" + (f" · posse {fd(atual['posse'])}" if atual.get("posse") and atual["posse"] != atual["inicio"] else "")
            else:
                info = f"{E(vaga_texto(cd).split(',')[0].capitalize())} · designação em {fd(atual['inicio'])}, sem prazo fixo"
            _outra = next((c2 for c2 in CAD if c2 is not cd for o2 in c2["ocupantes"] if o2["nome"] == atual["nome"] and not o2.get("saida")), None)
            if _outra:   # mesma pessoa em duas cadeiras (titular numa, interina na outra): diz que acumula, sem parecer duas pessoas
                info += f" · acumula: {'titular da cadeira ' + _outra['cadeira'] if not eh_tit(atual) else 'interino(a) na ' + _outra['cadeira']}"
            row = re.sub(r'(<div class="qa">.*?<div>)<b>(.*?)</b><span>.*?</span><span>.*?</span><span>.*?</span></div>', lambda m_: f'{m_.group(1)}<b>{m_.group(2)}</b><span>{info}</span><span>{ato_l}</span></div>', row, count=1, flags=re.S)
        else:
            row = row.replace("sem titular em exercício", E(vaga_texto(cd)))
        hs = []
        for o in oc:
            if o is atual: continue
            lab, per = lab_hist(o)
            hs.append(f"{E(o['nome'])} ({E(lab)}, {per})")
        row = re.sub(r'<div class="qh">.*?</div>', lambda m_: '<div class="qh">' + (" · ".join(reversed(hs)) or "sem ocupante anterior no período") + "</div>", row, count=1, flags=re.S)
        # rótulos dentro das barras: ex-diretor e substituto com a marca; barra estreita fica sem texto (o histórico abaixo diz quem foi)
        def barra(m_):
            cls, esq, larg, nome, _ = m_.group(1), m_.group(2), float(m_.group(3)), m_.group(4), m_.group(5)
            nome_raw = nome.replace("&#x27;", "'")
            o = next((x for x in cd["ocupantes"] if x["nome"] == nome_raw), None)
            if cls == "qt" or not o or larg < 22: txt = E(nome_raw) if (cls == "qt" and larg > 9) else ""
            else:
                lab, per = lab_hist(o); txt = f"{E(nome_raw)} ({E(lab)}, {per})"
            return f'<i class="{cls}" style="left:{esq}%;width:{larg}%" title="{nome}"><em>{txt}</em></i>'
        row = re.sub(r'<i class="(q[txs])" style="left:([\d.]+)%;width:([\d.]+)%" title="([^"]*)"><em>(.*?)</em></i>', barra, row)
        partes[k + 1] = row
    corpo = '<div class="qr">'.join(partes)
    n_atuais = sum(1 for cd in CAD for o in cd["ocupantes"] if not o.get("saida"))
    ast_t = (" * ato sem link do DOU conferido: " + ("todos os ocupantes em exercício" if len(set(ast)) >= n_atuais else ", ".join(dict.fromkeys(ast))) + ".") if ast else ""
    if FIMPEND:  # agrupa pelo motivo: «fim ou posse a conferir» e «o decreto não traz a data de fim» não se repetem por nome
        por_m = collections.defaultdict(list)
        for a, b in FIMPEND: por_m[b].append(nome_de(a))
        ast_t += " Fim a conferir no DOU: " + "; ".join(", ".join(v_) + ("" if b == fim_motivo("") else f" ({b})") for b, v_ in por_m.items()) + "."
    n_v = len(VAGAS)
    tit = (f"Controle por cadeira: {n_v} cadeira{'s' if n_v != 1 else ''} sem titular, com substituto em exercício" if n_v else "Controle por cadeira: todas as cadeiras com titular")
    return d.tecnica("02 · Mandatos", tit, corpo, AG,
                     f"Linha do tempo de {DQ[:4]} a {fmtd(HOJE.isoformat())}. Vaga = intervalo entre o fim do mandato e a posse do sucessor (mandatos.json, vacancias.json); «vaga desde» é o dia seguinte ao fim do mandato do titular. Substituto e interino não têm mandato próprio." + ast_t)


# ------------------------------------------------------------------ 04 quem relata
def rot_papel(n):
    return E(papel(n))


def ult_evento(vs, buckets, falas=False):
    for v in reversed(vs):
        if v["b"] in buckets:
            if falas and not pv.fala_posicao(v): continue
            return v
    return None


ESPACOS = re.compile(r"\s+")
assunto_c = lambda v, n: E(pv.corte_limpo(ESPACOS.sub(" ", v["assunto"] or ""), n))


def pg_relata(titulo="Quem mais relata e em quais temas"):
    leg_ = leg((TOT["n"], "registros de voto"), [(TOT["relatou"], "relatou"), (TOT["acompanhou"], "acompanhou o relator"), (TOT["divergiu"], "divergiu ou vencido"), (TOT["vista"], "pediu vista"), (TOT["outro"], "não votou, retirada ou outro")])
    linhas = []
    for n in board:
        vs, r = VD[n], RS[n]
        rel = [v for v in vs if v["b"] == "relatou"]
        tcount = collections.Counter()
        for v in rel:
            for (t,) in c.execute("select tema from item_temas where item_id=?", (v["item_id"],)): tcount[rot_tema(t)] += 1
        temas = " · ".join(f"{E(t)} <b>{k}</b>" for t, k in tcount.most_common(3)) or "—"
        dist = r["desfechos"]
        dec_l = [(k, dist[k]) for k in ("Aprovado", "Aprovado por maioria", "Provido", "Negado", "Rejeitado", "Prejudicado", "Ver cartão") if dist.get(k)]
        sem_l = [(k, dist[k]) for k in ("Vista concedida", "Adiado", "Sem deliberação") if dist.get(k)]
        fim = " · ".join(f"{E(k)} <b>{v}</b>" for k, v in dec_l) or "sem relatoria decidida"
        if sem_l: fim += "<small>Sem decisão na sessão: " + ", ".join(f"{E(k)} {v}" for k, v in sem_l) + "</small>"
        ev = rel[-1] if rel else None
        evh = f"{fmtd(ev['data'][:10])} · {assunto_c(ev, 48)}<small>{E(ev['rotulo'])} · <a href=\"{pv.link(ev)}\">vídeo no minuto</a></small>" if ev else "—"
        share = (f" ({pv.pct(r['relatou'], r['n'])})" if r["n"] >= 20 else " (n baixo)")
        linhas.append([f"<b>{E(nome_de(n))}</b><small>{rot_papel(n)}</small>", f"<b>{r['relatou']}</b> de {r['n']}{share}" + (f"<small>{r['retirada']} retirada{'s' if r['retirada'] != 1 else ''} de pauta fora</small>" if r["retirada"] else ""), temas, fim, evh])
    tab = d.tabela(["Diretor", "Relatorias", "Temas das relatorias", "Como terminaram os itens relatados", "Última relatoria"], linhas, ["13%", "13%", "21%", "30%", "23%"])
    return d.tecnica("03 · Quem relata", titulo, leg_ + '<div class="roomy">' + tab + "</div>", AG,
                     f"Janela {fmtd(DESDE)} a {fmtd(ULT)}, diretores em exercício. Relatoria = diretor relator do item (item retirado de pauta não conta). Tema = classificação automática (um item pode ter mais de um tema). Desfecho = campo «resultado» da ata; Vista concedida, Adiado e Sem deliberação não são decisão.")


# ------------------------------------------------------------------ 05 quem diverge
def pg_diverge(titulo="Quem diverge, pede vista ou é vencido"):
    leg_ = leg((TOT["base_pos"], "votos de quem não relatou, em itens decididos"), [(TOT["acomp_dec"], "acompanhou o relator"), (TOT["div_dec"], "divergiu ou ficou vencido")])
    linhas = []
    for n in board:
        vs, r = VD[n], RS[n]
        bp = r["base_pos"]; nb = " (n baixo)" if bp < 20 else ""
        ev = ult_evento(vs, ("divergiu", "vista"), falas=True)
        if ev:
            evh = f"<b>{'Vista' if ev['b'] == 'vista' else 'Divergência'}</b> {fmtd(ev['data'][:10])} · {assunto_c(ev, 50)}<small><i>«{E(pv.fala_posicao(ev, 120))}»</i> <a href=\"{pv.link(ev)}\">vídeo no minuto</a></small>"
        else:
            ev = ult_evento(vs, ("divergiu", "vista"))
            evh = (f"<b>{'Vista' if ev['b'] == 'vista' else 'Divergência'}</b> {fmtd(ev['data'][:10])} · {assunto_c(ev, 50)}<small>sem fala própria localizada no minuto · <a href=\"{pv.link_item(ev)}\">vídeo do item</a></small>") if ev else "sem divergência nem vista na janela"
        linhas.append([f"<b>{E(nome_de(n))}</b><small>{rot_papel(n)}</small>", f"<b>{pv.pct(r['acomp_dec'], bp)}</b> ({r['acomp_dec']} de {bp}){nb}", f"<b>{r['div_dec']}</b> ({pv.pct(r['div_dec'], bp)}){nb}",
                       f"<b>{r['vista']}</b>", f"{r['rel_vencida']} de {r['rel_dec']}" + (" (n baixo)" if r["rel_dec"] < 20 else ""), evh])
    tab = d.tabela(["Diretor", "Acompanhou o relator", "Divergiu ou vencido", "Vista", "Relatoria vencida (pela ata)", "Último caso, com a fala do diretor no minuto"], linhas, ["13%", "13%", "13%", "6%", "11%", "44%"])
    return d.tecnica("04 · Quem diverge", titulo, leg_ + '<div class="mid">' + tab + "</div>", AG,
                     f"Janela {fmtd(DESDE)} a {fmtd(ULT)}: {TOT['vista']} registros de vista e {TOT['rel_vencida']} relatorias vencidas (só quando a ata diz que o relator perdeu) em {TOT['rel_dec']} decididas. Percentual = votos de quem não relatou, em itens com deliberação; voto-vista que prevaleceu não é divergência; vista, retirada e adiamento não são decisão. Fala só quando o trecho do minuto traz a posição do próprio diretor; a legenda automática pode errar nomes e valores.")


# ------------------------------------------------------------------ 06 tema do cliente + superintendentes
def itens_tema(desde, slug=None):
    """Itens do tema: regex_tema do cliente (sem a entidade: é o tema, não a empresa) ou, sem cliente, um tema de item_temas."""
    if slug:
        ids = {r[0] for r in c.execute("select it.item_id from item_temas it join itens i on i.id=it.item_id join reunioes r on r.id=i.reuniao_id where it.tema=? and r.data>=?", (slug, desde))}
        return ids
    rxt = re.compile(EMP["regex_tema"], re.I)
    exc = re.compile(EMP["regex_excluir"], re.I) if EMP.get("regex_excluir") else None
    sem_int = lambda i: re.sub(r"gera[cç][aã]o,? (e )?transmiss[aã]o( e distribui[cç][aã]o)?|transmiss[aã]o e distribui[cç][aã]o|distribui[cç][aã]o e transmiss[aã]o", " ", i["interessado"] or "", flags=re.I)
    its = []
    for i in c.execute("select i.*, r.data, r.numero, r.video_id from itens i join reunioes r on r.id=i.reuniao_id where r.data>=? order by r.data, i.id", (desde,)):
        i = dict(i)
        if d.eh_bloco(i) or RE.BLOCO.search(f"{i['interessado']} {i['assunto']}"): continue
        if not rxt.search(RE.RAP_PERT.sub("", f"{i['assunto'] or ''} {i['resumo'] or ''}") + " " + sem_int(i)): continue
        if exc and exc.search(f"{i['assunto']} {i['interessado']}"): continue
        its.append(i)
    return {i["id"] for i in RE.dedup(its)}


def sups_do_tema(its_texto):
    sup = ld(f"{D}/superintendentes.json", [])
    out = []
    for s in sup:
        f = f"{D}/dirigentes/{pm.slug(s.get('nome', ''))}.json"
        if os.path.exists(f): s.update({k: v for k, v in json.load(open(f, encoding="utf-8")).items() if v and k in ("nome", "cargo", "unidade", "formacao", "minibio", "foto", "sigla")})
        uni = s.get("unidade") or s.get("superintendencia") or ""
        if not re.match(r"Superintend", uni): continue
        sg = s.get("sigla") or (re.search(r"\(([A-Z/]{2,6})\)", uni) or [None, None])[1]
        if not sg: continue
        k = sum(1 for t in its_texto if re.search(r"\b" + re.escape(sg) + r"\b", t))
        if k: out.append((k, sg, s))
    return sorted(out, key=lambda x: -x[0])[:4]


def textos_itens(ids):
    if not ids: return []
    return [" ".join(str(x or "") for x in r_) for r_ in c.execute("select relator_texto, resumo, assunto, interessado from itens where id in (%s)" % ",".join(map(str, ids)))]


def _av_sup(s, nome):
    f = s.get("foto") if s.get("foto") and os.path.exists(s["foto"]) else None
    if f: return f'<div class="av" style="background-image:url({d.b64(f)})"></div>'
    return '<div class="av ini">' + E("".join(w[0] for w in nome.split()[:2]).upper()) + "</div>"


def tema_padrao():
    return c.execute("select tema from item_temas it join itens i on i.id=it.item_id join reunioes r on r.id=i.reuniao_id where r.data>=? group by 1 order by count(*) desc limit 1", (DESDE,)).fetchone()[0]


def pg_tema(slug=None, titulo=None):
    if not (EMP.get("regex_tema") or slug): slug = tema_padrao()
    com_cliente = bool(EMP.get("regex_tema")) and not slug
    rot = (EMP.get("recorte_rotulo") or "tema do cliente") if com_cliente else rot_tema(slug)
    rot_c = re.split(r"[:;]", rot)[0].strip()  # «GLP», «transmissão»
    ids = itens_tema(DESDE, slug)
    janela, ampliou = DESDE, ""
    if len(ids) < 20 and DESDE > BASE_INI:  # tema raro na janela: amplia para toda a base
        ampliou = f" A janela de {DESDE_TXT} tinha só {len(ids)} itens do tema; ampliada para toda a base, a partir de {fmtd(BASE_INI)}."
        ids, janela = itens_tema(BASE_INI, slug), BASE_INI
    vt = pv.classificar(pv.carregar(c, janela, ULT, ids))
    item_v = {v["item_id"]: v for v in vt}
    dec = sum(1 for v in item_v.values() if v["dec"]); sem = len(ids) - dec
    linhas = []; n_reg = 0
    for n in board:
        vs = [v for v in vt if v["diretor"] == n]; r = pv.resumo(vs); n_reg += r["n"]
        linhas.append([f"<b>{E(nome_de(n))}</b><small>{rot_papel(n)}</small>", f"<b>{r['n']}</b>" + (" (n baixo)" if r["n"] < 20 else ""), r["relatou"], r["acompanhou"], r["divergiu"], r["vista"], r["outro"], fmtd(vs[-1]["data"][:10]) if vs else "sem voto no tema"])
    tab = '<div class="ln">' + d.tabela(["Diretor", "Votos", "Relatou", "Acompanhou", "Divergiu ou vencido", "Vista", "Outro", "Último voto"], linhas, ["24%", "11%", "9%", "12%", "14%", "7%", "8%", "15%"]) + "</div>"
    leg_ = d.legenda_visual((len(ids), f"itens de {rot_c}"), [(dec, "com decisão da diretoria"), (sem, "sem decisão (retirada, adiamento, vista)")])
    sp = sups_do_tema(textos_itens(ids))
    if sp:
        cards = ""
        for k, sg, s in sp:
            nome = s.get("nome_completo") or s.get("nome")
            cards += f'<div class="sgc">{_av_sup(s, nome)}<div><b>{E(nome)}</b><span>{E(pv.corte_limpo(s.get("cargo") or "", 78))}</span><p>{E(sg)} citada em {k} de {len(ids)} itens do tema</p></div></div>'
        sup_h = f'<div class="h3s">Superintendências mais citadas nos itens do tema</div><div class="sgs">{cards}</div>'
    else:
        # sem superintendentes cadastrados: avisa o que falta e usa o espaço com os itens mais recentes do tema (evidência, com link no minuto)
        rec = c.execute("select i.id, i.assunto, i.ts, i.relator, r.data, r.video_id from itens i join reunioes r on r.id=i.reuniao_id where i.id in (%s) order by r.data desc, i.id desc limit 3" % ",".join(map(str, ids or [0]))).fetchall()
        lin_r = [[fmtd(x["data"][:10]), assunto_c(dict(x), 70), E(nome_de(x["relator"]) if x["relator"] in ATUAIS else (x["relator"] or "—")), E(DF.rotulo_item(c, x["id"])[0]), f'<a href="{pv.mapa_tema.link(x["video_id"], x["ts"])}">vídeo no minuto</a>'] for x in rec]
        sup_h = (f'<div class="h3s">Superintendentes</div><p class="fl">Superintendentes de {NOME}: não localizado em {D}/superintendentes.json até {fmtd(HOJE.isoformat())} (levantar com o agente pesquisador-dirigentes).</p>'
                 + (f'<div class="h3s">Últimos itens do tema (mais recentes primeiro)</div><div class="dense">' + d.tabela(["Data", "Item", "Relator", "Como terminou", "Link"], lin_r, ["9%", "46%", "22%", "13%", "10%"]) + "</div>" if lin_r else ""))
    fim = f"Recorte: {EMP['recorte_rotulo']}." if com_cliente and EMP.get("recorte_rotulo") else f"Tema: {rot}."
    return d.tecnica("05 · Tema do cliente", titulo or f"Como cada diretor votou em {rot_c}", leg_ + tab + sup_h, AG,
                     fim + f" Janela {fmtd(janela)} a {fmtd(ULT)}; {n_reg} registros de voto da diretoria atual.{ampliou} Itens do tema por palavras do assunto, sem a empresa (é o tema, não a parte); item repetido na mesma sessão conta uma vez. Superintendência citada = a sigla consta da ata do item; não indica posição.")


# ------------------------------------------------------------------ 07 cobertura
def pg_cobertura():
    V = [json.loads(l) for l in open(f"{D}/videos.jsonl", encoding="utf-8")]
    ini = BASE_INI[:4]
    V = [v for v in V if v.get("tipo") == "diretoria" and not v.get("duplicata_de") and (v.get("data") or "")[:4] >= ini]
    tx = lambda v: os.path.exists(f"{D}/transcricoes/{v['id']}.json")
    an = lambda v: os.path.exists(f"{D}/analise/{v['id']}.analise.json")
    N, T, A = len(V), sum(1 for v in V if tx(v)), sum(1 for v in V if an(v))
    sess = set()
    for r_ in c.execute("select data, numero from reunioes where coalesce(formato,'') not like '%comemorativ%'"):
        if re.match(r"\d{4}-\d{2}-\d{2}", r_[0] or ""):
            mn = re.match(r"\s*(\d+)", str(r_[1] or "")); k = (mn.group(1) if mn else "", "E" if re.search(r"extraordin|RPE", str(r_[1] or ""), re.I) else "O")
            d0 = datetime.date.fromisoformat(r_[0][:10])
            if any(x[1] == k and k[0] and abs((x[0] - d0).days) <= 1 for x in sess): continue
            sess.add((d0, k))
    n_it = c.execute("select count(*) from itens").fetchone()[0]; n_v = c.execute("select count(*) from votos").fetchone()[0]
    LAC = {a: v for a, v in QL.clipes_sem_analise(AG).items() if a >= ini}
    leg_ = leg((N, "vídeos de reuniões da diretoria no canal"), [(A, "analisados item a item"), (T - A, "com texto, ainda sem análise"), (N - T, "sem texto (sem legenda ou na fila do áudio)")],
               [f"base de {fmtd(BASE_INI)} a {fmtd(ULT)}", f"{len(sess)} sessões (datas distintas)", f"{n_it} itens e {n_v} votos"] + [f"{a} incompleto: clipes por item sem leitura" for a in LAC])
    # por ano
    por = collections.defaultdict(lambda: [0, 0, 0, set(), 0, 0])
    for v in V:
        a = (v.get("data") or "????")[:4]; x = por[a]; x[0] += 1; x[1] += tx(v); x[2] += an(v)
    for r_ in c.execute("select substr(r.data,1,4) a, count(distinct r.data), count(i.id) from reunioes r left join itens i on i.reuniao_id=r.id group by 1"): por[r_[0]][4] = r_[1]; por[r_[0]][5] = r_[2]
    desde_ano = lambda a: " (parcial)" if a in LAC else f" (a partir de {BASE_INI[8:10]}/{BASE_INI[5:7]})" if a == BASE_INI[:4] and BASE_INI[5:] > "01-31" else ""
    anos_l = [[a + desde_ano(a), x[0], x[1], x[2], x[4], x[5]] for a, x in sorted(por.items(), reverse=True) if re.match(r"20\d\d", a)]
    tab_ano = d.tabela(["Ano", "Vídeos", "Com texto", "Analisados", "Sessões", "Itens"], anos_l, ["22%", "14%", "16%", "18%", "15%", "15%"])
    ocs = [o for cd in CAD for o in cd["ocupantes"] if not o.get("saida")]
    n_conf = sum(1 for o in ocs if not o["ato"]["incerto"])
    cal = ld(f"{D}/calendario.json", [])
    futuras = sorted([x for x in cal if re.match(r"\d{4}-\d{2}-\d{2}$", x.get("data") or "") and x["data"] > HOJE.isoformat()], key=lambda x: x["data"])[:3]
    cal_t = ("; ".join(f"{fmtd(x['data'])} ({E(x.get('reuniao') or 'reunião')})" for x in futuras) + ", calendário oficial da agência") if futuras else f"não localizado em {D}/calendario.json até {fmtd(HOJE.isoformat())}; cadastrar o calendário oficial (skill calendario-agencias)"
    q = QL.resumo(AG) or "taxa da conferência cega não disponível para esta agência"
    faltas = []
    lista = lambda xs, tot: f"{len(xs)} de {tot} ocupantes em exercício" if len(xs) > 2 else ", ".join(xs)  # nomes só quando poucos; o detalhe por pessoa está nas páginas 2 e 3
    if not ld(f"{D}/superintendentes.json", []): faltas.append(f"superintendentes: não localizado em {D}/superintendentes.json até {fmtd(HOJE.isoformat())}")
    sem_foto = [nome_de(n) for n in board if not foto_path(n)]
    if sem_foto: faltas.append("retrato oficial com resolução suficiente: " + lista(sem_foto, len(board)) + " (iniciais nas páginas 2 e 3)")
    pend = [nome_de(o["nome_chave"]) for o in ocs if o["ato"]["incerto"]]
    if pend: faltas.append("ato sem link do DOU conferido: " + lista(pend, len(ocs)))
    if FIMPEND: faltas.append("fim do mandato a conferir no DOU: " + lista([nome_de(a) for a, _ in FIMPEND], len(ocs)))
    if VAGAS: faltas.append("cadeira sem titular: " + "; ".join(f"{cd['cadeira']} desde {fmtd(cd['_vaga_desde'])}" for cd in VAGAS))
    linhas = [["<b>Atualizado até</b>", f"reunião de {fmtd(ULT)}; primeira reunião na base: {fmtd(BASE_INI)}" + (" (ano parcial)" if LAC.get(BASE_INI[:4]) else "")],
              ["<b>Mandatos e atos</b>", f"{n_conf} de {len(ocs)} ocupantes em exercício com ato do DOU conferido (link no quadro); fontes: mandatos.json, vacancias.json e páginas oficiais de composição"],
              ["<b>Próximas reuniões</b>", cal_t],
              ["<b>Conferência cega</b>", E(q) + ". Mede consistência entre dois leitores da mesma legenda, não verdade absoluta."],
              ["<b>O que não temos</b>", E("; ".join(faltas)) if faltas else "nada pendente nos itens acima"]]
    corpo = leg_ + '<div class="dense">' + d.grade(d.conceito("", "Cobertura por ano", "", texto=tab_ano), d.conceito("", "Fontes, atualização e lacunas", "", texto=d.tabela(["Tema", "Situação"], linhas, ["22%", "78%"])), cols=2) + "</div>"
    return d.tecnica("06 · Base e cobertura", "Até onde a base vai e o que ainda falta", corpo, AG,
                     "Vídeo = arquivo do canal (sessões em partes e clipes por item contam cada um); sessão = data distinta. Legenda automática: nomes e valores podem errar; itens sigilosos e votos escritos completos (SEI) não estão nos vídeos.")


# ------------------------------------------------------------------ capa
def pg_capa():
    n_sess = len({r_[0][:10] for r_ in c.execute("select data from reunioes where data>=?", (DESDE,))})
    ocs = [o for cd in CAD for o in cd["ocupantes"] if not o.get("saida")]
    n_conf = sum(1 for o in ocs if not o["ato"]["incerto"])
    kp = [(f"{N_TIT} + {N_SUB}" if N_SUB else f"{N_TIT}", ("titulares + " + (f"{N_SUB} substituto em exercício" if N_SUB == 1 else f"{N_SUB} substitutos em exercício")) if N_SUB else "titulares em exercício"),
          (f"{len(VAGAS)}", "cadeira sem titular" if len(VAGAS) == 1 else "cadeiras sem titular"),
          (f"{n_conf} de {len(ocs)}", "atos de nomeação com link do DOU conferido"),
          (f"{n_sess}", f"datas de reunião lidas desde {DESDE_TXT}")]
    return d.capa(KIT["capa"], "50% 55%", f"Diretoria e mandatos · {NOME}", f"Quem decide na {NOME}",
                  f"Diretoria, mandatos por cadeira e votos nos temas de {EMPRESA}" if EMPRESA else "Diretoria, mandatos por cadeira e votos",
                  ("Exemplo com dados públicos. " if EXEMPLO else "") + f"Reuniões públicas da diretoria de {mm_aaaa(BASE_INI)} a {fmtd(ULT)}; atos do Diário Oficial e páginas oficiais da agência.", kp, logo_cliente=LOGO)


# ------------------------------------------------------------------ montagem
if arg("--fragmentos"):  # usado por demonstrativo.py: devolve só as páginas «Diretoria em exercício» e «Controle por cadeira» + o CSS extra
    json.dump({"css": d.CSS[len(_CSS0):], "quem": pg_quem(), "cadeiras": pg_cadeiras(), "board": board, "ult": ULT, "n_tit": N_TIT, "n_sub": N_SUB, "vagas": len(VAGAS)}, open(arg("--fragmentos"), "w", encoding="utf-8"), ensure_ascii=False)
    print("fragmentos", arg("--fragmentos")); sys.exit(0)
PERG = ld(arg("--perguntas"), None) if arg("--perguntas") else None
S = [pg_quem(), pg_cadeiras()]
if PERG:
    for q in PERG:
        m_ = q.get("metrica", "relata")
        S.append(pg_diverge(q.get("titulo") or "Quem diverge, pede vista ou é vencido") if m_ == "diverge" else pg_tema(q.get("tema"), q.get("titulo")) if m_ == "tema" else pg_relata(q.get("titulo") or "Quem mais relata e em quais temas"))
else:
    S += [pg_relata(), pg_diverge()]
    if not MIOLO: S.append(pg_tema())
    else:
        if sups_do_tema(textos_itens({r_[0] for r_ in c.execute("select i.id from itens i join reunioes r on r.id=i.reuniao_id where r.data>=?", (DESDE,))})): S.append(pg_tema())
if not MIOLO: S = [pg_capa()] + S + [pg_cobertura()]
pdf_leve.EX_ANOS = {n: pm.anos(max([x for x in MAND if x["diretor"] == n], key=lambda x: str(x.get("inicio") or ""))) for n in {x["diretor"] for x in MAND} if " " in n and n not in board}  # marca_ex: «(ex-diretor, AAAA–AAAA)»
print(d.documento(S, f"Diretoria e mandatos: {NOME}", f"{OUT}/diretoria_{AG}"), len(S), "páginas")
