"""Confere logos PNG (sem fundo) antes de entrar em documento e grava a FOLHA DE CONTATO para olhar.
Uso: python3 pipeline/checar_logo.py logo_semfundo.png [logo_claro.png ...]
GRAVE (código 1): sem canal alfa; canto opaco (caixa de fundo); quase nada transparente; muito serrilhada (alfa intermediário alto).
AVISO: largura < 800 px (use --reconstruir em tirar_fundo.py ou peça arquivo maior); buracos internos grandes (letra oca).
Folha de contato: <nome>_folha.png = logo sobre branco e sobre #003B4C (capa). O modelo DEVE abrir a imagem e olhar."""
import sys, os
import numpy as np, cv2
from PIL import Image
AZUL = (0, 59, 76)
def checar(p):
    graves, avisos = [], []
    im = Image.open(p)
    if im.mode != "RGBA": graves.append("sem canal alfa (fundo não foi removido)"); im = im.convert("RGBA")
    a = np.array(im)[..., 3]; h, w = a.shape
    if min(a[0, 0], a[0, -1], a[-1, 0], a[-1, -1]) > 200 and (a > 200).mean() > 0.9: graves.append("cantos opacos: há caixa de fundo atrás da logo")
    elif (a > 200).mean() > 0.97: graves.append("quase nada transparente")
    inter = ((a > 25) & (a < 230)).sum() / max((a > 25).sum(), 1)
    if inter > 0.45: graves.append(f"borda muito serrilhada/difusa ({inter:.0%} dos pixels com alfa intermediário)")
    if w < 800: avisos.append(f"largura {w}px < 800: logo pode ficar pixelada; reconstruir (--reconstruir) ou pedir arquivo maior")
    sol = (a > 128).astype(np.uint8); n, lab = cv2.connectedComponents(1 - sol, connectivity=4)
    borda = set(lab[0, :]) | set(lab[-1, :]) | set(lab[:, 0]) | set(lab[:, -1])
    buracos = [i for i in range(1, n) if i not in borda and (lab == i).sum() > 0.002 * w * h]
    if len(buracos) > 12: avisos.append(f"{len(buracos)} buracos internos grandes: confira se as letras não ficaram ocas")
    # folha de contato
    pad = 30; W, H = w + 2 * pad, h + 2 * pad
    folha = Image.new("RGB", (W * 2, H), (255, 255, 255)); azul = Image.new("RGB", (W, H), AZUL)
    folha.paste(im, (pad, pad), im); folha.paste(azul, (W, 0)); folha.paste(im, (W + pad, pad), im)
    if folha.size[0] > 1800: folha = folha.resize((1800, int(folha.size[1] * 1800 / folha.size[0])))
    dst = os.path.splitext(p)[0] + "_folha.png"; folha.save(dst)
    return graves, avisos, dst
if __name__ == "__main__":
    arqs = [a for a in sys.argv[1:] if os.path.exists(a)]
    if not arqs: sys.exit(__doc__)
    cod = 0
    for p in arqs:
        g, av, dst = checar(p)
        print(("GRAVE " if g else "OK    ") + p + f"  ({Image.open(p).size[0]}x{Image.open(p).size[1]})")
        for x in g: print("   GRAVE:", x)
        for x in av: print("   aviso:", x)
        print("   folha de contato (abra e olhe):", dst)
        cod |= 1 if g else 0
    sys.exit(cod)
