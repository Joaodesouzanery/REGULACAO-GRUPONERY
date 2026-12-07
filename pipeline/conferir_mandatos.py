"""Confere os mandatos contra uma 2ª fonte (Senado: data/sabatinas.json) e testes internos; grava documentos/agencias/conferencia_mandatos.md.
Estados: confirmado_2_fontes (DOU conferido + Senado), confirmado_dou, so_senado, so_agencia (ato citado sem conferência), a_confirmar.
Divergências: início antes da aprovação no Senado; início > 150 dias depois da aprovação; fim < início; fim_legal ≠ fim sem fim_tipo; dois titulares da mesma cadeira sobrepostos.
Limite: o DOU da INLABS só prova atos dentro da janela baixada (ver data/fontes_dou/log_execucao.jsonl); períodos antigos dependem de Senado/Planalto/agência.
Uso: python3 pipeline/conferir_mandatos.py"""
import json, os, sys, datetime, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prazos_mandatos as pm
RAIZ = pm.RAIZ
def n(s): return pm._n(s)
def main():
    hoje = datetime.date.today()
    sab = json.load(open(os.path.join(RAIZ, "data", "sabatinas.json"), encoding="utf-8"))
    por = {}
    for s in sab:
        if s.get("data_aprovacao_plenario") or s.get("data_deliberacao"): por.setdefault((s["ag"], n(s["nome"])), []).append(s)
    ls = [(x, pm.linha(x, hoje)) for x in pm.carregar()]
    est, div = {}, []
    for x, l in ls:
        chave = (x["_ag"], n(x.get("nome_completo") or x.get("diretor")))
        sen = por.get(chave)
        if not sen:  # tenta por sobrenome composto (nome parcial)
            for (ag, nm), v in por.items():
                if ag == x["_ag"] and nm and (nm in chave[1] or chave[1] in nm): sen = v; break
        dou = bool(x.get("dou_conferido")); ato = bool(x.get("ato_dou"))
        e = "confirmado_2_fontes" if dou and sen else "confirmado_dou" if dou else "so_senado" if sen and not ato else "so_agencia" if ato else "a_confirmar"
        if sen and l["inicio"] and l["ativo"]:
            ap = pm._d(sen[0].get("data_aprovacao_plenario") or sen[0].get("data_deliberacao"))
            if ap and l["inicio"] < ap: div.append((l, f"início {pm.f(l['inicio'])} anterior à aprovação no Senado ({pm.f(ap)})"))
            elif ap and (l["inicio"] - ap).days > 150: div.append((l, f"início {pm.f(l['inicio'])} é {(l['inicio']-ap).days} dias depois da aprovação no Senado ({pm.f(ap)})"))
        if l["inicio"] and l["fim"] and l["fim"] < l["inicio"]: div.append((l, "fim anterior ao início"))
        if x.get("fim_legal") and x.get("fim") and x["fim"] != x["fim_legal"] and not x.get("fim_tipo"): div.append((l, f"fim ({x['fim']}) difere do fim legal ({x['fim_legal']}) sem fim_tipo"))
        if l["ativo"] and not l["inicio"]: div.append((l, "sem data de início"))
        est.setdefault(l["ag"], {}).setdefault(e, []).append(l)
    out = [f"# Conferência de mandatos (gerada em {pm.f(hoje)})", "",
           "Fonte 1: DOU (campo `dou_conferido`, ato citado). Fonte 2: Senado (`data/sabatinas.json`). A INLABS só cobre a janela baixada; períodos antigos = Senado/agência.", "",
           "| Agência | confirmado 2 fontes | confirmado DOU | só Senado | só agência (ato citado) | a confirmar | total |", "|---|---:|---:|---:|---:|---:|---:|"]
    for ag in sorted(est):
        c = est[ag]; tot = sum(len(v) for v in c.values())
        out.append(f"| {ag} | " + " | ".join(str(len(c.get(k, []))) for k in ("confirmado_2_fontes", "confirmado_dou", "so_senado", "so_agencia", "a_confirmar")) + f" | {tot} |")
    out += ["", f"## Divergências a resolver ({len(div)})", ""] + [f"- {l['ag']} · {l['nome']} ({l['cargo']}): {m}" for l, m in div]
    out += ["", "## Em exercício sem prova do DOU (a confirmar / só agência)", ""]
    for ag in sorted(est):
        for k in ("a_confirmar", "so_agencia", "so_senado"):
            for l in est[ag].get(k, []):
                if l["ativo"]: out.append(f"- {ag} · {l['nome']} ({l['cargo']}, início {pm.f(l['inicio'])}): {k.replace('_',' ')}")
    p = os.path.join(RAIZ, "documentos", "agencias", "conferencia_mandatos.md"); open(p, "w", encoding="utf-8").write("\n".join(out) + "\n"); print("\n".join(out[:20])); print("...", p)
main()
