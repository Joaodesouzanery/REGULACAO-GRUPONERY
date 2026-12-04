"""Carrega data/analise/*.analise.json em data/regulacao.db (tabelas de schema2.sql) e normaliza diretores, temas e categorias de voto."""
import json, glob, re, sqlite3, os
DIRETORES = ["Guilherme Sampaio", "Felipe Queiroz", "Lucas Asfor", "Alex Azevedo", "Marcelo Fonseca", "Alessandro Baumgarten", "Amaral Filho", "Severino Medeiros", "Rafael Vitale", "Luciano Lourenço", "Davi Barreto", "Fábio Rogério", "Cristiano Della Giustina", "Alexandre Porto", "Marcelo Vinaud", "Weber Ciloni", "Eduardo Marra", "Menezes (nome incerto)", "Mário Rodrigues Junior", "Elisabeth Braga"]
ALIAS = {"Mário Rodrigues Junior": r"m[áa]rio|rodrigues j", "Elisabeth Braga": r"elisabeth|elizabete|elizabeth", "Alexandre Porto": r"alexandre|\bporto\b", "Marcelo Vinaud": r"vinaud|vinor|renn[óo]r?\b", "Weber Ciloni": r"weber|ciloni|cilloni", "Eduardo Marra": r"marra", "Menezes (nome incerto)": r"menezes|moacir", "Amaral Filho": r"amaral", "Guilherme Sampaio": r"guilherme", "Felipe Queiroz": r"felipe", "Lucas Asfor": r"lucas",
         "Alex Azevedo": r"alex", "Marcelo Fonseca": r"marcelo", "Alessandro Baumgarten": r"alessandro", "Severino Medeiros": r"severino", "Rafael Vitale": r"vital[eií]", "Luciano Lourenço": r"luciano", "Davi Barreto": r"davi", "Fábio Rogério": r"f[áa]bio", "Cristiano Della Giustina": r"cristiano|giustina|justino"}
# Outras agências: data/config_agencia.json (via pipeline/ag.sh) substitui diretores, apelidos, temas e nomes para falas.
CFG_AG = json.load(open("data/config_agencia.json")) if os.path.exists("data/config_agencia.json") else None
if CFG_AG: DIRETORES = CFG_AG["diretores"]; ALIAS = CFG_AG["alias"]
def canon(s):
    s = (s or "").lower()
    if "não identificado" in s or "nao identificado" in s: return None
    for n, rx in ALIAS.items():
        if re.search(rx, s, re.I): return n
    return None
TEMAS = [  # (tema normalizado, regex sobre as tags livres do item)
    ("onibus", r"ônibus|passageiros|fretamento|semiurbano|autorizaç(ão|ões) de mercado|TAR\b"),
    ("onibus_fretamento", r"fretamento"),
    ("onibus_regular", r"transporte regular|\bTARs?\b|autorizaç(ão|ões) de mercado|cassação de mercados"),
    ("onibus_semiurbano", r"semiurbano"),
    ("cargas", r"cargas|frete|RNTRC|CIOT"),
    ("concessoes_rodoviarias", r"concess(ão|ões) rodovi|ato de outorga|transfer[êe]ncia de controle"),
    ("pedagio_freeflow", r"pedágio|free flow"),
    ("tarifa_modicidade", r"tarifa|modicidade"),
    ("reequilibrio_contratual", r"reequil|fator D|revis(ão|ões) (extra)?ordin|termo aditivo|idoneidade"),
    ("ferrovias", r"ferrov|ISF|saturaç|autorização ferroviária|interoperab"),
    ("fiscalizacao_sancoes", r"fiscaliza|sanç|cautelar|cassa|reincid|infraç"),
    ("sandbox_inovacao", r"sandbox|inovaç"),
    ("participacao_social", r"participa[çc]ão social|audi[êe]ncia"),
    ("leilao_otimizacao", r"leil[ãa]o|otimiza|solução consensual|processo competitivo|relicita"),
    ("sustentabilidade", r"sustentab|ESG|ambient|PSI"),
    ("institucional", r"institucional|governan|procedimento|inova[çc]ão\b.*interna|regimento"),
    ("regulacao_normativa", r"regula[çc]ão normativa|resolu"),
    ("judicializacao", r"judicial|STF|TRF"),
]
if CFG_AG: TEMAS = [tuple(x) for x in CFG_AG["temas"]]
def temas_de(it):
    tags = it.get("tema") or []
    if isinstance(tags, str): tags = [tags]
    txt = " | ".join(tags)
    out = {n for n, rx in TEMAS if re.search(rx, txt, re.I)}
    return sorted(out) or ["outros"]
def categoria(v, relator):
    s = (v.get("voto") or "").lower()
    if "não captado" in s: return "nao_captado"
    if ("pede vista" in s or s.strip() == "pede vista" or "concede vista" in s) and "voto-vista" not in s: return "vista"
    if re.search(r"não votou|nao votou|sem voto", s) and "voto-vista" not in s: return "nao_votou"
    if re.search(r"vencid[oa]", s): return "vencido"  # «vencida» (diretora) também
    if re.search(r"acompanha o (revisor|voto-vista)", s) and "relator" not in s[:8]: return "revisor_acompanha"
    if re.search(r"n[ãa]o acompanha|n[ãa]o tenho como acompanhar|^diverge|diverg[eê]ncia (do|ao) relator", s) and "voto-vista" not in s and "revisor" not in s: return "diverge"
    if "voto-vista" in s or "revisor" in s:
        return "revisor_diverge" if "diverg" in s else "revisor_acompanha"
    if "relator" in s and canon(v["diretor"]) == relator and not s.startswith("acompanha"): return "relator"
    if re.search(r"mant[ée]m o voto", s): return "relator"
    if re.search(r"acompanh|de acordo|adere|ades[ãa]o|sigo|voto com|vota pelo|apoia|proclama", s): return "acompanha"
    return "outro"
_TR = {}
def _segs(vid):
    if vid not in _TR:
        f = f"data/transcricoes/{vid}.json"; _TR[vid] = json.load(open(f)) if os.path.exists(f) else []
    return _TR[vid]
def _seg(ts):
    p = [int(x) for x in re.findall(r"\d+", ts or "")][-3:]
    if not p: return None
    while len(p) < 3: p.insert(0, 0)
    return p[0] * 3600 + p[1] * 60 + p[2]
FALA = {"relator", "vencido", "vista", "revisor_diverge", "revisor_acompanha"}
def trecho_literal(vid, ts, cat, item_ts=None):
    """Frase literal da transcrição a partir do minuto do voto (≈ 3 s antes a 30 s depois).
    trecho_tipo: fala_no_minuto (categorias em que o diretor fala: relator, vista, voto-vista, vencido) ou janela_do_item (quem só acompanha: o minuto é aproximado)."""
    t0 = _seg(ts) if ts else _seg(item_ts)
    S = _segs(vid)
    if t0 is None or not S: return None, None, None
    SAUD = re.compile(r"bom dia|boa tarde|boa noite|cumpriment|sauda[çc][ãa]o|muito obrigad|meus pares|nos acompanham|canal do youtube", re.I)
    for off in (0, 30, 60, 90):  # pula saudações/protocolo do início da fala
        txt = " ".join(x["x"] for x in S if t0 + off - 3 <= x["t"] <= t0 + off + 30).strip()
        if txt and len(SAUD.findall(txt)) < 2: return txt[:600], ("fala_no_minuto" if cat in FALA and ts else "janela_do_item"), t0 + off
    txt = " ".join(x["x"] for x in S if t0 - 3 <= x["t"] <= t0 + 30).strip()
    return (txt[:600] or None), ("fala_no_minuto" if cat in FALA and ts else "janela_do_item"), t0
db = "data/regulacao.db"
if os.path.exists(db): os.remove(db)
c = sqlite3.connect(db); c.executescript(open("pipeline/schema2.sql").read())
n_it = n_v = 0
# vídeos marcados como duplicata (mesma reunião em dois vídeos: data/duplicatas_manuais.json ou duplicata_de em videos.jsonl) não entram na base
_DUPV = set(json.load(open("data/duplicatas_manuais.json"))) if os.path.exists("data/duplicatas_manuais.json") else set()
if os.path.exists("data/videos.jsonl"):
    for _l in open("data/videos.jsonl"):
        _v = json.loads(_l)
        if _v.get("duplicata_de"): _DUPV.add(_v["id"])
for f in sorted(glob.glob("data/analise/*.analise.json")):
    d = json.load(open(f)); r = d["reuniao"]
    if d["meta"]["video_id"] in _DUPV: continue
    cur = c.execute("INSERT INTO reunioes(video_id,numero,data,presidente,formato,observacoes) VALUES(?,?,?,?,?,?)",
        (d["meta"]["video_id"], r["numero"], r["data"], canon(r.get("presidente_da_sessao")), r.get("formato"), " | ".join(r.get("observacoes", []))))
    rid = cur.lastrowid
    pres = {canon(x) for x in r.get("diretores_presentes", [])}
    aus = {canon(x) for x in r.get("ausentes", [])}
    for dn in DIRETORES:
        if dn in pres: c.execute("INSERT INTO presenca VALUES(?,?,1)", (rid, dn))
        elif dn in aus: c.execute("INSERT INTO presenca VALUES(?,?,0)", (rid, dn))
    for it in d["itens"]:
        rel_txt = it.get("relator") or ""
        rel = canon(rel_txt.split(";")[0].split("(")[0]) if rel_txt else None
        rev = canon(rel_txt.split("revisor:")[1]) if "revisor:" in rel_txt else None
        res = it.get("resultado") or ""
        unan = 1 if "unanim" in res.lower() else 0
        cur = c.execute("INSERT INTO itens(reuniao_id,item,ts,processo,interessado,assunto,relator,relator_texto,revisor,resultado,unanime,resumo) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            (rid, it["id"], it.get("ts"), it.get("processo"), it.get("interessado"), it["assunto"], rel, rel_txt, rev, res, unan, it.get("resumo_voto")))
        iid = cur.lastrowid; n_it += 1
        for t in temas_de(it): c.execute("INSERT INTO item_temas VALUES(?,?)", (iid, t))
        just = []
        for v in it.get("votos", []):
            dn = canon(v["diretor"])
            if not dn: continue
            if dn == "Marcelo Fonseca" and str(r["data"]) < "2026-08": continue  # antes de ago/2026 era superintendente, não diretor votante
            cat = categoria(v, rel)
            tr, trt, trt0 = trecho_literal(d["meta"]["video_id"], v.get("ts"), cat, it.get("ts"))
            if tr and re.search(r"\bdiretora?\s+" + re.escape(dn.split()[0]) + r"\b", tr[:80], re.I): tr = trt = trt0 = None  # «Deixa só, diretor Gentil…»: é outra pessoa falando COM o diretor, não fala dele
            c.execute("INSERT INTO votos(item_id,diretor,voto,categoria,ts,justificativa,tom,confianca,eh_relator,trecho,trecho_tipo,trecho_t) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                (iid, dn, v["voto"], cat, v.get("ts"), v.get("justificativa"), v.get("tom"), v.get("confianca"), 1 if dn == rel and cat == "relator" else 0, tr, trt, trt0))
            n_v += 1; just.append(f"{dn}: {v.get('justificativa') or ''}")
        c.execute("INSERT INTO busca VALUES(?,?)", (iid, " ".join(filter(None, [it["assunto"], it.get("interessado"), it.get("resumo_voto"), " ".join(just)]))))
# itens repetidos: a mesma sessão gravada em partes (manhã/tarde) às vezes foi analisada nas duas partes. Mesma data + mesmo nº de item
# + assunto parecido (ou mesmo processo) = o mesmo item; fica a linha mais completa (mais votos, resumo maior). Ver docs/erros_documentos.md (tipo «item em dobro»).
def _pal(t): return {w for w in re.findall(r"[a-zà-ú0-9]{4,}", (t or "").lower())}
import datetime as _dt
_grp = {}
for iid, dt, itn, proc, ass, rsm, nv in c.execute("select i.id, r.data, i.item, coalesce(i.processo,''), i.assunto, coalesce(i.resumo,''), (select count(*) from votos v where v.item_id=i.id) from itens i join reunioes r on r.id=i.reuniao_id").fetchall():
    if not itn or str(itn).lower().startswith("bloco") or not dt or not re.match(r"\d{4}-\d{2}-\d{2}", dt): continue  # data incompleta («2026-05») não entra no agrupamento
    _grp.setdefault(str(itn).strip(), []).append((iid, proc, ass, rsm, nv, dt[:10]))
_del = set()
for k, g in _grp.items():  # mesmo nº de item, datas iguais ou vizinhas (sessão em 2 vídeos com data de upload trocada em 1 dia)
    g.sort(key=lambda x: x[5])
    for a_i, x in enumerate(g):
        if x[0] in _del: continue
        for y in g[a_i + 1:]:
            if y[0] in _del: continue
            if (_dt.date.fromisoformat(y[5]) - _dt.date.fromisoformat(x[5])).days > 1: break
            a, b = _pal(x[2]), _pal(y[2]); sim = len(a & b) / max(1, min(len(a), len(b)))
            p1 = re.sub(r"\D", "", x[1])[-6:]; p2 = re.sub(r"\D", "", y[1])[-6:]
            if sim >= 0.4 or (p1 and p1 == p2):
                perde = y if (x[4], len(x[3])) >= (y[4], len(y[3])) else x
                _del.add(perde[0])
                if perde is x: break
for iid in _del:
    for t in ("votos", "item_temas"): c.execute(f"DELETE FROM {t} WHERE item_id=?", (iid,))
    c.execute("DELETE FROM busca WHERE item_id=?", (iid,))
    c.execute("DELETE FROM itens WHERE id=?", (iid,))
n_it -= len(_del); n_v = c.execute("select count(*) from votos").fetchone()[0]; print(len(_del), "itens repetidos (mesma data + nº + assunto) removidos")  # n_v = votos que sobraram (antes contava os removidos)
# reuniões que ficaram sem item porque eram só a outra parte de uma sessão já registrada
c.execute("DELETE FROM reunioes WHERE id NOT IN (select reuniao_id from itens) AND id IN (select r2.id from reunioes r2 join reunioes r1 on abs(julianday(r1.data)-julianday(r2.data))<=1 and r1.id<>r2.id and r1.id in (select reuniao_id from itens))")
c.execute("DELETE FROM presenca WHERE reuniao_id NOT IN (select id from reunioes)")
c.commit()
# microtemas (data/microtemas.json: regex sobre assunto+resumo; vários por item) e entidades (data/entidades.json: interessado normalizado)
c.execute("DROP TABLE IF EXISTS item_microtema"); c.execute("CREATE TABLE item_microtema(item_id INT, microtema TEXT, tema TEXT)")
if os.path.exists("data/microtemas.json"):
    MT = [(m["microtema"], m["tema"], re.compile(m["regex"], re.I)) for m in json.load(open("data/microtemas.json"))]
    for iid, a_, r_ in c.execute("select id, assunto, coalesce(resumo,'') from itens").fetchall():
        for mt, tp, rx in MT:
            if rx.search(f"{a_} {r_}"): c.execute("INSERT INTO item_microtema VALUES(?,?,?)", (iid, mt, tp))
c.execute("DROP TABLE IF EXISTS entidades"); c.execute("CREATE TABLE entidades(id TEXT PRIMARY KEY, nome TEXT, sigla TEXT, tipo TEXT, setor TEXT, grupo TEXT)")
c.execute("DROP TABLE IF EXISTS item_entidade"); c.execute("CREATE TABLE item_entidade(item_id INT, entidade TEXT)")
if os.path.exists("data/entidades.json"):
    EN = json.load(open("data/entidades.json"))
    for k, e in EN["entidades"].items(): c.execute("INSERT OR REPLACE INTO entidades VALUES(?,?,?,?,?,?)", (k, e.get("nome"), e.get("sigla"), e.get("tipo"), e.get("setor"), e.get("grupo")))
    for iid, it_ in c.execute("select id, interessado from itens").fetchall():
        k = EN["mapa"].get((it_ or "").strip())
        if k: c.execute("INSERT INTO item_entidade VALUES(?,?)", (iid, k))
# trechos literais (janelas de ~30 s) de todas as reuniões de diretoria com transcrição, para citar a frase exata com link no minuto
vids = {}
for l in open("data/videos.jsonl"):
    v = json.loads(l)
    if v["tipo"] != "outro" and not v.get("duplicata_de"): vids[v["id"]] = v
n_tr = 0
c.execute("DROP TABLE IF EXISTS videos"); c.execute("CREATE TABLE videos(id TEXT PRIMARY KEY, titulo TEXT, tipo TEXT, data TEXT)")
for v in vids.values(): c.execute("INSERT INTO videos VALUES(?,?,?,?)", (v["id"], v["titulo"], v["tipo"], v.get("data")))
c.execute("DROP TABLE IF EXISTS mandatos"); c.execute("CREATE TABLE mandatos(diretor TEXT, cargo TEXT, inicio TEXT, fim TEXT, situacao TEXT, fonte TEXT, confianca TEXT, verificar TEXT)")
if os.path.exists("data/mandatos.json"):
    for m in json.load(open("data/mandatos.json")): c.execute("INSERT INTO mandatos VALUES(?,?,?,?,?,?,?,?)", tuple(m.get(k) for k in ("diretor","cargo","inicio","fim","situacao","fonte","confianca","verificar")))
for vid in vids:
    f = f"data/transcricoes/{vid}.json"
    if not os.path.exists(f): continue
    buf, t0 = [], None
    for sg in json.load(open(f)):
        x = re.sub(r"\[[^\]]*\]|>>", " ", sg["x"]).strip()
        if not x: continue
        if t0 is None: t0 = int(sg["t"])
        buf.append(x)
        if sg["t"] - t0 >= 30:
            c.execute("INSERT INTO trechos(video_id,t,texto) VALUES(?,?,?)", (vid, t0, " ".join(buf))); n_tr += 1; buf, t0 = [], None
    if buf: c.execute("INSERT INTO trechos(video_id,t,texto) VALUES(?,?,?)", (vid, t0, " ".join(buf))); n_tr += 1
c.execute("CREATE INDEX IF NOT EXISTS ix_tr_vt ON trechos(video_id,t)")
c.execute("INSERT INTO trechos_fts(rowid, texto) SELECT id, texto FROM trechos")
# falas/menções de diretores em audiências, participativas e workshops (não são votos): trechos em que o diretor é citado ou fala com o título de diretor
c.execute("DROP TABLE IF EXISTS falas_diretores"); c.execute("CREATE TABLE falas_diretores(video_id TEXT, t INT, diretor TEXT, tipo_video TEXT, texto TEXT, resumo TEXT, fonte TEXT, confianca TEXT)")
RX = re.compile(r"diretor(?:a)?(?:[- ]geral)?\s+(?:dr\.?\s+|doutor\s+)?(" + (CFG_AG["rx_nomes"] if CFG_AG else "guilherme|alex|felipe|lucas|alessandro|marcelo|severino|amaral") + ")", re.I)
for tid, vid, t, txt, tv in c.execute("select t.id, t.video_id, t.t, t.texto, v.tipo from trechos t join videos v on v.id=t.video_id where v.tipo in ('audiencia','participativa','workshop')").fetchall():
    for nome in {canon(m) for m in RX.findall(txt)} - {None}:
        c.execute("INSERT INTO falas_diretores VALUES(?,?,?,?,?,NULL,'heuristica',NULL)", (vid, t, nome, tv, txt))
c.commit(); print(n_tr, "trechos;", c.execute("select count(*) from reunioes").fetchone()[0], "reuniões,", n_it, "itens,", n_v, "votos")

# eventos analisados (audiências, participativas, workshops, romeiros): análise estruturada + falas dos diretores com minuto
c.execute("DROP TABLE IF EXISTS eventos"); c.execute("DROP TABLE IF EXISTS evento_posicoes")
c.execute("CREATE TABLE eventos(video_id TEXT PRIMARY KEY, tipo TEXT, numero TEXT, titulo TEXT, data TEXT, local TEXT, objeto TEXT, processo TEXT, temas TEXT, presidiu TEXT, diretores_presentes TEXT, participantes TEXT, resumo TEXT, encaminhamentos TEXT)")
c.execute("CREATE TABLE evento_posicoes(video_id TEXT, quem TEXT, posicao TEXT, ts TEXT)")
n_ev = n_fa = 0
def sec(x):
    h = [int(i) for i in (x or "0:0:0").split(":")][-3:]; return sum(a * b for a, b in zip(reversed(h), (1, 60, 3600)))
for f in sorted(glob.glob("data/analise_eventos/*.evento.json")):
    d = json.load(open(f)); e = d["evento"]; vid = d["meta"]["video_id"]
    c.execute("INSERT OR REPLACE INTO eventos VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (vid, e.get("tipo"), e.get("numero"), e.get("titulo"), e.get("data"), e.get("local"), e.get("objeto"), e.get("processo"), "; ".join(e.get("tema", [])), e.get("presidiu"), "; ".join(e.get("diretores_presentes", [])), "; ".join(e.get("participantes_externos", [])), e.get("resumo"), " | ".join(e.get("encaminhamentos", []))))
    for p_ in e.get("posicoes", []): c.execute("INSERT INTO evento_posicoes VALUES(?,?,?,?)", (vid, p_.get("quem"), p_.get("posicao"), p_.get("ts")))
    c.execute("DELETE FROM falas_diretores WHERE video_id=? AND fonte='heuristica'", (vid,))
    for x in d.get("falas_diretores", []):
        dn = canon(x["diretor"])
        if not dn: continue
        c.execute("INSERT INTO falas_diretores VALUES(?,?,?,?,?,?,'estruturada',?)", (vid, sec(x["ts"]), dn, e.get("tipo"), x.get("trecho"), x.get("resumo"), x.get("confianca"))); n_fa += 1
    n_ev += 1
c.commit(); print(n_ev, "eventos analisados;", n_fa, "falas estruturadas de diretores")
