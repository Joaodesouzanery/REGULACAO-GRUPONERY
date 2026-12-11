#!/usr/bin/env python3
"""Pacote «gostinho» para o app IRIS Regulação (Supabase): SÓ deliberações + votos, de um ano (padrão 2026).

Uso: python3 pipeline/exportar_iris.py [--ano 2026]
Saída: exportacoes_iris/iris_gostinho_<ano>_<data>.zip  (FORA do git; ver .gitignore)

Vai: deliberacoes.csv, votos.csv, diretores.csv, agencias.csv, schema.sql, README.md.
NÃO vai (de propósito): trechos literais, justificativas, tom, resumos, análises, perfis,
previsões, eventos, temas inferidos, dados de cliente. Só links públicos (YouTube no minuto).
"""
import argparse, collections, csv, datetime, glob, io, os, re, sqlite3, zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RAIZ)
ap = argparse.ArgumentParser(); ap.add_argument("--ano", default="2026"); a = ap.parse_args()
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
    """data/<ag>/documentos_<ano>.json → {(numero, data): url}, índice do ano."""
    f = f"{pasta(ag)}/documentos_{ANO}.json"
    if not os.path.exists(f): return {}, ""
    import json as _j; J = _j.load(open(f))
    return {(str(r.get("numero")), r.get("data")): r.get("url") for r in J.get("reunioes", []) if r.get("url")}, J.get("indice") or ""

VOTO_OK = {"relator", "acompanha", "diverge", "vista", "vencido", "revisor_acompanha", "revisor_diverge", "nao_votou", "outro"}

delib, votos, dirs, ags = [], [], {}, []
_vist = set()
for ag, db in bancos():
    c = sqlite3.connect(db); c.row_factory = sqlite3.Row
    rows = c.execute("""select i.id, i.item, i.ts, i.processo, i.interessado, i.assunto, i.relator, i.resultado, i.unanime,
                        r.numero, r.data, r.video_id from itens i join reunioes r on r.id=i.reuniao_id
                        where substr(r.data,1,4)=? order by r.data, i.id""", (ANO,)).fetchall()
    if not rows: continue
    LD, IDX = links_doc(ag)
    nreun = len({x["numero"] or x["data"] for x in rows})
    for x in rows:
        did = f"{ag}-{x['id']}"
        s = seg(x["ts"])
        delib.append(dict(id=did, agencia=ag.upper(), data=x["data"], reuniao=x["numero"] or "", item=x["item"] or "",
                          processo=x["processo"] or "", interessado=x["interessado"] or "", assunto=(x["assunto"] or "")[:300],
                          relator=x["relator"] or "", resultado=resultado_norm(x["resultado"]),
                          unanime="" if x["unanime"] is None else bool(x["unanime"]),
                          link_documento=LD.get((str(x["numero"]), x["data"])) or IDX,
                          link_video=f"https://www.youtube.com/watch?v={x['video_id']}" + (f"&t={s}s" if s is not None else "") if x["video_id"] else ""))
    vs = c.execute("""select v.item_id, v.diretor, v.categoria from votos v join itens i on i.id=v.item_id
                      join reunioes r on r.id=i.reuniao_id where substr(r.data,1,4)=?""", (ANO,)).fetchall()
    for v in vs:
        if v["categoria"] not in VOTO_OK or (ag, v["item_id"], v["diretor"]) in _vist: continue
        _vist.add((ag, v["item_id"], v["diretor"]))
        votos.append(dict(deliberacao_id=f"{ag}-{v['item_id']}", agencia=ag.upper(), diretor=v["diretor"], voto=v["categoria"]))
        dirs.setdefault((ag.upper(), v["diretor"]), None)
    try:
        for m in c.execute("select diretor, cargo, inicio, fim from mandatos"):
            if (ag.upper(), m["diretor"]) in dirs:
                dirs[(ag.upper(), m["diretor"])] = dict(cargo=m["cargo"] or "", inicio=m["inicio"] or "", fim=m["fim"] or "")
    except sqlite3.Error:
        pass
    _nc, _na, _mot = completude(ag)
    ags.append(dict(sigla=ag.upper(), ano=ANO, situacao="com_dados", reunioes=nreun, deliberacoes=len(rows),
                    primeira=min(x["data"] for x in rows), ultima=max(x["data"] for x in rows),
                    reunioes_no_canal=_nc, analisadas=_na, faltam=_nc - _na, motivo_faltam=_mot,
                    com_link_documento=sum(1 for d_ in delib if d_["agencia"] == ag.upper() and d_["link_documento"])))

_tem = {a_["sigla"].lower() for a_ in ags}
for ag in TODAS:
    if ag in _tem: continue
    sit, mot = SITUACAO_FIXA.get(ag, ("sem_banco", "há análises mas o banco não foi indexado: rode bash pipeline/ag.sh %s python3 pipeline/05_indexar.py" % ag))
    if sit == "sem_banco" and glob.glob(f"{pasta(ag)}/analise/*.analise.json"): print("AVISO:", ag, mot)
    _nc, _na, _m = completude(ag)
    ags.append(dict(sigla=ag.upper(), ano=ANO, situacao=sit, reunioes=0, deliberacoes=0, primeira="", ultima="",
                    reunioes_no_canal=_nc, analisadas=_na, faltam=_nc - _na, motivo_faltam=mot, com_link_documento=0))

def csvtxt(lst, campos):
    b = io.StringIO(); w = csv.DictWriter(b, fieldnames=campos); w.writeheader(); w.writerows(lst); return b.getvalue()

dl = [dict(agencia=k[0], nome=k[1], **(v or dict(cargo="", inicio="", fim=""))) for k, v in sorted(dirs.items())]
SCHEMA = """-- IRIS Regulação · gostinho (deliberações + votos). Postgres/Supabase.
create table if not exists agencias (sigla text primary key, ano int, situacao text, reunioes int, deliberacoes int, primeira date, ultima date,
  reunioes_no_canal int, analisadas int, faltam int, motivo_faltam text, com_link_documento int);
create table if not exists diretores (agencia text references agencias(sigla), nome text, cargo text, inicio date, fim date,
  primary key (agencia, nome));
create table if not exists deliberacoes (id text primary key, agencia text references agencias(sigla), data date, reuniao text,
  item text, processo text, interessado text, assunto text, relator text,
  resultado text check (resultado in ('aprovado','negado','retirado','vista','adiado','outro','nao_informado')),
  unanime boolean, link_documento text, link_video text);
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
README = f"""# IRIS Regulação · pacote «gostinho» ({ANO})

Gerado em {hoje} pelo Grupo Nery. Só **deliberações de diretoria de {ANO}** e **como cada diretor votou**.

| arquivo | linhas |
|---|---|
| agencias.csv | {len(ags)} |
| diretores.csv | {len(dl)} |
| deliberacoes.csv | {len(delib)} |
| votos.csv | {len(votos)} |

## Como carregar no Supabase
1. SQL Editor → rode `schema.sql` (cria as 4 tabelas, índices e leitura pública com RLS).
2. Table Editor → Import CSV, **nesta ordem**: agencias → diretores → deliberacoes → votos.
3. Conferência: `select agencia, count(*) from deliberacoes group by 1;` deve bater com agencias.csv.

## Campos
- `resultado`: aprovado / negado / retirado / vista / adiado / outro / nao_informado (normalizado).
- `voto`: relator / acompanha / diverge / vista / vencido / revisor_acompanha / revisor_diverge / nao_votou / outro.
- `link_video`: vídeo público da reunião no minuto do item (`&t=segundos`), para conferência.

## Completude de {ANO} (o que temos e o que falta)
São os votos **registrados em sessão pública transmitida** que já analisamos, e não «todos os votos» do ano.
Itens sigilosos, circuitos deliberativos e reuniões virtuais sem transmissão não aparecem em vídeo.

| agência | situação | reuniões no canal | analisadas | faltam | motivo | deliberações | com link de documento |
|---|---|---:|---:|---:|---|---:|---:|
""" + "\n".join(f"| {a_['sigla']} | {a_['situacao']} | {a_['reunioes_no_canal']} | {a_['analisadas']} | {a_['faltam']} | {a_['motivo_faltam']} | {a_['deliberacoes']} | {a_['com_link_documento']} |" for a_ in ags) + f"""

`link_documento` = página oficial da agência (ata, pauta ou deliberação da reunião); quando a agência só publica
um índice do ano, o link é esse índice. Vazio = documento não localizado.

## O que NÃO está aqui (de propósito)
Trechos literais, justificativas, resumos, análises, perfis de diretores, previsões, temas, eventos e
qualquer dado de cliente. Outros anos, a série desde 2018 e as análises ficam no serviço contratado.

## Limites
Dados levantados das sessões públicas; nomes, números de processo e o minuto podem ter pequenos erros.
Conferência por amostra: concordância de votos por diretor de cerca de 90–95%.
"""
os.makedirs("exportacoes_iris", exist_ok=True)
saida = f"exportacoes_iris/iris_gostinho_{ANO}_{hoje}.zip"
with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("agencias.csv", csvtxt(ags, ["sigla", "ano", "situacao", "reunioes", "deliberacoes", "primeira", "ultima", "reunioes_no_canal", "analisadas", "faltam", "motivo_faltam", "com_link_documento"]))
    z.writestr("diretores.csv", csvtxt(dl, ["agencia", "nome", "cargo", "inicio", "fim"]))
    z.writestr("deliberacoes.csv", csvtxt(delib, list(delib[0].keys()) if delib else ["id"]))
    z.writestr("votos.csv", csvtxt(votos, ["deliberacao_id", "agencia", "diretor", "voto"]))
    z.writestr("schema.sql", SCHEMA); z.writestr("README.md", README)
print(saida, f"{os.path.getsize(saida)//1024} KB", "|", len(ags), "agências,", len(delib), "deliberações,", len(votos), "votos,", len(dl), "diretores")
