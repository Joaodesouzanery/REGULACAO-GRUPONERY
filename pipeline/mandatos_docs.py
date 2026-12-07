#!/usr/bin/env python3
"""Todos os diretores das 12 agências: início/fim legal, entrada e saída efetivas.
Leitura de data/<ag>/mandatos.json (ANTT: data/mandatos.json). Zero token.
Saída: documentos/agencias/mandatos_todos.csv e .md  (só dado oficial; lacuna = «não localizado»)."""
import json, csv, os, datetime as dt, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGS = ["antt","anm","antaq","aneel","anp","ana","anac","anatel","anvisa","ans","anpd","artesp","ancine"]
HOJE = os.environ.get("HOJE", "2026-12-07")
NL = "não localizado"

def carrega(ag):
    f = f"{R}/data/mandatos.json" if ag == "antt" else f"{R}/data/{ag}/mandatos.json"
    d = json.load(open(f)) if os.path.exists(f) else []
    return d if isinstance(d, list) else d.get("mandatos", [])

def br(s):
    if not s: return NL
    try: return dt.date.fromisoformat(s[:10]).strftime("%d/%m/%Y")
    except Exception:
        try: return dt.datetime.strptime(str(s)[:7], "%Y-%m").strftime("%m/%Y")
        except Exception: return str(s)

def dg(m):
    import re
    c = re.sub(r"\(.*", "", (m.get("cargo") or "")).lower()
    return 0 if ("geral" in c or "presidente" in c) and "substituto" not in c and "interin" not in c and "ex-" not in c else 1

def linhas(ag):
    out = []
    for m in carrega(ag):
        fim = m.get("fim"); fl = m.get("fim_legal"); venc = (not fim) and fl and fl[:10] < HOJE
        ativo = ((not fim) or fim > HOJE) and not venc and not m.get("status_override")
        venc = venc or bool(m.get("status_override"))
        sit = str(m.get("situacao") or "")
        sit = "substituto" if sit.startswith("substitut") else ("titular" if sit.startswith(("titular","ausente")) else sit)
        if m.get("posse"): ent, ent_t = br(m["posse"]), "posse registrada"
        elif m.get("inicio"): ent, ent_t = br(m["inicio"]), "início do exercício (sem posse registrada)"
        else: ent, ent_t = NL, ""
        per = m.get("periodos")
        pertxt = "; ".join(f"{br(p.get('inicio'))} a {br(p.get('fim'))}" for p in per) if per and isinstance(per[0], dict) else ""
        prova = m.get("ato_dou_url") or m.get("fonte_url") or ""
        conf = "DOU conferido" if m.get("dou_conferido") else ("só agência/imprensa" if not m.get("ato_dou") else "ato do DOU citado")
        out.append(dict(agencia=ag.upper(), nome=m.get("nome_completo") or m.get("diretor"), nome_curto=m.get("diretor"),
            cargo=m.get("cargo"), situacao=sit, em_exercicio="sim" if ativo else ("a confirmar" if venc else "não"),
            nomeacao_dou=br(m.get("nomeacao_dou")), senado=br(m.get("senado")),
            inicio_legal=br(m.get("inicio")), entrada_efetiva=ent, entrada_tipo=ent_t,
            fim_legal=br(m.get("fim_legal")), fim_efetivo=("em exercício" if ativo else br(fim)) if fim else ("em exercício" if ativo else "mandato legal vencido; saída efetiva a confirmar" if venc else NL),
            periodos=pertxt, prova=conf, link=prova, _fim=fim or "9999", _ini=m.get("inicio") or "", _dg=dg(m)))
    out.sort(key=lambda r: (r["em_exercicio"] not in ("sim","a confirmar"), r["_dg"] if r["em_exercicio"] != "não" else 0, "" if r["em_exercicio"] != "não" else "".join(chr(255-ord(c)) for c in r["_fim"]), r["_ini"]))
    return out

if __name__ == "__main__":
    tudo = {ag: linhas(ag) for ag in AGS}
    os.makedirs(f"{R}/documentos/agencias", exist_ok=True)
    cols = ["agencia","nome","cargo","situacao","em_exercicio","nomeacao_dou","senado","inicio_legal","entrada_efetiva","entrada_tipo","fim_legal","fim_efetivo","periodos","prova","link"]
    with open(f"{R}/documentos/agencias/mandatos_todos.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore"); w.writeheader()
        for ag in AGS: w.writerows(tudo[ag])
    n = sum(len(v) for v in tudo.values()); pos = sum(1 for v in tudo.values() for r in v if r["entrada_tipo"].startswith("posse"))
    print("pessoas/mandatos:", n, "com posse:", pos)
    for ag in AGS:
        v = tudo[ag]; print(ag, len(v), "exercício", sum(r["em_exercicio"]=="sim" for r in v), "sem fim_legal", sum(r["fim_legal"]==NL for r in v))

    # Markdown (uma seção por agência; mais recentes primeiro)
    L = ["# Diretores das 12 agências: mandatos, entrada e saída efetivas",
         f"Posição em {br(HOJE)}. Fonte: `data/<ag>/mandatos.json` (DOU, Senado, agência, imprensa). Lacuna = «{NL}»; nada estimado sem rótulo.",
         f"Total: {n} mandatos/exercícios; {pos} com posse registrada; os demais mostram o início do exercício, rotulado.", ""]
    for ag in AGS:
        L += [f"## {ag.upper()} ({len(tudo[ag])})", "",
              "| Nome completo | Cargo | Situação | Nomeação (DOU) | Senado | Início legal | Entrada efetiva | Fim legal | Fim efetivo | Prova |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for r in tudo[ag]:
            ent = r["entrada_efetiva"] + (" (posse)" if r["entrada_tipo"].startswith("posse") else " (exercício)" if r["entrada_efetiva"] != NL else "")
            pv = f"[{r['prova']}]({r['link']})" if r["link"] else r["prova"]
            L.append(f"| {r['nome']} | {(r['cargo'] or '')[:60]} | {r['situacao']} | {r['nomeacao_dou']} | {r['senado']} | {r['inicio_legal']} | {ent} | {r['fim_legal']} | {r['fim_efetivo']} | {pv} |")
        L.append("")
    open(f"{R}/documentos/agencias/mandatos_todos.md", "w", encoding="utf-8").write("\n".join(L))
    print("md ok")
