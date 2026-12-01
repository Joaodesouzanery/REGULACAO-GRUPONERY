"""Proposta de SERVIÇO Grupo Nery × IRIS (cotas de associação), em DOCX: 1 documento por semana, documentos por cota
(cotas maiores herdam os das menores), preço por documento, composição de custo (execução técnica R$ 220/h + ferramentas
a preço de lista + IA medida) e taxa de gestão. Serviço entregue em PDF — não é produto/licença.
Uso: python3 pipeline/proposta_iris_docx.py  → documentos/comercial/IRIS_servico_monitoramento_cotas.docx"""
import os
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AZ, LI, OURO = RGBColor(0x00, 0x3B, 0x4C), RGBColor(0x5E, 0x6F, 0xB8), RGBColor(0x9A, 0x7B, 0x2C)
HORA, USD = 220, 5.50
brl = lambda v: f"R$ {v:,.0f}".replace(",", ".")

# Infraestrutura do serviço (preço de lista mensal), usada por todos os associados atendidos
FERR = [("Hospedagem e geração dos relatórios (Vercel Pro)", 20, "US$"),
        ("Transcrição por áudio de reuniões sem legenda (Whisper, processamento local: energia e equipamento)", 180, "R$"),
        ("Armazenamento e cópia de segurança do acervo de documentos (Google One 2 TB)", 35, "R$"),
        ("Armazenamento de objetos para vídeos, transcrições e base de decisões", 25, "US$")]
FERR_BRL = [(n, v * USD if m == "US$" else v) for n, v, m in FERR]
TOTAL_FERR = sum(v for _, v in FERR_BRL)
ASSOC = 10  # associados atendidos considerados para dividir a infraestrutura

AG_TXT = "ANEEL, ANP, ANM, ANTT, ANTAQ (federais) e ARTESP (estadual: Diário Oficial do Estado, pautas e atas)"
COTAS = [
    dict(nome="Apoiador", valor=5000, total=1330, publico="Escritórios", ag=1, proc=0, peso=0.5, tokens_m=2.5,
         docs=[("Semana 1", "Diretoria e mandatos da agência de interesse", "quem decide, fim de mandato, vagas, substitutos, ato no Diário Oficial"),
               ("Semana 2", "Temas mais votados do mês", "contagem por tema e 3 decisões de destaque com link no minuto"),
               ("Semana 3", "Decisões do mês no tema do associado", "1 página com cada decisão, relator e resultado"),
               ("Semana 4", "Agenda do mês seguinte", "reuniões previstas e pautas publicadas")],
         nota="Cota de entrada para trazer associados ao IRIS: serviço praticamente a preço de custo, com taxa de gestão mínima. Versão reduzida possível (3 documentos/mês), com piso de R$ 1.000."),
    dict(nome="Bronze", valor=10000, total=2150, publico="Escritórios", ag=1, proc=1, peso=0.7, tokens_m=4,
         docs=[("Semana 1", "Diretoria e mandatos + Raio-X do processo", "linha do tempo, etapa atual, relator, prazo esperado × 20 casos parecidos"),
               ("Semana 2", "Temas mais votados + atualização do Raio-X", "o que a diretoria decidiu e o que mudou no processo"),
               ("Semana 3", "Agenda e inteligência comparativa", "próximas pautas e como a diretoria decidiu casos parecidos"),
               ("Semana 4", "Decisões do tema + calendário + Raio-X", "fechamento do mês")], nota=""),
    dict(nome="Prata", valor=20000, total=3500, publico="Associações", ag=2, proc=1, peso=0.9, tokens_m=6,
         docs=[("Semana 1", "Radar de Previsibilidade + diretoria das 2 agências", "4 sinais: retirada de pauta, sucessão de diretoria, prazo real × esperado, consultas públicas"),
               ("Semana 2", "Radar + temas mais votados + Raio-X", ""),
               ("Semana 3", "Radar + agenda e inteligência comparativa", ""),
               ("Semana 4", "Radar + decisões do tema + calendário", "")],
         extra="Alerta pré-pauta (1 página) no dia em que um item do associado entra em pauta", nota="Inclui todo o conteúdo do Bronze, distribuído nos 4 documentos, para 2 agências."),
    dict(nome="Ouro", valor=30000, total=5000, publico="Empresas privadas", ag=3, proc=3, peso=1.1, tokens_m=9,
         docs=[("Semana 1", "Radar + diretoria das 3 agências + Raio-X dos 3 processos", ""),
               ("Semana 2", "Radar + temas mais votados + agenda e inteligência comparativa", ""),
               ("Semana 3", "Radar + Raio-X dos 3 processos", ""),
               ("Semana 4", "Radar + calendário", ""),
               ("Mensal", "Boletim mensal: respostas a 5 perguntas do associado", "cada resposta com fala literal e link no minuto")],
         extra="Alerta pré-pauta no mesmo dia", nota="Inclui todo o conteúdo do Prata, para 3 agências e 3 processos."),
    dict(nome="Platinum", valor=45000, total=5250, publico="Empresas privadas", ag=5, proc=5, peso=1.2, tokens_m=10,
         docs=[("Semana 1", "Radar + diretoria das 5 agências", ""),
               ("Semana 2", "Radar + temas mais votados + inteligência comparativa", ""),
               ("Semana 3", "Radar + Raio-X dos 5 processos", ""),
               ("Semana 4", "Radar + calendário", ""),
               ("Mensal", "Boletim mensal (5 perguntas)", ""),
               ("Mensal", "Monitoramento em 8 blocos dos processos", "visão geral, mapeamento, prazo, agenda, agência, busca, comparativa, visão do cliente")],
         extra="Fato urgente (1 página) no mesmo dia + alerta pré-pauta", nota="Inclui todo o conteúdo do Ouro, para até 5 agências e 5 processos."),
]
PRECO = {"Opus 5.5": dict(inp=4.0, out=20.0, cache=0.20), "Sonnet 5.5": dict(inp=2.0, out=10.0, cache=0.10)}  # US$ por milhão de tokens (preço de lista)
REUN_AG = 8  # reuniões de diretoria lidas por agência por mês (média)
def etapas(c):
    """(etapa, modelo, quantidade, tokens de entrada, de cache, de saída por unidade) — base medida nos lotes reais (~56 mil tokens por reunião)"""
    R = REUN_AG * c["ag"]
    return [("1ª leitura e extração das reuniões", "Sonnet 5.5", R, 48_000, 0, 8_000),
            ("2ª leitura independente (dupla checagem dos votos)", "Opus 5.5", R, 48_000, 0, 8_000),
            ("Produção de cada documento (redação e montagem)", "Opus 5.5", c["n_docs"], 400_000, 3_400_000, 200_000),
            ("Revisão final em esforço máximo de cada documento", "Opus 5.5", c["n_docs"], 150_000, 800_000, 50_000),
            ("Conferência cega por amostra (por agência)", "Sonnet 5.5", c["ag"], 130_000, 0, 20_000),
            ("Orquestração mensal (indexação, comparação das leituras, checagens)", "Opus 5.5", 1 + 0.3 * (c["ag"] - 1), 800_000, 6_800_000, 400_000)]
def custo_ia(c):
    linhas, tot = [], 0
    for nome, mod, q, i, k, o in etapas(c):
        p = PRECO[mod]; usd = q * (i * p["inp"] + k * p["cache"] + o * p["out"]) / 1e6; tot += usd
        linhas.append([nome, mod, f"{q:g}", f"{q * (i + k + o) / 1e6:.2f} M", f"US$ {usd:.2f}"])
    return linhas, tot
for c in COTAS:
    c["n_docs"] = len(c["docs"])
    c["ia_linhas"], c["ia_usd"] = custo_ia(c)
    c["c_ia"] = round(c["ia_usd"] * USD / 10) * 10
    c["tokens_m"] = sum(float(l[3].split()[0]) for l in c["ia_linhas"])
    c["c_ferr"] = round(TOTAL_FERR / ASSOC * c["peso"] / 10) * 10
    c["gestao"] = round(c["total"] * 0.10 / 10) * 10
    c["c_exec"] = c["total"] - c["gestao"] - c["c_ferr"] - c["c_ia"]
    assert c["c_exec"] > 0, c["nome"]
    c["horas"] = c["c_exec"] / HORA


def sombrear(cel, cor):
    tc = cel._tc.get_or_add_tcPr(); s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), cor); tc.append(s)


def tabela(doc, cab, linhas, larg=None, destaque_ultima=False):
    t = doc.add_table(rows=1, cols=len(cab)); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.style = "Table Grid"
    for i, h_ in enumerate(cab):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(h_); r.bold = True; r.font.size = Pt(10); r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF); sombrear(c, "003B4C")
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


def h(doc, txt, n=1):
    p = doc.add_heading(txt, level=n)
    for r in p.runs: r.font.color.rgb = AZ


def par(doc, txt, b=False, i=False, tam=11, cor=None):
    p = doc.add_paragraph(); r = p.add_run(txt); r.bold = b; r.italic = i; r.font.size = Pt(tam)
    if cor: r.font.color.rgb = cor


doc = Document(); doc.styles["Normal"].font.name = "Calibri"; doc.styles["Normal"].font.size = Pt(11)
for s in doc.sections: s.left_margin = s.right_margin = Cm(2.2)
doc.add_picture(f"{R}/docs/marca/grupo_nery/logo_azul.png", width=Cm(5))
par(doc, "Serviço de Monitoramento Regulatório para as cotas de associação IRIS", b=True, tam=20, cor=AZ)
par(doc, "Proposta de serviço do Grupo Nery: um documento em PDF por semana, por cota", tam=13, cor=LI)
par(doc, f"Agências: {AG_TXT}.")

h(doc, "1. O que é o serviço")
par(doc, "Serviço contínuo do Grupo Nery para os associados do IRIS. Acompanhamos as reuniões públicas das diretorias, registramos o voto de cada diretor e entregamos, "
         "toda semana, um documento em PDF. Cada afirmação traz fonte: reunião, item, voto, fala literal e link para o minuto do vídeo.")
tabela(doc, ["Camada", "O que entrega"], [["Monitorar", "Reuniões, pautas, calendário, mandatos e decisões"], ["Analisar", "Histórico de votos, prazos de casos parecidos, quem decide e como"],
                                           ["Antecipar", "Próximos passos, prazo provável e sinais de risco"]], [4, 12])

h(doc, "2. Resumo por cota")
tabela(doc, ["Cota", "Valor mensal", "Público", "Documentos no mês", "Serviço Grupo Nery", "Por documento", "% da cota"],
       [[c["nome"], brl(c["valor"]), c["publico"], str(c["n_docs"]), brl(c["total"]), brl(c["total"] / c["n_docs"]), f"{100 * c['total'] / c['valor']:.1f}%"] for c in COTAS],
       [2.2, 2.4, 2.8, 2.2, 2.6, 2.4, 1.6])
par(doc, "Cada cota inclui os documentos das cotas anteriores, reunidos nas entregas semanais. O restante de cada cota fica com o IRIS para os benefícios da associação.", i=True, tam=10)

for k, c in enumerate(COTAS, 1):
    h(doc, f"3.{k} Cota {c['nome']} · {brl(c['valor'])}/mês · {c['ag']} agência(s)" + (f" · {c['proc']} processo(s)" if c["proc"] else ""), 2)
    if c["nota"]: par(doc, c["nota"], i=True, tam=10, cor=OURO)
    tabela(doc, ["Quando", "Documento (PDF)", "O que traz"], [[a, b, d or "—"] for a, b, d in c["docs"]], [2.3, 6.5, 7.2])
    if c.get("extra"): par(doc, "Além dos documentos: " + c["extra"] + ".", tam=10)
    tabela(doc, ["Componente", "Base de cálculo", "Valor"],
           [["Execução técnica do serviço", f"{c['horas']:.1f} h × {brl(HORA)}/h: processamento das reuniões, conferência e produção dos documentos", brl(c["c_exec"])],
            ["Infraestrutura do serviço", f"parcela do custo mensal de {brl(TOTAL_FERR)} (seção 5)", brl(c["c_ferr"])],
            ["Inteligência artificial (créditos da API Anthropic)", f"≈ {c['tokens_m']:.0f} milhões de tokens/mês: dupla leitura das reuniões, produção e revisão dos documentos, conferência (detalhe abaixo)", brl(c["c_ia"])],
            ["Taxa de gestão Grupo Nery", "coordenação, qualidade e responsabilidade técnica (10%)", brl(c["gestao"])],
            ["Total do serviço", f"{c['n_docs']} documentos · {brl(c['total'] / c['n_docs'])} por documento", brl(c["total"])]], [4.5, 8.5, 3], destaque_ultima=True)
    par(doc, "Como chegamos ao custo de IA desta cota (preço de lista da API Anthropic):", b=True, tam=10)
    tabela(doc, ["Etapa", "Modelo", "Qtd./mês", "Tokens", "Custo"], c["ia_linhas"] + [["Total", "", "", f"{c['tokens_m']:.0f} M", f"US$ {c['ia_usd']:.2f} ≈ {brl(c['c_ia'])}"]], [6.5, 2.3, 1.8, 2.2, 3.2], destaque_ultima=True)

h(doc, "4. Monitoramento em 8 blocos: o que entra no documento")
tabela(doc, ["Bloco", "No documento", "Observação"],
       [["1. Visão geral", "Processos, status, tempo e alertas", "Andamento interno (SEI) quando informado pelo associado"],
        ["2. Mapeamento", "Linha do tempo de sessões, decisões e relator", "Etapas internas anteriores à diretoria: idem"],
        ["3. Prazo", "Mediana de ≥ 20 casos parecidos e posição do processo", "Estimativa, com a amostra informada"],
        ["4. Agenda", "Calendário, pauta e ligação reunião × processo", "Enviado no dia em que a pauta sai"],
        ["5. Agência", "Diretores e superintendentes: foto, mandato, currículo, atuação", "—"],
        ["6. Busca", "Consultas ao banco histórico (desde 2018) sob demanda, em anexo", "—"],
        ["7. Comparativa", "Casos semelhantes, padrões e possíveis contradições", "Contradição apresentada como inferência, com as duas justificativas"],
        ["8. Visão do cliente", "Página-resumo: processos, marcos, prazo, responsáveis, ações", "—"]], [3.2, 7.3, 5.5])

h(doc, "5. Infraestrutura do serviço (custo mensal de referência)")
tabela(doc, ["Item", "Preço de lista", "Em reais"], [[n, (f"US$ {v:g}" if m == "US$" else brl(v)), brl(vb)] for (n, v, m), (_, vb) in zip(FERR, FERR_BRL)] + [["Total mensal", "", brl(TOTAL_FERR)]], [10, 3, 3], destaque_ultima=True)
par(doc, f"Câmbio de referência US$ 1 = R$ {USD:.2f}. A infraestrutura atende todos os associados; cada cota responde por uma parcela proporcional ao volume (agências e processos). "
         "Todo o uso de modelos de IA está na linha de IA de cada cota (créditos da API), não aqui.", i=True, tam=10)

h(doc, "6. Preços da API Anthropic usados no cálculo")
tabela(doc, ["Modelo", "Entrada", "Cache (leitura)", "Saída"], [[m, f"US$ {p['inp']:g}", f"US$ {p['cache']:g}", f"US$ {p['out']:g}"] for m, p in PRECO.items()], [4, 3.5, 3.5, 3.5])
par(doc, "Valores por milhão de tokens. Base medida nos lotes reais do serviço: cerca de 56 mil tokens por reunião lida. "
         "O gasto efetivo é comprovável todo mês pelo relatório de uso e custo do Console da Anthropic (chave de API própria do serviço). "
         "O envio dos documentos usa o e-mail já existente do Grupo Nery, sem custo adicional.", i=True, tam=10)

h(doc, "7. Condições")
for x in ["Serviço mensal em PDF, iniciado no mês seguinte à adesão; cancelamento com 30 dias de aviso.",
          "Fontes públicas (reuniões gravadas, pautas, Diário Oficial) e informações do próprio associado, tratadas conforme a LGPD.",
          "Prazos e previsões são estimativas baseadas em casos passados, sempre com a amostra informada.",
          "Fatos com fonte: o serviço nunca atribui motivação a diretores.",
          "ARTESP: cobertura por Diário Oficial do Estado, pautas e atas (sem vídeo das reuniões e, portanto, sem perfil de voto por diretor)."]:
    doc.add_paragraph(x, style="List Bullet")
out = f"{R}/documentos/comercial/IRIS_servico_monitoramento_cotas.docx"; doc.save(out)
for c in COTAS: print(f"{c['nome']:9} docs {c['n_docs']} exec {c['horas']:.1f}h {brl(c['c_exec'])} infra {brl(c['c_ferr'])} IA {brl(c['c_ia'])} gestão {brl(c['gestao'])} = {brl(c['total'])} ({brl(c['total'] / c['n_docs'])}/doc)")
print(out, "infra/mês", brl(TOTAL_FERR))
