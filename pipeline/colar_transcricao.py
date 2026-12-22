#!/usr/bin/env python3
"""MAC: traz o texto de vídeos bloqueados copiando pelo navegador, sem espera.
Para cada vídeo: abre a página, você clica em «...mais» → «Mostrar transcrição», seleciona o texto do painel,
copia (Cmd+C) e aperta Enter aqui. Enter sem copiar pula o vídeo. O que já tem texto é pulado.
Uso: python3 pipeline/colar_transcricao.py            (os vídeos de diretoria que faltam)
     python3 pipeline/colar_transcricao.py ana:ID ... (vídeos escolhidos)
"""
import datetime, json, os, re, subprocess, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PADRAO = ["ana:o801H9GPIuM", "ans:LhiaXWUacl4", "ans:4TzplUUkEmU", "anvisa:4-LIw6JHZwA",
          "antt:U9VHUe48zRs", "aneel:AL3kFCj4_2c", "anp:d8IlUiwJx1Y", "anp:62D914MuD8M"]
TEMPO = re.compile(r"^\s*((?:\d{1,2}:)?\d{1,2}:\d{2})(?![\d:])\s*(.*)$")
FALADO = re.compile(r"^(\d+ (horas?|hours?|minutos?|minutes?|segundos?|seconds?)(,| e | and )? ?)+", re.I)


def segundos(s):
    n = 0
    for p in s.split(":"):
        n = n * 60 + int(p)
    return n


def ler(texto):
    """Texto colado do painel de transcrição -> [{t, d, x}]."""
    segs = []
    for linha in texto.splitlines():
        m = TEMPO.match(linha)
        if m:
            segs.append({"t": segundos(m.group(1)), "d": 0, "x": FALADO.sub("", m.group(2).strip()).strip()})
        elif segs and linha.strip():
            resto = FALADO.sub("", linha.strip()).strip()
            if resto:
                segs[-1]["x"] = (segs[-1]["x"] + " " + resto).strip()
    segs = [s for s in segs if s["x"]]
    for a, b in zip(segs, segs[1:]):
        a["d"] = max(b["t"] - a["t"], 0)
    return segs


def problema(segs, duracao):
    """None se o texto serve; senão a explicação."""
    if len(segs) < 20:
        return f"só {len(segs)} trechos com minuto (copiou o painel inteiro, com os minutos?)"
    fora = sum(1 for a, b in zip(segs, segs[1:]) if b["t"] < a["t"])
    if fora > len(segs) * 0.02:
        return "os minutos estão fora de ordem (texto misturado?)"
    if duracao and segs[-1]["t"] < duracao * 0.8:
        return f"o texto para em {segs[-1]['t'] // 60} min e o vídeo tem {int(duracao) // 60} min (copie até o fim)"
    if duracao and segs[-1]["t"] > duracao * 1.05 + 60:
        return "o texto é mais longo que o vídeo (é de outro vídeo?)"
    return None


def base(ag):
    return f"{R}/data" if ag == "antt" else f"{R}/data/{ag}"


def info(ag, vid):
    with open(f"{base(ag)}/videos.jsonl", encoding="utf-8") as f:
        for linha in f:
            v = json.loads(linha)
            if v["id"] == vid:
                return v
    return {}


def gravar(ag, vid, segs):
    os.makedirs(f"{base(ag)}/transcricoes", exist_ok=True)
    with open(f"{base(ag)}/transcricoes/{vid}.json", "w", encoding="utf-8") as f:
        json.dump(segs, f, ensure_ascii=False)
    with open(f"{base(ag)}/transcricoes_coladas.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"video_id": vid, "segmentos": len(segs), "data": str(datetime.date.today()),
                            "fonte": "legenda copiada do painel do vídeo"}, ensure_ascii=False) + "\n")


def git(*a):
    return subprocess.run(["git", "-C", R, *a], capture_output=True, text=True).returncode == 0


def enviar(ag, vid):
    b = os.path.relpath(base(ag), R)
    git("add", f"{b}/transcricoes/{vid}.json", f"{b}/transcricoes_coladas.jsonl")
    git("commit", "-qm", f"[{ag}] texto copiado do vídeo {vid}")
    br = subprocess.run(["git", "-C", R, "branch", "--show-current"], capture_output=True, text=True).stdout.strip()
    if git("fetch", "-q", "origin", br) and git("merge", "-q", "--autostash", "--no-edit", f"origin/{br}") and git("push", "-q", "origin", br):
        print("  -> enviado ao GitHub")
    else:
        git("merge", "--abort")
        print("  !! gravado no Mac, mas não subiu. Ao final rode: git pull --no-edit ; git push")


def main():
    alvos = sys.argv[1:] or PADRAO
    feitos = 0
    for n, alvo in enumerate(alvos, 1):
        ag, vid = alvo.split(":", 1)
        v = info(ag, vid)
        if os.path.exists(f"{base(ag)}/transcricoes/{vid}.json"):
            print(f"[{n}/{len(alvos)}] {ag.upper()} {vid}: já tem texto")
            continue
        print(f"\n[{n}/{len(alvos)}] {ag.upper()} · {v.get('titulo', vid)} · {int(v.get('duracao') or 0) // 60} min")
        subprocess.run(["open", f"https://www.youtube.com/watch?v={vid}"])
        while True:
            resp = input("  Copie a transcrição e aperte Enter (p = pular, s = sair): ").strip().lower()
            if resp == "s":
                print(f"{feitos} texto(s) novo(s).")
                return
            if resp == "p":
                break
            texto = subprocess.run(["pbpaste"], capture_output=True, text=True).stdout
            segs = ler(texto)
            erro = problema(segs, v.get("duracao"))
            if erro:
                print("  Não gravei:", erro)
                continue
            gravar(ag, vid, segs)
            print(f"  ok: {len(segs)} trechos")
            enviar(ag, vid)
            feitos += 1
            break
    print(f"\n{feitos} texto(s) novo(s). Escreva no chat: mandei")


if __name__ == "__main__":
    main()
