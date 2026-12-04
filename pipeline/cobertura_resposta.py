"""Bloco «Cobertura desta resposta» — rodar antes de TODA resposta sobre diretor/assunto.
Uso: python3 pipeline/cobertura_resposta.py <agencia> [diretor] [tema] [AAAA-AAAA]
Diz: o que existe no canal × o que tem texto × o que foi analisado (período), presença do diretor,
lacunas (sem legenda, Whisper pendente, anos não analisados, datas de upload) e a taxa da conferência cega."""
import sys, os, json, re, glob, sqlite3, collections
ag = (sys.argv[1] if len(sys.argv) > 1 else "antt").lower()
dire = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != "-" else None
tema = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "-" else None
per = sys.argv[4] if len(sys.argv) > 4 else None
D = "data" if ag == "antt" else f"data/{ag}"
if not os.path.exists(f"{D}/videos.jsonl"):
    print(f"**Cobertura desta resposta:** a agência {ag.upper()} ainda NÃO está na base — não temos dados para responder."); sys.exit()
a0, a1 = (per.split("-") + [per])[:2] if per else ("2018", "9999")  # recorte padrão do projeto: 2018 em diante (decisão de nov/2026)
V = [json.loads(l) for l in open(f"{D}/videos.jsonl")]
V = [v for v in V if not v.get("duplicata_de") and v["tipo"] != "outro" and a0 <= (v.get("data") or "")[:4] <= a1]
tx = lambda v: os.path.exists(f"{D}/transcricoes/{v['id']}.json")
an = lambda v: os.path.exists(f"{D}/analise/{v['id']}.analise.json") or os.path.exists(f"{D}/analise_eventos/{v['id']}.evento.json")
c = collections.Counter(); anos_falt = collections.Counter(); sem = []
for v in V:
    t = "reuniões de diretoria" if v["tipo"] == "diretoria" else "eventos (audiências/participativas/workshops)"
    c[(t, "canal")] += 1; c[(t, "texto")] += tx(v); c[(t, "analisado")] += an(v)
    if tx(v) and not an(v): anos_falt[(t, (v.get("data") or "????")[:4])] += 1
    if not tx(v): sem.append(v)
L = ["**Cobertura desta resposta** (" + ag.upper() + (f", {per}" if per else ", 2018 em diante") + "):"]
_datas = {t: {(v.get("data") or "")[:10] for v in V if v["tipo"] == ("diretoria" if t.startswith("reuni") else v["tipo"]) and v.get("data")} for t in ("reuniões de diretoria",)}
for t in ("reuniões de diretoria", "eventos (audiências/participativas/workshops)"):
    if c[(t, "canal")]:
        L.append(f"- {t}{' (vídeos)' if t.startswith('reuni') else ''}: {c[(t,'canal')]} no canal · {c[(t,'texto')]} com texto · **{c[(t,'analisado')]} analisados**" + (f" · {len(_datas[t])} datas distintas no canal" if t in _datas and _datas[t] else ""))
falt = collections.defaultdict(list)
for (t, a), n in sorted(anos_falt.items()): falt[t].append(f"{a}: {n}")
_vid_ano = collections.Counter(); _dt_ano = collections.defaultdict(set)
for v in V:
    if v["tipo"] == "diretoria": _vid_ano[(v.get("data") or "????")[:4]] += 1; _dt_ano[(v.get("data") or "????")[:4]].add((v.get("data") or "")[:10])
for t, xs in falt.items():
    L.append(f"- ⚠️ {t} com texto ainda NÃO analisados — " + ", ".join(xs) + " (a resposta não inclui esses anos/eventos)")
    if t.startswith("reuni"):
        for x in xs:
            a_, n_ = x.split(": ")
            if _dt_ano[a_] and _vid_ano[a_] / len(_dt_ano[a_]) >= 4 and int(n_) >= 20:
                L.append(f"  ↳ {a_}: a agência publicou ≈ {_vid_ano[a_] / len(_dt_ano[a_]):.0f} vídeos curtos por data (um clipe por item); os {n_} clipes sem análise são **lacuna real**, não sessões inteiras: itens e votos de {a_} estão incompletos e as contagens de {a_} subestimam")
if sem:
    wh = set()
    for f in glob.glob(f"{D}/sem_legenda.jsonl"):
        wh |= {json.loads(l)["id"] for l in open(f) if l.strip()}
    L.append(f"- Sem texto: {len(sem)} vídeo{'s' if len(sem) != 1 else ''} (privados, sem legenda ou aguardando Whisper no Mac) — ver sem_transcricao.md")
db = "data/regulacao.db" if ag == "antt" else f"{D}/regulacao.db"
if os.path.exists(db) and dire:
    k = sqlite3.connect(db)
    q = "select count(distinct r.id), count(*), min(r.data), max(r.data) from votos v join itens i on i.id=v.item_id join reunioes r on r.id=i.reuniao_id where v.diretor=? and substr(r.data,1,4) between ? and ?"
    a = [dire, a0, a1]
    if tema: q += " and v.item_id in (select item_id from item_temas where tema=?)"; a.append(tema)
    nr, nv, d0, d1 = k.execute(q, a).fetchone()
    L.append(f"- {dire}: {nv} votos em {nr} reuniões" + (f" ({d0} a {d1})" if nr else " — **sem votos na base neste recorte**") + (f" no tema «{tema}»" if tema else ""))
    up = sum(1 for (o,) in k.execute("select r.video_id from reunioes r join itens i on i.reuniao_id=r.id join votos v on v.item_id=i.id where v.diretor=? group by r.id", [dire])
             if os.path.exists(f"{D}/analise/{o}.analise.json") and re.search(r"upload", json.dumps(json.load(open(f"{D}/analise/{o}.analise.json")).get("reuniao", {}), ensure_ascii=False), re.I))
    if up: L.append(f"- {up} dessas reuniões têm data tirada do upload do vídeo (pode diferir da sessão em dias/semanas)")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qualidade_lib
EXTRA = {"anm": "; cruzamento com as atas oficiais: resultado 97,9% (agencias/anm/qualidade/cruzamento_atas.md)",
         "antt": "; 2019 é o ano mais fraco (legendas truncadas, 75–92%); eventos: 100% dos trechos literais encontrados, 95% a até 2 min do minuto citado"}
_q = qualidade_lib.resumo(ag)
L.append(f"- Conferência cega ({'lida de agencias/' + ag + '/qualidade/' if _q else 'ainda NÃO feita para esta agência'}): " + (_q + EXTRA.get(ag, "") + " — " if _q else "") + "mede consistência entre dois leitores da mesma legenda, não verdade absoluta. Legenda automática: nomes e valores podem errar; itens sigilosos e voto escrito completo (SEI) não estão nos vídeos.")
print("\n".join(L))
