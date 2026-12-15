#!/usr/bin/env python3
"""Mac (só leitura pública, sem senha): baixa atas/pautas/deliberações de 2026 das agências cujos sites a nuvem não abre
(ANTT, ANEEL, ANAC, ANATEL, ANA, ANS, ANTAQ). Parte das páginas-índice oficiais, segue links até 2 níveis dentro dos
domínios da agência e baixa os PDFs (ou páginas) de 2026 com «ata», «pauta», «delibera», «resultado» ou «extrato».
Saída: data/atas_mac/<ag>/*.pdf + indice.json (url, título do link, data da coleta, status). A nuvem liga cada PDF à reunião.
Uso: python3 pipeline/atas_mac.py [--teste] [--ag aneel]   (--teste só lista o que acharia, sem baixar PDFs)"""
import json, os, re, sys, time, datetime, html, urllib.request, urllib.parse
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D0 = f"{R}/data/atas_mac"
ANO = "2026"
SEMENTES = {
 "aneel":  ["https://www.gov.br/aneel/pt-br/reunioes-publicas/pautas-e-atas", "https://www2.aneel.gov.br/aplicacoes_liferay/reunioes_publicas/"],
 "antt":   ["https://portal.antt.gov.br/web/guest/reunioes-da-diretoria", "https://www.gov.br/antt/pt-br/composicao/diretoria-colegiada"],
 "anac":   ["https://www.gov.br/anac/pt-br/acesso-a-informacao/institucional/reunioes-da-diretoria/reunioes-deliberativas/2026", "https://www.gov.br/anac/pt-br/acesso-a-informacao/institucional/reunioes-da-diretoria/reunioes-deliberativas-eletronicas/2026", "https://www.gov.br/anac/pt-br/acesso-a-informacao/institucional/reunioes-da-diretoria"],
 "anatel": ["https://www.gov.br/anatel/pt-br/composicao/conselho-diretor"],
 "ana":    ["https://www.gov.br/ana/pt-br/acesso-a-informacao/institucional/reuniao-deliberativa/atas-das-reunioes-deliberativas", "https://www.ana.gov.br/todos-os-documentos-do-portal/documentos-sre/reunioes-deliberativas"],
 "ans":    ["https://www.gov.br/ans/pt-br/acesso-a-informacao/transparencia-e-prestacao-de-contas/reunioes-da-diretoria-da-ans"],
 "antaq":  ["https://www.gov.br/antaq/pt-br/acesso-a-informacao/institucional/reunioes-deliberativas", "https://sophia.antaq.gov.br/"],
}
DOM = {"aneel": ("aneel.gov.br",), "antt": ("antt.gov.br",), "anac": ("gov.br/anac", "anac.gov.br"), "anatel": ("gov.br/anatel", "anatel.gov.br"),
       "ana": ("gov.br/ana/", "ana.gov.br"), "ans": ("gov.br/ans", "ans.gov.br"), "antaq": ("gov.br/antaq", "antaq.gov.br")}
CHAVE = re.compile(r"\bata\b|atas|pauta|delibera|resultado|extrato|reuni[ãa]o|\brod\d", re.I)
FORA = re.compile(r"distribuicao|sustentacao|transmissao|@@|/@", re.I)
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"}
def get(u):
    r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60)
    return r.read(), r.headers.get("Content-Type", ""), r.geturl()
def links(htm, base):
    for m in re.finditer(r'<a\b[^>]*href="([^"#]+)"[^>]*>(.*?)</a>', htm, re.S | re.I):
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m.group(2)))).strip()
        yield urllib.parse.urljoin(base, html.unescape(m.group(1))), t
def nome(u, t):
    u = re.sub(r"/(@@download/file|view)$", "", u)
    s = re.sub(r"[^0-9A-Za-z]+", "_", (t or "") + "_" + u.rsplit("/", 1)[-1])
    s = re.sub(r"(_pdf)+$", "", s, flags=re.I).strip("_")[-116:].strip("_")
    return s + ".pdf"  # extensão de verdade (antes ficava «..._pdf» sem ponto)
def outro_ano(alvo):
    """True se o link/título cita um ano 20xx diferente de ANO (sem ano no nome: fica)."""
    return any(y != ANO for y in re.findall(r"(?<!\d)(20\d\d)(?!\d)", alvo))
def agencia(ag, teste):
    D = f"{D0}/{ag}"; os.makedirs(D, exist_ok=True)
    idx_p = f"{D}/indice.json"; idx = json.load(open(idx_p)) if os.path.exists(idx_p) else {}
    vistos, fila, achados = set(), [(u, 0) for u in SEMENTES[ag]], {}
    while fila and len(vistos) < 60:  # teto por agência (cerca de 2 min)
        u, nv = fila.pop(0)
        if u in vistos: continue
        vistos.add(u)
        try: b, ct, final = get(u); time.sleep(2)
        except Exception as e: idx[u] = {"tipo": "pagina", "status": "erro", "erro": str(e)[:200], "data": str(datetime.date.today())}; print(f"  x {u} ({e})"); continue
        if "pdf" in ct.lower(): continue
        htm = b.decode("utf-8", "ignore")
        if "www.gov.br/" in final and "++api++" not in final:
            try:
                j = get(re.sub(r"(www\.gov\.br/[^/]+/)", r"\1++api++/", final, count=1))[0].decode("utf-8", "ignore")
                htm += "".join(f'<a href="{x.replace("/++api++", "")}">{x}</a>' for x in set(re.findall(r'"@id":\s*"([^"]+)"', j)))
            except Exception: pass
        if nv == 0: open(f"{D}/indice_{len(vistos)}.html", "w").write(htm)
        for l, t in links(htm, final):
            pu = urllib.parse.urlparse(l); hp = pu.netloc + pu.path
            if not any(d in hp for d in DOM[ag]): continue
            alvo = f"{l} {t}"
            if re.search(r"\.pdf(/@@download/file|/view)?$", pu.path.lower()):
                if CHAVE.search(alvo) and not outro_ano(alvo): achados[l] = t  # descarta qualquer 20xx ≠ ANO; sem ano no nome fica
            elif nv < 2 and not FORA.search(l) and (ANO in alvo or CHAVE.search(alvo)) and l not in vistos: fila.append((l, nv + 1))
    print(f"{ag}: {len(vistos)} páginas, {len(achados)} documentos de {ANO}")
    for l, t in sorted(achados.items()):
        if teste: print(f"  - {t[:70]} | {l}"); continue
        if idx.get(l, {}).get("status") == "ok": continue
        try:
            b = ct = None
            for cand in ([re.sub(r"/(view|@@download/file)$", "", l) + "/@@download/file"] if "gov.br/" in l else []) + [l]:
                b, ct, _ = get(cand); time.sleep(1.5)
                if b[:4] == b"%PDF": break  # gov.br devolve a página HTML do visualizador no link «.pdf»
            if b[:4] != b"%PDF": raise ValueError(f"não é PDF ({ct})")
            arq = nome(l, t); open(f"{D}/{arq}", "wb").write(b)
            idx[l] = {"tipo": "documento", "titulo": t, "arquivo": arq, "content_type": ct, "bytes": len(b), "status": "ok", "data": str(datetime.date.today())}
        except Exception as e: idx[l] = {"tipo": "documento", "titulo": t, "status": "erro", "erro": str(e)[:200], "data": str(datetime.date.today())}
    if not teste: json.dump(idx, open(idx_p, "w"), ensure_ascii=False, indent=1)
if __name__ == "__main__":
    teste = "--teste" in sys.argv
    ags = [sys.argv[sys.argv.index("--ag") + 1]] if "--ag" in sys.argv else list(SEMENTES)
    for ag in ags: agencia(ag, teste)
    print("Pronto. Agora: git add data/atas_mac && git commit -m 'Atas 2026: Mac' && git push")
