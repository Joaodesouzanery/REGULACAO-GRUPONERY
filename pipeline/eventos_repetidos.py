"""Acha eventos publicados em dois vídeos (transmissão e cópia) comparando sequências de 6 palavras das transcrições
e grava em data/[ag/]duplicatas_manuais.json (o mais curto aponta para o mais longo). Uso: eventos_repetidos.py [--gravar]"""
import json, os, glob, re, sys, collections, zlib
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); GR = "--gravar" in sys.argv
for a in "antt antaq anm aneel anp ana anac anatel ans anvisa anpd".split():
    b = "data/" if a == "antt" else f"data/{a}/"
    if not os.path.isdir(b + "analise_eventos"): continue
    V = {(v := json.loads(l))["id"]: v for l in open(b + "videos.jsonl")}; S = {}; idx = collections.defaultdict(list)
    pj = b + "duplicatas_manuais.json"; D = json.load(open(pj)) if os.path.exists(pj) else {}
    for f in glob.glob(b + "analise_eventos/*.evento.json"):
        i = os.path.basename(f)[:-12]; t = b + f"transcricoes/{i}.json"
        if not os.path.exists(t) or V.get(i, {}).get("duplicata_de"): continue
        w = re.findall(r"\w+", " ".join(s["x"] for s in json.load(open(t))).lower())
        S[i] = {h for k in range(len(w) - 5) if (h := zlib.crc32(" ".join(w[k:k + 6]).encode())) % 8 == 0}
        for h in S[i]: idx[h].append(i)
    c = collections.Counter()
    for l in idx.values():
        if 1 < len(l) < 8:
            for p in range(len(l)):
                for q in range(p): c[tuple(sorted((l[p], l[q])))] += 1
    novos = {}
    for (x, y), k in sorted(c.items(), key=lambda z: -len(S[z[0][0]]) - len(S[z[0][1]])):
        x, y = sorted((x, y), key=lambda i: (len(S[i]), i)); m = len(S[x])  # x = mais curto
        if m >= 400 and k / m >= .55 and x not in novos and x not in D: novos[x] = novos.get(y, y)
    for x in novos:
        while novos[x] in novos: novos[x] = novos[novos[x]]
    print(a, len(novos), "repetidos"); [print("  ", x, "->", y, V[x]["titulo"][:70]) for x, y in novos.items()]
    if GR and novos:
        D.update(novos); json.dump(D, open(pj, "w"), ensure_ascii=False, indent=1)
        for x, y in novos.items(): V[x]["duplicata_de"] = y
        with open(b + "videos.jsonl", "w") as g: g.writelines(json.dumps(v, ensure_ascii=False) + "\n" for v in V.values())
