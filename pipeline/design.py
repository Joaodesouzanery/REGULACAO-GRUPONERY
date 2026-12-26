"""Sistema de design único dos documentos (padrão Grupo Nery, nov/2026).
Cores fixas: azul petróleo #003B4C + lilás #BCCFFF + cinzas. No máximo 2 cores por página; status em tons de azul/cinza com rótulo.
Páginas: capa (foto do setor/cliente) · sumário · divisor de seção (foto + número) · página técnica branca (fio no topo, «↳», «→») · fim.
Kit por setor: docs/marca/setores/kit.json (fotos e ícone por setor; agência → setor). Use: import design as d; d.documento(paginas, titulo, saida)."""
import os, re, json, base64, html, math, datetime, subprocess
from pdf_leve import leve_html, leve_pdf

E = html.escape
AZUL, AZUL2, LILAS, TINTA, CINZA, FIO, NEVOA = "#003B4C", "#0F5468", "#BCCFFF", "#0B1A20", "#6B7780", "#D5DCE0", "#F2F5F7"
TONS = ["#003B4C", "#2E6475", "#5E8C9A", "#93B3BE", "#C7D6DC", "#E6EDF0"]  # escala monocromática para gráficos
SETOR_AG = {"antaq": "portos", "antt": "rodovias", "anm": "mineracao", "aneel": "energia", "ana": "agua", "anp": "petroleo_gas", "anatel": "telecom", "anvisa": "saude"}
def corte(t, n):
    """corta no fim de frase (se houver depois de 60% do limite) ou de palavra, com reticências; fecha parênteses abertos."""
    t = str(t or "")
    if len(t) <= n: return t
    a = t[:n]; m = max(a.rfind(". "), a.rfind("; "))
    a = a[:m + 1] if m >= n * 0.6 else a.rsplit(" ", 1)[0].rstrip(",;:( ") + "…"
    return a + ")" * max(0, a.count("(") - a.count(")"))


def eh_bloco(i):
    """Linha de «itens em bloco» / aprovação de ata: não é item de pauta e não entra em contagens."""
    it, a = str(i["item"] or "").lower(), str(i["assunto"] or "")
    return bool(re.search(r"bloco|^ata", it) or re.match(r"(Itens (do|de|\d+ a \d+).*bloco|Vota[cç][aã]o em bloco|Aprova[cç][aã]o da ata)", a, re.I))


def rotulo_tema(t):
    """Rótulo de tema com acento (comercializacao → Comercialização)."""
    from pdf_leve import TEMAS
    k = t.replace("_", " ").lower()
    return TEMAS.get(k) or k.capitalize()


NOME_AG = {"antaq": "ANTAQ", "antt": "ANTT", "anm": "ANM", "aneel": "ANEEL", "ana": "ANA", "anp": "ANP", "anatel": "ANATEL", "anvisa": "ANVISA", "ans": "ANS", "anac": "ANAC", "anpd": "ANPD"}


SUBST = {}   # {de: para} aplicado no HTML final de documento()


def b64(p):
    if not p or not os.path.exists(p): return ""
    ext = p.rsplit(".", 1)[-1].lower().replace("jpg", "jpeg").replace("svg", "svg+xml")
    if ext == "jpeg" and "dirigentes" in p and os.path.getsize(p) > 40000:   # retrato: aparece com ~1 pol; 400 px basta (original 800 fica no disco)
        from PIL import Image
        import io
        im = Image.open(p).convert("RGB"); im.thumbnail((400, 400), Image.LANCZOS)
        b = io.BytesIO(); im.save(b, "JPEG", quality=82, optimize=True)
        return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    return f"data:image/{ext};base64," + base64.b64encode(open(p, "rb").read()).decode()


def assada(foto, w_in, h_in, foco="50% 50%", grad_in=0.0, opac=1.0, sat=1.0, vel=None):
    """Foto + degradê/véu já aplicados numa JPEG (sem transparência no PDF: evita o «rosa» em alguns leitores).
    grad_in: largura (pol) do degradê azul→foto na borda esquerda; opac/sat: foto sobre fundo azul; vel: [(x0,x1,a0,a1)] véus azuis horizontais (0–1 da largura)."""
    from PIL import Image, ImageEnhance
    import io
    if not foto or not os.path.exists(foto): return ""
    k = (foto, w_in, h_in, foco, grad_in, opac, sat, str(vel))
    if k in _cache: return _cache[k]
    dpi = 110; W, H = int(w_in * dpi), int(h_in * dpi)
    im = Image.open(foto).convert("RGB"); iw, ih = im.size
    fx, fy = [float(x.strip("%")) / 100 for x in (foco.split() + ["50%"])[:2]]
    esc = max(W / iw, H / ih); im = im.resize((int(iw * esc) + 1, int(ih * esc) + 1))
    x0 = int((im.width - W) * fx); y0 = int((im.height - H) * fy); im = im.crop((x0, y0, x0 + W, y0 + H))
    if sat != 1: im = ImageEnhance.Color(im).enhance(sat)
    az = Image.new("RGB", (W, H), (0, 59, 76))
    if opac < 1: im = Image.blend(az, im, opac)
    mask = Image.new("L", (W, H), 0); px = mask.load()
    g = int(grad_in * dpi)
    for x in range(W):
        a = 0.0
        if g and x < g: a = 1 - x / g
        for (a_ini, a_fim, v0, v1) in (vel or []):
            if a_ini * W <= x <= a_fim * W: a = max(a, v0 + (v1 - v0) * (x - a_ini * W) / max(1, (a_fim - a_ini) * W))
        v = int(255 * min(1, a))
        for y in range(H): px[x, y] = v
    im = Image.composite(az, im, mask)
    b = io.BytesIO(); im.save(b, "JPEG", quality=84)
    _cache[k] = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode(); return _cache[k]



def ordem_diretoria(nomes, mandatos):
    """Diretor-Geral primeiro, depois titulares por início de mandato, substitutos por último (skill ordem-diretoria). Mesma regra do índice
    diretores/<ag>/README.md (diretores_lib.chave_grupo): grupo pelo cargo antes de «(» ou «;», início, fim legal (quem saiu antes vem antes) e nome."""
    import diretores_lib as L  # pipeline/ (como pdf_leve) já está no sys.path dos geradores
    hoje = datetime.date.today().isoformat()
    def m(n): return next((x for x in mandatos if x.get("diretor") == n and (x.get("fim_legal") or x.get("fim") or "9") >= hoje), {})
    def k(n):
        x = m(n)
        return (*L.chave_grupo([x] if x else []), n)
    return sorted(nomes, key=k)


def kit(setor):
    k = json.load(open("docs/marca/setores/kit.json")) if os.path.exists("docs/marca/setores/kit.json") else {}
    s = k.get(setor, {})
    capa = s.get("capa") or f"docs/marca/setores/recortes/{setor}_capa.jpg"
    if os.environ.get("FOTO_CAPA") and os.path.exists(os.environ["FOTO_CAPA"]): capa = os.environ["FOTO_CAPA"]  # foto da entidade (ex.: ONS = linha de transmissão, não eólica)
    divs = s.get("divisores") or [f"docs/marca/setores/recortes/{setor}_painel.jpg", capa]
    return {"capa": capa, "divisores": divs, "icone": s.get("icone"), "foco": s.get("foco", {})}


MARCA = os.environ.get("MARCA_PARCEIRO", "circle")  # parceiro na capa/cabeçalho: "iris", "circle" ou "nery" (só Grupo Nery). Perguntar ao usuário antes de cada documento.
def parceiros():
    """Lista de parceiros na marca: 'iris+circle' -> ['iris','circle']; 'nery' -> []."""
    return [m for m in MARCA.split("+") if m in ("iris", "circle")]
MARCAS = {"iris_b": "docs/marca/iris/logo_iris_branco.png", "iris_p": "docs/marca/iris/logo_iris_azul.png", "circle_b": "docs/marca/circle/logo_circle_branco.png", "circle_p": "docs/marca/circle/logo_circle_preto.png",
          "nery_b": "docs/marca/grupo_nery/logo_branco.png", "nery_a": "docs/marca/grupo_nery/logo_azul.png", "simbolo": "docs/marca/grupo_nery/simbolo_lilas.png"}
_cache = {}
def img(k):
    if k not in _cache: _cache[k] = b64(MARCAS.get(k, k))
    return _cache[k]


def _topo():
    if MARCA == "nery": return f'<img src="{img("nery_b")}" class="lgn" style="height:.32in">'
    ps = "<span class=\"sep\"></span>".join(f'<img src="{img(m + "_b")}" class="lgc {m}">' for m in parceiros())
    return f'{ps}<span class="sep"></span><span class="parc">em parceria com</span><img src="{img("nery_b")}" class="lgn">'


# ---------------- páginas ----------------
def logo_par(p):
    """(logo para fundo ESCURO, logo para fundo CLARO) de um cliente. Procura os irmãos gerados por pipeline/tirar_fundo.py:
    escuro = <base>_claro.png | <base>_branco.png (sem caixa branca na capa); claro = <base>_cor.png | _semfundo.png | o próprio arquivo.
    Sem versão escura, a capa cai na caixa branca (fallback) e o checar_documento.py avisa."""
    if not p: return None, None
    base = re.sub(r"_(semfundo|claro|branco|cor|recorte)?\.(png|jpe?g)$|\.(png|jpe?g)$", "", str(p))
    ach = lambda *suf: next((f"{base}{x}" for x in suf if os.path.exists(f"{base}{x}")), None)
    return ach("_claro.png", "_branco.png"), (ach("_cor.png", "_semfundo.png") or p)


PAG = {"w": 13.333, "h": 7.5, "retrato": False}
def formato(modo="paisagem"):
    """«retrato» = página em pé (A4), coluna estreita à esquerda e conteúdo à direita (ver lateral()); «paisagem» = 16:9 de sempre."""
    PAG.update({"w": 8.27, "h": 11.69, "retrato": True} if modo == "retrato" else {"w": 13.333, "h": 7.5, "retrato": False})
if os.environ.get("FORMATO") == "retrato": formato("retrato")   # página em pé por variável de ambiente (geradores antigos)
def ilustra(ag, var="claro"):
    p = f"docs/marca/ilustracoes/{ag}_{var}.png"
    return f'<img class="ilu" src="{b64(p)}">' if os.path.exists(p) else ""
def lateral(rotulo, corpo, extra="", sub=""):
    """linha no padrão em pé: rótulo (e ilustração ou número) na coluna esquerda, conteúdo à direita."""
    return f'<div class="lat"><div class="ll"><div class="lr">{rotulo}</div>{f"<div class=lsub>{sub}</div>" if sub else ""}{extra}</div><div class="lc">{corpo}</div></div>'
def kpi(n, t): return f'<div class="lk"><b>{E(str(n))}</b><span>{E(t)}</span></div>'
def capa(foto, foco, eyebrow, titulo, subtitulo, linha_fina, numeros, logo_cliente=None):
    if PAG["retrato"]:
        nums = "".join(f'<div class="cn"><b>{E(str(a))}</b><span>{E(t)}</span></div>' for a, t in numeros)
        return f'''<section class="pg capa"><div class="ctop">{_topo()}</div><div class="cbody"><div class="eb">{E(eyebrow)}</div><h1>{E(titulo)}</h1><div class="cs">{E(subtitulo)}</div><div class="cl">{E(linha_fina)}</div></div>
<div class="cf" style="background-image:url({assada(foto, 8.27, 5.0, foco)})"></div><div class="cbar">{nums}</div></section>'''
    def _conc(a, t):  # concordância do rótulo com o número do KPI: «1 item no mês», «1 tema monitorado», «1 próxima reunião»
        if str(a).strip() != "1": return t
        for pl, sg in (("itens", "item"), ("temas", "tema"), ("reuniões", "reunião"), ("próximas", "próxima"), ("monitorados", "monitorado"), ("decisões", "decisão"), ("relatorias", "relatoria"), ("divergentes", "divergente"), ("dias", "dia"), ("oficiais", "oficial")):
            t = re.sub(rf"\b{pl}\b", sg, t, count=1) if t.split()[0:1] and re.match(rf"\s*(\w+\s+){{0,2}}{pl}\b", t) else t
        return t
    nums = "".join(f'<div class="cn"><b>{E(str(a))}</b><span>{E(_conc(a, t))}</span></div>' for a, t in numeros)
    return f'''<section class="pg capa"><div class="cf" style="background-image:url({assada(foto, 8.433, 6.15, foco, grad_in=1.2)})"></div>
<div class="ctop">{_topo()}</div>
<div class="cbody"><div class="eb">{E(eyebrow)}</div>{(lambda _e, _c: f'<div class="lcli lclib"><img src="{b64(_e)}"></div>' if _e else f'<div class="lcli"><img src="{b64(_c)}"></div>')(*logo_par(logo_cliente)) if logo_cliente else ''}<h1>{E(titulo)}</h1><div class="cs">{E(subtitulo)}</div><div class="cl">{E(linha_fina)}</div></div>
<div class="cbar">{nums}</div></section>'''


def sumario(itens, foto, foco="50% 50%"):
    li = "".join(f'<div class="si"><span class="sn">{k + 1:02d}</span><div><b>{E(t)}</b><span>{E(d)}</span></div></div>' for k, (t, d) in enumerate(itens))
    return f'''<section class="pg sum"><div class="sf" style="background-image:url({b64(foto)});background-position:{foco}"></div>
<div class="sc"><div class="eb az">Conteúdo</div><h2 class="sh">O que está neste documento</h2><div class="sl">{li}</div></div></section>'''


def onda_pontos(w=520, h=230, cor="#BCCFFF", fundo="#FFFFFF"):
    """onda de pontos como na referência de folder — PNG «assado» (sem SVG/transparência)"""
    import math, base64 as _b, io
    from PIL import Image, ImageDraw
    E2 = 4; im = Image.new("RGB", (w * E2, h * E2), fundo); dr = ImageDraw.Draw(im)
    for r in range(14):
        for k in range(46):
            x = k * w / 45; y = h * 0.55 + math.sin(k / 6.5 + r / 3.2) * h * 0.28 - r * 7 + r * r * 0.35
            raio = 1.4 + 3.0 * (k / 45) * (1 - r / 16)
            dr.ellipse([(x - raio) * E2, (y - raio) * E2, (x + raio) * E2, (y + raio) * E2], fill=cor)
    b = io.BytesIO(); im.resize((w * 2, h * 2), Image.LANCZOS).save(b, "PNG", optimize=True)
    return f'<img class="onda" src="data:image/png;base64,{_b.b64encode(b.getvalue()).decode()}">'


def conteudo(blocos, foto, foco="50% 50%", titulo="Conteúdo"):
    """página de conteúdo estilo folder: faixa de foto no topo, blocos numerados (título, subtítulo) e onda de pontos"""
    bl = "".join(f'<div class="sb"><div class="sn">{k:02d}</div><b>{E(t)}</b><span>{E(s)}</span></div>' for k, (t, s) in enumerate(blocos, 1))
    return f'''<section class="pg sum"><div class="sf" style="background-image:url({assada(foto, PAG["w"], 4.2 if PAG["retrato"] else 2.6, foco, grad_in=0.6)})"><h1>{E(titulo)}</h1></div>
<div class="sg">{bl}</div>{onda_pontos(cor="#93B3BE")}</section>'''


def divisor(n, titulo, texto, foto, foco="50% 50%"):
    return f'''<section class="pg div"><div class="df" style="background-image:url({assada(foto, 7.933, 7.5, foco, grad_in=1.4)})"></div>
<div class="dc"><div class="dn">{n:02d}</div><h2>{E(titulo)}</h2><p>{E(texto)}</p></div>{onda_pontos(cor="#2E6475", fundo=AZUL)}<img src="{img("simbolo")}" class="dsim"></section>'''


def tecnica(secao, titulo, corpo, ag, rodape="", logo_cliente=None):
    marca = f'<img src="{b64(logo_par(logo_cliente)[1])}" class="hcli">' if logo_cliente else (''.join(f'<img src="{img(m + "_p")}" class="hcp {m}">' for m in parceiros()) + f'<img src="{img("nery_a")}" class="hn">' if MARCA != "nery" else f'<img src="{img("nery_a")}" class="hn">')
    pe = f'<div class="tpe">{"".join(f'<img src="{img(m + "_p")}" class="pc">' for m in parceiros())}<span>em parceria com</span><img src="{img("nery_a")}" class="pn"></div>' if logo_cliente else ""
    return f'''<section class="pg tec">{pe}<header><span class="hs">{E(NOME_AG.get(ag, ag.upper()))} · {E(secao)}</span><span class="hsp"></span>{marca}</header>
<h2 class="th">{f'<span class="tnum">{E(secao.split(" ")[0])}</span>' if re.match(r"\d", secao) else ""}{E(titulo)}</h2><div class="tb">{corpo}</div>{f'<div class="trod">{rodape}</div>' if rodape else ''}</section>'''


def fim(texto, contato="", foto=None, foco="50% 50%", titulo="Obrigado."):
    """encerramento estilo brochura: página azul, foto do setor ao fundo, «Obrigado.» grande e faixa branca de contato no rodapé."""
    fo = f'<div class="ff" style="background-image:url({assada(foto, 13.333, 6.65, foco, opac=.55, sat=.6, vel=[(0, .25, 1, 1), (.25, .6, 1, .55), (.6, 1, .55, .25)])})"></div>' if foto else ""
    return f'''<section class="pg fim">{fo}<div class="fc"><div class="ftop">{_topo()}</div>
<h2 class="fh">{E(titulo)}</h2><span class="fr"></span><p>{texto}</p></div>
<div class="fbar"><img src="{img("nery_a")}" class="hn"><span class="fsp"></span><span>{E(contato)}</span></div></section>'''


def whitepaper(rotulo, itens, intro="", foto=None, foco="50% 50%", h_foto="2.1in"):
    """bloco no estilo whitepaper: rótulo azul à esquerda, linhas «01 Título →» com parágrafo à direita, fio entre itens, foto arredondada embaixo.
    itens = [(titulo, html_texto)]"""
    li = "".join(f'<div class="wr"><span class="wn">{k + 1:02d}</span><span class="wt">{E(t)}</span><span class="wa">→</span><div class="wx">{x}</div></div>' for k, (t, x) in enumerate(itens))
    return (f'<div class="wp"><div class="wl">{E(rotulo)}</div><div class="wi">{intro}</div></div>{li}'
            + (f'<div class="wf" style="height:{h_foto};background-image:url({b64(foto)});background-position:{foco}"></div>' if foto else ""))


def agenda_cards(cal, n=3):
    """um cartão por reunião: período (virtual = vários dias), formato e se tem transmissão."""
    import notas_cliente as nc
    cs = []
    for x in cal[:n]:
        virt = x.get("formato") == "virtual" or x.get("transmitida") is False
        cs.append(f'<div class="ag{" agv" if virt else ""}"><div class="agd">{nc.periodo(x)}</div><div class="agn">{("reunião nº " + E(str(x.get("reuniao", "")))) if str(x.get("reuniao", "")).isdigit() and not x.get("formato") else E(str(x.get("reuniao", ""))) + "ª reunião da diretoria"}</div>'
                  f'<div class="agf">{"● virtual · " + str(len(nc.dias_reuniao(x))) + " dias" if virt else "● " + E(x.get("formato", "") or "formato a confirmar")}</div>'
                  f'<div class="agt">{"sem transmissão: resultado só na ata" if virt else ("transmissão e link no minuto, se houver" if not x.get("formato") else "transmitida: vídeo e link no minuto")}</div></div>')
    return '<div class="ags">' + "".join(cs) + "</div>"


def notas_box(notas, titulo="O que observar"):
    if not notas: return ""
    return f'<div class="nbx"><div class="nbh">{E(titulo)}</div><ul>' + "".join(f"<li>{t}</li>" for _, _, t in notas) + "</ul></div>"


def selo_placar(txt, tipo):
    return f'<span class="spl spl-{tipo}">{E(txt)}</span>'


def lista_tripla(cols):
    """3 colunas numeradas com → (estilo «Getting Started»). cols=[(titulo,[itens])]"""
    return '<div class="l3">' + "".join(f'<div><div class="l3h"><span>{k + 1}</span><u>{E(t)}</u></div><ul class="arr sm">{"".join(f"<li>{x}</li>" for x in xs)}</ul></div>' for k, (t, xs) in enumerate(cols)) + "</div>"


def quadro_mandatos(cadeiras, desde="2018-01-01", ate=None, foto_fn=None, ex=False):
    """controle da diretoria por cadeira: ocupante atual + linha do tempo de ocupantes (VAGO hachurado) + substitutos.
    cadeiras=[{"cadeira","ocupantes":[{"nome","tipo","ordem_mandato","inicio","fim_legal","posse","saida","decreto"}],"lista_triplice"}]"""
    hoje = (ate or datetime.date.today().isoformat())
    t0, t1 = datetime.date.fromisoformat(desde), datetime.date.fromisoformat(hoje)
    W = (t1 - t0).days or 1
    pos = lambda x: max(0, min(100, 100 * (datetime.date.fromisoformat(str(x)[:10]) - t0).days / W)) if x else 100
    fd = lambda x: datetime.date.fromisoformat(str(x)[:10]).strftime("%d/%m/%Y") if x and len(str(x)) >= 10 else (str(x) if x else "—")
    anos = "".join(f'<span style="left:{pos(f"{a}-01-01")}%">{a}</span>' for a in range(t0.year, t1.year + 1))
    out = f'<div class="qm"><div class="qmh"><span>Cadeira</span><span>Em exercício</span><span class="qax">{anos}</span></div>'
    for cad in cadeiras:
        oc = [o for o in cad.get("ocupantes", []) if (o.get("saida") or o.get("fim_legal") or hoje) >= desde]
        tit = [o for o in oc if (o.get("tipo") or "titular").lower().startswith("tit")]
        atual = next((o for o in oc if not o.get("saida") and (o.get("posse") or o.get("inicio") or "9") <= hoje and (o.get("fim_legal") or "9") >= hoje), None)
        barras = ""
        for o in oc:
            a, b = o.get("posse") or o.get("inicio"), o.get("saida") or (o.get("fim_legal") if (o.get("fim_legal") or "9") < hoje else hoje)
            if not a: continue
            sub = not (o.get("tipo") or "titular").lower().startswith("tit")
            l, r = pos(a), pos(b)
            ant = o is not atual and not sub
            barras += f'<i class="{"qs" if sub else "qx" if ant else "qt"}" style="left:{l}%;width:{max(r - l, .4)}%" title="{E(o["nome"])}"><em>{E(o["nome"].split()[0] + " " + o["nome"].split()[-1]) if r - l > 9 else ""}</em></i>'
        cr = f'<i class="qn" style="left:0;width:{pos(cad["criada"])}%"></i>' if cad.get("criada") else ""
        barras = f'<div class="qv"></div>' + cr + barras  # fundo hachurado = vago
        if atual:
            ft = foto_fn(atual.get("nome_chave") or atual["nome"]) if foto_fn else ""
            info = (f'{ft}<div><b>{E(atual["nome"])}</b><span>{E((atual.get("tipo") or "Titular").capitalize())}'
                    f'{" · " + str(atual["ordem_mandato"]) + "º mandato da cadeira" if atual.get("ordem_mandato") else ""}</span>'
                    f'<span>mandato {fd(atual.get("inicio"))} → {fd(atual.get("fim_legal"))} · posse {fd(atual.get("posse"))}</span>'
                    f'<span>{E(atual.get("decreto") or "decreto a confirmar")}</span></div>')
        else:
            info = '<div><b class="qvago">VAGO</b><span>sem titular em exercício</span></div>'
        hist = " · ".join(f'{E(o["nome"].split()[0] + " " + o["nome"].split()[-1])} ({fd(o.get("posse") or o.get("inicio"))[-4:]}–{fd(o.get("saida"))[-4:] if o.get("saida") else "…"}{", subst." if not (o.get("tipo") or "titular").lower().startswith("tit") else ""})' for o in oc if o is not atual)
        lt = f'<div class="qlt">Lista tríplice: {E(", ".join(cad["lista_triplice"]))}</div>' if cad.get("lista_triplice") else ""
        out += f'<div class="qr"><div class="qc">{E(cad["cadeira"])}</div><div class="qa">{info}</div><div class="qb"><div class="qtl">{barras}</div><div class="qh">{hist}</div>{lt}</div></div>'
    exh = ""
    if ex:
        vistos, lst = set(), []
        atuais = {o["nome"] for cad in cadeiras for o in cad.get("ocupantes", []) if not o.get("saida")}
        for cad in cadeiras:
            for o in cad.get("ocupantes", []):
                if o.get("saida") and (o.get("saida") >= desde) and o["nome"] not in atuais and o["nome"] not in vistos and (o.get("tipo") or "titular").lower().startswith("tit"):
                    vistos.add(o["nome"]); lst.append((o, cad["cadeira"]))
        def papel(o, cad):
            return "Ex-Diretor(a)-Geral" if "Geral" in cad else "Ex-Diretor(a)"
        exh = '<div class="qex"><div class="qexh">Saíram do colegiado desde ' + desde[:4] + '</div><div class="qexg">' + "".join(
            f'<div class="qe">{foto_fn(o.get("nome_chave") or o["nome"]) if foto_fn else ""}<div><b>{E(o["nome"])}</b><span>{papel(o, cad)} · {fd(o.get("posse") or o.get("inicio"))[-4:]} a {fd(o.get("saida"))[-4:]}</span></div></div>'
            for o, cad in lst) + "</div></div>"
    return out + '<div class="qleg"><i class="qt"></i>em exercício <i class="qx"></i>ex-diretor(a) <i class="qs"></i>substituto/interino <i class="qv0"></i>vago</div>' + exh + "</div>"


# ---------------- blocos ----------------
def conceito(n, titulo, sub, itens=None, texto=None):
    """bloco no estilo «Conceito 1 ↳ Título» com fio no topo, subtítulo sublinhado e lista com →."""
    li = "".join(f'<li>{x}</li>' for x in (itens or []))
    return f'''<div class="cc"><div class="ccn">{E(n)}</div><div class="cct">↳ {E(titulo)}</div>{f'<div class="ccs">{E(sub)}</div>' if sub else ''}
{f'<div class="cctx">{texto}</div>' if texto else ''}{f'<ul class="arr">{li}</ul>' if li else ''}</div>'''


def grade(*blocos, cols=2):
    return f'<div class="gd" style="grid-template-columns:repeat({cols},1fr)">{"".join(blocos)}</div>'


def numeros(pares):
    return '<div class="nums">' + "".join(f'<div><b>{E(str(a))}</b><span>{E(t)}</span></div>' for a, t in pares) + "</div>"


def legenda_visual(total, partes, chips=()):
    """Legenda visual no lugar do parágrafo «Como ler»: a conta que fecha em números (total = parte + parte + parte) e chips do recorte.
    total = (número, rótulo); partes = [(número, rótulo), ...]; chips = [texto, ...]. As definições longas ficam no glossário e no rodapé (1 linha)."""
    cel = lambda n, t, cor: f'<div class="lc" style="border-top-color:{cor}"><b>{E(str(n))}</b><span>{E(t)}</span></div>'
    corpo = cel(total[0], total[1], AZUL) + '<div class="op">=</div>' + '<div class="op">+</div>'.join(cel(n, t, TONS[k + 1]) for k, (n, t) in enumerate(partes))
    return f'<div class="leg">{corpo}</div>' + (('<div class="chips">' + "".join(f'<span class="chip">{E(c)}</span>' for c in chips if c) + "</div>") if chips else "")


def tabela(cab, linhas, larg=None):
    th = "".join(f'<th{f" style=width:{larg[k]}" if larg else ""}>{E(c)}</th>' for k, c in enumerate(cab))
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>" for l in linhas)
    return f'<table class="tt"><tr>{th}</tr>{tr}</table>'


def barras(linhas, fmt=lambda v: f"{v}"):
    mx = max([v for _, v, _ in linhas] + [1e-9])
    return '<div class="bb">' + "".join(f'<div class="br"><span>{E(l)}</span><i><em style="width:{100 * v / mx:.0f}%"></em></i><b>{fmt(v)}</b><small>{E(x)}</small></div>' for l, v, x in linhas) + "</div>"


def rosca(cont, rot=""):
    tot = sum(cont.values()) or 1; r, cx = 54, 70; a0 = -math.pi / 2; arcs = ""; leg = ""
    for k, (lab, v) in enumerate(cont.items()):
        if not v: continue
        cor = TONS[min(k, len(TONS) - 1)]; a1 = a0 + 2 * math.pi * v / tot
        arcs += f'<path d="M{cx + r * math.cos(a0):.1f},{cx + r * math.sin(a0):.1f} A{r},{r} 0 {1 if a1 - a0 > math.pi else 0} 1 {cx + r * math.cos(a1 - 1e-4):.1f},{cx + r * math.sin(a1 - 1e-4):.1f}" stroke="{cor}" stroke-width="18" fill="none"/>'
        leg += f'<div><i style="background:{cor}"></i>{E(str(lab))}<b>{v}</b></div>'; a0 = a1
    return f'<div class="ro"><svg width="140" height="140">{arcs}<text x="{cx}" y="{cx + 2}" text-anchor="middle" class="rt">{tot}</text><text x="{cx}" y="{cx + 18}" text-anchor="middle" class="rs">{E(rot)}</text></svg><div class="rl">{leg}</div></div>'


def citacao(texto, quem, onde, link):
    return f'<blockquote class="q">«{E(texto)}»<cite>{E(quem)} · {E(onde)}{f" · <a href={chr(34)}{link}{chr(34)}>vídeo no minuto →</a>" if link else ""}</cite></blockquote>'


def pessoa(foto_html, nome, cargo, linhas):
    return f'<div class="ps">{foto_html}<div><b>{E(nome)}</b><span>{E(cargo)}</span>{"".join(f"<p>{x}</p>" for x in linhas)}</div></div>'


def quem_decide(pessoas):
    """Todos os retratos numa página só: cada item = (foto_html, nome, cargo, [linhas]). Grade de 3 colunas, retrato 1,1in."""
    return '<div class="qd">' + "".join(f'<div class="ps qdc">{f}<div><b>{E(n)}</b><span>{E(c)}</span>{"".join(f"<p>{x}</p>" for x in l)}</div></div>' for f, n, c, l in pessoas) + "</div>"


def selo(t):
    return f'<span class="selo">{E(t)}</span>'


CSS = f"""@page{{size:13.333in 7.5in;margin:0}}*{{box-sizing:border-box}}body{{margin:0;font-family:'Inter Display',Inter,system-ui,sans-serif;color:{TINTA};-webkit-print-color-adjust:exact;print-color-adjust:exact;font-weight:400}}
.pg{{width:13.333in;height:7.5in;position:relative;overflow:hidden;page-break-after:always;background:#fff}}h1,h2,h3{{margin:0;font-weight:500;letter-spacing:-.01em}}a{{color:{AZUL};text-decoration:underline;text-underline-offset:2px}}
.eb{{font-size:9.8pt;letter-spacing:.18em;text-transform:uppercase;color:{LILAS}}}.eb.az{{color:{AZUL2}}}
.capa{{background:{AZUL};color:#fff}}.cf{{position:absolute;inset:0 0 1.35in 4.9in;background-size:cover}}.cv{{position:absolute;left:4.9in;top:0;width:1.2in;bottom:1.35in;background:linear-gradient(90deg,{AZUL},rgba(0,59,76,0))}}
.ctop{{position:absolute;left:.6in;top:.5in;display:flex;align-items:center;gap:12px}}.lgc{{height:.32in}}.lgc.iris{{height:.42in}}.hcp.iris{{height:.26in}}.lgn{{height:.24in}}.sep{{width:1px;height:.3in;background:rgba(255,255,255,.35)}}.parc{{font-size:8.6pt;letter-spacing:.14em;text-transform:uppercase;color:rgba(255,255,255,.65)}}
.cbody{{position:absolute;left:.6in;top:1.75in;width:4.1in}}.lcli{{background:#fff;display:inline-block;padding:8px 12px;margin:.18in 0 .08in}}.lcli img{{height:.4in;display:block}}.lcli.lclib{{background:none;padding:0}}.lcli.lclib img{{height:.9in;width:auto;max-width:2.6in;object-fit:contain;object-position:left center}}.capa h1{{font-size:34pt;font-weight:400;line-height:1.05;margin-top:.1in}}.cs{{font-size:11.5pt;color:{LILAS};margin-top:.1in;font-weight:300}}.cl{{font-size:8.7pt;color:rgba(255,255,255,.6);margin-top:.18in;line-height:1.45}}
.cbar{{position:absolute;left:0;right:0;bottom:0;height:1.35in;background:#fff;display:grid;grid-template-columns:repeat(4,1fr);padding:.28in .6in;gap:.4in;color:{TINTA}}}.cn{{border-top:1px solid {AZUL};padding-top:.1in}}.cn b{{font-size:26pt;font-weight:300;color:{AZUL};display:block;line-height:1}}.cn span{{font-size:9.2pt;color:{CINZA};display:block;margin-top:.06in}}
.sum{{display:grid;grid-template-columns:4.6in 1fr}}.sf{{background-size:cover}}.sc{{padding:.7in .7in}}.sh{{font-size:24pt;font-weight:300;color:{AZUL};margin:.12in 0 .35in}}.sl{{display:grid;grid-template-columns:1fr 1fr;gap:.28in .5in}}.si{{display:flex;gap:.18in;border-top:1px solid {FIO};padding-top:.12in}}.sn{{font-size:22pt;font-weight:300;color:{AZUL2};line-height:1}}.si b{{display:block;font-weight:500;font-size:11pt}}.si span{{font-size:9.9pt;color:{CINZA};line-height:1.4}}
.div{{background:{AZUL};color:#fff}}.div img.onda{{position:absolute;left:.3in;bottom:.25in;width:5in!important;height:2.2in!important;display:block}}.sum{{display:block!important;padding:0!important}}.sum .sf{{position:absolute;left:0;right:0;top:0;height:2.6in;background-size:cover}}.sum .sf h1{{position:absolute;left:.6in;bottom:.35in;color:#fff;font-size:34pt;font-weight:300;letter-spacing:.04em;margin:0}}.sum .sg{{position:absolute;left:.6in;right:.6in;top:2.95in;display:grid;grid-template-columns:repeat(3,1fr);gap:.35in .45in}}.sum .sb{{border-top:2px solid {LILAS};padding-top:.1in}}.sum .sn{{font-size:28pt;font-weight:300;color:{AZUL};line-height:1}}.sum .sb b{{display:block;font-size:13pt;color:{AZUL};margin:.06in 0 .03in}}.sum .sb span{{font-size:10pt;color:{CINZA}}}.sum img.onda{{position:absolute;right:0;bottom:0;width:3.8in!important;height:1.6in!important;display:block}}.df{{position:absolute;inset:0 0 0 5.4in;background-size:cover}}.dv{{position:absolute;left:5.4in;top:0;bottom:0;width:1.4in;background:linear-gradient(90deg,{AZUL},rgba(0,59,76,0))}}
.dc{{position:absolute;left:.7in;top:1.6in;width:4.5in}}.dn{{font-size:84pt;font-weight:200;color:{LILAS};line-height:1}}.div h2{{font-size:28pt;font-weight:400;margin:.18in 0 .14in}}.div p{{font-size:12.1pt;line-height:1.55;color:rgba(255,255,255,.8);font-weight:300}}.dsim{{position:absolute;left:.7in;bottom:.55in;height:.32in}}
.tec{{padding:.45in .6in .4in}}.tec header{{display:flex;align-items:center;gap:12px;border-top:1px solid {TINTA};padding-top:.1in}}.hs{{font-size:9.5pt;letter-spacing:.14em;text-transform:uppercase;color:{CINZA}}}.hsp{{flex:1}}.hn{{height:.2in}}.hcli{{height:.3in}}.hcp{{height:.22in}}.tpe{{position:absolute;right:.6in;bottom:.1in;display:flex;align-items:center;gap:6px;font-size:9pt;letter-spacing:.1em;text-transform:uppercase;color:{CINZA}}}.tpe .pc{{height:.15in}}.tpe .pn{{height:.12in}}
.th{{font-size:22pt;font-weight:400;color:{AZUL};margin:.2in 0 .22in;max-width:11.5in;padding-bottom:.1in;border-bottom:2px solid {LILAS};display:flex;align-items:center;gap:.14in}}.tnum{{font-size:11.5pt;font-weight:600;color:#fff;background:{AZUL};border-radius:999px;padding:3px 11px;letter-spacing:.04em;flex:none}}.tb h3{{font-size:13.5pt;font-weight:600;color:{AZUL};text-transform:uppercase;letter-spacing:.06em;border-left:3px solid {LILAS};padding-left:8px;margin:.2in 0 .1in}}.tb{{font-size:12pt;line-height:1.45}}.trod{{position:absolute;left:.6in;right:3.2in;bottom:.22in;font-size:9pt;color:{CINZA};border-top:1px solid {FIO};padding-top:.05in}}
.gd{{display:grid;gap:.25in .45in}}.cc{{border-top:1px solid {FIO};padding-top:.1in}}.ccn{{font-size:13pt;color:{AZUL2};font-weight:400}}.cct{{font-size:13pt;color:{AZUL2};font-weight:400;margin-bottom:.1in}}.ccs{{text-decoration:underline;text-underline-offset:3px;margin-bottom:.1in;font-size:12pt}}
.cctx p{{margin:0 0 .08in;text-align:justify;hyphens:auto}}ul.arr{{list-style:none;padding:0;margin:0}}ul.arr li{{padding-left:.3in;position:relative;margin:.04in 0}}ul.arr li:before{{content:"→";position:absolute;left:0;color:{AZUL2}}}
.leg{{display:grid;grid-template-columns:1.05fr auto 1fr auto 1.2fr auto 1fr;align-items:start;gap:.07in;margin:.05in 0 .14in}}.leg .lc{{border-top:3px solid {AZUL};padding-top:.07in}}.leg .lc b{{font-size:22pt;font-weight:300;color:{AZUL};display:block;line-height:1.05}}.leg .lc span{{font-size:9.5pt;color:{CINZA};line-height:1.25;display:block}}.leg .op{{font-size:17pt;color:{CINZA};padding-top:.1in;font-weight:300}}.chips{{display:flex;gap:.1in;flex-wrap:wrap;margin-bottom:.06in}}.chip{{font-size:10pt;color:{AZUL2};border:1px solid {AZUL2};border-radius:999px;padding:2px 11px;white-space:nowrap}}.nums{{display:grid;grid-template-columns:repeat(4,1fr);gap:.3in;margin:.05in 0 .2in}}.nums div{{border-top:1px solid {AZUL};padding-top:.07in}}.nums b{{font-size:22pt;font-weight:300;color:{AZUL};display:block;line-height:1.05}}.nums span{{font-size:10pt;color:{CINZA}}}
table.tt{{width:100%;border-collapse:collapse;font-size:10.5pt}}.tt th{{text-align:left;font-weight:500;color:{CINZA};font-size:9.5pt;letter-spacing:.06em;text-transform:uppercase;border-bottom:1px solid {TINTA};padding:4px 6px}}.tt td{{border-bottom:1px solid {FIO};padding:4px 8px;vertical-align:top;line-height:1.4}}.tt tr:nth-child(even) td{{background:#F4F7FA}}.tt{{margin-bottom:.22in}}.tt th{{background:#E6EEF5;color:{AZUL};border-bottom:2px solid {AZUL};padding:6px 8px;text-align:left}}.tt + p,.tt + div{{margin-top:.1in}}
.bb .br{{display:grid;grid-template-columns:1.4in 1fr .45in .9in;gap:8px;align-items:center;font-size:10.5pt;margin:5px 0}}.br i{{height:6px;background:{NEVOA};display:block}}.br em{{display:block;height:100%;background:{AZUL}}}.br b{{font-weight:500}}.br small{{color:{CINZA};font-size:9.5pt}}
.ro{{display:flex;align-items:center;gap:.16in}}.rt{{font-size:20pt;font-weight:300;fill:{AZUL}}}.rs{{font-size:8pt;fill:{CINZA}}}.rl div{{font-size:10.5pt;display:flex;align-items:center;gap:6px;margin:3px 0}}.rl i{{width:9px;height:9px;display:inline-block}}.rl b{{margin-left:auto;padding-left:10px;font-weight:500}}
blockquote.q{{margin:.08in 0;padding:.04in 0 .04in .16in;border-left:2px solid {LILAS};font-size:11pt;font-style:italic;color:{TINTA}}}blockquote.q cite{{display:block;font-style:normal;font-size:9.5pt;color:{CINZA};margin-top:.03in}}
.ps{{display:flex;gap:.14in;border-top:1px solid {FIO};padding-top:.1in}}.ps .av{{width:.72in;height:.72in;border-radius:50%;background-size:cover;background-position:center 20%;flex:none;background-color:{NEVOA}}}.ps .av.ini{{display:flex;align-items:center;justify-content:center;color:{AZUL2};font-size:14pt}}.ps b{{display:block;font-weight:500;font-size:14pt}}.ps span{{font-size:11pt;color:{CINZA}}}.ps p{{margin:.04in 0 0;font-size:11pt;line-height:1.35}}
.nar p{{margin:0 0 .07in;font-size:11.5pt;line-height:1.45;text-align:justify;hyphens:auto}}ul.arr.sm li{{font-size:10.5pt}}.tec .gd>div>blockquote.q{{font-size:10.5pt}}
.qd{{display:grid;grid-template-columns:repeat(3,1fr);gap:.22in .35in;margin-top:.05in}}.qdc{{align-items:flex-start;border-top:2px solid {LILAS}}}.qdc b{{font-size:13pt!important}}.qdc p{{font-size:10.5pt!important;line-height:1.3!important}}.qdc p b{{display:inline!important;font-size:inherit!important;font-weight:600!important}}.selo{{display:inline-block;font-size:9pt;letter-spacing:.12em;text-transform:uppercase;background:{LILAS};color:{AZUL};padding:2px 8px;font-weight:600}}
.fim{{background:{AZUL};color:#fff}}.ff{{position:absolute;inset:0 0 .85in 0;background-size:cover}}.fv{{position:absolute;inset:0 0 .85in 0;background:linear-gradient(90deg,{AZUL} 25%,rgba(0,59,76,.55) 60%,rgba(0,59,76,.25))}}
.fc{{position:absolute;left:.8in;top:.75in;width:6.4in}}.ftop{{display:flex;align-items:center;gap:12px;margin-bottom:1.1in}}.fim .fh{{font-size:92pt!important;font-weight:500;letter-spacing:-.03em;line-height:1;color:#fff!important;margin:0!important}}.fr{{display:block;width:.5in;height:2px;background:{LILAS};margin:.35in 0 .2in}}.fc p{{font-size:11pt;line-height:1.6;color:rgba(255,255,255,.85);font-weight:300}}
.fbar{{position:absolute;left:0;right:0;bottom:0;height:.85in;background:#fff;color:{TINTA};display:flex;align-items:center;gap:.3in;padding:0 .8in;font-size:10.3pt}}.fbar .hn{{height:.26in}}.fsp{{flex:1}}
.wp{{display:grid;grid-template-columns:3.3in 1fr;gap:.4in;border-top:1px solid {TINTA};padding-top:.12in}}.wl{{font-size:15pt;color:{AZUL2};font-weight:400}}.wi p{{margin:0 0 .08in;font-size:11.5pt;line-height:1.55}}
.wr{{display:grid;grid-template-columns:.4in 2.5in .4in 1fr;gap:0;border-top:1px solid {FIO};padding:.09in 0 .08in;margin-left:0}}.wr:first-of-type{{border-top:none}}.wn{{font-size:9.2pt;color:{AZUL2};font-weight:600;padding-top:.05in}}.wt{{font-size:13pt;font-weight:400;line-height:1.2;color:{TINTA}}}.wa{{font-size:13pt;color:{TINTA}}}.wx{{font-size:10.1pt;line-height:1.5;padding-left:.4in}}.wx p{{margin:0 0 .06in}}
.wf{{border-radius:8px;background-size:cover;margin-top:.14in;flex:1 1 0;min-height:0}}.tec{{display:flex;flex-direction:column}}.tec .tb{{flex:1 1 auto;display:flex;flex-direction:column;min-height:0;padding-bottom:.3in}}.tec .tb>*{{flex:none}}.tec .tb>.wf{{flex:1 1 0}}
.ags{{display:grid;grid-template-columns:repeat(3,1fr);gap:.12in}}.ag{{border:1px solid {FIO};border-top:3px solid {AZUL};padding:.08in .1in}}.agv{{border-top-color:{LILAS};background:{NEVOA}}}.agd{{font-size:15pt;font-weight:300;color:{AZUL};line-height:1.1}}.agn{{font-size:9pt;font-weight:500;margin-top:2px}}.agf{{font-size:8.5pt;color:{AZUL2};margin-top:3px}}.agt{{font-size:8.3pt;color:{CINZA}}}.agv .agt{{color:{TINTA};font-weight:500}}.wm-pv{{position:absolute;left:.6in;bottom:.1in;font-size:8pt;letter-spacing:.18em;color:{AZUL2};font-weight:600}}.nbx{{border-left:3px solid {LILAS};background:{NEVOA};padding:.08in .14in;margin-top:.1in}}.nbh{{font-size:8.5pt;letter-spacing:.12em;text-transform:uppercase;color:{AZUL2};margin-bottom:.04in}}.nbx ul{{margin:0;padding-left:1em;font-size:9.4pt;line-height:1.45}}.spl{{display:inline-block;font-size:8pt;font-weight:600;padding:1px 6px;margin-left:4px;letter-spacing:.04em;white-space:nowrap}}.spl-unanime{{background:{AZUL};color:#fff}}.spl-maioria{{background:{LILAS};color:{AZUL}}}.spl-neutro{{background:{FIO};color:{TINTA}}}.l3{{display:grid;grid-template-columns:repeat(3,1fr);gap:.3in}}.l3h{{display:flex;gap:.12in;align-items:baseline;margin-bottom:.08in}}.l3h span{{font-size:16pt;color:{AZUL2};font-weight:300}}.l3h u{{text-underline-offset:3px;font-size:11pt}}
.qm{{font-size:9.2pt}}.qmh{{display:grid;grid-template-columns:1.1in 3.6in 1fr;gap:.2in;color:{CINZA};font-size:8pt;letter-spacing:.08em;text-transform:uppercase;border-bottom:1px solid {TINTA};padding-bottom:4px}}.qax{{position:relative;height:1em}}.qax span{{position:absolute;transform:translateX(-50%);letter-spacing:0}}
.qr{{display:grid;grid-template-columns:1.1in 3.6in 1fr;gap:.2in;border-bottom:1px solid {FIO};padding:.09in 0;align-items:center}}.qc{{font-size:11pt;color:{AZUL};font-weight:500}}.qa{{display:flex;gap:.12in;align-items:center}}.qa .av{{width:.56in;height:.56in;border-radius:50%;background-size:cover;background-position:center 20%;flex:none;background-color:{NEVOA}}}.qa .av.ini{{display:flex;align-items:center;justify-content:center;color:{AZUL2}}}.qa b{{display:block;font-weight:500;font-size:10.3pt}}.qa span{{display:block;color:{CINZA};font-size:8.5pt;line-height:1.35}}.qvago{{color:{CINZA};letter-spacing:.1em}}
.qtl{{position:relative;height:.24in}}.qv{{position:absolute;inset:0;background:repeating-linear-gradient(45deg,{NEVOA} 0 4px,#fff 4px 8px);border:1px solid {FIO}}}.qtl i{{position:absolute;top:0;bottom:0;display:block;border-right:2px solid #fff;overflow:hidden}}.qt{{background:{AZUL}}}.qs{{background:{LILAS}}}.qx{{background:#8C969C}}.qex{{margin-top:.12in;border-top:1px solid {FIO};padding-top:.08in}}.qexh{{font-size:8pt;letter-spacing:.08em;text-transform:uppercase;color:{CINZA};margin-bottom:.06in}}.qexg{{display:grid;grid-template-columns:repeat(5,1fr);gap:.1in}}.qe{{display:flex;gap:.08in;align-items:center}}.qe .av{{width:.42in;height:.42in;border-radius:50%;background-size:cover;background-position:center 20%;flex:none;background-color:{NEVOA}}}.qe .av.ini{{display:flex;align-items:center;justify-content:center;font-size:9.2pt;color:{CINZA}}}.qe b{{display:block;font-size:8.7pt;font-weight:500}}.qe span{{font-size:8pt;color:{CINZA}}}.mins{{font-size:9pt;margin-top:.04in!important}}.mins a{{white-space:nowrap}}.nw{{white-space:nowrap;color:{CINZA}}}.qtl i.qn{{background:#fff;border:none}}.qn em{{color:{CINZA}!important}}.qtl em{{font-style:normal;color:#fff;font-size:8pt;padding-left:4px;line-height:.24in;white-space:nowrap}}.qs em{{color:{AZUL}}}
.qh{{font-size:8pt;color:{CINZA};margin-top:3px;line-height:1.35}}.qlt{{font-size:8pt;color:{AZUL2};margin-top:2px}}.qleg{{margin-top:.08in;font-size:8pt;color:{CINZA};display:flex;gap:.08in;align-items:center}}.qleg i{{width:14px;height:8px;display:inline-block;margin-left:.1in}}.qv0{{background:repeating-linear-gradient(45deg,{NEVOA} 0 3px,#fff 3px 6px);border:1px solid {FIO}}}"""


CSS_RETRATO = f"""@page{{size:8.27in 11.69in;margin:0}}.pg{{width:8.27in;height:11.69in}}
.capa .ctop{{left:.6in;top:.55in}}.capa .cbody{{left:.6in;top:1.5in;width:6.6in}}.capa h1{{font-size:44pt;font-weight:300;line-height:1.02}}.capa .cs{{font-size:14pt;margin-top:.16in;max-width:5.6in}}.capa .cl{{font-size:10pt;margin-top:.2in}}
.capa .cf{{inset:auto 0 2.9in 0;height:4.45in}}.capa .cbar{{height:2.9in;grid-template-columns:1fr 1fr;gap:.24in .5in;padding:.32in .6in .55in;align-content:start}}.capa .cn b{{font-size:24pt}}.capa .cn span{{font-size:9.6pt;line-height:1.3}}
.tec{{padding:.5in .6in .45in}}.th{{font-size:24pt;font-weight:300;line-height:1.12;margin:.22in 0 .2in;border-bottom:none;padding-bottom:0;max-width:6.4in}}.trod{{left:.6in;right:.6in;bottom:.3in;font-size:8.6pt;line-height:1.4}}.tec .tb{{padding-bottom:.75in;font-size:10.6pt;line-height:1.5}}
.lat{{display:grid;grid-template-columns:1.75in 1fr;gap:.32in;border-top:1px solid {TINTA};padding:.16in 0 .26in}}.lat .lr{{font-size:13.5pt;font-weight:400;color:{TINTA};line-height:1.2}}.lat .lsub{{font-size:9pt;color:{CINZA};margin-top:.05in;line-height:1.35}}.lat .ilu{{width:1.75in;margin-top:.14in;display:block}}.lgag{{height:.24in;max-width:.9in;object-fit:contain;display:block;margin-bottom:.07in}}.lgt{{height:.16in;width:.5in;object-fit:contain;object-position:left center;vertical-align:-.04in;margin-right:.06in}}
.lat .lc p{{margin:0 0 .1in;font-size:10.8pt;line-height:1.5}}.lat .lc ul{{margin:0 0 .08in;padding-left:.18in}}.lat .lc li{{font-size:10.8pt;line-height:1.45;margin-bottom:.06in}}.lat .lc h3{{display:none}}
.lk{{margin-top:.14in;border-top:2px solid {LILAS};padding-top:.06in}}.lk b{{display:block;font-size:26pt;font-weight:300;color:{AZUL};line-height:1}}.lk span{{display:block;font-size:8.8pt;color:{CINZA};line-height:1.3;margin-top:.04in}}
.nums{{grid-template-columns:repeat(4,1fr);gap:.2in}}.nums b{{font-size:24pt}}.nums span{{font-size:9pt;line-height:1.3;display:block}}table.tt{{font-size:9.8pt}}.tt th{{font-size:8pt;padding:5px 6px}}.tt td{{padding:6px 6px;line-height:1.32}}.cx{{background:{NEVOA};border-left:3px solid {LILAS};padding:.1in .14in;font-size:10pt;line-height:1.45;margin:.04in 0 .12in}}
blockquote.q{{font-size:10.4pt;margin:.03in 0 .1in}}.sum .sf{{height:4.2in}}.sum .sg{{top:4.7in;grid-template-columns:1fr 1fr;gap:.5in .5in}}.sum .sn{{font-size:34pt}}.sum .sb b{{font-size:15pt}}.sum .sb span{{font-size:11.5pt}}.tec .tb .grade{{grid-template-columns:1fr!important}}.tec .duas{{display:block}}.tec .duas>div{{border-top:1px solid {TINTA};padding:.12in 0 .1in;margin-top:.1in}}.tec .duas h3{{font-size:13pt;font-weight:400;margin:0 0 .08in}}.gr .lat .lc p,.gr .lat .lc li{{font-size:12.4pt;line-height:1.55}}.gr table.tt{{font-size:10.8pt}}.gr .tt td{{padding:8px 7px}}.gr .lat{{padding:.22in 0 .36in}}.gr .lat .lr{{font-size:15pt}}.gr blockquote.q{{font-size:12pt}}"""
LIMITE_VAZIO = 1.4  # polegadas livres no pé de uma página técnica (skill pagina-cheia)


def densidade(html_path, estrito=False):
    """mede o espaço vazio no pé de cada página técnica (.pg que não é capa, sumário, divisor ou fim) e avisa acima do limite."""
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:720}});"
          f"await p.goto('file://{os.path.abspath(html_path)}');"
          "const r=await p.evaluate(()=>[...document.querySelectorAll('.pg')].map((g,k)=>{if(/capa|sum|div|fim/.test(g.className.replace('pg','')))return null;"
          "const t=g.getBoundingClientRect();let m=t.top;g.querySelectorAll('*').forEach(e=>{if(e.closest('.trod,.pag,.rod,.wm'))return;const q=e.getBoundingClientRect();if(q.height>0&&q.width>0)m=Math.max(m,q.bottom)});"
          "const tb=g.querySelector('.tb'),tr=g.querySelector('.trod');let ov=-9;if(tb&&tr){let mb=0;tb.querySelectorAll('*').forEach(e=>{const q=e.getBoundingClientRect();if(q.height>0&&q.width>0)mb=Math.max(mb,q.bottom)});ov=(mb-tr.getBoundingClientRect().top)/96}"
          "return [k+1,(t.bottom-m)/96,ov]}).filter(Boolean));console.log(JSON.stringify(r));await b.close();})();")
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True, cwd="/tmp")
    try: res = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: return []
    ruins = [(k, v) for k, v, _o in res if v > LIMITE_VAZIO]
    for k, v, o in res:
        if v < 0.05: print(f"AVISO estouro: página {k} com conteúdo passando do pé ({v:.2f} pol); reduza ou divida.")
        if o > 0.02: print(f"AVISO estouro: página {k} com o corpo sobre a nota de rodapé ({o:.2f} pol); reduza ou divida.")
    for k, v in ruins: print(f"AVISO densidade: página {k} com {v:.1f} pol vazias no pé (limite {LIMITE_VAZIO}); preencha com falas, votos ou precedentes (skill pagina-cheia).")
    if estrito and ruins: raise SystemExit("densidade abaixo do padrão")
    return ruins


def acentos(h):
    """corrige palavras sem acento no TEXTO do HTML (fora de tags, URLs e falas literais «»), ex.: rótulos vindos de slugs (servicos_terminais)."""
    import revisar_portugues as rp
    def fix_txt(t):
        partes = re.split(r"(«[^»]*»)", t)
        for i in range(0, len(partes), 2):
            partes[i] = re.sub(r"\b[a-zA-Z]+\b", lambda m: (lambda v: (v.capitalize() if m.group(0)[0].isupper() else v) if v else m.group(0))(rp.PARES.get(m.group(0).lower())), partes[i])
        return "".join(partes)
    out = re.split(r"(<[^>]+>)", h)
    dentro_estilo = False
    for i, x in enumerate(out):
        if x.startswith("<"):
            dentro_estilo = x.lower().startswith(("<style", "<script")) or (dentro_estilo and not x.lower().startswith(("</style", "</script")))
            continue
        if not dentro_estilo: out[i] = fix_txt(x)
    return "".join(out)


def sem_travessao(h):
    """troca o travessão de texto corrido por vírgula (skill pagina-cheia); mantém «—» sozinho (célula vazia)."""
    return acentos(re.sub(r"(?<=\S) — (?=\S)", ", ", h).replace("→ —", "→ a definir"))


def documento(paginas, titulo, saida):
    H = f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>{E(titulo)}</title><style>{CSS}{CSS_RETRATO if PAG["retrato"] else ""}</style></head><body>{"".join(paginas)}</body></html>'
    H = leve_html(sem_travessao(H))
    for _a, _b in SUBST.items(): H = H.replace(_a, _b)   # ajustes finais por documento (definidos pelo gerador)
    open(saida + ".html", "w").write(H)
    js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{os.path.abspath(saida)}.html',{{waitUntil:'networkidle'}});await p.pdf({{path:'{os.path.abspath(saida)}.pdf',width:'{PAG['w']}in',height:'{PAG['h']}in',printBackground:true}});await b.close();}})();"
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True, cwd="/tmp")
    if r.returncode: raise SystemExit(r.stderr[-400:])
    leve_pdf(saida + ".pdf")
    densidade(saida + ".html")
    return saida + ".pdf"
