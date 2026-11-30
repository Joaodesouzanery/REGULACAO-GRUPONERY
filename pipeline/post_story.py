"""Stories/posts 1080×1920 (Instagram/LinkedIn) do Grupo Nery no formato «palavra gigante com foto dentro das letras».
Só número agregado e público; sem cliente, sem método de coleta. Marca: só Grupo Nery (perguntar antes se entra IRIS/Circle).
Uso: python3 pipeline/post_story.py <serie>   séries: agencias | sinais | verbos | setores | radar | todas
Saída: documentos/marketing/stories/<serie>/NN_<palavra>.jpg (HTML temporário apagado)."""
import sys, os, base64, io, json
from PIL import Image, ImageEnhance
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = f"{R}/docs/marca/fontes"; K = f"{R}/docs/marca/setores/kit"
AZUL, AZUL2, LILAS, TINTA, AMAR = "#003B4C", "#0F5468", "#BCCFFF", "#0B1A20", "#F2C94C"
NUM = {"reunioes": "1.330", "itens": "15.402", "votos": "53.545", "retiradas": "517", "agencias": "12"}  # base em 30/11/2026 (ANTT, ANM, ANTAQ, ANEEL)
FAIXA = "ANTT | ANTAQ | ANEEL | ANM | ANP | ANA | ANAC"


def b64(p): return base64.b64encode(open(p, "rb").read()).decode()


def foto(setor, w, h, foco=0.5, brilho=1.0):
    """recorta e «assa» a foto em JPEG (nada de transparência CSS)"""
    im = Image.open(f"{K}/{setor}_capa.jpg").convert("RGB"); W, H = im.size; r = w / h
    if W / H > r: nw = int(H * r); x = int((W - nw) * foco); im = im.crop((x, 0, x + nw, H))
    else: nh = int(W / r); y = int((H - nh) * foco); im = im.crop((0, y, W, y + nh))
    im = ImageEnhance.Brightness(im.resize((w, h), Image.LANCZOS)).enhance(brilho)
    b = io.BytesIO(); im.save(b, "JPEG", quality=86); return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


ICON = {  # traços simples, mesma espessura
    "olho": '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "relogio": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "grafico": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "pessoas": '<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3 3-5 6-5s6 2 6 5"/><circle cx="17" cy="9" r="2.5"/><path d="M15.5 14.5c3 0 5.5 1.6 5.5 4.5"/>',
    "pauta": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/>',
    "alerta": '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.5"/>',
}
ic = lambda k: f'<svg viewBox="0 0 24 24" fill="none" stroke="{AZUL}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICON[k]}</svg>'


def slide(palavra, setor, canto, titulo1, titulo2, faixa, itens, cta1, cta2, rodape_num, rodape_txt, foco=0.5, tam=None):
    n = len(palavra); tam = tam or min(430, int(1890 / n))  # Anton ≈ 0,5 em por letra: cabe em ~950 px
    fundo = foto(setor, 1080, 1180, foco, 0.92); letras = foto(setor, 1080, 560, foco, 1.12)
    its = "".join(f'<div class="it"><i>{ic(k)}</i><span>{t}</span></div>' for k, t in itens)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Anton;src:url(data:font/woff2;base64,{b64(F + '/anton-latin-400-normal.woff2')})}}
@font-face{{font-family:Osw;font-weight:700;src:url(data:font/woff2;base64,{b64(F + '/oswald-latin-700-normal.woff2')})}}
*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1080px;height:1920px;overflow:hidden;font-family:Inter,sans-serif;background:#fff;color:{TINTA}}}
.bg{{position:absolute;left:0;right:0;bottom:0;height:1180px;background:url({fundo}) center/cover}}.bg:after{{content:'';position:absolute;inset:0;background:linear-gradient(rgba(0,20,28,0) 70%,rgba(0,20,28,.55))}}
.fade{{position:absolute;left:0;right:0;top:735px;height:520px;background:linear-gradient(#fff 0%,#fff 18%,rgba(255,255,255,.75) 45%,rgba(255,255,255,0))}}
.top{{position:absolute;top:70px;left:70px;right:70px;display:flex;justify-content:space-between;align-items:center}}
.selo{{display:flex;align-items:center;gap:16px;font-size:23px;line-height:1.2}}.selo b{{display:block;font-size:27px;color:{AZUL}}}
.selo .m{{width:64px;height:64px;border-radius:50%;border:3px solid {AZUL};display:flex;align-items:center;justify-content:center;font:700 22px Osw;color:{AZUL}}}
.logo img{{height:96px}}
h1{{position:absolute;top:240px;width:100%;text-align:center;font-weight:400;font-size:52px;color:{AZUL}}}
h2{{position:absolute;top:305px;width:100%;text-align:center;font-weight:800;font-size:78px;letter-spacing:-1px;color:{TINTA}}}h2 em{{font-style:normal;color:{AZUL2};background:linear-gradient(transparent 82%,{LILAS} 82%)}}
.pill{{position:absolute;top:420px;left:50%;transform:translateX(-50%);background:{AZUL};color:#fff;font-weight:600;font-size:32px;padding:8px 26px;white-space:nowrap}}
.its{{position:absolute;top:500px;left:60px;right:60px;display:flex;justify-content:space-between}}
.it{{flex:1;display:flex;align-items:center;gap:12px;padding:0 18px;font-size:19px;line-height:1.25;color:#33434A}}.it+.it{{border-left:2px dotted #C9B37A}}
.it i{{flex:none;width:52px;height:52px;border:2px solid {AZUL};border-radius:50%;padding:10px}}
.pal{{position:absolute;top:610px;width:100%;text-align:center;font-family:Anton;font-size:{tam}px;line-height:1;letter-spacing:2px;
 background:url({letras}) center/cover;-webkit-background-clip:text;background-clip:text;color:transparent;
 -webkit-text-stroke:1px rgba(0,59,76,.25);filter:drop-shadow(0 6px 10px rgba(0,30,40,.18))}}
.canto{{position:absolute;top:572px;right:70px;font-style:italic;font-size:24px;color:#41525A}}
.cta{{position:absolute;top:1530px;left:100px;background:{AMAR};padding:12px 26px;white-space:nowrap}}.cta small{{font-style:italic;font-size:24px;color:#4A3B00}}.cta small b{{font-style:normal}}.cta div{{font:italic 800 38px Inter;color:{AZUL}}}
.fx{{position:absolute;top:1650px;left:100px;right:100px;background:{AZUL};color:#fff;text-align:center;padding:16px 10px 18px;box-shadow:0 10px 30px rgba(0,0,0,.25)}}
.ass{{position:absolute;bottom:40px;width:100%;text-align:center;color:#fff;font-size:24px;letter-spacing:3px;text-transform:uppercase;opacity:.9}}.fx b{{display:block;font-size:42px;font-weight:700}}.fx span{{font-size:23px;opacity:.95;word-spacing:2px}}
</style></head><body>
<div class="bg"></div><div class="fade"></div>
<div class="top"><div class="selo"><div class="m">{NUM['agencias']}</div><div><b>Agências reguladoras</b>Monitoradas · Grupo Nery</div></div>
<div class="logo"><img src="data:image/png;base64,{b64(R + '/docs/marca/grupo_nery/logo_azul.png')}"></div></div>
<h1>{titulo1}</h1><h2>{titulo2}</h2><div class="pill">{faixa}</div><div class="its">{its}</div>
<div class="pal">{palavra}</div><div class="canto">{canto}</div>
<div class="cta"><small>{cta1}</small><div>{cta2}</div></div>
<div class="fx"><b>{rodape_num}</b><span>{rodape_txt}</span></div><div class="ass">gruponery · inteligência regulatória</div>
</body></html>"""


ITENS = [("olho", "Toda reunião<br>de diretoria lida"), ("pessoas", "Voto de cada<br>diretor, com a fala"), ("relogio", "Prazo esperado<br>do seu processo")]
TOP = ("Uma decisão pode mudar", "sua <em>estratégia</em>.")
BASE = lambda: dict(titulo1=TOP[0], titulo2=TOP[1], faixa="Inteligência Regulatória Grupo Nery", itens=ITENS,
                    cta1="<b>Pauta da próxima reunião</b> já mapeada", cta2="Fale com a gente",
                    rodape_num=f"{NUM['reunioes']} reuniões | {NUM['votos']} votos", rodape_txt=FAIXA)
SERIES = {
    "agencias": [("ANTAQ", "portos", "Portos"), ("ANTT", "rodovias", "Rodovias e ferrovias"), ("ANEEL", "energia", "Energia elétrica"), ("ANM", "mineracao", "Mineração"), ("ANP", "petroleo_gas", "Petróleo e gás")],
    "setores": [("PORTOS", "portos", "ANTAQ"), ("ENERGIA", "energia", "ANEEL"), ("RODOVIAS", "rodovias", "ANTT"), ("MINERAÇÃO", "mineracao", "ANM")],
    "verbos": [("MONITORAR", "portos", "Camada 1"), ("ANALISAR", "energia", "Camada 2"), ("ANTECIPAR", "rodovias", "Camada 3")],
    "sinais": [("RETIRADA", "portos", "Sinal 1"), ("SUCESSÃO", "energia", "Sinal 2"), ("PRAZO", "rodovias", "Sinal 3"), ("CONSULTA", "mineracao", "Sinal 4")],
}
RADAR = [  # série de 5 slides do Radar de Previsibilidade
    dict(palavra="RADAR", setor="portos", canto="Novo serviço", titulo1="Saiba antes o que a", titulo2="agência vai <em>decidir</em>.", faixa="Radar de Previsibilidade Regulatória",
         itens=[("pauta", "Retirada de pauta<br>e o motivo"), ("pessoas", "Sucessão de<br>diretoria"), ("relogio", "Prazo real ×<br>prazo esperado")],
         cta1="<b>4 sinais</b> por empresa, toda semana", cta2="Peça o seu", rodape_num="4 sinais | 1 radar semanal", rodape_txt=FAIXA),
    dict(palavra="RETIRADA", setor="portos", canto="Sinal 1", titulo1="Por que seu processo", titulo2="saiu da <em>pauta</em>?", faixa="Retirada de pauta, com o motivo dito na sessão",
         itens=[("pauta", "Motivo dito<br>na sessão"), ("pessoas", "Histórico do<br>relator"), ("alerta", "Aviso quando<br>volta à pauta")],
         cta1=f"<b>{NUM['retiradas']} retiradas</b> já mapeadas", cta2="Antecipe a próxima", rodape_num=f"{NUM['retiradas']} itens retirados de pauta", rodape_txt="com motivo e relator · " + FAIXA),
    dict(palavra="SUCESSÃO", setor="energia", canto="Sinal 2", titulo1="Quem vai decidir", titulo2="o seu <em>processo</em>?", faixa="Sucessão de diretoria",
         itens=[("relogio", "Mandatos<br>vencendo"), ("pessoas", "Vagas abertas<br>e substitutos"), ("pauta", "Sabatinas<br>marcadas")],
         cta1="<b>10 mandatos</b> terminam em até 6 meses", cta2="Saiba quem entra", rodape_num="12 agências | diretoria a diretoria", rodape_txt="mandatos conferidos no Diário Oficial"),
    dict(palavra="PRAZO", setor="rodovias", canto="Sinal 3", titulo1="Seu processo está", titulo2="<em>atrasado</em>?", faixa="Prazo real × prazo esperado",
         itens=[("grafico", "Comparado a ≥20<br>casos parecidos"), ("relogio", "Tempo médio<br>por tipo"), ("alerta", "Aviso quando<br>passa do normal")],
         cta1=f"<b>{NUM['itens']} decisões</b> na base histórica", cta2="Meça o seu prazo", rodape_num="prazo estimado com base real", rodape_txt=FAIXA),
    dict(palavra="CONSULTA", setor="mineracao", canto="Sinal 4", titulo1="A regra do seu setor", titulo2="vai <em>mudar</em>.", faixa="Consultas públicas abertas no seu setor",
         itens=[("pauta", "Consultas<br>abertas"), ("alerta", "Prazo para<br>contribuir"), ("pessoas", "Quem aprova<br>a norma")],
         cta1="<b>Prazo de contribuição</b> no seu radar", cta2="Não perca a janela", rodape_num="Radar de Previsibilidade", rodape_txt="Grupo Nery · inteligência regulatória"),
]


def render(serie):
    out = f"{R}/documentos/marketing/stories/{serie}"; os.makedirs(out, exist_ok=True)
    if serie == "radar": cfgs = RADAR
    else: cfgs = [dict(BASE(), palavra=p, setor=s, canto=c) for p, s, c in SERIES[serie]]
    nomes = []
    for k, cfg in enumerate(cfgs, 1):
        nome = f"{out}/{k:02d}_" + cfg['palavra'].lower().translate(str.maketrans('ãçõáéí', 'acoaei')); open(nome + ".html", "w").write(slide(**cfg)); nomes.append(nome)
    js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});" \
         "for(const n of JSON.parse(process.argv[1])){await p.goto('file://'+n+'.html');await p.waitForTimeout(400);await p.screenshot({path:n+'.jpg',type:'jpeg',quality:92});console.log(n+'.jpg')}await b.close()})()"
    import subprocess; subprocess.run(["node", "-e", js, json.dumps(nomes)], check=True)
    for n in nomes: os.remove(n + ".html")


if __name__ == "__main__":
    s = sys.argv[1] if len(sys.argv) > 1 else "radar"
    for x in (["agencias", "setores", "verbos", "sinais", "radar"] if s == "todas" else [s]): render(x)
