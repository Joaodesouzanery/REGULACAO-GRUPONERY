"""Quem está HOJE em cada diretoria (12 agências): cargo, início, fim, titular/substituto, ato no DOU e vagas.
Fonte: data/<ag>/mandatos.json (ANTT = data/mandatos.json) quando existe; senão data/mandatos_agencias.json (tabela IRIS).
Saída: documentos/agencias/diretorias_hoje.md. Rodar sempre que um mandato mudar (skill atualizar-mandatos) e na checagem do dia 1.
Uso: python3 pipeline/diretorias_hoje.py [AAAA-MM-DD]"""
import json, os, sys, datetime
HOJE = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()
fmt = lambda s: datetime.date.fromisoformat(s[:10]).strftime("%d/%m/%Y") if s and len(s) >= 10 and s[4] == "-" else (s or "—")
dg = lambda c: 0 if any(k in (c or "") for k in ("Geral", "Presidente")) and "interin" not in (c or "").lower() and "substitut" not in (c or "").lower() else 1
TAB = json.load(open("data/mandatos_agencias.json"))["agencias"]
out = [f"# Diretorias hoje ({fmt(HOJE)})", "",
       "Gerado por `pipeline/diretorias_hoje.py` a partir de `data/<ag>/mandatos.json` (com DOU onde conferido) e, para agências sem arquivo próprio, da tabela IRIS em `data/mandatos_agencias.json`. "
       "Diretor-Geral/Presidente primeiro. **Regerar sempre que um mandato mudar.**", ""]
alertas = []
for AG in TAB:
    ag = AG.lower(); f = "data/mandatos.json" if ag == "antt" else f"data/{ag}/mandatos.json"
    linhas = []
    if os.path.exists(f):
        M = json.load(open(f)); M = M if isinstance(M, list) else M.get("diretores", [])
        for d in M:
            ini, fim = (d.get("inicio") or "")[:10], d.get("fim") or d.get("fim_legal")
            if not ini or ini > HOJE or (fim and str(fim)[:10] < HOJE) or d.get("saida"): continue
            if not fim and "substitut" in (d.get("situacao", "") + d.get("cargo", "")).lower() and ini[:10] < (datetime.date.fromisoformat(HOJE) - datetime.timedelta(days=365)).isoformat(): continue  # substituto antigo sem fim registrado
            ato = d.get("ato_dou") or (f"DOU {fmt(d['nomeacao_dou'])}" if d.get("nomeacao_dou") else "não conferido no DOU")
            linhas.append((dg(d.get("cargo")), d.get("situacao") != "titular", ini, d.get("nome_completo") or d["diretor"], d.get("cargo"), d.get("situacao", ""), ini, fim, ato))
        fonte = f"`{f}`"
    vagas = [v for v in TAB[AG] if v.get("tipo") == "vaga"]
    if not linhas:
        for v in TAB[AG]:
            if v.get("tipo") == "vaga": continue
            linhas.append((dg(v.get("cargo")), v.get("tipo") != "titular", v.get("inicio") or "", v["nome"], v.get("cargo"), v.get("tipo", ""), v.get("inicio"), v.get("fim"), "tabela IRIS (link do DOU no original)"))
        fonte = "tabela IRIS (`data/mandatos_agencias.json`)"
    linhas.sort()
    out += [f"## {AG}", "", f"Fonte: {fonte}.", "", "| Nome | Cargo | Situação | Início | Fim | Ato |", "|---|---|---|---|---|---|"]
    for _, _, _, n, c, s, i, fi, a in linhas:
        out.append(f"| {n} | {c or '—'} | {s} | {fmt(i)} | {fmt(fi) if fi else '—'} | {a} |")
        if fi and fi[:10] <= (datetime.date.fromisoformat(HOJE) + datetime.timedelta(days=180)).isoformat(): alertas.append(f"{AG}: {n} termina em {fmt(fi)}")
    for v in vagas:
        out.append(f"| *vaga* (ex-{v.get('ex_titular') or '—'}) | {v.get('cargo')} | vaga desde {fmt(v.get('vaga_desde'))} | — | — | substituto: {v.get('substituto') or '—'} |")
    out.append("")
out[4:4] = ["**Termina em até 6 meses:** " + ("; ".join(alertas) if alertas else "nenhum") + ".", ""]
os.makedirs("documentos/agencias", exist_ok=True)
open("documentos/agencias/diretorias_hoje.md", "w").write("\n".join(out) + "\n")
print("documentos/agencias/diretorias_hoje.md", len(TAB), "agências;", len(alertas), "fins em 6 meses")
