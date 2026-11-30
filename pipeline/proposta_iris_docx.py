"""Gera a proposta de serviço Grupo Nery × IRIS (cotas de associação) em DOCX:
entregas por cota (semana a semana), composição de custo (horas de analista R$ 220/h + ferramentas + IA) e taxa de gestão do Grupo Nery.
Uso: python3 pipeline/proposta_iris_docx.py  → documentos/comercial/IRIS_servico_monitoramento_cotas.docx
Todos os valores são estimativas de custo do SERVIÇO prestado pelo Grupo Nery (não é produto/licença)."""
import os
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AZ, LI, OURO = RGBColor(0x00, 0x3B, 0x4C), RGBColor(0x5E, 0x6F, 0xB8), RGBColor(0x9A, 0x7B, 0x2C)
HORA = 220; USD = 5.50
brl = lambda v: f"R$ {v:,.0f}".replace(",", ".")

# Ferramentas (preço de lista mensal) — base compartilhada por todos os clientes do serviço
FERR = [
    ("Modelo de IA (Anthropic Claude, plano Max + uso de API para lotes)", 200 + 150, "US$"),
    ("Banco de dados e painel com login por cliente (Supabase Team)", 599, "US$"),
    ("Hospedagem dos painéis e relatórios (Vercel Pro)", 20, "US$"),
    ("Transcrição por áudio de reuniões sem legenda (Whisper, processamento local: energia e equipamento)", 180, "R$"),
    ("E-mail transacional dos alertas e domínio (Resend/Workspace)", 40, "US$"),
    ("Armazenamento e cópia de segurança do acervo (vídeos, transcrições, base)", 25, "US$"),
]
FERR_BRL = [(n, v * USD if m == "US$" else v) for n, v, m in FERR]
TOTAL_FERR = sum(v for _, v in FERR_BRL)
CLIENTES_BASE = 10  # rateio da infraestrutura entre os associados atendidos

# Cotas: valor, alvo total Grupo Nery, horas, peso do rateio, tokens (estimativa mensal), entregas
COTAS = [
    dict(nome="Apoiador", valor=5000, publico="Escritórios", horas=3, rateio=0.55, tokens_m=2.5, gestao=None,
         produtos=["Monitoramento dos mandatos de 1 agência de interesse (mensal)", "Mapeamento dos temas e relatórios macro decididos pela diretoria de 1 agência federal"],
         semanas=["Mandatos da diretoria da agência escolhida: quem está, fim de mandato, vagas, substitutos, ato no Diário Oficial",
                  "Temas que a diretoria mais votou no mês (contagem por tema, com 3 decisões de destaque e link no minuto)",
                  "Resumo das decisões do mês no tema principal do associado (1 página)",
                  "Calendário do mês seguinte: reuniões previstas e pautas publicadas"],
         nota="Cota de entrada, desenhada para trazer associados ao IRIS: a taxa de gestão do Grupo Nery é mínima e o serviço é praticamente a preço de custo. Versão reduzida possível (3 entregas/mês, sem o item da semana 3), com piso de R$ 1.000 para o Grupo Nery."),
    dict(nome="Bronze", valor=10000, publico="Escritórios", horas=5.5, rateio=0.75, tokens_m=5, gestao=None,
         produtos=["Tudo do Apoiador", "Raio-X de 1 processo na agência de interesse (atualização semanal)", "Agenda e inteligência comparativa (mensal)"],
         semanas=["Mandatos + Raio-X do processo (linha do tempo, etapa atual, relator, prazo esperado × 20 casos parecidos)",
                  "Temas mais votados + atualização do Raio-X",
                  "Agenda e inteligência comparativa: próximas pautas e como a diretoria decidiu casos parecidos",
                  "Calendário + atualização do Raio-X"], nota=""),
    dict(nome="Prata", valor=20000, publico="Associações", horas=10, rateio=1.0, tokens_m=8, gestao=None,
         produtos=["Tudo do Bronze, em até 2 agências", "Radar de Previsibilidade semanal (4 sinais: retirada de pauta, sucessão de diretoria, prazo real × esperado, consultas públicas)", "Alerta pré-pauta no dia em que a pauta sai"],
         semanas=["Radar + mandatos das 2 agências + Raio-X", "Radar + temas mais votados + Raio-X", "Radar + agenda comparativa", "Radar + calendário + Raio-X"],
         nota="A partir desta cota: o mesmo conjunto do Bronze, em versão mais enxuta por agência, para caber 2 agências."),
    dict(nome="Ouro", valor=30000, publico="Empresas privadas", horas=16, rateio=1.3, tokens_m=12, gestao=None,
         produtos=["Tudo do Prata, em até 3 agências e 3 processos", "Boletim mensal respondendo 5 perguntas do associado, com evidência (fala literal e link no minuto)"],
         semanas=["Radar + Raio-X dos 3 processos", "Radar + temas mais votados + agenda comparativa", "Radar + Raio-X", "Boletim mensal (5 perguntas) + calendário"], nota=""),
    dict(nome="Platinum", valor=45000, publico="Empresas privadas", horas=22, rateio=1.6, tokens_m=18, gestao=None,
         produtos=["Tudo do Ouro, em até 5 agências", "Monitoramento em 8 blocos de até 5 processos (visão geral, mapeamento, prazo, agenda, agência, busca, comparativa, visão do cliente)",
                   "Painel do cliente com login", "Fato urgente no mesmo dia (1 página)"],
         semanas=["8 blocos (atualização) + Radar", "Radar + Raio-X + agenda comparativa", "8 blocos (atualização) + Radar", "Boletim mensal (5 perguntas) + calendário + 8 blocos"], nota=""),
]
ALVO = {"Apoiador": 1330, "Bronze": 2150, "Prata": 3500, "Ouro": 5500, "Platinum": 7500}
PRECO_TOKEN = 15 / 1e6 * USD * 0.6 + 3 / 1e6 * USD * 0.4  # mistura saída/entrada (R$ por token, modelo intermediário)
for c in COTAS:
    c["c_horas"] = round(c["horas"] * HORA)
    c["c_ferr"] = round(TOTAL_FERR / CLIENTES_BASE * c["rateio"] / 10) * 10
    c["c_ia"] = round(c["tokens_m"] * 1e6 * PRECO_TOKEN / 10) * 10
    c["custo"] = c["c_horas"] + c["c_ferr"] + c["c_ia"]
    c["gestao"] = ALVO[c["nome"]] - c["custo"]
    c["total"] = ALVO[c["nome"]]


def sombrear(cel, cor):
    tc = cel._tc.get_or_add_tcPr(); s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), cor); tc.append(s)


def tabela(doc, cab, linhas, larg=None, destaque_ultima=False):
    t = doc.add_table(rows=1, cols=len(cab)); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.style = "Table Grid"
    for i, h in enumerate(cab):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(10); r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF); sombrear(c, "003B4C")
    for k, l in enumerate(linhas):
        row = t.add_row().cells
        for i, v in enumerate(l):
            row[i].text = ""; r = row[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(10)
            if destaque_ultima and k == len(linhas) - 1: r.bold = True; sombrear(row[i], "E6EEF5")
            elif k % 2: sombrear(row[i], "F4F7FA")
    if larg:
        for row in t.rows:
            for i, w in enumerate(larg): row.cells[i].width = Cm(w)
    doc.add_paragraph()
    return t


def h(doc, txt, n=1):
    p = doc.add_heading(txt, level=n)
    for r in p.runs: r.font.color.rgb = AZ
    return p


def par(doc, txt, b=False, i=False, tam=11, cor=None):
    p = doc.add_paragraph(); r = p.add_run(txt); r.bold = b; r.italic = i; r.font.size = Pt(tam)
    if cor: r.font.color.rgb = cor
    return p


doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
for s in doc.sections: s.left_margin = s.right_margin = Cm(2.2)
doc.add_picture(f"{R}/docs/marca/grupo_nery/logo_azul.png", width=Cm(5))
p = par(doc, "Serviço de Monitoramento Regulatório para as cotas de associação IRIS", b=True, tam=20, cor=AZ)
par(doc, "Proposta de serviço do Grupo Nery: entregas por cota, semana a semana, e composição de custos", tam=13, cor=LI)
par(doc, "Agências cobertas: ANEEL, ANP, ANM, ANTT, ANTAQ (federais) e ARTESP (estadual, por Diário Oficial e pautas). Também disponíveis: ANA, ANAC, ANVISA, ANS e ANATEL.", tam=11)

h(doc, "1. O que é o serviço")
par(doc, "Um serviço contínuo prestado pelo Grupo Nery aos associados do IRIS: acompanhamos as reuniões públicas das diretorias das agências reguladoras, "
         "registramos o voto de cada diretor e transformamos isso em entregas semanais. Cada afirmação vem com fonte: reunião, item, voto, fala literal e link para o minuto do vídeo. "
         "Não é um software vendido: é trabalho de analistas regulatórios do Grupo Nery apoiado por ferramentas próprias.")
tabela(doc, ["Camada", "O que entrega"], [["Monitorar", "Reuniões, pautas, calendário, mandatos, movimentações dos processos"],
                                           ["Analisar", "Histórico de votos, prazos de casos parecidos, quem decide e como decide"],
                                           ["Antecipar", "Próximos passos, prazo provável, sinais de risco (retirada, sucessão, consulta pública)"]], [4, 12])

h(doc, "2. Resumo por cota")
tabela(doc, ["Cota", "Valor mensal IRIS", "Público", "Serviço Grupo Nery (custo + gestão)", "% da cota"],
       [[c["nome"], brl(c["valor"]), c["publico"], brl(c["total"]), f"{100 * c['total'] / c['valor']:.0f}%"] for c in COTAS], [2.6, 3, 3.2, 4.5, 2])
par(doc, "O restante de cada cota permanece com o IRIS para os benefícios próprios da associação (painéis, capacitação, eventos, IRIS News).", i=True, tam=10)

for c in COTAS:
    h(doc, f"3.{COTAS.index(c) + 1} Cota {c['nome']} · {brl(c['valor'])}/mês", 2)
    par(doc, "Produtos:", b=True)
    for x in c["produtos"]: doc.add_paragraph(x, style="List Bullet")
    par(doc, "Entregas do mês:", b=True)
    tabela(doc, ["Semana", "Entrega"], [[f"Semana {k + 1}", s] for k, s in enumerate(c["semanas"])], [2.5, 13.5])
    par(doc, "Composição do custo mensal do serviço:", b=True)
    tabela(doc, ["Componente", "Base de cálculo", "Valor"],
           [["Analista regulatório", f"{c['horas']:g} h × {brl(HORA)}/h (curadoria, conferência, redação, revisão)", brl(c["c_horas"])],
            ["Ferramentas e infraestrutura (rateio)", f"parcela do custo mensal de {brl(TOTAL_FERR)} entre os associados", brl(c["c_ferr"])],
            ["Inteligência artificial (tokens)", f"≈ {c['tokens_m']:g} milhões de tokens/mês (leitura das reuniões, extração, conferência)", brl(c["c_ia"])],
            ["Subtotal de custo", "", brl(c["custo"])],
            ["Taxa de gestão Grupo Nery", "coordenação, qualidade e responsabilidade técnica", brl(c["gestao"])],
            ["Total do serviço", "", brl(c["total"])]], [5, 8, 3], destaque_ultima=True)
    if c["nota"]: par(doc, c["nota"], i=True, tam=10, cor=OURO)

h(doc, "4. Ferramentas e infraestrutura (custo mensal de referência)")
tabela(doc, ["Item", "Preço de lista", "Em reais"], [[n, (f"US$ {v:g}" if m == "US$" else brl(v)), brl(vb)] for (n, v, m), (_, vb) in zip(FERR, FERR_BRL)] + [["Total mensal", "", brl(TOTAL_FERR)]], [10, 3, 3], destaque_ultima=True)
par(doc, f"Câmbio de referência: US$ 1 = R$ {USD:.2f}. Rateio considerando {CLIENTES_BASE} associados atendidos; cotas maiores recebem peso maior (mais agências e processos). "
         "Tokens estimados pelo volume de reuniões lidas e conferidas por mês em cada cota.", i=True, tam=10)

h(doc, "5. Tudo o que o Grupo Nery já entrega (catálogo)")
CAT = [["Mandatos e diretorias", "Quem está, fim de mandato, vagas, substitutos, ato no DOU (12 agências)"],
       ["Temas mais votados", "Contagem por tema e decisões de destaque com link no minuto"],
       ["Raio-X de processo", "Linha do tempo, etapa atual, prazo esperado × 20 casos parecidos"],
       ["Agenda e inteligência comparativa", "Próximas pautas, precedentes e possíveis contradições"],
       ["Radar de Previsibilidade", "Retirada de pauta, sucessão de diretoria, prazo real × esperado, consultas públicas"],
       ["Alerta pré-pauta e fato urgente", "No mesmo dia em que a pauta sai ou o fato acontece"],
       ["Boletim mensal", "Respostas a 5 perguntas do associado, com evidência"],
       ["Monitoramento em 8 blocos", "Visão geral, mapeamento, prazo, agenda, agência, busca, comparativa, visão do cliente"],
       ["Dossiê de empresa ou ativo", "Tudo o que a diretoria decidiu sobre uma empresa, terminal ou concessão"],
       ["Painel do cliente", "Painel com login, alertas e histórico"],
       ["Base histórica", "Reuniões desde 2018, votos por diretor, conferência de qualidade por amostra"]]
tabela(doc, ["Entrega", "O que traz"], CAT, [5, 11])

h(doc, "6. Condições")
for x in ["Serviço mensal, com início no mês seguinte à adesão do associado; cancelamento com 30 dias de aviso.",
          "Fontes públicas (reuniões gravadas, pautas, Diário Oficial) e informações enviadas pelo próprio associado; dados do associado tratados conforme a LGPD.",
          "Prazos e previsões são estimativas baseadas em casos passados, sempre com a amostra informada.",
          "Fatos com fonte: o serviço nunca atribui motivação a diretores.",
          "ARTESP: cobertura por Diário Oficial do Estado e pautas publicadas (sem vídeo das reuniões)."]:
    doc.add_paragraph(x, style="List Bullet")
out = f"{R}/documentos/comercial/IRIS_servico_monitoramento_cotas.docx"
doc.save(out)
for c in COTAS: print(c["nome"], c["horas"], "h", brl(c["c_horas"]), brl(c["c_ferr"]), brl(c["c_ia"]), "custo", brl(c["custo"]), "gestão", brl(c["gestao"]), "total", brl(c["total"]))
print(out, "ferramentas/mês", brl(TOTAL_FERR))
