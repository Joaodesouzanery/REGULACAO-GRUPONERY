#!/usr/bin/env python3
"""«Processos parados por falta de diretor» (IRIS + Grupo Nery): resposta direta, por agência, na data de corte.
Reaproveita números e componentes de relatorio_quorum.py. Uso: python3 pipeline/relatorio_processos_parados.py
Saída: documentos/projetos/diretorias_incompletas/processos_parados.pdf e processos.csv"""
import os, csv, json, runpy
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
g = runpy.run_path("pipeline/relatorio_quorum.py")
d, E, pg, br, link, lc, dias, soma, AG, T, NM = (g[k] for k in ("d", "E", "pg", "br", "link", "lc", "dias", "soma", "AG", "T", "NM"))
VAGA, MAIS, ANV, CASOS, HOJE, SAIDA, vot, bloco, SES = (g[k] for k in ("VAGA", "MAIS", "ANV", "CASOS", "HOJE", "SAIDA", "vot", "bloco", "SES"))
AF = VAGA + MAIS + ANV
AMB = sum(x["n_processos"] for x in VAGA if "Âmbar" in x["interessado"])
ELD = sum(x["n_processos"] for x in VAGA if "suspei" in x["causa"] and "Âmbar" not in x["interessado"])
AUS = sorted([x for x in CASOS if x["causa"] in ("ausência", "impedimento/suspeição")], key=lambda x: x["data"], reverse=True)
NA = soma(AUS); ANOS = ["2023", "2024", "2025", "2026"]
cel = lambda L, a, y: soma([x for x in L if x["ag"] == a and x["data"][:4] == y])                                  # prejudicados por falta de diretor
N = soma(AF); N_AN = soma(VAGA) + soma(MAIS)
sit = lambda s: soma([x for x in AF if x["situacao_22_12"] == s])
DEC, EXT, NL = sit("decidido"), sit("extinto"), sit("desfecho não localizado")
assert DEC + EXT + NL == N
RISCO = ["anpd", "anm", "ana", "ancine"]
import sqlite3
ULT = {}
for a in AG:
    p = ("data/" if a == "antt" else f"data/{a}/") + "regulacao.db"
    if a in SES and os.path.exists(p): ULT[a] = sqlite3.connect(p).execute("select max(data) from reunioes where data<=?", (HOJE.isoformat(),)).fetchone()[0]
ult = lambda a: br(ULT[a]) if a in ULT else ("atas de votações" if a == "anpd" else "não lida")
pre = {a: soma([x for x in AF if x["ag"] == a]) for a in AG}
CRED = "Retratos: páginas e canais oficiais das agências e Agência Senado. Setores: " + "; ".join(json.load(open("data/quorum_mosaico_creditos.json"))) + "; imagens recortadas."
P = []
P.append(d.capa(g["MOS"], "50% 50%", "Agências reguladoras federais", "Processos parados por falta de diretor", "O que está parado hoje e o que já parou desde 2023",
    f"Situação em {HOJE:%d/%m/%Y}", [(0, "localizados com prova de estar parados hoje, em 11 de 12 agências; datas de leitura variam"), (N, "processos com ponto sem decisão por cadeira vaga desde 2023"), ("3", "agências com cadeira sem ninguém hoje: ANPD, ANM e ANA"), (NA, "outros parados por ausência ou impedimento de diretor")]))
P.append(pg("Resposta direta", "Há processo parado hoje porque a diretoria está incompleta?",
    f'<p class="lead"><b>Não localizamos nenhum processo com prova de estar parado hoje por falta de diretor</b> nas 11 agências que conseguimos verificar; a ANCINE ficou de fora. Há duas ressalvas: a <b>ANPD vota com 2 de 5</b>, abaixo da maioria absoluta das cadeiras, e uma votação de dezembro já encerrada sem ata; na ANM a última sessão lida é anterior a parte das saídas, e a leitura da ANA e da ANAC vai até {ult("ana")} e {ult("anac")}.</p>'
    f'<div class="duas"><div><h3>Quantos já foram prejudicados</h3><p>Desde 2023, <b>{N} processos</b> tiveram ao menos um ponto sem decisão por falta de diretor: <b>{N_AN} na ANEEL</b> ({soma(VAGA)-AMB-ELD} com a cadeira vaga, {ELD} com vaga e suspeição, {AMB} do grupo Âmbar com vaga e um diretor suspeito, o que não indica irregularidade, e {soma(MAIS)} com vaga e ausência de um colega) e <b>{soma(ANV)} na ANVISA</b>.</p>'
    f'<p>Desses, <b>{DEC}</b> foram decididos depois, <b>{EXT}</b> acabaram extintos sem o desempate e em <b>{NL}</b> não localizamos o desfecho.</p><h3>Além desses</h3><p><b>{NA} processos</b> ficaram sem decisão porque um diretor estava ausente ou impedido, com a cadeira ocupada. São contados à parte.</p><h3>E o caso de «quatro diretores e empate»</h3><p>Foi o que houve na ANEEL entre julho de 2024 e janeiro de 2025. Hoje a ANEEL tem cinco votantes, sendo um substituto até 08/01/2027.</p></div>'
    f'<div><h3>Onde isso pode voltar a acontecer</h3><ul><li><b>ANPD:</b> {vot("anpd")} votantes em 5 cadeiras.</li><li><b>ANM:</b> {vot("anm")} votantes; a direção-geral está vaga.</li><li><b>ANA:</b> {vot("ana")} votantes; a substituição atual vai até 01/01/2027.</li><li><b>ANCINE:</b> completa com {vot("ancine")} votantes, número par; há voto de desempate previsto (a confirmar) e o prazo de um substituto terminaria em 30/12/2026 (a confirmar).</li><li><b>ANEEL:</b> volta a ter quatro diretores em 08/01/2027 se não houver nova convocação.</li></ul></div></div>',
    "Os dois números são mínimos. Pedido de vista e retirada de pauta sem menção a falta de diretor não entram."))
def linha(a):
    return [f"<b>{NM(a)}</b>", f'{vot(a)} de {len(AG[a]["cadeiras"])}', E(AG[a]["desempate"]) + {"anm": " (cargo vago)", "anpd": " (interino)", "ana": " (interina)"}.get(a, ""), {"ancine": "não verificado", "anpd": "indeterminado"}.get(a, "0"), str(pre[a]) if a in SES or a == "anpd" else "não verificado", ult(a)]
TAB = []
for a in sorted(AG, key=lambda a: (-soma([x for x in AF + AUS if x["ag"] == a]), a)):
    if a == "ancine": TAB.append([f"<b>{NM(a)}</b>"] + ["não verificada"] * 5); continue
    TAB.append([f"<b>{NM(a)}</b>"] + [f'{cel(AF, a, y)} + {cel(AUS, a, y)}' if cel(AF, a, y) + cel(AUS, a, y) else "0" for y in ANOS] + [f'<b>{soma([x for x in AF if x["ag"] == a])} + {soma([x for x in AUS if x["ag"] == a])}</b>' if soma([x for x in AF + AUS if x["ag"] == a]) else "<b>0</b>"])
TAB.append(["<b>Total</b>"] + [f'<b>{soma([x for x in AF if x["data"][:4] == y])} + {soma([x for x in AUS if x["data"][:4] == y])}</b>' for y in ANOS] + [f"<b>{N} + {NA}</b>"])
P.append(pg("Por agência e ano", "Processos que pararam de 2023 a 2026", d.tabela(["Agência", *ANOS, "Total"], TAB, ["20%"] + ["16%"] * 5),
    "Primeiro número: cadeira vaga. Segundo (depois do +): ausência ou impedimento de diretor. ANPD: contada pelas atas de votações eletrônicas, não transmite sessões."))
P.append(pg("12 agências", f"Quadro em {HOJE:%d/%m/%Y}", d.tabela(["Agência", "Votam hoje", "Quem desempata", "Parados hoje (com prova)", "Travados por cadeira vaga", "Última sessão lida"], [linha(a) for a in sorted(AG, key=lambda a: (vot(a), a))], ["11%", "10%", "30%", "17%", "16%", "16%"]),
    "«0» quer dizer que não localizamos caso, e não que a agência garanta não haver. «Indeterminado»: a ANPD está abaixo da maioria absoluta das cinco cadeiras. «Última sessão lida»: o que veio depois dessa data ainda não foi analisado. ANPD: não transmite sessões; lemos atas de votações eletrônicas até 17/12. ANTT: a reunião de 16/12 ainda não foi lida."))
P.append(pg("Hoje", "O que acompanhar de perto", '<div class="tres">'
    '<div class="risco"><b class="n">ANPD: votações com dois diretores</b><p>Avaliação de resultado regulatório (00261.004641/2026-18), encerra em 25/12. Guia de anonimização (processo 00261.001476/2023-91), encerra em 13/01/2027 e a relatora, Miriam Wimmer, deixou o cargo. Uso compartilhado de dados (00261.002676/2023-61), votação de 15/12. Agenda Regulatória (00261.002488/2026-86), encerra hoje. A de 15/12 já passou e não tem ata; as outras três seguiam abertas em 22/12. Não localizamos como podem ser decididas com dois diretores.</p></div>'
    '<div class="risco"><b class="n">ANEEL: Casa dos Ventos</b><p>Processo que ficou empatado em 2024. A maioria se formou em 18/02/2025, com novo pedido de vista. Não localizamos a decisão final.</p></div>'
    '<div class="risco"><b class="n">ANM: reunião cancelada</b><p>A reunião ordinária de 16/12 foi cancelada «em função da transição na direção da Agência» e substituída por uma extraordinária. O motivo declarado não é falta de quórum.</p></div>'
    '<div class="risco"><b class="n">ANA: margem zero em janeiro</b><p>Com o fim da substituição atual, restam três titulares, o mínimo para abrir a sessão. Qualquer ausência passaria a travar, se não houver novo substituto.</p></div>'
    '<div class="risco"><b class="n">ANEEL: 08/01/2027</b><p>Fim da convocação da substituta. Sem nova convocação, restarão quatro votantes, e não localizamos voto de desempate.</p></div>'
    '<div class="risco"><b class="n">ANCINE: não verificada</b><p>As atas e pautas não puderam ser abertas. Não afirmamos que não haja processo parado.</p></div></div>', "Situação apurada em fontes oficiais abertas até a data de corte."))
cab, larg = g["cab"], g["larg"]
_V = [lc(x) for x in sorted(VAGA, key=lambda x: x["data"], reverse=True)]
_M = (len(_V) + 1) // 2
P.append(pg("ANEEL", f"Os {soma(VAGA)} processos que pararam com a cadeira vaga (1 de 2)", f'<div class="mini">{d.tabela(cab, _V[:_M], larg)}</div>', "Mais recentes primeiro. Continua na página seguinte."))
P.append(pg("ANEEL", f"Os {soma(VAGA)} processos que pararam com a cadeira vaga (2 de 2)", f'<div class="mini">{d.tabela(cab, _V[_M:], larg)}</div>',
    f"Mais recentes primeiro; as datas abrem a gravação (na PCH Mantovilis, a de 04/02/2025). * Placar deduzido. No placar, primeiro os votos com o relator. «Dias»: da votação travada à decisão; parte pode ter corrido com a cadeira ocupada. No grupo Âmbar ({AMB}), houve também uma suspeição, que não indica irregularidade. CP: consulta pública. O empate DEMEI e Eletrocar, resolvido no mesmo dia, não entra."))
outros = sorted(MAIS + ANV, key=lambda x: x["data"], reverse=True)
P.append(pg("ANEEL e ANVISA", "Os demais travados com cadeira vaga",
    f'<div class="mini">{d.tabela(["Travou em", "Agência", "Interessado", "Assunto", "Decidido em", "Dias"], [[lc(x)[0], NM(x["ag"]), lc(x)[1], lc(x)[2], br(x["decidido_em"]) if x["decidido_em"] else "sem data localizada", dias(x) if x["decidido_em"] else "—"] for x in outros], ["10%", "8%", "25%", "39%", "12%", "6%"])}</div>'
    '<p>Na ANEEL, três diretores ou menos votaram nesses casos, e o Decreto 2.335/1997 exige três votos favoráveis. Na ANVISA, a presidência avisou que, sem três votos iguais, a matéria ficaria suspensa até completar a diretoria.</p>'
    '<p>Na ANM houve cinco votações empatadas em 2025 e 2026, com um diretor afastado pela Justiça. Todas foram resolvidas na hora pelo voto de desempate, e por isso não contam como paradas.</p>',
    "RDC 660: a diretoria se completou em setembro de 2025, antes de o tema voltar como abertura de revisão. Azulão: parte da espera foi pedido de vista. Petrobras: decidido pelo Despacho 1.798/2025; a data não foi localizada."))
P.append(pg("Ausência e impedimento", f"Os {NA} processos que esperaram por um diretor ausente ou impedido", f'<div class="mini">{d.tabela(["Travou em", "Agência", "Interessado", "Assunto", "Decidido em", "Dias"], [[lc(x)[0], NM(x["ag"]), lc(x)[1], lc(x)[2], br(x["decidido_em"]) if x["decidido_em"] else "não localizado", dias(x) if x["decidido_em"] else "—"] for x in AUS], ["10%", "8%", "24%", "40%", "12%", "6%"])}</div>',
    "Aqui a cadeira estava ocupada: faltaram votos por férias, missão, ausência ou suspeição, que não indica irregularidade. Não entram a retirada de pauta só porque o relator não veio, nem as retiradas de blocos sem número de processo, na ANS."))
for t, L in [("ANPD, ANM e ANA com vagas; ANCINE com quatro cadeiras", RISCO), ("ANEEL e ANVISA: onde já houve processo travado por cadeira vaga", ["aneel", "anvisa"])]:
    P.append(pg("Diretorias", t, "".join(bloco(a) for a in L), "Primeiro, quem exerce a direção-geral ou a presidência." + (" A ANCINE tem quatro cadeiras." if "ancine" in L else " «Ato não lido»: substituição conhecida por outra fonte; o limite legal de 180 dias pode ter vencido.")))
P.append(pg("Método", "De onde vêm os números e o que não alcançam", '<div class="duas"><div><h3>Critério</h3><p>Conta como travado o processo que ficou sem decisão porque havia cadeira vaga, sozinha ou somada a ausência ou suspeição. Cada item de pauta conta uma vez; um empate resolvido no mesmo dia não conta. Os processos parados por ausência ou impedimento vão em conta separada.</p><p>Foram relidos os itens sem decisão desde 2023 que tinham indício de falta de diretor no resumo ou na fala, com conferência por um segundo leitor e amostra dos demais.</p>'
    f'<p>Fontes: gravações das sessões públicas ({g["TOT"]} sessões desde 2023, em dez agências), atas quando disponíveis, Diário Oficial da União e páginas oficiais.</p></div><div><h3>Limites</h3><ul><li>Contagem mínima: pode haver casos não localizados.</li><li>Sem acesso às atas da ANEEL.</li><li>Atas da ANA não abriram; ANCINE não verificada; a reunião da ANTT de 16/12 não foi lida.</li><li>Extinção dos processos da Amazonas Energia e da Eletronorte: informação de imprensa, sem leitura do ato.</li><li>Legendas automáticas podem errar nomes e números.</li></ul>'
    f'<h3>Créditos das imagens</h3><p style="font-size:9.6pt;line-height:1.35">{CRED}</p></div></div>', "Documento informativo, sem valor de parecer jurídico."))
print("ausencia", NA, "eld", ELD)
print("travados", N, "aneel", N_AN, "decididos", DEC, "extintos", EXT, "n.l.", NL, ULT)
print(d.documento(P, "Processos parados por falta de diretor", SAIDA + "/processos_parados"))
with open(SAIDA + "/processos.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["agencia", "travou_em", "interessado", "processo", "assunto", "placar", "causa", "n_processos", "conta_por_cadeira_vaga", "conta_por_ausencia_ou_impedimento", "situacao_em_22_12", "decidido_em", "dias", "link_sessao", "link_decisao"])
    for x in sorted(CASOS, key=lambda x: x["data"], reverse=True):
        w.writerow([NM(x["ag"]), x["data"], x["interessado"], x.get("processo") or "", x["assunto"], x["placar"], x["causa"], x["n_processos"], "sim" if x in AF else "não", "sim" if x in AUS else "não", x["situacao_22_12"], x.get("decidido_em") or "", dias(x) if x.get("decidido_em") else "",
                    link(x["video"], x["t"]) if x.get("video") else "", link(x["video_decisao"], x["t_decisao"]) if x.get("video_decisao") else ""])
