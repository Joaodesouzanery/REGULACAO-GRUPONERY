"""Fila de reuniões de diretoria (2018+) sem texto utilizável, para o Whisper no Mac: mais recentes primeiro, sem privadas nem duplicatas.
Uso: fila_whisper.py            → «agencia id» por linha
     fila_whisper.py --resumo   → quantidade e horas de áudio por agência
     fila_whisper.py --falta ag id → sai com 0 se ainda falta o texto, 1 se já tem"""
import json, os, sys, collections
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AGS = "antt aneel antaq anm anp ana anac anatel anvisa ans".split()
RUINS = {"6A8-zT0Sipw"}  # tem legenda, mas inutilizável: refazer pelo áudio
def linhas(p): return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()] if os.path.exists(p) else []
def base(ag): return "data/" if ag == "antt" else f"data/{ag}/"
def falta(ag, i):
    b = base(ag)
    if i in RUINS: return i not in {x["video_id"] for x in linhas(b + "transcricoes_whisper.jsonl")}
    return not os.path.exists(f"{b}transcricoes/{i}.json")
if "--falta" in sys.argv: sys.exit(0 if falta(*sys.argv[-2:]) else 1)
fila = []
for ag in AGS:
    b = base(ag); motivo = {x["id"]: x["motivo"] for x in linhas(b + "sem_legenda.jsonl")}
    for v in linhas(b + "videos.jsonl"):
        i = v["id"]
        if v.get("duplicata_de") or v.get("tipo") != "diretoria" or (v.get("data") or "9") < "2018" or not falta(ag, i): continue
        if i not in RUINS and motivo.get(i) != "sem_legenda": continue  # privado, ou legenda ainda não tentada
        fila.append((v.get("data") or "", ag, i, v.get("duracao") or 0))
fila.sort(key=lambda x: x[0], reverse=True)
if "--resumo" in sys.argv:
    n = collections.Counter(x[1] for x in fila); h = collections.Counter()
    for x in fila: h[x[1]] += x[3] / 3600
    print(f"Fila: {len(fila)} reuniões, {sum(h.values()):.0f} h de áudio (" + ", ".join(f"{a.upper()} {n[a]}" for a in AGS if n[a]) + "). Mais recentes primeiro.")
else:
    for _, ag, i, _ in fila: print(ag, i)
