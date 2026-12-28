#!/usr/bin/env python3
"""Capa (fundo do perfil) do LinkedIn do Grupo Nery: faixa de fotos de setor + logo.
Tamanho oficial 1584 x 396; sai também em 2x. Três versões (A, B, C) e prévias com o molde do perfil.
Uso: python3 pipeline/capa_linkedin.py   Saída: documentos/marketing/linkedin/"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
W, H, K = 1584, 396, 2                      # desenha em 2x e reduz
AZUL, LILAS = (0, 59, 76), (188, 207, 255)
SET = "docs/marca/setores/"; OUT = "documentos/marketing/linkedin/"; os.makedirs(OUT, exist_ok=True)
FRASE = "Tecnologia para engenharia e inteligência regulatória"
INTER = "/usr/share/fonts/opentype/inter/InterDisplay-Light.otf"
if not os.path.exists(INTER): INTER = "/usr/share/fonts/opentype/inter/Inter-Light.otf"


def petroleo():  # recorte da plataforma no mosaico já usado na capa do documento
    return Image.open(SET + "mosaico_quorum.jpg").crop((512, 0, 1002, 482))


# nome, foco horizontal (0 a 1), foco vertical
FOTOS = {"portos": (SET + "portos.jpg", .5, .55), "navegacao": (SET + "navegacao.jpg", .5, .5), "rodovias": (SET + "rodovias.jpg", .45, .5), "ferrovias": (SET + "ferrovias.jpg", .9, .75),
         "maquinas": (SET + "maquinas.jpg", .5, .5), "energia": (SET + "energia.jpg", .62, .45), "mineracao": (SET + "mineracao.jpg", .5, .5), "petroleo": (None, .5, .55)}


def tira(nome, w, h):
    p, fx, fy = FOTOS[nome]
    im = (petroleo() if p is None else Image.open(p)).convert("RGB")
    e = max(w / im.width, h / im.height); im = im.resize((int(im.width * e) + 1, int(im.height * e) + 1), Image.LANCZOS)
    x = min(max(int(im.width * fx - w / 2), 0), im.width - w); y = min(max(int(im.height * fy - h / 2), 0), im.height - h)
    im = im.crop((x, y, x + w, y + h))
    return ImageEnhance.Color(im).enhance(.8)


def arte(nomes, frase=True):
    nomes = [n for n in nomes if FOTOS[n][0] is None or os.path.exists(FOTOS[n][0])]
    w, h = W * K, H * K; fio = 3 * K
    im = Image.new("RGB", (w, h), AZUL); lw = (w - fio * (len(nomes) - 1)) / len(nomes)
    for i, n in enumerate(nomes):
        x = round(i * (lw + fio)); im.paste(tira(n, round(lw), h), (x, 0))
    # véu azul-petróleo: fechado à esquerda (foto do perfil) e atrás da logo, aberto no meio
    veu = Image.new("L", (w, 1)); px = veu.load()
    cx = .735                                                # centro do bloco da logo
    for x in range(w):
        t = x / w
        a = .88 if t < .2 else (.88 - (t - .2) / .12 * .62 if t < .32 else .26)           # esquerda fechada
        dlogo = abs(t - cx); a = max(a, .9 - max(0, dlogo - .15) / .05 * .64) if dlogo < .2 else a
        px[x, 0] = int(255 * min(max(a, 0), 1))
    im = Image.composite(Image.new("RGB", (w, h), AZUL), im, veu.resize((w, h)))
    d = ImageDraw.Draw(im)
    lg = Image.open("docs/marca/logo_grupo_nery.png").convert("RGBA")                    # logo real, passada a branco
    lg = lg.crop(lg.getbbox()); br = Image.new("RGBA", lg.size, (255, 255, 255, 0)); br.putalpha(lg.getchannel("A"))
    lwid = round(.24 * w); br = br.resize((lwid, round(lwid * lg.height / lg.width)), Image.LANCZOS)
    f = ImageFont.truetype(INTER, 19 * K); tw = d.textlength(FRASE, font=f)
    bh = br.height + ((26 * K + 24 * K) if frase else 0); y0 = (h - bh) // 2; x0 = round(cx * w - lwid / 2)
    im.paste(br, (x0, y0), br)
    if frase:
        yl = y0 + br.height + 14 * K
        d.line([(x0, yl), (x0 + 60 * K, yl)], fill=LILAS, width=2 * K)
        d.text((x0, yl + 12 * K), FRASE, font=f, fill=(255, 255, 255))
        assert x0 + tw < w - 60 * K, "frase passa da zona segura"
    return im


def previa(im, nome):  # molde: círculo da foto do perfil (computador) e corte lateral do celular
    p = im.resize((W, H), Image.LANCZOS).convert("RGB"); c = Image.new("RGB", (W, H + 150), "white"); c.paste(p, (0, 0))
    d = ImageDraw.Draw(c); d.ellipse((46, H - 208, 46 + 316, H + 108), fill=(205, 210, 214), outline="white", width=8)
    d.rectangle((W - 96, 44, W - 30, 110), outline=(255, 255, 255), width=3)             # botão da câmera
    c.save(OUT + f"previa_{nome}.png", optimize=True)


if __name__ == "__main__":
    V = {"A": (["portos", "navegacao", "rodovias", "ferrovias", "maquinas", "energia", "mineracao", "petroleo"], True),
         "B": (["portos", "navegacao", "rodovias", "ferrovias", "maquinas", "energia", "mineracao", "petroleo"], False),
         "C": (["portos", "rodovias", "maquinas", "energia"], True)}
    for k, (nomes, fr) in V.items():
        im = arte(nomes, fr); im.save(OUT + f"capa_{k}_2x.png", optimize=True)
        im.resize((W, H), Image.LANCZOS).save(OUT + f"capa_{k}.png", optimize=True); previa(im, k)
        print(k, os.path.getsize(OUT + f"capa_{k}_2x.png") // 1024, "KB")
