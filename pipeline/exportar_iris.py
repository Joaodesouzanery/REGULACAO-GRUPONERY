#!/usr/bin/env python3
"""Pacote «gostinho» para o app IRIS Regulação (Supabase): SÓ deliberações + votos, de um ano (padrão 2026).

Uso: python3 pipeline/exportar_iris.py [--ano 2026] [--com-pdfs]
--com-pdfs: inclui documentos/<ag>/ com os PDFs oficiais que temos localmente (data/atas_mac/<ag>/ e
data/<ag>/atas_pdf/, cada um com indice.json {url oficial: arquivo}) ligados às reuniões do ano em
data/<ag>/documentos_<ano>.json, e a tabela «completude de documentos por agência» no README.
Saída: exportacoes_iris/iris_gostinho_<ano>_<data>.zip  (FORA do git; ver .gitignore)

Vai: deliberacoes.csv, votos.csv, diretores.csv, agencias.csv, schema.sql, README.md.
NÃO vai (de propósito): trechos literais, justificativas, tom, resumos, análises, perfis,
previsões, eventos, temas inferidos, dados de cliente. Só links públicos (YouTube no minuto).
"""
import argparse, collections, csv, datetime, glob, io, os, re, sqlite3, zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RAIZ)
ap = argparse.ArgumentParser(); ap.add_argument("--ano", default="2026"); ap.add_argument("--com-pdfs", action="store_true"); a = ap.parse_args()
ANO = a.ano

def bancos():
    yield "antt", "data/regulacao.db"
    for db in sorted(glob.glob("data/*/regulacao.db")):
        yield db.split("/")[1], db

def seg(ts):
    try:
        p = [int(x) for x in str(ts).split(":")]
        return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]
    except Exception:
        return None

def resultado_norm(r):
    r = (r or "").lower()
    if not r: return "nao_informado"
    if "retirad" in r: return "retirado"
    if re.search(r"pedid[oa] de vista|\bvista (concedida|coletiva|regimental)|^vista", r): return "vista"
    if re.search(r"adiad|sobrestad|suspens[ao] (do|da) julg", r): return "adiado"
    if re.search(r"indefer|negad|desprov|n[ãa]o conhec|improced|rejeit", r): return "negado"
    if re.search(r"aprovad|deferid|provid|homolog|autoriz|acolh|referend", r): return "aprovado"
    return "outro"

TODAS = ["antt", "aneel", "antaq", "anm", "anp", "ana", "anac", "anatel", "anvisa", "ans", "anpd", "artesp"]
SITUACAO_FIXA = {"anpd": ("sem_reuniao_em_video", "a ANPD não transmite reuniões do Conselho Diretor; o canal só tem eventos"),
                 "artesp": ("coleta_nao_iniciada", "agência estadual; coleta ainda não iniciada")}

def pasta(ag): return "data" if ag == "antt" else f"data/{ag}"

def completude(ag):
    """reuniões de diretoria do ano no canal × analisadas × faltam (com motivo)."""
    D = pasta(ag); import json as _j
    if not os.path.exists(f"{D}/videos.jsonl"): return 0, 0, ""
    V = [_j.loads(l) for l in open(f"{D}/videos.jsonl") if l.strip()]
    V = [v for v in V if v.get("tipo") == "diretoria" and not v.get("duplicata_de") and str(v.get("data") or "").replace("-", "")[:4] == ANO]
    an = {os.path.basename(f).split(".")[0] for f in glob.glob(f"{D}/analise/*.analise.json")}
    sl = set()
    if os.path.exists(f"{D}/sem_legenda.jsonl"):
        sl = {_j.loads(l).get("id") for l in open(f"{D}/sem_legenda.jsonl") if l.strip()}
    falt = [v for v in V if v["id"] not in an]
    mot = collections.Counter("sem legenda (Whisper no Mac)" if v["id"] in sl else "texto ainda não analisado" if os.path.exists(f"{D}/transcricoes/{v['id']}.md") or glob.glob(f"{D}/transcricoes/{v['id']}*") else "recente, legenda ainda não baixada" for v in falt)
    return len(V), len(V) - len(falt), "; ".join(f"{n} {m}" for m, n in mot.items())

def links_doc(ag):
    """data/<ag>/documentos_<ano>.json → {(numero, data): (url, tipo)}, {data: (url, tipo)} (só datas com 1 documento), índice.
    ANTT: data/antt/documentos_<ano>.json (a pasta de trabalho da ANTT é data/)."""
    f = f"data/{ag}/documentos_{ANO}.json"
    if not os.path.exists(f): f = f"{pasta(ag)}/documentos_{ANO}.json"
    if not os.path.exists(f): return {}, {}, ""
    import json as _j; J = _j.load(open(f))
    R = [r for r in J.get("reunioes", []) if r.get("url")]
    por_num = {(str(r.get("numero")), r.get("data")): (r["url"], r.get("tipo") or "documento") for r in R}
    R2 = [r for r in R if r.get("na_base") is not False]  # documento «só documento» (outra reunião sem vídeo) nunca casa por data
    datas = collections.Counter(r.get("data") for r in R2)
    por_data = {r.get("data"): (r["url"], r.get("tipo") or "documento") for r in R2 if datas[r.get("data")] == 1}
    return por_num, por_data, J.get("indice") or ""

def atas_extra(ag):
    """data/<ag>/atas_<ano>.json (gerado por pipeline/atas_2026.py): itens de reuniões sem vídeo/análise."""
    f = f"data/{ag}/atas_{ANO}.json"
    if not os.path.exists(f): return []
    import json as _j; return _j.load(open(f)).get("itens", [])

def pdfs_locais(ag):
    """{url oficial: caminho do PDF local} a partir de data/atas_mac/<ag>/indice.json e data/<ag>/atas_pdf/indice.json."""
    import json as _j; out = {}
    for D in (f"data/atas_mac/{ag}", f"{pasta(ag)}/atas_pdf"):
        if not os.path.exists(f"{D}/indice.json"): continue
        for u, v in _j.load(open(f"{D}/indice.json")).items():
            f = f"{D}/{v.get('arquivo') or ''}"
            if v.get("arquivo") and v.get("status", "ok") == "ok" and os.path.isfile(f) and (open(f, "rb").read(4) == b"%PDF" or f.endswith(".html")):
                out[u] = f
    return out

def docs_ano(ag):
    f = f"data/{ag}/documentos_{ANO}.json"
    if not os.path.exists(f): f = f"{pasta(ag)}/documentos_{ANO}.json"
    if not os.path.exists(f): return []
    import json as _j; return [r for r in _j.load(open(f)).get("reunioes", []) if r.get("url")]

MOTIVO_DOC = {"antt": "atas/pautas baixadas no Mac (portal.antt.gov.br) só de mai–dez (1032ª em diante); jan–abr não localizadas; a ANTT não publica deliberações avulsas da reunião de diretoria",
              "aneel": "www2.aneel.gov.br recusa a conexão até no Mac; atas só no SEI",
              "anac": "páginas do sistema Santos Dumont (pauta + deliberação por item) baixadas no Mac; 1ª, 2ª, 5ª e 6ª presenciais e 1ª eletrônica sem página",
              "anatel": "gov.br com anti-robô; nenhum documento achado (nem no Mac)",
              "ans": "só pautas publicadas (sem atas)",
              "ana": "atas publicadas no gov.br são de 2025; 2026 só índice e 1 despacho de resultado",
              "antaq": "atas de 2026 no acervo Sophia (403); gov.br traz pautas, 2 atas (613, 615) e resultados de reuniões virtuais",
              "anm": "", "anp": "pautas no lugar das atas ainda não publicadas (out–dez)", "anvisa": "deliberações/pautas onde a ata ainda não saiu"}

COMPL_DOC, PDFS_ZIP = [], []

VOTO_OK = {"relator", "acompanha", "diverge", "vista", "vencido", "revisor_acompanha", "revisor_diverge", "nao_votou", "outro"}

delib, votos, dirs, ags = [], [], {}, []
_vist = set()
for ag, db in bancos():
    c = sqlite3.connect(db); c.row_factory = sqlite3.Row
    rows = c.execute("""select i.id, i.item, i.ts, i.processo, i.interessado, i.assunto, i.relator, i.resultado, i.unanime,
                        r.numero, r.data, r.video_id from itens i join reunioes r on r.id=i.reuniao_id
                        where substr(r.data,1,4)=? order by r.data, i.id""", (ANO,)).fetchall()
    if not rows: continue
    LD, LDD, IDX = links_doc(ag)
    nreun = len({x["numero"] or x["data"] for x in rows})
    _seq, _ID = collections.Counter(), {}   # chave estável: agência + vídeo (ou data e número) + ordem do item na reunião; não muda quando o banco é reindexado
    for x in rows:
        _b = x["video_id"] or f"{x['data']}-{re.sub(r'[^0-9A-Za-z]+', '', str(x['numero'] or ''))}"; _seq[_b] += 1
        did = _ID[x["id"]] = f"{ag}-{_b}-{_seq[_b]:03d}"
        s = seg(x["ts"])
        doc = LD.get((str(x["numero"]), x["data"])) or LDD.get(x["data"]) or ((IDX, "indice") if IDX else ("", ""))
        delib.append(dict(id=did, agencia=ag.upper(), origem="video", data=x["data"], reuniao=x["numero"] or "", item=x["item"] or "",
                          processo=x["processo"] or "", interessado=x["interessado"] or "", assunto=(x["assunto"] or "")[:300],
                          relator=x["relator"] or "", resultado=resultado_norm(x["resultado"]),
                          unanime="" if x["unanime"] is None else bool(x["unanime"]),
                          link_documento=doc[0], tipo_documento=doc[1],
                          link_video=f"https://www.youtube.com/watch?v={x['video_id']}" + (f"&t={s}s" if s is not None else "") if x["video_id"] else ""))
    _ja = {(d_["reuniao"], d_["data"]) for d_ in delib if d_["agencia"] == ag.upper()}
    for k, x in enumerate(atas_extra(ag), 1):
        delib.append(dict(id=f"{ag}-ata-{x['data']}-{k}", agencia=ag.upper(), origem="ata", data=x["data"], reuniao=x["numero_reuniao"],
                          item=x.get("item") or "", processo=x.get("processo") or "", interessado=x.get("interessado") or "",
                          assunto=(x.get("assunto") or "")[:300], relator=x.get("relator") or "",
                          resultado=resultado_norm((x.get("resultado") or "").split(":")[0]),
                          unanime="" if x.get("unanime") is None else bool(x["unanime"]),
                          link_documento=x.get("link_documento") or IDX, tipo_documento="ata", link_video=""))
    vs = c.execute("""select v.item_id, v.diretor, v.categoria from votos v join itens i on i.id=v.item_id
                      join reunioes r on r.id=i.reuniao_id where substr(r.data,1,4)=?""", (ANO,)).fetchall()
    for v in vs:
        if v["categoria"] not in VOTO_OK or (ag, v["item_id"], v["diretor"]) in _vist: continue
        _vist.add((ag, v["item_id"], v["diretor"]))
        votos.append(dict(deliberacao_id=_ID[v["item_id"]], agencia=ag.upper(), diretor=v["diretor"], voto=v["categoria"]))
        dirs.setdefault((ag.upper(), v["diretor"]), None)
    try:
        for m in c.execute("select diretor, cargo, inicio, fim from mandatos"):
            if (ag.upper(), m["diretor"]) in dirs:
                dirs[(ag.upper(), m["diretor"])] = dict(cargo=m["cargo"] or "", inicio=m["inicio"] or "", fim=m["fim"] or "")
    except sqlite3.Error:
        pass
    _R = {(str(x["numero"] or ""), x["data"]) for x in rows}
    _cd = sum(1 for k in _R if k in LD or k[1] in LDD)
    _loc = pdfs_locais(ag); _docs = docs_ano(ag); _pz = 0
    for r_ in _docs:
        for k_, e_ in enumerate([r_] + list(r_.get("extras") or [])):
            if e_["url"] not in _loc: continue
            _pz += 1; _f = _loc[e_["url"]]
            _nome = f"{r_.get('data') or 'sem-data'}_{re.sub(r'[^0-9A-Za-z]+', '_', str(r_.get('numero')))}_{e_.get('tipo') or 'doc'}" + (f"_{k_}" if k_ else "")
            PDFS_ZIP.append((ag, _f, f"documentos/{ag}/{_nome}{os.path.splitext(_f)[1] or '.pdf'}", dict(r_, url=e_["url"], tipo=e_.get("tipo"), principal=not k_)))
    COMPL_DOC.append(dict(sigla=ag.upper(), reunioes=len(_R), com_doc=_cd, so_indice=(len(_R) - _cd) if IDX else 0,
                          sem_doc=0 if IDX else len(_R) - _cd, fora_base=sum(1 for r_ in _docs if r_.get("na_base") is False), pdfs=_pz,
                          motivo=MOTIVO_DOC.get(ag, "")))
    _nc, _na, _mot = completude(ag)
    _D = [d_ for d_ in delib if d_["agencia"] == ag.upper()]
    _doc = sum(1 for d_ in _D if d_["link_documento"] and d_["tipo_documento"] != "indice")
    _vid = sum(1 for d_ in _D if d_["link_video"])
    ags.append(dict(sigla=ag.upper(), ano=ANO, situacao="com_dados", reunioes=len({(d_["reuniao"], d_["data"]) for d_ in _D}), deliberacoes=len(_D),
                    deliberacoes_video=sum(1 for d_ in _D if d_["origem"] == "video"), deliberacoes_ata=sum(1 for d_ in _D if d_["origem"] == "ata"),
                    primeira=min(d_["data"] for d_ in _D), ultima=max(d_["data"] for d_ in _D),
                    reunioes_no_canal=_nc, analisadas=_na, faltam=_nc - _na, motivo_faltam=_mot,
                    com_link_documento=_doc, pct_link_documento=round(100 * _doc / len(_D)), pct_link_video=round(100 * _vid / len(_D))))

_tem = {a_["sigla"].lower() for a_ in ags}
for ag in TODAS:
    if ag in _tem: continue
    sit, mot = SITUACAO_FIXA.get(ag, ("sem_banco", "há análises mas o banco não foi indexado: rode bash pipeline/ag.sh %s python3 pipeline/05_indexar.py" % ag))
    if sit == "sem_banco" and glob.glob(f"{pasta(ag)}/analise/*.analise.json"): print("AVISO:", ag, mot)
    _nc, _na, _m = completude(ag)
    if ag in MOTIVO_DOC or ag == "anpd":
        COMPL_DOC.append(dict(sigla=ag.upper(), reunioes=0, com_doc=0, so_indice=0, sem_doc=0, fora_base=0, pdfs=0, motivo=MOTIVO_DOC.get(ag) or mot))
    ags.append(dict(sigla=ag.upper(), ano=ANO, situacao=sit, reunioes=0, deliberacoes=0, deliberacoes_video=0, deliberacoes_ata=0, primeira="", ultima="",
                    reunioes_no_canal=_nc, analisadas=_na, faltam=_nc - _na, motivo_faltam=mot, com_link_documento=0,
                    pct_link_documento=0, pct_link_video=0))

def csvtxt(lst, campos):
    b = io.StringIO(); w = csv.DictWriter(b, fieldnames=campos); w.writeheader(); w.writerows(lst); return b.getvalue()

dl = [dict(agencia=k[0], nome=k[1], **(v or dict(cargo="", inicio="", fim=""))) for k, v in sorted(dirs.items())]

def reunioes_ano():
    """Uma linha por reunião colegiada do ano: com votos (vídeo), só documento (ata/pauta) ou ainda sem análise, com confiança e motivo."""
    import json as _j
    nvot = collections.Counter(v["deliberacao_id"] for v in votos)
    por = collections.OrderedDict()
    for d_ in delib:
        k = (d_["agencia"], d_["data"], d_["reuniao"])
        r = por.setdefault(k, dict(agencia=d_["agencia"], data=d_["data"], reuniao=d_["reuniao"], deliberacoes=0, votos=0, link_video="", link_documento="", tipo_documento="", origem=set()))
        r["deliberacoes"] += 1; r["votos"] += nvot.get(d_["id"], 0); r["origem"].add(d_["origem"])
        if d_["link_video"] and not r["link_video"]: r["link_video"] = d_["link_video"].split("&t=")[0]
        if d_["link_documento"] and (not r["link_documento"] or r["tipo_documento"] == "indice"): r["link_documento"], r["tipo_documento"] = d_["link_documento"], d_["tipo_documento"]
    out = []
    for r in por.values():
        o = r.pop("origem")
        if "video" in o: r["situacao"], r["confianca"] = "analisada em vídeo, com votos por diretor", "alta" if r["tipo_documento"] not in ("", "indice") else "média (sem ata da própria reunião)"
        else: r["situacao"], r["confianca"] = "só documento oficial (ata/pauta), sem votos por diretor", "média (leitura automática do PDF)"
        r["motivo"] = "" if r["tipo_documento"] not in ("", "indice") else ("a agência só publica índice do ano" if r["tipo_documento"] == "indice" else "documento oficial não localizado")
        out.append(r)
    _ja = {(r["agencia"], r["data"], str(r["reuniao"])) for r in out}
    for ag in TODAS:
        for r_ in docs_ano(ag):
            if r_.get("na_base") is not False or (ag.upper(), r_.get("data"), str(r_.get("numero") or "")) in _ja: continue
            out.append(dict(agencia=ag.upper(), data=r_.get("data") or "", reuniao=r_.get("numero") or "", deliberacoes=0, votos=0, link_video="", link_documento=r_["url"], tipo_documento=r_.get("tipo") or "documento",
                            situacao="só documento oficial (ata/pauta), sem votos por diretor", confianca="média (só o documento; sem vídeo analisado)", motivo="reunião sem vídeo analisado na base (ex.: ANAC eletrônica)"))
    for ag in TODAS:
        D = pasta(ag)
        if not os.path.exists(f"{D}/videos.jsonl"): continue
        V = [_j.loads(l) for l in open(f"{D}/videos.jsonl") if l.strip()]
        an = {os.path.basename(f).split(".")[0] for f in glob.glob(f"{D}/analise/*.analise.json")}
        sl = {_j.loads(l).get("id") for l in open(f"{D}/sem_legenda.jsonl") if l.strip()} if os.path.exists(f"{D}/sem_legenda.jsonl") else set()
        for v in V:
            if v.get("tipo") != "diretoria" or v.get("duplicata_de") or str(v.get("data") or "")[:4] != ANO or v["id"] in an: continue
            mot = "sem legenda (Whisper no Mac)" if v["id"] in sl else ("texto ainda não analisado" if glob.glob(f"{D}/transcricoes/{v['id']}*") else "legenda ainda não baixada")
            out.append(dict(agencia=ag.upper(), data=v["data"], reuniao="", deliberacoes=0, votos=0, link_video=f"https://www.youtube.com/watch?v={v['id']}", link_documento="", tipo_documento="",
                            situacao="no canal, ainda sem análise", confianca="sem dados", motivo=mot))
    return sorted(out, key=lambda r: (r["agencia"], r["data"] or ""), reverse=False)

REUN = reunioes_ano()
CAMPOS_REUN = ["agencia", "data", "reuniao", "situacao", "confianca", "deliberacoes", "votos", "link_video", "link_documento", "tipo_documento", "motivo"]

SCHEMA = """-- IRIS Regulação · gostinho (deliberações + votos). Postgres/Supabase.
create table if not exists agencias (sigla text primary key, ano int, situacao text, reunioes int, deliberacoes int, primeira date, ultima date,
  reunioes_no_canal int, analisadas int, faltam int, motivo_faltam text, com_link_documento int,
  deliberacoes_video int, deliberacoes_ata int, pct_link_documento int, pct_link_video int);
create table if not exists diretores (agencia text references agencias(sigla), nome text, cargo text, inicio date, fim date,
  primary key (agencia, nome));
create table if not exists deliberacoes (id text primary key, agencia text references agencias(sigla),
  origem text check (origem in ('video','ata')), data date, reuniao text,
  item text, processo text, interessado text, assunto text, relator text,
  resultado text check (resultado in ('aprovado','negado','retirado','vista','adiado','outro','nao_informado')),
  unanime boolean, link_documento text, tipo_documento text, link_video text);
create table if not exists votos (deliberacao_id text references deliberacoes(id) on delete cascade, agencia text, diretor text,
  voto text check (voto in ('relator','acompanha','diverge','vista','vencido','revisor_acompanha','revisor_diverge','nao_votou','outro')),
  primary key (deliberacao_id, diretor));
create index if not exists ix_delib_ag_data on deliberacoes(agencia, data desc);
create index if not exists ix_votos_diretor on votos(agencia, diretor);
alter table agencias enable row level security; alter table diretores enable row level security;
alter table deliberacoes enable row level security; alter table votos enable row level security;
create policy leitura_publica on agencias for select using (true);
create policy leitura_publica on diretores for select using (true);
create policy leitura_publica on deliberacoes for select using (true);
create policy leitura_publica on votos for select using (true);
"""
hoje = datetime.date.today().isoformat()
# ---- atas, atualizações desde o pacote anterior e conferência (contagens de controle) ----
ATAS = [dict(agencia=r["agencia"], data=r["data"], reuniao=r["reuniao"], tipo_documento=r["tipo_documento"], link_documento=r["link_documento"], deliberacoes=r["deliberacoes"])
        for r in REUN if r["link_documento"] and r["tipo_documento"] not in ("", "indice")]
_nv = collections.Counter(v["deliberacao_id"] for v in votos)
_cf = collections.OrderedDict()
for d_ in sorted(delib, key=lambda x: (x["agencia"], x["data"] or "")):
    k = (d_["agencia"], (d_["data"] or "")[:7]); c_ = _cf.setdefault(k, dict(agencia=k[0], mes=k[1], reunioes=set(), deliberacoes=0, votos=0, atas=0))
    c_["reunioes"].add((str(d_["reuniao"]), d_["data"])); c_["deliberacoes"] += 1; c_["votos"] += _nv.get(d_["id"], 0)
for a_ in ATAS:
    k = (a_["agencia"], (a_["data"] or "")[:7])
    if k in _cf: _cf[k]["atas"] += 1
CONF = [dict(c_, reunioes=len(c_["reunioes"])) for c_ in _cf.values()]
def _anterior():
    L = sorted(f for f in glob.glob(f"exportacoes_iris/iris_gostinho_{ANO}_*.zip") if datetime.date.today().isoformat() not in f)
    return L[-1] if L else None
ATU, _ant = [], _anterior()
if _ant:
    with zipfile.ZipFile(_ant) as z0:
        d0 = {r["id"]: r for r in csv.DictReader(io.StringIO(z0.read("deliberacoes.csv").decode()))}
        v0 = {(r["deliberacao_id"], r["diretor"]): r["voto"] for r in csv.DictReader(io.StringIO(z0.read("votos.csv").decode()))}
    d1 = {d_["id"]: {k: ("" if v is None else str(v)) for k, v in d_.items()} for d_ in delib}
    for i_, r in d1.items():
        if i_ not in d0: ATU.append(dict(tabela="deliberacoes", chave=i_, operacao="novo", agencia=r["agencia"], data=r["data"], campos=""))
        else:
            dif = [k for k in r if k in d0[i_] and d0[i_][k] != r[k]]
            if dif: ATU.append(dict(tabela="deliberacoes", chave=i_, operacao="alterado", agencia=r["agencia"], data=r["data"], campos=" ".join(dif)))
    for i_, r in d0.items():
        if i_ not in d1: ATU.append(dict(tabela="deliberacoes", chave=i_, operacao="removido", agencia=r["agencia"], data=r["data"], campos=""))
    v1 = {(v["deliberacao_id"], v["diretor"]): v for v in votos}
    for k, v in v1.items():
        if k not in v0: ATU.append(dict(tabela="votos", chave=f"{k[0]}|{k[1]}", operacao="novo", agencia=v["agencia"], data=d1.get(k[0], {}).get("data", ""), campos=""))
        elif v0[k] != v["voto"]: ATU.append(dict(tabela="votos", chave=f"{k[0]}|{k[1]}", operacao="alterado", agencia=v["agencia"], data=d1.get(k[0], {}).get("data", ""), campos="voto"))
    for k in v0:
        if k not in v1: ATU.append(dict(tabela="votos", chave=f"{k[0]}|{k[1]}", operacao="removido", agencia=k[0].split("-")[0].upper(), data="", campos=""))
SQL_CONF = """-- Rode no SQL Editor do outro sistema e exporte o resultado em CSV; compare com conferencia_esperada.csv
select d.agencia, to_char(d.data, 'YYYY-MM') as mes,
       count(distinct (d.reuniao, d.data)) as reunioes, count(*) as deliberacoes,
       coalesce(sum(v.n), 0) as votos
from deliberacoes d left join (select deliberacao_id, count(*) n from votos group by 1) v on v.deliberacao_id = d.id
group by 1, 2 order by 1, 2;
"""
SCHEMA += """create table if not exists atas (agencia text references agencias(sigla), data date, reuniao text, tipo_documento text, link_documento text, deliberacoes int,
  primary key (agencia, data, reuniao, link_documento));
alter table atas enable row level security; create policy leitura_publica on atas for select using (true);
"""
_tot = lambda k: sum(c_[k] for c_ in CONF)
CONFMD = f"""# Conferência do pacote ({ANO}, gerado em {hoje})

Totais que o outro sistema deve mostrar depois da carga:

| tabela | linhas |
|---|---:|
| deliberacoes | {len(delib)} |
| votos | {len(votos)} |
| atas | {len(ATAS)} |
| diretores | {len(dl)} |
| agencias | {len(ags)} |

## Como conferir (3 passos)
1. No outro sistema, rode `conferencia.sql` e exporte o resultado em CSV.
2. Compare com `conferencia_esperada.csv` (uma linha por agência e mês: reuniões, deliberações, votos, atas). Linha diferente = mês com dado faltando ou sobrando.
3. Ou mande o CSV exportado para o Grupo Nery: `python3 pipeline/conferir_iris.py <arquivo.csv>` lista as diferenças.

## Carga incremental
`atualizacoes.csv` lista o que mudou desde o pacote anterior ({os.path.basename(_ant) if _ant else "não há pacote anterior"}): {sum(1 for x in ATU if x["operacao"] == "novo")} linhas novas, {sum(1 for x in ATU if x["operacao"] == "alterado")} alteradas, {sum(1 for x in ATU if x["operacao"] == "removido")} removidas.
**Atenção nesta versão:** as chaves passaram a ser estáveis (agência + reunião + ordem do item) e por isso são diferentes das do pacote anterior. Faça **uma carga completa** agora (apague as tabelas e recarregue); a partir do próximo pacote, use só o `atualizacoes.csv`. Chaves: `deliberacoes.id` e (`votos.deliberacao_id`, `votos.diretor`). Carregue com «upsert» (inserir ou atualizar pela chave) e apague as linhas marcadas como `removido`.

## Por agência
| agência | reuniões | deliberações | votos | atas ou pautas |
|---|---:|---:|---:|---:|
""" + "\n".join(f"| {a_} | {sum(c_['reunioes'] for c_ in CONF if c_['agencia'] == a_)} | {sum(c_['deliberacoes'] for c_ in CONF if c_['agencia'] == a_)} | {sum(c_['votos'] for c_ in CONF if c_['agencia'] == a_)} | {sum(c_['atas'] for c_ in CONF if c_['agencia'] == a_)} |" for a_ in sorted({c_["agencia"] for c_ in CONF})) + f"\n| **Total** | {_tot('reunioes')} | {_tot('deliberacoes')} | {_tot('votos')} | {_tot('atas')} |\n"
README = f"""# IRIS Regulação · pacote «gostinho» ({ANO})

Gerado em {hoje} pelo Grupo Nery. Só **deliberações de diretoria de {ANO}** e **como cada diretor votou**.

> **Conferir sempre no documento oficial.** `link_documento` leva à ata, pauta ou página de deliberações publicada
> pela agência; o vídeo no minuto (`link_video`) é só a segunda opção de conferência.

| arquivo | linhas |
|---|---|
| agencias.csv | {len(ags)} |
| diretores.csv | {len(dl)} |
| deliberacoes.csv | {len(delib)} |
| reunioes_{ANO}.csv | {len(REUN)} |
| votos.csv | {len(votos)} |
| atas.csv (reunião → ata ou pauta oficial) | {len(ATAS)} |
| atualizacoes.csv (o que mudou desde o pacote anterior) | {len(ATU)} |

**Conferência depois da carga:** veja `CONFERENCIA.md` (totais, `conferencia.sql` e `conferencia_esperada.csv`).

## Como carregar no Supabase
1. SQL Editor → rode `schema.sql` (cria as 4 tabelas, índices e leitura pública com RLS).
2. Table Editor → Import CSV, **nesta ordem**: agencias → diretores → deliberacoes → votos.
3. Conferência: `select agencia, origem, count(*) from deliberacoes group by 1, 2;` deve bater com agencias.csv.

## Campos
- `origem`: `video` = deliberação levantada da sessão pública transmitida (tem votos por diretor em votos.csv);
  `ata` = deliberação que está **só na ata oficial** (reunião sem vídeo ou ainda não analisada): sem votos individuais.
- `link_documento`: documento oficial da reunião; `tipo_documento` = ata / pauta / deliberacao (página «processos
  deliberados») / indice (a agência só publica um índice do ano: o link é esse índice) / vazio (não localizado).
- `link_video`: vídeo público da reunião no minuto do item (`&t=segundos`); vazio nos itens de origem `ata`.
- `resultado`: aprovado / negado / retirado / vista / adiado / outro / nao_informado (normalizado).
- `voto`: relator / acompanha / diverge / vista / vencido / revisor_acompanha / revisor_diverge / nao_votou / outro.

## reunioes_{ANO}.csv (lista completa das reuniões colegiadas)
Uma linha por reunião de diretoria do ano, **inclusive as que ainda não têm análise**: `situacao` (analisada em vídeo com votos / só documento oficial / no canal, ainda sem análise), `confianca` (alta = vídeo analisado e ata/pauta da própria reunião; média = só vídeo sem ata, ou só PDF lido automaticamente; sem dados = ainda não analisada), links do vídeo e do documento, e `motivo` da lacuna.

## Por agência ({ANO})
`% doc` = deliberações com documento oficial da própria reunião (não conta o índice do ano); `% vídeo` = com vídeo no minuto.

| agência | situação | deliberações em vídeo | só da ata | % doc | % vídeo | reuniões no canal | analisadas | faltam | motivo |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
""" + "\n".join(f"| {a_['sigla']} | {a_['situacao']} | {a_['deliberacoes_video']} | {a_['deliberacoes_ata']} | {a_['pct_link_documento']}% | {a_['pct_link_video']}% | {a_['reunioes_no_canal']} | {a_['analisadas']} | {a_['faltam']} | {a_['motivo_faltam']} |" for a_ in ags) + f"""

Votos por diretor existem só para o que foi **registrado em sessão pública transmitida** e já analisado, e não para
«todos os votos» do ano. Itens sigilosos, circuitos deliberativos e reuniões virtuais sem transmissão não aparecem
em vídeo; os itens «só da ata» foram extraídos automaticamente do PDF oficial (pdftotext) e podem ter pequenos
erros de leitura no número do processo, no assunto ou no resultado.

Sem documento oficial da reunião (motivo): ANTT (só jan–abr: 1024ª–1031ª e 99ª extraordinária; de maio em diante
há ata ou pauta oficial); ANEEL (atas em www2.aneel.gov.br/SEI); ANAC e ANATEL (gov.br com bloqueio
anti-robô); ANS e ANA (atas em ans.gov.br / ana.gov.br, fora do gov.br; só parte das pautas no gov.br);
ANTAQ (atas no acervo Sophia; no gov.br, pautas, duas atas e resultados de reuniões virtuais).

""" + (f"""## Completude de documentos por agência ({ANO})
Reuniões de diretoria de {ANO} na base (com deliberações) × documento oficial da própria reunião. «PDFs no pacote» =
cópias locais dos documentos oficiais (PDF; páginas de deliberações da ANS em .html) em `documentos/<agência>/`
(nome = data_número_tipo; principal = ata, senão pauta; `principal=False` = pauta/deliberação extra; a URL oficial está em
`documentos/<agência>/indice.csv`). «Fora da base» = reuniões com documento oficial mas sem vídeo analisado.

| agência | reuniões | com documento oficial | só índice | sem documento | fora da base (só documento) | PDFs no pacote | motivo |
|---|---:|---:|---:|---:|---:|---:|---|
""" + "\n".join(f"| {c['sigla']} | {c['reunioes']} | {c['com_doc']} | {c['so_indice']} | {c['sem_doc']} | {c['fora_base']} | {c['pdfs']} | {c['motivo']} |" for c in COMPL_DOC) + "\n\n" if a.com_pdfs else "") + """## O que NÃO está aqui (de propósito)
Falas, trechos literais, justificativas, resumos, análises, perfis de diretores, previsões, temas, eventos e
qualquer dado de cliente. Outros anos, a série desde 2018 e as análises ficam no serviço contratado.

## Limites
Dados levantados das sessões públicas e das atas; nomes, números de processo e o minuto podem ter pequenos erros.
Conferência por amostra: concordância de votos por diretor de cerca de 90–95%. **Conferir sempre no documento oficial.**
"""

os.makedirs("exportacoes_iris", exist_ok=True)
saida = f"exportacoes_iris/iris_gostinho_{ANO}_{hoje}" + ("_com_pdfs" if a.com_pdfs else "") + ".zip"
with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("agencias.csv", csvtxt(ags, ["sigla", "ano", "situacao", "reunioes", "deliberacoes", "primeira", "ultima", "reunioes_no_canal", "analisadas", "faltam", "motivo_faltam", "com_link_documento", "deliberacoes_video", "deliberacoes_ata", "pct_link_documento", "pct_link_video"]))
    z.writestr("diretores.csv", csvtxt(dl, ["agencia", "nome", "cargo", "inicio", "fim"]))
    z.writestr("deliberacoes.csv", csvtxt(delib, list(delib[0].keys()) if delib else ["id"]))
    z.writestr("votos.csv", csvtxt(votos, ["deliberacao_id", "agencia", "diretor", "voto"]))
    z.writestr("reunioes_%s.csv" % ANO, csvtxt(REUN, CAMPOS_REUN))
    z.writestr("schema.sql", SCHEMA); z.writestr("README.md", README)
    z.writestr("atas.csv", csvtxt(ATAS, ["agencia", "data", "reuniao", "tipo_documento", "link_documento", "deliberacoes"]))
    z.writestr("atualizacoes.csv", csvtxt(ATU, ["tabela", "chave", "operacao", "agencia", "data", "campos"]))
    z.writestr("conferencia_esperada.csv", csvtxt(CONF, ["agencia", "mes", "reunioes", "deliberacoes", "votos", "atas"]))
    z.writestr("conferencia.sql", SQL_CONF); z.writestr("CONFERENCIA.md", CONFMD)
    import json as _jj; z.writestr("conferencia.json", _jj.dumps(dict(ano=ANO, gerado_em=hoje, totais=dict(deliberacoes=len(delib), votos=len(votos), atas=len(ATAS), diretores=len(dl)), por_agencia_mes=CONF), ensure_ascii=False, indent=1))
    if a.com_pdfs:
        _por = collections.defaultdict(list)
        for ag_, f_, dest_, r_ in PDFS_ZIP:
            z.write(f_, dest_); _por[ag_].append(dict(arquivo=os.path.basename(dest_), numero=r_.get("numero"), data=r_.get("data"),
                                                       tipo=r_.get("tipo"), principal=r_.get("principal", True), na_base=r_.get("na_base", ""), url_oficial=r_["url"]))
        for ag_, L_ in _por.items():
            z.writestr(f"documentos/{ag_}/indice.csv", csvtxt(L_, ["arquivo", "numero", "data", "tipo", "principal", "na_base", "url_oficial"]))
        print("PDFs no pacote:", len(PDFS_ZIP), dict(collections.Counter(x[0] for x in PDFS_ZIP)))
print(saida, f"{os.path.getsize(saida)//1024} KB", "|", len(ags), "agências,", len(delib), "deliberações,", len(votos), "votos,", len(dl), "diretores")
