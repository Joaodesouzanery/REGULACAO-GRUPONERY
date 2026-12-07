"""Desfecho de um item para o interessado (empresa): favorável / desfavorável / parcial / neutro.
Usa o texto do voto do RELATOR + resultado + resumo, porque «aprovado por unanimidade» só diz que o voto do relator passou.
Regras (ordem): parcial («parcial provimento», «provimento parcial», «parcialmente»); desfavorável (nega/desprovido/indefere/
não conhece/mantém sanção/aplica multa, cassação, penalidade, advertência, caducidade); favorável (dá provimento/provido/defere/
acolhe/autoriza/homologa/arquiva/anula a sanção/converte em multa menor); senão neutro (normas, editais, atos internos)."""
import re
PARC = re.compile(r"parcial(mente)? provi|provimento parcial|parcialmente|em parte|reduz\w*( d?[ao])? (multa|penalidade|san[çc][ãa]o|valor)|multa reduzida", re.I)
PEND = re.compile(r"sem decis|pedido de vista|vista concedida|sobrestad|suspensa por pedido de vista|retirad[oa] de pauta|adiad[oa]|sem maioria|mantid[oa] em pauta|manter em pauta|prazo de vista prorrogado|posterga[cç][aã]o d[eo] (prazo|voto)", re.I)
DESF = re.compile(r"\bneg(a|ou|ado|ada|ar|ando)\b|n[ãa]o provid|n[ãa]o provimento|desprov|indefer|n[ãa]o conhec|mant[ée]m (a |o )?(multa|penal|cassa|san[çc]|decis|indeferimento)|aplica(r|ndo)? (a )?(multa|cassa|penal|advert|san[çc]|suspens)|cassa[çc][ãa]o|caducidade|declara(r)? a caducidade|n[ãa]o acolh|rejeit", re.I)
FAVO = re.compile(r"d[áa](r)? provimento|(?<!des)(?<!não )(?<!nao )\bprovid[ao]s?\b|(?<!in)deferi|acolh|autoriz|homolog|arquiv|anula(r|ção)? (a )?(multa|san|penal|decis)|cancela(r)? (a )?(multa|auto)|convert|extin[çg]", re.I)
def desfecho(*textos):
    t = re.sub(r"passivos? ambienta(l|is) n[ãa]o conhecid[oa]s?|n[ãa]o conhecid[oa]s? (na|à) data", "passivo ambiental", " ".join(x or "" for x in textos), flags=re.I)  # nome do instituto, não «não conhece»
    if PEND.search(textos[1] or "") and not re.search(r"aprovad|provid|negad|indefer", textos[1] or "", re.I): return "pendente"
    if PARC.search(t): return "parcial"
    d, f = bool(DESF.search(t)), bool(FAVO.search(t))
    if d and not f: return "desfavorável"
    if f and not d: return "favorável"
    if d and f:  # ex.: «nega provimento… mantém» vs «dá provimento»: decide pelo verbo do relator (primeiro texto)
        r = textos[0] or ""
        return "desfavorável" if DESF.search(r) and not FAVO.search(r) else "favorável" if FAVO.search(r) and not DESF.search(r) else "parcial"
    return "neutro"
def desfecho_item(c, item_id):
    rel = c.execute("select group_concat(voto, ' | ') from votos where item_id=? and eh_relator=1", (item_id,)).fetchone()[0]
    res, resumo = c.execute("select resultado, resumo from itens where id=?", (item_id,)).fetchone()
    if re.search(r"vencid[oa] (o |a )?relator|maioria.{0,40}vencid[oa] (o |a )?relator", res or "", re.I):  # relator perdeu: decide pelo resultado
        return desfecho(None, res, resumo)
    return desfecho(rel, res, resumo)


# Rótulos mostrados em documentos: descrevem a DECISÃO, sem juízo de ganho/perda. O valor interno (favorável etc.) segue só para contagem.
ROTULO = {"favorável": "Provido ou deferido", "desfavorável": "Negado ou indeferido", "parcial": "Provido em parte",
          "pendente": "Sem decisão ainda", "neutro": "Aprovado (norma ou ato)"}
def rotulo(v): return ROTULO.get(v, v)



# ---------------------------------------------------------------------------------------------------------------------
# Classificação pelo campo RESULTADO do item (03/12/2026): é o campo confiável. O resumo e o voto do relator trazem palavras
# soltas («caducidade», «rejeit», «homolog») que invertem o sentido; por isso os gráficos de desfecho dos dossiês usam só isto.
# Rótulos factuais (descrevem o que a diretoria fez, sem juízo de ganho ou perda).
CLASSES = [("unan", "Aprovado, sem voto divergente registrado"), ("maioria", "Aprovado por maioria"), ("rejeit", "Proposta rejeitada"),
           ("provido", "Pedido ou recurso provido (inclui em parte)"), ("negado", "Pedido ou recurso negado ou não conhecido"),
           ("prejud", "Prejudicado (perda do objeto)"), ("retirado", "Retirado de pauta"), ("adiado", "Adiado (inclui diligência)"),
           ("vista", "Vista concedida (sem decisão ainda)"), ("sem_delib", "Apresentado, sem deliberação"), ("outro", "Outro (ver cartão)")]
ROT_CLASSE = dict(CLASSES)
SEM_DECISAO = {"retirado", "adiado", "vista", "sem_delib"}  # não são decisão: o item volta à pauta ou nem foi votado
_DECISAO_PALAVRA = r"aprovad|provid|negad|indefer|deferid|un[aâ]nim|acolh|conhecid|nega provimento|negar provimento|\d votos? a \d"
_PARC = re.compile(r"parcial(mente)?\s+(provimento|provid|deferi|acolh)|(provimento|deferimento|acolhimento)\s+parcial|(provid|deferid|acolhid)[oa]s?\s+(em parte|parcialmente)|dar parcial|em parcial provimento|conhecid[oa] em parte", re.I)
_NEG = re.compile(r"neg(a|ado|ou|ar)\w* provimento|n[ãa]o provid|n[ãa]o provimento|n[ãa]o dar provimento|desprovid|desprovimento|improvid|n[ãa]o conhec|indefer|\bnegad[oa]s?\b|n[ãa]o acolh|mantid[ao]s? (a |o )?(multa|penalidade|decis|san[cç]|indeferimento)|conhecido e negado", re.I)
_POS = re.compile(r"(?<!n[ãa]o )(?<!des)(?<!im)\bprovid[oa]s?\b|\bd(ar|ou|á|ado)\s+provimento|(?<!negar )(?<!negado )(?<!nega )(?<!negou )provimento ao (recurso|pedido)|(?<!in)(?<!n[ãa]o )\bdefer(ido|ida|imento|ir)\b|(?<!n[ãa]o )\bacolh(ido|ida|er|e)\b", re.I)
_SUBITENS = re.compile(r"\bitens? [A-D]\b(?:,| e )", re.I)
_VOTOS = r"votos? a [1-9]\b|\b[2-9]\s?x\s?[1-9]\b|\([2-9] a [1-9]\)|por [2-9] a [1-9]\b|formalmente [2-9] a [1-9]"


def classe(resultado):
    """Chave de CLASSES a partir só do texto do campo resultado (ordem: prejudicado, retirado, adiado, vista, sem deliberação, recurso, aprovação)."""
    t = re.sub(r"\s+", " ", (resultado or "")).strip().lower()
    if not t: return "outro"
    if re.search(r"perda (do |de )?objeto|prejudicad", t): return "prejud"
    if re.match(r"(pendente:?\s*)?retirad", t): return "retirado"
    decide = bool(re.search(_DECISAO_PALAVRA, t))
    _vista0 = r"(pendente:?\s*)?(pedido de vista|pedidos de vista|novo pedido de vista|vistas? (concedid|solicitad|de |do |da )|prazo de vista|posterga|deferid[ao] a prorroga|prorroga|mais \w+ sess[oõ]es concedidas)"
    if re.match(r"(pendente:?\s*)?(adiad|mantid[oa] em pauta|sem maioria|sobrestad|convertid)", t): return "adiado"
    if re.match(_vista0, t): return "vista"
    if re.match(r"(pendente:?\s*)?suspens", t) or (re.match(r"julgamento suspens", t) and not re.search(r"vista", t)) or (not decide and re.search(r"adiad|sem maioria|mantid[oa] em pauta|manter em pauta|convertid[oa] em dilig|dilig[eê]ncia", t)): return "adiado"
    if not decide and re.search(r"(?<!voto-)(?<!voto )\bvistas?\b", t): return "vista"
    if re.search(r"retirad[oa] de pauta", t) and not decide: return "retirado"
    if re.match(r"(apresentad|expos|exposi|ci[eê]ncia|informes?\b|n[ãa]o conclu|sess[ãa]o suspensa|sem delibera|sem resultado|n[ãa]o deliberad|empat|permanece empatado|n[ãa]o transmitido|delibera[cç][ãa]o n[ãa]o identificada)", t) or re.search(r"\bsem (delibera[cç][ãa]o|vota[cç][ãa]o)\b", t) and not re.search(r"aprovad|provid|negad|indefer|deferid", t): return "sem_delib"
    if re.search(r"\bpropost\w+[^;]{0,60}rejeitad|rejeitad[oa]s? por \d votos? a \d", t): return "rejeit"  # a proposta (em geral do relator) perdeu por N a M
    t_neg = t
    if re.match(r"(aprovad|homologad|autorizad|ratificad|retificad)", t):  # a ata aprova o item; «pedido de X não acolhido» (parênteses ou cláusula à parte) é ressalva, não o desfecho
        t_neg = re.sub(r"\([^)]*n[ãa]o acolh[^)]*\)|[;,]\s*[^;]*\bn[ãa]o acolhid[oa]s?\b[^;]*", " ", t)
    if re.match(r"aprovad", t) and re.search(r"resolu[cç][aã]o normativa|resolu[cç][aã]o homologat|\bedital\b|portaria|norma\b", t[:140]) and not re.search(r"recurso|reconsidera|pedido d", t[:90]):
        t_neg = re.sub(r"\([^)]*\)", " ", t_neg)  # aprovação de norma/edital: palavras entre parênteses («deferimento», «provimento») descrevem o conteúdo, não o desfecho de um pedido
    parc, neg, pos = bool(_PARC.search(t)), bool(_NEG.search(t_neg)), bool(_POS.search(t_neg))
    if parc: return "provido"
    if neg and pos: return "provido"            # parte provida, parte negada: «provido em parte»
    if neg and _SUBITENS.search(t): return "outro"  # itens A, C e D de um lado, B de outro: leia o cartão
    if neg: return "negado"
    if pos: return "provido"
    if re.search(r"por maioria|aprovad\w+ por maioria|maioria dos(?! (votantes|presentes))|vencid[oa]|" + _VOTOS, t) and not re.search(r"un[aâ]nim", t.split("maioria")[0] if "maioria" in t else ""): return "maioria"
    if re.search(r"un[aâ]nim|sem diverg|\b\d votos? a 0\b|\b\d a 0\b|^aprovad|^homolog|^ratific|^retifica", t) or (re.search(r"aprovad|homologad|autorizad", t) and not re.search(r"n[ãa]o aprovad|exceto", t)): return "unan"
    return "outro"


def eh_decisao(resultado):
    """Foi decisão (a diretoria deliberou)? Retirada, adiamento, vista e «sem deliberação» não são."""
    return classe(resultado) not in SEM_DECISAO


def maioria_ou_vencido(resultado):
    """O resultado diz que houve voto vencido (por maioria, vencido o relator, proposta rejeitada por N a M)? «sem maioria»
    (adiado) e «maioria dos votantes/presentes» (impedimento, ausência) são ambíguos e não contam."""
    t = (resultado or "").lower()
    if re.search(r"sem maioria|maioria dos votantes|maioria dos presentes", t): return False
    return bool(re.search(r"por maioria|vencid[oa]s?|rejeitad[oa] por \d votos? a \d|desempate|" + _VOTOS, t)) and not re.search(r"un[aâ]nim[^;:]*;?\s*(julgados|itens)", t)


def relator_vencido(resultado):
    """A proposta/voto do relator perdeu?"""
    return bool(re.search(r"vencid[oa]s? (o |a )?(relator|relatora)|proposta d[ao] relat\w+ rejeitada|relat\w+ vencid|voto d[ao] relat\w+ vencid|relat\w+ \([^)]*vencid", resultado or "", re.I))


# Rótulos CURTOS para tabelas e selos do pacote de documentos (Doc1B Raio-X, Doc2, Doc3, Boletim, Alerta). Factuais: o que a diretoria fez.
ROT_CURTO = {"unan": "Aprovado", "maioria": "Aprovado por maioria", "rejeit": "Rejeitado", "provido": "Provido", "negado": "Negado",
             "prejud": "Prejudicado", "retirado": "Retirado de pauta", "adiado": "Adiado", "vista": "Vista concedida",
             "sem_delib": "Sem deliberação", "outro": "Ver cartão"}


def rotulo_item(c, item_id):
    """(rótulo curto factual, chave da classe) de um item, a partir só do campo resultado. Para qualquer documento de cliente;
    nunca usar desfecho_item/ROTULO (inferência por palavra-chave, juízo de ganho ou perda) em texto visível."""
    r = c.execute("select resultado from itens where id=?", (item_id,)).fetchone()
    k = classe(r[0] if r else "")
    return ROT_CURTO[k], k
