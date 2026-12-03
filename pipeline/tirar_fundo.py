"""Tira o fundo de logos/imagens (fundo uniforme, em geral branco) e grava <nome>_semfundo.png transparente, recortado justo.
Uso: python3 pipeline/tirar_fundo.py docs/marca/clientes/copa-energia.jpg [--tol 28]
Método: preenchimento a partir das bordas (cor do canto ± tolerância) + suavização da borda (alfa por distância) + recorte.
Só para fundo liso. Foto de pessoa com fundo complexo: não usar (pedir imagem melhor). Nunca desenha logo."""
import sys, os
import numpy as np, cv2
from PIL import Image

def tirar(src, tol=28):
    im = np.array(Image.open(src).convert("RGB")).astype(np.int16)
    h, w, _ = im.shape
    cantos = np.array([im[2, 2], im[2, w - 3], im[h - 3, 2], im[h - 3, w - 3]])
    fundo = np.median(cantos, axis=0)
    dist = np.abs(im - fundo).max(axis=2)
    cand = (dist <= tol).astype(np.uint8)
    n, lab = cv2.connectedComponents(cand, connectivity=4)
    borda = set(lab[0, :]) | set(lab[-1, :]) | set(lab[:, 0]) | set(lab[:, -1])
    borda.discard(0)
    bg = np.isin(lab, list(borda))
    alfa = np.where(bg, 0, 255).astype(np.uint8)
    alfa = cv2.GaussianBlur(alfa, (3, 3), 0)
    # meia-transparência no anti-aliasing: quanto mais perto do fundo, mais transparente
    frac = np.clip(dist / float(max(tol * 3, 1)), 0, 1)
    alfa = np.where((alfa > 0) & (alfa < 255), (alfa * frac).astype(np.uint8), alfa)
    out = np.dstack([im.astype(np.uint8), alfa])
    ys, xs = np.where(alfa > 8)
    if len(ys):
        out = out[max(ys.min() - 2, 0):ys.max() + 3, max(xs.min() - 2, 0):xs.max() + 3]
    return Image.fromarray(out, "RGBA")

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    tol = int(sys.argv[sys.argv.index("--tol") + 1]) if "--tol" in sys.argv else 28
    for src in [a for a in sys.argv[1:] if os.path.exists(a)]:
        dst = os.path.splitext(src)[0] + "_semfundo.png"
        tirar(src, tol).save(dst, optimize=True)
        print("ok", dst)
