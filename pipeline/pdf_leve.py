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
    t = re.sub(r"\s*\(\s*\)", "", t)
    t = re.sub(r"⚠️?", "Atenção:", t)
    for k, v in TEMAS.items():
        t = re.sub(r"\b" + k + r"\b", v, t, flags=re.I) if k.count(" ") else t
    return t

def limpa_texto(h):
    partes = re.split(r"(<script.*?</script>|<style.*?</style>|<[^>]+>)", h, flags=re.S)
    out = [p if (p.startswith("<") or not p) else _texto(p) for p in partes]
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
