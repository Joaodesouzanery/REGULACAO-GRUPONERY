#!/usr/bin/env python3
"""PDF «Diretorias e mandatos» das 12 agências federais, no padrão design.py (16:9), no desenho do PDF IRIS de 10/11/2026.
Uso: python3 pipeline/pdf_mandatos.py [--marca iris|circle|nery|iris+circle]   (perguntar a marca antes: skill marca-relatorio)
Fontes: data/mandatos_pdf.json (estrutura dos assentos e vagas, com substitutos), data/<ag>/mandatos.json (datas dos titulares),
data/fontes_dou/iris_2026-11-10.json (link do ato no DOU por linha, a conferir no Mac) e provas_mandatos.csv (reserva).
Saída: documentos/agencias/diretorias_e_mandatos.pdf (+ .html). Dado oficial apenas; lacuna aparece como «—»."""
import os, sys, json, re, csv, datetime as dt, html
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, f"{R}/pipeline")
def arg(k, d=None): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
os.environ["MARCA_PARCEIRO"] = arg("--marca") or os.environ.get("MARCA_PARCEIRO") or sys.exit("Informe --marca (pergunte ao usuário: iris, circle, nery ou iris+circle).")
import pdf_leve
pdf_leve._EX = {}; pdf_leve._SUB = {}  # este documento marca ex-diretor e substituto por conta própria (status explícito por linha)
import design as d
import mandatos_docs as md

HOJE = dt.date.fromisoformat(os.environ.get("HOJE", md.HOJE)); E = html.escape
AMBAR = "#A9650B"
DADOS = json.load(open("data/mandatos_pdf.json")); ORDEM = ["ana", "anac", "ancine", "aneel", "anm", "anp", "anatel", "anvisa", "ans", "antaq", "antt", "anpd"]
IRIS = json.load(open("data/fontes_dou/iris_2026-11-10.json"))["links"]
SAIDA = "documentos/agencias/diretorias_e_mandatos"

def br(s): return dt.date.fromisoformat(s).strftime("%d/%m/%Y") if s else "—"
def mais(s, anos):
    if not s: return None
    x = dt.date.fromisoformat(s)
    try: return x.replace(year=x.year + anos).isoformat()
    except ValueError: return x.replace(year=x.year + anos, day=28).isoformat()
def norm(s): return re.sub(r"[^a-z ]", "", (s or "").lower().translate(str.maketrans("áàâãéêíóôõúç", "aaaaeeiooouc")))

def achar_mandato(ag, chave):
    for m in md.carrega(ag):
        if norm(m["diretor"]).startswith(norm(chave)) and not m.get("fim"): return m
    for m in md.carrega(ag):
        if norm(m["diretor"]).startswith(norm(chave)): return m
    sys.exit(f"mandato não encontrado: {ag} {chave}")

def link_iris(ag, *agulhas):
    for l in IRIS:
        if l["agencia"].lower() != ag: continue
        t = norm(l["linha"])
        if any(norm(a) and norm(a) in t for a in agulhas if a): return l["url"]
    return None

def link_base(m):
    return m.get("ato_dou_url") or None

def a_dou(url):
    return f'<a class="dou" href="{E(url)}">DOU ↗</a>' if url else '<span class="sl">sem link</span>'

def linhas_agencia(ag):
    A = DADOS[ag]; anos = A["anos"]; out = []; tit = []; vag = []
    for s in A["assentos"]:
        if s["tipo"] == "titular":
            m = achar_mandato(ag, s["chave"]); per = m.get("periodos") or []
            ini = (per[-1]["de"] if per and isinstance(per[0], dict) else None) or m.get("inicio")
            fim = m.get("fim_legal") or m.get("fim")
            venc = bool(fim) and fim < HOJE.isoformat()
            ant = None if s.get("ant") is False else mais(fim, -anos)
            url = link_iris(ag, s["chave"].split()[-1], m["diretor"].split()[-1]) or link_base(m)
            nota_t = s.get("nota", "") if m.get("ato_dou") else (s.get("nota", "") + (" · " if s.get("nota") else "") + "ato do DOU a conferir")
            tit.append(dict(tipo="titular", nome=m.get("nome_completo") or m["diretor"], cargo=s["cargo"], nota=nota_t, ini=ini, fim=fim, ant=ant, url=url, venc=venc))
            out.append(tit[-1])
        else:
            fim = None if s.get("sem_fim") else mais(s["fim_ant"], anos)
            ex = s["ex"]; ex_txt = ex if s.get("ex_vago") else f"ex-{ex}"
            url = link_iris(ag, ex.split()[-1], *(r[0].split()[-1] for r in s["resp"]))
            dias = (HOJE - dt.date.fromisoformat(s["desde"])).days
            vag.append(dict(tipo="vaga", rot=s["rotulo"], ex=ex_txt, nota_ex=s.get("nota_ex", ""), resp=s["resp"], nota=s.get("nota", ""), ant=s["fim_ant"], fim=fim, url=url, desde=s["desde"], dias=dias, nome_ex=ex))
            out.append(vag[-1])
    return A, out, tit, vag

def linha_html(r, cab):
    if r["tipo"] == "vaga":
        resp = " · ".join(f'<b class="am">{E(n)}</b>, {E(p)}' for n, p in r["resp"]) or ""
        sub = (f'{E(r["rot"])} {E(r["ex"])}' if r["ex"].startswith("(") else f'{E(r["rot"])} ({E(r["ex"])}{", " + E(r["nota_ex"]) if r["nota_ex"] else ", " + br(r["desde"])})') + (f' · {resp}' if resp else "") + (f' · {E(r["nota"])}' if r["nota"] else "")
        nome = '<span class="am vg">Vaga em aberto</span>'; ini = "—"
        fim = f'<span class="sl">prev. {br(r["fim"])}</span>' if r["fim"] else "—"; ant = br(r["ant"]); url = r["url"]
        return [f'{nome}<div class="sb">{sub}</div>', ini, fim, ant, a_dou(url)]
    nome = f'<span class="nm">{E(r["nome"])}</span>'
    sub = E(r["cargo"]) + (f' · {E(r["nota"])}' if r["nota"] else "")
    fim = f'<b{" class=am" if r["venc"] else ""}>{br(r["fim"])}</b>'
    return [f'{nome}<div class="sb">{sub}</div>', br(r["ini"]), fim, br(r["ant"]) if r["ant"] else "—", a_dou(r["url"])]

CSS_EXTRA = f"""<style>.tt td{{vertical-align:middle;padding:14px 8px}}.tt .nm{{font-size:12.5pt;color:{d.TINTA}}}.tt .sb{{font-size:9.2pt;color:{d.CINZA};margin-top:1px;line-height:1.3}}.am{{color:{AMBAR}}}.vg{{font-size:12.5pt}}
a.dou{{color:{d.AZUL2};text-decoration:none;font-weight:600;font-size:9.5pt}}.sl{{color:{d.CINZA};font-size:8.6pt}}.cnt{{display:flex;justify-content:flex-end;gap:.12in;align-items:baseline;margin:-.28in 0 .12in}}.cnt b{{font-size:22pt;color:{d.AZUL}}}.cnt span{{font-size:9pt;color:{d.CINZA}}}
.tt td:nth-child(n+2),.tt th:nth-child(n+2){{white-space:nowrap}}.crn{{display:grid;gap:.25in}}.crn h4{{margin:0 0 .06in;font-size:12pt;color:{d.AZUL};border-bottom:1px solid {d.TINTA};padding-bottom:3px;display:flex;justify-content:space-between}}.crn h4 small{{color:{d.CINZA};font-size:9pt;font-weight:400}}
.crl{{display:flex;justify-content:space-between;gap:.1in;font-size:11.5pt;padding:7px 0;border-bottom:1px solid {d.FIO}}}.crl i{{font-style:normal;color:{d.AZUL2};font-size:9pt;font-weight:600}}.crl b{{font-weight:600;margin-right:.1in}}.crl.pas{{color:{d.CINZA}}}</style>"""

def pg_agencia(ag):
    A, rows, tit, vag = linhas_agencia(ag)
    n_t = len(tit); n_v = len(vag); n_vc = sum(1 for r in tit if r["venc"])
    cab = (A.get("cab") or "Diretor(a) · Cargo").upper()
    corpo = f'<div class="cnt"><b>{n_t} + {n_v}</b><span>{n_t} titulares{f" ({n_vc} com mandato legal encerrado, a confirmar)" if n_vc else ""} + {n_v} vaga{"s" if n_v != 1 else ""} em aberto</span></div>'
    corpo += d.tabela([cab.title().replace("(A)", "(a)"), "Início", "Fim", "Fim ant. / saída", "Ato"], [linha_html(r, cab) for r in rows], ["52%", "11%", "11%", "11%", "9%"])
    return d.tecnica(A["setor"].title().replace(" E ", " e ").replace(", Gás E ", ", Gás e ").replace(" De ", " de "), f'{A["nome"]} · {A["completo"]}', CSS_EXTRA + corpo, ag, rodape=E(A["rodape"]))

def termos():
    out = []
    for ag in ORDEM:
        _, _, tit, _ = linhas_agencia(ag)
        for r in tit:
            if r["fim"]: out.append((r["fim"], r["nome"], ag.upper(), r["venc"]))
    return sorted(out)

PART = {"de", "da", "do", "dos", "das", "e"}
def abrev(nome):
    p = nome.split()
    if len(p) <= 3: return nome
    mid = [w if w.lower() in PART else w[0] + "." for w in p[1:-1]]
    return " ".join([p[0]] + mid + [p[-1]])

def pg_crono(t, titulo, anos, cols, sec):
    blocos = []
    for a in anos:
        itens = [x for x in t if x[0][:4] == str(a)]
        li = "".join(f'<div class="crl{" pas" if x[3] else ""}"><span><b>{br(x[0])}</b>{E(abrev(x[1]))}</span><i>{x[2]}</i></div>' for x in itens)
        blocos.append(f'<div><h4>{a}<small>{len(itens)} términos</small></h4>{li}</div>')
    return d.tecnica(sec, titulo, CSS_EXTRA + f'<div class="crn" style="grid-template-columns:repeat({cols},1fr)">{"".join(blocos)}</div>', "Agências federais", rodape="Datas do fim legal do mandato (decreto de nomeação, lei da agência). Linhas em cinza: prazo já vencido na data deste documento, saída ou permanência a confirmar.")

def pg_vacancia():
    por = []; todas = []
    for ag in ORDEM:
        _, _, _, vag = linhas_agencia(ag)
        if vag:
            old = max(vag, key=lambda v: v["dias"]); por.append((ag.upper(), old, len(vag), vag)); todas += vag
    por.sort(key=lambda x: -x[1]["dias"])
    n = len(todas); media_as = sum(v["dias"] for v in todas) / n; media_ag = sum(p[1]["dias"] for p in por) / len(por)
    kp = d.numeros([(n, "assentos sem titular"), (f"{media_as:.0f}", "dias · média por assento"), (f"{media_ag:.0f}", "dias · média por agência"), (por[0][1]["dias"], "dias · maior espera")])
    mx = max(p[1]["dias"] for p in por)
    linhas = "".join(f'<div class="vr"><b>{ag}</b><div class="vb"><i style="width:{100 * v["dias"] / mx:.0f}%"></i></div><em>{v["dias"]} d</em><small>{E("titular da DIGES" if v["nome_ex"][0] == "(" else "ex-" + v["nome_ex"])} · desde {br(v["desde"])}{f" · {k} assentos" if k > 1 else ""}</small></div>' for ag, v, k, _ in por)
    barras = f'<style>.vr{{display:grid;grid-template-columns:.8in 1fr .6in;column-gap:.12in;align-items:center;padding:3px 0;border-bottom:1px solid {d.FIO}}}.vr b{{font-size:10.5pt;color:{d.AZUL}}}.vr .vb{{height:9px;background:#E6EDF0;border-radius:5px}}.vr .vb i{{display:block;height:9px;background:{d.AZUL2};border-radius:5px}}.vr em{{font-style:normal;font-weight:600;text-align:right;font-size:10.5pt}}.vr small{{grid-column:2/4;font-size:8.4pt;color:{d.CINZA}}}</style><div style="margin-top:.14in;display:grid;grid-template-columns:1fr 1fr;column-gap:.35in">{linhas}</div>'
    return d.tecnica("Tempo de vacância", "A demora para nomear o titular definitivo", CSS_EXTRA + kp + barras, "Agências federais", rodape=f"Dias corridos, da saída do titular (ou do fim do mandato) até {br(HOJE.isoformat())}. A média por assento considera as {n} vagas; a média por agência considera só a vaga mais antiga de cada uma (barras). A vaga com substituto designado continua em aberto.")

def pg_notas(tot_v, tot_t, venc):
    itens = [
        ("Fontes", "Decretos de nomeação e portarias no Diário Oficial da União (in.gov.br), indicações aprovadas pelo Senado e páginas oficiais das agências. A estrutura de assentos e vagas segue o quadro de 10/11/2026 da IRIS e foi atualizada até a data deste documento."),
        ("Links do DOU", "Cada linha leva ao ato no in.gov.br (quadro IRIS de 10/11/2026 e base do projeto). A abertura de cada link ainda será testada em lote, conferindo-se o nome e a data do ato na página aberta; até lá, o link vale como indicação do ato. Linha sem link aparece como «sem link»; o link nunca é inventado."),
        ("Mandatos vencidos", f"{venc} mandatos completaram o prazo legal e a base não registra ato de saída ou recondução: aparecem como «a confirmar». Isso não significa que os diretores saíram."),
        ("Substitutos", "Substituto ou interino exerce o cargo por designação e não é titular; a linha continua como «Vaga em aberto». Substituto que consta na base sem ato de fim recente é citado no rodapé da agência, como exercício a confirmar."),
        ("Limites", "ARTESP (agência estadual; Diário Oficial do Estado de São Paulo): sem ato conferido neste quadro. ANCINE: consta apenas com mandatos; não há reuniões analisadas."),
        ("Fim e fim anterior", "Titular: «Fim ant.» é o fim do mandato anterior da cadeira (fim atual menos o prazo legal: 5 anos; ANM e ANPD, 4 anos). Vaga: «prev.» é o fim do próximo mandato, se a nomeação seguir a data-base, e a coluna seguinte traz a saída do ex-titular. Cadeiras novas da ANTAQ (Lei 14.465/2022) não têm fim anterior. A data de fim da vaga é calculada (fim anterior + prazo legal); não consta de ato do DOU."),
    ]
    corpo = "".join(d.conceito(f"{k + 1:02d}", t, "", texto=E(x)) for k, (t, x) in enumerate(itens))
    return d.tecnica("Cobertura e limites", "Como ler este quadro", "<style>.cctx{font-size:9.4pt!important;line-height:1.35}.cc{padding-top:.04in}</style>" + d.grade(*[d.conceito(f"{k + 1:02d}", t, "", texto=E(x)) for k, (t, x) in enumerate(itens)], cols=2), "Agências federais", rodape="Posição em 7 de dezembro de 2026. Mandatos e vacâncias mudam por ato do Executivo e do Senado.")

def main():
    todas = {ag: linhas_agencia(ag) for ag in ORDEM}
    nv = sum(len(v[3]) for v in todas.values()); nt = sum(len(v[2]) for v in todas.values()); venc = sum(1 for v in todas.values() for r in v[2] if r["venc"])
    foto = d.kit("energia")["capa"]
    t = termos(); anos = [x[0][:4] for x in t]; a1, a2 = min(anos), max(anos)
    pags = [d.capa(foto, "50% 50%", "AGÊNCIAS REGULADORAS FEDERAIS", "Diretorias e mandatos", "Composição atual, início e fim de cada mandato, com o ato de nomeação no Diário Oficial da União.",
                   f"Posição: {HOJE.day} de {['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'][HOJE.month - 1]} de {HOJE.year}. Cada linha leva ao ato no DOU.",
                   [("12", "agências reguladoras"), (nv, "assentos em aberto hoje"), (f"{a1}–{a2}", "janela de términos"), (venc, "mandatos vencidos a confirmar")])]
    pags += [pg_agencia(ag) for ag in ORDEM]
    pags.append(pg_crono([x for x in t if x[0][:4] in ("2026", "2027")], "Próximos términos: 2026 e 2027", [2026, 2027], 2, "Cronologia · 1 de 2"))
    pags.append(pg_crono([x for x in t if x[0][:4] in ("2028", "2029", "2030")], "Términos seguintes: 2028 a 2030", [2028, 2029, 2030], 3, "Cronologia · 2 de 2"))
    pags.append(pg_vacancia()); pags.append(pg_notas(nv, nt, venc))
    os.makedirs("documentos/agencias", exist_ok=True)
    print(d.documento(pags, "Diretorias e mandatos das agências reguladoras federais", SAIDA), "páginas:", len(pags), "| vagas", nv, "| titulares", nt, "| vencidos", venc)

if __name__ == "__main__": main()
