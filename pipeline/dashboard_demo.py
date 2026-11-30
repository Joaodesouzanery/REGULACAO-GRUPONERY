"""Dashboard DEMO de Monitoramento de Processos Regulatórios (Circle / IRIS / Grupo Nery) — 8 abas, 3 camadas (Monitorar → Analisar → Antecipar).
Dado PÚBLICO real da base (ANTT) de um grupo concessionário de rodovias, com nomes e números de processo MASCARADOS («Empresa Exemplo»).
Nenhum dado de cliente. Saída: documentos/dashboard/demo/index.html (HTML único, offline).
Uso: python3 pipeline/dashboard_demo.py [--parceiro circle|iris|nery]"""
import sys, os, re, json, base64, datetime, collections, statistics, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import previsao, prazos, mapa_tema, retiradas
from desfecho import desfecho_item
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARC = sys.argv[sys.argv.index("--parceiro") + 1] if "--parceiro" in sys.argv else "nery"
AG = "antt"; H = datetime.date.today()
RX = re.compile(r"Eco ?Rodovias|EcoRioMinas|Eco Rio Minas|Ecovias|Ecoponte|Eco ?101|Eco ?050|Ecosul|Eco ?135|Ecopistas|Ecovia", re.I)
c = previsao.conn(AG)
fmt = lambda s: datetime.date.fromisoformat(str(s)[:10]).strftime("%d/%m/%Y") if s and len(str(s)) >= 10 else (s or "—")

# máscara: cada concessionária do grupo vira «Concessionária Exemplo A/B/…»; nº de processo vira 50500.0XXXXX/AAAA
_mask, _letras = {}, "ABCDEFGHIJ"
def mascara(t):
    def nome(m):
        k = re.sub(r"\s", "", m.group(0).lower())
        if k not in _mask: _mask[k] = f"Concessionária Exemplo {_letras[len(_mask) % 10]}"
        return _mask[k]
    t = re.sub(r"(Concession[áa]ria\s+(d[aeo]s?\s+)?)?(" + RX.pattern + r")(\s+(do|da|de)\s+[A-ZÁÉÍÓÚ][\wçãõáéíóú]+)*(\s+S\.?\s?A\.?)?", nome, t or "", flags=re.I)
    t = re.sub(r"\d{5}\.?\d{6}/?\d{4}(-\d{2})?", "5XXXX.XXXXXX/AAAA", t)
    return re.sub(r"\s*\((legenda|inferido)[^)]*\)", "", t)

IT = [i for i in c.execute("select i.*, r.data, r.numero, r.video_id from itens i join reunioes r on r.id=i.reuniao_id order by r.data desc, i.id") if RX.search(f"{i['interessado']} {i['assunto']}")]
DUR = prazos.duracoes(AG)
VOT = lambda iid: [dict(diretor=v["diretor"], cat=v["categoria"], voto=mascara((v["voto"] or "")[:60]), trecho=mascara(re.sub(r"\s*>>\s*", " ", v["trecho"] or "").strip()[:180])) for v in c.execute("select * from votos where item_id=? order by eh_relator desc, id", (iid,))]
tema_de = lambda iid: (c.execute("select tema from item_temas where item_id=? limit 1", (iid,)).fetchone() or ["outros"])[0]

TEMA = {"concessoes_rodoviarias": "Concessões rodoviárias", "tarifas": "Tarifas e pedágio", "fiscalizacao_sancoes": "Fiscalização e sanções", "regulamentacao": "Regulamentação", "outros": "Outros"}
# processos (agrupados pelo nº normalizado)
procs = collections.OrderedDict()
for i in IT:
    k = prazos.chave(i["processo"]) or f"item-{i['id']}"
    p = procs.setdefault(k, dict(id=f"Processo {len(procs) + 1:02d}", interessado=mascara(i["interessado"]), assunto=mascara(i["assunto"]), tema=TEMA.get(tema_de(i["id"]), tema_de(i["id"]).replace("_", " ")), sessoes=[]))
    p["sessoes"].append(dict(data=fmt(i["data"]), iso=i["data"], reuniao=str(i["numero"]), item=str(i["item"]), resultado=mascara(i["resultado"]), relator=i["relator"] or "—",
                             link=mapa_tema.link(i["video_id"], i["ts"]), desfecho=desfecho_item(c, i["id"]), votos=VOT(i["id"]), resumo=mascara((i["resumo"] or "")[:260])))
for k, p in procs.items():
    s = sorted(p["sessoes"], key=lambda x: x["iso"]); p["sessoes"] = s
    ult = s[-1]; p["status"] = "decidido" if ult["desfecho"] != "pendente" and not re.match(r"\s*(retirad|pedido de vista|vista|sobrestad|adiad)", ult["resultado"], re.I) else "em andamento"
    if p["status"] == "em andamento" and ult["iso"] < (H - datetime.timedelta(days=730)).isoformat(): p["status"] = "sem retorno à pauta"
    p["ultima"] = ult["data"]; p["relator"] = ult["relator"]; p["desde"] = (H - datetime.date.fromisoformat(ult["iso"][:10])).days
    d = DUR.get(k); e = prazos.estatistica(DUR, d[1]) if d else None
    p["prazo"] = dict(dias=d[0], n=e["n"], mediana=round(e["mediana"]), p25=round(e["p25"]), p75=round(e["p75"])) if d and e and d[2] > 1 else None
PL = list(procs.values())

# diretoria (DG primeiro) com foto
M = json.load(open(f"{R}/data/mandatos.json"))
hoje = H.isoformat()
atuais = [m for m in M if (m.get("inicio") or "") <= hoje and (m.get("fim") or m.get("fim_legal") or "9") >= hoje and not m.get("saida")]
atuais.sort(key=lambda m: (0 if "Geral" in (m.get("cargo") or "") else 1, m.get("situacao") != "titular", m.get("inicio") or ""))
def foto(n):
    s = re.sub(r"[^a-z]+", "-", n.lower().translate(str.maketrans("áéíóúâêôãõç", "aeiouaeoaoc"))).strip("-")
    f = next(iter(glob.glob(f"{R}/docs/marca/diretores/antt/{s}*.jpg")), None)
    return "data:image/jpeg;base64," + base64.b64encode(open(f, "rb").read()).decode() if f else None
def perfil(n):
    v = list(c.execute("select categoria, count(*) n from votos where diretor=? group by categoria", (n,)))
    return {r["categoria"]: r["n"] for r in v}
DIR = [dict(nome=m.get("nome_completo") or m["diretor"], curto=m["diretor"], cargo=re.sub(r"\s*\(.*?\)", "", m.get("cargo", "")), situacao=m.get("situacao", ""), inicio=fmt(m.get("inicio")), fim=fmt(m.get("fim") or m.get("fim_legal")),
            ato=m.get("ato_dou") or ("DOU " + fmt(m["nomeacao_dou"]) if m.get("nomeacao_dou") else "a conferir no DOU"), foto=foto(m["diretor"]), perfil=perfil(m["diretor"]),
            relatou=sum(1 for p in PL for s in p["sessoes"] if s["relator"] == m["diretor"])) for m in atuais]

# agenda
cal = [x for x in json.load(open(f"{R}/data/calendario.json")) if x["data"] >= hoje][:8] if os.path.exists(f"{R}/data/calendario.json") else []
AGENDA = [dict(data=fmt(x["data"]), tipo=x.get("formato") or x.get("reuniao"), pauta=x.get("pauta") or "", fonte=x.get("fonte", "")) for x in cal]

# retiradas por relator (sinal 1)
lin, med = retiradas.por_diretor(AG)
_cur = {m["diretor"] for m in atuais}
RET = [dict(diretor=a, retiradas=n, relatados=t) for a, n, t, x, m, v, s in lin if a in _cur][:8]

# sucessão (sinal 2)
SUC = [dict(nome=d["curto"], fim=d["fim"], cargo=d["cargo"]) for d in DIR if d["fim"] != "—" and datetime.datetime.strptime(d["fim"], "%d/%m/%Y").date() <= H + datetime.timedelta(days=365)]

# base de busca (itens da ANTT 3 anos, mascarando só o grupo exemplo)
desde = (H - datetime.timedelta(days=3 * 365)).isoformat()
BUSCA = [dict(d=fmt(r["data"]), r=str(r["numero"]), a=mascara(r["assunto"])[:160], i=mascara(r["interessado"])[:80], res=mascara(r["resultado"])[:80], rel=r["relator"] or "", l=mapa_tema.link(r["video_id"], r["ts"]))
         for r in c.execute("select i.*, r.data, r.numero, r.video_id from itens i join reunioes r on r.id=i.reuniao_id where r.data>=? order by r.data desc", (desde,))]

# casos semelhantes para o processo em destaque (o mais recente em andamento, senão o mais recente)
dest = next((p for p in PL if p["status"] == "em andamento"), PL[0])
import similares
SIM = []
for s in similares.similares(AG, dest["assunto"], n=12):
    try:
        it = c.execute("select i.*, r.data, r.numero, r.video_id from itens i join reunioes r on r.id=i.reuniao_id where i.id=?", (s["item_id"] if isinstance(s, dict) else s[0],)).fetchone()
    except Exception: it = None
    if it and not RX.search(f"{it['interessado']} {it['assunto']}"):
        SIM.append(dict(data=fmt(it["data"]), assunto=mascara(it["assunto"])[:150], resultado=mascara(it["resultado"])[:90], relator=it["relator"] or "—", unanime=bool(it["unanime"]), link=mapa_tema.link(it["video_id"], it["ts"])))

KPI = dict(processos=len(PL), andamento=sum(p["status"] != "decidido" for p in PL), sessoes=sum(len(p["sessoes"]) for p in PL),
           ultima=PL[0]["ultima"] if PL else "—", reunioes_base=c.execute("select count(*) from reunioes").fetchone()[0], itens_base=c.execute("select count(*) from itens").fetchone()[0])
ALERTAS = ([f"{p['id']} em andamento há {p['prazo']['dias']} dias (75% dos parecidos decidem em até {p['prazo']['p75']})" for p in PL if p["status"] == "em andamento" and p["prazo"] and p["prazo"]["dias"] > p["prazo"]["p75"]][:3]
           + [f"Mandato de {s['nome']} ({s['cargo']}) termina em {s['fim']}" for s in SUC][:3]
           + ([f"Próxima reunião da diretoria: {AGENDA[0]['data']}"] if AGENDA else []))
DADOS = dict(gerado=H.strftime("%d/%m/%Y"), kpi=KPI, alertas=ALERTAS, processos=PL[:40], destaque=dest, diretoria=DIR, agenda=AGENDA, retiradas=RET, sucessao=SUC, similares=SIM[:10], busca=BUSCA)

b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()
LOGO = {"nery": "docs/marca/grupo_nery/logo_branco.png", "circle": "docs/marca/circle/logo_circle_branco.png", "iris": "docs/marca/iris/logo_iris_branco.png"}
logos = f'<img src="data:image/png;base64,{b64(R + "/" + LOGO["nery"])}">' + (f'<span class="x">+</span><img src="data:image/png;base64,{b64(R + "/" + LOGO[PARC])}">' if PARC != "nery" else "")
html = open(f"{R}/pipeline/dashboard_demo.html").read().replace("/*DADOS*/", json.dumps(DADOS, ensure_ascii=False)).replace("<!--LOGOS-->", logos)
out = f"{R}/documentos/dashboard/demo/index.html" if PARC == "nery" else f"{R}/documentos/dashboard/demo/index_{PARC}.html"
os.makedirs(os.path.dirname(out), exist_ok=True); open(out, "w").write(html)
print(out, f"{len(html) // 1024} KB;", KPI, "| máscaras:", sorted(set(_mask.values())))
