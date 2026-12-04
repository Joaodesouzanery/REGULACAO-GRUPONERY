"""Dados do Boletim mensal do pacote «cliente completo» (docs/PACOTE_CLIENTE_SPEC.md, 04/12/2026). Biblioteca sem argv: o gerador de páginas é pipeline/boletim.py.
Agnóstico de agência; nenhum número fixo (tudo vem da base, de mandatos.json, de calendario.json e de pautas/).
Funções:
  empresas(its)                  → ({empresa: [item,...]}, {ente: n}) lidas do campo «interessado» (órgãos e associações vão para o 2º dict; sem sustentação oral nem nome de pessoa)
  proximas_reunioes(ag, D, ate)  → reuniões do calendário oficial depois de uma data (circuito deliberativo fora), com a pauta publicada quando houver
  pauta_tem(pauta, item)         → número do item da pauta publicada que trata do mesmo processo (None se não consta)
  diretoria(ag, mes, hoje)       → cadeiras, vagas, entradas e saídas do mês e mandatos que vencem em até 120 dias (a partir de pacote_mandatos)"""
import os, re, json, datetime, collections
import pacote_mandatos as PM, prazos

ld = lambda p, x: json.load(open(p, encoding="utf-8")) if os.path.exists(p) else x

# ------------------------------------------------------------------ empresas em pauta
_SUPER = re.compile(r"Superintend[eê]ncia[^;(]*(?:\([^)]*\))?|\bS[A-Z]{2,3}(?:\s*/\s*S[A-Z]{2,3})*\b(?=\s*(?:[;,)(]|e\b|$|/))", re.U)  # «Superintendência de X (SIM)», «SGM, STR e STD», «SCL/SGM»
_ORG = re.compile(r"^(?:ANEEL|ANP\b|ANTT|ANTAQ|ANM\b|ANATEL|Anatel|ANA\b|ANSN|NSN|CCEE|ONS\b|Operador Nacional|MME|Minist[ée]rio|TCU|Tribunal|CADE|Susep|SUSEP|Conselho|Procuradoria|Diretoria|[ÁA]rea t[ée]cnica|PPSA|EPE|BNDES|diversos|itens de bloco)", re.I)
_ASSOC = re.compile(r"^(?:ABRADEE|Abradee|ABRADEMP|ABSOLAR|Absolar|ABEE\w*|ABIAPE|ABRACE|Abrace|Abrate|ABRATE|ABIMAQ|ABRAGE\w*|Conexis|INFRACOP|IBP\b|Firjan|FIRJAN|Fecombust|CNseg|FenSeg|ATEG[ÁA]S|Associa[cç][aã]o|Sindicat|Federa[cç][aã]o|Confedera[cç][aã]o|C[âa]mara|Instituto)", re.I)
_LISTA = re.compile(r"\b(?:distribuidoras|transmissoras|geradoras|transportadoras|concession[aá]rias|comercializadoras|empresas)\b[^();]{0,60}\(((?:[^()]|\([^()]*\))*)\)", re.I)
_UF = re.compile(r"^[A-Z]{2}$")
_INTERNO = re.compile(r"^(?:ANEEL|ANP|Diretoria|Procuradoria|[ÁA]rea t[ée]cnica|diversos|itens de bloco)\b", re.I)
_FRAGMENTO = re.compile(r"^(?:Hospital|Produ[cç][aã]o|Bolsa|Balc[aã]o|Energia S\.A\.|Produ[cç][aã]o S\.A\.|Gom|Explora[cç][aã]o|Concession[aá]rias?\b.*|Participa[cç][õo]es em Petr[óo]leo Ltda\.|EMR|Locações de Geradores)$|(?:/|-)[A-Z]{2}$", re.I)


def _nome(p):
    """Nome da empresa de um pedaço do interessado: sigla em maiúsculas entre parênteses substitui a razão social; os demais parênteses (pessoa, contrato, localidade) saem."""
    p = re.sub(r":.*$", "", p.strip(" ;:,"))  # «Abradee: Fulano de Tal»: o que vem depois dos dois-pontos é pessoa (LGPD)
    m = re.match(r"^(.+?)\s*\(\s*([A-ZÀ-Ú][\wÀ-ú&-]{1,20})\s*\)\s*$", p)
    if m and len(m.group(1).split()) >= 2 and (m.group(2).isupper() or len(m.group(1).split()) >= 4 or re.search(r"\b(?:S\.?A\.?|Ltda\.?)$", m.group(1))): p = m.group(2)
    p = re.sub(r"\s*\([^()]*(?:\)|$)", "", p)
    p = re.sub(r"^\s*(?:interessad[oa]s?|requerentes?|recorrentes?)\s*:\s*", "", p, flags=re.I)
    p = re.sub(r"\s+", " ", p).strip(" ;:,/")
    return p + ("." if re.search(r"\b(?:S\.A|S\.?A)$", p) and not p.endswith(".") else "")


def empresas(its):
    """({empresa: [item, ...]}, {ente: n}). O campo «interessado» é texto livre da análise: sustentações orais (quem só falou na sessão), superintendências, nomes de pessoas e
    coletivos sem nome («distribuidoras», «agentes regulados») ficam de fora; órgãos públicos e associações vão para o 2º dicionário (nunca como empresa em pauta)."""
    emp, entes = collections.OrderedDict(), collections.Counter()
    for i in its:
        t = i["interessado"] or ""
        if not t.strip(): continue
        t = re.sub(r"\(\s*sustenta[^)]*\)", "", t, flags=re.I)                          # «(sustentações orais)» depois de uma lista
        t = re.sub(r"[;,]?\s*(?:com )?sustenta[cç](?:[aã]o|[oõ]es)\b[^;]*", "", t, flags=re.I)  # «sustentações orais: REDE (Fulano), ABSOLAR (Fulana)»
        t = re.sub(r"\b(?:requerimento original|apoio ao pleito)\b", "", t, flags=re.I)
        t = _SUPER.sub("", t)
        listas = [m.group(1) for m in _LISTA.finditer(t)]                                  # «distribuidoras pré-selecionadas (CEMIG, COPEL…)»: as da lista são as partes
        t = _LISTA.sub("", t)
        pedacos = []
        for bloco in re.split(r";", t) + listas:
            bloco = re.sub(r"^\s*(?:interessad[oa]s?|requerentes?|recorrentes?)\s*:\s*", "", bloco, flags=re.I).strip()
            bloco = re.sub(r"\s+e\s+[a-zà-ú][\wà-ú-]*\s*$", "", bloco)                    # «ONS e cinco» (o coletivo foi retirado)
            if not bloco or re.match(r"[a-zà-ú]", bloco): continue                          # bloco que começa em minúscula é coletivo («centrais geradoras…», «revendedores…»)
            for p1 in re.split(r",(?![^()]*\))(?!\s*(?:\d|e\s|[A-Z]?\d))", bloco):
                for p2 in re.split(r"\s+e\s+(?=[A-ZÁÉÍÓÚ])(?![^()]*\))", p1):
                    pedacos.append(p2)
        vistos = set()
        for p in pedacos:
            n = _nome(p)
            n = re.sub(r"\)+$", "", n) if n.count(")") > n.count("(") else n
            if not n or len(n) < 3 or _UF.match(n) or re.match(r"^S[A-Z]{2,3}$", n) or re.search(r"\b(?:LT|SE) ?\d|\bkV\b|n[ãa]o identificad|^(?:One|Two|Three|Four|Five)\b|^BM-", n) or re.fullmatch(r"[\d\s,.eE]+", n) or re.match(r"[a-zà-ú]", n) or n.lower() in vistos: continue
            vistos.add(n.lower())
            if _INTERNO.search(n) or _FRAGMENTO.search(n): continue
            if _ORG.search(n) or _ASSOC.search(n): entes[n] += 1; continue
            if re.search(r"\b(?:bloco|campo de|despacho|contrato de concess|UTE\b|usina)\b", n, re.I) and not re.search(r"\b(?:S\.A|Ltda|SPE)\b", n): continue
            emp.setdefault(n, []).append(i)
    return emp, dict(entes)


# ------------------------------------------------------------------ calendário e pauta
def proximas_reunioes(ag, D, ate, n=3):
    """Reuniões do calendário oficial (data > ate), em ordem de data, sem circuito deliberativo (não há sessão nem vídeo). Cada uma ganha «_pauta» (dict da pauta publicada ou None)."""
    cal = ld(f"{D}/calendario.json", [])
    out = []
    for x in sorted(cal, key=lambda x: x.get("data", "")):
        if not re.match(r"\d{4}-\d{2}-\d{2}$", x.get("data") or "") or x["data"] <= ate: continue
        if re.search(r"circuito|CPDO", f"{x.get('formato') or ''} {x.get('reuniao') or ''}", re.I): continue
        x = dict(x); x["_pauta"] = pauta_da(D, x)
        out.append(x)
    return out[:n], [x for x in cal if re.match(r"\d{4}-\d{2}-\d{2}$", x.get("data") or "") and x["data"] > ate]


def pauta_da(D, x):
    """Pauta publicada (data/<ag>/pautas/<n>.json) da reunião do calendário, com itens; None se não há."""
    cands = []
    for f in [f"{D}/pautas/{re.sub(r'[^0-9]', '', str(x.get('reuniao') or ''))}.json"] if re.search(r"\d", str(x.get("reuniao") or "")) else []:
        p = ld(f, None)
        if p and str(p.get("data") or "")[:10] == x["data"]: cands.append(p)
    if not cands:
        import glob
        for f in glob.glob(f"{D}/pautas/*.json"):
            p = ld(f, None)
            if p and isinstance(p, dict) and str(p.get("data") or "")[:10] == x["data"] and p.get("itens"): cands.append(p)
    return next((p for p in cands if p.get("itens")), None)


def itens_da_pauta(p):
    """[(nº, processo, assunto)] da pauta publicada (contagem e busca por processo)."""
    its = p.get("itens") if p else None
    if isinstance(its, int): return []  # pautas antigas gravam só a contagem
    return [(str(x.get("item") or ""), x.get("processo") or "", x.get("assunto") or "") for x in (its or [])]


def pauta_tem(p, item):
    """Número do item da pauta publicada (p) com o mesmo processo do item da base; None se não consta. Só compara número de processo (nada de palavra parecida)."""
    k = prazos.chave(item["processo"] if "processo" in item.keys() else "")
    if not k or not p: return None
    return next((n for n, proc, _a in itens_da_pauta(p) if prazos.chave(proc) == k), None)


# ------------------------------------------------------------------ diretoria
def diretoria(ag, mes, hoje=None):
    """Cadeiras e mandatos para o boletim. Devolve dict:
    cadeiras  [{cadeira, atual: ocupante em exercício ou None, titular: ocupante titular ou None, vaga_desde, ex_titular}], na ordem Diretoria-Geral primeiro;
    entradas / saidas: ocupações que começaram / terminaram no mês; vencem: titulares cujo mandato legal termina em até 120 dias depois do mês."""
    hoje = hoje or datetime.date.today()
    ini = PM.dt(mes); fim = PM.dt(f"{mes}", fim=True)
    lim = fim + datetime.timedelta(days=120)
    cads = PM.cadeiras(ag, hoje)
    out, ent, sai, venc = [], [], [], []
    for cd in cads:
        oc = cd["ocupantes"]
        vivos = [o for o in oc if not o.get("saida") and (PM.dt(o.get("posse") or o.get("inicio")) or datetime.date(1900, 1, 1)) <= hoje and not o.get("_anterior")]
        tit = next((o for o in vivos if (o.get("tipo") or "titular").lower().startswith("tit")), None)
        sub = next((o for o in vivos if o is not tit), None)
        out.append({"cadeira": cd["cadeira"], "titular": tit, "substituto": sub, "vaga_desde": cd.get("_vaga_desde"), "ocupantes": oc})
        for o in oc:
            a, b = PM.dt(o.get("posse") or o.get("inicio")), PM.dt(o.get("saida"))
            if a and ini <= a <= fim and not o.get("_anterior"): ent.append((cd["cadeira"], o))
            if b and ini <= b <= fim and not o.get("_anterior"): sai.append((cd["cadeira"], o))
        if tit and tit.get("fim_legal") and fim < PM.dt(tit["fim_legal"]) <= lim: venc.append((cd["cadeira"], tit))
    return {"cadeiras": out, "entradas": ent, "saidas": sai, "vencem": venc}


# ------------------------------------------------------------------ prazo de retorno de vista (histórico da base)
def retorno_vista(c, ate, desde="2023-12-01"):
    """Histórico da base: dias entre o 1º pedido de vista de um processo e a primeira decisão posterior do MESMO processo (número de processo igual, desfecho.eh_decisao).
    Só vistas desde `desde` (a legenda de anos antigos erra mais o número do processo). Devolve {"n": processos com vista e decisão depois, "dias": [..], "mediana", "q1", "q3", "sem_decisao": processos com vista ainda sem decisão na base}. Base para a leitura «inferência» do boletim."""
    import statistics, desfecho as DF
    rs = [r for r in c.execute("select i.id, i.processo, i.resultado, i.assunto, substr(r.data,1,10) data from itens i join reunioes r on r.id=i.reuniao_id where r.data<=? order by r.data, i.id", (ate + "-31",))]
    por = collections.defaultdict(list)
    for r in rs:
        k = prazos.chave(r["processo"])
        if k: por[k].append(r)
    dias, sem = [], 0
    for k, lst in por.items():
        v = next((r for r in lst if DF.classe(r["resultado"]) == "vista"), None)
        if not v or v["data"] < desde: continue
        d1 = next((r for r in lst if r["data"] > v["data"] and DF.eh_decisao(r["resultado"]) and not re.match(r"\s*bloco", r["assunto"] or "", re.I)), None)
        if d1: dias.append((datetime.date.fromisoformat(d1["data"]) - datetime.date.fromisoformat(v["data"])).days)
        else: sem += 1
    out = {"n": len(dias), "dias": sorted(dias), "sem_decisao": sem}
    if len(dias) >= 3:
        q = statistics.quantiles(dias, n=4, method="inclusive")
        out.update(mediana=statistics.median(dias), q1=q[0], q3=q[2])
    return out
