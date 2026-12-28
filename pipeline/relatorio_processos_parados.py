#!/usr/bin/env python3
"""«Processos parados por falta de diretor» (IRIS + Grupo Nery): janeiro de 2023 a 22/12/2026, 11 agências.
Pendentes hoje vêm de pipeline/pendentes.py consolidar (planilhas/itens_sem_decisao.json).
Reaproveita números e componentes de relatorio_quorum.py. Uso: python3 pipeline/relatorio_processos_parados.py
Saída: documentos/projetos/diretorias_incompletas/processos_parados.pdf e processos.csv"""
import os, csv, json, runpy
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
g = runpy.run_path("pipeline/relatorio_quorum.py")
d, E, pg, br, link, lc, dias, soma, AG, T, NM = (g[k] for k in ("d", "E", "pg", "br", "link", "lc", "dias", "soma", "AG", "T", "NM"))
VAGA, MAIS, ANV, CASOS, HOJE, SAIDA, vot, bloco, SES = (g[k] for k in ("VAGA", "MAIS", "ANV", "CASOS", "HOJE", "SAIDA", "vot", "bloco", "SES"))
d.formato("retrato")
_pg0 = pg
_EP = ('<style>.tec .tb p,.tec .tb li{font-size:11.6pt;line-height:1.55}.tec .lead{font-size:13pt;line-height:1.5;max-width:none;margin-bottom:.2in}.tec .mini td{font-size:9.4pt!important;padding:5px 6px!important;line-height:1.3!important}'
       '.tec .mini th{font-size:8pt!important}.tec table.tt{font-size:10.8pt}.tec .tt td{padding:8px 7px}.tec .duas>div{padding:.16in 0 .14in}.tec .duas h3,.tec .tb h3{font-size:14pt;font-weight:400;text-transform:none;letter-spacing:0;border:none;padding:0;margin:.1in 0 .1in;color:#0B1A20;background:none}</style>')
def pg(sec, tit, corpo, rod="", **k): return (sec, tit, corpo, rod)   # montadas no fim (algumas páginas se juntam na folha em pé)   # página em pé: mesmo conteúdo, corpo maior
AF = VAGA + MAIS + ANV
_emp, _amb, _resto = g["emp"], g["amb"], g["resto"]; _emp0 = _emp
AMB = sum(x["n_processos"] for x in VAGA if "Âmbar" in x["interessado"])
ELD = sum(x["n_processos"] for x in VAGA if "suspei" in x["causa"] and "Âmbar" not in x["interessado"])
AUS = sorted([x for x in CASOS if x["causa"] in ("ausência", "impedimento/suspeição")], key=lambda x: x["data"], reverse=True)
NA = soma(AUS); ANOS = ["2023", "2024", "2025", "2026"]
cel = lambda L, a, y: soma([x for x in L if x["ag"] == a and x["data"][:4] == y])                                  # prejudicados por falta de diretor
N = soma(AF); N_AN = soma(VAGA) + soma(MAIS)
sit = lambda s: soma([x for x in AF if x["situacao_22_12"] == s])
DEC, EXT, NL = sit("decidido"), sit("extinto"), sit("desfecho não localizado")
assert DEC + EXT + NL == N

import sqlite3, statistics, collections, re
from PIL import Image
AG = {a: v for a, v in AG.items() if a != "ancine"}; AGS = list(AG)                      # a ANCINE fica fora deste levantamento
PER = f"Janeiro de 2023 a {HOJE:%d/%m/%Y}"
IT = json.load(open(SAIDA + "/planilhas/itens_sem_decisao.json"))
PEN = [x for x in IT if x["situacao"] == "pendente"]
G = lambda x: x["ligacao_com_falta_de_diretor"][:1]
ANPD_V = [x for x in IT if x["situacao"] == "votacao_em_curso"]
NP = len(PEN); cg = lambda g, L=PEN: sum(1 for x in L if G(x) in g)
pa = lambda a: [x for x in PEN if x["agencia"] == a.upper()]
SIT = collections.Counter(x["situacao"] for x in IT)
NSES, NIT = 0, 0
for a in [a for a in AGS if a != "anpd"]:
    p_ = ("data/" if a == "antt" else f"data/{a}/") + "regulacao.db"
    if os.path.exists(p_):
        c_ = sqlite3.connect(p_); NSES += c_.execute("select count(distinct data) from reunioes where data>='2023-01-01' and data<=?", (HOJE.isoformat(),)).fetchone()[0]; NIT += c_.execute("select count(*) from itens i join reunioes r on r.id=i.reuniao_id where r.data>='2023-01-01' and r.data<=?", (HOJE.isoformat(),)).fetchone()[0]
NLIDOS = len(json.load(open("data/pendentes_leitura/todos.json")))
NATAS = len([f for f in os.listdir("data/anpd/analise") if f[7:11] >= "2023"]) if os.path.isdir("data/anpd/analise") else 0

capa3 = g["capa3"]
CRED = "Imagens da capa, recortadas: porto, Usien (CC BY-SA 3.0); mineração, Diego Delso (CC BY-SA 4.0); rodovia, Neuwieser (CC BY-SA 2.0)."
a_ = lambda u, t: f'<a href="{u}">{t}</a>' if u else t
mil = lambda n: f"{n:,}".replace(",", ".")
limpa = lambda s: re.sub(r"\s*\([^)]*(incert|provável|legenda|grafia)[^)]*\)", "", s or "").replace("Consumidores Augusto dos Santos Neto e outros", "Consumidores de Apiacás-MT").replace("não informado na sessão", "não dito na sessão").replace("não identificado", "não dito na sessão").replace("não informado", "não dito na sessão")
cur = lambda s, n: E(s if len(s) <= int(n * 1.3) else s[:int(n * 1.3) - 1].rsplit(" ", 1)[0] + "…")
ULT = {}
for a in AG:
    p = ("data/" if a == "antt" else f"data/{a}/") + "regulacao.db"
    if a in SES and os.path.exists(p): ULT[a] = sqlite3.connect(p).execute("select max(data) from reunioes where data<=?", (HOJE.isoformat(),)).fetchone()[0]
ult = lambda a: br(ULT[a]) if a in ULT else ("atas de votações" if a == "anpd" else "não lida")
pre = {a: soma([x for x in AF if x["ag"] == a]) for a in AG}
P = []
P.append(d.capa(capa3("docs/marca/setores/capa_processos_parados.jpg"), "50% 50%", "Agências reguladoras federais", "Processos parados por falta de diretor", "O que segue sem decisão e o que já parou por falta de voto",
    PER, [(cg("1"), "processos sem decisão em que a sessão registrou, em algum momento, a falta do terceiro voto; 2 deles estão hoje sob pedido de vista, e nenhum ocorreu com diretoria de quatro"), (cg("2"), "à espera de diretor ausente no dia, sem retorno localizado"), (NP, "processos sem decisão localizada em 10 agências, no total (número aproximado); a ANPD não tem pendência"), (N, f"processos que pararam com uma cadeira vaga no período (em 15, a vaga foi o fator decisivo); outros {NA}, por ausência ou impedimento")]))
P.append(pg("Resposta direta", "O que está parado, de janeiro de 2023 até a última sessão lida",
    '<p style="background:#eef4f7;padding:8px 12px;margin:0 0 8px;font-size:10pt"><b>Duas datas.</b> Diretorias: 22/12/2026. Processos: ANP 21/12, ANTT e ANVISA 16/12, ANA 15/12, ANS 14/12, ANEEL 11/12, ANTAQ 10/12, ANATEL 03/12, ANM 25/11 e ANAC 06/10/2026.</p>'
    f'<p class="lead">Até a última sessão lida de cada agência, em <b>{cg("1")} processos</b> que seguem sem decisão a própria sessão registrou que faltava o terceiro voto; em 2 deles há hoje pedido de vista, e nenhum decorre de empate com quatro diretores. Em outros <b>{cg("2")}</b>, faltava um diretor naquele dia e não localizamos a volta do processo. Eles saem de um universo de {NP} processos sem decisão localizada no período; em outros <b>{cg("3")}</b>, o relator ou quem pediu vista já deixou o cargo.</p>'
    f'<div class="duas"><div><p><b>Empate em 2 a 2 que deixou o processo sem decisão:</b> {_emp0} processos, todos na ANEEL em 2024. Na ANM, cinco empates (6 processos) foram desfeitos na hora pelo voto de desempate. Dos {_emp0}, só o das tarifas de transmissão (Casa dos Ventos) segue sem decisão final localizada. Nenhuma agência lida tinha empate pendente declarado (a ANCINE, com quatro, não foi lida).</p><h3>Parados hoje</h3><ul><li><b>{cg("1")}</b> com empate ou falta do terceiro voto declarados na sessão, todos na ANEEL.</li><li><b>{cg("2")}</b> adiados porque um diretor faltou no dia (ANTAQ, ANEEL e ANS), sem retorno localizado.</li><li><b>{cg("3")}</b> com relator ou pedido de vista de quem não está mais na diretoria. É uma coincidência medida, não um motivo declarado.</li><li><b>{cg("4")}</b> sem nenhum desses sinais, em agência com cadeira vaga hoje (ANM e ANA).</li><li><b>{cg("5")}</b> sem ligação com falta de diretor: vista de diretor em exercício, diligência ou retirada pelo relator.</li></ul></div>'
    f'<div><h3>O que já parou por falta de voto</h3><p><b>{N} processos</b> ficaram sem decisão com uma cadeira vaga (em 15, a vaga foi o fator decisivo): {N_AN} na ANEEL, todos entre julho e dezembro de 2024, com quatro diretores, e {soma(ANV)} na ANVISA. Desses, {DEC} voltaram com decisão (na ANVISA, como abertura do processo de revisão da norma), {EXT} acabaram extintos sem o desempate e em {NL} não localizamos o desfecho.</p><p>Outros <b>{NA}</b> esperaram por diretor ausente ou impedido, com a cadeira ocupada.</p>'
    '</div></div>',
    "«Sem decisão localizada»: o processo não voltou com decisão nas sessões e atas lidas até a data; decisão fora de sessão pública não aparece. Outros 176 saíram de sessão sem decisão e não puderam ser acompanhados (sem número ou nome): ficam fora do total. Na conferência por amostra, cerca de 9% desses processos tinham decisão: trate o total como aproximado. À parte: quatro votações eletrônicas da ANPD sem ata publicada."))
ordem = sorted([a for a in AGS if a != "anpd"], key=lambda a: (-len(pa(a)), a))
def lin_ag(a):
    L = pa(a); dd = [x["dias_sem_decisao"] for x in L]
    return [f"<b>{NM(a)}</b>", f"<b>{len(L)}</b>", *[str(cg(g, L)) if cg(g, L) else "0" for g in "12345"], f'{round(statistics.median(dd))}' if dd else "—", br(min(x["parou_em"] for x in L)) if L else "—", f'{vot(a)} de {len(AG[a]["cadeiras"])}']
P.append(pg("Hoje", "Processos sem decisão localizada até a última sessão lida, em 10 agências",
    d.tabela(["Agência", "Sem decisão", "Faltou voto (dito)", "Diretor ausente", "Relator ou vista de quem saiu", "Só cadeira vaga hoje", "Sem ligação", "Dias (mediana)", "Mais antigo", "Votam hoje"], [lin_ag(a) for a in ordem] + [["<b>Total</b>", f"<b>{NP}</b>", *[f"<b>{cg(g)}</b>" for g in "12345"], f'<b>{round(statistics.median([x["dias_sem_decisao"] for x in PEN]))}</b>', "", ""]], ["10%", "9%", "10%", "9%", "13%", "10%", "9%", "9%", "11%", "10%"]),
    f"Período: sessões de janeiro de 2023 a {HOJE:%d/%m/%Y}. As cinco colunas do meio somam o total, mas não têm o mesmo peso: as duas primeiras vêm do que foi dito na sessão; as duas seguintes são inferência nossa. «Dias»: mediana entre os processos sem decisão de cada agência. ANPD: quatro votações eletrônicas abertas ou sem ata, fora da conta. Última sessão lida de cada agência: página «Quantos votam»."))
TA = [[f"<b>{NM(a)}</b>"] + [(lambda L: f'{len(L)} ({cg("123", L)})' if L else "0")([x for x in pa(a) if x["ano"] == y]) for y in ANOS] + [f'<b>{len(pa(a))} ({cg("123", pa(a))})</b>'] for a in ordem]
TA.append(["<b>Total</b>"] + [(lambda L: f'<b>{len(L)} ({cg("123", L)})</b>')([x for x in PEN if x["ano"] == y]) for y in ANOS] + [f'<b>{NP} ({cg("123")})</b>'])
P.append(pg("Por agência e ano", "Sem decisão, pelo ano em que o processo parou", d.tabela(["Agência", *ANOS, "Total"], TA, ["20%"] + ["16%"] * 5),
    "Entre parênteses: quantos têm ligação com falta de diretor (dita na sessão, ausência, ou relator e vista de quem saiu). O ano é o da primeira sessão em que o processo ficou sem decisão."))
dit = sorted([x for x in PEN if G(x) in "12"], key=lambda x: x["parou_em"], reverse=True)
P.append(pg("Dito na sessão", f"Os {len(dit)} processos parados em que a sessão registrou a falta de voto ou de diretor",
    f'<div class="mini">{d.tabela(["Parou em", "Agência, processo e interessado", "Assunto", "O que foi dito", "Dias"], [[a_(x["link"], br(x["parou_em"])) + (f'<br><span style="color:#6B7780">dito em {br(x["dito_em"])}</span>' if x.get("dito_em") and x["dito_em"] != x["parou_em"] else ""), "<b>" + x["agencia"] + "</b> · " + cur((x["processo"].split(" (")[0] + " · " if x["processo"] and x["processo"][0].isdigit() and "?" not in x["processo"] else "") + limpa(x["interessado"]), 110), cur(x["assunto"], 150), ("«" + cur(x["frase"], 108) + "» " + a_(x["link"], "trecho →")) if x["frase"] else ("faltou o terceiro voto" if G(x) == "1" else "diretor ausente"), str(x["dias_sem_decisao"])] for x in dit], ["10%", "25%", "29%", "30%", "6%"])}</div>',
    f"Mais recentes primeiro; a data e «trecho →» levam ao trecho da sessão. Três dos quatro da ANEEL têm a falta de voto declarada; o da Cepesa e os de ANTAQ e ANS foram adiados pela ausência de um diretor no dia. Na Energisa Mato Grosso, o voto de um ex-diretor continua valendo e a substituta não vota. Nomes e números ditos em sessão podem ter erro de registro. «Dias»: da primeira sessão sem decisão até a data de corte. Energisa Mato Grosso e o processo da ANS também estão no histórico. Na ANTAQ, cerca de metade das reuniões não é transmitida: a decisão dos dois processos pode ter saído numa delas. Casa dos Ventos hoje está sob vista de diretor que saiu e conta entre os {cg("3")} Siglas: RPO, reunião pública ordinária; MMGD, geração própria de pequeno porte; CUST, contrato de uso da transmissão; STD e SMA, superintendências da ANEEL; «blocão», itens votados em bloco."))
sai = collections.Counter()
for x in PEN:
    if G(x) == "3": sai[(x["agencia"], x["vista_de"] if x["vista_hoje"] == "saiu" else x["relator"], "vista" if x["vista_hoje"] == "saiu" else "relatoria")] += 1
top3 = sorted([x for x in PEN if G(x) == "3"], key=lambda x: x["parou_em"])[:3]
P.append(pg("Inferência", f"Relator ou autor do pedido de vista já saiu: os 10 maiores grupos entre {cg('3')} processos",
    '<div class="duas"><div>' + d.tabela(["Agência", "Quem saiu", "Papel", "Processos"], [[k[0], E(k[1]), k[2], str(n)] for k, n in sai.most_common(10)], ["18%", "44%", "20%", "18%"]) + '</div>'
    f'<div><h3>Como ler</h3><p>O processo parou por vista, retirada ou diligência, e quem o conduzia não está mais na diretoria. A sessão não disse que a saída é o motivo: é uma coincidência que medimos, e o processo pode ter sido redistribuído. Em 24 deles, quem conduzia o processo saiu há menos de dois meses; em 19 (ANM e ANTAQ), saiu em dezembro, depois da última sessão lida da agência: a ligação aí é a mais fraca.</p><p>Cada processo conta uma vez: quando há pedido de vista, por quem pediu a vista; senão, pelo relator.</p><h3>Os mais antigos entre eles</h3><div class="mini">{d.tabela(["Parou em", "Agência", "Interessado", "Dias"], [[a_(x["link"], br(x["parou_em"])), x["agencia"], cur(("processo interno da " + x["agencia"] + ": " + x["assunto"]) if re.match(r"^[A-Z]{2,6} \(Superintend", x["interessado"] or "") else (limpa(x["interessado"]) or x["assunto"]), 75), str(x["dias_sem_decisao"])] for x in top3], ["20%", "16%", "52%", "12%"])}</div></div></div>',
    "A primeira tabela mostra os 10 maiores grupos; a lista completa está na planilha de pendentes."))
TAB = []
for a in sorted(AGS, key=lambda a: (-soma([x for x in AF + AUS if x["ag"] == a]), a)):
    if not soma([x for x in AF + AUS if x["ag"] == a]): continue
    TAB.append([f"<b>{NM(a)}</b>"] + [f'{cel(AF, a, y)} + {cel(AUS, a, y)}' if cel(AF, a, y) + cel(AUS, a, y) else "0" for y in ANOS] + [f'<b>{soma([x for x in AF if x["ag"] == a])} + {soma([x for x in AUS if x["ag"] == a])}</b>'])
TAB.append(["<b>Total</b>"] + [f'<b>{soma([x for x in AF if x["data"][:4] == y])} + {soma([x for x in AUS if x["data"][:4] == y])}</b>' for y in ANOS] + [f"<b>{N} + {NA}</b>"])
cab, larg = g["cab"], g["larg"]
_V = [lc(x) for x in sorted(VAGA, key=lambda x: x["data"], reverse=True)]
_M = (len(_V) + 1) // 2
P.append(pg("Vaga e empate", "Quando um diretor a mais mudaria o resultado", '<p class="lead">Não basta a agência ter quatro diretores para o processo parar. A pergunta é: com a cadeira ocupada, a votação teria terminado de outro jeito?</p>'
    + d.tabela(["Situação", "Processos", "Votavam", "Exigido", "Preencher a cadeira vaga resolveria?", "Outros fatores"], [[a, f"<b>{b}</b>", c, e, f_, h] for a, b, c, e, f_, h in g["CF"]], ["30%", "9%", "10%", "15%", "14%", "22%"])
    + f'<p><b>Sim</b>, em {_emp} processos da ANEEL: quatro votaram, dois de cada lado, e a regra pede três votos; em vários deles, a própria sessão disse que esperava o quinto diretor. <b>Em parte</b>, em {_amb + _resto + soma(MAIS) + soma(ANV)}: a vaga se somou a suspeição, ausência ou divergência real, e um diretor a mais aumentaria a chance de decisão sem garanti-la. <b>Não</b>, nos demais: o empate foi desfeito na hora ou a cadeira estava ocupada.</p>',
    "«Exigido»: votos necessários para decidir, pela norma de cada agência. A cadeira vaga quase nunca é o único fator: vista, retirada pelo relator, diligência e suspeição aparecem junto. Classificação nossa, a partir dos placares e do que foi dito em sessão; não é parecer jurídico."))
P.append(pg("ANEEL", f"Os {soma(VAGA)} processos, em {len(VAGA)} votações, que pararam com a cadeira vaga (1 de 2)", f'<div class="mini">{d.tabela(cab, _V[:_M], larg)}</div>', "Mais recentes primeiro. Continua na página seguinte."))
P.append(pg("ANEEL", f"Os {soma(VAGA)} processos, em {len(VAGA)} votações, que pararam com a cadeira vaga (2 de 2)", f'<div class="mini">{d.tabela(cab, _V[_M:], larg)}</div>',
    f"As datas levam ao trecho da sessão. * Placar deduzido. No placar, primeiro os votos com o relator. «Dias»: da votação travada à decisão. No grupo Âmbar ({AMB}), houve também uma suspeição, que não indica irregularidade. CP: consulta pública."))
outros = sorted(MAIS + ANV, key=lambda x: x["data"], reverse=True)
P.append(pg("Histórico", f"Processos que pararam por falta de voto, de 2023 a {HOJE:%d/%m/%Y}", d.tabela(["Agência", *ANOS, "Total"], TAB, ["20%"] + ["16%"] * 5)
    + f'<h3>Os {soma(MAIS + ANV)} que pararam com cadeira vaga fora da lista dos 23</h3><div class="mini">{d.tabela(["Travou em", "Agência", "Interessado", "Assunto", "Decidido em", "Dias"], [[lc(x)[0], NM(x["ag"]), lc(x)[1], lc(x)[2], (("revisão aberta em " if x["ag"] == "anvisa" else "") + br(x["decidido_em"])) if x["decidido_em"] else "sem data localizada", dias(x) if x["decidido_em"] else "—"] for x in outros], ["10%", "8%", "25%", "39%", "12%", "6%"])}</div>'
    '<p>Na ANEEL, o Decreto 2.335/1997 exige três votos favoráveis; com quatro diretores, o empate deixa o processo sem resultado. Na ANVISA, sem três votos iguais a matéria ficou suspensa até completar a diretoria. Na ANM houve cinco empates em 2025 e 2026, resolvidos na hora pelo voto de desempate; não contam.</p>',
    "Na tabela de cima, primeiro número: cadeira vaga; segundo (depois do +): ausência ou impedimento. Conta só a votação que ficou sem resultado; a retirada porque o relator faltou está na página «Dito na sessão». Petrobras: decidido pelo Despacho 1.798/2025. Dos processos ainda parados da página «Dito na sessão», só Energisa Mato Grosso e o da ANS estão nesta conta; os demais pararam por pedido de vista ou retirada, com registro da falta de voto ou de diretor."))
P.append(pg("Ausência e impedimento", f"Os {NA} processos que esperaram por um diretor ausente ou impedido", f'<div class="mini">{d.tabela(["Travou em", "Agência", "Interessado", "Assunto", "Decidido em", "Dias"], [[lc(x)[0], NM(x["ag"]), lc(x)[1], lc(x)[2], br(x["decidido_em"]) if x["decidido_em"] else "não localizado", dias(x) if x["decidido_em"] else "—"] for x in AUS], ["10%", "8%", "24%", "40%", "12%", "6%"])}</div>',
    "Aqui a cadeira estava ocupada: faltaram votos por férias, missão, ausência ou suspeição, que não indica irregularidade."))
def linha(a):
    return [f"<b>{NM(a)}</b>", f'{vot(a)} de {len(AG[a]["cadeiras"])}', E(AG[a]["desempate"]) + {"anm": " (cargo vago; responde o substituto)", "anpd": " (interino)", "ana": " (interina)"}.get(a, ""), str(len(pa(a))), str(cg("123", pa(a))), str(pre[a]), ult(a)]
P.append(pg("Agências", f"Quantos votam em {HOJE:%d/%m/%Y}", d.tabela(["Agência", "Votam hoje", "Quem desempata", "Sem decisão hoje", "Ligados a falta de diretor", "Pararam com cadeira vaga", "Última sessão lida"], [linha(a) for a in sorted(AGS, key=lambda a: (vot(a), a))], ["10%", "10%", "26%", "12%", "14%", "14%", "14%"]),
    "«Votam hoje» inclui substitutos e interinos. ANPD: decide por votação eletrônica; atas lidas até 17/12/2026, e quatro votações abertas ou sem ata ficam fora da coluna. A ANEEL tem cinco votantes, uma delas substituta até 08/01/2027. ANVISA: na sessão de 16/12/2026 votaram quatro; Daniel Meirelles não participou dessa sessão, e a agência segue com cinco cadeiras ocupadas. A ANCINE (4 de 4 votam) fica fora: sessões não lidas. Dias sem decisão contados até 22/12/2026."))
P.append(pg("Método", "Como foi feito e o que fica de fora", f'<div class="duas"><div><h3>O que foi lido</h3><p><b>{NSES} dias de sessão pública</b> de diretoria de dez agências, com {mil(NIT)} itens de pauta, e <b>{NATAS} atas</b> de votação da ANPD, de janeiro de 2023 a {HOJE:%d/%m/%Y}.</p>'
    + f'<p>Os <b>{mil(NLIDOS)} itens</b> sem registro claro de decisão foram relidos um a um e cada processo foi procurado nas sessões seguintes. Resultado, em {mil(len(IT) - len(ANPD_V))} processos distintos: {SIT["decidido_depois"]} decididos depois, {SIT["decidido_na_sessao"]} decididos na própria sessão ou informes, {SIT["extinto"]} extintos, {NP} sem decisão localizada e {SIT["incerto"]} sem identificação suficiente para acompanhar.</p>'
    + '<p>Um segundo leitor, sem ver o resultado, refez a busca em 56 dos processos sem decisão: confirmou 48, não conseguiu acompanhar 3 e achou decisão em 5 (cerca de 9%), já corrigidos. A margem é maior na ANM, onde 3 dos 7 conferidos já tinham decisão, porque muitos itens não têm número dito na sessão. Os casos de falta de diretor também foram relidos.</p></div>'
    '<div><h3>Limites</h3><ul><li>«Sem decisão localizada» não é certidão: decisão fora de sessão pública, por ato ou despacho, não aparece.</li><li>Números de processo ditos em sessão podem ter erro de registro; parte dos processos foi seguida pelo nome do interessado.</li><li>A ligação com relator ou vista de quem saiu é inferência.</li><li>Na ANTAQ, as reuniões virtuais, cerca de metade das ordinárias, não são transmitidas; decisão tomada nelas não aparece.</li><li>Não entraram: ANS (extraordinária de 21/12), ANAC (14/12) e a primeira parte da reunião 1197 da ANP (18/12), ainda sem registro disponível. Também não foram lidas as reuniões 962 e 963 da ANA, a 646 da ANS e a 19ª e a 21ª reuniões públicas da ANVISA de 2026.</li><li>O valor econômico dos processos não foi medido. Linhas repetidas do mesmo processo foram unificadas; lotes de recursos iguais apregoados em bloco (ANATEL) contam uma vez.</li><li>A ANCINE não entra: as sessões dela não foram lidas.</li><li>Extinção dos processos da Amazonas Energia e da Eletronorte: informação de imprensa.</li></ul>'
    f'<p style="font-size:9.4pt;line-height:1.35">Fora da leitura, sem registro em texto nem ata disponível: 10 sessões: 7 da ANEEL (duas delas, de 17/11 e 11/12/2026, lidas só em parte), 1 da ANTT, 1 da ANA e 1 da ANATEL.</p></div></div>', "Documento informativo, sem valor de parecer jurídico."))
print("pendentes", NP, {g_: cg(g_) for g_ in "12345"}, "travados", N, "aneel", N_AN, "decididos", DEC, "extintos", EXT, "n.l.", NL, "ausencia", NA)
JUNTA = {2: 3}     # página → página que entra logo abaixo dela
some = set(JUNTA.values()); PP = []
for i, x in enumerate(P):
    if i in some: continue
    if isinstance(x, tuple):
        sec, tit, corpo, rod = x
        if i in JUNTA:
            s2, t2, c2, r2 = P[JUNTA[i]]
            corpo += (f'<h3 style="margin-top:.14in">{E(t2)}</h3>' if i != 7 else '<div style="height:.12in"></div>') + c2; rod = (rod.split(" ANPD:")[0] + " " + r2).replace("Mais recentes primeiro. Continua na página seguinte. ", "Mais recentes primeiro. ")
            if i == 7: tit = tit.replace(" (1 de 2)", "")
        x = _pg0(sec, tit, _EP + ('<style>.tec table.tt{font-size:9pt!important}.tec .tt td{padding:2.6px 6px!important;line-height:1.2!important}.tec .tt th{padding:3px 6px!important;font-size:7.4pt!important}.tec .th{margin:.12in 0 .1in}</style>' if i in JUNTA else '') + corpo, rod)
    PP.append(x)
P = PP
print(d.documento(P, "Processos parados por falta de diretor", SAIDA + "/processos_parados"))
os.makedirs(SAIDA + "/planilhas", exist_ok=True)
with open(SAIDA + "/planilhas/parados_por_falta_de_voto.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["agencia", "travou_em", "interessado", "processo", "assunto", "placar", "causa", "n_processos", "conta_por_cadeira_vaga", "conta_por_ausencia_ou_impedimento", "situacao_em_22_12", "decidido_em", "dias", "link_sessao", "link_decisao"])
    for x in sorted(CASOS, key=lambda x: x["data"], reverse=True):
        w.writerow([NM(x["ag"]), x["data"], x["interessado"], x.get("processo") or "", x["assunto"], x["placar"], x["causa"], x["n_processos"], "sim" if x in AF else "não", "sim" if x in AUS else "não", x["situacao_22_12"], x.get("decidido_em") or "", dias(x) if x.get("decidido_em") else "",
                    link(x["video"], x["t"]) if x.get("video") else "", link(x["video_decisao"], x["t_decisao"]) if x.get("video_decisao") else ""])
