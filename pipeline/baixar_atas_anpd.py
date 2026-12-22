#!/usr/bin/env python3
"""Baixa pautas, atas e votos do Conselho Diretor da ANPD publicados em gov.br (circuitos e reuniões). Funciona na nuvem.
Uso: python3 pipeline/baixar_atas_anpd.py [--ano 2026] [--so-indice]
Saída: data/anpd/atas/indice.json (tabelas da página + arquivos) e data/anpd/atas/txt/<nome>.txt (texto; os PDFs não vão ao git)."""
import argparse, html, json, os, re, shutil, subprocess, tempfile, time, urllib.parse
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
B = "https://www.gov.br/anpd/pt-br/assuntos/deliberacoes-do-conselho-diretor"
ap = argparse.ArgumentParser(); ap.add_argument("--ano"); ap.add_argument("--so-indice", action="store_true"); ap.add_argument("--refazer-vazios", action="store_true", help="relê por OCR os textos vazios já baixados"); a = ap.parse_args()
PDF = os.environ.get("ANPD_PDF", "data/anpd/atas/pdf"); TXT = "data/anpd/atas/txt"
for d in (PDF, TXT): os.makedirs(d, exist_ok=True)


def get(u, saida=None):
    for k in range(3):
        p = subprocess.run(["curl", "-sSL", "-m", "90", "--fail", u] + (["-o", saida] if saida else []), capture_output=True)
        if p.returncode == 0: return p.stdout.decode("utf-8", "ignore")
        time.sleep(2 * (k + 1))
    return None


def texto(p):
    """Texto do PDF; se a página não tem texto (ata escaneada ou em curvas), lê por OCR quando há tesseract."""
    t = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True).stdout
    if len(re.sub(r"\s", "", t)) > 200 or not shutil.which("tesseract"): return t
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdftoppm", "-r", "200", "-l", "15", "-png", p, d + "/p"], capture_output=True)
        o = "\n".join(subprocess.run(["tesseract", f"{d}/{f}", "-", "-l", "por", "--psm", "6"], capture_output=True, text=True).stdout for f in sorted(os.listdir(d)))
    return "[OCR]\n" + o


limpa = lambda x: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip()


def tabelas(u, origem):
    t = get(u) or ""; out = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
        cel = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)
        ls = [urllib.parse.urljoin(u, html.unescape(h)) for h in re.findall(r'href="([^"]+)"', tr)]
        ls = [l for l in ls if ".pdf" in l and "gov.br/anpd" in l]
        if ls: out.append(dict(origem=origem, celulas=[limpa(c) for c in cel], arquivos=ls))
    return out


if a.refazer_vazios:
    import glob
    for f in sorted(glob.glob(TXT + "/*.txt")):
        c = open(f).read(); p = f"{PDF}/{os.path.basename(f)[:-4]}.pdf"
        if len(c) < 400 and os.path.exists(p): open(f, "w").write(c.split("\n", 1)[0] + "\n\n" + texto(p)); print("relido", f)
    raise SystemExit


I = tabelas(B + "/circuito-deliberativo", "circuito")
for y in range(2021, 2027): I += tabelas(f"{B}/avisos-de-reuniao/avisos-de-reuniao-deliberativa-{y}", f"reuniao-{y}"); time.sleep(1)
json.dump(I, open("data/anpd/atas/indice.json", "w"), ensure_ascii=False, indent=1)
print("linhas:", len(I), "arquivos:", sum(len(x["arquivos"]) for x in I))
if a.so_indice: raise SystemExit
ok = falha = 0
for x in I:
    for u in x["arquivos"]:
        n = re.sub(r"[^\w.-]", "_", re.search(r"([^/]+\.pdf)", u).group(1)); ano = re.search(r"20\d\d", n) or re.search(r"20\d\d", u)
        if a.ano and not (ano and ano.group(0) == a.ano): continue
        if n in ("ata.pdf", "votos.pdf"): n = re.search(r"/([^/]+)/[^/]+\.pdf", u).group(1) + "_" + n  # nomes repetidos em 2021: usa a pasta
        s = f"{TXT}/{n[:-4]}.txt"
        if os.path.exists(s): continue
        p = f"{PDF}/{n}"
        if not os.path.exists(p) and get(u, p) is None: falha += 1; print("falha", u); continue
        t = re.sub(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b", "[CPF omitido]", texto(p))
        open(s, "w").write(f"FONTE: {u}\n\n{t}"); ok += 1; time.sleep(0.7)
print("baixados:", ok, "falhas:", falha)
