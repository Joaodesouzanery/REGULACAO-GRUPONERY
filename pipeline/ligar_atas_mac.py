#!/usr/bin/env python3
"""Liga os PDFs baixados no Mac (data/atas_mac/<ag>/ + indice.json, de pipeline/atas_mac.py) às reuniões de
diretoria do ano na base (data/<ag>/regulacao.db) e grava em data/<ag>/documentos_<ano>.json, no formato existente
({indice, nota, reunioes: [{numero, data, url, tipo, titulo, arquivo, na_base, fonte}]}), sem apagar o que já existe.
link_documento = URL oficial (a chave do indice.json), nunca o arquivo local.

ANTAQ: nº da ROD no nome do arquivo (AtaRODnnn, PautadaRODnnn, Pautadannn, resultado_rod_nnn); vale a versão vsN
mais alta; preferência ata > resultado > pauta. Reuniões que não estão na base entram com na_base=false e a data
lida do PDF (período da reunião virtual / dia da abertura).
ANTT: nº da reunião do cartão do índice/título/URL (só Reunião de Diretoria; eletrônica e administrativa têm numeração própria).
ANS: nº na página «deliberacoes-da-Nª-reuniao» (HTML oficial, tipo resultado) ou no nome da pauta; extraordinárias pelo ordinal.
ANAC: páginas HTML do Santos Dumont, por tipo + nº (ver ligar_anac).
ANA (e genérico): nº e data no título do link ou no texto do PDF (pdftotext); casa pela data ou pelo nº.
Arquivos com outro ano (20xx ≠ ano) são ignorados.

Uso: python3 pipeline/ligar_atas_mac.py [antaq ana ...] [--ano 2026]   (também chamado por atas_2026.py)
"""
import json, os, re, sqlite3, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRIO = {"ata": 3, "resultado": 2, "deliberacao": 2, "pauta": 1}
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
        if not os.path.exists(f) and os.path.exists(f"{pasta(ag)}/atas_pdf/{v['arquivo']}"): f = f"{pasta(ag)}/atas_pdf/{v['arquivo']}"
        if not os.path.exists(f): continue
        pdf = open(f, "rb").read(4) == b"%PDF"
        if not pdf and not f.endswith(".html"): continue
        if outro_ano(f"{url} {v.get('titulo', '')}", ano) and not str(v.get("data_reuniao", "")).startswith(ano): continue
        out.append(dict(url=url, titulo=v.get("titulo") or os.path.basename(url), arquivo=f, pdf=pdf,
                        numero=str(v.get("numero") or ""), reuniao=v.get("reuniao") or "", data_reuniao=v.get("data_reuniao") or ""))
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


def texto_doc(c, paginas=2):
    if c.get("pdf", True): return texto(c["arquivo"], paginas)
    h = open(c["arquivo"], encoding="utf-8", errors="ignore").read()
    i = h.find('id="content"'); h = h[i:] if i >= 0 else h
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", h)))[:20000]


def tipo_de(s):
    s = s.lower()
    if re.search(r"\bata\b|extrato", s): return "ata"
    if re.search(r"delibera|resultado|\bvoto", s): return "resultado"
    if "pauta" in s: return "pauta"
    return ""


def escolhe(lista, base, ano, fonte="Mac (atas_mac)"):
    """lista de (numero, data, tipo, cand) → uma entrada por reunião, preferência ata > resultado > pauta, PDF antes de HTML."""
    bnum, melhor = dict(base), {}
    for n, d, tp, c in lista:
        k = (PRIO.get(tp, 0), c.get("pdf", True), "copy" not in c["url"], len(c["url"]))
        if n not in melhor or k > melhor[n][0]: melhor[n] = (k, d, tp, c)
    return [dict(numero=n, data=bnum.get(n) or d, url=c["url"], tipo=tp, titulo=c["titulo"],
                 arquivo=os.path.relpath(c["arquivo"], RAIZ), na_base=n in bnum, fonte=fonte)
            for n, (_, d, tp, c) in sorted(melhor.items())]


PROC = re.compile(r"\d{5}\.\d{6}/\d{4}-\d{2}")
DIRETORIA = re.compile(r"^\s*(\d+)\s*ª?\s*Reuni[ãa]o\s+(Extraordin[áa]ria\s+)?de\s+Diretoria\s*$", re.I)


def ligar_antt(cands, base, ano):
    """ANTT: só «Nª Reunião (Extraordinária) de Diretoria» (cartão do índice gravado por atas_mac.py).
    Fora: deliberativa eletrônica, administrativa e votos de diretor. Documento principal = ata, senão pauta;
    pauta (quando há ata) e deliberações vão em «extras»; deliberação ligada ao item pelo nº de processo (pdftotext).
    Os PDFs usados são copiados para data/atas_pdf/ (+ indice.json), fora de data/atas_mac/ (não versionado)."""
    import shutil
    db = f"{pasta('antt')}/regulacao.db"
    itens = {}
    if os.path.exists(db):
        for num, proc, item in sqlite3.connect(db).execute(
                "select r.numero, i.processo, i.item from itens i join reunioes r on r.id=i.reuniao_id where substr(r.data,1,4)=?", (ano,)):
            for pr in PROC.findall(proc or ""): itens.setdefault((str(num), pr), item)
    grupos = {}
    for c in cands:
        m = DIRETORIA.match(c.get("reuniao") or "")
        if not m: continue
        t = c["titulo"].split(" - ", 1)[-1]
        if re.search(r"\bvoto\b", t, re.I): continue
        n = f"{m.group(1)}ª Extraordinária" if m.group(2) else m.group(1)
        tp = "ata" if re.match(r"ata\b", t, re.I) else "pauta" if re.match(r"pauta\b", t, re.I) else \
             "deliberacao" if re.search(r"delibera[çc][ãa]o", t, re.I) else ""
        if not tp: continue
        grupos.setdefault(n, []).append((tp, c))
    bnum = dict(base); dest = f"{RAIZ}/data/atas_pdf"; os.makedirs(dest, exist_ok=True)
    ip = f"{dest}/indice.json"; idx = json.load(open(ip)) if os.path.exists(ip) else {}

    def copia(c):
        arq = os.path.basename(c["arquivo"]); shutil.copyfile(c["arquivo"], f"{dest}/{arq}")
        idx[c["url"]] = dict(titulo=c["titulo"], reuniao=c.get("reuniao"), numero=c.get("numero"), data_reuniao=c.get("data_reuniao"),
                             arquivo=arq, status="ok", origem="data/atas_mac/antt (Mac)")
        return os.path.relpath(f"{dest}/{arq}", RAIZ)
    out = []
    for n, L in sorted(grupos.items()):
        L.sort(key=lambda x: -PRIO.get(x[0], 0))
        princ = next((x for x in L if x[0] == "ata"), None) or next((x for x in L if x[0] == "pauta"), None)
        if not princ: continue
        tp, c = princ
        extras = []
        for tp2, c2 in L:
            if c2 is c: continue
            e = dict(tipo=tp2, url=c2["url"], titulo=c2["titulo"], arquivo=copia(c2))
            if tp2 == "deliberacao":
                procs = PROC.findall(texto(c2["arquivo"], 3))
                e["processo"] = procs[0] if procs else ""
                e["item"] = next((itens[(n, p)] for p in procs if (n, p) in itens), "")
            extras.append(e)
        out.append(dict(numero=n, data=bnum.get(n) or c.get("data_reuniao") or "", url=c["url"], tipo=tp, titulo=c["titulo"],
                        arquivo=copia(c), na_base=n in bnum, fonte="Mac (atas_mac)", extras=extras))
    json.dump(idx, open(ip, "w"), ensure_ascii=False, indent=1)
    return out


def ligar_ans(cands, base, ano):
    """ANS: nº na página «deliberacoes-da-645a-reuniao…» ou no arquivo (Pauta_633_DICOL…, Pauta_DICOL640…);
    extraordinárias: «Nª Reunião Extraordinária» casa com a base pelo nº ordinal da extraordinária."""
    bnum = dict(base)
    ext_base = {re.match(r"(\d+)", n).group(1): n for n in bnum if re.search(r"extra", n, re.I)}
    lista = []
    for c in cands:
        nomearq = c["url"].rstrip("/").replace("/view", "").rsplit("/", 1)[-1]
        alvo = f"{c['titulo']} {nomearq}"
        ex = re.search(r"(\d{1,2})\s*[ªa]?[_\s-]*reuni[ãa]?o?[_\s-]*extra", alvo, re.I) or re.search(r"(\d{1,2})[_\s]*Reuni\w*Extra", alvo, re.I)
        if ex:
            n = ext_base.get(ex.group(1))
            if not n: continue
        else:
            m = re.search(r"(?<!\d)(6\d\d)(?!\d)", nomearq) or re.search(r"(?<!\d)(6\d\d)\s*[ªa]?\s*reuni", alvo, re.I)
            if not m: continue
            n = m.group(1)
        tp = tipo_de(alvo) or "documento"
        ds = datas(texto_doc(c)[:3000], ano)
        lista.append((n, ds[0] if ds else "", tp, c))
    return escolhe(lista, base, ano)


def ligar_generico(cands, base, ano):
    bnum, bdat = dict(base), {d: n for n, d in base}
    out = []
    for c in cands:
        t = c["titulo"] + "\n" + texto_doc(c)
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


def ligar_anac(cands, base, ano):
    """ANAC: páginas HTML do sistema Santos Dumont (SD_<id>_<título>.html em data/anac/atas_pdf/, índice
    data/atas_mac/anac/indice.json). Cada página = pauta + deliberação de cada item (+ links de ata/voto).
    Presencial «Nª Reunião Deliberativa» casa com a base pelo nº; eletrônicas («Nª Eletrônica») e extraordinárias
    («Nª Eletrônica Extraordinária») não têm vídeo e entram como só documento (na_base=false)."""
    bnum = dict(base)
    pres = {}
    for n in bnum:
        m = re.match(r"\s*(\d+)", n)
        if m and not re.search(r"eletr|extra", n, re.I): pres.setdefault(m.group(1), n)
    out = []
    for c in cands:
        t = texto_doc(c)
        m = re.search(r"(\d+)\s*ª\s*Reuni[ãa]o Deliberativa( Eletr[ôo]nica)?( Extraordin[áa]ria)? da Diretoria Colegiada da ANAC", t)
        if not m: print(f"  anac: título não reconhecido em {os.path.basename(c['arquivo'])}"); continue
        k = m.group(1)
        if m.group(2): n = f"{k}ª Eletrônica Extraordinária" if m.group(3) else f"{k}ª Eletrônica"
        else: n = pres.get(k) or (f"{k}ª Extraordinária" if m.group(3) else k)
        ds = datas(t[m.end():m.end() + 200], ano)
        if not ds: continue
        tp = "resultado" if re.search(r"Delibera[çc][ãa]o:\s*\S", t) else "pauta"
        out.append(dict(numero=n, data=bnum.get(n) or ds[0], url=c["url"], tipo=tp, titulo=c["titulo"],
                        arquivo=os.path.relpath(c["arquivo"], RAIZ), na_base=n in bnum, fonte="Mac (Santos Dumont)"))
    return out


def ligar(ag, ano="2026"):
    cands = candidatos(ag, ano)
    if not cands: return 0
    base = reunioes_base(ag, ano)
    f_lig = {"antaq": ligar_antaq, "antt": ligar_antt, "ans": ligar_ans, "anac": ligar_anac}.get(ag, ligar_generico)
    novos = f_lig(cands, base, ano)
    if ag != "antt" and novos:  # data/atas_mac/ não vai ao git: copia os documentos usados para data/<ag>/atas_pdf/
        import shutil
        dest = f"{pasta(ag)}/atas_pdf"; os.makedirs(dest, exist_ok=True)
        ip = f"{dest}/indice.json"; idx = json.load(open(ip)) if os.path.exists(ip) else {}
        for x in novos:
            src = f"{RAIZ}/{x['arquivo']}"
            if not os.path.exists(src): continue
            arq = os.path.basename(src)
            if "/atas_mac/" in src: shutil.copyfile(src, f"{dest}/{arq}")
            elif os.path.dirname(src) != dest: continue
            idx[x["url"]] = dict(titulo=x["titulo"], numero=x["numero"], data_reuniao=x["data"], arquivo=arq, status="ok", origem=f"data/atas_mac/{ag} (Mac)")
            x["arquivo"] = os.path.relpath(f"{dest}/{arq}", RAIZ)
        json.dump(idx, open(ip, "w"), ensure_ascii=False, indent=1)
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
    print(f"{ag}: {len(cands)} documentos de {ano} no Mac → {len(novos)} reuniões ligadas ({sum(1 for x in novos if x['na_base'])} na base)")
    return len(novos)


if __name__ == "__main__":
    ano = sys.argv[sys.argv.index("--ano") + 1] if "--ano" in sys.argv else "2026"
    ags = [x for x in sys.argv[1:] if not x.startswith("--") and x != ano] or sorted(os.listdir(f"{RAIZ}/data/atas_mac"))
    for ag in ags: ligar(ag, ano)
