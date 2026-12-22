"""Recoloca em videos.jsonl datas, duração e marca de duplicata que uma coleta apagou, usando um commit de referência.
Uso: restaurar_datas.py [commit]   (padrão 67f58084, última versão íntegra de 22/12/2026)"""
import json, subprocess, sys, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); ref = sys.argv[1] if len(sys.argv) > 1 else "67f58084"
for a in "antt antaq anm aneel anp ana anac anatel anvisa ans anpd ancine".split():
    f = "data/videos.jsonl" if a == "antt" else f"data/{a}/videos.jsonl"
    if not os.path.exists(f): continue
    r = subprocess.run(["git", "show", f"{ref}:{f}"], capture_output=True, text=True)
    o = {(v := json.loads(l))["id"]: v for l in r.stdout.splitlines() if l.strip()}
    V = [json.loads(l) for l in open(f) if l.strip()]; n = 0; tem = {v["id"] for v in V}
    for v in V:
        alvo = o.get(v["id"], {}).get("duplicata_de")
        if alvo and not os.path.exists(f.replace("videos.jsonl", f"analise/{alvo}.analise.json")) and os.path.exists(f.replace("videos.jsonl", f"analise/{v['id']}.analise.json")): o[v["id"]]["duplicata_de"] = None  # nunca esconder o que está analisado
        for k in ("data", "data_fonte", "duplicata_de", "duracao"):
            if not v.get(k) and o.get(v["id"], {}).get(k): v[k] = o[v["id"]][k]; n += k in ("data", "duplicata_de")
    if n:
        with open(f, "w") as g: g.writelines(json.dumps(v, ensure_ascii=False) + "\n" for v in V)
    print(f"{a}: {n} campos restaurados; {len(tem - set(o))} vídeos novos; {len(set(o) - tem)} sumiram")
