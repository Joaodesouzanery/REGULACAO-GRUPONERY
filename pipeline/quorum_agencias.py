#!/usr/bin/env python3
"""Quórum, vacâncias e empates nas agências: o que a base de votos mostra (somente leitura).

Uso: python3 pipeline/quorum_agencias.py [--desde 2023-01-01] [--md documentos/agencias/quorum_medido.md]

Por agência com regulacao.db (a ANPD decide por circuito eletrônico, base feita das atas; ARTESP não tem base de votos):
 - SESSÕES por nº de diretores PRESENTES (tabela presenca, que inclui substitutos). Vídeos da mesma sessão
   (ANEEL publica Parte 1, Parte 2 e a gravação integral) entram uma vez, com o maior nº de presentes;
 - CASOS de empate ou falta do 3º voto: lista curada data/quorum_casos.json, separada por causa (vaga × ausência × impedimento);
 - taxa de itens NÃO decididos na sessão (retirado, vista pedida, adiado, sobrestado, votação suspensa), critério estrito;
«Presente» e «votou» vêm da leitura da legenda automática: contagens, não verdade absoluta.
Auditoria: documentos/agencias/auditoria_quorum.md.
"""
import argparse, collections, datetime, glob, json, os, re, sqlite3, statistics
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RAIZ)
ap = argparse.ArgumentParser(); ap.add_argument("--desde", default="2023-01-01"); ap.add_argument("--md", default="documentos/agencias/quorum_medido.md"); a = ap.parse_args()

# estrito: tira «voto-vista» já consumado e «suspensão» de sanção; conta só o que deixou o item sem decisão na sessão
NAO_DEC = re.compile(r"retirad|pedid[oa] de vista|vista (pedida|concedida)|pediu vista|adiad|sobrestad|(vota[çc][ãa]o|julgamento|delibera[çc][ãa]o|decis[ãa]o|processo|item)\s+(foi\s+|ficou\s+)?(suspens|sobrest|adiad)", re.I)
CASOS = json.load(open("data/quorum_casos.json"))["casos"]


def bancos():
    yield "antt", "data/regulacao.db"
    for db in sorted(glob.glob("data/*/regulacao.db")):
        if "/anpd/" in db: continue  # decide por circuito eletrônico, sem sessão: não entra na contagem de sessões
        yield db.split("/")[1], db


def link(vid, s):
    return f"https://www.youtube.com/watch?v={vid}" + (f"&t={int(s)}s" if s is not None else "") if vid else ""


def chave_sessao(r):
    """Vídeos da mesma sessão: nº da reunião (sem «parte N») + tipo + ano; senão data+título."""
    n = re.sub(r"\(.*?\)|parte\s*\d+", "", r["numero"] or "", flags=re.I).strip()
    m = re.match(r"\s*(\d+)", n)
    # nº puro («18») ou «31ª ROD» é a mesma sessão de «18ª RPO 2025»: sem isto a ANEEL contava 27 sessões em dobro (22/12/2026)
    if m and (re.search(r"RPO|RPE|ROD|Ordin|Extra|Reuni", n, re.I) or re.fullmatch(r"\d+", n)):
        return (r["data"][:4], m.group(1), "E" if re.search(r"xtra|RPE", n) else "O")
    return (r["data"][:4], n or r["data"])


def medir(ag, db):
    c = sqlite3.connect(db); c.row_factory = sqlite3.Row
    reun = {r["id"]: r for r in c.execute("select id, data, numero, video_id from reunioes where data>=? and data glob '[0-9][0-9][0-9][0-9]-*'", (a.desde,))}
    pres = collections.Counter(); tem_pres = set()
    for r in c.execute("select reuniao_id, presente from presenca"):
        if r["reuniao_id"] in reun:
            tem_pres.add(r["reuniao_id"]); pres[r["reuniao_id"]] += 1 if r["presente"] else 0
    sess = {}
    for i in tem_pres:
        k = chave_sessao(reun[i]); sess[k] = max(sess.get(k, 0), pres[i])
    por_n_sess = collections.Counter(sess.values())
    itens = c.execute("select reuniao_id, resultado from itens").fetchall()
    itens = [r for r in itens if r["reuniao_id"] in reun]
    out = dict(ag=ag, videos=len(tem_pres), sessoes=len(sess), por_n_sess=dict(sorted(por_n_sess.items())), dec={4: [0, 0], 5: [0, 0]})
    for r in itens:
        n = pres.get(r["reuniao_id"])
        if n in (4, 5):
            out["dec"][n][0] += 1; out["dec"][n][1] += bool(NAO_DEC.search(re.sub(r"voto[- ]vista", "", r["resultado"] or "", flags=re.I)))
    return out


R = [medir(ag, db) for ag, db in bancos()]
pct = lambda x, y: f"{100 * x / y:.0f}%" if y else "—"
md = [f"# Quórum medido na base de votos (desde {a.desde})", "",
      f"Gerado por `python3 pipeline/quorum_agencias.py` em {datetime.date.today():%d/%m/%Y} e conferido pelas auditorias de 20 e 22/12/2026 (`documentos/agencias/auditoria_quorum.md`). Só reuniões analisadas e transmitidas; a ANPD fica fora desta tabela de sessões, porque decide por circuito eletrônico (176 circuitos de 2021 a 2026 lidos nas atas, todos sem voto contrário); ARTESP não tem base de votos. «Presentes» inclui substitutos (que votam, leitura da Lei 9.986 art. 10: não há regra expressa). Legenda automática: placar e nomes podem errar.", "",
      "## 1. Sessões por número de diretores presentes", "",
      "A unidade é a **sessão**: vídeos da mesma sessão (Parte 1, Parte 2 e gravação integral, comuns na ANEEL) entram uma vez, com o maior número de presentes. A ANS tem uma sessão com 6 presentes, contada em «5 ou mais».", "",
      "| Agência | vídeos | sessões | 5 ou mais | 4 | 3 | 2 ou menos | com número par (4 ou 2) |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
for r in R:
    n = r["por_n_sess"]; t = r["sessoes"]
    par = sum(v for k, v in n.items() if k and k % 2 == 0)
    md.append(f"| {r['ag'].upper()} | {r['videos']} | {t} | {sum(v for k, v in n.items() if k >= 5)} | {n.get(4, 0)} | {n.get(3, 0)} | {sum(v for k, v in n.items() if k <= 2)} | {par} ({pct(par, t)}) |")
dias = lambda c: (datetime.date.fromisoformat(c["decidido_em"]) - datetime.date.fromisoformat(c["data"])).days if c["decidido_em"] else None
br = lambda d: f"{d[8:]}/{d[5:7]}/{d[:4]}" if d else "não rastreada"
def bloco(titulo, texto, casos, nota=""):
    ds = sorted(dias(c) for c in casos if c["decidido_em"] for _ in range(c["n_processos"]))
    np = sum(c["n_processos"] for c in casos)
    out = ["", f"### {titulo}: {np} processo{'s' if np > 1 else ''}", "", texto]
    if ds and ds[-1] > 0: out += ["", f"Até a decisão: mediana de {statistics.median(ds):g} dias, de {ds[0]} a {ds[-1]} ({len(ds)} de {np} com decisão rastreada)."]
    out += ["", "| Agência | Travou em | Interessado | Assunto | Placar | Decidido em | Dias | Prova |", "|---|---|---|---|---|---|---:|---|"]
    for c in sorted(casos, key=lambda c: c["data"], reverse=True):
        q = c["interessado"] + (f" ({c['n_processos']} processos)" if c["n_processos"] > 1 else "")
        fim = f"[{br(c['decidido_em'])}]({link(c['video_decisao'], c['t_decisao'])}): {c['desfecho']}" if c["decidido_em"] else "não rastreada"
        out.append(f"| {c['ag'].upper()} | [{br(c['data'])}]({link(c['video'], c['t'])}) | {q} | {c['assunto']}{' (' + c['obs'] + ')' if c['obs'] else ''} | {c['placar']} | {fim} | {'' if dias(c) is None else dias(c)} | {c['selo']} |")
    return out
sel = lambda f: [c for c in CASOS if f(c["causa"])]
vaga = sel(lambda x: x == "cadeira vaga" or (x.startswith("impedimento") and "cadeira vaga" in x))
md += ["", "## 2. Processos sem decisão por empate ou falta do terceiro voto, por causa", "",
       "Lista curada em `data/quorum_casos.json` (releitura cega de 22/12/2026, um caso por processo; vídeos da mesma sessão contam uma vez). Só a primeira tabela responde «parou porque falta diretor»."]
md += bloco("Cadeira vaga (ANEEL, maio de 2024 a janeiro de 2025)", f"A quinta cadeira ficou sem ninguém depois da saída de Hélvio Guerra (maio de 2024) até a estreia da substituta Ludimila Lima (28/01/2025). {sum(c['n_processos'] for c in vaga if c['lista_19'])} destes processos são os que a própria ANEEL contou como «empatados por falta de quórum na diretoria» ([vídeo de 01/07/2025](https://www.youtube.com/watch?v=zwmZqcBj-Tc&t=1647s)); os outros são DEMEI/Eletrocar, Transmissora Acre, Amazonas Energia, Eletronorte e Eldorado. Nos sete da Âmbar houve também uma suspeição. A lista dos 19 foi publicada em 13/01/2025 pela [agência eixos](" + json.load(open("data/quorum_casos.json"))["fonte_lista_19"] + ").", vaga)
md += bloco("Duas cadeiras vagas (ANVISA, dezembro de 2024 a agosto de 2025)", "Não é empate: com três diretores, qualquer divergência impede os três votos exigidos. A presidência avisou em [05/02/2025](https://www.youtube.com/watch?v=gBV0W7-RBBQ&t=1689s) que, sem três votos coincidentes, a deliberação ficaria suspensa até a composição do colegiado.", sel(lambda x: x == "cadeira vaga (só três diretores)"))
md += bloco("Vaga somada à ausência de um diretor (só três presentes)", "Mesmo período; a mesa citou a ausência, mas com a cadeira ocupada haveria quatro votos.", sel(lambda x: x == "ausência + cadeira vaga"))
md += bloco("Ausência, impedimento, férias, missão ou vista", "A cadeira estava ocupada. Nem todos têm decisão rastreada.", sel(lambda x: x in ("ausência", "impedimento/suspeição") or x.startswith("voto pendente")))
md += bloco("Empates resolvidos na hora pelo voto de qualidade (ANM)", "Quatro votantes porque o diretor Caio Seabra foi afastado por decisão judicial; a agência disse em 15/10/2025 que isso não é vacância. Nenhum processo parou. Conferido nas atas oficiais da 79ª, 80ª, 86ª e 89ª reuniões.", sel(lambda x: x.startswith("diretor afastado")))
md += bloco("Citam empate, mas não travaram por falta de diretor", "Colegiado completo: na ANATEL o presidente deu o último voto; na ANP havia três posições diferentes.", sel(lambda x: x.startswith("colegiado completo")))
md += ["", "Sem nenhum caso encontrado desde 2023 nas sessões analisadas: ANTT, ANTAQ, ANAC e ANA (busca da palavra «empate» em todas as transcrições) e ANPD (atas dos circuitos deliberativos de 2021 a 2026)."]
md += ["", "## 3. Itens que não foram decididos na sessão: 4 presentes × 5 presentes", "",
       "Critério estrito: retirado de pauta, vista pedida ou concedida, adiado, sobrestado e votação suspensa. «Voto-vista» já consumado e suspensão de sanção ou efeito suspensivo **não** contam (o critério anterior contava e inflava, sobretudo na ANAC).", "",
       "| Agência | itens com 5 presentes | % não decididos | itens com 4 presentes | % não decididos |", "|---|---:|---:|---:|---:|"]
for r in R:
    d5, d4 = r["dec"][5], r["dec"][4]
    md.append(f"| {r['ag'].upper()} | {d5[0]} | {pct(d5[1], d5[0])} | {d4[0]} | {pct(d4[1], d4[0])} |")
md += ["", "Leitura: n pequeno (< 30 itens) não permite comparar; vista e retirada têm várias causas, não só a composição do colegiado.", "",
       ]
os.makedirs(os.path.dirname(a.md), exist_ok=True)
open(a.md, "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md[:60]))
