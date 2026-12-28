#!/usr/bin/env python3
"""«Diretorias incompletas» em página em pé (piloto do formato novo): coluna estreita à esquerda (rótulo, ilustração do setor, número-chave) e conteúdo à direita.
Os números vêm todos de pipeline/relatorio_quorum.py (executado aqui como fonte de dados) e de planilhas/itens_sem_decisao.json.
Uso: python3 pipeline/relatorio_diretorias_retrato.py   Saída: documentos/projetos/diretorias_incompletas/diretorias_incompletas.pdf"""
import os, sys, io, re, base64, runpy, datetime as dt
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, R + "/pipeline")
g = runpy.run_path("pipeline/relatorio_quorum.py")
for k in ("d E br link lc dias soma AG T S NM VAGA MAIS ANV ANM CASOS HOJE SAIDA vot PEN gp pen_ag N_V N_M N_D MED MIN MAX MED_SA N_SA L19 NA_AUS N_VAGA SEM NC PER MOS REG G PZL PRZ depois "
          "retrato fimtxt m_de bol LT DEC cab larg").split(): globals()[k] = g[k]
from PIL import Image
d.formato("retrato")
L, K = d.lateral, d.kpi


def ilu(a):  # ilustração do setor, pequena (reduzida para não pesar)
    p = f"docs/marca/ilustracoes/{a}_claro.png"
    if not os.path.exists(p): return ""
    im = Image.open(p); im.thumbnail((640, 640), Image.LANCZOS); b = io.BytesIO(); im.save(b, "PNG", optimize=True)
    return f'<img class="ilu" src="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}">'


_LG = {}
def lg(a, cls="lgt"):  # logo da agência, pequena, ao lado do nome
    if a not in _LG:
        p = next((q for q in (f"docs/marca/agencias/{a}_semfundo.png", f"docs/marca/agencias/{a}.png") if os.path.exists(q)), None)
        if p:
            im = Image.open(p).convert("RGBA"); im = im.crop(im.getbbox()); im.thumbnail((260, 120), Image.LANCZOS); b = io.BytesIO(); im.save(b, "PNG", optimize=True)
            _LG[a] = "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
        else: _LG[a] = ""
    return f'<img class="{cls}" src="{_LG[a]}">' if _LG[a] else ""


CSS = g["CSS"] + f"""<style>.lead{{font-size:12.6pt;line-height:1.45;margin:0 0 .18in;max-width:none}}.mini td{{font-size:8.2pt!important;padding:2.4px 5px!important;line-height:1.22!important}}.mini th{{font-size:7.4pt!important}}
.cds{{grid-template-columns:repeat(3,1fr);gap:.12in .1in;padding:0}}.rt{{width:.62in;height:.62in}}.rt.ini{{font-size:14pt}}.rt.vz{{font-size:8pt}}.cd b{{font-size:10.4pt}}.cd span{{font-size:8.7pt;line-height:1.3}}.cd{{gap:.08in}}.cds{{gap:.2in .12in!important}}
.ap .lat{{padding:.1in 0 .1in}}.lat.dir{{padding:.1in 0 .1in}}.dl{{display:grid;grid-template-columns:.5in 1.75in 1fr;gap:.12in;align-items:center;padding:.028in 0;border-bottom:1px solid {d.FIO}}}.dl:last-child{{border-bottom:none}}.dl b{{display:block;font-size:10.6pt;font-weight:600;line-height:1.2}}.dl span{{display:block;font-size:9pt;color:{d.CINZA};line-height:1.3}}.dl .sb{{color:#A9650B}}.dl .rt{{width:.43in;height:.43in}}.dl .rt.vz{{font-size:7pt}}.dl .rt.ini{{font-size:11pt}}.lat .vt{{font-size:9.4pt;color:{d.AZUL};font-weight:600;margin-top:.04in}}.lt .p{{font-size:8.4pt;width:1.6in}}.lt .p.u{{transform:translateX(-100%);text-align:right;width:1in}}.lt .p.d{{width:.9in}}.lt .p.u i{{margin-left:auto;margin-right:0}}.lt{{margin-bottom:.2in}}
.lgb .br{{grid-template-columns:1.55in 1fr .32in .72in!important;margin:3px 0!important;font-size:9.2pt!important}}.risco{{border:none;padding:0}}.nw{{white-space:nowrap}}.sim{{color:#A9650B;font-weight:600}}</style>"""
def pg(sec, tit, corpo, rod="", gr=False):
    if gr: corpo = f'<div class="{gr if isinstance(gr, str) else "gr"}">{corpo}</div>'
    return d.tecnica(sec, tit, CSS + corpo.replace("vídeo no minuto →", "trecho da sessão →"), "Agências reguladoras", rod)
tab = d.tabela
CX180 = ('<div class="cx"><b>Como ler o prazo dos substitutos.</b> A lei limita a substituição a 180 dias seguidos (Lei 9.986/2000, art. 10). O prazo conta do dia em que o substituto é <b>convocado</b>, '
         'não do dia em que a cadeira ficou vaga. Por isso uma cadeira vaga há mais de um ano pode ter um substituto ainda dentro do prazo. Nos cartões, «aberta em» é a data da vaga e «convocado em» é o início da contagem; '
         'onde não achamos o ato de convocação, o prazo aparece como «a confirmar».</div>')
CX180C = '<div class="cx"><b>Prazo dos substitutos.</b> O mesmo substituto não pode ficar mais de 180 dias seguidos; depois, convoca-se o próximo da lista (Lei 9.986/2000, art. 10). O prazo conta da <b>convocação</b>, não do dia em que a cadeira ficou vaga.</div>'
P = []
P.append(d.capa(MOS, "50% 50%", "Agências reguladoras federais", "Diretorias incompletas", "Processos parados por falta de diretor e quem vota hoje", PER,
    [(f"{SEM} de {NC}", f"cadeiras sem titular em 12 agências, em {HOJE:%d/%m/%Y}: {S['S']} com substituto convocado, que vota, e {S['V']} sem ninguém votando (ANPD, ANM e ANA)"), (gp("1"), f"processos sem decisão em que a sessão registrou a falta do terceiro voto (2 hoje sob pedido de vista; nenhum com diretoria de quatro); em outros {gp('2')}, faltava um diretor no dia"),
     (N_VAGA, "processos que pararam com uma cadeira vaga no período; em 15 deles, a vaga foi o fator decisivo"), (f"{MED} dias", f"espera mediana na ANEEL, em {N_D} processos com decisão localizada")]))

# ---- resumo ----
P.append(pg("Resumo", "Falta de diretor já parou processos, e pode voltar a parar",
    f'<p class="lead">O caso claro é o da <b>ANEEL em 2024</b>: com uma cadeira vaga, a votação terminava em 2 a 2 e ninguém tinha o voto de desempate. Hoje, <b>{SEM} das {NC} cadeiras</b> de 12 agências não têm titular: em <b>{S["S"]}</b> há substituto convocado, que vota; só <b>{S["V"]}</b> estão sem ninguém votando (ANPD, ANM e ANA).</p>'
    + '<p style="background:#eef4f7;padding:8px 12px;margin:0 0 6px;font-size:10pt"><b>Duas datas.</b> A composição das diretorias é a de 22/12/2026. Os processos valem até a última sessão lida de cada agência, que vai de 06/10/2026 (ANAC) a 21/12/2026 (ANP); a lista está no Método.</p>'
    + L("O que os dados mostram", f'<ul><li><b>Empate em 2 a 2 que deixou o processo sem decisão:</b> {g["emp"]} processos, todos na ANEEL em 2024; só um (Casa dos Ventos) segue sem decisão final. Na ANM, cinco empates foram desfeitos pelo voto de desempate.</li><li>Na ANEEL, <b>{N_V} processos</b> ficaram sem decisão com a cadeira vaga; em 8 (7 do grupo Âmbar e Eldorado), houve também uma suspeição. Em outros <b>{N_M}</b>, somou-se a ausência de um diretor.</li>'
        f'<li>Localizamos a decisão de {N_D} dos {N_V}. A espera foi de {MIN} a {MAX} dias, com mediana de {MED}; sem os 7 do grupo Âmbar, de {MED_SA}.</li>'
        f'<li>A própria agência contou {L19} processos empatados por falta de quórum. Todos estão aqui; a nossa conta tem quatro a mais.</li>'
        '</ul>', ilu("aneel") + K(N_VAGA, "processos parados com uma cadeira vaga no período"))
    + L("Até a última sessão lida", f'<p>Entre os processos que saíram de uma sessão sem decisão desde 2023, <b>{len(PEN)}</b> não voltaram com decisão. Em <b>{gp("12")}</b>, a própria sessão registrou falta de voto ou de diretor. Em <b>{gp("3")}</b>, o relator ou quem pediu vista já deixou a diretoria: é coincidência medida, não motivo declarado.</p>', K(len(PEN), "processos sem decisão localizada"))
    + L("Onde o risco é maior agora", f'<ul><li><b>ANPD:</b> {vot("anpd")} votantes em 5.</li><li><b>ANM:</b> {vot("anm")} votantes, com a direção-geral vaga desde 05/12/2026.</li><li><b>ANA:</b> {vot("ana")} votantes; a substituta Ana Paula Fioreze sai em 01/01/2027.</li><li><b>ANEEL:</b> completa, com substituta até 08/01/2027.</li></ul>')
    + L("Cuidado na leitura", '<p>A cadeira vaga quase nunca é o único motivo: vista, retirada e suspeição aparecem junto. O documento separa o que foi <b>dito na sessão</b> do que é <b>inferência</b>.</p>'),
    f"Período: janeiro de 2023 a {HOJE:%d/%m/%Y}. Contagem mínima: pode haver casos não localizados. Não há dado público comparável sobre processos que nem chegaram à pauta."))

# ---- quem vota hoje ----
pior = sorted(AG, key=lambda a: vot(a))
def linha(a):
    t = T[a]; return [f'<span class="nw">{lg(a)}<b>{NM(a)}</b></span>', "".join(bol(x[0]) for x in sorted(AG[a]["cadeiras"], key=lambda x: "TSV".index(x[0]))), t["T"], t["S"], t["V"], f'<b>{vot(a)}</b> de {sum(t.values())}', E(AG[a]["desempate"]) + {"anm": " (cargo vago; responde o substituto)", "anpd": " (interino)", "ana": " (interina)"}.get(a, "")]
P.append(pg("Hoje", f"Quem pode votar nas 12 agências em {HOJE:%d/%m/%Y}", g["LEG"]
    + tab(["Agência", "Cadeiras", "Titulares", "Substitutos", "Sem ninguém", "Podem votar", "Quem desempata"], [linha(a) for a in pior], ["18%", "15%", "10%", "11%", "11%", "12%", "23%"])
    + L("O total", f'<p><b>{S["T"]}</b> titulares, <b>{S["S"]}</b> substitutos e <b>{S["V"]}</b> cadeiras sem ninguém, em {NC}. Só <b>{S["V"]}</b> sem voto: 3 na ANPD, 2 na ANM e 1 na ANA.</p>')
    + L("O substituto vota", '<p>O substituto conta como votante: a lei diz que ele «exercerá o cargo vago». Nessas cadeiras há voto. Os substitutos são servidores da agência, em regra superintendentes, de uma lista de três nomes (Lei 9.986/2000, art. 10); quem responde interinamente pela presidência é diretor titular. Na ANEEL, se o diretor que saiu já tinha votado, o voto dele permanece e o substituto não vota naquele processo.</p>'),
    "Ordem: da agência com menos votantes para a com mais. ANVISA: na sessão de 16/12/2026 votaram quatro (Daniel Meirelles não participou). Na ANAC e na ANVISA, pelas datas de que dispomos, os 180 dias dos substitutos já teriam passado, e não localizamos nova convocação."))

# ---- pendentes por agência ----
_o = sorted([a for a in AG if a not in ("anpd", "ancine")], key=lambda a: (-len(pen_ag(a)), a))
def _lp(a):
    X = pen_ag(a); return [f'<span class="nw">{lg(a)}<b>{NM(a)}</b></span>', f"<b>{len(X)}</b>", *[str(gp(q, X)) for q in "12345"], f'{vot(a)} de {len(AG[a]["cadeiras"])}']
P.append(pg("Hoje", "Processos sem decisão localizada até a última sessão lida, por agência",
    tab(["Agência", "Sem decisão", "Faltou voto (dito)", "Diretor ausente (dito)", "Relator ou vista de quem saiu", "Só cadeira vaga hoje", "Sem ligação", "Votam hoje"], [_lp(a) for a in _o] + [[f'<span class="nw">{lg("anpd")}<b>ANPD</b></span>', "<b>0</b>", "0", "0", "0", "0", "0", f'{vot("anpd")} de 5'], [f'<span class="nw">{lg("ancine")}<b>ANCINE</b></span>', '<span class="sb">sessões não lidas</span>', "", "", "", "", "", f'{vot("ancine")} de {len(AG["ancine"]["cadeiras"])}']] + [["<b>Total</b>", f"<b>{len(PEN)}</b>", *[f"<b>{gp(q)}</b>" for q in "12345"], ""]], ["13%", "11%", "12%", "12%", "17%", "13%", "11%", "11%"])
    + L("Dito na sessão", f'<p>Em <b>{gp("1")}</b> processos, a sessão registrou empate ou falta de votos; em <b>{gp("2")}</b>, a espera por um diretor ausente. São os únicos em que a sessão registrou falta de voto ou de diretor.</p>', K(gp("12"), "com registro na sessão"))
    + L("Inferência", f'<p>Em <b>{gp("3")}</b>, o relator ou quem pediu vista já deixou a diretoria. Em <b>{gp("4")}</b>, a agência tem cadeira vaga hoje e nada mais liga o processo à vaga. Nos dois grupos, medimos uma coincidência; ninguém disse na sessão que esse era o motivo. Em 24 dos {gp("3")}, quem conduzia saiu há menos de dois meses; em 19, depois da última sessão lida: a ligação aí é a mais fraca. Os outros <b>{gp("5")}</b> seguem sem decisão por outros caminhos: vista de diretor em exercício, diligência, retirada pelo relator.</p>'),
    "Outros 176 processos saíram de sessão sem decisão e não puderam ser acompanhados, por falta de número ou de nome; não entram no total. Onze agências lidas, 10 com pendência: a ANPD não tem pendência e a ANCINE não teve as sessões lidas. Situação até a última sessão lida de cada agência (ver Método). Dos 3 com falta de voto dita, 2 também estão hoje sob pedido de vista. Na conferência por amostra, cerca de 9% dos «sem decisão» já tinham decisão: o total é aproximado. ANPD: quatro votações eletrônicas abertas ou sem ata, fora da conta.", gr="ap"))

# ---- um diretor a mais mudaria? ----
emp, amb, resto, CF = g["emp"], g["amb"], g["resto"], g["CF"]
P.append(pg("Vaga e empate", "Quando um diretor a mais mudaria o resultado",
    '<p>Não basta a agência ter quatro diretores para o processo parar. A pergunta é: com a cadeira ocupada, a votação teria terminado de outro jeito?</p>'
    + tab(["Situação", "Processos", "Votavam", "Exigido", "A cadeira ocupada resolveria?", "Outros fatores"], [[a, f"<b>{b}</b>", c, e, f_, h] for a, b, c, e, f_, h in CF], ["28%", "10%", "12%", "14%", "14%", "22%"])
    + L("Sim: um quinto voto bastaria", f'<p>Em <b>{emp} processos</b> da ANEEL, quatro diretores votaram, dois de cada lado, e a regra pede três votos. Um quinto voto formaria os três, para um lado ou para o outro. Em vários deles, a própria sessão disse que o processo ficava à espera do quinto diretor. Em um, a decisão saiu ainda com quatro diretores; dois foram extintos sem desempate.</p>')
    + L("Em parte: a vaga contribuiu", f'<p>Em <b>{amb + resto + N_M + soma(ANV)}</b> processos, a vaga se somou a outro fator: suspeição, ausência ou divergência real entre os que votavam. Um diretor a mais aumentaria a chance de decisão, mas não a garantiria.</p>')
    + L("Não: outro motivo", f'<p>Na ANM, o empate foi resolvido na mesma sessão pelo voto de desempate. Em outros <b>{NA_AUS}</b> processos, de ANEEL, ANVISA e ANS, faltou um diretor em exercício (férias, missão, impedimento), não a nomeação: em 14 deles o voto saiu quando ele voltou; em 3, não localizamos o desfecho.</p>'),
    "«Exigido»: votos necessários para decidir, pela norma de cada agência. A classificação é nossa leitura dos placares e do que foi dito em sessão; não é parecer jurídico.", gr="ap"))

# ---- ANEEL ----
cit = d.citacao
P.append(pg("ANEEL", "Oito meses com quatro diretores: por que a votação travava", LT.replace('<div class="p w" style="left:{:.1f}%">'.format(g["xp"]("2025-01-28")), '<div class="p u" style="left:{:.1f}%">'.format(g["xp"]("2025-01-28")))
    + L("A regra", '<p>O decreto que organiza a ANEEL exige <b>três votos favoráveis</b> para decidir (Decreto 2.335/1997, Anexo I, art. 8º, § 3º). Não localizamos norma que dê ao Diretor-Geral um voto de desempate. Com quatro diretores, 2 a 2 significa não decidir.</p>', ilu("aneel"))
    + L("O efeito", f'<p>Foram <b>{N_V} processos</b> parados pela cadeira vaga: {emp} empatados em 2 a 2, no todo ou em parte, um sem maioria (Eldorado, com suspeição) e 7 do grupo Âmbar em 1 a 2, porque um diretor se declarou suspeito, o que não indica irregularidade. Os sete foram decididos por maioria em 28/01/2025.</p><p>Em <b>{N_M}</b> outros, um diretor também estava ausente, e faltou o terceiro voto.</p><p>Em 28/01/2025, na volta do quinto voto, a ANEEL decidiu {soma([x for x in VAGA if x["decidido_em"] == "2025-01-28"])} dos {N_V}.</p>', K(N_V, "processos parados pela cadeira vaga"))
    + L("O que foi dito nas sessões", cit("nós não temos previsão no Regimento para voto de Minerva do diretor-geral", "ANEEL, sessão pública", "16/07/2024", link("6mu5123YTI8", 5808))
        + cit("considerando que não temos o quinto diretor da agência, esse processo se juntará a outros que ainda não temos decisão, em função de termos o quórum incompleto", "ANEEL, ao proclamar um empate", "27/08/2024", link("maSjttQyFhI", 5224))
        + cit("acúmulo de atividades e processos administrativos, votações empatadas ou sem maioria mínima", "Sandoval Feitosa, Diretor-Geral", "28/01/2025", link("L6ZbLyfEICo", 247))),
    f"A ANEEL informou {L19} processos «empatados por falta de quórum na diretoria» em apresentação exibida na sessão de 01/07/2025. O número coincide com o de uma lista publicada na imprensa em 13/01/2025, toda incluída aqui. «Voto de Minerva» é o voto de desempate."))
ordv = sorted(VAGA, key=lambda x: x["data"], reverse=True)
P.append(pg("ANEEL", f"Os {N_V} processos parados pela cadeira vaga", f'<style>.m23 td{{font-size:9.3pt!important;padding:5px 6px!important;line-height:1.3!important}}.m23 th{{font-size:8pt!important}}</style><div class="mini m23">{tab(cab, [lc(x) for x in ordv], ["11%", "20%", "28%", "7%", "28%", "6%"])}</div>',
    "Mais recentes primeiro. As datas levam ao trecho da sessão. * Placar deduzido das manifestações. Nos placares, o primeiro número é o de votos com o relator. PCH: pequena central hidrelétrica. CP: consulta pública. TUST: tarifa de uso da transmissão. CCEE: câmara de comercialização de energia."))
top = sorted(DEC, key=dias, reverse=True)
P.append(pg("ANEEL", "Quanto tempo a decisão esperou",
    L("Dias entre a votação travada e a decisão", d.barras([(re.sub(r" \(.*", "", x["interessado"]), dias(x), br(x["data"])) for x in top], lambda v: str(v)).replace('class="bb"', 'class="bb lgb"'), K(f"{MED} dias", f"mediana, em {N_D} processos") + K(f"{MED_SA} dias", f"sem o grupo Âmbar ({N_SA} processos)"))
    + L(f"Vaga somada à ausência: {N_M} processos", '<div>' + tab(["Travou em", "Interessado", "Placar", "Dias"], [[lc(x)[0], lc(x)[1], lc(x)[3], lc(x)[5]] for x in sorted(MAIS, key=lambda x: x["data"], reverse=True)], ["20%", "48%", "22%", "10%"]) + '</div><p>No máximo três votavam, e a unanimidade era obrigatória. Com a quinta cadeira ocupada, haveria mais um voto.</p>')
    + L("Fora desta conta", f'<p>Outros {NA_AUS} processos (ANEEL, ANVISA e ANS) esperaram por diretor ausente ou impedido, com a cadeira ocupada.</p>'),
    "No caso mais longo, parte do tempo passou já com a cadeira ocupada."))

# ---- ANVISA e ANM ----
a0 = ANV[0]
P.append(pg("ANVISA e ANM", "Dois contrastes: três votos obrigatórios e voto de desempate",
    L("ANVISA: com três diretores, divergência adia a revisão de norma", '<p>Entre dezembro de 2024 e agosto de 2025 a ANVISA teve três diretores e duas cadeiras vagas. Em 05/02/2025 a presidência avisou que, sem três votos iguais, a decisão ficaria:</p>'
        + cit("suspensa até a composição do colegiado", "ANVISA, presidência da sessão", "05/02/2025", link("gBV0W7-RBBQ", 1689))
        + f'<p>Aconteceu em <a href="{link(a0["video"], a0["t"])}">{br(a0["data"])}</a>, com a proposta de rever a norma de importação de produtos de cannabis (RDC 660/2022). O tema foi separado em outro processo, à espera do quórum, e só voltou, como processo de revisão, em <a href="{link(a0["video_decisao"], a0["t_decisao"])}">{br(a0["decidido_em"])}</a>, <b>{dias(a0)} dias</b> depois, embora a diretoria estivesse completa desde setembro de 2025.</p>', ilu("anvisa") + K(f"{dias(a0)} dias", "até a norma voltar à pauta"))
    + L("ANM: empate resolvido na mesma sessão", f'<p>Entre {br(min(x["data"] for x in ANM))} e {br(max(x["data"] for x in ANM))}, <b>{len(ANM)} votações</b> ({soma(ANM)} processos) terminaram em 2 a 2. Todas foram decididas na hora pelo voto de qualidade (de desempate) do Diretor-Geral.</p><div>'
        + tab(["Sessão", "Interessado", "Assunto"], [[lc(x)[0], lc(x)[1], lc(x)[2]] for x in sorted(ANM, key=lambda x: x["data"], reverse=True)], ["18%", "40%", "42%"])
        + '</div><p>O quinto diretor estava afastado por decisão judicial; a cadeira dele não estava vaga, e a partir de dezembro de 2025, outras duas tinham substituto. Hoje a situação é outra: a direção-geral está vaga e só três pessoas votam.</p>', ilu("anm") + K(len(ANM), "empates, todos decididos na hora")),
    "Conferido nas atas oficiais da ANM (79ª, 80ª e 86ª reuniões) e, na 89ª, na sessão pública. CFEM: compensação paga pela exploração mineral. Guia de utilização: autorização para extrair antes da concessão de lavra."))

# ---- regras ----
P.append(pg("Regras", "O que acontece quando a votação empata",
    tab(["Agência", "Quem desempata", "Onde está"], [[f"<b>{a}</b>", E(b), re.sub(r"((?:Lei|Decreto|MP) [0-9.\-]+/[0-9]{4})", r'<span class="nw">\1</span>', E(c))] for a, b, c in REG], ["22%", "26%", "52%"])
    + L("Por que o empate importa", '<p>A lei geral das agências manda decidir por <b>maioria absoluta dos votos dos membros</b> (Lei 13.848/2019, art. 7º, § 1º). Com cinco cadeiras, isso costuma significar três votos.</p><p>Com cinco votantes, um 2 a 2 acaba no quinto voto. Com quatro, 3 a 1 decide, mas um 2 a 2 só se resolve se alguém puder desempatar. Com três, a unanimidade vira obrigatória quando a norma exige três votos.</p>')
    + L("O ponto sem resposta", '<p>A lei não diz se a maioria se conta sobre as cadeiras existentes ou sobre os membros em exercício. Isso pesa na ANPD, onde só dois votam.</p>'),
    "Quadro para leitura geral, sem valor de parecer jurídico. «Não localizado» quer dizer que não encontramos a regra nos textos consultados. Na ANPD, não localizamos norma que diga se o presidente interino tem o voto de desempate. Na ANEEL, em 17/11/2026, um recurso que estava em 2 a 2 foi proclamado decidido por maioria; não conseguimos reconstituir o placar, e pode haver voto anterior de ex-diretor.", gr=True))

# ---- diretorias ----
def cartao(a, x):
    t, n, cargo = x[:3]
    if t == "V": return f'<div class="dl"><div class="rt vz">vaga</div><div><b class="sb">{E(cargo)}</b><span>era de {E(x[3])}</span></div><div><span class="sb">sem titular desde {br(x[4])}</span></div></div>'
    ex = ""
    if t == "S":
        i = (m_de(a, n) or {}).get("inicio") or ""
        ex = f'<span class="sb">na vaga de {E(x[3])}, aberta em {br(x[4])}' + (f'; {"convocada" if re.search("a substituta|ora substituta|interina", cargo) else "convocado"} em {br(i)}' if len(i) == 10 and i >= x[4] else "") + '</span>'
    return f'<div class="dl"><div>{retrato(a, n)}</div><div><b>{E(n)}</b><span>{E(cargo)}</span></div><div><span>{fimtxt(a, n, t)}</span>{ex}</div></div>'
def bloco(a):
    return L(lg(a, "lgag") + NM(a), "".join(cartao(a, x) for x in AG[a]["cadeiras"]), f'<div class="vt">{vot(a)} de {len(AG[a]["cadeiras"])} podem votar</div>' + ilu(a), E(AG[a]["nome"])).replace('class="lat"', 'class="lat dir"')
GR = [("Diretorias: energia, petróleo e mineração", ["aneel", "anp", "anm"]), ("Diretorias: águas e transportes", ["ana", "antt", "antaq"]), ("Diretorias: aviação, telecomunicações e saúde", ["anac", "anatel", "anvisa"]), ("Diretorias: saúde, dados e audiovisual", ["ans", "anpd", "ancine"])]
for t, X in GR:
    P.append(pg("Diretorias", t, "".join(bloco(a) for a in X) + (CX180C if t.endswith("audiovisual") else ""), "Primeiro, quem exerce a direção-geral ou a presidência. «Prazo a confirmar»: o ato não traz a data de término. «Ato não lido»: convocação conhecida por outra fonte. «Calculado» ou «estimado»: o ato não traz o término; a data vem do mandato de cinco anos da cadeira ou, para substitutos, do limite de 180 dias. Sem data de convocação no cartão: a da convocação atual não foi confirmada. ANCINE: o ato da interinidade na presidência não foi localizado."))

# ---- prazos ----
RIS = [("ANA: 01/01/2027", "Sem substituto, ficam três votantes, o mínimo para abrir a sessão. A substituta votou na sessão de 15/12/2026, a última lida."), ("ANEEL: 08/01/2027", "A portaria fixa a substituição até 08/01/2027 ou até a nomeação de titular. Sem novo ato, voltam a ser quatro votantes, como em 2024."),
       ("ANM: 28/05/2027", "Três votantes hoje, dois deles convocados por até 180 dias. Sem nomeação nem nova convocação até lá, sobra um diretor."), ("ANPD: sem data", "Dois votantes. O decreto pede maioria absoluta dos membros; se a base forem as cinco cadeiras, são três votos. Não achamos decisão tomada por só dois diretores.")]
P.append(pg("Próximos prazos", "Términos com data conhecida nos próximos doze meses",
    tab(["Término", "Nome", "Agência", "Situação", "Votantes depois"], [[f"<b>{br(f)}</b>", E(n), NM(a), "mandato" if t == "T" else "substituição", f"{depois(a, f)}&nbsp;de&nbsp;{len(AG[a]['cadeiras'])}"] for f, n, a, t in PZL], ["17%", "33%", "14%", "18%", "18%"])
    + "".join(L(a, f"<p>{b}</p>") for a, b in RIS),
    "«Votantes depois» supõe que ninguém seja nomeado nem convocado até lá. Só entram términos com data. Pela regra dos 180 dias, contados da convocação, também venceriam em 2027 os prazos de substitutos de ANATEL, ANS, ANP e ANTAQ."))

# ---- método ----
P.append(pg("Método", "Como foi feito e limites",
    L("O que foi analisado", f'<p>Sessões públicas de diretoria de dez agências, de janeiro de 2023 a {HOJE:%d/%m/%Y}: <b>920 dias de sessão</b> e 9.203 itens de pauta. A ANPD decide por votação eletrônica; lemos <b>149 atas</b> do período.</p><p>Os 1.599 itens sem registro claro de decisão foram relidos um a um, e cada processo foi procurado nas sessões seguintes. Uma segunda leitura independente de 56 desses processos confirmou 48, não acompanhou 3 e achou decisão em 5 (cerca de 9%), já corrigidos.</p>', K("920", "dias de sessão lidos"))
    + L("Como os casos foram contados", '<p>Cada item de pauta conta uma vez. Só entra como parado por cadeira vaga o que ficou sem resultado com a cadeira vaga; ausência, férias, missão e suspeição ficam à parte.</p><p>A composição vem do Diário Oficial da União, das páginas das agências e, em alguns substitutos, de notícias.</p>')
    + L("Limites", f'<ul><li>Contagem mínima: pode haver casos não localizados. «Sem decisão localizada» não é certidão: decisão fora de sessão pública não aparece.</li><li>Não tivemos acesso às atas da ANEEL. Em 3 dos {emp} empates, o placar foi deduzido das manifestações na sessão.</li><li>Na ANTAQ, as reuniões virtuais, cerca de metade das ordinárias, não são transmitidas.</li><li>Ficaram fora 10 sessões sem registro em texto nem ata: 7 da ANEEL (as de 17/11 e 11/12/2026, lidas só em parte), 1 da ANTT, 1 da ANA e 1 da ANATEL.</li><li>Linhas repetidas do mesmo processo foram unificadas; lotes da ANATEL contam uma vez.</li><li>Na ANM, muitos itens não têm número dito na sessão, e a margem de erro é maior.</li></ul>')
    + L("Última sessão lida", '<p>ANP 21/12, ANTT e ANVISA 16/12, ANA 15/12, ANS 14/12, ANEEL 11/12, ANTAQ 10/12, ANATEL 03/12, ANM 25/11 e ANAC 06/10/2026. ANPD: atas até 17/12/2026. Não entraram, por falta de registro: ANS (21/12), ANAC (14/12), a primeira parte da reunião 1197 da ANP (18/12), as reuniões 962 e 963 da ANA, a 646 da ANS e a 19ª e a 21ª da ANVISA de 2026. O valor econômico dos processos não foi medido.</p>'),
    "Documento informativo, sem valor de parecer jurídico."))
_SF = [x for x in dict.fromkeys(g["SEM_FOTO"]) if "(ANATEL)" not in x]   # conselheiro pode ficar com as iniciais; diretor não
print("sem foto:", list(dict.fromkeys(g["SEM_FOTO"])))
print(d.documento(P, "Diretorias incompletas: processos parados e quem pode votar hoje", SAIDA + "/diretorias_incompletas"))
if _SF: print("DIRETOR SEM FOTO (não enviar o documento assim):", _SF); sys.exit(2)
