"""Mandatos das 12 agências: início, fim, dias decorridos e dias que faltam HOJE, com situação da prova (ato do DOU).
Uso: python3 pipeline/prazos_mandatos.py [--ag anac,antt] [--nome texto] [--todos] [--hoje AAAA-MM-DD] [--md arquivo]
  sem --todos: só quem está em exercício hoje (início ≤ hoje e fim ≥ hoje ou sem fim). Ordem: quem sai primeiro.
Prova: «DOU conferido» = campo dou_conferido preenchido; «ato citado» = ato_dou sem conferência; «a confirmar» = sem ato.
Fonte: data/<ag>/mandatos.json (ANTT: data/mandatos.json). Somente leitura."""
import json, glob, os, sys, datetime, unicodedata
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _n(s): return "".join(c for c in unicodedata.normalize("NFD", str(s or "").lower()) if unicodedata.category(c) != "Mn")
def _d(s, fim=False):
    if not s: return None
    s = str(s)[:10]
    try:
        p = [int(x) for x in s.split("-")]
        if len(p) == 3: return datetime.date(*p)
        if len(p) == 2: return datetime.date(p[0] + (p[1] == 12), (p[1] % 12) + 1, 1) - datetime.timedelta(days=1) if fim else datetime.date(p[0], p[1], 1)
        if len(p) == 1: return datetime.date(p[0], 12, 31) if fim else datetime.date(p[0], 1, 1)
    except Exception: return None
def carregar():
    out = []
    arqs = {"antt": os.path.join(RAIZ, "data", "mandatos.json")}
    for f in sorted(glob.glob(os.path.join(RAIZ, "data", "*", "mandatos.json"))): arqs[os.path.basename(os.path.dirname(f))] = f
    for ag, f in arqs.items():
        if not os.path.exists(f): continue
        for x in json.load(open(f, encoding="utf-8")): x = dict(x); x["_ag"] = ag; out.append(x)
    return out
def linha(x, hoje):
    ini, fim = _d(x.get("inicio") or x.get("nomeacao_dou")), _d(x.get("fim") or x.get("fim_legal"), True)
    legal = _d(x.get("fim_legal"), True)
    sit = str(x.get("situacao") or "")
    ativo = bool(ini and ini <= hoje and (fim is None or fim >= hoje) and not sit.startswith("ex-") and "encerrada" not in sit)
    prova = "DOU conferido" if x.get("dou_conferido") else ("ato citado" if x.get("ato_dou") else "a confirmar")
    return {"ag": x["_ag"].upper(), "nome": x.get("nome_completo") or x.get("diretor"), "apelido": x.get("diretor"), "cargo": x.get("cargo") or "", "situacao": sit,
            "inicio": ini, "fim": fim, "fim_legal": legal, "fim_tipo": (x.get("fim_tipo") or "").split(":")[0].split("(")[0].strip()[:24] or ("legal" if x.get("fim_legal") and x.get("fim") == x.get("fim_legal") else ""),
            "decorridos": (hoje - ini).days if ini else None, "faltam": (fim - hoje).days if fim else None, "ativo": ativo, "prova": prova, "ato": x.get("ato_dou") or "", "url": x.get("ato_dou_url") or ""}
def f(d): return d.strftime("%d/%m/%Y") if d else "—"
def tabela(linhas, hoje):
    t = ["| Agência | Diretor (nome completo) | Cargo / situação | Início | Fim | Dias decorridos | Dias que faltam | Prova |", "|---|---|---|---|---|---:|---:|---|"]
    for l in linhas:
        fa = "sem fim definido" if l["faltam"] is None else (f'{l["faltam"]}' if l["faltam"] >= 0 else f'encerrado há {-l["faltam"]}')
        t.append(f'| {l["ag"]} | {l["nome"]} | {l["cargo"]} ({l["situacao"]}) | {f(l["inicio"])} | {f(l["fim"])}{" ("+l["fim_tipo"]+")" if l["fim_tipo"] else ""} | {l["decorridos"] if l["decorridos"] is not None else "—"} | {fa} | {l["prova"]} |')
    return "\n".join(t)
if __name__ == "__main__":
    a = sys.argv[1:]; g = lambda k: a[a.index(k) + 1] if k in a else None
    hoje = _d(g("--hoje")) or datetime.date.today(); ags = [x.strip().lower() for x in (g("--ag") or "").split(",") if x.strip()]; nome = _n(g("--nome") or "")
    ls = [linha(x, hoje) for x in carregar()]
    if ags: ls = [l for l in ls if l["ag"].lower() in ags]
    if nome: ls = [l for l in ls if nome in _n(l["nome"]) or nome in _n(l["apelido"])]
    if "--todos" not in a: ls = [l for l in ls if l["ativo"]]
    ls.sort(key=lambda l: (l["faltam"] is None, l["faltam"] if l["faltam"] is not None else 0, l["ag"]))
    cab = f"# Mandatos em exercício em {f(hoje)}\n\nDias que faltam contam até o fim registrado (legal ou do ato). «a confirmar» = ainda sem ato do DOU na base.\n\n" if "--todos" not in a else f"# Todos os mandatos (data-base {f(hoje)})\n\n"
    txt = cab + tabela(ls, hoje) + f"\n\n{len(ls)} linhas; sem fim definido: {sum(1 for l in ls if l['faltam'] is None)}; a confirmar: {sum(1 for l in ls if l['prova']=='a confirmar')}.\n"
    if g("--md"): open(g("--md"), "w", encoding="utf-8").write(txt); print("gravado", g("--md"))
    else: print(txt)
