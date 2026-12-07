"""Tira o fundo de logos/imagens (fundo uniforme) e grava versões transparentes, recortadas justo:
  <nome>_semfundo.png  logo colorido sem fundo (para páginas claras)            [fundo claro/liso: modo padrão]
  <nome>_claro.png     o mesmo, com os pixels de pouco contraste sobre o azul da capa (#003B4C) trocados por branco
                       (para a CAPA escura: sem caixa branca atrás; o que já contrasta, como o laranja da Copa, fica)
  <nome>_cor.png       [modo --solido: logo CLARO sobre fundo sólido de cor, ex.: Axia branco sobre azul] a marca na cor do fundo, sobre transparente
Uso: python3 pipeline/tirar_fundo.py docs/marca/clientes/copa-energia.jpg [--tol 28]
     python3 pipeline/tirar_fundo.py clientes/_prospeccao/axia/logo_axia_recorte.png --solido
     python3 pipeline/tirar_fundo.py logo_pequena.png --reconstruir   [automático quando a imagem tem < 800 px de largura]
  Depois de gerar, roda pipeline/checar_logo.py (folha de contato em <nome>_folha.png: olhe a imagem antes de usar).
Método: preenchimento a partir das bordas (cor do canto ± tolerância) + suavização da borda (alfa por distância) + recorte.
Só para fundo liso. Foto de pessoa com fundo complexo: não usar (pedir imagem melhor). Nunca desenha logo."""
import sys, os, re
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

AZUL_CAPA = (0, 59, 76)  # AZUL de pipeline/design.py (fundo da capa)

def _lum(c):
    c = np.asarray(c, dtype=np.float64) / 255.0
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]

def claro(img, fundo=AZUL_CAPA, minimo=3.0):
    """Versão para fundo escuro: pixel com contraste < minimo sobre `fundo` vira branco; o resto fica como está (alfa preservado)."""
    a = np.array(img.convert("RGBA"))
    L = _lum(a[..., :3]); Lf = float(_lum(np.array(fundo)))
    contraste = (np.maximum(L, Lf) + 0.05) / (np.minimum(L, Lf) + 0.05)
    fraco = contraste < minimo
    a[..., :3][fraco] = 255
    return Image.fromarray(a, "RGBA")

def sobre_solido(src):
    """Logo claro sobre fundo sólido de cor (Axia): alfa = distância ao fundo; devolve (marca na cor do fundo, marca branca), ambas transparentes e recortadas."""
    im = np.array(Image.open(src).convert("RGB")).astype(np.int16)
    h, w, _ = im.shape
    fundo = np.median(np.array([im[2, 2], im[2, w - 3], im[h - 3, 2], im[h - 3, w - 3]]), axis=0)
    dist = np.abs(im - fundo).max(axis=2).astype(np.float64)
    alfa = np.clip(dist / max(dist.max(), 1.0) * 255.0 * 1.15, 0, 255).astype(np.uint8)
    def mk(rgb):
        out = np.dstack([np.full((h, w, 3), rgb, dtype=np.uint8), alfa])
        ys, xs = np.where(alfa > 8)
        return Image.fromarray(out[max(ys.min() - 2, 0):ys.max() + 3, max(xs.min() - 2, 0):xs.max() + 3], "RGBA")
    return mk(fundo.astype(np.uint8)), mk((255, 255, 255))

def reconstruir(src, alvo=1800):
    """Logo pequena/serrilhada sobre fundo claro: amplia (LANCZOS) + suaviza, alfa pela distância ao fundo, separa a cor da marca (saturada)
    do texto escuro por saturação. Devolve (semfundo: marca na cor + texto escuro sólido, claro: marca na cor + texto branco sólido)."""
    img = Image.open(src).convert("RGB"); w, h = img.size
    k = max(1, int(np.ceil(alvo / w)))
    up = np.array(img.resize((w * k, h * k), Image.LANCZOS))
    up = cv2.GaussianBlur(up, (0, 0), max(0.8, k * 0.55)).astype(np.float64)
    H, W, _ = up.shape
    fundo = np.median(np.array([up[2, 2], up[2, W - 3], up[H - 3, 2], up[H - 3, W - 3]]), axis=0)
    dist = np.abs(up - fundo).max(axis=2)
    alfa = np.clip((dist - 10.0) / 110.0, 0, 1)
    alfa = alfa * alfa * (3 - 2 * alfa)                      # suaviza a borda
    hsv = cv2.cvtColor(up.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float64)
    marca = (hsv[..., 1] > 90) & (alfa > 0.5)                # pixels saturados = cor da marca
    cor = np.median(up[marca], axis=0) if marca.sum() > 50 else np.array([0.0, 59.0, 76.0])
    escuro = np.median(up[(alfa > 0.9) & ~marca], axis=0) if ((alfa > 0.9) & ~marca).sum() > 50 else np.array([30.0, 30.0, 30.0])
    # tira manchas de JPEG (componentes pequenos) e dilata a marca para o contorno não ficar com halo da cor do texto
    n, lab, st, _ = cv2.connectedComponentsWithStats(marca.astype(np.uint8), connectivity=8)
    grandes = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 0.0006 * H * W])
    if grandes.sum() == 0 and marca.sum() > 0: grandes = marca
    mono = marca.sum() > 0.6 * (alfa > 0.5).sum() and (marca & ~grandes).sum() < 0.3 * marca.sum()   # logo de uma cor só (ex.: ONS): tudo é marca
    if mono: grandes = marca
    nucleo = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(k * 3) | 1, int(k * 3) | 1))
    peso_marca = cv2.GaussianBlur(cv2.dilate(grandes.astype(np.uint8), nucleo).astype(np.float32), (0, 0), k * 0.6)[..., None].clip(0, 1)
    if mono: peso_marca = np.ones_like(peso_marca)
    def mk(txt):
        rgb = peso_marca * cor + (1 - peso_marca) * np.array(txt, dtype=np.float64)
        out = np.dstack([rgb.clip(0, 255).astype(np.uint8), (alfa * 255).astype(np.uint8)])
        ys, xs = np.where(out[..., 3] > 8)
        return Image.fromarray(out[max(ys.min() - 4, 0):ys.max() + 5, max(xs.min() - 4, 0):xs.max() + 5], "RGBA")
    return mk(escuro), mk((255, 255, 255))

def _checar(*arqs):
    import subprocess
    subprocess.call([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "checar_logo.py"), *arqs])

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    tol = int(sys.argv[sys.argv.index("--tol") + 1]) if "--tol" in sys.argv else 28
    for src in [a for a in sys.argv[1:] if os.path.exists(a)]:
        base = os.path.splitext(src)[0]
        if "--solido" in sys.argv:
            cor, branco = sobre_solido(src)
            base = re.sub(r"_(recorte|semfundo|claro|branco|cor)$", "", base)
            cor.save(base + "_cor.png", optimize=True); branco.save(base + "_claro.png", optimize=True)
            print("ok", base + "_cor.png", base + "_claro.png")
            continue
        dst = base + "_semfundo.png"
        pequena = Image.open(src).size[0] < 800
        if "--reconstruir" in sys.argv or (pequena and "--sem-reconstruir" not in sys.argv):
            sf, cl = reconstruir(src); sf.save(dst, optimize=True); cl.save(base + "_claro.png", optimize=True)
            print("ok (reconstruída 4x)" if pequena else "ok (reconstruída)", dst, base + "_claro.png")
        else:
            im = tirar(src, tol); im.save(dst, optimize=True)
            claro(im).save(base + "_claro.png", optimize=True)
            print("ok", dst, base + "_claro.png")
        _checar(dst, base + "_claro.png")
