"""Documento 3 «Agenda e inteligência comparativa» do pacote cliente completo (docs/PACOTE_CLIENTE_SPEC.md, 04/12/2026).
PDF AUTÔNOMO de 7 páginas, com capa própria (design.capa), padrão do dossiê (design.py):
  capa · 01 calendário oficial e próxima reunião · 02 pauta publicada e itens do cliente · 03 precedentes e o voto de cada diretor
  · 04 mudança de entendimento (inferência, só com n suficiente) · 05 como cada diretor vota nos temas da pauta (inferência, com backtest) · 06 cobertura.
Uso: python3 pipeline/agenda_comparativa.py <pasta>      (<pasta>/empresa.json; interface do pacote_demo.sh)
Entrada: <pasta>/empresa.json (agencias, nome, logo, foto_capa, setor, regex_entidade/regex_tema/regex_excluir, recorte_rotulo, pares, itens_acompanhar)
         data/<ag>/calendario.json e data/<ag>/pautas/*.json (lidos com tolerância: sem calendário ou sem pauta o documento diz «não localizado em <fonte> até <data>»)
Saída: <pasta>/agenda_comparativa.pdf e .html (fora do git).
Agnóstico de agência (setor, foto e nome vêm de design.SETOR_AG / design.NOME_AG e do empresa.json); nenhum número fixo: tudo vem da base.
Modo setor (empresa.json com «pares» ou «modo»: «setor»): o recorte é o tema do setor (ex.: GLP) e a entidade é marcada onde é parte ou citada.
Rótulos de desfecho: só desfecho.rotulo_item (campo «resultado»); retirada, adiamento e vista não são decisão (desfecho.SEM_DECISAO).
Previsão e «mudança de entendimento» são inferências: aparecem rotuladas, com n por diretor e backtest; pares só com n suficiente (NMIN_PARES).
Ganchos de teste (não mudam o resultado em produção): AGENDA_HOJE=AAAA-MM-DD simula outra data; AGENDA_PAUTAS_DIR=<pasta> aponta outra pasta de pautas."""
import sys, os, re, json, glob, datetime, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as d, previsao, mapa_tema, similares, prazos, recorte_entidade as RE_, dossie_regras as RG, desfecho as DF, qualidade_lib as QL, pacote_votos as PV
import pdf_leve

E = d.E
HOJE = datetime.date.fromisoformat(os.environ["AGENDA_HOJE"]) if os.environ.get("AGENDA_HOJE") else datetime.date.today()
ld = lambda p, x: json.load(open(p, encoding="utf-8")) if os.path.exists(p) else x
dt = lambda s: datetime.date.fromisoformat(str(s)[:10])
fmtd = lambda s: dt(s).strftime("%d/%m/%Y") if s and re.match(r"\d{4}-\d\d-\d\d", str(s)) else str(s or "—")
fmtdm = lambda s: dt(s).strftime("%d/%m")
mm_aaaa = lambda s: f"{str(s)[5:7]}/{str(s)[:4]}"
plural = lambda n, s, p: f"{n} {s if n == 1 else p}"
NMIN_PARES = 30      # decisões comparáveis no tema para procurar pares de desfecho oposto (abaixo: «n insuficiente»)
JANELA_ABERTO = 3    # anos: itens parados (vista, retirada, adiamento) listados como «podem voltar à pauta»
PRIOR, PESO = 0.97, 10  # mesma regra de previsao.taxa_acompanha: taxa geral de acompanhar o relator, com peso de 10 votos
N_FOCO = 3           # layout: matérias em foco (precedentes e previsão)
FALA_VOTO = re.compile(r"\bvoto\b|conhe[çc]|provimento|\bnego\b|negar|acompanho|aprov|defiro|indefiro|proponho|divirjo|diverg", re.I)
FALA_FORA = re.compile(r"regimento|quest[ãa]o de ordem|n[ãa]o tenho certeza|ordem regimental|conflito de interesse|chamar o item|pr[óo]ximo item|passa(r|mos) (para|ao) (o )?item|bom dia|boa tarde", re.I)
STOP = {"a", "o", "as", "os", "e", "ou", "de", "da", "do", "das", "dos", "em", "no", "na", "nos", "nas", "ao", "aos", "à", "às", "para", "pelo", "pela", "com", "sem", "por", "que", "contra", "sobre", "entre", "um", "uma", "se"}
BOIL = set("recurso recursos administrativo administrativos contra pedido pedidos reconsideração reconsideracao despacho despachos resolução resolucao homologatória homologatoria autorização autorizacao auto infração infracao processo proposta aprovação aprovacao sobre referente referentes decisão decisao diretoria agência agencia nacional energia elétrica eletrica interposto interposta interpostos voto vista voto-vista parte partes pela pelo pelos pelas requerimento resultado".split())
_PAL = {"gas": "gás", "exploracao": "exploração", "producao": "produção", "regulamentacao": "regulamentação", "fiscalizacao": "fiscalização", "sancoes": "sanções", "onibus": "ônibus",
        "concessoes": "concessões", "leilao": "leilão", "leiloes": "leilões", "reequilibrio": "reequilíbrio", "tarifaria": "tarifária", "revisao": "revisão", "geracao": "geração",
        "transmissao": "transmissão", "distribuicao": "distribuição", "comercializacao": "comercialização", "regulacao": "regulação", "autorizacao": "autorização",
        "servicos": "serviços", "concessao": "concessão", "seguranca": "segurança", "participacao": "participação", "arrecadacao": "arrecadação", "navegacao": "navegação"}


# ------------------------------------------------------------------ texto
def corte(t, n):
    """Corta no fim de frase (se houver depois de 60% do limite) ou de palavra; nunca termina em «da», «de», «que»… nem deixa parêntese aberto."""
    t = t or ""
    if len(t) <= n: return t
    a = t[:n]; m = max(a.rfind(". "), a.rfind("; "))
    if m >= n * 0.6: a = a[:m + 1]
    else:
        a = a.rsplit(" ", 1)[0].rstrip(",;:( ")
        while " " in a and (a.rsplit(" ", 1)[1].lower().strip(",;:") in STOP or (lambda w: w.isalpha() and len(w) <= 3 and not w.isupper())(a.rsplit(" ", 1)[1].strip(",;:"))): a = a.rsplit(" ", 1)[0].rstrip(",;:( ")
        a += "…"
    if a.count("(") > a.count(")"):
        k = a.rfind("(")
        if k >= n * 0.4: a = a[:k].rstrip(" ,;:") + "…"
    a = re.sub(r"[;,:]\s*(?=\)|…|$)", "", a)
    return a + ")" * max(0, a.count("(") - a.count(")"))


def bal(t):
    """Tira «)» sem par (sobra depois de limpar parênteses)."""
    o, n = [], 0
    for ch in t:
        if ch == "(": n += 1
        elif ch == ")":
            if n == 0: continue
            n -= 1
        o.append(ch)
    return "".join(o).strip()


def limpa(t):
    """Texto de ata ou de pauta para exibição: sem marcas da legenda, sem nome de advogado/representante e sem «atribuição provável» (LGPD; docs/erros_documentos.md 12, 14, 43)."""
    t = re.sub(r"\s*\((?:legenda|inferido|grafia|n[uú]mero lido|como dito|conforme a legenda|segundo a legenda|mesmo processo)[^)]*\)", "", t or "", flags=re.I)
    t = re.sub(r"[;,]?\s*\(?\s*(sustenta[cç][aã]o oral|advogad[oa]s?|representante legal)\b[^;)]*\)?", "", t, flags=re.I)
    t = re.sub(r"\b(de|do|da)\s+[A-ZÁÉÍÓÚ][a-záéíóúç]+\s+\((S[A-Z]{2,4})\)", r"da área técnica (\2)", t)
    t = re.sub(r"[,;]?\s*\(?atribui[cç][aã]o prov[aá]vel\)?", "", t, flags=re.I).replace("(?)", "")
    t = re.sub(r"\s*\((?:(?:[A-ZÁÉÍÓÚÂÊÔÃÕ][a-záéíóúâêôãõç]+|de|da|do|dos|das)\.?\s){1,5}[A-ZÁÉÍÓÚÂÊÔÃÕ][a-záéíóúâêôãõç]+\)", "", t)
    t = re.sub(r"\s+", " ", t)
    return bal(t.strip(" ;,"))


def cap(pct, pt=10.5, tab_px=1166):
    """Caracteres que cabem numa linha de uma coluna de pct% da tabela (≈ 0,52 em por caractere, 16 px de respiro)."""
    return max(12, int((pct / 100 * tab_px - 16) / (pt / 10.5 * 7.6)))


def fonte_curta(u, k=3):
    m = re.match(r"https?://(?:www\.)?([^/\s)]+)((?:/[^/\s)?#]+)*)", u or "")
    if not m: return ""
    segs = [s for s in m.group(2).split("/") if s][:k]
    return m.group(1) + ("/" + "/".join(segs) if segs else "")


def rtema(slug):
    k = (slug or "outros").replace("_", " ").lower()
    r = d.rotulo_tema(slug or "outros")
    if r == k.capitalize(): r = " ".join(_PAL.get(w, w) for w in k.split()).capitalize()
    return r


# ------------------------------------------------------------------ estado (preenchido em _init)
EMP = AG = D = NAG = c = MAND = RXE = RXP = RXT = EXC = None
MODO_SETOR = False; NOME_EMP = ""; CAL = []; PAUTAS = []; ALL = []; ALL_ID = {}; BOARD = []; PVD = {}; ULT = ""; INI_BASE = DESDE_TXT = ""; LAC = {}; ITEM_TEMAS = {}
VOT_ALL = []; VOT_ITEM = {}; NOMES_CONH = None; DATAS_BASE = []; COLETA = None; FONTE_CAL = ""; CANAL_TEM_RPO = True; CIRCUITO_NO_CANAL = False; TEMA_REC = []


def _init(P):
    global EMP, AG, D, NAG, c, MAND, RXE, RXP, RXT, EXC, MODO_SETOR, NOME_EMP, CAL, PAUTAS, ALL, ALL_ID, BOARD, PVD, ULT, INI_BASE, DESDE_TXT, LAC, ITEM_TEMAS, VOT_ALL, VOT_ITEM, DATAS_BASE, COLETA, FONTE_CAL, CANAL_TEM_RPO, CIRCUITO_NO_CANAL
    if not os.path.exists(f"{P}/empresa.json"): sys.exit(f"Pasta do cliente sem empresa.json: {P} (a pasta clientes/ fica só no chat, fora do git)")
    EMP = json.load(open(f"{P}/empresa.json", encoding="utf-8"))
    AG = (EMP.get("agencias") or [None])[0] or sys.exit("empresa.json sem «agencias»")
    D = "data" if AG == "antt" else f"data/{AG}"; NAG = d.NOME_AG.get(AG, AG.upper())
    d.MARCA = os.environ.get("MARCA_PARCEIRO") or d.MARCA
    c = previsao.conn(AG)
    MAND = ld(f"{D}/mandatos.json", [])
    NOME_EMP = EMP["nome"].split("(")[0].strip()
    ent = EMP.get("regex_entidade") or "|".join(re.escape(a) for a in EMP.get("aliases", [])) or r"$^"
    RXE = re.compile(r"\b(?:" + ent + r")\b", re.I)
    RXT = RG.tema_rx(EMP["regex_tema"]) if EMP.get("regex_tema") else None  # «SE <Letra>» sensível a maiúsculas (docs/erros_documentos.md 57)
    EXC = re.compile(EMP["regex_excluir"], re.I) if EMP.get("regex_excluir") else None
    MODO_SETOR = bool(EMP.get("pares")) or EMP.get("modo") == "setor"
    RXP = re.compile(EMP["pares"], re.I) if EMP.get("pares") else None
    ULT = c.execute("select max(data) from reunioes").fetchone()[0][:10]
    INI_BASE = c.execute("select min(data) from reunioes where data glob '[12][0-9][0-9][0-9]-*'").fetchone()[0][:10]  # a base começa na 1ª sessão lida (nenhum ano fixo no código)
    DESDE_TXT = mm_aaaa(INI_BASE)
    LAC = {a: v for a, v in QL.clipes_sem_analise(AG).items() if a >= INI_BASE[:4]}
    ALL = [dict(r) for r in c.execute("select i.*, r.numero, r.data, r.video_id from itens i join reunioes r on r.id=i.reuniao_id where r.data>=? order by r.data, i.id", (INI_BASE,))]
    ALL_ID = {i["id"]: i for i in ALL}
    DATAS_BASE = sorted({r[0][:10] for r in c.execute("select data from reunioes") if re.match(r"\d{4}-\d\d-\d\d", r[0] or "")})
    ITEM_TEMAS = {}
    for r in c.execute("select item_id, tema from item_temas order by rowid"): ITEM_TEMAS.setdefault(r[0], []).append(r[1])
    BOARD = d.ordem_diretoria(previsao.colegiado_atual(c)[0], MAND)
    PVD = {r[0]: (r[1], r[2]) for r in c.execute("select v.diretor, min(substr(r.data,1,10)), max(substr(r.data,1,10)) from votos v join itens i on i.id=v.item_id join reunioes r on r.id=i.reuniao_id group by v.diretor")}
    pdf_leve.EX_ANOS = {n: m_.group(1) for n in {x["diretor"] for x in MAND} if " " in n and n not in BOARD for m_ in [re.search(r"(\d{4}–\d{4})", nomed(n))] if m_}  # ex-diretor leva o período em todo texto
    # votos de toda a base, classificados pela regra única do pacote (pacote_votos): relatou, acompanhou, divergiu, vista
    VOT_ALL = PV.carregar(c, INI_BASE); PV.classificar(VOT_ALL)
    VOT_ITEM = collections.defaultdict(list)
    for v in VOT_ALL: VOT_ITEM[v["item_id"]].append(v)
    # calendário e pautas (leitura tolerante: arquivo ausente, campo ausente, formato diferente)
    CAL = []
    for x in ld(f"{D}/calendario.json", []):
        if not isinstance(x, dict) or not re.match(r"\d{4}-\d\d-\d\d$", str(x.get("data") or "")): continue
        f = str(x.get("formato") or "").lower()
        CAL.append(dict(x, _circ=("circuito" in f or str(x.get("reuniao") or "").upper().startswith("CPD"))))
    CAL.sort(key=lambda x: (x["data"], str(x.get("reuniao"))))
    PAUTAS = []
    for f in sorted(glob.glob(f"{os.environ.get('AGENDA_PAUTAS_DIR') or D + '/pautas'}/*.json")):
        try: j = json.load(open(f, encoding="utf-8"))
        except Exception: continue
        if isinstance(j, dict): PAUTAS.append(j)
    cols = [m.group(1) for x in CAL for m in [re.search(r"coleta em (\d{4}-\d\d-\d\d)", str(x.get("fonte") or ""))] if m] + [str(p["baixada_em"])[:10] for p in PAUTAS if re.match(r"\d{4}-\d\d-\d\d", str(p.get("baixada_em") or ""))]
    COLETA = max(cols) if cols else None
    fontes = [fonte_curta(x.get("fonte") or "") for x in CAL if x.get("fonte")]
    FONTE_CAL = next((f for f in fontes if f), "") or next((fonte_curta(p.get("pauta") or "") for p in PAUTAS if fonte_curta(p.get("pauta") or "")), "") or f"calendário oficial da {NAG}"
    V = [json.loads(l) for l in open(f"{D}/videos.jsonl", encoding="utf-8") if l.strip()] if os.path.exists(f"{D}/videos.jsonl") else []
    CANAL_TEM_RPO = any(v.get("tipo") == "diretoria" and not v.get("duplicata_de") for v in V)
    CIRCUITO_NO_CANAL = any(re.search(r"circuito", v.get("titulo") or "", re.I) for v in V)


def nomed(n):
    """Nome de pessoa. Quem não está na diretoria hoje leva «(ex-diretor, AAAA–AAAA)»; nome de uma palavra sai completo (docs/erros_documentos.md 5, 35, 67)."""
    if not n or "identific" in n or n.startswith("não"): return n or "—"
    if n in BOARD: return n
    m = [x for x in MAND if x["diretor"] == n]
    if not m: return (f"{n} (ex-diretor, votos " + (f"em {PVD[n][0][:4]})" if PVD[n][0][:4] == PVD[n][1][:4] else f"de {PVD[n][0][:4]} a {PVD[n][1][:4]})")) if n in PVD else n
    a = min([str(x.get("inicio") or "9999")[:4] for x in m] + ([PVD[n][0][:4]] if n in PVD else []))
    b = max(str(x.get("fim_real") or x.get("saida") or x.get("fim_legal") or x.get("fim") or "")[:4] for x in m) or (PVD[n][1][:4] if n in PVD else "")
    if b and b >= str(HOJE.year) and not any(str(x.get("fim_real") or x.get("saida") or x.get("fim_legal") or x.get("fim") or "9999")[:10] < HOJE.isoformat() for x in m): return n
    fem = str(m[0].get("cargo", "")).startswith("Diretora")
    dg = any(re.match(r"Diretor[a]?-Geral$", str(x.get("cargo", "")).strip()) for x in m)
    nome = (m[0].get("nome_completo") or n) if len(n.split()) == 1 else n
    return f"{nome} (ex-{'diretora' if fem else 'Diretor-Geral' if dg else 'diretor'}, {a}–{b})"


def canon(t):
    """Nome escrito no campo relator (ata ou pauta) → nome usado nas análises (pelo sobrenome ou pelo nome completo do mandato); None se não reconhecer."""
    global NOMES_CONH
    if NOMES_CONH is None: NOMES_CONH = {r[0] for r in c.execute("select distinct diretor from votos")}
    t = (t or "").strip(" .;,()")
    if not t: return None
    pal = [w.lower() for w in re.findall(r"[\wÀ-ú]+", t)]
    for n in sorted(NOMES_CONH, key=len, reverse=True):
        if n.lower() == t.lower() or (len(n.split()[-1]) > 3 and n.split()[-1].lower() in pal): return n
    ws = {w for w in pal if len(w) > 3}
    for x in MAND:
        comp = {w.lower() for w in re.findall(r"[\wÀ-ú]+", x.get("nome_completo") or "") if len(w) > 3}
        if len(ws & comp) >= 2: return x["diretor"]
    return None


def sess(i):
    """Rótulo curto da sessão (a data vem sempre ao lado): ANP «RD n», ANEEL «nª RPO»/«nª RPE», outras «nª reunião»; extraordinária marcada."""
    n = str(i["numero"]).strip()
    m = re.match(r"(\d+)\s*[ªa°º]?\s*(.*)", n)
    if not m: return re.sub(r"\s*(de\s+)?20\d\d\s*$", "", re.sub(r"\s*\([^)]*\)", "", n)).strip() or n
    num, resto = m.groups(); ext = bool(re.search(r"extraordin", resto, re.I))
    if AG == "anp": return f"RD {num}" + (" (extra)" if ext else "")
    if AG == "aneel": return f"{num}ª {'RPE' if ext else 'RPO'}"
    return f"{num}ª reunião" + (" extraordinária" if ext else "")


def rot(i):
    """(rótulo factual, classe) pelo campo resultado (desfecho.rotulo_item). Classe «outro» = resultado misto."""
    r, k = DF.rotulo_item(c, i["id"])
    return ("Resultado misto" if k == "outro" else r), k  # rotulo_item devolve «Ver cartão» (só faz sentido nos documentos com cartões)


def link_item(i): return mapa_tema.link(i["video_id"], i["ts"])


def W(t): return f'<span class="w">{E(t)}</span>'  # célula que quebra linha (nome com período de ex-diretor, assunto longo)


# ------------------------------------------------------------------ recorte e papel da entidade
def par_do_setor(it, a):
    """Concorrente (empresa em «pares» do empresa.json) no item: só no modo setor. A legenda escreve «Ultragaz»/«Ultragás»: testa também com z→s."""
    if not (MODO_SETOR and RXP): return None
    t = f"{it or ''} {a or ''}"
    m = RXP.search(t) or RXP.search(t.replace("z", "s").replace("Z", "S"))
    return m.group(0).replace("Ultragaz", "Ultragás") if m else None


def papel(it, a, r=""):
    """Papel do item (da base ou da pauta) para o cliente: parte | nomeada | par | setor | citada | tema | fora. «parte», «nomeada», «par» e «setor» estão no recorte."""
    it, a, r = it or "", a or "", r or ""
    if RE_.BLOCO.search(f"{it} {a}") or (EXC and EXC.search(f"{a} {it}")): return "fora"
    if MODO_SETOR:
        if RXT and RXT.search(f"{it} {a}"):
            if RXE.search(RE_.nucleo(it) if it else a): return "parte"
            if RXE.search(it): return "nomeada"
            return "par" if par_do_setor(it, a) else "setor"
        return "citada" if RXE.search(f"{it} {a}") else "fora"
    if RE_.da_entidade(EMP, it, a, r) and (not RXT or RXT.search(RE_.RAP_PERT.sub("", f"{a} {r}"))): return "parte"
    if RXE.search(f"{it} {a}"): return "citada"
    if RXT and RXT.search(RE_.RAP_PERT.sub("", f"{a} {r}")): return "tema"
    return "fora"


NO_RECORTE = ("parte", "nomeada", "par", "setor")


def recorte():
    """Itens da base no recorte do cliente: entidade parte (recorte_entidade, tema sensível a maiúsculas) ou, no modo setor, todo o tema do setor."""
    if MODO_SETOR:
        rs = [i for i in ALL if not RE_.BLOCO.search(f"{i['interessado'] or ''} {i['assunto'] or ''}") and not d.eh_bloco(i) and RXT.search(f"{i['interessado'] or ''} {i['assunto'] or ''}")
              and not (EXC and EXC.search(f"{i['assunto'] or ''} {i['interessado'] or ''}"))]
        return [dict(i) for i in RE_.dedup(rs)]
    its = [dict(i) for i in RE_.itens(c, EMP, INI_BASE)]
    return [i for i in its if not RXT or RXT.search(RE_.RAP_PERT.sub("", f"{i['assunto'] or ''} {i['resumo'] or ''}"))]


def depois(i):
    """Decisão posterior da MESMA matéria (dossie_regras.mesma_materia): None se a base não tem."""
    cand = [j for j in ALL if j["data"][:10] > i["data"][:10] and str(j["item"]).lower() != "bloco" and DF.eh_decisao(j["resultado"]) and RG.mesma_materia(i, j)]
    ii = RG.ids_materia(i["assunto"])
    return min(cand, key=lambda j: (j["data"][:10], -len(ii & RG.ids_materia(j["assunto"])), j["id"])) if cand else None


def parados(its):
    """Itens do recorte cuja última sessão foi vista, retirada ou adiamento e sem decisão posterior localizada na base; a mesma matéria vale uma vez (a sessão mais recente)."""
    out = []
    for i in sorted(its, key=lambda x: (x["data"], x["id"]), reverse=True):
        if DF.classe(i["resultado"]) not in ("vista", "retirado", "adiado") or depois(i): continue
        if any(RG.mesma_materia(i, j["i"]) or RG.mesma_materia(j["i"], i) for j in out): continue
        out.append({"i": i, "cls": DF.classe(i["resultado"])})
    return out


# ------------------------------------------------------------------ calendário e pauta
def rotulo_reuniao(x):
    r = str(x.get("reuniao") or "").strip(); tp = str(x.get("tipo") or "").lower()
    if x.get("_circ"): return f"{r or 'CPDO'} (circuito deliberativo)"
    if r.isdigit(): return (f"RD {r}" if AG == "anp" else f"{r}ª reunião") + (" (extraordinária)" if tp.startswith("extra") else "")
    return r or "reunião"


def transmissao(x):
    """(texto curto, transmitida?) a partir do calendário; sem o campo, deduz do canal e marca «inferido»."""
    t = x.get("transmitida")
    if t is True: return "transmitida (vídeo no canal)", True
    if t is False: return "sem transmissão: resultado só na ata", False
    if x["_circ"]: return ("sem vídeo no canal (nenhum circuito tem vídeo)" if not CIRCUITO_NO_CANAL else "transmissão não informada"), (None if CIRCUITO_NO_CANAL else False)
    if CANAL_TEM_RPO: return "transmitida (inferido)", True
    return "transmissão não informada no calendário", None


def pauta_de(x):
    """Pauta publicada da reunião do calendário: mesma data (e, no mesmo dia, o mesmo número/tipo). None se não localizada."""
    cand = [p for p in PAUTAS if str(p.get("data") or "")[:10] == x["data"] and (p.get("itens") or [])]
    if not cand: return None
    if len(cand) > 1:
        m = [p for p in cand if str(p.get("reuniao") or "") == str(x.get("reuniao") or "")]
        cand = m or cand
    return cand[0]


def itens_pauta(p):
    out = []
    for k, it in enumerate(p.get("itens") or []):
        if not isinstance(it, dict): continue
        assunto = it.get("assunto") or it.get("ementa") or it.get("titulo") or it.get("descricao") or ""
        out.append({"item": str(it.get("item") or it.get("numero") or k + 1), "processo": str(it.get("processo") or ""), "relator": str(it.get("relator") or ""), "tipo": str(it.get("tipo") or ""),
                    "interessado": limpa(it.get("interessado") or ""), "assunto": limpa(assunto), "obs": limpa(it.get("observacao") or ""), "reservada": str(it.get("pauta_tipo") or "") == "reservada" or str(it.get("sessao") or "") == "administrativa"})
    return out


def itens_do_dia(its, data):
    return [i for i in its if abs((dt(i["data"]) - dt(data)).days) <= 1]


def na_base(data):
    return any(abs((dt(r) - dt(data)).days) <= 1 for r in DATAS_BASE)


# ------------------------------------------------------------------ falas e votos
def voto_lbl(v):
    b = v["b"]
    if b == "relatou": return "Relator(a)" + (", vencido(a)" if v["rel_vencida"] else "")
    if b == "acompanhou": return "Acompanhou"
    if b == "divergiu": return "Vencido(a)" if (v["categoria"] == "vencido" or "vencid" in (v["voto"] or "").lower()) else "Divergiu"
    if b == "vista": return "Pediu vista" if v["categoria"] == "vista" else "Voto-vista"
    if b == "retirada": return "Relator(a), item retirado"
    return "—"


def fala(i):
    """Melhor fala LITERAL do item, com link no minuto: relator primeiro, só trecho_tipo fala_no_minuto, só a 1ª fala (a seguinte é de outra pessoa), relator só com fala de voto,
    nada dirigido ao próprio votante, sem nome de advogado (docs/erros_documentos.md 12, 48, 49, 65)."""
    dirs = {m["diretor"].split()[0].lower() for m in MAND}
    for v in sorted(VOT_ITEM.get(i["id"], []), key=lambda v: (not v["eh_relator"], v["vid"])):
        t = v.get("trecho") or ""
        if not t.strip() or v.get("trecho_tipo") != "fala_no_minuto": continue
        its_ = re.findall(r"\bitem (\d+)", t, re.I)
        if its_ and str(i["item"]).split()[-1] not in its_: continue
        seg = [x.strip() for x in t.split(">>") if x.strip()]
        tr = seg[0] if seg else t
        if FALA_FORA.search(tr) or len(tr) < 30 or not FALA_VOTO.search(corte(tr, 150)): continue
        if re.search(r"\bdiretor(a)?\s+" + re.escape(v["diretor"].split()[0]), tr[:80], re.I): continue
        tr = re.sub(r"\b(doutora?|Dra?\.?)\s+([A-ZÁÉÍÓÚ][a-záéíóúãõç]+)", lambda m: m.group(0) if m.group(2).lower() in dirs else "[representante]", tr)
        return {"quem": v["diretor"], "voto": voto_lbl(v), "texto": corte(tr, 150), "link": mapa_tema.link(i["video_id"], v["vts"] or i["ts"], v["trecho_t"])}
    return None


# ------------------------------------------------------------------ precedentes
def precedentes(foco, ids_rec, n=3):
    """Casos semelhantes ao item em foco: decididos, com ligação de tema E de entidade (itens do recorte; no modo setor, o tema do setor). Se o recorte tem menos de 2,
    completa com «precedente setorial» (mesmo tema, outra parte), rotulado (skill recorte-entidade, item 5)."""
    base = foco.get("item")
    mesmos = {base["id"]} if base else set()
    kk = {prazos.chave(x) for x in ([base["processo"]] if base else []) + [foco.get("proc")] if x} - {None}
    out, vistos = [], set()
    def aceita(x):
        i = ALL_ID.get(x["id"])
        if not i or x["id"] in mesmos or d.eh_bloco(i) or "não lido" in (i["assunto"] or ""): return None
        if prazos.chave(i["processo"]) in kk or not DF.eh_decisao(i["resultado"]): return None
        if RXT and not RXT.search(RE_.RAP_PERT.sub("", f"{i['assunto'] or ''} {i['resumo'] or ''}")): return None
        ch = prazos.chave(i["processo"]) or (i["data"][:10], str(i["item"]))
        if ch in vistos or any(RG.mesma_materia(i, j) for j, _ in out): return None
        return i
    cands = similares.similares(AG, foco["txt"], 80) if foco.get("txt") else []
    atuais = lambda i: sum(1 for v in VOT_ITEM.get(i["id"], []) if v["diretor"] in BOARD and v["b"] != "outro")
    def coleta(rec_ok, lim):
        for x in cands:
            i = aceita(x)
            if i and ((i["id"] in ids_rec) == rec_ok): vistos.add(prazos.chave(i["processo"]) or (i["data"][:10], str(i["item"]))); out.append((i, "recorte" if rec_ok else "setorial"))
            if len(out) >= lim: break
    coleta(True, n * 4)
    # o objetivo da página é o voto de cada diretor de hoje: casos com voto de diretor atual vêm antes (a ordem de semelhança vale dentro de cada grupo)
    out = sorted(out, key=lambda t: -min(atuais(t[0]), 3))[:n]
    if len(out) < 2: coleta(False, 2)
    return out


PROC = re.compile(r"recurs|^outros$")  # temas de rito («recursos», «outros») não dizem sobre o que é a matéria: ficam de fora da previsão


def temas_do_foco(foco, precs):
    """Tema de conteúdo da matéria em foco: o do próprio item; se não houver, o mais frequente entre os precedentes; por último, o mais frequente do recorte do cliente."""
    ts = [t for t in (ITEM_TEMAS.get(foco["item"]["id"], []) if foco.get("item") else []) if not PROC.search(t)]
    if not ts:
        ct = collections.Counter(t for i, _ in precs for t in ITEM_TEMAS.get(i["id"], []) if not PROC.search(t))
        ts = [t for t, _ in ct.most_common(1)]
    return ts[:1] or TEMA_REC[:1]


# ------------------------------------------------------------------ mudança de entendimento
OPOSTO = [{"provido", "negado"}, {"unan", "rejeit"}, {"maioria", "rejeit"}]


def pool_tema(desde):
    """Decisões do tema (toda a agência, não só do cliente) com desfecho claro, desde uma data: base dos pares e da tabela por ano."""
    return [i for i in ALL if i["data"][:10] >= desde and not d.eh_bloco(i) and not RE_.BLOCO.search(f"{i['interessado'] or ''} {i['assunto'] or ''}") and "não lido" not in (i["assunto"] or "")
            and RXT and RXT.search(RE_.RAP_PERT.sub("", f"{i['assunto'] or ''} {i['resumo'] or ''}")) and not (EXC and EXC.search(f"{i['assunto'] or ''} {i['interessado'] or ''}"))
            and DF.classe(i["resultado"]) in ("provido", "negado", "unan", "maioria", "rejeit")]


def _w(s): return {t for t in re.findall(r"[a-zà-ú]{5,}", (s or "").lower()) if t not in BOIL}


def votantes(i): return {v["diretor"] for v in VOT_ITEM.get(i["id"], []) if v["b"] != "outro"}


def pares(pool, ids_rec, max_dias=730):
    """Pares de decisões do mesmo tema com desfecho oposto em menos de 24 meses, casos diferentes (sem a mesma matéria nem o mesmo processo) e assunto parecido
    (palavras de conteúdo; ≥ 2 em comum e Jaccard ≥ 0,25). Ordem: os que envolvem itens do cliente, depois a semelhança. É inferência: os fatos podem diferir."""
    W = {i["id"]: _w(i["assunto"]) for i in pool}
    out = []
    for k, i in enumerate(pool):
        ci = DF.classe(i["resultado"])
        for j in pool[k + 1:]:
            cj = DF.classe(j["resultado"])
            if {ci, cj} not in OPOSTO or abs((dt(j["data"]) - dt(i["data"])).days) >= max_dias: continue
            if prazos.chave(i["processo"]) and prazos.chave(i["processo"]) == prazos.chave(j["processo"]): continue
            A, B = W[i["id"]], W[j["id"]]
            jac = len(A & B) / max(1, len(A | B))
            if jac < 0.25 or len(A & B) < 2 or RG.mesma_materia(i, j) or RG.mesma_materia(j, i): continue
            if RG.ids_materia(f"{i['assunto']} {i['processo']}") & RG.ids_materia(f"{j['assunto']} {j['processo']}"): continue
            ev = (i["id"] in ids_rec) + (j["id"] in ids_rec)
            out.append({"a": i, "b": j, "jac": jac, "ev": ev})
    out.sort(key=lambda p: (-p["ev"], -p["jac"], p["b"]["data"]))
    usados, fin = set(), []
    for p in out:  # cada decisão aparece em um par só
        if p["a"]["id"] in usados or p["b"]["id"] in usados: continue
        usados |= {p["a"]["id"], p["b"]["id"]}; fin.append(p)
    return out, fin


def divergencias(pool):
    """Decisões do tema com voto divergente ou vencido (pacote_votos), da mais recente à mais antiga: onde a diretoria se dividiu."""
    r = []
    for i in sorted(pool, key=lambda x: (x["data"], x["id"]), reverse=True):
        vs = VOT_ITEM.get(i["id"], [])
        dv = [v["diretor"] for v in vs if v["b"] == "divergiu" or (v["b"] == "relatou" and v["rel_vencida"])]
        if dv: r.append((i, list(dict.fromkeys(dv))))
    return r


# ------------------------------------------------------------------ como cada diretor vota (inferência)
_ST = {}


def stats(temas, desde, ate):
    """{diretor: resumo (pacote_votos.resumo) + p (estimativa suavizada de acompanhar o relator)} nos itens dos temas, na janela. p = (acompanhou + 10×0,97) ÷ (decididos + 10)."""
    k = (tuple(sorted(temas)), desde, ate)
    if k in _ST: return _ST[k]
    ids = {iid for iid, ts in ITEM_TEMAS.items() if set(ts) & set(temas)}
    por = collections.defaultdict(list)
    for v in VOT_ALL:
        if v["item_id"] in ids and desde <= v["data"][:10] <= ate: por[v["diretor"]].append(v)
    res = {}
    for n, vs in por.items():
        s = PV.resumo(vs)
        s["p"] = (s["acomp_dec"] + PESO * PRIOR) / (s["base_pos"] + PESO)
        res[n] = s
    _ST[k] = res
    return res


def p_dir(st, n): return st[n]["p"] if n in st else PRIOR


def backtest(temas, teste_desde, ate):
    """Regra «unânime se Π p > 0,5» treinada nos 3 anos antes do teste e testada na janela de teste (mesma ideia de previsao.calcular, com a regra única de divergência do pacote).
    Devolve (acertos, n, unânimes reais). Só itens decididos, com relator."""
    treino = stats(temas, (dt(teste_desde) - datetime.timedelta(days=3 * 365)).isoformat(), (dt(teste_desde) - datetime.timedelta(days=1)).isoformat())
    ids = {iid for iid, ts in ITEM_TEMAS.items() if set(ts) & set(temas)}
    ac = n = un = 0
    for iid in ids:
        i = ALL_ID.get(iid)
        if not i or not (teste_desde <= i["data"][:10] <= ate) or d.eh_bloco(i): continue
        vs = VOT_ITEM.get(iid, [])
        if not any(v["b"] == "relatou" for v in vs) or not DF.eh_decisao(i["resultado"]): continue
        outros = [v for v in vs if v["b"] in ("acompanhou", "divergiu")]
        if not outros: continue
        pu = 1.0
        for v in outros: pu *= p_dir(treino, v["diretor"])
        real = not any(v["b"] == "divergiu" or (v["b"] == "relatou" and v["rel_vencida"]) for v in vs)
        ac += (pu > 0.5) == real; n += 1; un += real
    return ac, n, un


def previsao_item(rel, st):
    """(P(unanimidade), chance de ao menos um voto divergente, nº de votantes considerados): diretores de hoje, menos o relator."""
    outros = [n for n in BOARD if n != rel]
    pu = 1.0
    for n in outros: pu *= p_dir(st, n)
    return pu, 1 - pu, len(outros)


# ------------------------------------------------------------------ cobertura
def _n_sessoes():
    """Sessões distintas desde INI_BASE: datas vizinhas (≤ 1 dia) com o mesmo nº e tipo são partes da mesma sessão."""
    ss = []
    for dd, nm in sorted({(r[0][:10], str(r[1] or "")) for r in c.execute("select data, numero from reunioes where data>=? and coalesce(formato, '') not like '%comemorativ%'", (INI_BASE,)) if re.match(r"\d{4}-\d{2}-\d{2}", r[0] or "")}):
        mn = re.match(r"\s*(\d+)", nm); k = (mn.group(1) if mn else "", "E" if re.search(r"extraordin|RPE", nm, re.I) else "O"); d0 = dt(dd)
        if ss and k[0] and ss[-1][1] == k and (d0 - ss[-1][0]).days <= 1: continue
        ss.append((d0, k))
    return len(ss)


def _videos():
    """Vídeos de diretoria no canal desde INI_BASE: (total, analisados, com texto sem análise, sem texto)."""
    V = []
    for l in open(f"{D}/videos.jsonl", encoding="utf-8"):
        if not l.strip(): continue
        x = json.loads(l)
        ano_t = max([int(a) for a in re.findall(r"\b(20[12]\d)\b", x.get("titulo", ""))] or [0])
        if x.get("tipo") == "diretoria" and not x.get("duplicata_de") and ((x.get("data") or "") >= INI_BASE or (not x.get("data") and ano_t >= int(INI_BASE[:4]))): V.append(x)
    tx = lambda v: os.path.exists(f"{D}/transcricoes/{v['id']}.json"); an = lambda v: os.path.exists(f"{D}/analise/{v['id']}.analise.json")
    a = sum(1 for v in V if an(v)); t = sum(1 for v in V if tx(v) and not an(v)); s = len(V) - a - t
    return len(V), a, t, s


# ------------------------------------------------------------------ CSS local (design.py não é editado)
def _css():
    d.CSS += f"""
.tt.cmp{{margin-bottom:.06in;table-layout:fixed}}.tt.cmp td{{padding:2px 8px;line-height:1.3;white-space:normal}}.tt.cmp th{{padding:4px 8px}}.tt.cmp.qw td{{white-space:normal}}.tt.cmp tr.cli td{{background:{d.LILAS}33;font-weight:500}}
.tt.cmp td a{{white-space:nowrap}}.tt.cmp td .w{{white-space:normal;display:block;line-height:1.25}}
.pill{{display:inline-block;font-size:9.5pt;font-weight:600;border-radius:999px;padding:1px 9px;white-space:nowrap;line-height:1.35}}.pill.dec{{background:{d.AZUL};color:#fff}}.pill.abt{{background:{d.LILAS};color:{d.AZUL}}}.pill.sem{{background:{d.FIO};color:{d.TINTA}}}
.pst{{display:flex;gap:.2in;align-items:baseline;border-top:2px solid {d.LILAS};padding:.05in 0 .04in;margin-bottom:.04in}}.pst b{{font-size:12pt;color:{d.AZUL};font-weight:600;white-space:nowrap}}.pst .est2{{margin:0;align-self:center}}.pst span{{font-size:10.5pt;color:{d.TINTA}}}.pst i{{font-style:normal;font-size:10.5pt;color:{d.CINZA}}}
.vm{{width:100%;border-collapse:collapse;font-size:10.5pt;table-layout:fixed}}.vm th{{text-align:left;font-weight:500;color:{d.AZUL};font-size:9.5pt;background:#E6EEF5;border-bottom:2px solid {d.AZUL};padding:4px 6px;vertical-align:bottom;line-height:1.2}}.vm th small{{display:block;color:{d.CINZA};font-size:9pt;font-weight:400}}.vm td{{border-bottom:1px solid {d.FIO};padding:3px 6px;vertical-align:top;line-height:1.3}}
.vm tr.gh td{{background:{d.NEVOA};color:{d.AZUL};font-weight:600;border-bottom:1px solid {d.AZUL2};padding:4px 6px}}.vm td.v{{text-align:center;font-size:10pt}}.vm td.v.r{{font-weight:600;color:{d.AZUL}}}.vm td.v.x{{font-weight:600;color:{d.TINTA};background:{d.LILAS}}}.vm span.mt{{display:block;color:{d.CINZA};font-size:9.5pt}}
.par{{display:grid;grid-template-columns:1fr 1fr;gap:.25in;border-top:2px solid {d.LILAS};padding:.04in 0 .03in;margin-bottom:.03in}}.par>div{{font-size:10.5pt;line-height:1.3}}.par b.k{{display:block;color:{d.AZUL};font-size:10pt;font-weight:600;letter-spacing:.04em;text-transform:uppercase}}.par span.cz{{display:block;color:{d.CINZA};font-size:9.5pt}}.par i{{font-style:normal}}
.cmpt{{width:100%;border-collapse:collapse;font-size:10.5pt;table-layout:fixed}}.cmpt th{{text-align:center;font-weight:500;color:{d.AZUL};font-size:9.5pt;background:#E6EEF5;border-bottom:2px solid {d.AZUL};padding:4px 6px}}.cmpt th:first-child,.cmpt td:first-child{{text-align:left}}.cmpt td{{border-bottom:1px solid {d.FIO};padding:2px 8px;text-align:center}}.cmpt tr:nth-child(even) td{{background:#F4F7FA}}.cmpt td.n{{color:{d.CINZA}}}
.est2{{display:inline-block;font-size:9pt;font-weight:600;letter-spacing:.1em;text-transform:uppercase;background:{d.LILAS};color:{d.AZUL};padding:1px 8px;margin-left:.1in;vertical-align:middle}}
.qa2{{display:grid;grid-template-columns:1fr 1fr;gap:.12in .35in}}.qa2 .it{{border-top:2px solid {d.LILAS};padding:.06in 0 .06in}}.qa2 .it b.q{{display:block;font-size:10.5pt;color:{d.AZUL};font-weight:600}}.qa2 .it p{{margin:.03in 0 0;font-size:10.5pt;line-height:1.35}}
.bt2{{display:grid;grid-template-columns:repeat(3,1fr);gap:.3in;margin:.03in 0 .05in}}.bt2 div{{border-top:2px solid {d.LILAS};padding:.05in 0}}.bt2 b{{font-size:15pt;font-weight:300;color:{d.AZUL};display:block;line-height:1.05}}.bt2 span{{font-size:10.5pt;color:{d.TINTA};line-height:1.3;display:block}}
.tb h3.sm{{margin:.1in 0 .06in}}
"""


# ------------------------------------------------------------------ páginas
def pag_agenda(ctx):
    fut = [x for x in CAL if x["data"] >= HOJE.isoformat()]
    reun = [x for x in fut if not x["_circ"]]
    cards = ""
    for x in reun[:3]:
        tx, tv = transmissao(x)
        x2 = dict(x, transmitida=(tv if tv is not None else x.get("transmitida")), reuniao=1)
        card = d.agenda_cards([x2], 1)
        card = re.sub(r'(<div class="agn">).*?(</div>)', lambda m: m.group(1) + E(rotulo_reuniao(x) + (" · hoje" if x["data"] == HOJE.isoformat() else "")) + m.group(2), card, count=1)
        if tv is None: card = card.replace("transmitida: vídeo e link no minuto", "transmissão não informada no calendário")
        elif x.get("transmitida") is None and tv: card = card.replace("transmitida: vídeo e link no minuto", "transmissão inferida: vídeo no canal")
        cards += re.sub(r'^<div class="ags">|</div>$', "", card)
    cards = f'<div class="ags">{cards}</div>' if cards else ""
    prox_rows = []
    for x in fut[:ctx["n_futuras"]]:
        p = pauta_de(x)
        tx, _ = transmissao(x)
        pa = (f'<a href="{p["pauta"]}">publicada</a>' if p.get("pauta") else "publicada") + f" em {fmtdm(p['pauta_publicada_em'])}, {plural(len(p['itens']), 'item', 'itens')}" if p and p.get("pauta_publicada_em") else (
            (f'<a href="{p["pauta"]}">publicada</a>' if p.get("pauta") else "publicada") + f", {plural(len(p['itens']), 'item', 'itens')}" if p else "não localizada")
        fech = x.get("fechamento_pauta") or {}
        row = [f"<b>{fmtd(x['data'])}</b>", E(rotulo_reuniao(x)), E(re.split(r"\s+(?:no|na|em|por|com)\s", str(x.get("formato") or "não informado"))[0]), E(tx), pa]  # formato resumido (o cartão traz o texto inteiro)
        if ctx["tem_fech"]: row.append(f"{fmtdm(fech['data'])}, {E(str(fech.get('hora') or ''))}" if fech.get("data") else "—")
        prox_rows.append(row)
    cab = ["Data", "Reunião", "Formato", "Transmissão", "Pauta"] + (["Fecha a pauta"] if ctx["tem_fech"] else [])
    larg = (["10%", "17%", "17%", "27%", "21%", "8%"] if ctx["tem_fech"] else ["11%", "18%", "19%", "30%", "22%"])
    t1 = d.tabela(cab, prox_rows, larg).replace('class="tt"', 'class="tt cmp qw"') if prox_rows else f'<p>Reuniões futuras: não localizadas em {E(FONTE_CAL)} até {fmtd(COLETA or HOJE)}. O calendário oficial é recoletado todo dia 1 e quando a agência publica pauta.</p>'
    passadas = [x for x in CAL if x["data"] < HOJE.isoformat()][::-1][:ctx["n_passadas"]]
    rows2 = []
    for x in passadas:
        tx, _ = transmissao(x)
        nb = na_base(x["data"]); n_it = len(itens_do_dia(ctx["its"], x["data"]))
        if x["_circ"]: sit = '<span class="pill sem">circuito: sem sessão gravada</span>'
        elif nb: sit = '<span class="pill dec">na base</span>'
        else: sit = '<span class="pill abt">sem registro na base</span>'
        rows2.append([f"<b>{fmtd(x['data'])}</b>", E(rotulo_reuniao(x)), sit, ("—" if x["_circ"] or not nb else f"{n_it}")])
    t2 = d.tabela(["Data", "Reunião", "Situação na base", f"Itens no recorte" ], rows2, ["14%", "30%", "38%", "18%"]).replace('class="tt"', 'class="tt cmp"') if rows2 else ""
    notas = d.notas_box(ctx["notas"])
    gap = ctx["gap_cal"]
    corpo = (cards + f'<h3 class="sm">Próximas reuniões oficiais</h3>{t1}' + (f'<h3 class="sm">Últimas reuniões do calendário e o que a base tem delas (da mais recente à mais antiga)</h3>{t2}' if t2 else "") + notas)
    prox = reun[0] if reun else None
    titulo = (f"Próxima reunião oficial: {fmtd(prox['data'])}, {E(rotulo_reuniao(prox))}" if prox else "Próxima reunião oficial: não localizada no calendário") if True else ""
    rod = (f"Calendário: {E(FONTE_CAL)}" + (f", coleta de {fmtd(COLETA)}" if COLETA else "") + f". «Inferido» = as reuniões anteriores do mesmo tipo têm vídeo no canal. Itens no recorte: {E(corte(EMP.get('recorte_rotulo') or 'entidade como parte', 90))}. Base até {fmtd(ULT)}.")
    return d.tecnica("01 · Calendário", titulo, corpo, AG, rod)


def dissidentes(i):
    """«Nome (voto)» de quem divergiu, ficou vencido ou pediu vista no item (pacote_votos), sem repetir."""
    out = []
    for v in VOT_ITEM.get(i["id"], []):
        if v["b"] == "divergiu" or v["b"] == "vista" or (v["b"] == "relatou" and v["rel_vencida"]):
            out.append(f"{nomed(v['diretor'])} ({voto_lbl(v).lower()})")
    return list(dict.fromkeys(out))


def recentes(its, n):
    """Últimos itens do recorte (uma linha por matéria, a sessão mais recente), das mais recentes às mais antigas."""
    out = []
    for i in sorted(its, key=lambda x: (x["data"], x["id"]), reverse=True):
        if len(out) >= n: break
        if any(RG.mesma_materia(i, j) or RG.mesma_materia(j, i) for j in out): continue
        out.append(i)
    return out


def pag_pauta(ctx):
    PX = ctx["prox"]; PA = ctx["pauta"]; its_p = ctx["its_pauta"]
    if PX is None:
        status = f'<div class="pst"><b>Pauta</b><span>Sem reunião futura no calendário oficial: não localizada em {E(FONTE_CAL)} até {fmtd(COLETA or HOJE)}.</span></div>'
    elif PA:
        pub = f" em {fmtd(PA['pauta_publicada_em'])}" if PA.get("pauta_publicada_em") else ""
        lk = f' · <a href="{PA["pauta"]}">pauta oficial</a>' if PA.get("pauta") else ""
        status = f'<div class="pst"><b>Pauta de {E(rotulo_reuniao(PX))}, {fmtd(PX["data"])}</b><span>publicada{pub}, {plural(len(its_p), "item", "itens")}{lk}</span></div>'
    else:
        status = f'<div class="pst"><b>Pauta de {E(rotulo_reuniao(PX))}, {fmtd(PX["data"])}</b><span>não localizada em {E(FONTE_CAL)} até {fmtd(COLETA or HOJE)}</span><i>o alerta pré-pauta sai quando ela for publicada</i></div>'
    blocos = status
    avail = 4.75 - 0.4  # polegadas de corpo (título, rodapé e respiro já fora); alturas estimadas: linha simples 0,29; com quebra 0,45
    pk = ctx["parados"]; n_rec_p = 0
    if its_p:
        cnt = collections.Counter(it["_papel"] for it in its_p)
        n_rec_p = sum(cnt[k] for k in NO_RECORTE)
        if MODO_SETOR:
            partes = [(cnt["parte"] + cnt["nomeada"], f"com {NOME_EMP} nomeada"), (cnt["par"] + cnt["setor"], "do tema do setor, empresa não nomeada"), (len(its_p) - n_rec_p, "fora do tema do setor")]
        else:
            partes = [(cnt["parte"], f"{NOME_EMP} é parte"), (cnt["citada"] + cnt["tema"], "citada ou mesmo tema, outra parte"), (len(its_p) - cnt["parte"] - cnt["citada"] - cnt["tema"], "fora do recorte")]
        chips = [f"recorte: {EMP.get('recorte_rotulo') or 'entidade como parte'}", f"pauta de {fmtd(PX['data'])}", ("n baixo: " + plural(len(its_p), "item", "itens") + " na pauta") if len(its_p) < 20 else ""]
        leg = d.legenda_visual((len(its_p), "itens na pauta"), partes, chips)
        avail -= 1.3 + 0.3
        ordem = sorted(its_p, key=lambda it: (0 if it["_papel"] in NO_RECORTE else 1 if it["_papel"] in ("citada", "tema") else 2, it["_k"]))
        reserva = (0.85 + 0.42) if pk else 0  # a tabela de itens em aberto vale mais do que listar itens de outros
        rows = []; gasto = 0.0
        for it in ordem:
            pp = it["_papel"]; dentro = pp in NO_RECORTE
            if n_rec_p == 0 and len(rows) >= 3: break  # nenhum item do cliente: amostra de 3 (a pauta completa está no link)
            rel = canon(it["relator"]) or it["relator"].strip() or "—"
            quem = {"parte": f"{NOME_EMP} é parte", "nomeada": f"{NOME_EMP} nomeada", "par": "par: " + (par_do_setor(it["interessado"], it["assunto"]) or "setor"), "setor": "item do setor", "citada": f"{NOME_EMP} citada", "tema": "mesmo tema, outra parte", "fora": "fora do recorte"}[pp]
            ntxt = it["assunto"] + ((" (" + it["obs"] + ")") if it["obs"] and dentro else "")
            h = 0.42 if ((dentro and len(ntxt) > cap(34)) or len(nomed(rel)) > cap(13) or len(it["tipo"]) > cap(13)) else 0.27
            if not (dentro and len(rows) < 8) and rows and gasto + h > avail - reserva - 0.3: break  # itens do recorte sempre entram (até 8); os demais, só se couber
            gasto += h
            rows.append([f"<b>{E(it['item'])}</b>", E(it["processo"]) or "—", W(nomed(rel)), W(corte(it["tipo"] or "—", 34)),
                         W(corte(ntxt, 120)) if dentro else E(corte(ntxt, cap(34))), E(quem)])
        gasto += 0.35
        tab = d.tabela(["Item", "Processo", "Relator(a)", "Tipo", "Assunto", "Papel no recorte"], rows, ["5%", "15%", "13%", "13%", "35%", "19%"]).replace('class="tt"', 'class="tt cmp"')
        resto = len(its_p) - len(rows)
        blocos += leg + tab + (f'<p style="font-size:10pt;color:{d.CINZA};margin:.02in 0 .06in">+ {plural(resto, "item", "itens")} da pauta, {"em geral " if n_rec_p else ""}fora do recorte, não mostrados (pauta completa no link acima).</p>' if resto else "")
        avail -= gasto + (0.3 if resto else 0)
    if pk:
        n_k = max(1, min(len(pk), 5, int((avail - 0.85) / 0.45) if its_p else 6))
        rows = []
        for p in pk[:n_k]:
            i = p["i"]; r, k = rot(i); rel = canon(i["relator"] or "") or (i["relator"] or "").strip(" ,;") or "não identificado"
            na = p.get("na_pauta")
            rows.append([f"<b>{fmtd(i['data'])}</b> · {E(sess(i))}, item {E(str(i['item'])[:10])}", E(prazos.chave(i["processo"]) or (i["processo"] or "").strip() or "não informado na ata"), W(corte(limpa(i["assunto"]), 90)),
                         f'<span class="pill abt">{E(r)}</span> <a href="{link_item(i)}">▶</a>', W(nomed(rel)), ("na pauta: item " + E(na["item"])) if na else ("não está nesta pauta" if PA else "pauta não localizada")])
        tab2 = d.tabela(["Última sessão", "Processo", "Assunto", "Situação", "Relator(a)", "Na próxima pauta?"], rows, ["21%", "13%", "24%", "14%", "16%", "12%"]).replace('class="tt"', 'class="tt cmp"')
        blocos += f'<h3 class="sm">Itens do recorte sem decisão posterior localizada na base (podem voltar à pauta) <span class="est2">inferência</span></h3>{tab2}'
        avail -= 0.85 + n_k * 0.45
    elif not its_p:
        blocos += f'<p>Sem pauta publicada e sem item do recorte parado em vista, retirada ou adiamento nos últimos {JANELA_ABERTO} anos: não há matéria do cliente prevista para a próxima reunião na base até {fmtd(ULT)}.</p>'
        avail -= 0.6
    # evidência que preenche a página: as últimas movimentações do recorte (decisão, vista, retirada), com quem divergiu
    n_r = min(8, int((avail - 0.8) / 0.5))
    if n_r >= 3:
        rc = recentes(ctx["its"], n_r)
        rows = []
        for i in rc:
            r, k = rot(i); rel = canon(i["relator"] or "") or (i["relator"] or "").strip(" ,;") or "não identificado"
            dis = dissidentes(i)
            rows.append([f"<b>{fmtd(i['data'])}</b> · {E(sess(i))}, item {E(str(i['item'])[:10])} <a href='{link_item(i)}'>▶</a>", W(corte(limpa(i["assunto"]), 90)), E(r), W(nomed(rel)), W("; ".join(dis[:2])) if dis else "—"])
        if rows:
            tab3 = d.tabela(["Sessão e item", "Assunto", "Resultado", "Relator(a)", "Divergiu, vencido ou vista"], rows, ["22%", "30%", "13%", "17%", "18%"]).replace('class="tt"', 'class="tt cmp"')
            blocos += f'<h3 class="sm">Últimas movimentações do recorte na base (da mais recente à mais antiga)</h3>{tab3}'
    rod = (f"Recorte: {E(corte(EMP.get('recorte_rotulo') or 'entidade como parte', 80))}. Papel lido do interessado e do assunto; só a pauta oficial define o que será votado. Sem decisão posterior = a base não tem decisão da mesma matéria até {fmtd(ULT)}"
           + (f"; {plural(ctx['n_parados_antigos'], 'item mais antigo', 'itens mais antigos')} ({JANELA_ABERTO}+ anos) não listados." if ctx["n_parados_antigos"] else "."))
    n_rec_t = (f"{n_rec_p} de {len(its_p)} itens da pauta são do recorte" if its_p else "pauta ainda não publicada" if PX else "sem reunião futura")
    return d.tecnica("02 · Pauta", f"Pauta publicada e itens do cliente: {n_rec_t}" if its_p else f"Pauta e itens do cliente: {n_rec_t}; o que pode voltar à pauta", blocos, AG, rod)


def pag_precedentes(ctx):
    cols = BOARD; ncol = len(cols)
    def cab(n):
        m = next((x for x in MAND if x["diretor"] == n and (x.get("fim_legal") or x.get("fim") or "9") >= HOJE.isoformat()), {})
        cargo = re.sub(r"\s*\([^)]*\)|;.*", "", m.get("cargo") or "")
        return f'<th>{E(n)}' + ("" if "substitut" in (n + cargo).lower() else f"<small>{E(cargo)}</small>") + "</th>"
    corpo = ""; usados = set(); n_prec = 0
    for fo, precs in ctx["precs"]:
        cs = [(i, t) for i, t in precs if i["id"] not in usados][:ctx["n_por_foco"]]
        if not cs: continue
        cs = sorted(cs, key=lambda x: (x[0]["data"][:10], x[0]["id"]), reverse=True)
        usados |= {i["id"] for i, _ in cs}; n_prec += len(cs)
        n_s = sum(1 for _, t in cs if t == "setorial")
        corpo += f'<tr class="gh"><td colspan="{ncol + 3}">Para {E(fo["rot"])}: {E(corte(fo["txt"], 70))} ({plural(len(cs), "caso semelhante", "casos semelhantes")}' + (f"; {n_s} precedente setorial: mesmo tema, outra parte" if n_s else "") + ")</td></tr>"
        for i, tipo in cs:
            r, k = rot(i)
            vs = {v["diretor"]: v for v in VOT_ITEM.get(i["id"], [])}
            cel = ""
            for n in cols:
                v = vs.get(n); lb = voto_lbl(v) if v else "—"
                cls = " r" if v and v["b"] == "relatou" else (" x" if v and (v["b"] == "divergiu" or v["rel_vencida"]) else "")
                cel += f'<td class="v{cls}">{E(lb)}</td>'
            rel = canon(i["relator"] or "") or (i["relator"] or "").strip(" ,;") or "não identificado"
            ctxs = ""
            if tipo == "setorial": ctxs = "precedente setorial"
            elif MODO_SETOR:
                pp = papel(i["interessado"], i["assunto"], i["resumo"])
                ctxs = (f"{NOME_EMP} é parte" if pp == "parte" else f"{NOME_EMP} nomeada" if pp == "nomeada" else f"par: {par_do_setor(i['interessado'], i['assunto'])}" if pp == "par" else "")
            corpo += (f'<tr><td><b>{fmtd(i["data"])}</b> · {E(sess(i))}, item {E(str(i["item"])[:12])} <a href="{link_item(i)}">▶</a><span class="mt">{E(corte(limpa(i["assunto"]), cap(33, 9.5)))}'
                      + (f" · {E(ctxs)}" if ctxs else "") + f'</span></td><td>{E(r)}</td><td style="font-size:9.5pt">{E(nomed(rel) if rel != "não identificado" else rel)}</td>{cel}</tr>')
    cab_h = f'<tr><th style="width:31%">Caso (data, sessão, item e assunto)</th><th style="width:10%">Resultado</th><th style="width:17%">Relator(a)</th>{"".join(cab(n) for n in cols)}</tr>'
    tab = f'<table class="vm">{cab_h}{corpo}</table>'
    cand = []
    for fo, precs in ctx["precs"]:
        for i, _ in precs:
            if i["id"] in {x[0]["id"] for x in cand}: continue
            f_ = fala(i)
            if f_: cand.append((i, f_))
    fal = sorted(cand, key=lambda x: (x[1]["quem"] not in BOARD, [-ord(ch) for ch in x[0]["data"][:10]]))[:ctx["n_falas"]]
    qs = ""
    for i, f_ in fal:
        qs += f'<div class="it"><b class="q">{fmtd(i["data"])} · {E(sess(i))}, item {E(str(i["item"])[:12])}: {E(nomed(f_["quem"]))}, {E(f_["voto"].lower())}</b><p><i>«{E(corte(f_["texto"], 125))}»</i> <a href="{f_["link"]}">▶ minuto</a></p></div>'
    quotes = f'<h3 class="sm">O que a diretoria disse nos precedentes (legenda automática, trecho literal)</h3><div class="qa2">{qs}</div>' if qs else ""
    rod = ("Voto lido da análise de cada reunião; «acompanhou» vem da proclamação do item, sem fala própria. Caso = item decidido do recorte (mesmo tema e entidade) ou, se faltarem, «precedente setorial». «—» = não votou ou ainda não era diretor. Lilás: divergência ou voto vencido.")
    tit = f"Precedentes: {plural(n_prec, 'caso semelhante decidido', 'casos semelhantes decididos')} e o voto de cada diretor de hoje" if n_prec else "Precedentes: nenhum caso semelhante decidido localizado para os itens em foco"
    return d.tecnica("03 · Precedentes", tit, tab + quotes, AG, rod), n_prec


def pag_entendimento(ctx):
    pool = ctx["pool"]; npool = len(pool)
    anos = sorted({i["data"][:4] for i in pool})[-6:]
    cont = {a: collections.Counter(DF.classe(i["resultado"]) for i in pool if i["data"][:4] == a) for a in anos}
    tot = {a: sum(cont[a].values()) for a in anos}
    divs = {a: sum(1 for i in pool if i["data"][:4] == a and any(v["b"] == "divergiu" or (v["b"] == "relatou" and v["rel_vencida"]) for v in VOT_ITEM.get(i["id"], []))) for a in anos}
    rec = {a: sum(1 for i in ctx["its"] if i["data"][:4] == a and DF.eh_decisao(i["resultado"])) for a in anos}
    ped = lambda a: cont[a]["provido"] + cont[a]["negado"]
    linhas = [("Decisões no tema", lambda a: tot[a], "")]  # linhas sem nenhum caso no período ficam de fora (nada de linha toda zerada)
    if any(ped(a) for a in anos):
        linhas += [("Pedidos e recursos: providos", lambda a: f"{cont[a]['provido']} de {ped(a)}" if ped(a) else "—", ""), ("Pedidos e recursos: negados", lambda a: f"{cont[a]['negado']} de {ped(a)}" if ped(a) else "—", "")]
    if any(cont[a]["unan"] + cont[a]["maioria"] for a in anos): linhas.append(("Aprovados (norma, edital ou ato)", lambda a: cont[a]["unan"] + cont[a]["maioria"], ""))
    if any(cont[a]["rejeit"] for a in anos): linhas.append(("Propostas rejeitadas", lambda a: cont[a]["rejeit"], ""))
    linhas += [("Com voto divergente ou vencido", lambda a: f"{divs[a]} de {tot[a]}" if tot[a] else "—", ""), ("Do recorte do cliente (decididos)", lambda a: rec[a], "n")]
    tabela = (f'<table class="cmpt"><tr><th style="width:34%">Decisões do tema na agência, por ano (n)</th>' + "".join(f"<th>{a}</th>" for a in anos) + "</tr>"
              + "".join(f'<tr><td>{t}</td>' + "".join(f'<td class="{cls}">{f(a)}</td>' for a in anos) + "</tr>" for t, f, cls in linhas) + "</table>") if anos else ""
    nb = " (n baixo)" if npool < 20 else ""
    todos_pares, fin = ctx["pares_todos"], ctx["pares"]
    pst = lambda cab, txt: f'<div class="pst"><b>{cab}</b><span class="est2">inferência</span><span>{txt}</span></div>'
    if npool < NMIN_PARES:
        corpo_pares = f'<div class="pst"><b>Possível mudança de entendimento: n insuficiente</b><span>{plural(npool, "decisão comparável", "decisões comparáveis")} no tema desde {mm_aaaa(ctx["pool_desde"])}{nb}; a busca de pares com desfecho oposto exige pelo menos {NMIN_PARES}.</span></div>'
    elif not fin:
        corpo_pares = pst("Possível mudança de entendimento", f"0 pares com desfecho oposto e assunto parecido em menos de 24 meses entre {plural(npool, 'decisão comparável', 'decisões comparáveis')} do tema desde {mm_aaaa(ctx['pool_desde'])}{nb}.")
    else:
        corpo_pares = pst("Possível mudança de entendimento", f"{plural(len(fin), 'par', 'pares')} com desfecho oposto em menos de 24 meses, em {plural(npool, 'decisão comparável', 'decisões comparáveis')} do tema desde {mm_aaaa(ctx['pool_desde'])}{nb}. Cada decisão entra em um par só; os fatos podem diferir: leia as duas ementas.")
        for p in fin[:ctx["n_pares"]]:
            a, b = p["a"], p["b"]
            def lado(i):
                r, k = rot(i); rel = canon(i["relator"] or "") or (i["relator"] or "").strip(" ,;") or "não identificado"
                f_ = fala(i)
                q = f'<i>«{E(corte(f_["texto"], 100))}»</i> <a href="{f_["link"]}">▶ minuto</a>' if f_ else f'<a href="{link_item(i)}">▶ ver no vídeo</a>'
                return (f'<b class="k">{fmtd(i["data"])} · {E(sess(i))}, item {E(str(i["item"])[:10])}: {E(r)}</b>{E(corte(limpa(i["assunto"]), 95))}'
                        f'<span class="cz">relator(a): {E(nomed(rel))} · {q}</span>')
            va, vb = votantes(a), votantes(b)
            so_a, so_b = sorted(va - vb), sorted(vb - va)
            comp = (f"Votantes: {len(va & vb)} de {len(va | vb)} nos dois" + (f"; só no 1º: {nomed(so_a[0])}" + (f" e mais {len(so_a) - 1}" if len(so_a) > 1 else "") if so_a else "") + (f"; só no 2º: {nomed(so_b[0])}" + (f" e mais {len(so_b) - 1}" if len(so_b) > 1 else "") if so_b else "")) if va and vb else "Votantes: não registrados em um dos casos"
            liga = {2: "ambos do recorte do cliente", 1: "um deles é do recorte do cliente", 0: "precedente setorial (tema do cliente, outras partes)"}[p["ev"]]
            corpo_pares += f'<div class="par"><div>{lado(a)}</div><div>{lado(b)}<span class="cz">{E(comp)} · {liga}</span></div></div>'
    div = ctx["divs"]; blocos_div = ""
    if npool < NMIN_PARES or not fin:  # sem pares: as últimas decisões do tema, com quem divergiu (a evidência que a busca de pares usaria)
        n_u = max(0, min(7, int((4.75 - (0.3 + 0.25 * len(linhas)) - 0.45 - 0.65) / 0.4)))
        if n_u >= 2:
            rows = []
            for i in recentes(pool, n_u):
                r, k = rot(i); rel = canon(i["relator"] or "") or (i["relator"] or "").strip(" ,;") or "não identificado"
                dis = dissidentes(i)
                rows.append([f"<b>{fmtd(i['data'])}</b> · {E(sess(i))}, item {E(str(i['item'])[:10])} <a href='{link_item(i)}'>▶</a>", W(corte(limpa(i["assunto"]), 90)), E(r), W(nomed(rel)), W("; ".join(dis[:2])) if dis else "—"])
            blocos_div = ('<h3 class="sm">Últimas decisões do tema na agência (da mais recente à mais antiga)</h3>'
                          + d.tabela(["Sessão e item", "Assunto", "Resultado", "Relator(a)", "Divergiu, vencido ou vista"], rows, ["22%", "30%", "13%", "17%", "18%"]).replace('class="tt"', 'class="tt cmp"'))
            div = []
    if div and ctx["n_divs"]:
        rows = []
        for i, nomes in div[:ctx["n_divs"]]:
            r, k = rot(i)
            rows.append([f"<b>{fmtd(i['data'])}</b> · {E(sess(i))}, item {E(str(i['item'])[:10])} <a href='{link_item(i)}'>▶</a>", W(corte(limpa(i["assunto"]), 90)), E(r), W(", ".join(nomed(n) for n in nomes[:2]))])
        tab2 = d.tabela(["Sessão e item", "Assunto", "Resultado", "Divergiu ou vencido"], rows, ["20%", "40%", "12%", "28%"]).replace('class="tt"', 'class="tt cmp"')
        blocos_div = f'<h3 class="sm">Onde a diretoria se dividiu no tema (mais recentes primeiro)</h3>{tab2}'
    rod = (f"Tema: {E(corte(EMP.get('recorte_rotulo') or 'recorte do cliente', 70))}, em toda a agência desde {mm_aaaa(ctx['pool_desde'])}. Só decisões com desfecho claro (retirada, adiamento e vista ficam de fora). "
           "Par = assunto parecido, desfecho oposto em menos de 24 meses, casos diferentes: inferência, não prova de mudança de entendimento.")
    tit = ("Mudança de entendimento: " + (f"{plural(len(fin), 'par possível', 'pares possíveis')} no tema" if (npool >= NMIN_PARES and fin) else "sem par com n suficiente" if npool < NMIN_PARES else "nenhum par com desfecho oposto no tema"))
    return d.tecnica("04 · Mudança de entendimento", tit, tabela + corpo_pares + blocos_div, AG, rod)


def pag_voto(ctx):
    st = ctx["st"]; temas = ctx["temas_foco"]
    nome_t = " e ".join(rtema(t) for t in temas) or "tema do cliente"
    rows = []
    for n in BOARD:
        s = st.get(n)
        m = next((x for x in MAND if x["diretor"] == n and (x.get("fim_legal") or x.get("fim") or "9") >= HOJE.isoformat()), {})
        cargo = re.sub(r"\s*\([^)]*\)|;.*", "", m.get("cargo") or "")
        nm = f"<b>{E(n)}</b>" + ("" if "substitut" in (n + cargo).lower() else f" <span style='color:{d.CINZA};font-size:9.5pt'>{E(cargo)}</span>")  # o nome de substituto já diz o cargo
        if not s or s["n"] == 0:
            rows.append([nm, "0", "—", "—", "—", "—", "—", f"sem voto no tema: vale o padrão geral ({PRIOR:.0%})"]); continue
        nb = s["base_pos"]
        obs = W("amostra insuficiente (n < 5)") if nb < 5 else ("n baixo (< 20)" if nb < 20 else "n ≥ 20")
        rows.append([nm, str(s["n"]), str(s["relatou"]), f"{s['acomp_dec']} de {nb}" if nb else "—", str(s["div_dec"]) if nb else "—", str(s["vista"]), f"{100 * s['p']:.0f}%".replace(".", ","), obs])
    tab = d.tabela(["Diretor(a)", "Votos no tema", "Relatou", "Acompanhou (decididos)", "Divergiu ou vencido", "Vista", "Estimativa de acompanhar", "Amostra"], rows,
                   ["26%", "9%", "8%", "14%", "11%", "6%", "12%", "14%"]).replace('class="tt"', 'class="tt cmp"')
    ac, nt, un = ctx["bt"]
    bt = (f'<div class="bt2"><div><b>{ac} de {nt}</b><span>acertos da regra «unânime se a estimativa conjunta passa de 50%», de {mm_aaaa(ctx["teste"][0])} a {mm_aaaa(ctx["teste"][1])} (backtest, n={nt}{"; n baixo" if nt < 20 else ""})</span></div>'
          f'<div><b>{un} de {nt}</b><span>decisões do teste sem voto divergente: a regra trivial «sempre unânime» acertaria o mesmo número</span></div>'
          f'<div><b>{ctx["div_tema"][0]} de {ctx["div_tema"][1]}</b><span>decisões do tema com voto divergente ou vencido nos últimos 3 anos (n={ctx["div_tema"][1]})</span></div></div>') if nt else (f'<p>Backtest: n insuficiente (0 decisões do tema com relator e votos entre {mm_aaaa(ctx["teste"][0])} e {mm_aaaa(ctx["teste"][1])}).</p>')
    foc = ""
    if ctx["prev"]:
        r2 = []
        for fo, rel, tema, pu, pdv, nv in ctx["prev"]:
            r2.append([f"<b>{E(corte(fo['rot'], 38))}</b>", E(corte(fo["txt"], cap(38))), W(nomed(rel) if rel else "relator não identificado"), f"{100 * pdv:.0f}%".replace(".", ","), f"{nv}"])
        foc = (f'<h3 class="sm">Chance de pelo menos um voto divergente nos itens em foco <span class="est2">inferência</span></h3>'
               + d.tabela(["Item em foco", "Assunto", "Relator(a)", "Divergência provável", "Votantes"], r2, ["22%", "37%", "19%", "14%", "8%"]).replace('class="tt"', 'class="tt cmp"'))
    rod = (f"Inferência, não promessa: estimativa = (acompanhou + {PESO} × {PRIOR:.2f}) ÷ (decididos + {PESO}); {PRIOR:.0%} = taxa geral de acompanhar o relator. Votos em itens decididos do tema, {mm_aaaa(ctx['janela'][0])} a {mm_aaaa(ctx['janela'][1])}; "
           f"vista, retirada e adiamento não são decisão. Divergência provável = ao menos um voto divergente entre os diretores de hoje, menos o relator.")
    tit = f"Como cada diretor vota em {nome_t}: n por diretor e teste da regra"
    return d.tecnica("05 · Como cada diretor vota", tit, f'<div class="pst"><b>Tema da pauta: {E(nome_t)}</b><span class="est2">inferência</span><span>votos em toda a agência, nos 3 anos até {fmtd(ULT)}</span></div>' + tab + bt + foc, AG, rod)


def pag_cobertura(ctx):
    nv, na, nt, ns = _videos()
    its = ctx["its"]
    leg = d.legenda_visual((nv, f"vídeos de diretoria no canal desde {DESDE_TXT}"), [(na, "analisados, item a item"), (nt, "com texto, ainda sem análise"), (ns, "sem texto (sem legenda ou aguardando transcrição do áudio)")],
                           [f"{_n_sessoes()} sessões (datas distintas) de {DESDE_TXT} a {mm_aaaa(ULT)}", "atualizado até " + fmtd(ULT), ("n baixo: " + plural(len(its), "item", "itens") + " no recorte") if len(its) < 20 else f"{len(its)} itens no recorte"])
    q = (QL.resumo(AG) or "taxa da conferência cega não disponível para esta agência").replace("**", "").replace("→ ", "")
    lac = "".join(f"<li><b>{a} parcial:</b> a agência publicou ≈{v['por_data']:.0f} clipes por data (um por item) e {v['n_sem']} ainda não foram lidos; os itens de {a} estão subcontados.</li>" for a, v in LAC.items())
    falta = [f"<li><b>Base:</b> a 1ª sessão lida é de {fmtd(INI_BASE)} e a última, de {fmtd(ULT)}; nada antes ou depois disso está nestas contagens.</li>"]
    sem_reg = ctx["sem_registro"]
    if sem_reg:
        falta.append(f"<li><b>Reuniões do calendário oficial já realizadas e sem registro na base:</b> {', '.join(fmtdm(x['data']) + ' (' + E(rotulo_reuniao(x)) + ')' for x in sem_reg[:6])}{'…' if len(sem_reg) > 6 else ''}. Ficam fora de precedentes e contagens até a legenda ser lida.</li>")
    reun_fut = [x for x in CAL if x["data"] >= HOJE.isoformat()]
    if not CAL:
        falta.append(f"<li><b>Calendário oficial:</b> não localizado em {E(FONTE_CAL)} até {fmtd(COLETA or HOJE)}.</li>")
    else:
        ult_cal = max(x["data"] for x in CAL)
        falta.append(f"<li><b>Calendário oficial:</b> {len(CAL)} datas de {fmtd(min(x['data'] for x in CAL))} a {fmtd(ult_cal)} ({E(FONTE_CAL)}" + (f", coleta de {fmtd(COLETA)}" if COLETA else "") + ")" + (f"; depois de {fmtd(ult_cal)}: não localizado até {fmtd(COLETA or HOJE)}." if ult_cal < (HOJE + datetime.timedelta(days=45)).isoformat() else ".") + "</li>")
    pj = ctx["prox"]
    falta.append(f"<li><b>Pauta:</b> " + (f"a de {fmtd(pj['data'])} " + ("publicada" if ctx["pauta"] else f"não localizada em {E(FONTE_CAL)} até {fmtd(COLETA or HOJE)}") + f"; {plural(ctx['n_pautas_ok'], 'pauta lida', 'pautas lidas')} no total." if pj else "sem reunião futura no calendário.") + "</li>")
    falta.append(f"<li><b>Fora da base:</b> itens sigilosos, circuitos deliberativos e votos escritos completos (SEI) não estão nos vídeos; {plural(ns, 'vídeo', 'vídeos')} sem texto.</li>")
    corpo = (leg + f'<div class="qa2"><div class="it"><b class="q">Conferência cega (amostra de itens lida por um 2º leitor)</b><p>{E(q)}. Mede a consistência entre dois leitores da mesma legenda, não a verdade absoluta.</p></div>'
             f'<div class="it"><b class="q">Previsões e pares</b><p>Inferências, com n, backtest e rótulo; não substituem a publicação oficial nem orientação jurídica. A legenda do YouTube é automática: nomes, números e valores podem estar errados.</p></div></div>'
             f'<h3 class="sm">O que não está coberto</h3><ul class="arr">{lac}{"".join(falta)}</ul>')
    rod = f"Recorte: {E(EMP.get('recorte_rotulo') or 'entidade como parte')}; {len(its)} itens no recorte (n). Fontes públicas: vídeos oficiais, pautas e calendário da agência."
    return d.tecnica("06 · Cobertura", "Cobertura: até onde vai a base e o que falta", corpo, AG, rod)


# ------------------------------------------------------------------ montagem
def main(P):
    global TEMA_REC
    P = P.rstrip("/")
    _init(P); _css()
    its = recorte(); ids_rec = {i["id"] for i in its}
    TEMA_REC = [t for t, _ in collections.Counter(t for i in its for t in ITEM_TEMAS.get(i["id"], [])[:1] if not PROC.search(t)).most_common(1)]  # tema de conteúdo mais frequente do recorte
    # calendário e próxima reunião
    fut = [x for x in CAL if x["data"] >= HOJE.isoformat() and not x["_circ"]]
    PX = fut[0] if fut else None
    PA = pauta_de(PX) if PX else None
    its_p = []
    if PA:
        for k, it in enumerate(itens_pauta(PA)):
            it["_k"] = k; it["_papel"] = papel(it["interessado"], it["assunto"]); its_p.append(it)
        for it in its_p:
            if str(it["item"]) in [str(x) for x in EMP.get("itens_acompanhar", [])] and it["_papel"] not in NO_RECORTE: it["_papel"] = "parte"  # acompanhado a pedido do cliente
    # itens parados e se estão na próxima pauta
    lim_j = (HOJE - datetime.timedelta(days=JANELA_ABERTO * 365)).isoformat()
    pk_todos = parados(its)
    pk = [p for p in pk_todos if p["i"]["data"][:10] >= lim_j]
    for p in pk:
        i = p["i"]
        p["na_pauta"] = next((it for it in its_p if (prazos.chave(it["processo"]) and prazos.chave(it["processo"]) == prazos.chave(i["processo"]))
                              or RG.mesma_materia(i, {"assunto": it["assunto"], "processo": it["processo"], "interessado": it["interessado"]})), None)
    # matérias em foco: itens da pauta no recorte, depois os parados, depois os decididos mais recentes (referência)
    focos = []
    for it in sorted([x for x in its_p if x["_papel"] in NO_RECORTE], key=lambda x: x["_k"]):
        focos.append({"kind": "pauta", "txt": it["assunto"], "rot": f"item {it['item']} da pauta de {fmtdm(PX['data'])}", "relator": canon(it["relator"]) or it["relator"], "item": None, "proc": it["processo"]})
    for p in pk:
        i = p["i"]
        if any(p.get("na_pauta") and p["na_pauta"]["assunto"] == f_["txt"] for f_ in focos): continue
        focos.append({"kind": "aberto", "txt": limpa(i["assunto"]), "rot": f"{sess(i)}, item {str(i['item'])[:10]} ({fmtdm(i['data'])}/{i['data'][2:4]})", "relator": canon(i["relator"] or "") or (i["relator"] or "").strip(" ,;"), "item": i, "proc": i["processo"]})
    if len(focos) < 2:
        for i in sorted([x for x in its if DF.eh_decisao(x["resultado"])], key=lambda x: (x["data"], x["id"]), reverse=True):
            if len(focos) >= 2: break
            focos.append({"kind": "recente", "txt": limpa(i["assunto"]), "rot": f"decisão de {fmtdm(i['data'])}/{i['data'][2:4]}, {sess(i)}", "relator": canon(i["relator"] or "") or (i["relator"] or "").strip(" ,;"), "item": i, "proc": i["processo"]})
    focos = focos[:N_FOCO]
    n_por_foco = min(5, max(2, 6 // max(1, len(focos))))  # orçamento da página: no máximo 6 casos na matriz
    precs = [(f_, precedentes(f_, ids_rec, n=n_por_foco)) for f_ in focos]
    # tema para previsão: os temas das matérias em foco (ou, sem foco, o tema mais frequente do recorte)
    ct = collections.Counter()
    for f_, pr in precs:
        for t in temas_do_foco(f_, pr): ct[t] += 1
    if not ct: ct.update(TEMA_REC)
    temas_foco = [t for t, _ in ct.most_common(1)]
    ate = ULT; desde3 = (dt(ULT) - datetime.timedelta(days=3 * 365)).isoformat()
    st = stats(temas_foco, desde3, ate) if temas_foco else {}
    teste = (f"{int(ULT[:4]) - 1}-01-01", ULT)
    bt = backtest(temas_foco, *teste) if temas_foco else (0, 0, 0)
    ids_t = {iid for iid, ts in ITEM_TEMAS.items() if set(ts) & set(temas_foco)}
    dec_t = [ALL_ID[i] for i in ids_t if i in ALL_ID and ALL_ID[i]["data"][:10] >= desde3 and DF.eh_decisao(ALL_ID[i]["resultado"]) and not d.eh_bloco(ALL_ID[i])]
    div_t = sum(1 for i in dec_t if any(v["b"] == "divergiu" or (v["b"] == "relatou" and v["rel_vencida"]) for v in VOT_ITEM.get(i["id"], [])))
    prev = []
    for f_, pr in precs:
        ts = temas_do_foco(f_, pr)
        tema = ts[0] if ts else (temas_foco[0] if temas_foco else None)
        s_t = stats([tema], desde3, ate) if tema else st
        rel = canon(f_["relator"] or "") or (f_["relator"] or None)
        pu, pdv, nv = previsao_item(rel if rel in BOARD else None, s_t)
        prev.append((f_, rel, tema, pu, pdv, nv))
    # mudança de entendimento: pool do tema, em toda a agência
    pool_desde = f"{int(ULT[:4]) - 6}-01-01"
    pool = pool_tema(pool_desde)
    pares_todos, pares_fin = pares(pool, ids_rec) if len(pool) >= NMIN_PARES else ([], [])
    divs = divergencias(pool)
    # notas «O que observar» (skill notas-ao-cliente): só fatos que existem, no máximo 4, por urgência
    notas = []
    n_rec_pauta = sum(1 for x in its_p if x["_papel"] in NO_RECORTE)
    if PX and (transmissao(PX)[1] is False or n_rec_pauta):  # a nota só entra se acrescenta algo ao que a página já mostra (sem transmissão, ou item do cliente na pauta)
        tx, tv = transmissao(PX)
        pauta_t = (f'pauta publicada com {plural(len(its_p), "item", "itens")}' + (f", {sum(1 for x in its_p if x['_papel'] in NO_RECORTE)} do recorte" if its_p else "")) if PA else f"pauta não localizada em {E(FONTE_CAL)} até {fmtd(COLETA or HOJE)}"
        notas.append((PX["data"], "", f"<b>{fmtd(PX['data'])}</b> · próxima reunião oficial ({E(str(PX.get('formato') or 'formato não informado'))}; {E(tx)}); {pauta_t}." + (" Sem transmissão: o resultado só aparece na ata." if tv is False else "")))
    elif not PX: notas.append(("9", "", f"Próxima reunião oficial: não localizada no calendário oficial ({E(FONTE_CAL)}) até {fmtd(COLETA or HOJE)}."))
    por_rel = collections.OrderedDict()
    for p in pk[:3]:
        rel = canon(p["i"]["relator"] or ""); m = next((x for x in MAND if rel and x["diretor"] == rel), None)
        fim = str((m or {}).get("saida") or (m or {}).get("fim_real") or (m or {}).get("fim_legal") or "")[:10]
        if m and fim and fim < HOJE.isoformat(): por_rel.setdefault((rel, "saiu", fim), []).append(sess(p["i"]))
        elif m and fim and fim <= (HOJE + datetime.timedelta(days=120)).isoformat() and not str(m.get("situacao") or "").startswith("substitut"): por_rel.setdefault((rel, "termina", fim), []).append(sess(p["i"]))
    for (rel, kind, fim), ss in por_rel.items():
        if kind == "saiu": notas.append((fim, "", f"O relator do item parado de {E(' e '.join(dict.fromkeys(ss)))}, {E(nomed(rel))}, já não integra a diretoria (mandato até {fmtd(fim)}); ao voltar, o item pode mudar de relator."))
        else: notas.append((fim, "", f"O mandato do relator de um item parado ({E(rel)}) termina em <b>{fmtd(fim)}</b>; se o item voltar depois, pode mudar de relator."))
    if pk:
        notas.append(("9", "", f"{plural(len(pk), 'item do recorte está', 'itens do recorte estão')} sem decisão posterior na base (vista, retirada ou adiamento); {'um deles já está na pauta' if any(p.get('na_pauta') for p in pk) else 'nenhum está na próxima pauta' if PA else 'a pauta que dirá se voltam ainda não foi localizada'}."))
    sem_reg = [x for x in CAL if x["data"] < HOJE.isoformat() and not x["_circ"] and not na_base(x["data"]) and x["data"] > (dt(ULT) - datetime.timedelta(days=0)).isoformat()]
    sem_reg_all = [x for x in CAL if x["data"] < HOJE.isoformat() and not x["_circ"] and not na_base(x["data"])]
    if sem_reg:
        notas.append((sem_reg[0]["data"], "", f"A base vai até {fmtd(ULT)}: {plural(len(sem_reg), 'reunião oficial já realizada', 'reuniões oficiais já realizadas')} depois disso ({', '.join(fmtdm(x['data']) for x in sem_reg[:3])}) ainda sem registro na base."))
    notas.sort(key=lambda x: x[0])
    notas = notas[:3]
    ult_cal = max((x["data"] for x in CAL), default=None)
    tem_fech = any(x.get("fechamento_pauta") for x in CAL if x["data"] >= HOJE.isoformat())
    n_fut = len([x for x in CAL if x["data"] >= HOJE.isoformat()])
    ctx = {"its": its, "prox": PX, "pauta": PA, "its_pauta": its_p, "parados": pk, "n_parados_antigos": len(pk_todos) - len(pk), "notas": [("", "", t) for _, _, t in notas], "tem_fech": tem_fech,
           "n_futuras": 3 if n_fut >= 3 else 4, "n_passadas": 2 if n_fut >= 3 else 3 if n_fut == 2 else 4, "gap_cal": ult_cal, "lim_pauta": 8 if pk else 11, "lim_parados": 5 if its_p else 6, "precs": precs, "n_por_foco": n_por_foco, "n_falas": 2,
           "pool": pool, "pool_desde": pool_desde, "pares_todos": pares_todos, "pares": pares_fin, "n_pares": 2, "divs": divs, "n_divs": 6 if not pares_fin else 2 if len(pares_fin) == 1 else 0,
           "st": st, "temas_foco": temas_foco, "bt": bt, "teste": teste, "janela": (desde3, ate), "prev": prev, "div_tema": (div_t, len(dec_t)),
           "sem_registro": sem_reg_all, "n_pautas_ok": sum(1 for p in PAUTAS if p.get("itens"))}
    # capa
    SETOR = EMP.get("setor") or d.SETOR_AG.get(AG) or ""
    KIT = d.kit(SETOR); foto = EMP.get("foto_capa") if EMP.get("foto_capa") and os.path.exists(EMP["foto_capa"]) else KIT["capa"]
    exemplo = "Exemplo com dados públicos" if ("_prospeccao" in P or EMP.get("demo")) else "Dados públicos e processos do cliente"
    if PX: k1 = (fmtdm(PX["data"]), f"próxima reunião oficial ({rotulo_reuniao(PX)}; {transmissao(PX)[0].split(' (')[0]})")
    else: k1 = ("sem data", f"reunião futura não localizada em {FONTE_CAL} até {fmtd(COLETA or HOJE)}")
    if PA: k2 = (f"{sum(1 for x in its_p if x['_papel'] in NO_RECORTE)} de {len(its_p)}", f"itens da pauta de {fmtdm(PX['data'])} são do recorte do cliente")
    else: k2 = ("sem pauta", f"pauta de {fmtdm(PX['data'])} não localizada até {fmtd(COLETA or HOJE)}" if PX else "sem reunião futura no calendário")
    pg_prec, n_prec = pag_precedentes(ctx)
    k3 = (n_prec, "casos semelhantes decididos, com o voto de cada diretor")
    k4 = (f"{bt[0]} de {bt[1]}", "acertos da previsão de unanimidade em " + f"{teste[0][:4]}–{teste[1][:4]} (backtest, inferência)") if bt[1] else ("n baixo", "sem base para teste da previsão no tema (inferência)")
    S = [d.capa(foto, EMP.get("foco", "50% 55%"), f"Agenda e inteligência comparativa · {NAG}", "Agenda e Inteligência Comparativa", f"{NOME_EMP} · o que vem na pauta e como a diretoria decidiu casos parecidos",
                f"{exemplo} · reuniões públicas da diretoria de {DESDE_TXT} a {fmtd(ULT)} · emitido em {HOJE:%d/%m/%Y} · previsões e possíveis mudanças de entendimento são inferências",
                [k1, k2, k3, k4], logo_cliente=EMP.get("logo"))]
    S.append(pag_agenda(ctx)); S.append(pag_pauta(ctx)); S.append(pg_prec)
    S.append(pag_entendimento(ctx)); S.append(pag_voto(ctx)); S.append(pag_cobertura(ctx))
    out = f"{P}/agenda_comparativa"
    d.documento(S, f"Agenda e inteligência comparativa: {NOME_EMP}", out)
    print(out + ".pdf", len(S), "páginas", os.path.getsize(out + ".pdf") // 1024, "KB")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
