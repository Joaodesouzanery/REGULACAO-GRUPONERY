#!/usr/bin/env python3
"""Reconferência rápida do inventário de vídeos (sem baixar nada).
Para cada agência: (a) ids que sumiram do videos.jsonl em relação a um commit anterior (--antes <ref>, padrão HEAD~40);
(b) buracos na numeração das reuniões de diretoria (ordinais «942ª») por ano, 2018+; (c) vídeos de diretoria sem texto
e fora do sem_transcricao.md. Saída: documentos/agencias/conferencia_inventario.md
Uso: python3 pipeline/conferir_inventario.py [--antes REF]"""
import json, os, re, subprocess, sys, collections, datetime
AGS = ["antt", "aneel", "antaq", "anm", "anp", "ana", "anac", "anatel", "anvisa", "ans", "anpd"]
REF = sys.argv[sys.argv.index("--antes") + 1] if "--antes" in sys.argv else "HEAD~40"
pasta = lambda ag: "data" if ag == "antt" else f"data/{ag}"
def ids_em(ref, p):
    try: out = subprocess.run(["git", "show", f"{ref}:{p}"], capture_output=True, text=True).stdout
    except Exception: return set()
    s = set()
    for l in out.splitlines():
        try: s.add(json.loads(l)["id"])
        except Exception: pass
    return s
NUM = re.compile(r"(\d{1,4})\s*(?:[ªaº°]|st|nd|rd|th)?\s*(?:reuni[ãa]o|sess[ãa]o|rdc|ro\b|circuito|collegiate|board|meeting|ordinary|extraordinary)", re.I)
md = [f"# Conferência do inventário de vídeos ({datetime.date.today():%d/%m/%Y})", "",
      f"Gerado por `python3 pipeline/conferir_inventario.py` (comparado com `{REF}`). Buraco na numeração = número de reunião de diretoria que não aparece em nenhum título; pode ser reunião não transmitida, circuito deliberativo ou título sem número, e precisa ser conferido na pauta/ata.", "",
      "| Agência | Vídeos hoje | Sumiram desde a ref. | Diretoria 2018+ | Com nº no título | Buracos na numeração | Diretoria sem texto fora do sem_transcricao |", "|---|---:|---:|---:|---:|---|---:|"]
det = []
for ag in AGS:
    d = pasta(ag); vp = f"{d}/videos.jsonl"
    if not os.path.exists(vp): continue
    V = [json.loads(l) for l in open(vp) if l.strip()]
    hoje = {v["id"] for v in V}; sumiram = ids_em(REF, vp) - hoje
    D = [v for v in V if v.get("tipo") == "diretoria" and not v.get("duplicata_de") and (v.get("data") or "") >= "2018"]
    nums = collections.defaultdict(set)
    for v in D:
        m = NUM.search(v.get("titulo") or "")
        if m: nums[(v.get("data") or "")[:4]].add(int(m.group(1)))
    todos = sorted(n for s in nums.values() for n in s)
    buracos = []
    # numeração anual (reinicia todo ano): buracos dentro de cada ano
    anual = [f"{y}:{n}" for y, s in sorted(nums.items()) if len(s) > 3 for n in range(min(s), max(s)) if n not in s]
    if len(todos) > 5:
        # só sequência principal (números próximos entre si); ignora extraordinárias com numeração própria (valores baixos isolados)
        med = todos[len(todos) // 2]; base = [n for n in todos if n >= med * 0.6]
        buracos = [n for n in range(min(base), max(base)) if n not in set(base)]
    if anual and len(anual) < len(buracos): buracos = anual
    st = f"{d}/.raiz/sem_transcricao.md" if ag != "antt" else "sem_transcricao.md"
    sem = open(st).read() if os.path.exists(st) else ""
    semtexto = [v for v in D if not os.path.exists(f"{d}/transcricoes/{v['id']}.json") and v["id"] not in sem]
    bur = (", ".join(map(str, buracos[:15])) + (f" … (+{len(buracos)-15})" if len(buracos) > 15 else "")) if buracos else "nenhum"
    md.append(f"| {ag.upper()} | {len(V)} | {len(sumiram)} | {len(D)} | {sum(len(s) for s in nums.values())} | {bur} | {len(semtexto)} |")
    if semtexto or sumiram:
        det.append(f"\n### {ag.upper()}")
        for v in semtexto[:20]: det.append(f"- sem texto: {v.get('data')} {v['id']} {(v.get('titulo') or '')[:80]}")
        for i in sorted(sumiram)[:20]: det.append(f"- sumiu do inventário: {i}")
md += ["", "## Detalhe"] + det
os.makedirs("documentos/agencias", exist_ok=True)
open("documentos/agencias/conferencia_inventario.md", "w").write("\n".join(md) + "\n")
print("\n".join(md[:20]))
