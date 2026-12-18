#!/usr/bin/env python3
"""Tabela única de planos (cotas), documentos e valores → docs/PLANOS_E_DOCUMENTOS.md e .xlsx.

Lê PACOTES, ADDON, MAPEAMENTO, EXTRAS, DOCS e SEMANAS de pipeline/proposta_pacotes_docx.py SEM importá-lo
(o módulo gera arquivos ao ser importado): usa ast.literal_eval nas atribuições. Assim a tabela nunca diverge do gerador.
Uso: python3 pipeline/tabela_planos.py
"""
import ast, os, re, datetime
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
fonte = open("pipeline/proposta_pacotes_docx.py", encoding="utf-8").read()
K = {}
for n in ast.parse(fonte).body:
    if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ("PACOTES", "ADDON", "MAPEAMENTO", "EXTRAS", "DOCS", "SEMANAS"):
        K[n.targets[0].id] = ast.literal_eval(n.value)
PACOTES, ADDON, MAPEAMENTO, EXTRAS, DOCS, SEMANAS = (K[k] for k in ("PACOTES", "ADDON", "MAPEAMENTO", "EXTRAS", "DOCS", "SEMANAS"))
brl = lambda v: "R$ " + f"{v:,.0f}".replace(",", ".")

# gerador e estado de cada documento: espelho de docs/PRODUTO_COTAS_DOCUMENTOS.md (matriz documento × cota)
GER = {"Diretoria e mandatos": ("relatorio_diretoria.py", "pronto"),
       "Raio-X": ("monitoramento.py raio_x", "pronto"),
       "Temas mais votados": ("temas_mes.py", "pronto"),
       "Agenda e inteligência comparativa": ("agenda_comparativa.py", "pronto"),
       "Decisões do tema": ("pacote_votos.py", "a portar para design.py"),
       "Calendário": ("radar.py / calendário", "pronto"),
       "Radar": ("radar.py", "a portar (1 → 7 páginas)"),
       "Alerta pré-pauta": ("alerta_pauta.py", "a portar (Diretor-Geral primeiro)"),
       "Agências estaduais": ("a criar", "a criar (ARTESP: 7 mandatos, sem coleta)"),
       "Boletim mensal": ("boletim.py", "pronto"),
       "Monitoramento em 8 blocos": ("monitor_8blocos.py", "a portar"),
       "Fato urgente": ("skill fato-urgente", "pronto (manual)")}
def chave(item):
    for k in GER:
        if item.lower().startswith(k.lower()) or k.lower() in item.lower(): return k
    return None
def docs_da_semana(txt):
    return [x.strip() for x in re.split(r"\s\+\s", txt) if x.strip()]

def atualizacoes(nome):
    """documentos distintos por mês (cada «+» de cada semana conta 1) e por tipo."""
    tot, por = 0, {}
    for quando, txt in SEMANAS[nome]:
        if quando == "Quando ocorre": continue
        for d in docs_da_semana(txt):
            tot += 1; k = chave(d) or d; por[k] = por.get(k, 0) + 1
    return tot, por

linhas_md = [f"# Planos (cotas), documentos e valores", "",
             f"Gerado por `python3 pipeline/tabela_planos.py` em {datetime.date.today():%d/%m/%Y}, a partir de `pipeline/proposta_pacotes_docx.py` (PACOTES, ADDON, EXTRAS, DOCS, SEMANAS) e `docs/PRODUTO_COTAS_DOCUMENTOS.md`.",
             "Valores: **cotas Bronze/Prata/Ouro/Platinum** (decisão do usuário em 18/12/2026). As tabelas «Monitor/Inteligência/Estratégico» (`documentos/comercial/precos.md`) e «Essencial/Profissional/Completo» (`documentos/produto/modelo_comercial.md`) ficam como histórico.", "",
             "## 1. Os planos", "", "| Plano | Processos | Agências | Valor mensal | Por processo | Por agência | Mapeamento inicial (mês 1) | Documentos por mês* |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
for n, p, a, v in PACOTES:
    linhas_md.append(f"| **{n}** | {p} | {a} | {brl(v)} | {brl(v/p)} | {brl(v/a)} | {brl(p*MAPEAMENTO)} ({p} × {brl(MAPEAMENTO)}) | {atualizacoes(n)[0]} |")
linhas_md += ["", "\\* Conta cada documento de cada semana (Radar semanal, por exemplo, conta 4); o boletim e o alerta pré-pauta (≈ 4 por mês quando ocorre) ficam à parte. Ouro e Platinum aceitam agências estaduais dentro do limite de agências.", "",
              "## 2. Add-ons (preço de cada item a mais)", "", "| Add-on | " + " | ".join(n for n, *_ in PACOTES) + " |", "|---|" + "---:|" * len(PACOTES)]
for i, nome in enumerate(["+ 1 processo monitorado", "+ 1 agência federal", "+ 1 agência estadual"]):
    linhas_md.append(f"| {nome} | " + " | ".join(brl(ADDON[n][i]) for n, *_ in PACOTES) + " |")
linhas_md += ["", "### Itens avulsos", "", "| Item | Valor |", "|---|---|"] + [f"| {a} | {b} |" for a, b in EXTRAS]
linhas_md += ["", "## 3. O que cada plano entrega, semana a semana", ""]
for n, p, a, v in PACOTES:
    linhas_md += [f"### {n} · {p} processos · {a} agências · {brl(v)}/mês", "", "| Quando | Documentos |", "|---|---|"] + [f"| {q} | {t} |" for q, t in SEMANAS[n]] + [""]
linhas_md += ["## 4. Documentos: conteúdo, gerador e estado", "", "| Documento | Gerador | Estado | O que traz |", "|---|---|---|---|"]
for d, itens in DOCS.items():
    g = GER.get(chave(d) or "", ("?", "?"))
    linhas_md.append(f"| {d} | `{g[0]}` | {g[1]} | " + "; ".join(itens) + " |")
linhas_md += ["", "## 5. Quantos documentos de cada tipo por mês", "", "| Documento | " + " | ".join(n for n, *_ in PACOTES) + " |", "|---|" + "---:|" * len(PACOTES)]
tipos = []
for n, *_ in PACOTES:
    for k in atualizacoes(n)[1]:
        if k not in tipos: tipos.append(k)
for k in tipos:
    linhas_md.append(f"| {k} | " + " | ".join(str(atualizacoes(n)[1].get(k, 0)) for n, *_ in PACOTES) + " |")
linhas_md.append("| **Total** | " + " | ".join(f"**{atualizacoes(n)[0]}**" for n, *_ in PACOTES) + " |")
linhas_md += ["", "Boletim mensal (5 perguntas): Ouro e Platinum no plano; add-on R$ 650/mês nos demais. Alerta pré-pauta: Prata, Ouro e Platinum «quando ocorre». Fato urgente: add-on R$ 450/mês (Platinum: quando ocorre).", "",
              "## 6. Semana de trabalho (rotina)", "",
              "| Dia | O que fazer |", "|---|---|",
              "| **Sábado** | Mac coleta (`bash pipeline/monitorar.sh`: pautas, consultas, vídeos novos das 12 agências, legendas); `git push`. Depois, no chat: «rodei o sábado». |",
              "| **Sábado/domingo** | Análise das reuniões novas (`analise-lote`), `validar`, `05_indexar`, `quadro_agencias.py`, `pendencias.py`; Radar de cada cliente e fatos urgentes. |",
              "| **Domingo** | Produção dos documentos da semana de cada cliente (tabela da seção 3). |",
              "| **Segunda** | Conferência leve (`auditar_falas`, `auditor-respostas`, `conferente-final`, fotos, Diretor-Geral primeiro) e envio dos documentos da semana 1 de todos. |",
              "| **Terça a sexta** | Fluxo normal: enviar os documentos de cada cliente nas datas combinadas; alertas pré-pauta no dia da reunião. |",
              "| **Dia 1 do mês** | Checagem de mandatos/DOU, boletins mensais, pacote mensal (`bash pipeline/pacote_mensal.sh`). |", "",
              "## 7. Inconsistências e pontos a decidir", "",
              "- **Radar no Bronze:** a tabela de semanas do Bronze não traz o Radar; ele aparece como add-on R$ 500/mês. Prata, Ouro e Platinum têm Radar toda semana. Confirmar se é isso mesmo.",
              "- **Documentos ainda não portados** para o padrão atual (`design.py`): Radar em 7 páginas, Alerta pré-pauta, Decisões do tema, Monitoramento em 8 blocos. **A criar:** Agências estaduais (ARTESP sem coleta).",
              "- **Raio-X** conta 1 página por processo: o Platinum, com 25 processos, produz 25 páginas por ciclo; a conferência é o gargalo (3 conferentes + auditor + conferente final por documento).",
              "- **Prata «Decisões do tema»** e **Ouro/Platinum «Decisões do tema»:** a distribuição por cota está «a confirmar» em `PRODUTO_COTAS_DOCUMENTOS.md`.",
              "- **Preços antigos:** `precos.md` (Monitor R$ 18 mil, Inteligência, Estratégico R$ 85 mil) e `modelo_comercial.md` (Essencial R$ 6 mil, Profissional R$ 15 mil, Completo R$ 22–25 mil) contradizem as cotas; marcados como substituídos.",
              "- **Estimativa de custo** (horas a R$ 220/h, IA a preço de lista): ver `proposta_pacotes_docx.py` (cronograma Lobo de Rizzo/Axia); medir no primeiro mês real."]
os.makedirs("docs", exist_ok=True)
open("docs/PLANOS_E_DOCUMENTOS.md", "w", encoding="utf-8").write("\n".join(linhas_md) + "\n")

# xlsx
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
wb = Workbook()
def aba(nome, cab, linhas, larg):
    w = wb.create_sheet(nome)
    w.append(cab)
    for c in w[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="003B4C"); c.alignment = Alignment(wrap_text=True, vertical="center")
    for l in linhas: w.append(l)
    for i, x in enumerate(larg): w.column_dimensions[chr(65 + i)].width = x
    for row in w.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
    w.freeze_panes = "A2"
wb.remove(wb.active)
aba("Planos", ["Plano", "Processos", "Agências", "Valor mensal (R$)", "Por processo (R$)", "Por agência (R$)", "Mapeamento mês 1 (R$)", "Documentos por mês"],
    [[n, p, a, v, round(v / p), round(v / a), p * MAPEAMENTO, atualizacoes(n)[0]] for n, p, a, v in PACOTES], [14, 11, 10, 16, 16, 16, 20, 18])
aba("Add-ons", ["Add-on"] + [n for n, *_ in PACOTES], [[nome] + [ADDON[n][i] for n, *_ in PACOTES] for i, nome in enumerate(["+ 1 processo", "+ 1 agência federal", "+ 1 agência estadual"])] + [[a, b, "", "", ""] for a, b in EXTRAS], [60, 16, 16, 16, 16])
aba("Semanas", ["Plano", "Quando", "Documentos"], [[n, q, t] for n, *_ in PACOTES for q, t in SEMANAS[n]], [12, 16, 80])
aba("Documentos", ["Documento", "Gerador", "Estado", "O que traz"], [[d, GER.get(chave(d) or "", ("?", "?"))[0], GER.get(chave(d) or "", ("?", "?"))[1], "; ".join(i)] for d, i in DOCS.items()], [38, 26, 30, 100])
aba("Documentos por mês", ["Documento"] + [n for n, *_ in PACOTES], [[k] + [atualizacoes(n)[1].get(k, 0) for n, *_ in PACOTES] for k in tipos], [44, 10, 10, 10, 10])
wb.save("docs/PLANOS_E_DOCUMENTOS.xlsx")
print("docs/PLANOS_E_DOCUMENTOS.md e .xlsx gerados")
