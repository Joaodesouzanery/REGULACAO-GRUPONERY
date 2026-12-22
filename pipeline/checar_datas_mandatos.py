"""Duas conferências na base inteira (só leitura):
 1) data da sessão × data ou ano escritos no título do vídeo;
 2) voto de diretor fora do mandato (mandatos.json), que costuma ser nome trocado, voto antigo lido depois da saída ou cadastro incompleto.
Uso: checar_datas_mandatos.py [ag ...] [--desde AAAA-MM-DD]"""
import json, glob, os, re, sys, collections, unicodedata
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
arg = sys.argv[1:]; desde = arg[arg.index("--desde") + 1] if "--desde" in arg else "0000"
ags = [x for x in arg if not x.startswith("--") and x != desde] or "antt antaq anm aneel anp ana anac anatel anvisa ans".split()
n = lambda s: unicodedata.normalize("NFD", (s or "").lower()).encode("ascii", "ignore").decode()
for a in ags:
    b = "data/" if a == "antt" else f"data/{a}/"; V = {}; per = collections.defaultdict(list)
    for l in open(b + "videos.jsonl"): v = json.loads(l); V[v["id"]] = v
    for m in json.load(open(b + "mandatos.json")):
        k = n(m["diretor"]); per[k].append((m.get("inicio") or "0", (m.get("fim_efetivo") or m.get("fim") or m.get("fim_legal") or "9999") + "~"))
        x = m.get("mandato_anterior")
        for y in (x if isinstance(x, list) else [x] if x else []):
            per[k].append((y.get("de") or y.get("inicio") or "0", (y.get("ate") or y.get("fim") or "9999") + "~") if isinstance(y, dict) else ("0", "9999~"))
    datas, fora = [], collections.Counter()
    for f in glob.glob(b + "analise/*.analise.json"):
        i = os.path.basename(f)[:-len(".analise.json")]; d = json.load(open(f)); v = V.get(i, {}); t = v.get("titulo") or ""
        dt = d["reuniao"].get("data") or v.get("data") or ""
        if dt < desde or v.get("duplicata_de"): continue
        ys = [int(y) for y in re.findall(r"(?<![\d/.])(20[12]\d)(?!\d)", t)]; ms = re.findall(r"(\d{1,2})[/.](\d{1,2})[/.](20\d\d)", t)
        iso = f"{ms[-1][2]}-{int(ms[-1][1]):02d}-{int(ms[-1][0]):02d}" if ms else None
        if dt and ((iso and iso != dt) or (not iso and ys and int(dt[:4]) not in ys)): datas.append((i, dt, t[:90]))
        for it in d["itens"]:
            for x in it.get("votos", []):
                k = n(x["diretor"])
                if k in per and dt and not any(p <= dt <= q for p, q in per[k]): fora[(x["diretor"], i, dt)] += 1
    print(f"## {a}: {len(datas)} datas que contradizem o título; {sum(fora.values())} votos fora do mandato em {len({k[1] for k in fora})} reuniões")
    for x in sorted(datas, key=lambda x: x[1]): print("  DATA", *x)
    if "--votos" in arg:
        for k, c in sorted(fora.items(), key=lambda x: x[0][2]): print("  VOTO", *k, c)
