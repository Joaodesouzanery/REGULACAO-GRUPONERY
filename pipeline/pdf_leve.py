"""Deixa os PDFs leves para folhear: sem transparência/blur (camadas que o leitor recompõe a cada página),
fontes locais (Inter instalada), véus embutidos nas próprias fotos (preparar_fotos.py) e PDF linearizado/comprimido.
Uso nos geradores: H = leve_html(H) antes de gravar o HTML; leve_pdf(caminho) depois de gerar o PDF."""
import re

TEMAS = {"recursos recursais": "Recursos", "outorgas geracao": "Outorgas de geração", "regulacao normativa": "Regulação normativa",
         "distribuicao qualidade": "Distribuição e qualidade", "tarifas revisao tarifaria": "Tarifas e revisão tarifária",
         "fiscalizacao sancoes": "Fiscalização e sanções", "cde encargos": "CDE e encargos", "transmissao": "Transmissão",
         "comercializacao": "Comercialização", "geracao distribuida": "Geração distribuída", "regulacao": "Regulação"}

def _texto(t):
    """Conserta vícios de gerador no texto visível (não em tags): ordinal colado em ano/sigla, plural automático,
    parênteses vazios, markdown cru, rótulos de tema sem acento."""
    t = re.sub(r"(\d{4})ª", r"\1", t)                                   # «de 2023ª» → «de 2023»
    t = re.sub(r"(\))ª( reunião)?", r"\1", t)                            # «(Parte 2)ª reunião»
    t = re.sub(r"\b(Ordin[aá]ria|Extraordin[aá]ria|RPO|RPE|pr[oó]xima)ª", r"\1", t)
    t = re.sub(r"(?<![\w])ª ", "", t)
    t = t.replace("reunião(ões)", "reunião").replace("gravada(s)", "gravada").replace("registro(s)", "registros")
    t = re.sub(r"\b1 (dia|relatoria|tema|reuni[aã]o|próxima reuni[aã]o|item)s\b", lambda m: "1 " + m.group(1), t)
    t = re.sub(r"\b1 reuniões\b", "1 reunião", t); t = re.sub(r"\b1 próximas reuniões\b", "1 próxima reunião", t)
    t = re.sub(r"\b1 temas monitorados\b", "1 tema monitorado", t)
    t = re.sub(r"\b0 reuni[aã]o gravada\b", "nenhuma reunião gravada", t); t = re.sub(r"\b0 (item|tema|reunião)\b", lambda m: "0 " + {"item": "itens", "tema": "temas", "reunião": "reuniões"}[m.group(1)], t)
    t = re.sub(r"\s*\(\s*\)", "", t)
    t = re.sub(r"⚠️?", "Atenção:", t)
    for k, v in TEMAS.items():
        t = re.sub(r"\b" + k + r"\b", v, t, flags=re.I) if k.count(" ") else t
    t = re.sub(r"\b[Tt]ransmissao\b", lambda m: m.group(0)[0] + "ransmissão", t)
    t = re.sub(r"\b[Cc]omercializacao\b", lambda m: m.group(0)[0] + "omercialização", t)
    return t

_EX = None
EX_ANOS = {}  # opt-in do gerador: {nome: "AAAA–AAAA"}; preenchido, o rótulo vira «ex-diretor, AAAA–AAAA» (dossie_entidade.py; cada página é lida sozinha)
def _ex_diretores():
    """{nome curto: 'ex-diretor(a)'} para quem tem todos os mandatos encerrados (data/**/mandatos.json)."""
    global _EX
    if _EX is not None: return _EX
    import glob, json, os, datetime
    raiz = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
    hoje = datetime.date.today().isoformat(); fim, fem = {}, {}
    for f in glob.glob(f"{raiz}/mandatos.json") + glob.glob(f"{raiz}/*/mandatos.json"):
        try: M = json.load(open(f))
        except Exception: continue
        for x in (M if isinstance(M, list) else M.get("mandatos", [])):
            n = x.get("diretor") or ""
            if not n or " " not in n: continue
            f_ = str(x.get("saida") or x.get("fim") or x.get("fim_legal") or "9999")
            fim[n] = max(fim.get(n, ""), f_ if len(f_) >= 7 else "9999")
            fem[n] = fem.get(n) or str(x.get("cargo", "")).startswith("Diretora")
    _EX = {n: "ex-diretora" if fem[n] else "ex-diretor" for n, f_ in fim.items() if f_ < hoje}
    return _EX

def marca_ex(t):
    """Todo ex-diretor citado no texto visível leva «(ex-diretor)» (regra do pacote: não confundir com quem está no cargo);
    com EX_ANOS preenchido pelo gerador, «(ex-diretor, AAAA–AAAA)». Nomes já marcados não são marcados de novo."""
    for n, r in _ex_diretores().items():
        if n in t:
            rot = f"{r}, {EX_ANOS[n]}" if n in EX_ANOS else r
            t = re.sub(re.escape(n) + r"(?![\w ]*\(ex-)(?!\s*\(ex-)", n + f" ({rot})", t)
    return t

_SUB = None
def _substitutos():
    """{regex do nome: 'substituta'} para quem está hoje como diretor(a) substituto(a) (situacao «substitut*» e mandato vigente)."""
    global _SUB
    if _SUB is not None: return _SUB
    import glob, json, os, datetime
    raiz = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
    hoje = datetime.date.today().isoformat(); _SUB = {}
    for f in glob.glob(f"{raiz}/mandatos.json") + glob.glob(f"{raiz}/*/mandatos.json"):
        try: M = json.load(open(f))
        except Exception: continue
        for x in (M if isinstance(M, list) else M.get("mandatos", [])):
            n = x.get("diretor") or ""
            if " " not in n or not str(x.get("situacao", "")).startswith("substitut"): continue
            if str(x.get("saida") or x.get("fim") or x.get("fim_legal") or "9999") < hoje: continue
            resto = (x.get("nome_completo") or "")[len(n):] if (x.get("nome_completo") or "").startswith(n) else ""
            rot = "substituta" if str(x.get("cargo", "")).startswith("Diretora") or n.split()[0].endswith("a") else "substituto"
            _SUB[re.escape(n) + (f"(?:{re.escape(resto)}|(?!{re.escape(resto)}))" if resto else "")] = rot
    return _SUB

def marca_sub(t):
    """Diretor(a) substituto(a) em exercício leva «(substituta)» ao lado do nome em todo texto visível."""
    for rx, rot in _substitutos().items():
        t = re.sub(r"\b(" + rx + r")\b(?!\s*\(substitut)(?![^(]{0,3}\(substitut)", r"\1 (" + rot + ")", t)
    return t

_NOME = r"[A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]+(?: (?:d[aeo]s? )?[A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]+){1,3}"
def privacidade(t):
    """LGPD + regra de não atribuir motivo: tira nome de advogado/representante privado e troca sentimento por fato."""
    t = re.sub(r"(sustenta[çc][ãa]o oral|sustentou oralmente)( d[oae]s?| de)? (?:(?:Dr|Dra)\.? |doutora? )?" + _NOME, r"\1 do representante da parte", t)
    t = re.sub(r"\b(?:Dr|Dra)\. " + _NOME, "[advogado da parte]", t)
    t = re.sub(r"\b(?:Dr|Dra)\. [A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]+", "[advogado da parte]", t)  # «o Dr. Marcos falou» (só o prenome)
    t = re.sub(r"[Ii]ncomodad[oa] em (pagar|aceitar|aprovar)", r"levantou dúvida jurídica sobre \1", t)
    t = re.sub(r"\b([Ii])ncomodad[oa] com", lambda m: ("R" if m.group(1) == "I" else "r") + "egistrou preocupação com", t)
    return t

def limpa_texto(h):
    partes = re.split(r"(<script.*?</script>|<style.*?</style>|<title>.*?</title>|<[^>]+>)", h, flags=re.S)
    out = [p if (p.startswith("<") or not p) else privacidade(marca_sub(marca_ex(_texto(p)))) for p in partes]
    h = "".join(out)
    return re.sub(r"\*\*([^*<]{1,200})\*\*", r"<b>\1</b>", h)

def leve_html(h):
    h = limpa_texto(h)
    h = re.sub(r'<link[^>]+fonts\.(googleapis|gstatic)\.com[^>]*>', '', h)
    h = h.replace("'Rubik'", "'Inter Display'").replace("Rubik,", "'Inter Display',").replace("font-family:Rubik", "font-family:'Inter Display'")
    h = re.sub(r'backdrop-filter:[^;}"]+;?', '', h)
    h = re.sub(r'box-shadow:[^;}"]+;?', '', h)
    # véus com gradiente transparente → já embutidos nas fotos
    h += "<style>.veu,.q-veu,.sc-veu,.resp-veu{display:none!important}.cartao{background:#161513!important;border-color:#3A3833!important}" \
         ".onda{background:#4A4740!important;height:3px!important}</style>"
    return h

def leve_pdf(path):
    try:
        import pikepdf
    except ImportError:
        return path
    with pikepdf.open(path, allow_overwriting_input=True) as pdf:
        pdf.remove_unreferenced_resources()
        pdf.save(path, linearize=True, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate,
                 recompress_flate=True)
    return path
