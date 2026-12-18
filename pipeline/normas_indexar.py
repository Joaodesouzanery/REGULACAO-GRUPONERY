#!/usr/bin/env python3
"""Indexa as normas do DOU (data/normas/<ag>/indice.jsonl + .txt) num banco SEPARADO e pequeno: data/normas/normas.db (FTS5).
Fora do regulacao.db de propósito (não pesa nele). Regerável: python3 pipeline/normas_indexar.py
Uso (consulta): python3 pipeline/normas_indexar.py busca "reequilíbrio|tarifa" [--ag aneel] [--dias 30] [--tipo Resolução]
"""
import argparse, glob, json, os, re, sqlite3, sys, datetime
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
DB = "data/normas/normas.db"
TIPOS_NORMA = {"Resolução", "Deliberação", "Instrução Normativa", "Portaria", "Aviso de Consulta Pública", "Ato Normativo", "Edital", "Súmula"}

def limpa(t):
    t = re.sub(r"^DOU[^\n]*\n(PDF[^\n]*\n)?", "", t.strip())
    return re.sub(r"\s+", " ", t).strip()

def indexar():
    if os.path.exists(DB): os.remove(DB)
    c = sqlite3.connect(DB)
    c.execute("create table normas (id integer primary key, agencia text, data text, edicao text, tipo text, identifica text, orgao text, pagina text, url text, id_materia text, arquivo text, texto text, norma int)")
    c.execute("create virtual table normas_fts using fts5(identifica, texto, content='normas', content_rowid='id', tokenize='unicode61 remove_diacritics 2')")
    n = 0
    for f in sorted(glob.glob("data/normas/*/indice.jsonl")):
        for l in open(f, encoding="utf-8"):
            if not l.strip(): continue
            d = json.loads(l)
            arq = d.get("arquivo") or ""
            texto = limpa(open(arq, encoding="utf-8", errors="ignore").read())[:6000] if arq and os.path.exists(arq) else ""
            # tira o cabeçalho repetido («RESOLUÇÃO Nº X RESOLUÇÃO Nº X ...»)
            tipo = d.get("tipo_ato") or ""
            c.execute("insert into normas (agencia, data, edicao, tipo, identifica, orgao, pagina, url, id_materia, arquivo, texto, norma) values (?,?,?,?,?,?,?,?,?,?,?,?)",
                      (d.get("agencia"), d.get("data"), d.get("edicao"), tipo, d.get("identifica"), d.get("orgao"), d.get("pagina"), d.get("url_pdf"), d.get("id_materia"), arq, texto, 1 if tipo in TIPOS_NORMA else 0))
            n += 1
    c.execute("insert into normas_fts(rowid, identifica, texto) select id, identifica, texto from normas")
    c.execute("create index ix_normas_ag_data on normas(agencia, data)")
    c.commit(); c.execute("vacuum"); c.close()
    print(f"{n} atos indexados em {DB} ({os.path.getsize(DB)//1024} KB)")

def busca(regex, ag=None, dias=None, tipo=None, so_normas=False, limite=20):
    """Atos cujo texto casa com a regex (Python, sem acento no padrão não é necessário: compara em minúsculas). Retorna linhas dict."""
    if not os.path.exists(DB): indexar()
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    rx = re.compile(regex, re.I)
    q = "select * from normas where 1=1"; par = []
    if ag: q += " and agencia=?"; par.append(ag)
    if tipo: q += " and tipo=?"; par.append(tipo)
    if so_normas: q += " and norma=1"
    if dias: q += " and data>=?"; par.append((datetime.date.today() - datetime.timedelta(days=dias)).isoformat())
    out = []
    for r in c.execute(q + " order by data desc", par):
        m = rx.search(f"{r['identifica']} {r['texto']}")
        if m:
            out.append(dict(r, trecho=r["texto"][max(0, m.start() - 80 - len(r["identifica"]) - 1):][:300] if m.start() > len(r["identifica"]) else r["texto"][:300], achado=m.group(0)))
            if len(out) >= limite: break
    return out

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "busca":
        ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("regex"); ap.add_argument("--ag"); ap.add_argument("--dias", type=int); ap.add_argument("--tipo"); ap.add_argument("--so-normas", action="store_true")
        a = ap.parse_args()
        for r in busca(a.regex, a.ag, a.dias, a.tipo, a.so_normas, 30):
            print(f"{r['data']} {r['agencia'].upper():7} {r['tipo']:12} {r['identifica'][:70]} | «{r['achado']}» | {r['url']}")
    else:
        indexar()
