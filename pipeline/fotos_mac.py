"""MAC: baixa em alta resolução as fotos oficiais (Flickr de órgãos públicos) que a nuvem não alcança. Não recorta nem troca nada:
grava em data/<ag>/dirigentes/brutas/<slug>.jpg; a nuvem confere a identidade pela legenda e recorta. Uso: python3 pipeline/fotos_mac.py"""
import json, glob, os, re, urllib.request, html, time
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def baixa(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
ok = falha = 0
for f in sorted(glob.glob("data/*/dirigentes/*.json") + glob.glob("data/dirigentes/*.json")):
    d = json.load(open(f, encoding="utf-8")); u = d.get("foto_alta_resolucao"); slug = os.path.basename(f)[:-5]
    out = f"{os.path.dirname(f)}/brutas/{slug}.jpg"
    if not u or os.path.exists(out): continue
    try:
        base = u.rstrip("/"); pag = None
        for tam in ("k", "h", "l"):  # 2048, 1600 e 1024 px
            s = baixa(f"{base}/sizes/{tam}/").decode("utf-8", "ignore")
            m = re.search(r'<img[^>]+src="(https://live\.staticflickr\.com/[^"]+\.jpg)"', s)
            if m: pag = s; break
        if not m: raise ValueError("imagem não localizada na página")
        img = baixa(m.group(1))
        if img[:2] != b"\xff\xd8": raise ValueError("resposta não é JPG")
        leg = baixa(base + "/").decode("utf-8", "ignore"); t = re.search(r'<meta (?:property|name)="og:description" content="([^"]*)"', leg)
        os.makedirs(os.path.dirname(out), exist_ok=True); open(out, "wb").write(img)
        json.dump({"pagina": u, "arquivo": m.group(1), "legenda": html.unescape(t.group(1)) if t else None}, open(out[:-4] + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        ok += 1; print("ok   ", slug, len(img) // 1024, "KB")
    except Exception as e: falha += 1; print("FALHA", slug, e)
    time.sleep(2)
print(f"{ok} fotos baixadas, {falha} falharam")
