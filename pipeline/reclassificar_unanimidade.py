"""Reclassifica «unanimidade» sem base na legenda (regra de dez/2026, ANEEL clipes de 2018).
Uso: python3 pipeline/reclassificar_unanimidade.py <ag> <lista_ids.txt> [--aplicar]
Item cujo resultado diz «unanim…» mas cuja transcrição (clipe) não traz a palavra → resultado «aprovado, sem divergência registrada»
e remoção dos votos «acompanha … (pela proclamação)» inferidos. Grava reclassificacao.csv ao lado da lista."""
import json, re, sys, os, csv
ag, lista = sys.argv[1], sys.argv[2]; APLICAR = "--aplicar" in sys.argv
ids = open(lista).read().split(); out = []
for i in ids:
    pa = f"data/{ag}/analise/{i}.analise.json"; pt = f"data/{ag}/transcricoes/{i}.json"
    if not (os.path.exists(pa) and os.path.exists(pt)): continue
    d = json.load(open(pa, encoding="utf-8")); txt = " ".join(x["x"] for x in json.load(open(pt, encoding="utf-8")))
    tem = bool(re.search(r"unanim", txt, re.I)); mud = False
    for it in d["itens"]:
        r = it.get("resultado", "")
        if not re.search(r"unanim", r, re.I) or tem: continue
        resto = r.split(":", 1)[1].strip() if ":" in r else ""
        novo = "aprovado, sem divergência registrada" + (f": {resto}" if resto else "")
        rem = [v for v in it["votos"] if re.search(r"pela proclama", v.get("voto", ""), re.I)]
        out.append((i, it["id"], r[:70], novo[:70], len(rem)))
        it["resultado"] = novo; it["votos"] = [v for v in it["votos"] if v not in rem]; mud = True
        lim = it.setdefault("limites", []) if isinstance(it.get("limites"), list) else None
    if mud:
        d.setdefault("meta", {}); d["meta"]["reclassificado_unanimidade"] = "2026-12-07: legenda sem a palavra «unanimidade»"
        if APLICAR: json.dump(d, open(pa, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
w = csv.writer(open(os.path.join(os.path.dirname(lista), "reclassificacao.csv"), "w", newline="", encoding="utf-8"))
w.writerow(["video_id", "item", "resultado_antes", "resultado_depois", "votos_removidos"]); w.writerows(out)
print(len(out), "itens reclassificados" + ("" if APLICAR else " (simulação)"))
