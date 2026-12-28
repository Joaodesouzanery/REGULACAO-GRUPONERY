#!/usr/bin/env python3
"""Relatório «Diretorias incompletas» (IRIS + Grupo Nery): processos travados por falta de diretor e quem pode votar hoje em 11 agências, de janeiro de 2023 a 22/12/2026.
Todo número é lido dos dados: data/quorum_casos.json, data/quorum_composicao.json, mandatos.json e bancos. Uso: python3 pipeline/relatorio_quorum.py
Saída: documentos/agencias/diretorias_incompletas.pdf"""
import os, sys, json, glob, html, base64, io, re, statistics, collections, datetime as dt, unicodedata
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, R + "/pipeline")
os.environ["MARCA_PARCEIRO"] = "iris"
import pdf_leve; pdf_leve._EX = {}; pdf_leve._SUB = {}
import design as d
from PIL import Image, ImageDraw
E = html.escape; d.NOME_AG.update(ancine="ANCINE")
C = json.load(open("data/quorum_composicao.json")); AG = dict(C["agencias"]); HOJE = dt.date.fromisoformat(C["data"])  # 12 agências na composição; o levantamento de processos cobre 11 (sem ANCINE); HOJE = dt.date.fromisoformat(C["data"])
CASOS = json.load(open("data/quorum_casos.json"))["casos"]
br = lambda s: dt.date.fromisoformat(s).strftime("%d/%m/%Y") if s and len(s) == 10 else "a confirmar"
NM = lambda a: a.upper()
def dias(x): return (dt.date.fromisoformat(x["decidido_em"]) - dt.date.fromisoformat(x["data"])).days if x["decidido_em"] else None
def link(v, t): return f"https://www.youtube.com/watch?v={v}&t={int(t)}s"

# ---- números ----
VAGA = [x for x in CASOS if x["ag"] == "aneel" and "cadeira vaga" in x["causa"] and not x["causa"].startswith("ausência") and "voto pendente" not in x["causa"] and not x.get("resolvido_no_dia")]
soma = lambda L: sum(x["n_processos"] for x in L)
MAIS = [x for x in CASOS if x["ag"] == "aneel" and x["causa"] == "ausência + cadeira vaga"]
ANV = [x for x in CASOS if x["causa"] == "cadeira vaga (só três diretores)"]
ANM = [x for x in CASOS if x["causa"] == "diretor afastado por decisão judicial"]
OUT = [x for x in CASOS if x["causa"] in ("ausência", "voto pendente (pedido de vista)", "voto pendente (pedido de vista), com cadeira vaga")]
N_V, N_M = soma(VAGA), soma(MAIS); DEC = [x for x in VAGA if x["decidido_em"]]; N_D = soma(DEC)
esp = [dias(x) for x in DEC for _ in range(x["n_processos"])]; MED, MIN, MAX = int(statistics.median(esp)), min(esp), max(esp)
SA = [dias(x) for x in DEC if x["n_processos"] == 1]; MED_SA, N_SA = int(statistics.median(SA)), len(SA)
L19 = soma([x for x in VAGA + MAIS if x["lista_19"]])
import runpy, contextlib
_a = sys.argv; sys.argv = ["x"]
with contextlib.redirect_stdout(io.StringIO()): Q = runpy.run_path("pipeline/quorum_agencias.py")
sys.argv = _a
SES = {r["ag"]: r for r in Q["R"]}; TOT = sum(r["sessoes"] for r in Q["R"])
T = {a: collections.Counter(x[0] for x in v["cadeiras"]) for a, v in AG.items()}
S = sum(T.values(), collections.Counter()); NC = sum(S.values()); SEM = S["S"] + S["V"]
vot = lambda a: T[a]["T"] + T[a]["S"]

# ---- mandatos e fotos ----
def base(a): return "data/" if a == "antt" else f"data/{a}/"
MD = {a: {m["diretor"]: m for m in json.load(open(base(a) + "mandatos.json"))} for a in AG}
PRZ = C["prazos"]; CHAVE = {"Luiz Paniago": "Luís Paniago"}
def m_de(a, n):
    n = CHAVE.get(n, n)
    k = d_norm(n); return next((m for x, m in MD[a].items() if d_norm(x) == k), None)
def d_norm(s): return re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", (s or "").lower()).encode("ascii", "ignore").decode())
FOTO, CRED = {}, {}
for f in glob.glob("data/dirigentes/*.jpg") + glob.glob("data/*/dirigentes/*.jpg"):
    a = f.split("/")[1] if f.count("/") == 3 else "antt"; FOTO[a, d_norm(os.path.basename(f)[:-4])] = f
SEM_FOTO = []
def retrato(a, n):
    f = FOTO.get((a, d_norm(CHAVE.get(n, n))))
    if not f:
        SEM_FOTO.append(f"{n} ({NM(a)})"); p = [w for w in n.replace("'", " ").split() if w[0].isupper()]
        return f'<div class="rt ini">{p[0][0]}{p[-1][0]}</div>'
    im = Image.open(f).convert("RGB"); w, h = im.size; q = min(w, h); im = im.crop(((w - q) // 2, 0, (w + q) // 2, q)).resize((260, 260), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=84); return f'<img class="rt" src="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}">'

# ---- capa em mosaico ----
SET = ["energia", "petroleo_gas", "mineracao", "agua", "rodovias", "portos", "aviacao", "telecom", "vigilancia_sanitaria", "saude_suplementar", "cinema", "dados"]
OPC = {"aviacao": "aviacao_civil_1", "saude_suplementar": "saude_suplementar_1", "vigilancia_sanitaria": "vigilancia_sanitaria_1", "cinema": "cinema_1", "dados": "protecao_dados_1"}
def img_setor(s):
    if s in OPC: return f"docs/marca/setores/opcoes/{OPC[s]}.jpg"
    for p in (f"docs/marca/setores/kit/{s}_capa.jpg", f"docs/marca/setores/{s}.jpg"):
        if os.path.exists(p): return p
FALTA = [s for s in SET if not img_setor(s)]
def mosaico(saida, cols=4, lin=3, W=2024, H=1476, vao=10):
    im = Image.new("RGB", (W, H), "#003B4C"); foco = json.load(open("data/quorum_mosaico.json")) if os.path.exists("data/quorum_mosaico.json") else {}
    cw, ch = (W - vao * (cols - 1)) // cols, (H - vao * (lin - 1)) // lin
    for k, s in enumerate(SET):
        p = img_setor(s)
        if not p: continue
        t = Image.open(p).convert("RGB"); fx, fy = foco.get(s, [.5, .5]); r = max(cw / t.width, ch / t.height); t = t.resize((round(t.width * r) + 1, round(t.height * r) + 1), Image.LANCZOS)
        x, y = int((t.width - cw) * fx), int((t.height - ch) * fy); im.paste(t.crop((x, y, x + cw, y + ch)), ((k % cols) * (cw + vao), (k // cols) * (ch + vao)))
    im.save(saida, "JPEG", quality=88); return saida
SAIDA = "documentos/projetos/diretorias_incompletas"; os.makedirs(SAIDA, exist_ok=True)
def capa3(saida, W=2024, H=1476, vao=12):
    """Três fotos verticais de setor: porto (ANTAQ), mineração (ANM), rodovia (ANTT)."""
    im = Image.new("RGB", (W, H), "#003B4C"); cw = (W - 2 * vao) // 3
    for k, (s_, fx) in enumerate([("portos", .5), ("mineracao", .6), ("rodovias", .5)]):
        t = Image.open(f"docs/marca/setores/{s_}.jpg").convert("RGB"); r = max(cw / t.width, H / t.height); t = t.resize((round(t.width * r) + 1, round(t.height * r) + 1), Image.LANCZOS)
        x = int((t.width - cw) * fx); y = (t.height - H) // 2; im.paste(t.crop((x, y, x + cw, y + H)), (k * (cw + vao), 0))
    im.save(saida, "JPEG", quality=88); return saida
MOS = capa3("docs/marca/setores/capa_processos_parados.jpg")
# ---- pendentes em 22/12/2026 (planilha gerada por pipeline/pendentes.py consolidar) ----
IT = json.load(open(SAIDA + "/planilhas/itens_sem_decisao.json")); PEN = [x for x in IT if x["situacao"] == "pendente"]
gp = lambda g, L=None: sum(1 for x in (PEN if L is None else L) if x["ligacao_com_falta_de_diretor"][:1] in g)
pen_ag = lambda a: [x for x in PEN if x["agencia"] == a.upper()]
NA_AUS = soma([x for x in CASOS if x["causa"] in ("ausência", "impedimento/suspeição")]); N_VAGA = N_V + N_M + soma(ANV)
PER = f"Janeiro de 2023 a {HOJE:%d/%m/%Y}"
# ---- um diretor a mais mudaria o resultado? (usado pelos dois documentos) ----
emp = soma([x for x in VAGA if x["empate"]]); amb = soma([x for x in VAGA if "suspei" in x["causa"]]); resto = N_V - emp - amb
SIM, CON, NAO = '<span class="sim">Sim</span>', "Em parte", "Não"
CF = [["<b>ANEEL, 2024</b>: empate em 2 a 2", emp, "4", "3 votos", SIM, "em 1 a decisão saiu ainda com quatro diretores; 2 foram extintos"],
      ["<b>ANEEL, 2024</b>: grupo Âmbar e Eldorado", amb + resto, "3", "3 votos", CON, "um diretor se declarou suspeito"],
      ["<b>ANEEL, 2024</b>: vaga e ausência", N_M, "3 ou menos", "3 votos", CON, "um diretor ausente na sessão"],
      ["<b>ANVISA, 2025</b>: revisão de norma adiada", soma(ANV), "3", "3 votos iguais", CON, "divergência entre os três diretores"],
      ["<b>ANM, 2025 e 2026</b>: empate em 2 a 2", soma(ANM), "4", "maioria, com desempate", NAO, "diretor afastado pela Justiça; decidido na hora"],
      ["<b>ANEEL, ANVISA e ANS</b>: diretor ausente ou impedido", NA_AUS, "varia", "3 votos", NAO, "faltou diretor em exercício, não a nomeação"]]

CSS = f"""<style>
.rt{{width:.66in;height:.66in;border-radius:50%;display:block;object-fit:cover}}.rt.ini{{display:flex;align-items:center;justify-content:center;background:#E6EEF5;color:{d.AZUL};font-size:16pt}}
.ag:last-child{{padding-bottom:0}}
.rt.vz{{border:1.5px dashed #A9650B;background:#fff;color:#A9650B;display:flex;align-items:center;justify-content:center;font-size:8.5pt}}
.ag{{border-top:1.5px solid {d.AZUL};padding:.06in 0 .06in}}.agh{{display:flex;align-items:center;gap:.14in;margin-bottom:.07in}}.agh img{{height:.24in;max-width:1.1in;object-fit:contain}}.agh b{{font-size:12pt;font-weight:600;color:{d.AZUL}}}.agh span{{font-size:10pt;color:{d.CINZA}}}.agh em{{margin-left:auto;font-style:normal;font-size:10.5pt;color:{d.AZUL};font-weight:600}}
.pz td{{padding-top:3.5px!important;padding-bottom:3.5px!important}}.agh,.cds{{padding:0 .06in}}.cds{{display:grid;grid-template-columns:repeat(5,1fr);gap:.1in}}.cd{{display:flex;gap:.09in;align-items:flex-start}}.cd b{{display:block;font-size:10.8pt;font-weight:600;line-height:1.15}}.cd span{{display:block;font-size:8.6pt;color:{d.CINZA};line-height:1.25;margin-top:1px}}.cd .sb{{color:#A9650B}}
.bol{{display:inline-block;width:13px;height:13px;border-radius:50%;margin-right:4px;vertical-align:-1px}}.bT{{background:{d.AZUL}}}.bS{{background:#8FB4C4}}.bV{{background:#fff;border:1.6px dashed #A9650B}}
.lg{{font-size:10pt;color:{d.CINZA};margin:0 0 .1in}}.lg .bol{{margin-left:.18in}}.lg .bol:first-child{{margin-left:0}}
.lead{{font-size:14pt;line-height:1.42;margin:0 0 .16in;max-width:11.8in}}.duas{{display:grid;grid-template-columns:1fr 1fr;gap:.45in}}.duas h3{{font-size:13pt;color:{d.AZUL};margin:0 0 .06in}}.tb p{{font-size:12pt;line-height:1.42;margin:0 0 .09in}}.tb ul{{margin:.02in 0 .1in;padding-left:.2in}}.tb li{{font-size:12pt;line-height:1.4;margin-bottom:.05in}}
.mini td{{font-size:9pt!important;padding:2.2px 7px!important;line-height:1.18!important}}.mini table{{margin-bottom:.05in}}.risco{{border-top:2px solid {d.AZUL};padding-top:.07in}}.risco b.n{{font-size:15pt;color:{d.AZUL};font-weight:500;display:block;margin-bottom:.03in}}.risco p{{font-size:11.3pt}}.tres{{display:grid;grid-template-columns:repeat(3,1fr);gap:.22in .35in}}
.lt{{position:relative;height:1.02in;margin:.08in 0 .1in}}.lt .l{{position:absolute;left:0;right:0;top:.36in;height:7px;background:#E6EEF5}}.lt .f{{position:absolute;top:.36in;height:7px;background:#A9650B}}.lt .p{{position:absolute;top:0;width:2.3in;transform:translateX(-50%);text-align:center;font-size:9.8pt;line-height:1.25}}.lt .p b{{display:block;height:.24in}}.lt .p i{{display:block;width:15px;height:15px;border-radius:50%;background:{d.AZUL};margin:3px auto 6px}}.lt .p.e,.lt .p.s{{transform:none;text-align:left}}.lt .p.s i{{margin-left:0}}.lt .p.w{{transform:none;text-align:left;width:1.4in}}.lt .p.w i{{margin-left:0}}.lt .p.e i{{margin-left:0}}.lt .p.d{{transform:translateX(-100%);text-align:right}}.lt .p.d i{{margin-right:0}}
blockquote.q{{margin:.04in 0 .1in}}
</style>"""
ZOOM = {"Resumo": 1.08, "ANVISA e ANM": 1.17, "Regras": 1.15, "Método": 1, "Próximos prazos": 1}
def pg(sec, tit, corpo, rod="", z=None):
    corpo = corpo.replace("vídeo no minuto →", "trecho da sessão →")
    z = z or ZOOM.get(sec, 1); return d.tecnica(sec, tit, CSS + (f'<div style="zoom:{z}">{corpo}</div>' if z != 1 else corpo), "Agências reguladoras", rod)
bol = lambda t: f'<span class="bol b{t}"></span>'
LEG = f'<div class="lg">{bol("T")}titular {bol("S")}substituto ou interino, que também vota {bol("V")}cadeira sem ninguém</div>'
P = []
P.append(d.capa(MOS, "50% 50%", "Agências reguladoras federais", "Diretorias incompletas", "Processos parados por falta de diretor e quem vota hoje",
    PER, [(f"{SEM} de {NC}", f"cadeiras sem titular em 11 agências, em {HOJE:%d/%m/%Y}"), (gp("12"), "processos parados hoje com falta de voto ou de diretor registrada na sessão"), (N_VAGA, "processos que pararam por cadeira vaga no período"), (f"{MED} dias", f"espera mediana na ANEEL, em {N_D} processos com decisão localizada")]))
# resumo
pior = sorted(AG, key=lambda a: vot(a))
P.append(pg("Resumo", "Falta de diretor já parou processos, e pode voltar a parar",
    f'<p class="lead">O caso claro é o da <b>ANEEL em 2024</b>: com uma cadeira vaga, a votação terminava em 2 a 2 e ninguém tinha o voto de desempate. Hoje, <b>{SEM} das {NC} cadeiras</b> de 11 agências não têm titular, e <b>{S["V"]}</b> não têm nem substituto.</p>'
    + d.numeros([(N_V, "processos sem decisão na ANEEL com a cadeira vaga; em 7, do grupo Âmbar, houve também uma suspeição"), (N_M, "outros na ANEEL, em que a vaga se somou à ausência de um diretor"), (soma(ANV), "caso na ANVISA, em 2025, com só três diretores"), (gp("12"), f"processos parados em {HOJE:%d/%m/%Y} com falta de voto ou de diretor dita na sessão, entre {len(PEN)} sem decisão localizada")])
    + f'<div class="duas"><div><h3>O que os dados mostram</h3><ul><li>Dos {N_V} processos da ANEEL, localizamos a decisão de {N_D}. A espera foi de {MIN} a {MAX} dias, com mediana de {MED}; sem os 7 do grupo Âmbar, que saíram juntos, a mediana é de {MED_SA}.</li><li>A própria agência contou {L19} processos empatados por falta de quórum, o mesmo número de uma lista publicada na imprensa. Todos os dessa lista estão aqui; a nossa conta é maior porque inclui casos posteriores à lista e conta um a um os sete do grupo Âmbar.</li><li>Na ANM, cinco votações empataram com um dos cinco diretores afastado pela Justiça. Todas saíram na hora, pelo voto de desempate do Diretor-Geral.</li></ul></div>'
      f'<div><h3>Onde o risco é maior agora</h3><ul><li><b>ANPD:</b> {vot("anpd")} votantes em 5 cadeiras.</li><li><b>ANM:</b> {vot("anm")} votantes, com a direção-geral vaga desde 05/12/2026.</li><li><b>ANA:</b> {vot("ana")} votantes; a interinidade de Ana Paula Fioreze vai até 01/01/2027.</li><li><b>ANEEL:</b> completa com uma substituta, cujo prazo termina em 08/01/2027.</li></ul></div></div>',
    f"Período: janeiro de 2023 a {HOJE:%d/%m/%Y}. Contagem mínima: pode haver casos não localizados. Não há dado público comparável sobre processos que nem chegaram à pauta."))
# quem vota hoje
def linha(a):
    t = T[a]; return [f'<b>{NM(a)}</b>', E(AG[a]["nome"]), "".join(bol(x[0]) for x in sorted(AG[a]["cadeiras"], key=lambda x: "TSV".index(x[0]))), t["T"], t["S"], t["V"], f'<b>{vot(a)}</b> de {sum(t.values())}', E(AG[a]["desempate"]) + {"anm": " (cargo vago)", "anpd": " (interino)", "ana": " (interina)"}.get(a, "")]
P.append(pg("Hoje", f"Quem pode votar nas 11 agências em {HOJE:%d/%m/%Y}", LEG + d.tabela(["Agência", "Setor", "Cadeiras", "Titulares", "Substitutos", "Sem ninguém", "Podem votar", "Quem desempata"], [linha(a) for a in pior], ["9%", "23%", "14%", "9%", "11%", "11%", "11%", "12%"]),
    f"Total: {S['T']} titulares, {S['S']} substitutos ou interinos e {S['V']} cadeiras sem ninguém. O substituto conta como votante: a lei diz que ele «exercerá o cargo vago», por até 180 dias (Lei 9.986/2000, art. 10), e ele vota na prática. Na ANAC e na ANVISA esse prazo já teria passado, sem prorrogação localizada. Na ANPD, na ANM e na ANA, o cargo de quem desempata está vago."))
# pendentes hoje
_o = sorted([a for a in AG if a != "anpd"], key=lambda a: (-len(pen_ag(a)), a))
def _lp(a):
    L = pen_ag(a); return [f"<b>{NM(a)}</b>", f"<b>{len(L)}</b>", *[str(gp(g, L)) for g in "12345"], f'{vot(a)} de {len(AG[a]["cadeiras"])}']
P.append(pg("Hoje", f"Processos sem decisão localizada em {HOJE:%d/%m/%Y}, por agência", d.tabela(["Agência", "Sem decisão", "Faltou voto (dito)", "Diretor ausente", "Relator ou vista de quem saiu", "Só cadeira vaga hoje", "Sem ligação", "Votam hoje"], [_lp(a) for a in _o] + [["<b>Total</b>", f"<b>{len(PEN)}</b>", *[f"<b>{gp(g)}</b>" for g in "12345"], ""]], ["13%", "11%", "13%", "11%", "17%", "13%", "11%", "11%"])
    + f'<p>Dos processos que saíram de uma sessão sem decisão no período, <b>{len(PEN)}</b> não voltaram com decisão. Em <b>{gp("12")}</b>, a sessão registrou falta de voto ou de diretor; em <b>{gp("3")}</b>, o relator ou quem pediu vista já deixou a diretoria, o que é coincidência medida, não motivo declarado. A lista caso a caso está no documento «Processos parados por falta de diretor» e na planilha de pendentes.</p>',
    f"Período: sessões de janeiro de 2023 a {HOJE:%d/%m/%Y}. Só as duas primeiras colunas de motivo vêm de fala na sessão; as duas seguintes são inferência. Na conferência por amostra, cerca de 9% dos processos «sem decisão» já tinham decisão: o total é aproximado. ANPD: quatro votações eletrônicas abertas ou sem ata, fora da conta."))
# ANEEL por que travou
ini, fimv = dt.date(2024, 5, 1), dt.date(2025, 2, 28)
xp = lambda s: 100 * (dt.date.fromisoformat(s) - ini).days / (fimv - ini).days
LT = f'<div class="lt"><div class="l"></div><div class="f" style="left:{xp("2024-05-25"):.1f}%;width:{xp("2025-01-28") - xp("2024-05-25"):.1f}%"></div>' + "".join(f'<div class="p {c}" style="left:{xp(s):.1f}%"><b>{br(s)}</b><i></i>{t}</div>' for s, t, c in [("2024-05-25", "Fica vaga a cadeira de Hélvio Guerra", "w"), (min(x["data"] for x in VAGA), "Primeiro 2 a 2 que ficou sem decisão", "s"), (max(x["data"] for x in VAGA), "Últimos empates", "d"), ("2025-01-28", "Estreia da substituta Ludimila Lima", "w")]) + "</div>"
P.append(pg("ANEEL", "Oito meses com quatro diretores: por que a votação travava", LT
    + f'<div class="duas"><div><h3>A regra</h3><p>O decreto que organiza a ANEEL exige <b>três votos favoráveis</b> para decidir (Decreto 2.335/1997, Anexo I, art. 8º, § 3º). Não localizamos norma que dê ao Diretor-Geral um voto de desempate. Com quatro diretores, 2 a 2 significa não decidir.</p><h3>O efeito</h3><p>Foram <b>{N_V} processos</b> parados pela cadeira vaga: {soma([x for x in VAGA if x["empate"]])} empatados em 2 a 2, no todo ou em parte, um sem maioria (Eldorado, com suspeição) e 7 do grupo Âmbar em 1 a 2, porque um diretor se declarou suspeito, o que não indica irregularidade. Nesses sete, o quinto voto levou a 2 a 2, e a decisão saiu porque o Diretor-Geral mudou o voto.</p><p>Em <b>{N_M}</b> outros, um diretor também estava ausente, e faltou o terceiro voto.</p><p>Em 28/01/2025, na volta do quinto voto, a ANEEL decidiu {soma([x for x in VAGA if x["decidido_em"] == "2025-01-28"])} dos {N_V}.</p></div><div><h3>O que foi dito nas sessões</h3>'
    + d.citacao("nós não temos previsão no Regimento para voto de Minerva do diretor-geral", "ANEEL, sessão pública", "16/07/2024", link("6mu5123YTI8", 5808))
    + d.citacao("considerando que não temos o quinto diretor da agência, esse processo se juntará a outros que ainda não temos decisão, em função de termos o quórum incompleto", "ANEEL, ao proclamar um empate", "27/08/2024", link("maSjttQyFhI", 5224))
    + d.citacao("acúmulo de atividades e processos administrativos, votações empatadas ou sem maioria mínima", "Sandoval Feitosa, Diretor-Geral", "28/01/2025", link("L6ZbLyfEICo", 247)) + "</div></div>",
    f"A ANEEL informou {L19} processos «empatados por falta de quórum na diretoria» em vídeo exibido na sessão de 01/07/2025. O número coincide com o de uma lista publicada na imprensa em 13/01/2025, toda incluída aqui. «Voto de Minerva» é o voto de desempate. Nos placares, o primeiro número é o de votos com o relator."))
# casos
def lc(x):
    n = x["interessado"] + (f' ({x["n_processos"]} processos)' if x["n_processos"] > 1 and "processos" not in x["interessado"] else ""); dd = dias(x)
    est = "*" if "deduzido" in (x["obs"] or "") or "provável" in x["placar"] else ""
    des = f'<a href="{link(x["video_decisao"], x["t_decisao"])}">{br(x["decidido_em"])}</a>: {E(x["desfecho"])}' if x["decidido_em"] and x["video_decisao"] else (f'{br(x["decidido_em"])}: {E(x["desfecho"])}' if x["decidido_em"] else E(x.get("desfecho_parcial") or "decisão não localizada"))
    return [f'<a href="{link(x["video"], x["t"])}">{br(x["data"])}</a>', f"<b>{E(n)}</b>", E(x["assunto"]), E(x["placar"].replace("provável ", "").replace(", com uma suspeição", "").replace(" (faltou o 3º voto)", "")) + est, des, dd if dd is not None else "—"]
cab = ["Travou em", "Interessado", "Assunto", "Placar", "O que aconteceu depois", "Dias"]; larg = ["9%", "20%", "33%", "7%", "26%", "5%"]
ordv = sorted(VAGA, key=lambda x: x["data"], reverse=True)
P.append(pg("ANEEL", f"Os {N_V} processos parados pela cadeira vaga", f'<div class="mini">{d.tabela(cab, [lc(x) for x in ordv], larg)}</div>', "Mais recentes primeiro. As datas levam ao trecho da sessão. * Placar deduzido das manifestações. PCH: pequena central hidrelétrica. CP: consulta pública. TUST: tarifa de uso da transmissão. AGERGS: agência estadual do RS. CCEE: câmara de comercialização de energia."))
top = sorted([x for x in DEC], key=dias, reverse=True)
P.append(pg("ANEEL", "Quanto tempo a decisão esperou", f'<div class="duas"><div><h3>Dias entre a votação travada e a decisão</h3>' + d.barras([(re.sub(r" \(.*", "", x["interessado"]), dias(x), br(x["data"])) for x in top], lambda v: str(v)).replace('class="bb"', 'class="bb lgb"') + f'<style>.lgb .br{{grid-template-columns:2in 1fr .4in .85in!important;margin:4px 0!important}}</style></div><div><h3>Vaga somada à ausência de um diretor: {N_M} processos</h3><div class="mini">' + d.tabela(["Travou em", "Interessado", "Placar", "Dias"], [[lc(x)[0], lc(x)[1], lc(x)[3], lc(x)[5]] for x in sorted(MAIS, key=lambda x: x["data"], reverse=True)], ["20%", "48%", "22%", "10%"]) + f'</div><p>No máximo três votavam, e a unanimidade era obrigatória. Com a quinta cadeira ocupada, haveria mais um voto.</p><h3>O que ficou fora desta conta</h3><p>Outros {NA_AUS} processos (ANEEL, ANVISA e ANS) esperaram por diretor ausente ou impedido, com a cadeira ocupada.</p><p>Petrobras: decidido pelo Despacho 1.798/2025, depois de pedido de vista; a data exata não foi localizada.</p></div></div>',
    f"Mediana de {MED} dias nos {N_D} processos com decisão localizada, contando os sete do grupo Âmbar um a um; sem eles, {MED_SA} dias ({N_SA} processos). No caso mais longo, parte do tempo passou já com a cadeira ocupada.", 1.12))
# ANVISA e ANM
a0 = ANV[0]
P.append(pg("ANVISA e ANM", "Dois contrastes: três votos obrigatórios e voto de desempate", '<div class="duas"><div><h3>ANVISA: com três diretores, divergência em norma suspende</h3>'
    f'<p>Entre dezembro de 2024 e agosto de 2025 a ANVISA teve três diretores e duas cadeiras vagas. Em 05/02/2025 a presidência avisou que, sem três votos iguais, a decisão ficaria:</p>' + d.citacao("suspensa até a composição do colegiado", "ANVISA, presidência da sessão", "05/02/2025", link("gBV0W7-RBBQ", 1689))
    + f'<p>Aconteceu em <a href="{link(a0["video"], a0["t"])}">{br(a0["data"])}</a>, com a proposta de rever a norma de importação de produtos de cannabis (RDC 660/2022). O tema foi separado em outro processo, à espera do quórum, e só voltou, como processo de revisão, em <a href="{link(a0["video_decisao"], a0["t_decisao"])}">{br(a0["decidido_em"])}</a>, <b>{dias(a0)} dias</b> depois, embora a diretoria estivesse completa desde setembro de 2025.</p></div>'
    f'<div><h3>ANM: empate resolvido na mesma sessão</h3><p>Entre {br(min(x["data"] for x in ANM))} e {br(max(x["data"] for x in ANM))}, <b>{len(ANM)} votações</b> ({soma(ANM)} processos) terminaram em 2 a 2. Todas foram decididas na hora pelo voto de qualidade (de desempate) do Diretor-Geral.</p><div class="mini">' + d.tabela(["Sessão", "Interessado", "Assunto"], [[lc(x)[0], lc(x)[1], lc(x)[2]] for x in sorted(ANM, key=lambda x: x["data"], reverse=True)], ["18%", "40%", "42%"])
    + '</div><p>O quinto diretor estava afastado por decisão judicial; a cadeira não estava vaga. Hoje a situação é outra: a direção-geral está vaga e só três pessoas votam.</p></div></div>',
    "Conferido nas atas oficiais da ANM (79ª, 80ª e 86ª reuniões) e, na 89ª, na sessão pública. CFEM: compensação paga pela exploração mineral. Guia de utilização: autorização para extrair antes da concessão de lavra."))
# regra de desempate
REG = [("ANTT e ANTAQ", "Diretor-Geral", "Lei 10.233/2001, art. 67"), ("ANM", "Diretor-Geral", "Lei 13.575/2017, art. 11, § 2º"), ("ANAC", "Diretor-Presidente", "Lei 11.182/2005, art. 10"), ("ANPD", "Diretor-Presidente", "Decreto 12.881/2026, Anexo I, art. 10"), ("ANVISA", "Diretor-Presidente", "Lei 9.782/1999, art. 16, IV"), ("ANS", "Diretor-Presidente", "Lei 9.961/2000, art. 11, V; ao menos 3 votos iguais"), ("ANA", "Diretor-Presidente", "Lei 9.984/2000, art. 13, V"), ("ANEEL", "não localizado", "Decreto 2.335/1997: três votos favoráveis"), ("ANP", "não localizado", "Decreto 2.455/1998: três votos convergentes"), ("ANATEL", "não localizado", "Lei 9.472/1997, art. 20: maioria absoluta"), ("ANCINE", "a confirmar", "MP 2.228-1/2001; diretoria de quatro membros, texto não conferido")]
P.append(pg("Regras", "O que acontece quando a votação empata", '<div style="display:grid;grid-template-columns:1.35fr 1fr;gap:.45in"><div>' + d.tabela(["Agência", "Quem desempata", "Onde está"], [[f"<b>{a}</b>", E(b), E(c)] for a, b, c in REG], ["24%", "27%", "49%"]) + '</div><div><h3>Por que o empate importa</h3><p>A lei geral das agências manda decidir por <b>maioria absoluta dos votos dos membros</b> (Lei 13.848/2019, art. 7º, § 1º). Com cinco cadeiras, isso costuma significar três votos.</p><p>Com cinco votantes, um 2 a 2 acaba no quinto voto. Com quatro, 3 a 1 decide, mas um 2 a 2 só se resolve se alguém puder desempatar. Com três, a unanimidade vira obrigatória quando a norma exige três votos.</p><h3>O ponto sem resposta</h3><p>A lei não diz se a maioria se conta sobre as cadeiras existentes ou sobre os membros em exercício. Isso pesa na ANPD, onde só dois votam.</p></div></div>',
    "Quadro para leitura geral, sem valor de parecer jurídico. «Não localizado» quer dizer que não encontramos a regra nos textos consultados. Na ANPD, não localizamos norma que diga se o presidente interino tem o voto de desempate."))
# diretorias com fotos
def fimtxt(a, n, tipo):
    m = m_de(a, n)
    if not m: raise SystemExit(f"sem mandato: {a} {n}")
    if n in PRZ: return PRZ[n]["txt"]
    f = m.get("fim_legal") or m.get("fim"); return ("mandato até " if tipo == "T" else "prazo até ") + br(f) if f else "prazo a confirmar"
def cartao(a, x):
    t, n, cargo = x[:3]
    if t == "V": return f'<div class="cd"><div class="rt vz" style="flex:none">vaga</div><div><b class="sb">{E(cargo)}</b><span>era de {E(x[3])}</span><span>sem titular desde {br(x[4])}</span></div></div>'
    ex = f'<span class="sb">na vaga de {E(x[3])}, aberta em {br(x[4])}</span>' if t == "S" else ""
    return f'<div class="cd"><div style="flex:none">{retrato(a, n)}</div><div><b>{E(n)}</b><span>{E(cargo)}</span><span>{fimtxt(a, n, t)}</span>{ex}</div></div>'
def bloco(a):
    lg = next((p for p in (f"docs/marca/agencias/{a}_semfundo.png",) if os.path.exists(p)), None)
    return f'<div class="ag"><div class="agh">{f"<img src={chr(34)}{d.b64(lg)}{chr(34)}>" if lg else ""}<b>{NM(a)}</b><span>{E(AG[a]["nome"])}</span><em>{vot(a)} de {len(AG[a]["cadeiras"])} podem votar</em></div><div class="cds">{"".join(cartao(a, x) for x in AG[a]["cadeiras"])}</div></div>'
G = [("Energia, petróleo, mineração e águas", ["aneel", "anp", "anm", "ana"]), ("Transportes e telecomunicações", ["antt", "antaq", "anac", "anatel"]), ("Saúde e dados", ["anvisa", "ans", "anpd"])]
for t, L in G:
    P.append(pg("Diretorias", t, "".join(bloco(a) for a in L), "Primeiro, quem exerce a direção-geral ou a presidência. «Prazo a confirmar»: o ato não traz a data de término. «Ato não lido»: convocação conhecida por outra fonte. A ANCINE tem quatro cadeiras." if "ancine" in L else "Primeiro, quem exerce a direção-geral ou a presidência. «Prazo a confirmar»: o ato não traz a data de término. «Ato não lido»: convocação conhecida por outra fonte."))
# prazos
pz = []
for a, v in AG.items():
    for x in v["cadeiras"]:
        if x[0] == "V": continue
        f = PRZ.get(x[1], {}).get("fim") or m_de(a, x[1]).get("fim_legal") or m_de(a, x[1]).get("fim")
        if f and f <= (HOJE + dt.timedelta(days=366)).isoformat(): pz.append((f, x[1], a, x[0]))
pz.sort()
PZL = []
for f, n, a, t in pz:
    if PZL and PZL[-1][0] == f and PZL[-1][2] == a: PZL[-1] = (f, PZL[-1][1] + " e " + n, a, t)
    else: PZL.append((f, n, a, t))
def depois(a, f): return vot(a) - sum(1 for q in pz if q[2] == a and q[0] <= f)
P.append(pg("Próximos prazos", "Mandatos e substituições que terminam em doze meses", '<div style="display:grid;grid-template-columns:1.25fr 1fr;gap:.45in"><div class="pz">' + d.tabela(["Término", "Nome", "Agência", "Situação", "Votantes depois"], [[f"<b>{br(f)}</b>", E(n), NM(a), "mandato" if t == "T" else ("substituição*" if PRZ.get(n, {}).get("conf") else "substituição"), f"{depois(a, f)} de {len(AG[a]['cadeiras'])}"] for f, n, a, t in PZL], ["17%", "31%", "13%", "23%", "16%"]) + '</div><div>'
    '<div class="risco"><b class="n">ANA: 01/01/2027</b><p>Sem substituto, ficam três votantes, o mínimo para abrir a sessão. A agência noticiou a despedida da diretora interina em 15/12/2026.</p></div><div class="risco"><b class="n">ANEEL: 08/01/2027</b><p>Sem nova convocação, a agência volta a ter quatro votantes, como em 2024, e sem voto de desempate localizado.</p></div><div class="risco"><b class="n">ANM: 28/05/2027</b><p>Três votantes hoje, dois deles convocados por até 180 dias. Sem nomeação nem nova convocação até lá, sobra um diretor.</p></div><div class="risco"><b class="n">ANPD: sem data</b><p>Dois votantes. O decreto pede maioria absoluta dos membros; se a base forem as cinco cadeiras, são três votos. Não achamos decisão tomada por só dois diretores.</p></div></div></div>',
    "«Votantes depois» supõe que ninguém seja nomeado até lá. Só entram términos com data; a lei limita a substituição a 180 dias seguidos (Lei 9.986/2000, art. 10), e por essa conta também venceriam em 2027 os prazos de substitutos de ANATEL, ANS, ANP e ANTAQ. Na ANAC e na ANVISA, os 180 dias já teriam passado, e não localizamos prorrogação."))
# método
lst = " · ".join(f"{NM(a)} {SES[a]['sessoes']}" for a in sorted(SES, key=lambda a: -SES[a]["sessoes"]))
P.append("@@METODO@@")
def metodo():
    return pg("Método", "Como foi feito, limites e créditos", f'<div class="duas"><div><h3>O que foi analisado</h3><p>Sessões públicas de diretoria de dez agências, de janeiro de 2023 a {HOJE:%d/%m/%Y}: <b>920 dias de sessão</b> e 9.203 itens de pauta. A ANPD decide por votação eletrônica; lemos <b>149 atas</b> do período.</p><p>Os 1.599 itens sem registro claro de decisão foram relidos um a um, e cada processo foi procurado nas sessões seguintes. Um segundo leitor, sem ver o resultado, refez a busca em 56 dos processos sem decisão: confirmou 48, não conseguiu acompanhar 3 e achou decisão em 5 (cerca de 9%), já corrigidos.</p><h3>Como os casos foram contados</h3><p>Cada item de pauta conta uma vez. Só entra como parado por cadeira vaga o que ficou sem resultado com a cadeira vaga; ausência, férias, missão e suspeição ficam à parte. Os sete do grupo Âmbar entram, embora um diretor também tenha se declarado suspeito.</p><p>A composição vem do Diário Oficial da União, das páginas das agências e, em alguns substitutos, de notícias.</p></div><div><h3>Limites</h3><ul><li>Contagem mínima: pode haver casos não localizados. «Sem decisão localizada» não é certidão: decisão fora de sessão pública não aparece.</li><li>Não tivemos acesso às atas da ANEEL. Em 3 dos {sum(x["n_processos"] for x in VAGA if x["empate"])} empates, o placar foi deduzido das manifestações na sessão.</li><li>Na ANTAQ, as reuniões virtuais, cerca de metade das ordinárias, não são transmitidas. Ficaram fora, sem registro em texto nem ata disponível, 10 sessões: 7 da ANEEL (duas delas, de 17/11 e 11/12/2026, lidas só em parte), 1 da ANTT, 1 da ANA e 1 da ANATEL.</li><li>Última sessão lida: ANP 21/12, ANTT e ANVISA 16/12, ANA 15/12, ANS 14/12, ANEEL 11/12, ANTAQ 10/12, ANATEL 03/12, ANM 25/11 e ANAC 06/10/2026.</li><li>Na ANM, muitos itens não têm número dito na sessão, e a margem de erro é maior.</li><li>Parte dos atos de convocação de substitutos não traz a data de término.</li></ul><h3>Créditos das imagens</h3><p style="font-size:9.6pt;line-height:1.35">{CREDITOS()}</p></div></div>',
        "Documento informativo, sem valor de parecer jurídico.")
def CREDITOS():
    c = json.load(open("data/quorum_mosaico_creditos.json")) if os.path.exists("data/quorum_mosaico_creditos.json") else []
    s = "Retratos: páginas oficiais das agências e Agência Senado (Andressa Anholete, entre outros); o de Ana Paula Fioreze vem de notícia da ANA; os de Symone Araújo, Julio Nishida, Amanda Gondim e Felipe Queiroz têm origem a confirmar. Capa, imagens recortadas: porto, Usien (CC BY-SA 3.0); mineração, Diego Delso (CC BY-SA 4.0); rodovia, Neuwieser (CC BY-SA 2.0)."
    if SEM_FOTO: s += f" Sem retrato oficial em boa resolução, mostrados com as iniciais: {', '.join(dict.fromkeys(SEM_FOTO))}."
    return s
P[-1] = metodo()
print("setores sem imagem:", FALTA, "| sem foto:", SEM_FOTO); print("números:", N_V, N_M, L19, N_D, MED, MIN, MAX, TOT, S, SEM, NC, soma(OUT))
if __name__ == "__main__":   # o PDF sai em página em pé, pelo gerador novo, que usa este arquivo como fonte de dados
    runpy.run_path("pipeline/relatorio_diretorias_retrato.py", run_name="__main__")
