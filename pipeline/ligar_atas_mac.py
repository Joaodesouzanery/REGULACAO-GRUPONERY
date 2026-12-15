#!/usr/bin/env python3
"""Liga os PDFs baixados no Mac (data/atas_mac/<ag>/ + indice.json, de pipeline/atas_mac.py) às reuniões de
diretoria do ano na base (data/<ag>/regulacao.db) e grava em data/<ag>/documentos_<ano>.json, no formato existente
({indice, nota, reunioes: [{numero, data, url, tipo, titulo, arquivo, na_base, fonte}]}), sem apagar o que já existe.
link_documento = URL oficial (a chave do indice.json), nunca o arquivo local.

ANTAQ: nº da ROD no nome do arquivo (AtaRODnnn, PautadaRODnnn, Pautadannn, resultado_rod_nnn); vale a versão vsN
mais alta; preferência ata > resultado > pauta. Reuniões que não estão na base entram com na_base=false e a data
lida do PDF (período da reunião virtual / dia da abertura).
ANA (e genérico): nº e data no título do link ou no texto do PDF (pdftotext); casa pela data ou pelo nº.
Arquivos com outro ano (20xx ≠ ano) são ignorados.

Uso: python3 pipeline/ligar_atas_mac.py [antaq ana ...] [--ano 2026]   (também chamado por atas_2026.py)
"""
import json, os, re, sqlite3, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRIO = {"ata": 3, "resultado": 2, "pauta": 1}
MES = {m: i for i, m in enumerate("janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split(), 1)}


def pasta(ag): return f"{RAIZ}/data" if ag == "antt" else f"{RAIZ}/data/{ag}"


def texto(pdf, paginas=2):
    try:
        return subprocess.run(["pdftotext", "-l", str(paginas), "-layout", pdf, "-"], capture_output=True, text=True, timeout=60).stdout
    except Exception:
        return ""


def datas(t, ano):
    """datas (ISO) citadas no texto, na ordem: «3 de agosto de 2026» e «23/11/2026»."""
    out = []
    for m in re.finditer(r"(\d{1,2})º?\s+de\s+([a-zç]+)\s+de\s+(\d{4})|(\d{2})/(\d{2})/(\d{4})", t.lower()):
        if m.group(1):
            if m.group(3) != ano or m.group(2) not in MES: continue
            out.append(f"{ano}-{MES[m.group(2)]:02d}-{int(m.group(1)):02d}")
        elif m.group(6) == ano:
            out.append(f"{ano}-{m.group(5)}-{m.group(4)}")
    return out


def outro_ano(s, ano): return any(y != ano for y in re.findall(r"(?<!\d)(20\d\d)(?!\d)", s))


def reunioes_base(ag, ano):
    db = f"{pasta(ag)}/regulacao.db"
    if not os.path.exists(db): return []
    return [(str(n), d) for n, d in sqlite3.connect(db).execute(
        "select numero, data from reunioes where substr(data,1,4)=? order by data", (ano,))]


def candidatos(ag, ano):
    D = f"{RAIZ}/data/atas_mac/{ag}"; p = f"{D}/indice.json"
    if not os.path.exists(p): return []
    out = []
    for url, v in json.load(open(p)).items():
        if v.get("tipo") != "documento" or v.get("status") != "ok" or not v.get("arquivo"): continue
        f = f"{D}/{v['arquivo']}"
        if not os.path.exists(f) or open(f, "rb").read(4) != b"%PDF": continue
        if outro_ano(f"{url} {v.get('titulo', '')}", ano): continue
        out.append(dict(url=url, titulo=v.get("titulo") or os.path.basename(url), arquivo=f))
    return out


def classifica_antaq(c):
    nomearq = c["url"].rsplit("/", 1)[-1]
    m = re.search(r"(?:rod[_-]?|pautada)(\d{3})", nomearq, re.I)
    if not m: return None
    tipo = "ata" if re.match(r"(copy\d*_of_)?ata", nomearq, re.I) else "resultado" if "resultado" in nomearq.lower() else "pauta"
    vs = re.search(r"vs(\d+)", nomearq, re.I)
    return dict(c, numero=m.group(1), tipo=tipo, vs=int(vs.group(1)) if vs else 0)


def ligar_antaq(cands, base, ano):
    melhor = {}
    for c in filter(None, map(classifica_antaq, cands)):
        t = texto(c["arquivo"], 1)
        if c["numero"] not in re.sub(r"\s+", " ", t):  # confere o nº dentro do PDF
            print(f"  antaq: nº {c['numero']} não aparece no texto de {c['url'].rsplit('/', 1)[-1]}; ignorado"); continue
        ab = re.search(r"do dia \d{1,2}º? de [a-zç]+ de \d{4}", t.lower())  # abertura da ata («Às 14 horas do dia 6 de julho de 2026»)
        ds = (datas(ab.group(0), ano) if ab else []) + datas(t, ano); c["data_pdf"] = ds[0] if ds else ""
        k = (PRIO[c["tipo"]], c["vs"], "copy" in c["url"])
        if c["numero"] not in melhor or k > melhor[c["numero"]][0]: melhor[c["numero"]] = (k, c)
    bnum = dict(base)
    return [dict(numero=n, data=bnum.get(n) or c["data_pdf"], url=c["url"], tipo=c["tipo"], titulo=c["url"].rsplit("/", 1)[-1],
                 arquivo=os.path.relpath(c["arquivo"], RAIZ), na_base=n in bnum, fonte="Mac (atas_mac)")
            for n, (_, c) in sorted(melhor.items())]


def ligar_generico(cands, base, ano):
    bnum, bdat = dict(base), {d: n for n, d in base}
    out = []
    for c in cands:
        t = c["titulo"] + "\n" + texto(c["arquivo"])
        if not re.search(r"\bata\b|pauta|delibera|resultado|reuni", c["titulo"], re.I): continue
        ds = [d for d in datas(t, ano)]
        nm = re.search(r"(\d{2,4})\s*ª?\s*reuni[ãa]o", t, re.I)
        n = nm.group(1) if nm else ""
        d = next((x for x in ds if x in bdat), "")
        if d: n = bdat[d]
        elif n in bnum: d = bnum[n]
        else: continue
        tipo = "ata" if re.search(r"\bata\b", c["titulo"], re.I) else "pauta" if "pauta" in c["titulo"].lower() else "deliberacao"
        out.append(dict(numero=n, data=d, url=c["url"], tipo=tipo, titulo=c["titulo"], arquivo=os.path.relpath(c["arquivo"], RAIZ),
                        na_base=True, fonte="Mac (atas_mac)"))
    return out


def ligar(ag, ano="2026"):
    cands = candidatos(ag, ano)
    if not cands: return 0
    base = reunioes_base(ag, ano)
    novos = ligar_antaq(cands, base, ano) if ag == "antaq" else ligar_generico(cands, base, ano)
    f = f"{pasta(ag)}/documentos_{ano}.json"
    J = json.load(open(f)) if os.path.exists(f) else {"indice": "", "nota": "", "reunioes": []}
    R = J.setdefault("reunioes", [])
    for x in novos:
        velho = next((r for r in R if str(r.get("numero")) == x["numero"] and (r.get("data") == x["data"] or not r.get("data") or not x["na_base"])), None)
        if velho is None: R.append(x); continue
        if PRIO.get(x["tipo"], 0) >= PRIO.get(velho.get("tipo"), 0):
            velho.update({k: v for k, v in x.items() if k != "data" or not velho.get("data") or not x["na_base"]})
    R.sort(key=lambda r: (r.get("data") or "", str(r.get("numero"))))
    J["nota"] = (J.get("nota") or "").split(" | Mac:")[0] + f" | Mac: {len(novos)} documentos de data/atas_mac ligados por ligar_atas_mac.py"
    json.dump(J, open(f, "w"), ensure_ascii=False, indent=1)
    print(f"{ag}: {len(cands)} PDFs de {ano} no Mac → {len(novos)} reuniões ligadas ({sum(1 for x in novos if x['na_base'])} na base)")
    return len(novos)


if __name__ == "__main__":
    ano = sys.argv[sys.argv.index("--ano") + 1] if "--ano" in sys.argv else "2026"
    ags = [x for x in sys.argv[1:] if not x.startswith("--") and x != ano] or sorted(os.listdir(f"{RAIZ}/data/atas_mac"))
    for ag in ags: ligar(ag, ano)
