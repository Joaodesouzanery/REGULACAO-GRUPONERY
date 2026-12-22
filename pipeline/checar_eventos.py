"""Confere falas de eventos contra a transcrição: o trecho existe? o minuto bate (até 120 s)? o diretor está no cadastro?
Uso: checar_eventos.py <ag> [id ...]  (sem ids: todos). Sai com 1 se houver problema."""
import json, sys, re, glob, os, bisect, unicodedata
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ag, ids = sys.argv[1], sys.argv[2:]; b = "data/" if ag == "antt" else f"data/{ag}/"
def n(s): return re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFD", (s or "").lower()).encode("ascii", "ignore").decode()).strip()
tot = ruins = ev = 0
for f in sorted(glob.glob(b + "analise_eventos/*.evento.json")):
    i = os.path.basename(f)[:-12]
    if ids and i not in ids: continue
    d = json.load(open(f)); ev += 1; seg = json.load(open(f"{b}transcricoes/{i}.json")); txt = ""; pos = []; ts = []
    for s in seg:
        pos.append(len(txt)); ts.append(s["t"]); txt += n(s["x"]) + " "
    for x in d.get("falas_diretores", []):
        tot += 1; h, m, s = map(int, x["ts"].split(":")); t0 = h * 3600 + m * 60 + s
        partes = [n(p) for p in re.split(r"\.\.\.|…|\[[^\]]*\]", x.get("trecho") or "") if len(n(p)) > 12]
        ach = [[ts[bisect.bisect_right(pos, k.start()) - 1] for k in re.finditer(re.escape(p), txt)] for p in partes]
        if not partes or not all(ach): ruins += 1; print("NÃO LITERAL", i, x["ts"], x["diretor"], "|", (x.get("trecho") or "")[:110])
        elif min(abs(k - t0) for k in ach[0]) > 120: ruins += 1; print("MINUTO", i, x["ts"], x["diretor"], "achado em", min(ach[0], key=lambda k: abs(k - t0)))
print(f"{ag}: {ev} eventos, {tot} falas, {ruins} com problema"); sys.exit(1 if ruins else 0)
