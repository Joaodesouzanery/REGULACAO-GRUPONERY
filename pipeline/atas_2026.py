#!/usr/bin/env python3
"""Deliberações «só da ata»: reuniões de diretoria de um ano que têm ATA oficial publicada mas NÃO estão na base
(sem vídeo ou sem análise). Lê data/<ag>/documentos_<ano>.json (entradas tipo=ata e na_base=false), baixa o PDF
do gov.br, extrai os itens com pdftotext e grava data/<ag>/atas_<ano>.json, que o exportar_iris.py acrescenta
ao pacote com origem="ata" (sem votos individuais).

Uso: python3 pipeline/atas_2026.py [anp anvisa ...] [--ano 2026]
Parsers: ANP (itens «N. Processo: ... - Assunto: ... - Diretor-Relator: ... - Deliberação: ...») e
ANVISA (blocos «Diretor Relator / Processo / Assunto» + «A Diretoria Colegiada decidiu ...»).
ANM: todas as atas de 2026 já estão na base. ANS: atas só em www.ans.gov.br (fora do gov.br).
"""
import argparse, json, os, re, subprocess, sqlite3, tempfile, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RAIZ)
ap = argparse.ArgumentParser(); ap.add_argument("ags", nargs="*", default=["anp", "anvisa", "anm", "ans"])
ap.add_argument("--ano", default="2026"); a = ap.parse_args()

# PDFs baixados no Mac (data/atas_mac/<ag>/) → documentos_<ano>.json (ANTAQ pelo nº da ROD; ANA por nº/data)
import importlib.util as _iu
_sp = _iu.spec_from_file_location("ligar_atas_mac", os.path.join(RAIZ, "pipeline", "ligar_atas_mac.py")); _lm = _iu.module_from_spec(_sp); _sp.loader.exec_module(_lm)
for _ag in sorted(os.listdir("data/atas_mac")) if os.path.isdir("data/atas_mac") else []:
    _lm.ligar(_ag, a.ano)


def pasta(ag): return "data" if ag == "antt" else f"data/{ag}"


def baixar(url, destino):
    for u in (url.rstrip("/") + "/@@download/file", url):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=120)
            b = r.read()
            if b[:4] == b"%PDF":
                open(destino, "wb").write(b); return True
        except Exception:
            pass
    return False


def texto(pdf):
    t = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout
    t = re.sub(r"(?m)^.*(SEI \d{5}\.\d{6}/\d{4}-\d{2} / pg\. \d+|Referência: Processo nº).*$", "", t)  # rodapés SEI
    return t


def limpa(s, n=400):
    return re.sub(r"\s+", " ", s or "").strip()[:n]


def res_de(txt):
    """resultado legível a partir do texto do item: retirado / vista / aprovado / negado / deliberado (+ unanimidade/maioria)."""
    seg = txt.split("Deliberação:", 1)[1] if "Deliberação:" in txt else txt
    m = re.search(r"decidiu,?\s*((?:p\s*o\s*r\s+)?(?:unanimidade|maioria[^,:]*)?)[,:]?\s*(.*)", seg, re.S)
    if "REGISTRO" in txt and "Deliberação:" not in txt: m = None  # ANP: «decidiu» do registro não é a deliberação do item
    if not m:
        t = txt.lower()
        if re.search(r"retir(ou|ad[oa]) .{0,30}de pauta|retirad[oa] de pauta|fora de delibera", t) and not re.search(r"desist[eê]ncia (da|do) .{0,40}(aprovad|acolhid)", t): return "retirado de pauta"
        if re.search(r"pedido de vista|concedeu vista|vista ao|vista à", t): return "pedido de vista"
        if "circuito deliberativo" in t: return "circuito deliberativo"
        return ""
    dec = limpa(m.group(2), 260); d0 = dec.lower()[:160]
    if re.search(r"negar provimento|indefer|n[ãa]o conhecer|rejeitar|manter a decis", d0): r = "negado"
    elif re.search(r"parcial provimento", d0): r = "parcialmente provido"
    elif re.search(r"^(i\s*-\s*)?(aprovar|autorizar|referendar|homologar|deferir|dar provimento|conhecer e dar|acolher)", d0) or "aprovar" in d0[:40]: r = "aprovado"
    else: r = "deliberado"
    q = re.sub(r"\s+", "", (m.group(1) or "").lower())
    un = " (unanimidade)" if "unanim" in q else (" (maioria)" if "maioria" in q else "")
    return f"{r}{un}: {dec}"


def anp(t):
    fim = t.find("Documento assinado eletronicamente")
    t = t[:fim if fim > 0 else None]
    itens, sessao = [], "Sessão Regulatória"
    marcas = [(m.start(), m.group(1)) for m in re.finditer(r"(Sessão Regulatória|Sessão Administrativa|extrapauta)", t)]
    dias = [m.start() for m in re.finditer(r"(?m)^Às [\dh]+ do dia \d", t)]
    for m in re.finditer(r"(?ms)^\s*(\d+)\.\s*Processo:\s*(.+?)(?=^\s*\d+\.\s*Processo:|^A Sessão|^Foram acrescentados|^Nada mais|\Z)", t):
        sec = [s for p, s in marcas if p < m.start()]
        sec = sec[-1] if sec else sessao
        corpo = m.group(2)
        proc = re.match(r"\s*([\d./-]+)", corpo)
        ass = re.search(r"Assunto:\s*(.+?)\s+-\s+(Unidade Autora|Diretor|Diretora)", corpo, re.S)
        rel = re.search(r"Diretor[a]?-\s*Relator[a]?:\s*([^\-\n.(]+)", corpo)
        dia = sum(1 for p in dias if p < m.start())
        pre = f"dia {dia} — " if len(dias) > 1 else ""
        itens.append(dict(item=f"{pre}{'Extrapauta' if sec == 'extrapauta' else sec} {m.group(1)}", processo=proc.group(1).rstrip(".") if proc else "",
                          assunto=limpa(ass.group(1) if ass else corpo[:300], 300), relator=limpa(rel.group(1), 60) if rel else "",
                          resultado=res_de(corpo), unanime=True if "por unanimidade" in corpo else (False if "por maioria" in corpo else None)))
    return itens


def anvisa(t):
    linhas = t.splitlines(); itens = []
    NUM = r"^\s*(\d+\.\d+(?:\.\d+)*)\.?(\s|$)"
    def tem_relator(i):
        for x in linhas[i + 1:i + 5]:
            if re.match(NUM, x): return False
            if re.search(r"Relator[a]?:", x): return True
        return False
    cab = [i for i, l in enumerate(linhas) if re.match(NUM, l) and "Assuntos da" not in l and tem_relator(i)]
    for k, i in enumerate(cab):
        j = cab[k + 1] if k + 1 < len(cab) else len(linhas)
        bloco = "\n".join(linhas[i:j])
        # corta no próximo cabeçalho de seção («3.3. DIRETORA: ...», «III. ...»)
        bloco = re.split(r"(?m)^\s*(?:\d+\.\d+\.\s+DIRETOR|[IVX]+\.\s+[A-ZÁÉ])", bloco)[0]
        num = re.match(r"^\s*(\d+\.\d+(?:\.\d+)*)", linhas[i]).group(1)
        if num.startswith("1."): continue
        rel = re.search(r"Diretor[a]?(?: Substitut[oa])? Relator[a]?:\s*(.+)", bloco)
        proc = re.search(r"Processo:\s*([\d./-]+)", bloco)
        ass = re.search(r"Assuntos?:\s*(.+?)(?=\n\s*(Área|Recorrente|Requerente|Empresa|CNPJ|Expediente|Agenda)|\Z)", bloco, re.S)
        inter = re.search(r"(Recorrente|Requerente|Empresa|Interessad[oa]):\s*(.+)", bloco)
        dec = re.search(r"-\s*(A Diretoria Colegiada decidiu.+?)(?:\n\s*\n|\Z)", bloco, re.S)
        resultado = res_de(dec.group(1)) if dec else res_de(bloco.split("Decisões anteriores")[-1])
        titulo = limpa(re.sub(r"^\s*[\d.]+\.?", "", linhas[i]), 120)
        itens.append(dict(item=num, processo=proc.group(1).rstrip(".") if proc else "",
                          interessado=limpa(inter.group(2), 120) if inter and "*" not in inter.group(2) else "",
                          assunto=limpa((titulo + " — " if titulo else "") + (ass.group(1) if ass else ""), 300),
                          relator=limpa(rel.group(1), 60) if rel else "", resultado=resultado,
                          unanime=True if dec and "unanimidade" in dec.group(1) else (False if dec and "maioria" in dec.group(1) else None)))
    return itens


PARSER = {"anp": anp, "anvisa": anvisa}

for ag in a.ags:
    f = f"{pasta(ag)}/documentos_{a.ano}.json"
    if not os.path.exists(f): continue
    J = json.load(open(f))
    fora = [r for r in J.get("reunioes", []) if r.get("tipo") == "ata" and r.get("na_base") is False]
    saida = f"{pasta(ag)}/atas_{a.ano}.json"
    if ag not in PARSER:
        print(ag, "sem parser;", len(fora), "atas fora da base"); continue
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        for r in fora:
            pdf = os.path.join(tmp, "a.pdf")
            if not baixar(r["url"], pdf):
                print(ag, r["numero"], "não baixou", r["url"]); continue
            its = PARSER[ag](texto(pdf))
            for x in its:
                out.append(dict(numero_reuniao=str(r["numero"]), data=r["data"], link_documento=r["url"], **x))
            print(ag, r["numero"], r["data"], len(its), "itens")
    json.dump(dict(fonte="atas oficiais (gov.br) de reuniões sem vídeo/análise na base; extraído com pdftotext — conferir no documento",
                   ano=a.ano, itens=out), open(saida, "w"), ensure_ascii=False, indent=1)
    print(saida, len(out))
