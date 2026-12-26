#!/usr/bin/env python3
"""O que está versionado no GitHub, por agência, e o que fica fora de propósito. Gera docs/NO_GITHUB.md.
Uso: python3 pipeline/inventario_github.py"""
import os, subprocess, json, collections, datetime
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
ARQ = subprocess.run(["git", "ls-files"], capture_output=True, text=True).stdout.split("\n")
AGS = "antt anm antaq aneel anp anac anatel ana ans anvisa anpd ancine".split()
def base(a): return "data" if a == "antt" else f"data/{a}"
def n(pref, fim=""): return sum(1 for f in ARQ if f.startswith(pref) and f.endswith(fim) and "/" not in f[len(pref):].strip("/")) if False else sum(1 for f in ARQ if f.startswith(pref) and f.endswith(fim))
def disco(p, fim=""): return sum(1 for f in os.listdir(p) if f.endswith(fim)) if os.path.isdir(p) else 0
L = ["# O que está no GitHub", "", f"Gerado em {datetime.date.today():%d/%m/%Y} por `python3 pipeline/inventario_github.py`. Conta arquivos versionados; «fora» = existe no disco e não está no git.", "",
     "| Agência | Transcrições | Análises de reunião | Análises de evento | Mandatos | Retratos | Árvore organizada | Fora do git |", "|---|---:|---:|---:|---:|---:|---:|---|"]
fora_tot = 0
for a in AGS:
    b = base(a) + "/"
    tr, an, ev = n(b + "transcricoes/"), n(b + "analise/", ".analise.json"), n(b + "analise_eventos/", ".evento.json")
    mf = b + "mandatos.json"; m = len(json.load(open(mf))) if os.path.exists(mf) else 0
    rt = sum(1 for f in ARQ if f.startswith(b + "dirigentes/") and f.lower().endswith((".jpg", ".png"))) + sum(1 for f in ARQ if f.startswith(f"docs/marca/diretores/{a}/"))
    org = n(f"agencias/{a}/")
    fora = (disco(b + "transcricoes") - tr) + (disco(b + "analise", ".analise.json") - an)
    fora_tot += max(fora, 0)
    L.append(f"| {a.upper()} | {tr} | {an} | {ev} | {m}{'' if mf in ARQ else ' (fora)'} | {rt} | {org} | {fora if fora > 0 else '—'} |")
top = collections.Counter(f.split("/")[0] for f in ARQ if f)
L += ["", "## Pastas", "", "| Pasta | Arquivos | O que tem |", "|---|---:|---|"]
DESC = {"data": "fonte de trabalho: transcrições, análises, mandatos, vacâncias, dirigentes, atas", "agencias": "árvore organizada por agência (reuniões por ano, diretores, temas, planilhas)", "diretores": "uma pasta por pessoa (ficha, foto, votos, falas, mandato)",
        "documentos": "documentos gerados (agências, projetos, jornada, marketing, contratos)", "pipeline": "scripts", "docs": "roteiros, marca, mapa, referências", "MAC": "comandos para o Mac", ".claude": "skills, agentes, comandos e hooks", "ideias": "anotações de produto"}
for p, q in top.most_common():
    if q > 3 or p in DESC: L.append(f"| `{p}/` | {q} | {DESC.get(p, '')} |")
L += ["", "## Fora do git, de propósito", "",
      "- `data/**/regulacao.db`: bancos de consulta; refazem-se em segundos com `python3 pipeline/05_indexar.py` (ANTT) ou `bash pipeline/ag.sh <ag> python3 pipeline/05_indexar.py`.",
      "- `clientes/`: dados e documentos de cliente. Nunca sobem.", "- `exportacoes_iris/`: pacotes para o outro sistema; entregues à parte.",
      "- `data/atas_mac/**/*.pdf`, `data/raw/`: arquivos brutos baixados no Mac; os índices e os úteis (`data/<ag>/atas_pdf/`) estão no git.", "",
      f"Transcrições ou análises fora do git sem motivo: **{fora_tot}**."]
open("docs/NO_GITHUB.md", "w").write("\n".join(L) + "\n"); print("docs/NO_GITHUB.md", len(ARQ), "arquivos versionados; fora sem motivo:", fora_tot)
