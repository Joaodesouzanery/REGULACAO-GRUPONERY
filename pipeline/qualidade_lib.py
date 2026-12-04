"""Taxas da conferência cega lidas dos arquivos agencias/<ag>/qualidade/conferencia_*.md (nada escrito à mão).
Usado por cobertura_resposta.py, consulta.py (ficha) e dossie_entidade.py. Formato dos .md: linhas
«- Relator: **93.5% (101/108)**», «- Resultado (...): **92.6% (100/108)**», «- Voto por diretor (categoria): **94.6% (452/478)**».
Período: do nome do arquivo (AAAA_AAAA) ou, se não houver, dos anos da coluna `ano` do CSV irmão. Arquivos de eventos são ignorados aqui."""
import os, re, glob, csv, sqlite3

def _raiz():
    return os.environ.get("REPO_ROOT") or os.getcwd()

def _periodo(f):
    m = re.search(r"(20\d\d)_(20\d\d)", f)
    if m: return f"{m.group(1)}–{m.group(2)}"
    c = f[:-3] + ".csv"
    if os.path.exists(c):
        try:
            anos = sorted({r.get("ano", "")[:4] for r in csv.DictReader(open(c, encoding="utf-8")) if re.match(r"20\d\d", r.get("ano", ""))})
            if anos: return anos[0] if len(anos) == 1 else f"{anos[0]}–{anos[-1]}"
        except Exception:
            pass
    return ""

def amostras(ag):
    """Lista de dicts {arquivo, periodo, relator:(a,n), resultado:(a,n), voto:(a,n)} (a = concordâncias, n = comparados)."""
    out = []
    for f in sorted(glob.glob(os.path.join(_raiz(), f"agencias/{ag}/qualidade/conferencia_*.md"))):
        if "evento" in os.path.basename(f): continue
        t = open(f, encoding="utf-8").read()
        g = lambda rx: (lambda m: (int(m.group(2)), int(m.group(3))) if m else None)(re.search(rx + r"[^*\n]*\*\*([\d.]+)% \((\d+)/(\d+)\)", t))
        d = {"arquivo": os.path.relpath(f, _raiz()), "periodo": _periodo(f), "relator": g(r"Relator:"), "resultado": g(r"Resultado \("), "voto": g(r"Voto por diretor")}
        if d["voto"] or d["relator"]: out.append(d)
    return out

def _pc(a, n): return f"{100 * a / n:.0f}%"

def _itens_base(ag):
    db = os.path.join(_raiz(), "data/regulacao.db" if ag == "antt" else f"data/{ag}/regulacao.db")
    try:
        return sqlite3.connect(db).execute("select count(*) from itens").fetchone()[0]
    except Exception:
        return None

def resumo(ag, detalhe=True):
    """Texto único para «Conferência cega:». Soma as amostras da agência; mostra por período quando há mais de uma e avisa amostra pequena."""
    am = amostras(ag)
    if not am: return None
    soma = lambda k: tuple(sum(x[k][i] for x in am if x[k]) for i in (0, 1))
    v, r, s = soma("voto"), soma("relator"), soma("resultado")
    partes = []
    if v[1]: partes.append(f"voto por diretor {_pc(*v)} ({v[0]} de {v[1]} votos)")
    if r[1]: partes.append(f"relator {_pc(*r)} ({r[0]} de {r[1]} itens)")
    if s[1]: partes.append(f"resultado {_pc(*s)} ({s[0]} de {s[1]} itens)")
    txt = ", ".join(partes)
    if detalhe and 1 < len(am) <= 3:
        txt += "; por rodada: " + "; ".join(f"{x['periodo'] or x['arquivo']}: voto {_pc(*x['voto'])} ({x['voto'][0]}/{x['voto'][1]})" for x in am if x["voto"])
    elif detalhe and len(am) == 1 and am[0]["periodo"]:
        txt += f" (amostra {am[0]['periodo']})"
    n_it, base = r[1], _itens_base(ag)
    if base and n_it:
        frac = 100 * n_it / base
        txt += f"; amostra de {n_it} itens de {base} na base ({frac:.1f}%)"
        if frac < 5 or n_it < 40: txt += " → **amostra pequena: taxa indicativa**, não vale para todos os anos"
    return txt


def clipes_sem_analise(ag, minimo=20, razao_min=4):
    """Anos em que a agência publicou clipes curtos por item (≥ razao_min vídeos por data) e ainda há ≥ minimo clipes com texto sem análise.
    Devolve {ano: {"n_sem": int, "por_data": float}}. É lacuna real: itens e votos do ano estão subcontados (ex.: ANEEL 2018, 324 clipes)."""
    import json, collections
    D = os.path.join(_raiz(), "data" if ag == "antt" else f"data/{ag}")
    try:
        V = [json.loads(l) for l in open(os.path.join(D, "videos.jsonl"), encoding="utf-8") if l.strip()]
    except Exception:
        return {}
    por_ano, datas, sem = collections.Counter(), collections.defaultdict(set), collections.Counter()
    for v in V:
        if v.get("tipo") != "diretoria" or v.get("duplicata_de"): continue
        a = (v.get("data") or "????")[:4]
        por_ano[a] += 1
        if v.get("data"): datas[a].add(v["data"][:10])
        tx = os.path.exists(os.path.join(D, "transcricoes", f"{v['id']}.json"))
        an = os.path.exists(os.path.join(D, "analise", f"{v['id']}.analise.json"))
        if tx and not an: sem[a] += 1
    return {a: {"n_sem": n, "por_data": round(por_ano[a] / len(datas[a]), 1)} for a, n in sem.items()
            if n >= minimo and datas[a] and por_ano[a] / len(datas[a]) >= razao_min and a.isdigit()}
