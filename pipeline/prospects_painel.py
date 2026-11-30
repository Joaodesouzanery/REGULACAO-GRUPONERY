"""Painel de prospecção otimizado: documentos/comercial/prospects_painel.xlsx
Junta prospects.csv + prospects_contatos.xlsx e calcula PRIORIDADE com dado da base:
  itens na diretoria nos últimos 24 meses (até 40 pts) + retiradas/vistas no período (até 20) + agência com mandato vencendo em 6 meses (10)
  + canal Circle (10) + prioridade manual A/B/C (20/10/0). Só contatos institucionais públicos (LGPD).
Abas: Como usar · Prioridade · Por setor · Cadência · Contatos. Uso: python3 pipeline/prospects_painel.py"""
import csv, re, os, sys, sqlite3, datetime, json, unicodedata
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import ColorScaleRule
H = datetime.date.today(); D24 = (H - datetime.timedelta(days=730)).isoformat()
DB = {"antt": "data/regulacao.db", "anm": "data/anm/regulacao.db", "antaq": "data/antaq/regulacao.db", "aneel": "data/aneel/regulacao.db"}
CON = {k: sqlite3.connect(v) for k, v in DB.items() if os.path.exists(v)}
norm = lambda s: unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
ITENS = {ag: [(norm(f"{a} {b}"), (r or "").lower()) for a, b, r in c.execute("select i.interessado, i.assunto, i.resultado from itens i join reunioes r on r.id=i.reuniao_id where r.data>=?", (D24,))] for ag, c in CON.items()}
FIM6 = set()
for l in open("documentos/agencias/diretorias_hoje.md"):
    pass
dh = open("documentos/agencias/diretorias_hoje.md").read()
m = re.search(r"\*\*Termina em até 6 meses:\*\*(.*)", dh); FIM6 = {x.split(":")[0].strip().lower() for x in (m.group(1).split(";") if m else [])}


def chave(nome):
    n = re.split(r"\s*[(–\-]\s*", nome)[0]; n = re.sub(r"\b(S\.?A\.?|Ltda|Grupo|grupo|Advogados|Sociedade de Advogados)\b", "", n).strip()
    return norm(n)


def pontos(r):
    ags = [a for a in re.split(r"[,/ ]+", norm(r["agencia"])) if a in ITENS] or (list(ITENS) if "multi" in norm(r["agencia"]) else [])
    k = chave(r["empresa"]); n = ret = 0
    if len(k) >= 4 and not norm(r["segmento"]).startswith(("advoc", "associa", "escrit")):
        for ag in ags:
            for t, res in ITENS[ag]:
                if k in t: n += 1; ret += bool(re.match(r"\s*(retirad|pedido de vista|vista|sobrestad|adiad)", res))
    s = min(40, n) + min(20, 4 * ret) + (10 if any(a in FIM6 for a in ags) else 0) + (10 if r.get("canal_circle") == "sim" else 0) + {"A": 20, "B": 10}.get(r.get("prioridade", ""), 0)
    return s, n, ret


rows = list(csv.DictReader(open("documentos/comercial/prospects.csv"), delimiter=";"))
cont = {}
if os.path.exists("documentos/comercial/prospects_contatos.xlsx"):
    wb0 = openpyxl.load_workbook("documentos/comercial/prospects_contatos.xlsx", read_only=True)
    for ws in wb0.worksheets[1:]:
        it = ws.iter_rows(values_only=True); hd = next(it)
        for v in it:
            d = dict(zip(hd, v)); cont[chave(d.get("empresa") or d.get("nome") or "")] = d
for r in rows:
    c = cont.get(chave(r["empresa"]), {})
    for k in ("site", "telefone_institucional", "email_institucional", "linkedin_pagina"):
        if not r.get(k) and c.get(k): r[k] = c[k]
    r["canal_circle"] = c.get("canal_circle") or ""; r["cargo_alvo"] = c.get("cargo_alvo") or ""; r["conferido"] = c.get("conferido") or ""
    r["pontos"], r["itens24"], r["ret24"] = pontos(r)
rows.sort(key=lambda r: -r["pontos"])

AZ = PatternFill("solid", fgColor="003B4C"); BR = Font(color="FFFFFF", bold=True); WR = Alignment(wrap_text=True, vertical="top")
wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Como usar"
for l in [f"Painel de prospecção do Grupo Nery · gerado em {H.strftime('%d/%m/%Y')} por pipeline/prospects_painel.py",
          "Prioridade: comece pelo topo da aba Prioridade (pontos = itens na diretoria em 24 meses + retiradas/vistas + mandato vencendo na agência + canal Circle + prioridade manual).",
          "Cadência: registre status, último contato e próximo passo; a data do próximo passo fica vermelha quando vence.",
          "Contatos: só institucionais e públicos (LGPD); 'conferir' = falta abrir o site oficial.",
          "Material por etapa: documentos/jornada/ (Abordagem → Diagnóstico → Piloto → Contrato mensal).",
          "Nunca citar cliente, processo de cliente ou método de coleta no contato."]:
    ws.append([l])
ws.column_dimensions["A"].width = 140


def aba(nome, cab, linhas, larg):
    w = wb.create_sheet(nome); w.append(cab)
    for c in w[1]: c.fill = AZ; c.font = BR; c.alignment = WR
    for l in linhas: w.append(l)
    for i, x in enumerate(larg): w.column_dimensions[openpyxl.utils.get_column_letter(i + 1)].width = x
    w.freeze_panes = "C2"; w.auto_filter.ref = w.dimensions
    for row in w.iter_rows(min_row=2):
        for c in row: c.alignment = WR
    return w


w = aba("Prioridade", ["#", "Empresa", "Segmento", "Agência", "Pontos", "Itens na diretoria (24 meses)", "Retiradas/vistas (24 meses)", "Canal Circle", "Prioridade manual", "Por que é alvo", "Cargo-alvo", "Material sugerido"],
        [[k, r["empresa"], r["segmento"], r["agencia"], r["pontos"], r["itens24"], r["ret24"], r["canal_circle"], r.get("prioridade", ""), r.get("por_que_alvo", ""), r["cargo_alvo"],
          "Dossiê de entidade + Radar" if r["itens24"] >= 5 else ("Relatório para escritório" if "advoc" in norm(r["segmento"]) else "Demo de empresa")] for k, r in enumerate(rows, 1)],
        [5, 30, 26, 12, 8, 12, 12, 9, 9, 50, 30, 26])
w.conditional_formatting.add(f"E2:E{len(rows) + 1}", ColorScaleRule(start_type="min", start_color="FFFFFF", end_type="max", end_color="BCCFFF"))
seg = {}
for r in rows: s = seg.setdefault(r["segmento"], [0, 0, 0, []]); s[0] += 1; s[1] += r["itens24"]; s[2] += r["pontos"]; s[3].append(r["empresa"])
aba("Por setor", ["Segmento", "Empresas", "Itens na diretoria (24 meses)", "Pontos médios", "Top 3"],
    [[k, v[0], v[1], round(v[2] / v[0], 1), "; ".join(v[3][:3])] for k, v in sorted(seg.items(), key=lambda x: -x[1][2] / x[1][0])], [38, 10, 14, 10, 70])
w = aba("Cadência", ["Empresa", "Pontos", "Responsável (Nery/Circle)", "Status", "Último contato", "Canal", "Próximo passo", "Data do próximo passo", "Material enviado", "Observações"],
        [[r["empresa"], r["pontos"], "", "a contatar", "", "", "enviar demo", "", "", ""] for r in rows], [30, 8, 16, 16, 14, 14, 26, 14, 24, 40])
dv = DataValidation(type="list", formula1='"a contatar,contatado,reunião marcada,diagnóstico enviado,piloto,contrato,perdido"'); w.add_data_validation(dv); dv.add(f"D2:D{len(rows) + 1}")
from openpyxl.formatting.rule import FormulaRule
w.conditional_formatting.add(f"H2:H{len(rows) + 1}", FormulaRule(formula=[f"AND(H2<>\"\",H2<TODAY())"], fill=PatternFill("solid", fgColor="F8C9C9")))
aba("Contatos", ["Empresa", "Segmento", "Site", "Telefone institucional", "E-mail institucional", "LinkedIn (página)", "Conferido", "Fonte"],
    [[r["empresa"], r["segmento"], r.get("site", ""), r.get("telefone_institucional", ""), r.get("email_institucional", ""), r.get("linkedin_pagina", ""), r["conferido"] or "conferir", r.get("fonte", "")] for r in rows],
    [30, 26, 30, 22, 30, 34, 16, 50])
wb.save("documentos/comercial/prospects_painel.xlsx")
print("documentos/comercial/prospects_painel.xlsx:", len(rows), "prospects; top 5:", [(r["empresa"], r["pontos"]) for r in rows[:5]])
