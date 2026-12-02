"""Pacotes IRIS por PROCESSOS e AGÊNCIAS (Bronze/Prata/Ouro/Platinum), com preço efetivo por processo e por agência, add-ons,
pacotes adicionais, o que sai em cada semana e a justificativa do preço (resposta à objeção «depois da 1ª semana gastamos menos tokens»).
Gera:
  documentos/comercial/IRIS_pacotes_processos_agencias.docx   (modelo genérico, sem nome de cliente)
  clientes/_planejamento/cronograma_mensal_lobo_axia.docx/.xlsx (dois clientes reais; FORA do GitHub)
Uso: python3 pipeline/proposta_pacotes_docx.py"""
import os
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AZ, LI = RGBColor(0x00, 0x3B, 0x4C), RGBColor(0x5E, 0x6F, 0xB8)
HORA = 220
brl = lambda v: f"R$ {v:,.0f}".replace(",", ".")

PACOTES = [  # nome, processos, agências, preço mensal
    ("Bronze", 5, 3, 2150), ("Prata", 10, 6, 3500), ("Ouro", 15, 8, 5000), ("Platinum", 25, 10, 5650)]
ADDON = {  # preço marginal por pacote: processo, agência federal, agência estadual
    "Bronze": (260, 430, 350), "Prata": (210, 350, 280), "Ouro": (190, 330, 260), "Platinum": (140, 300, 240)}
MAPEAMENTO = 150  # por processo, uma vez
EXTRAS = [("Mapeamento inicial de um processo (histórico, linha do tempo e casos parecidos)", "R$ 150 por processo, uma vez"),
          ("Boletim mensal: resposta a 5 perguntas do associado", "R$ 650/mês"),
          ("Radar de Previsibilidade semanal no Bronze", "R$ 500/mês"),
          ("Fato urgente de 1 página, no mesmo dia", "R$ 450/mês"),
          ("Dossiê de empresa ou ativo avulso", "R$ 2.800")]

DOCS = {  # conteúdo completo de cada documento
    "Diretoria e mandatos": ["diretor-geral primeiro; foto, formação e minibio de cada diretor", "início, fim de mandato e ato no Diário Oficial; cadeiras vagas e substitutos",
                             "mandatos que vencem em 6 meses; superintendentes onde a agência publica", "votos, relatorias e vistas de cada diretor no tema do cliente"],
    "Raio-X do processo (1 página por processo)": ["linha do tempo sessão a sessão; etapa atual e próxima", "relator e voto de cada diretor, com fala literal e link no minuto",
                             "prazo do processo × mediana de ≥ 20 casos parecidos (com n e faixa)", "retiradas e vistas com o motivo dito na sessão; condicionantes com prazo; o que observar na próxima reunião"],
    "Temas mais votados do mês": ["ranking por tema, com contagem", "3 decisões de destaque por agência (relator, resultado, quem divergiu, link no minuto)", "relatores mais ativos; retiradas e vistas do mês"],
    "Agenda e inteligência comparativa": ["próximas pautas e quais itens tocam os processos do cliente", "casos parecidos anteriores, com o voto de cada diretor",
                             "padrões de decisão da agência", "possíveis contradições, como inferência, com as duas justificativas lado a lado"],
    "Radar de Previsibilidade (4 sinais)": ["retirada de pauta, com a frase dita na sessão e o histórico do relator", "sucessão de diretoria: mandatos vencendo, vagas, sabatinas marcadas",
                             "prazo real × esperado de cada processo", "consultas públicas abertas no setor, com o prazo para contribuir"],
    "Decisões do tema": ["o que foi decidido no mês no tema do cliente, por relator", "voto de cada diretor, justificativa e link no minuto"],
    "Calendário": ["reuniões previstas do mês seguinte e pautas já publicadas"],
    "Agências estaduais": ["atos do Diário Oficial do Estado, pautas e atas (sem voto por diretor)"],
    "Boletim mensal (5 perguntas)": ["cada pergunta respondida com decisão, voto, fala literal e link no minuto", "taxa de conferência da base"],
    "Alerta pré-pauta (1 página)": ["item na pauta, relator, como cada diretor votou em casos parecidos", "previsão como inferência, com o backtest; próximo passo"],
    "Monitoramento em 8 blocos": ["visão geral, mapeamento, prazo, agenda, agência, busca, comparativa e visão do cliente, por processo"],
    "Fato urgente (1 página)": ["o que aconteceu, por que importa, o que fazer, evidência com minuto ou ato do DOU"],
}
SEMANAS = {  # por pacote: lista de (semana, documento)
    "Bronze": [("Semana 1", "Diretoria e mandatos + Raio-X dos processos"), ("Semana 2", "Temas mais votados + atualização dos Raio-X"),
               ("Semana 3", "Agenda e inteligência comparativa"), ("Semana 4", "Decisões do tema + Calendário + Raio-X")],
    "Prata": [("Semana 1", "Radar + Diretoria e mandatos + Raio-X"), ("Semana 2", "Radar + Temas mais votados + Raio-X"),
              ("Semana 3", "Radar + Agenda e inteligência comparativa"), ("Semana 4", "Radar + Decisões do tema + Calendário"), ("Quando ocorre", "Alerta pré-pauta")],
    "Ouro": [("Semana 1", "Radar + Diretoria e mandatos + Raio-X"), ("Semana 2", "Radar + Temas mais votados + Agenda e inteligência comparativa"),
             ("Semana 3", "Radar + Raio-X"), ("Semana 4", "Radar + Calendário + Agências estaduais"), ("Mensal", "Boletim mensal (5 perguntas)"), ("Quando ocorre", "Alerta pré-pauta")],
    "Platinum": [("Semana 1", "Radar + Diretoria e mandatos + Monitoramento em 8 blocos"), ("Semana 2", "Radar + Temas mais votados + Agenda e inteligência comparativa"),
                 ("Semana 3", "Radar + Raio-X"), ("Semana 4", "Radar + Calendário + Agências estaduais"), ("Mensal", "Boletim mensal (5 perguntas)"),
                 ("Quando ocorre", "Alerta pré-pauta e Fato urgente")],
}
ARGS = [("Cobertura total das reuniões.", "Toda reunião é lida, também quando não toca no processo do cliente; dizer «nada aconteceu» é um resultado entregue, com conferência."),
        ("Capacidade reservada.", "Cada processo e cada agência ocupam um lugar fixo na rotina da semana, usem ou não esse lugar."),
        ("Conferência semanal e revisão de cada documento antes do envio.", "O trabalho de conferir não cai depois da primeira semana."),
        ("Histórico já construído.", "Reuniões desde 2018 ou 2019, conforme a agência, prontas no dia 1."),
        ("Alerta no dia, com fonte e minuto.", "Cada afirmação traz reunião, item, voto, fala literal e link para o minuto."),
        ("Comparação com fazer internamente.", "Acompanhar 10 processos em 6 agências, a 1,5 h por processo por semana, a R$ 150–220/h, custa R$ 9 a 13 mil por mês (estimativa; premissa à vista).")]


def sombrear(cel, cor):
    tc = cel._tc.get_or_add_tcPr(); s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), cor); tc.append(s)


def tabela(doc, cab, linhas, larg=None, ultima=False):
    t = doc.add_table(rows=1, cols=len(cab)); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.style = "Table Grid"
    for i, h_ in enumerate(cab):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(h_); r.bold = True; r.font.size = Pt(10); r.font.color.rgb = RGBColor(255, 255, 255); sombrear(c, "003B4C")
    for k, l in enumerate(linhas):
        row = t.add_row().cells
        for i, v in enumerate(l):
            row[i].text = ""; r = row[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(10)
            if ultima and k == len(linhas) - 1: r.bold = True; sombrear(row[i], "E6EEF5")
            elif k % 2: sombrear(row[i], "F4F7FA")
    if larg:
        for row in t.rows:
            for i, w in enumerate(larg): row.cells[i].width = Cm(w)
    doc.add_paragraph()


def h(doc, txt, n=1):
    p = doc.add_heading(txt, level=n)
    for r in p.runs: r.font.color.rgb = AZ


def par(doc, txt, b=False, i=False, tam=11, cor=None):
    p = doc.add_paragraph(); r = p.add_run(txt); r.bold = b; r.italic = i; r.font.size = Pt(tam)
    if cor: r.font.color.rgb = cor


def novo(titulo, sub):
    doc = Document(); doc.styles["Normal"].font.name = "Calibri"; doc.styles["Normal"].font.size = Pt(11)
    for s in doc.sections: s.left_margin = s.right_margin = Cm(2.2)
    doc.add_picture(f"{R}/docs/marca/grupo_nery/logo_azul.png", width=Cm(5))
    par(doc, titulo, b=True, tam=20, cor=AZ); par(doc, sub, tam=13, cor=LI)
    return doc


def conteudo_docs(doc, nomes):
    for n in nomes:
        par(doc, n, b=True, tam=11)
        for x in DOCS[n]: doc.add_paragraph(x, style="List Bullet")


# ───────────────────────── 1) documento genérico de pacotes
doc = novo("Pacotes de monitoramento regulatório IRIS", "Preço por processo e por agência, add-ons e entregas semanais · serviço Grupo Nery em PDF")
h(doc, "1. Os pacotes")
tabela(doc, ["Pacote", "Processos", "Agências", "Valor mensal", "Por processo", "Por agência"],
       [[n, p, a, brl(v), brl(v / p), brl(v / a)] for n, p, a, v in PACOTES], [2.6, 2.4, 2.4, 3, 3, 3])
par(doc, "Ouro e Platinum aceitam agências estaduais (ex.: ARTESP), com cobertura por Diário Oficial do Estado, pautas e atas, sem voto por diretor. "
         "O preço por processo cai a cada pacote, porque o cliente divide a cobertura e a rotina com mais itens.", i=True, tam=10)
h(doc, "2. Add-ons (preço de cada item a mais, conforme o pacote)")
tabela(doc, ["Add-on"] + [n for n, *_ in PACOTES],
       [["+ 1 processo monitorado"] + [brl(ADDON[n][0]) for n, *_ in PACOTES], ["+ 1 agência federal"] + [brl(ADDON[n][1]) for n, *_ in PACOTES],
        ["+ 1 agência estadual"] + [brl(ADDON[n][2]) for n, *_ in PACOTES]], [5.2, 2.7, 2.7, 2.7, 2.7])
par(doc, "Subir de pacote sempre custa menos do que somar add-ons: do Bronze para a Prata são +5 processos e +3 agências por R$ 1.350; em add-ons seriam R$ 2.590.", i=True, tam=10)
h(doc, "3. Pacotes adicionais")
tabela(doc, ["Item", "Valor"], [list(e) for e in EXTRAS], [11, 5])
h(doc, "4. O que sai em cada semana (1 documento por semana)")
for n, p, a, v in PACOTES:
    h(doc, f"{n} · {p} processos · {a} agências · {brl(v)}/mês", 2)
    tabela(doc, ["Quando", "Documento"], [list(x) for x in SEMANAS[n]], [3, 13])
h(doc, "5. O que cada documento traz")
conteudo_docs(doc, list(DOCS))
h(doc, "6. Por que o preço é este, mesmo quando o cliente não usa tudo")
par(doc, "O trabalho de montar o histórico de cada processo é feito uma vez e vem no mapeamento inicial. A mensalidade paga o que continua todas as semanas, tenha o cliente consultado ou não:")
for k, (t, x) in enumerate(ARGS, 1):
    p = doc.add_paragraph(style="List Number"); r = p.add_run(t + " "); r.bold = True; p.add_run(x)
h(doc, "7. Condições")
for x in ["Serviço mensal em PDF; início no mês seguinte à adesão; cancelamento com 30 dias de aviso.", "Fontes públicas e informações do próprio cliente, tratadas conforme a LGPD.",
          "Prazos e previsões são estimativas baseadas em casos passados, sempre com a amostra informada.", "Fatos com fonte: o serviço nunca atribui motivação a diretores."]:
    doc.add_paragraph(x, style="List Bullet")
doc.save(f"{R}/documentos/comercial/IRIS_pacotes_processos_agencias.docx")

# ───────────────────────── 2) cronograma de dois clientes (fora do git)
CL = [  # nome, pacote, processos, agências, estaduais, reuniões/mês, docs: (semana, título, componentes, horas)
    dict(nome="Lobo de Rizzo", pacote="Bronze", proc=5, ag=3, est=0, reun=24, alertas=0, boletim=False,
         agencias="ANTT, ANTAQ e ANAC (a confirmar)", map_mes1=5 * MAPEAMENTO,
         docs=[("Semana 1", "Diretoria e mandatos + Raio-X dos 5 processos", ["Diretoria e mandatos", "Raio-X do processo (1 página por processo)"], 1.0),
               ("Semana 2", "Temas mais votados + atualização dos Raio-X", ["Temas mais votados do mês", "Raio-X do processo (1 página por processo)"], 1.2),
               ("Semana 3", "Agenda e inteligência comparativa", ["Agenda e inteligência comparativa"], 1.2),
               ("Semana 4", "Decisões do tema + Calendário + Raio-X", ["Decisões do tema", "Calendário", "Raio-X do processo (1 página por processo)"], 1.2)]),
    dict(nome="Axia", pacote="Ouro", proc=15, ag=8, est=2, reun=75, alertas=4, boletim=True,
         agencias="ANEEL, ANA, ANP, ANM, ANTT, ANTAQ, ANAC e ANATEL (a ajustar pelos 15 processos) + 2 estaduais a definir", map_mes1=15 * MAPEAMENTO,
         docs=[("Semana 1", "Radar + Diretoria e mandatos das 8 agências + Raio-X dos 15 processos", ["Radar de Previsibilidade (4 sinais)", "Diretoria e mandatos", "Raio-X do processo (1 página por processo)"], 3.2),
               ("Semana 2", "Radar + Temas mais votados + Agenda e inteligência comparativa", ["Radar de Previsibilidade (4 sinais)", "Temas mais votados do mês", "Agenda e inteligência comparativa"], 3.0),
               ("Semana 3", "Radar + Raio-X dos 15 processos", ["Radar de Previsibilidade (4 sinais)", "Raio-X do processo (1 página por processo)"], 2.7),
               ("Semana 4", "Radar + Calendário + Agências estaduais", ["Radar de Previsibilidade (4 sinais)", "Calendário", "Agências estaduais"], 3.0),
               ("Mensal", "Boletim mensal (5 perguntas)", ["Boletim mensal (5 perguntas)"], 3.0)]),
]
PRECO = {n: v for n, p, a, v in PACOTES}
INFRA = {"Bronze": 30, "Ouro": 90}
for c in CL:
    mensal = PRECO[c["pacote"]] + c["est"] * ADDON[c["pacote"]][2]
    n_docs = len(c["docs"])
    horas = sum(d[3] for d in c["docs"]) + 0.5 * c["alertas"]
    ia = c["reun"] * 2.9 + n_docs * 44 + c["alertas"] * 8 + 69 * (1 + 0.3 * (c["ag"] - 1)) + 2.5 * c["ag"] + 10 * c["est"]
    c.update(mensal=mensal, horas=horas, ia=round(ia, -1), infra=INFRA[c["pacote"]], custo_h=horas * HORA)
    c["custo"] = c["custo_h"] + c["ia"] + c["infra"]; c["sobra"] = mensal - c["custo"]
    c["mes1_h"] = c["map_mes1"] / HORA; c["mes1"] = mensal + c["map_mes1"]

os.makedirs(f"{R}/clientes/_planejamento", exist_ok=True)
doc = novo("Cronograma mensal e estimativa de custos", "Lobo de Rizzo (Bronze) e Axia (Ouro) · INTERNO, não vai ao GitHub nem ao cliente")
h(doc, "1. Premissas")
for c in CL:
    par(doc, f"{c['nome']} · {c['pacote']} · {c['proc']} processos · {c['ag']} agências" + (f" + {c['est']} estaduais" if c["est"] else ""), b=True)
    par(doc, f"Agências: {c['agencias']}. Mensalidade do mês 2 em diante: {brl(c['mensal'])}. Mês 1: {brl(c['mes1'])} (inclui mapeamento inicial de {brl(c['map_mes1'])}, {c['proc']} × {brl(MAPEAMENTO)}).", tam=10)
par(doc, "Ritmo: sábado o Mac coleta (vídeos, pautas, consultas); domingo e segunda a análise e a geração; segunda e terça saem os PDFs, depois de 3 conferências (falas, números, revisor final). Fato urgente e alerta saem no mesmo dia.", i=True, tam=10)
h(doc, "2. Semana a semana")
tabela(doc, ["Semana"] + [c["nome"] for c in CL], [[w, *[next((f"{d[1]}" for d in c["docs"] if d[0] == w), "—") for c in CL]] for w in ["Semana 1", "Semana 2", "Semana 3", "Semana 4", "Mensal"]] +
       [["Quando ocorre", "—", "Alerta pré-pauta no dia em que um item entra em pauta (≈ 4 por mês)"]], [3, 6.5, 6.5])
h(doc, "3. O que cada documento traz")
for c in CL:
    h(doc, c["nome"], 2)
    for sem, tit, comps, hr in c["docs"]:
        par(doc, f"{sem}: {tit}", b=True); conteudo_docs(doc, comps)
    if c["alertas"]: par(doc, "Alerta pré-pauta (cerca de 4 por mês)", b=True); conteudo_docs(doc, ["Alerta pré-pauta (1 página)"])
h(doc, "4. Estimativa de custo real do mês (horas a R$ 220/h; IA a preço de lista da API; infraestrutura em parcela)")
tabela(doc, ["", *[c["nome"] + " (mês 2 em diante)" for c in CL]],
       [["Horas de curadoria, conferência e envio", *[f"{c['horas']:.1f} h = {brl(c['custo_h'])}" for c in CL]],
        ["IA (dupla leitura, produção, revisão, orquestração)", *[brl(c["ia"]) for c in CL]],
        ["Infraestrutura (parcela)", *[brl(c["infra"]) for c in CL]],
        ["Custo total estimado", *[brl(c["custo"]) for c in CL]],
        ["Preço mensal", *[brl(c["mensal"]) for c in CL]],
        ["Sobra", *[f"{brl(c['sobra'])} ({100 * c['sobra'] / c['mensal']:.0f}%)" for c in CL]],
        ["Mês 1: mapeamento (horas ≈ add-on)", *[f"+ {c['mes1_h']:.1f} h ≈ {brl(c['map_mes1'])}" for c in CL]]], [6, 5, 5], ultima=False)
par(doc, "As horas são premissas (revisão assistida por automação) e devem ser medidas no primeiro mês. Atualizar um processo leva cerca de 6 minutos depois do mapeamento; "
         "8 agências com 15 processos a R$ 220/h só fecham se a atualização semanal ficar nesse patamar.", i=True, tam=10)
h(doc, "5. Por que o preço é este")
for t, x in ARGS:
    p = doc.add_paragraph(style="List Number"); r = p.add_run(t + " "); r.bold = True; p.add_run(x)
doc.save(f"{R}/clientes/_planejamento/cronograma_mensal_lobo_axia.docx")

wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Custos do mês"
ws.append(["Item"] + [c["nome"] for c in CL])
for rot, f in [("Pacote", lambda c: c["pacote"]), ("Processos", lambda c: c["proc"]), ("Agências federais", lambda c: c["ag"]), ("Estaduais", lambda c: c["est"]),
               ("Mensalidade (mês 2+)", lambda c: c["mensal"]), ("Mapeamento inicial (mês 1)", lambda c: c["map_mes1"]), ("Horas/mês", lambda c: round(c["horas"], 1)),
               ("Custo de horas", lambda c: round(c["custo_h"])), ("IA", lambda c: c["ia"]), ("Infraestrutura", lambda c: c["infra"]), ("Custo total", lambda c: round(c["custo"])),
               ("Sobra", lambda c: round(c["sobra"]))]:
    ws.append([rot] + [f(c) for c in CL])
ws2 = wb.create_sheet("Documentos por semana"); ws2.append(["Cliente", "Quando", "Documento", "Horas"])
for c in CL:
    for sem, tit, comps, hr in c["docs"]: ws2.append([c["nome"], sem, tit, hr])
    if c["alertas"]: ws2.append([c["nome"], "Quando ocorre", "Alerta pré-pauta (≈ 4 por mês)", 0.5 * c["alertas"]])
for w in (ws, ws2):
    for cel in w[1]: cel.font = Font(bold=True, color="FFFFFF"); cel.fill = PatternFill("solid", fgColor="003B4C")
    for col in "ABCD": w.column_dimensions[col].width = 38
wb.save(f"{R}/clientes/_planejamento/cronograma_mensal_lobo_axia.xlsx")
for c in CL: print(f"{c['nome']:14} {c['pacote']:6} mensal {brl(c['mensal'])} | horas {c['horas']:.1f} = {brl(c['custo_h'])} | IA {brl(c['ia'])} | infra {brl(c['infra'])} | custo {brl(c['custo'])} | sobra {brl(c['sobra'])} ({100 * c['sobra'] / c['mensal']:.0f}%) | mês 1 {brl(c['mes1'])}")
