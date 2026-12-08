#!/usr/bin/env python3
"""Pacote «gostinho» para o app IRIS Regulação (Supabase): SÓ deliberações + votos, de um ano (padrão 2026).

Uso: python3 pipeline/exportar_iris.py [--ano 2026]
Saída: exportacoes_iris/iris_gostinho_<ano>_<data>.zip  (FORA do git; ver .gitignore)

Vai: deliberacoes.csv, votos.csv, diretores.csv, agencias.csv, schema.sql, README.md.
NÃO vai (de propósito): trechos literais, justificativas, tom, resumos, análises, perfis,
previsões, eventos, temas inferidos, dados de cliente. Só links públicos (YouTube no minuto).
"""
import argparse, csv, datetime, glob, io, os, re, sqlite3, zipfile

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

VOTO_OK = {"relator", "acompanha", "diverge", "vista", "vencido", "revisor_acompanha", "revisor_diverge", "nao_votou", "outro"}

delib, votos, dirs, ags = [], [], {}, []
_vist = set()
for ag, db in bancos():
    c = sqlite3.connect(db); c.row_factory = sqlite3.Row
    rows = c.execute("""select i.id, i.item, i.ts, i.processo, i.interessado, i.assunto, i.relator, i.resultado, i.unanime,
                        r.numero, r.data, r.video_id from itens i join reunioes r on r.id=i.reuniao_id
                        where substr(r.data,1,4)=? order by r.data, i.id""", (ANO,)).fetchall()
    if not rows: continue
    nreun = len({x["numero"] or x["data"] for x in rows})
    for x in rows:
        did = f"{ag}-{x['id']}"
        s = seg(x["ts"])
        delib.append(dict(id=did, agencia=ag.upper(), data=x["data"], reuniao=x["numero"] or "", item=x["item"] or "",
                          processo=x["processo"] or "", interessado=x["interessado"] or "", assunto=(x["assunto"] or "")[:300],
                          relator=x["relator"] or "", resultado=resultado_norm(x["resultado"]),
                          unanime="" if x["unanime"] is None else bool(x["unanime"]),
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
    ags.append(dict(sigla=ag.upper(), ano=ANO, reunioes=nreun, deliberacoes=len(rows),
                    primeira=min(x["data"] for x in rows), ultima=max(x["data"] for x in rows)))

def csvtxt(lst, campos):
    b = io.StringIO(); w = csv.DictWriter(b, fieldnames=campos); w.writeheader(); w.writerows(lst); return b.getvalue()

dl = [dict(agencia=k[0], nome=k[1], **(v or dict(cargo="", inicio="", fim=""))) for k, v in sorted(dirs.items())]
SCHEMA = """-- IRIS Regulação · gostinho (deliberações + votos). Postgres/Supabase.
create table if not exists agencias (sigla text primary key, ano int, reunioes int, deliberacoes int, primeira date, ultima date);
create table if not exists diretores (agencia text references agencias(sigla), nome text, cargo text, inicio date, fim date,
  primary key (agencia, nome));
create table if not exists deliberacoes (id text primary key, agencia text references agencias(sigla), data date, reuniao text,
  item text, processo text, interessado text, assunto text, relator text,
  resultado text check (resultado in ('aprovado','negado','retirado','vista','adiado','outro','nao_informado')),
  unanime boolean, link_video text);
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
    z.writestr("agencias.csv", csvtxt(ags, ["sigla", "ano", "reunioes", "deliberacoes", "primeira", "ultima"]))
    z.writestr("diretores.csv", csvtxt(dl, ["agencia", "nome", "cargo", "inicio", "fim"]))
    z.writestr("deliberacoes.csv", csvtxt(delib, list(delib[0].keys()) if delib else ["id"]))
    z.writestr("votos.csv", csvtxt(votos, ["deliberacao_id", "agencia", "diretor", "voto"]))
    z.writestr("schema.sql", SCHEMA); z.writestr("README.md", README)
print(saida, f"{os.path.getsize(saida)//1024} KB", "|", len(ags), "agências,", len(delib), "deliberações,", len(votos), "votos,", len(dl), "diretores")
