#!/usr/bin/env python3
"""Mac (só leitura pública, sem senha): baixa atas/pautas/deliberações de 2026 das agências cujos sites a nuvem não abre
(ANTT, ANEEL, ANAC, ANATEL, ANA, ANS, ANTAQ). Parte das páginas-índice oficiais, segue links até 2 níveis dentro dos
domínios da agência e baixa os documentos de 2026 com «ata», «pauta», «delibera», «resultado» ou «extrato».
- ANTT (portal.antt.gov.br, Liferay): lê os cartões do índice (nº/título/data de cada reunião), pagina (…_cur=N) enquanto
  houver reunião de ANO, entra em cada página de reunião de ANO e baixa os links de documento do Liferay (/documents/,
  /c/document_library/, ?download, get_file) e do anttlegis (abrirTextoAto).
- ANS (gov.br): busca RSS do gov.br (search_rss) + páginas «deliberacoes-da-Nª-reuniao…» (HTML oficial com o resultado
  item a item, salvo como .html) e pautas Pauta_*.pdf.
- Página HTML oficial de deliberações/resultado vale como documento (.html). Arquivo que começa com %PDF → .pdf.
Saída: data/atas_mac/<ag>/* + indice.json (url, título, reunião, data, status). A nuvem liga cada documento à reunião.
Uso: python3 pipeline/atas_mac.py [--teste] [--ag antt]        (--teste só lista o que acharia, sem baixar)
     python3 pipeline/atas_mac.py --importar ~/Downloads/atas_anac --ag anac   (PDFs salvos à mão no navegador: ANAC/ANATEL)"""
import json, os, re, sys, time, datetime, html, shutil, urllib.request, urllib.parse
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D0 = f"{R}/data/atas_mac"
ANO = "2026"; TETO = 120
_RSS = "https://www.gov.br/ans/pt-br/search_rss?SearchableText={q}&sort_on=effective&sort_order=reverse&b_size=20&b_start:int={b}"
SEMENTES = {
 "aneel":  ["https://www.gov.br/aneel/pt-br/reunioes-publicas/pautas-e-atas", "https://www2.aneel.gov.br/aplicacoes_liferay/reunioes_publicas/"],
 "antt":   ["https://portal.antt.gov.br/web/guest/reunioes-da-diretoria"],
 "anac":   ["https://www.gov.br/anac/pt-br/acesso-a-informacao/institucional/reunioes-da-diretoria/reunioes-deliberativas/2026", "https://www.gov.br/anac/pt-br/acesso-a-informacao/institucional/reunioes-da-diretoria/reunioes-deliberativas-eletronicas/2026", "https://www.gov.br/anac/pt-br/acesso-a-informacao/institucional/reunioes-da-diretoria"],
 "anatel": ["https://www.gov.br/anatel/pt-br/composicao/conselho-diretor"],
 "ana":    ["https://www.gov.br/ana/pt-br/acesso-a-informacao/institucional/reuniao-deliberativa/atas-das-reunioes-deliberativas", "https://www.ana.gov.br/todos-os-documentos-do-portal/documentos-sre/reunioes-deliberativas"],
 "ans":    ["https://www.gov.br/ans/pt-br/acesso-a-informacao/transparencia-e-prestacao-de-contas/reunioes-da-diretoria-da-ans",
            "https://www.gov.br/ans/pt-br/acesso-a-informacao/transparencia-e-prestacao-de-contas/reunioes-da-diretoria-da-ans/reunioes-da-diretoria-da-ans-1"]
           + [_RSS.format(q=q, b=b) for q in ("delibera%C3%A7%C3%B5es+reuni%C3%A3o+diretoria+colegiada", "pauta+dicol+2026", "extrato+ata+reuni%C3%A3o+dicol")
              for b in (0, 20, 40, 60, 80)],
 "antaq":  ["https://www.gov.br/antaq/pt-br/acesso-a-informacao/institucional/reunioes-deliberativas", "https://sophia.antaq.gov.br/"],
}
DOM = {"aneel": ("aneel.gov.br",), "antt": ("antt.gov.br",), "anac": ("gov.br/anac", "anac.gov.br"), "anatel": ("gov.br/anatel", "anatel.gov.br"),
       "ana": ("gov.br/ana/", "ana.gov.br"), "ans": ("gov.br/ans", "ans.gov.br"), "antaq": ("gov.br/antaq", "antaq.gov.br")}
CHAVE = re.compile(r"\bata\b|atas|pauta|delibera|resultado|extrato|reuni[ãa]o|\brod\d|dicol", re.I)
FORA = re.compile(r"distribuicao|sustentacao|transmissao|@@|/@|sharer|whatsapp|twitter|linkedin", re.I)
DOC_LIFERAY = re.compile(r"/documents/|/c/document_library/|[?&]download|get_file|abrirTextoAto", re.I)
PAG_DOC = re.compile(r"deliberac(?:oes|ao)-d[ao]-|/resultado-d[ao]-", re.I)  # página HTML oficial que vale como documento
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"}
hoje = lambda: str(datetime.date.today())


def get(u):
    r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60)
    return r.read(), r.headers.get("Content-Type", ""), r.geturl()


def limpa(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def links(htm, base):
    for m in re.finditer(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', htm, re.S | re.I):
        t = limpa(m.group(2)) or limpa(re.search(r'title="([^"]*)"', m.group(0)).group(1) if 'title="' in m.group(0) else "")
        yield urllib.parse.urljoin(base, html.unescape(m.group(1))), t
    for m in re.finditer(r"<item\b.*?</item>", htm, re.S | re.I):  # RSS (search_rss do gov.br)
        l = re.search(r"<link>([^<]+)</link>", m.group(0)); t = re.search(r"<title>(.*?)</title>", m.group(0), re.S)
        if l: yield html.unescape(l.group(1).strip()), limpa(t.group(1)) if t else ""


def antt_indice(htm, base):
    """Cartões do índice de reuniões do portal ANTT (Liferay) → ([{url, titulo, numero, data, tipo}], [páginas seguintes]).
    Cada cartão: «Data Publicação: dd/mm/aaaa» + data da reunião (dd/mm/aaaa) + <h6>tipo</h6> + <a href=/reuniao/...><h4>Nª …</h4>."""
    reun, vistos = [], set()
    partes = re.split(r'(?=<div class="cartao-reuniao)', htm)
    for p in partes[1:]:
        a = re.search(r'href="([^"#]*/reuniao/-/asset_publisher/[^"#]+)"[^>]*>\s*<h4>(.*?)</h4>', p, re.S)
        if not a: continue
        u = urllib.parse.urljoin(base, html.unescape(a.group(1)))
        if u in vistos: continue
        vistos.add(u)
        ds = re.findall(r"(\d{2})/(\d{2})/(20\d\d)", re.sub(r"Data Publica[çc][ãa]o:\s*\d{2}/\d{2}/\d{4}", "", p))
        d = f"{ds[0][2]}-{ds[0][1]}-{ds[0][0]}" if ds else ""
        t = limpa(a.group(2)); n = re.match(r"(\d+)", t)
        tp = re.search(r"<h6>(.*?)</h6>", p, re.S)
        reun.append(dict(url=u, titulo=t, numero=n.group(1) if n else "", data=d, tipo=limpa(tp.group(1)) if tp else ""))
    pags = []
    for m in re.finditer(r'href="([^"]*_cur=(\d+)[^"]*)"', htm):
        u = urllib.parse.urljoin(base, html.unescape(m.group(1)))
        if u not in pags: pags.append((int(m.group(2)), u))
    pags = [u for _, u in sorted(set(pags))]
    return reun, pags


def ext(b, ct):
    if b[:4] == b"%PDF": return ".pdf"
    if b"<html" in b[:3000].lower() or "html" in ct.lower(): return ".html"
    return None


def nome(u, t, e=".pdf"):
    u = re.sub(r"/(@@download/file|view)$", "", u)
    s = re.sub(r"[^0-9A-Za-z]+", "_", (t or "") + "_" + u.split("?")[0].rstrip("/").rsplit("/", 1)[-1])
    s = re.sub(r"(_pdf|_html)+$", "", s, flags=re.I).strip("_")[-116:].strip("_")
    return s + e


def outro_ano(alvo):
    """True se o link/título cita só anos 20xx diferentes de ANO (sem ano no nome: fica)."""
    ys = re.findall(r"(?<!\d)(20\d\d)(?!\d)", alvo)
    return bool(ys) and ANO not in ys


def baixar(l):
    """Baixa um documento; gov.br devolve a página do visualizador no link «.pdf»: tenta @@download/file antes."""
    b = ct = None
    cands = ([re.sub(r"/(view|@@download/file)$", "", l) + "/@@download/file"] if "gov.br/" in l and re.search(r"\.pdf(/view)?$", l, re.I) else []) + [re.sub(r"/view$", "", l), l]
    for cand in dict.fromkeys(cands):
        try: b, ct, _ = get(cand); time.sleep(1.5)
        except Exception: continue
        if b[:4] == b"%PDF": break
    return b, ct


def agencia(ag, teste):
    D = f"{D0}/{ag}"; os.makedirs(D, exist_ok=True)
    idx_p = f"{D}/indice.json"; idx = json.load(open(idx_p)) if os.path.exists(idx_p) else {}
    vistos, fila, achados = set(), [(u, 0, {}) for u in SEMENTES[ag]], {}
    n_ind = 0
    while fila and len(vistos) < TETO:
        fila.sort(key=lambda x: (x[1], ANO not in x[0] and ANO not in x[2].get("data", "")))  # nível, depois links com ANO primeiro
        u, nv, meta = fila.pop(0)
        if u in vistos: continue
        vistos.add(u)
        try: b, ct, final = get(u); time.sleep(2)
        except Exception as e: idx[u] = {"tipo": "pagina", "status": "erro", "erro": str(e)[:200], "data": hoje()}; print(f"  x {u} ({e})"); continue
        if b[:4] == b"%PDF": continue
        htm = b.decode("utf-8", "ignore")
        if "www.gov.br/" in final and "++api++" not in final and "search_rss" not in final:
            try:
                j = get(re.sub(r"(www\.gov\.br/[^/]+/)", r"\1++api++/", final, count=1))[0].decode("utf-8", "ignore")
                htm += "".join(f'<a href="{x.replace("/++api++", "")}">{x}</a>' for x in set(re.findall(r'"@id":\s*"([^"]+)"', j)))
            except Exception: pass
        if nv == 0 or meta.get("indice"): n_ind += 1; open(f"{D}/indice_{n_ind}.html", "w").write(htm)
        if ag == "antt" and "/reuniao/-/" not in final:  # índice do portal ANTT: cartões + paginação
            reun, pags = antt_indice(htm, final)
            for r in reun:
                if r["data"][:4] == ANO and r["url"] not in vistos: fila.append((r["url"], 1, r))
            if reun and any(r["data"][:4] >= ANO for r in reun):
                for p in pags:
                    if p not in vistos and p != final: fila.append((p, 0, {"indice": 1}))
            print(f"  antt índice: {len(reun)} reuniões ({sum(r['data'][:4] == ANO for r in reun)} de {ANO})")
            continue
        for l, t in links(htm, final):
            l = l.split("#")[0]
            pu = urllib.parse.urlparse(l); hp = pu.netloc + pu.path
            if not any(d in hp for d in DOM[ag]) or FORA.search(l.replace("/@@download/file", "")): continue
            alvo = f"{l} {t} {meta.get('titulo', '')}"
            if outro_ano(f"{l} {t}") and not meta.get("data", "").startswith(ANO): continue
            if ag == "ans" and (re.search(r"participacao-da-sociedade|camaras-e-grupos", l) or (ANO not in alvo and not re.search(r"(?<!\d)6[3-9]\d(?!\d)", l))):
                continue  # ANS: busca RSS traz pautas antigas sem ano no nome; fica só ANO ou nº de reunião ≥ 630 (2026)
            pdf = re.search(r"\.pdf(/@@download/file|/view)?$", pu.path.lower())
            if ag == "antt" and meta.get("numero") and (pdf or DOC_LIFERAY.search(l)):
                achados[l] = dict(titulo=f"{meta['titulo']} - {t}".strip(" -"), reuniao=meta["titulo"], numero=meta["numero"], data_reuniao=meta["data"])
            elif pdf:
                if CHAVE.search(alvo): achados[l] = dict(titulo=t)
            elif PAG_DOC.search(pu.path) and ("gov.br" in pu.netloc):
                achados[l] = dict(titulo=t, pagina_documento=True)
            elif nv < 2 and (ANO in alvo or CHAVE.search(alvo)) and l not in vistos: fila.append((l, nv + 1, {}))
    print(f"{ag}: {len(vistos)} páginas, {len(achados)} documentos de {ANO}")
    for l, m in sorted(achados.items()):
        if teste: print(f"  - {m['titulo'][:80]} | {l}"); continue
        if idx.get(l, {}).get("status") == "ok": continue
        try:
            b, ct = baixar(l)
            if b is None: raise ValueError("não abriu")
            e = ext(b, ct or "")
            if e is None: raise ValueError(f"tipo desconhecido ({ct})")
            if e == ".html" and not (m.get("pagina_documento") or ag == "antt"): raise ValueError(f"não é PDF ({ct})")
            arq = nome(l, m["titulo"], e); open(f"{D}/{arq}", "wb").write(b)
            idx[l] = dict(m, tipo="documento", arquivo=arq, content_type=ct, bytes=len(b), status="ok", data=hoje())
        except Exception as ex: idx[l] = dict(m, tipo="documento", status="erro", erro=str(ex)[:200], data=hoje())
    if not teste: json.dump(idx, open(idx_p, "w"), ensure_ascii=False, indent=1)


SD = "https://santosdumont.anac.gov.br/menu/f?p=107101:139:0:::139:P139_ID_REUNIAO_DIRETORIA:{}"


def anac_sd(teste, ini=4850, fim=12000, folga=600):
    """ANAC: página pública de cada reunião no sistema Santos Dumont (pauta + ata + documentos por processo).
    Percorre os IDs, guarda a página (.html) das reuniões de ANO e os PDFs/arquivos linkados nela."""
    D = f"{D0}/anac"; os.makedirs(D, exist_ok=True)
    idx_p = f"{D}/indice.json"; idx = json.load(open(idx_p)) if os.path.exists(idx_p) else {}
    n = vazios = seguidos = 0
    PUB = f"{R}/data/anac/atas_pdf"; os.makedirs(PUB, exist_ok=True)  # cópia versionada (páginas pequenas) para a nuvem ligar
    for i in range(ini, fim):
        if seguidos >= folga: print(f"  parou no ID {i}: {folga} IDs seguidos sem reunião"); break
        u = SD.format(i)
        if idx.get(u, {}).get("status") == "ok":
            n += 1; seguidos = 0
            for v in idx.values():
                if v.get("id_sd") == i and v.get("arquivo") and os.path.exists(f"{D}/{v['arquivo']}"): shutil.copyfile(f"{D}/{v['arquivo']}", f"{PUB}/{v['arquivo']}")
            continue
        try: b, ct, final = get(u); time.sleep(1.5)
        except Exception as e: print(f"  x {i} ({e})"); continue
        htm = b.decode("utf-8", "ignore"); t = limpa(re.search(r"<title>(.*?)</title>", htm, re.S | re.I).group(1)) if "<title" in htm.lower() else ""
        tit = next((limpa(m) for m in re.findall(r"(\d+ª\s*Reuni[ãa]o[^<]{0,160})", htm)), "")
        if not tit: vazios += 1; seguidos += 1; continue
        seguidos = 0
        if not re.search(r"/" + ANO + r"\b|\b" + ANO + r"\b", htm[:20000]): continue
        print(f"  {i}: {tit[:90]}")
        if teste: n += 1; continue
        arq = f"SD_{i}_" + re.sub(r"[^0-9A-Za-z]+", "_", tit)[:80].strip("_") + ".html"
        open(f"{D}/{arq}", "wb").write(b); open(f"{PUB}/{arq}", "wb").write(b)
        idx[u] = dict(tipo="documento", titulo=tit, arquivo=arq, pagina_documento=True, id_sd=i, status="ok", data=hoje()); n += 1
        for l, tt in links(htm, final):
            if not re.search(r"\.pdf|apex_util\.get_blob|download|f\?p=107101:\d+.*(ATA|DOC|ARQ)", l, re.I) or idx.get(l, {}).get("status") == "ok": continue
            try:
                b2, ct2 = baixar(l); e = ext(b2, ct2 or "") if b2 else None
                if e != ".pdf": continue
                a2 = f"SD_{i}_" + re.sub(r"[^0-9A-Za-z]+", "_", tt or "doc")[:70].strip("_") + f"_{len(idx)}.pdf"
                open(f"{D}/{a2}", "wb").write(b2); open(f"{PUB}/{a2}", "wb").write(b2)
                idx[l] = dict(tipo="documento", titulo=f"{tit} - {tt}", reuniao=tit, arquivo=a2, id_sd=i, status="ok", data=hoje())
            except Exception: pass
        json.dump(idx, open(idx_p, "w"), ensure_ascii=False, indent=1)
    print(f"anac (Santos Dumont): {n} reuniões de {ANO}; {vazios} IDs vazios")


def importar(pasta, ag):
    """Copia PDFs/HTML salvos à mão no navegador para data/atas_mac/<ag>/ e registra no indice.json (url = arquivo://nome)."""
    D = f"{D0}/{ag}"; os.makedirs(D, exist_ok=True)
    idx_p = f"{D}/indice.json"; idx = json.load(open(idx_p)) if os.path.exists(idx_p) else {}
    n = 0
    for f in sorted(os.listdir(os.path.expanduser(pasta))):
        src = os.path.join(os.path.expanduser(pasta), f)
        if not os.path.isfile(src): continue
        b = open(src, "rb").read(); e = ext(b, "")
        if e is None: print(f"  ignorado (não é PDF/HTML): {f}"); continue
        arq = re.sub(r"[^0-9A-Za-z]+", "_", os.path.splitext(f)[0]).strip("_")[-116:] + e
        shutil.copyfile(src, f"{D}/{arq}")
        idx[f"importado://{ag}/{f}"] = {"tipo": "documento", "titulo": os.path.splitext(f)[0], "arquivo": arq, "bytes": len(b),
                                       "status": "ok", "origem": "importado do navegador (salvo à mão)", "data": hoje()}
        n += 1
    json.dump(idx, open(idx_p, "w"), ensure_ascii=False, indent=1)
    print(f"{ag}: {n} arquivos importados de {pasta}")


if __name__ == "__main__":
    teste = "--teste" in sys.argv
    ags = [sys.argv[sys.argv.index("--ag") + 1]] if "--ag" in sys.argv else list(SEMENTES)
    if "--importar" in sys.argv:
        if "--ag" not in sys.argv: sys.exit("use --importar <pasta> --ag <sigla>")
        importar(sys.argv[sys.argv.index("--importar") + 1], ags[0]); sys.exit()
    for ag in ags:
        if ag == "anac": anac_sd(teste)
        agencia(ag, teste)
    print("Pronto. PDFs/HTML de data/atas_mac/ ficam fora do git (.gitignore); suba só os índices:")
    print("  git add data/atas_mac/*/indice*.json data/anac/atas_pdf && git commit -m 'Atas 2026: Mac (índices)' && git push")
    print("No chat: pipeline/ligar_atas_mac.py copia os PDFs de reunião de diretoria usados para data/atas_pdf/ (ANTT).")
