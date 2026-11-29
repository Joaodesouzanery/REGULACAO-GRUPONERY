"""Regenera docs/MAPA.md (scripts, skills, agentes e comandos) a partir das descrições de cada arquivo — nada fica de fora.
Uso: python3 pipeline/mapa.py   (rodar sempre que criar script, skill ou agente; o checar_integridade avisa se o MAPA estiver velho)"""
import ast, glob, os, re, sys
corte = lambda t, n=200: (t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…").replace("|", "/").replace("\n", " ")


def doc_script(f):
    t = open(f, encoding="utf-8", errors="ignore").read()
    if f.endswith(".py"):
        try: d = ast.get_docstring(ast.parse(t)) or ""
        except SyntaxError: d = ""
    else:
        d = " ".join(l.lstrip("#/ ").strip() for l in t.splitlines()[1:8] if l.startswith(("#", "//")))
    return re.sub(r"\s+", " ", d).strip()


def front(f):
    t = open(f, encoding="utf-8").read(); m = re.search(r"^---\n(.*?)\n---", t, re.S)
    g = lambda k: (re.search(rf"^{k}:\s*(.+)$", m.group(1), re.M) or [None, ""])[1].strip() if m else ""
    return g("name"), g("description")


def gerar():
    L = ["# Mapa do repositório (scripts, skills e agentes)", "",
         "Gerado por `python3 pipeline/mapa.py` a partir das descrições de cada arquivo (não editar à mão). Roteiro: `docs/CONTINUAR.md`; completude: `COMPLETUDE.md`.", "",
         "## Scripts (`pipeline/`)", "", "| Script | O que faz |", "|---|---|"]
    for f in sorted(glob.glob("pipeline/*.py") + glob.glob("pipeline/*.sh") + glob.glob("pipeline/*.js")):
        L.append(f"| `{os.path.basename(f)}` | {corte(doc_script(f)) or '—'} |")
    L += ["", "## Skills (`.claude/skills/`)", "", "| Skill | Quando usar |", "|---|---|"]
    for f in sorted(glob.glob(".claude/skills/*/SKILL.md")):
        n, d = front(f); L.append(f"| **{n or f.split('/')[2]}** | {corte(d)} |")
    L += ["", "## Agentes (`.claude/agents/`)", "", "| Agente | Função |", "|---|---|"]
    for f in sorted(glob.glob(".claude/agents/*.md")):
        n, d = front(f); L.append(f"| **{n or os.path.basename(f)[:-3]}** | {corte(d)} |")
    L += ["", "## Comandos (`.claude/commands/`)", "", "| Comando | O que faz |", "|---|---|"]
    for f in sorted(glob.glob(".claude/commands/*.md")):
        _, d = front(f); L.append(f"| `/{os.path.basename(f)[:-3]}` | {corte(d)} |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    novo = gerar()
    if "--checar" in sys.argv:
        sys.exit(0 if os.path.exists("docs/MAPA.md") and open("docs/MAPA.md").read() == novo else 1)
    open("docs/MAPA.md", "w").write(novo); print("docs/MAPA.md:", novo.count("\n| "), "linhas")
