"""PROTÓTIPO (1 página) do novo bloco «Desfechos»: 3 grupos (Decisão tomada · Em aberto · Outros) em barra empilhada, tabela de 1 linha por rótulo com n, %
e os 3 processos mais recentes (nº, data, ▶ link no minuto) e 2 trechos curtos (≤ 20 palavras) com link. Só para aprovar o desenho; depois vira d.desfechos().
Uso: python3 pipeline/prototipo_desfechos.py ons [--marca iris]  → clientes/_prospeccao/ons/demonstrativo/PROTOTIPO_desfechos.pdf (fora do git)"""
import sys, os, re, json, collections, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(RAIZ)
SLUG = sys.argv[1]; MARCA = sys.argv[sys.argv.index("--marca") + 1] if "--marca" in sys.argv else "iris"
os.environ["MARCA_PARCEIRO"] = MARCA
if MARCA != "circle": os.environ["LOGO_PARCEIRO_B"] = f"docs/marca/{MARCA}/logo_{MARCA}_branco.png"; os.environ["LOGO_PARCEIRO_P"] = f"docs/marca/{MARCA}/logo_{MARCA}_azul.png"
import previsao, design as d, desfecho as DF, recorte_entidade as RE
from diretores_lib import link_video, seg_link
E = d.E
PAST = f"clientes/_prospeccao/{SLUG}"; EMP = json.load(open(f"{PAST}/empresa.json", encoding="utf-8")); AG = EMP["agencias"][0]
c = previsao.conn(AG); ITS = list(reversed(RE.itens(c, EMP)))   # mais recentes primeiro
GRUPOS = [("Decisão tomada", {"unan", "maioria", "rejeit", "provido", "negado", "prejud"}, "#1F6F5C"), ("Em aberto", {"retirado", "adiado", "vista"}, "#C98A1B"), ("Outros", {"sem_delib", "outro"}, "#8A93A3")]
def grupo(i):
    k = DF.classe(i["resultado"])
    return next(g for g in GRUPOS if k in g[1])
def fd(s): return datetime.date.fromisoformat(str(s)[:10]).strftime("%d/%m/%Y")
def lk(i): return link_video(i["video_id"], seg_link(i["ts"]))
tot = len(ITS); por_g = collections.Counter(grupo(i)[0] for i in ITS)
assert sum(por_g.values()) == tot, "soma dos grupos ≠ total"
barra = '<div style="display:flex;height:26px;border-radius:6px;overflow:hidden;margin:8px 0 4px">' + "".join(f'<div style="width:{100*por_g[g[0]]/tot:.1f}%;background:{g[2]};color:#fff;font:700 9.5pt sans-serif;display:flex;align-items:center;justify-content:center">{por_g[g[0]]}</div>' for g in GRUPOS if por_g[g[0]]) + "</div>"
leg = " &nbsp; ".join(f'<span style="color:{g[2]}">■</span> {g[0]}: <b>{por_g[g[0]]}</b> ({100*por_g[g[0]]/tot:.0f}%)' for g in GRUPOS)
RXE = RE.regras(EMP)[0]
def curto(t, i):
    for s in re.split(r"(?<=[.!?])\s+", (t or "").strip()):
        w = s.split()
        if 8 <= len(w) <= 20 and len(re.findall(r"\d", s)) <= 6 and not re.match(r"(>>|obrigad|bom dia|boa tarde)", s, re.I) and not re.search(r"\b(eh|ahn|né)\b", s, re.I) and s[0].isupper() and s[-1] in ".!?": return s
    return None
def trecho(its):
    for i in its:
        for v in c.execute("select * from votos where item_id=? and trecho is not null and trecho!='' order by eh_relator desc", (i["id"],)):
            s = curto(v["trecho"], i)
            if s and (RXE.search(v["trecho"]) or len(set(re.findall(r"\w{5,}", s.lower())) & set(re.findall(r"\w{5,}", (i["assunto"] or "").lower()))) >= 1):
                return s, v["diretor"], i
    return None
linhas = []; por_rot = collections.OrderedDict()
for i in ITS:
    k = DF.ROT_CURTO.get(DF.classe(i["resultado"]), "Sem resultado registrado"); por_rot.setdefault((grupo(i)[0], k), []).append(i)
for g in GRUPOS:
    for (gn, k), its in sorted(por_rot.items(), key=lambda x: -len(x[1])):
        if gn != g[0]: continue
        rec = '<span style="font-size:7.6pt;line-height:1.3">' + " &nbsp;·&nbsp; ".join(f'{E((x["processo"] or x["assunto"] or "")[:20])} ({fd(x["data"])}) <a href="{lk(x)}">▶</a>' for x in its[:3]) + "</span>"
        linhas.append([f'<span style="color:{g[2]}">■</span> {E(k)}', str(len(its)), f"{100*len(its)/tot:.0f}%", rec])
tb = d.tabela(["Desfecho", "n", "%", "3 mais recentes"], linhas, larg=[34, 6, 7, 53])
decid = [i for i in ITS if grupo(i)[0] == "Decisão tomada"]; aberto = [i for i in ITS if grupo(i)[0] == "Em aberto"]
cit = ""
for rotulo, its in (("Decisão", decid), ("Em aberto (pedido de vista ou retirada)", aberto)):
    r = trecho(its)
    if r: s, q, i = r; cit += d.citacao(s, q, f"{rotulo} · {fd(i['data'])} · item {i['numero']}" if 'numero' in i.keys() else f"{rotulo} · {fd(i['data'])}", lk(i))
corpo = f'<p>{tot} itens da {E(EMP["nome"].split("(")[0].strip())} na diretoria da {d.NOME_AG.get(AG, AG.upper())}, do mais recente ao mais antigo. A soma dos três grupos fecha o total ({tot}).</p>{barra}<div style="font-size:9pt;margin-bottom:8px">{leg}</div>{tb}<div style="margin-top:8px">{cit}</div>'
rod = "Critério: «sem voto divergente registrado» (a palavra «unânime» só quando a legenda a diz). Trecho = legenda automática, ≤ 20 palavras, com link no minuto; o texto completo fica na lista de auditoria."
pag = d.tecnica("Protótipo", "Desfechos e trechos", corpo, AG, rodape=rod)
out = f"{PAST}/demonstrativo/PROTOTIPO_desfechos"; os.makedirs(os.path.dirname(out), exist_ok=True)
d.documento([pag], "Protótipo desfechos", out); print(out + ".pdf", dict(por_g))
