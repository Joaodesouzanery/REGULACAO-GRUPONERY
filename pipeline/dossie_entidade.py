"""Dossiê de uma ENTIDADE/EMPRESA num tema da agência (ex.: ONS em transmissão na ANEEL), para prospecção completa (não demo).
Uso: python3 pipeline/dossie_entidade.py <ag> "<regex entidade>" "<regex tema>" "<título>" --marca iris|circle|nery [--desde 2018-01-01] [--slug ons]
Seções: capa · diretoria atual (foto, mandato, minibio, formação) · processos por tema e ano · decisões relevantes com voto de cada diretor
e fala no minuto · como cada diretor atual vota · prazos · o que não está coberto. Regras: skill relatorio-escritorio. Saída fora do git."""
import sys, os, re, json, glob, datetime, collections, statistics, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import previsao, mapa_tema, prazos, design as d, dossie_regras as RG, desfecho as DF, qualidade_lib as QL
num = lambda n: f"{n}ª" if str(n).isdigit() else re.sub(r"Reuni[aã]o P[uú]blica Ordin[aá]ria( da Diretoria)?( da ANEEL)?( de)?", "RPO", re.sub(r"Reuni[aã]o P[uú]blica Extraordin[aá]ria( da Diretoria)?( de)?", "RPE", str(n)))
E = d.E
arg = lambda k, x=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else x
AG, RXE, RXT, TIT = sys.argv[1].lower(), re.compile(sys.argv[2]), RG.tema_rx(sys.argv[3]), sys.argv[4]  # «SE <Letra>» (subestação) só em maiúsculas: o «se» reflexivo não casa
FOCO = re.compile(arg("--foco"), re.I) if arg("--foco") else None  # dossiê de SETOR: o item entra se o foco (ex.: GLP) está no interessado ou no assunto (só no resumo = menção de passagem: fora)
MODO_SETOR = bool(arg("--destaque"))
d.MARCA = arg("--marca") or sys.exit("Informe --marca (pergunte ao usuário).")
DESDE = arg("--desde", "2018-01-01"); EXC = re.compile(arg("--excluir"), re.I) if arg("--excluir") else None; D = "data" if AG == "antt" else f"data/{AG}"
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip("-")
OUT = f"clientes/_prospeccao/{arg('--slug') or slug(TIT)}"; os.makedirs(OUT, exist_ok=True)
NOME_ARQ = ("DEMO_" + (arg("--slug") or slug(TIT)).upper().replace("-", "_")) if "--demo" in sys.argv else "dossie"  # --demo: DEMO_AXIA, DEMO_ONS, DEMO_COPA_ENERGIA (só no nome do arquivo)
fmtd = lambda s: datetime.date.fromisoformat(str(s)[:10]).strftime("%d/%m/%Y") if s and len(str(s)) >= 10 else (s or "—")
def corte(t, n):
    """Corta no fim de frase (se houver uma depois de 60% do limite) ou de palavra; nunca deixa «;» solto nem parêntese aberto
    (se o corte cai dentro de um parêntese, recua até antes dele) e fecha o que sobrar."""
    t = t or ""
    if len(t) <= n: return t
    a = t[:n]; m = max(a.rfind(". "), a.rfind("; "))
    a = a[:m + 1] if m >= n * 0.6 else a.rsplit(" ", 1)[0].rstrip(",;:( ") + "…"
    if a.count("(") > a.count(")"):  # corte dentro de parêntese
        k = a.rfind("(")
        if k >= n * 0.4: a = a[:k].rstrip(" ,;:") + "…"
    a = re.sub(r"[;,:]\s*(?=\)|…|$)", "", a)
    return a + ")" * max(0, a.count("(") - a.count(")"))
def corte_res(t, n):
    """Corta o resultado preservando a cláusula «vencido…» (quem ficou vencido é o que o leitor mais precisa ver)."""
    t = t or ""
    if len(t) <= n: return t
    m = re.search(r"[^;]*\bvencid[^;.]*", t)
    cl = m.group(0).strip(" ;,") if m else ""
    c0 = corte(t, max(40, n - len(cl) - 3)) if cl else corte(t, n)
    if cl and cl not in c0: c0 = (c0 + " " if c0.endswith("…") else c0.rstrip(" ;,") + "; ") + cl  # corte no meio da frase mantém as reticências
    return c0
def corte_a(t, n):
    """Corte do assunto. Dossiê de setor: o trecho que casa o foco (ex.: GLP) nunca fica de fora do corte."""
    c0 = corte(t, n)
    if FOCO and t and FOCO.search(t) and not FOCO.search(c0):
        m = FOCO.search(t); a = max(t.rfind(",", 0, m.start()), t.rfind(";", 0, m.start()), t.rfind(" e ", 0, m.start()), t.rfind("(", 0, m.start()))
        sn = t[max(a, m.start() - 70) + 1:m.end() + 70].strip(" ,;")
        sn = sn.rsplit(" ", 1)[0] if len(sn) > 60 and m.end() + 70 < len(t) else sn
        for _ in range(max(0, sn.count(")") - sn.count("("))): _k = sn.rfind(")"); sn = sn[:_k] + sn[_k + 1:]  # o «(» que abria esse parêntese ficou no trecho cortado
        c0 = corte(t, max(40, n - len(sn) - 4)).rstrip(" …") + "… " + sn + ("…" if m.end() + 70 < len(t) else "")
    return c0
pct = lambda x: f"{x:.0f}".replace(".", ",")
_limpa1 = lambda t: re.sub(r"\s*\((?:(?:[A-ZÁÉÍÓÚÂÊÔÃÕ][a-záéíóúâêôãõç]+|de|da|do|dos|das)\.?\s){1,5}[A-ZÁÉÍÓÚÂÊÔÃÕ][a-záéíóúâêôãõç]+\)", "", _limpa(t))
limpa = lambda t: _ex_um(_limpa1(t))
_limpa = lambda t: re.sub(r";?\s*[^;]*\b(sustenta[cç][aã]o|advogad|representante legal)\b[^;]*", "", re.sub(r"sustenta[cç][aã]o oral[^.;)]*", "sustentação oral da interessada", re.sub(r"\s*\((legenda|inferido|grafia)[^)]*\)", "", t or ""), flags=re.I), flags=re.I).replace("(?)", "").strip(" ;")
_pre = lambda s: re.sub(r"[;,]?\s*\(?\s*(sustenta[cç][aã]o oral|advogad[oa]s?|representante legal)\b[^;)]*\)?", "", s or "", flags=re.I)
_orig_limpa = _limpa
_limpa0 = lambda s: _orig_limpa(_pre(s))
_limpa = lambda t: re.sub(r"[,;]?\s*\(?atribui[cç][aã]o prov[aá]vel\)?", "", re.sub(r"\b(de|do|da)\s+[A-ZÁÉÍÓÚ][a-záéíóúç]+\s+\((S[A-Z]{2,4})\)", r"da área técnica (\2)", _limpa0(t)))
c = previsao.conn(AG); KIT = d.kit(d.SETOR_AG.get(AG, "energia"))
_seg = lambda s: sum(int(float(x)) * 60 ** k for k, x in enumerate(reversed(str(s).split(":")))) if s not in (None, "") and re.match(r"^[\d:.]+$", str(s)) else None
def _janela(i):  # texto falado durante o item: do minuto do item até o próximo item da mesma reunião
    a = _seg(i["ts"])
    if a is None: return ""
    prox = [b for b in (_seg(r[0]) for r in c.execute("select ts from itens where reuniao_id=?", (i["reuniao_id"],))) if b is not None and b > a]
    return " ".join(r[0] for r in c.execute("select texto from trechos where video_id=? and t>=? and t<?", (i["video_id"], a, min(prox) if prox else a + 3600)))
CITA = {}
NOME_CITADA = arg("--nome")
DEB = re.compile(arg("--debate-entidade") or r"$^")  # nomes que contam como citação na discussão (ex.: só as transmissoras do grupo)
DEB_FORA = re.compile(r"receb[ií]ve|privatiza|\bCDE\b|cotas|conta covid|escassez|MP 1\.?212", re.I)
def citada_no_debate(i, RXE):
    """Entidade citada na fala (relator, área técnica, sustentação) sem constar como interessada: ≥2 menções de --debate-entidade fora de contexto financeiro (CDE, recebíveis, privatização)."""
    k = (i["id"], DEB.pattern)
    if k not in CITA:
        w = _janela(i); CITA[k] = sum(1 for m in DEB.finditer(w) if not DEB_FORA.search(w[max(0, m.start() - 120):m.end() + 120]))
    return CITA[k] >= 3
NCIT = lambda i: CITA.get((i["id"], DEB.pattern), 0)
_MENC_FALA = {}
def mencao(i):
    """Empresa em destaque nomeada na FALA durante o item (janela do item na transcrição): (n, minuto do 1º trecho, frase literal). Só com --debate-entidade."""
    if i["id"] not in _MENC_FALA:
        n, t0, fr = 0, None, ""
        if DEB.pattern != "$^":
            a = _seg(i["ts"])
            if a is not None:
                prox = [b for b in (_seg(r[0]) for r in c.execute("select ts from itens where reuniao_id=?", (i["reuniao_id"],))) if b is not None and b > a]
                for t, tx in c.execute("select t, texto from trechos where video_id=? and t>=? and t<? order by t", (i["video_id"], a, min(prox) if prox else a + 3600)):
                    for m in DEB.finditer(tx):
                        if DEB_FORA.search(tx[max(0, m.start() - 120):m.end() + 120]): continue
                        n += 1
                        if t0 is None: t0, fr = t, tx[max(0, m.start() - 70):m.end() + 70].strip()
        _MENC_FALA[i["id"]] = (n, t0, fr)
    return _MENC_FALA[i["id"]]
def papel_dest(i):
    """Dossiê de setor: papel da empresa em destaque no item — «parte», «nomeada no interessado», «citada no assunto/discussão/resumo» ou None (item do setor)."""
    if not globals().get("_dest"): return None
    it, a, r = i["interessado"] or "", i["assunto"] or "", i["resumo"] or ""
    if _dest.search(nucleo_int(it)): return "parte"
    if _dest.search(it): return "nomeada no campo interessado (não é parte)"
    if _dest.search(a): return "citada no assunto"
    n = mencao(i)[0]
    if n: return f"citada na discussão ({n} menç{'ão' if n == 1 else 'ões'} na fala)"
    if _dest.search(r): return "citada só no resumo (precedente; a parte é outra)"
    return None
def motivo(i):
    if i.get("_cit"):
        return f"citada {NCIT(i)} vezes na discussão" if NCIT(i) >= 3 else "nomeada no interessado, sem ser a parte principal" + (f"; {NCIT(i)} menç{'ão' if NCIT(i) == 1 else 'ões'} na discussão" if NCIT(i) else "")
    if not globals().get("_dest"): return "parte"
    pp = papel_dest(i)
    return f"a empresa em destaque é {pp}" if pp == "parte" else (f"a empresa em destaque: {pp}" if pp else "item do setor (a empresa em destaque não é nomeada)")
def _bal(t):
    """Tira «)» sem par (ex.: «Furnas Centrais Elétricas)» depois de limpar parênteses)."""
    o = []; n = 0
    for ch in t:
        if ch == "(": n += 1
        elif ch == ")":
            if n == 0: continue
            n -= 1
        o.append(ch)
    return "".join(o).strip()
def _suf_papel(i):
    nm = NOME_CITADA or "entidade"
    if i.get("_cit"): return f" ({nm} citada, não é interessada" + (f"; {NCIT(i)} menções na discussão)" if NCIT(i) >= 3 else ")")
    if not globals().get("_dest"): return f" ({nm} é parte)"
    pp = papel_dest(i)
    return f" ({nm} é parte)" if pp == "parte" else (f" ({nm}: {pp})" if pp else " (item do setor)")
intr = lambda i: _bal(limpa(re.sub(r"\(\s*\)", "", re.sub(r"[;,]\s*sustenta[cç][aã]o (?:oral )?de [^;)]*", "", sem_orgao(i["interessado"]), flags=re.I)))) + _suf_papel(i)
_NOME = r"[A-ZÁÉÍÓÚÂÊÔ][a-záéíóúâêôãõç]+(?:\s+(?:de|da|do|dos)?\s*[A-ZÁÉÍÓÚÂÊÔ][a-záéíóúâêôãõç]+)+"
TR = lambda s: "<i>trecho não exibido</i>" if re.search(r"conflito de interesse", s or "", re.I) else f"<i>«{E(corte(semnome(s), 80))}»</i>"
semnome = lambda s: "trecho não exibido" if re.search(r"conflito de interesse", s or "", re.I) else re.sub(r"\b(Dr|Dra|doutora?)\.?\s+" + _NOME, r"\1 […]", re.sub(_NOME + r"(?=,?\s+(?:pela|da|na)\s+sustenta)", "[…]", s or ""))
ORGAO = re.compile(r"^\s*(S[A-Z]{2,3}|SFT|SRT|SRG|SCT|STD|SGM|SEM|SRM|SFF|SFE|Procuradoria( Federal)?( junto à ANEEL)?|ANEEL|Diretoria|área técnica)(\s*/ANEEL)?\s*$", re.I)
_sem_afet = lambda t: ";".join(x for x in re.split(r";", t or "") if not re.search(r"\bafetad", x, re.I))
def sem_orgao(t):
    """Tira do campo interessado os órgãos da própria ANEEL (SFT, SRT, Procuradoria…): nunca são interessados."""
    return "; ".join(x.strip() for x in re.split(r";", t or "") if x.strip() and not ORGAO.match(x))
def nucleo_int(t):
    t = re.sub(r"[^;,()]*\(\s*sustenta[cç](?:[aã]o|[oõ]es)[^)]*\)", "", _sem_afet(t), flags=re.I)  # «Eletrobras (sustentação oral)»: só falou na sessão, não é parte
    t = re.sub(r"[;,]?\s*sustenta[cç](?:[aã]o|[oõ]es)[^;)]*", "", t, flags=re.I)
    t = re.sub(r"[;,]?\s*\b(distribuidoras|empresas|transmissoras|geradoras|agentes)\s+citad[oa]s?\s*:[^;]*|\(?\bapoio ao pleito\b\)?", "", t, flags=re.I)  # «distribuidoras citadas: Celesc, Eletronorte (apoio ao pleito)»: apoiam, não são parte
    # lista de empresas entre parênteses depois de um coletivo («transmissoras (Eletrobras, Chesf…)», «licitadas (inclui Eletronorte)»): são partes
    t = re.sub(r"((?:transmissoras|empresas|concession[aá]rias|geradoras|distribuidoras|agentes|recorrentes|requerentes|licitadas)[^();]{0,50})\(((?:[^()]|\([^()]*\))*)\)", r"\1, \2", t, flags=re.I)
    # sigla da própria razão social entre parênteses («Companhia Hidro Elétrica do São Francisco (Chesf)»): é a parte, não um ativo citado
    t = re.sub(r"((?:S\.?A\.?|Ltda\.?|Companhia|Centrais|El[eé]tric[ao]s?|Energia|Transmiss[aã]o|Francisco|Brasil)\s*)\(([A-Za-zÀ-ú][\w .-]{1,25})\)", r"\1 \2 ", t)
    t = re.sub(r"(?:^|;)[^;]*\bcitad[oa]s?\s*(?=;|$)", "", t, flags=re.I)  # «…; Furnas e TMT citadas», «Amazonas GT e CEEE-GT citadas»: citadas, não são parte
    while re.search(r"\([^()]*\)", t): t = re.sub(r"\([^()]*\)", "", t)
    return sem_orgao(t)
def filtrar(RXE, RXT, DESDE):
    _sem_rap = lambda i: re.sub(r"Relat[oó]rio de An[aá]lise de Perturba[cç][aã]o\s*(\(RAP\))?|\(RAP\)", "", " ".join(x or "" for x in (i["assunto"], i["resumo"])), flags=re.I)
    _entra = lambda i: (FOCO.search(f"{i['interessado']} {i['assunto']}") if FOCO else (RXE.search(i["interessado"] or i["assunto"] or "") or citada_no_debate(i, RXE)))  # setor: o foco (GLP) decide; sem foco: a entidade
    # o tema também lê o interessado («concessão de transmissão 10/2011; LT …; SE …»), mas sem nomes de empresa nem listas genéricas («Amazonas Geração e Transmissão», «geração, transmissão e distribuição»)
    _int_tema = lambda i: re.sub(r"gera[cç][aã]o,? (e )?transmiss[aã]o( e distribui[cç][aã]o)?|transmiss[aã]o e distribui[cç][aã]o|distribui[cç][aã]o e transmiss[aã]o", " ", i["interessado"] or "", flags=re.I)
    IT = [i for i in c.execute("select i.*, r.data, r.numero, r.video_id from itens i join reunioes r on r.id=i.reuniao_id where r.data>=? order by r.data, i.id", (DESDE,))
          if not re.search(r"\bdiversos\b|circuito deliberativo|^\s*bloco", f"{i['interessado']} {i['assunto']}", re.I) and RXT.search(_sem_rap(i) + " " + _int_tema(i))
          and not (EXC and EXC.search(f"{i['assunto']} {i['interessado']}")) and _entra(i)]
    nv = lambda i: len(list(c.execute("select 1 from votos where item_id=?", (i["id"],))))
    out = []
    for i in IT:  # mesma reunião gravada duas vezes (partes, duplicatas, data trocada em 1 dia): fica o item com mais votos
        di = datetime.date.fromisoformat(i["data"][:10]); ki = prazos.chave(i["processo"]); it_n = str(i["item"]).split()[-1]
        _w2 = lambda s: set(re.findall(r"\w{5,}", (s or "").lower()))
        dup = next((j for j in out if j["reuniao_id"] != i["reuniao_id"] and abs((datetime.date.fromisoformat(j["data"][:10]) - di).days) <= 2 and (str(j["item"]).split()[-1] == it_n or (ki and prazos.chave(j["processo"]) == ki)
                    or (len(_w2(j["assunto"]) | _w2(i["assunto"])) > 0 and len(_w2(j["assunto"]) & _w2(i["assunto"])) / len(_w2(j["assunto"]) | _w2(i["assunto"])) >= 0.6))), None)
        if not dup: out.append(i)
        elif nv(i) > nv(dup): out[out.index(dup)] = i
    out = [dict(i) for i in out]
    if FOCO: return sorted(out, key=lambda i: (i["data"], i["id"]))  # dossiê de setor: não há «parte × citada» por regex; o papel da empresa em destaque é visto à parte
    for i in out:  # parte só se a entidade está no núcleo do campo interessado (fora de sustentações, parênteses e «afetados»)
        if not RXE.search(nucleo_int(i["interessado"]) if i["interessado"] else (i["assunto"] or "")):
            i["_cit"] = True
            citada_no_debate(i, RXE)  # calcula NCIT de todo item «citada» (rodapé «citada ≥ 3 vezes» só onde for verdade)
    out = [i for i in out if not i.get("_cit") or RXE.search(i["assunto"] or "") or RXE.search(_sem_afet(i["interessado"]))]  # sem menção visível no assunto nem como citada no interessado: fora
    return sorted(out, key=lambda i: (i["data"], i["id"]))
IT = filtrar(RXE, RXT, DESDE)
X_RXE = re.compile(arg("--extra-entidade")) if arg("--extra-entidade") else None
IT2 = filtrar(X_RXE, RG.tema_rx(arg("--extra-tema") or sys.argv[3]), arg("--extra-desde", "2025-06-01")) if X_RXE else []
if not IT: sys.exit("nenhum item")
VOT = {i["id"]: list(c.execute("select * from votos where item_id=? order by eh_relator desc, id", (i["id"],))) for i in IT + IT2}
CL = {i["id"]: DF.classe(i["resultado"]) for i in IT + IT2}  # classe do resultado na PRÓPRIA sessão (só o campo resultado: o resumo e o voto do relator trazem palavras soltas que invertem o sentido)
pend = lambda i: CL[i["id"]] in DF.SEM_DECISAO  # vista, retirada, adiamento («sem maioria», «mantido em pauta») e «sem deliberação» NÃO são decisão
RESV = {i["id"]: i["resultado"] or "" for i in IT + IT2}
ALL = list(c.execute("select i.id, i.item, i.processo, i.assunto, i.interessado, i.resultado, i.relator_texto, r.data from itens i join reunioes r on r.id=i.reuniao_id where r.data>=? order by r.data, i.id", (DESDE,)))
def depois(i):
    """Decisão posterior da MESMA matéria (mesmo processo com dígito verificador ou mesmo nº de REH/CP/AP/AI/PA/Despacho); nunca outro assunto
    só porque as palavras se parecem. Procura em todas as sessões posteriores; vale a primeira que decidiu."""
    if not pend(i): return None
    ii = RG.ids_materia(i["assunto"])
    cand = [j for j in ALL if j["data"][:10] > i["data"][:10] and str(j["item"]).lower() != "bloco" and DF.eh_decisao(j["resultado"]) and RG.mesma_materia(i, j)]  # «Itens do bloco 9 a 57» agrega dezenas de matérias: não é a decisão de nenhuma
    return min(cand, key=lambda j: (j["data"][:10], -len(ii & RG.ids_materia(j["assunto"])), j["id"])) if cand else None
DEP = {i["id"]: depois(i) for i in IT + IT2}
def _funde(lst):
    """Um cartão por JULGAMENTO: itens que levam à mesma decisão posterior (ou, sem decisão, à mesma matéria ainda pendente) viram um só, o da 1ª sessão
    (ex.: CP 75/2020 em 04/04/2023 e 21/05/2024); as demais sessões ficam em MAIS[id] e saem das contagens."""
    gr = []
    for i in sorted(lst, key=lambda x: (x["data"], x["id"])):
        g = next((g for g in gr if (DEP[i["id"]] and DEP[g[0]["id"]] and DEP[i["id"]]["id"] == DEP[g[0]["id"]]["id"])
                  or (not DEP[i["id"]] and not DEP[g[0]["id"]] and pend(i) and pend(g[0]) and RG.mesma_materia(g[0], i))), None)
        if g: g.append(i)
        else: gr.append([i])
    return gr
_gr = _funde(IT); MAIS = {g[0]["id"]: g[1:] for g in _gr if len(g) > 1}; IT = [g[0] for g in _gr]
_gr2 = _funde(IT2); MAIS.update({g[0]["id"]: g[1:] for g in _gr2 if len(g) > 1}); IT2 = [g[0] for g in _gr2]
_ABS = {DEP[i["id"]]["id"] for i in IT if DEP[i["id"]]}
IT = [i for i in IT if i["id"] not in _ABS]  # a decisão posterior aparece no cartão da 1ª sessão («→ decidido depois, em …»), não em cartão próprio nem conta duas vezes
for _j in [DEP[i["id"]] for i in IT + IT2 if DEP[i["id"]]]:
    RESV.setdefault(_j["id"], _j["resultado"] or "")
    if _j["id"] not in VOT: VOT[_j["id"]] = list(c.execute("select * from votos where item_id=? order by eh_relator desc, id", (_j["id"],)))
FINALRES = {i["id"]: ((DEP[i["id"]]["resultado"] if DEP.get(i["id"]) else i["resultado"]) or "") for i in IT + IT2}  # resultado da situação final (decisão posterior, se houver)
CASO = {}  # resultado final do caso, por item (o da 1ª sessão e o da decisão posterior)
for _i in IT + IT2:
    CASO[_i["id"]] = FINALRES[_i["id"]]
    if DEP.get(_i["id"]): CASO[DEP[_i["id"]]["id"]] = FINALRES[_i["id"]]
FINAL = {i["id"]: DF.classe(FINALRES[i["id"]]) for i in IT + IT2}  # situação final de cada item (gráfico «Desfechos»: cada item conta uma vez)
NOMES_CONH = {r[0] for r in c.execute("select distinct diretor from votos")}
def _canon(t):
    """nome de pessoa escrito no texto → nome usado nas análises (pelo sobrenome)."""
    t = (t or "").strip(" .;,()")
    for n in sorted(NOMES_CONH, key=len, reverse=True):
        if n.lower() == t.lower() or (n.split()[-1].lower() in [w.lower() for w in re.findall(r"[\wÀ-ú]+", t)] and len(n.split()[-1]) > 3): return n
    return None
def autores_vv(i):
    """Quem apresentou voto-vista no caso (ata/relator_texto da 1ª sessão ou da decisão posterior; voto «voto-vista: …»)."""
    out = set(); j = DEP.get(i["id"])
    for x in [i] + ([j] if j else []):
        for m in re.finditer(r"voto[- ]vista(?: de| do| da|:)?\s*([A-ZÁÉÍÓÚÂÊÔ][\wÀ-ú]+(?: (?:d[aeo]s? )?[A-ZÁÉÍÓÚÂÊÔ][\wÀ-ú]+)*)", f"{x['relator_texto'] or ''} {x['resultado'] or ''}"):
            n = _canon(m.group(1)); n and out.add(n)
        for m in re.finditer(r"([A-ZÁÉÍÓÚÂÊÔ][\wÀ-ú]+(?: (?:d[aeo]s? )?[A-ZÁÉÍÓÚÂÊÔ][\wÀ-ú]+)*)\s*\(voto[- ]vista\)", x["relator_texto"] or ""):
            n = _canon(m.group(1)); n and out.add(n)
    for k in [i["id"]] + ([j["id"]] if j else []):
        for v in VOT.get(k, []):
            if (v["voto"] or "").lower().startswith("voto-vista"): out.add(v["diretor"])
    return out
def vista_conferida(i, v):
    """Autor da vista só vale se a ata/resultado o nomeia. A fala sem o nome de quem pede («eu solicito vistas…», com outro diretor citado na frase) NÃO confirma:
    o autor fica «não identificado na gravação» e a vista não é contada para nenhum diretor."""
    nm = [w for w in v["diretor"].split() if len(w) > 3]
    return any(re.search(w, i["resultado"] or "", re.I) for w in nm)
_NM = r"[A-ZÁÉÍÓÚÂÊÔ][\wÀ-ú]+(?: (?:d[aeo]s? )?[A-ZÁÉÍÓÚÂÊÔ][\wÀ-ú]+)*"
def vista_no_assunto(i):
    """Autores de vista nomeados no próprio assunto («retorno de vista de Pietro Mendes e Symone Araújo», «após pedido de vista de …»)."""
    out = set()
    for m in re.finditer(rf"(?:retorno de vista|pedido de vista|vista)\s+(?:de|do|da|dos)\s+({_NM}(?:,? e {_NM})*)", i["assunto"] or ""):
        for p_ in re.split(r",? e |, ", m.group(1)):
            n = _canon(p_); n and out.add(n)
    return out
def pediu_vista(i):
    """Diretores com autoria de vista CONFIRMADA no caso: voto «vista» conferido (ata ou fala com o nome) ou autor do voto-vista. Vista sem autor identificado não é de ninguém."""
    out = {v["diretor"] for v in VOT[i["id"]] if v["categoria"] == "vista" and "identific" not in v["diretor"] and vista_conferida(i, v)}
    return out | autores_vv(i) | vista_no_assunto(i)
AUT_VISTA = {i["id"]: pediu_vista(i) for i in IT + IT2}
_tem_vista = lambda i: bool(CL[i["id"]] == "vista" or any(v["categoria"] == "vista" for v in VOT[i["id"]]) or re.search(r"pedido de vista|vista (concedida|solicitada)|prazo de vista|(?<!voto-)(?<!voto )\bvistas? (de|do|da) ", i["resultado"] or "", re.I) or re.search(r"retorno de vista|ap[óo]s pedido de vista", i["assunto"] or "", re.I) or AUT_VISTA[i["id"]])
def votos_dir(nome):
    """Votos do diretor no recorte: itens da sessão + a decisão em sessão posterior (vencido/divergência no julgamento final conta);
    relatoria de item retirado de pauta não é decisão e não conta (docs/erros_documentos.md)."""
    out = []; _vis = set()
    for i in IT:
        _sess_div = False; _got = False
        for v in VOT[i["id"]]:
            if v["diretor"] != nome: continue
            if re.match(r"\s*retirad", i["resultado"] or "", re.I) and v["categoria"] in ("relator", "outro", "nao_votou"): continue
            out.append(v); _vis.add(v["id"]); _got = True; _sess_div = _sess_div or _div_regra(v)  # vencido, divergência, relator vencido ou voto-vista vencido na 1ª sessão
        j = DEP[i["id"]]
        if j:  # mesmo caso: a divergência na 1ª sessão e o «vencido» no julgamento final contam uma vez só; a mesma decisão posterior não conta duas vezes
            for v in VOT[j["id"]]:
                if v["diretor"] != nome or v["id"] in _vis or (_got and v["categoria"] in ("relator", "acompanha", "revisor_acompanha")): continue  # já votou na 1ª sessão: a repetição não conta; sem voto na 1ª sessão (ex.: relatora da decisão posterior), conta
                if _sess_div and _div_regra(v): continue
                out.append(v); _vis.add(v["id"])
    return out
def relator_ausente(nome):
    """Itens do recorte em que o diretor é o relator na ata mas está ausente (voto lido por outro diretor): sem linha de voto dele em `votos`, a relatoria não aparece em votos_dir."""
    return [i for i in IT if _canon(i["relator"] or "") == nome and not re.match(r"\s*retirad", i["resultado"] or "", re.I) and not any(v["diretor"] == nome for v in VOT[i["id"]])]
def _vv_vence(r):
    """o voto-vista prevaleceu? (resultado diz «nos termos do voto-vista» e não diz que ele foi vencido)"""
    r = (r or "").lower()
    return bool(re.search(r"voto-vista|voto vista|nos termos do voto|proposta alternativa|conforme o voto", r)) and not re.search(r"voto-vista[^.;]{0,40}vencid", r)
def _nomeado_vencido(v, r):
    """O resultado nomeia este diretor como vencido? Lê só a cláusula do «vencido(s)» (até «;»): nomes depois do termo, ou antes dele quando ele fecha a cláusula."""
    ws = [w.lower() for w in re.findall(r"[\wÀ-ú]+", v["diretor"]) if len(w) > 3]
    if not ws: return False
    for cl in re.split(r";", r or ""):
        for m in re.finditer(r"vencid[oa]s?", cl, re.I):
            depois_ = cl[m.end():m.end() + 90]; antes = cl[max(0, m.start() - 40):m.start()]
            alvo = depois_ if re.search(r"[A-ZÁÉÍÓÚ]", depois_[:60]) else antes
            if any(re.search(r"\b" + re.escape(w) + r"\b", alvo, re.I) for w in ws): return True
    return False
def _div_regra(v):
    """«Divergiu ou vencido»: voto vencido; divergência de quem perdeu; relator vencido e quem o acompanhou (a mesma regra para decididos na sessão e depois).
    Voto-vista vencedor, e quem o seguiu, NÃO é divergência."""
    r0 = CASO.get(v["item_id"]) or RESV.get(v["item_id"]) or ""; r = r0.lower(); cat = v["categoria"]
    if cat == "revisor_diverge" and any(x["categoria"] == "vencido" and x["diretor"] != v["diretor"] for x in VOT.get(v["item_id"], [])) and not any(x["categoria"] == "vencido" and x["diretor"] == v["diretor"] for x in VOT.get(v["item_id"], [])): return False  # voto-vista que prevaleceu (outro ficou vencido)
    if cat in ("revisor_diverge", "diverge") and _vv_vence(r): return False
    if DF.relator_vencido(r) and (v["eh_relator"] or cat == "relator" or cat == "acompanha"): return True  # relator vencido conta; quem o acompanhou perdeu junto
    if _nomeado_vencido(v, r0): return True  # o próprio resultado nomeia quem ficou vencido («vencidos Pietro Mendes e Symone Araújo»)
    return cat in ("vencido", "revisor_diverge", "diverge") or "vencid" in (v["voto"] or "").lower()
dec = [i for i in IT if FINAL[i["id"]] not in DF.SEM_DECISAO]  # itens com decisão (na sessão ou depois)
dec_dep = [i for i in dec if DEP.get(i["id"])]
def _div_item(i):
    j = DEP.get(i["id"]); rs = FINALRES[i["id"]]
    if DF.maioria_ou_vencido(rs) or DF.relator_vencido(rs): return True
    vs = VOT[j["id"]] if j else VOT[i["id"]]
    return any(v["categoria"] in ("vencido", "revisor_diverge", "diverge") for v in vs) and not _vv_vence(rs) or any(v["categoria"] == "vencido" for v in vs)
div = [i for i in dec if _div_item(i)]  # item com voto divergente/vencido, pela mesma regra nos decididos na sessão e nos decididos depois
vist = [i for i in IT if _tem_vista(i)]  # item com pedido de vista (voto «vista», «pedido de vista» no resultado ou voto-vista na decisão)
N_SESS = len(dec) - len(dec_dep)
N_PEND = len(IT) - len(dec)  # tudo o que não foi decidido (nem na sessão nem depois): itens = decididos + sem decisão
def res(i, n=260):
    """Resultado para exibição, já limpo e cortado em n caracteres, sempre com «→ decidido depois, em dd/mm/aaaa» e a cláusula «vencido…» inteiras."""
    j = DEP.get(i["id"]); mais = MAIS.get(i["id"], [])
    if j:
        h = re.sub(r"^pendente:?\s*", "", (i["resultado"] or "").split(";")[0])
        h = limpa(corte(h, 70)); cab = f"{h} → decidido depois, em {fmtd(j['data'])}: "
        return cab + corte_res(limpa(j["resultado"] or ""), max(60, n - len(cab)))
    vs = sorted(AUT_VISTA[i["id"]])
    r = i["resultado"] or ""
    _mais = MAIS.get(i["id"]) or []
    if CL[i["id"]] == "vista" and not vs and not re.search(r"\(([A-ZÁÉÍÓÚ][^)]+)\)|vista de [A-Z]", r): return f"pendente: pedido de vista (autoria da vista não confirmada pela ata); retorno não localizado na base até {fmtd(ULT)}; ainda sem decisão"
    if CL[i["id"]] == "retirado":
        if _mais:  # a matéria voltou à pauta em outra sessão e ficou sem decisão de novo: diz o que a ata registra
            _u = _mais[-1]; _ru = re.sub(r"^\s*retirad[oa] de pauta( pelo relator)?;?\s*", "", limpa(_u["resultado"] or ""), flags=re.I).strip()
            return f"retirado de pauta em {fmtd(i['data'])} e de novo em {fmtd(_u['data'])}" + (f" ({corte(_ru, 90)})" if _ru else "") + "; sem decisão da diretoria na base"
        return corte_res(limpa(r), n - 70) + " (sem decisão posterior identificada na base)"
    if CL[i["id"]] == "vista" and vs: return f"pendente, em vista de {', '.join(vs)}; retorno não localizado na base até {fmtd(ULT)}; ainda sem decisão"
    return corte_res(limpa(r), n)
ULT = c.execute("select max(data) from reunioes").fetchone()[0]
numr = lambda i: (f"RD {i['numero']}" if AG == "anp" and str(i["numero"]).isdigit() else f"{i['numero']}ª RPO {i['data'][:4]}" if str(i["numero"]).isdigit() else num(i["numero"]))  # ANP: reunião de diretoria (RD) nº; «RPO» é termo da ANEEL
GRUPOS = [("Operação do sistema, perturbações e resposta da demanda", r"perturba[cç][aã]o|blecaute|apag[aã]o|sandbox|resposta (da|de) demanda|acionamento intermediado"), ("Indisponibilidade e parcela variável", r"indisponib|parcela vari[aá]vel|\bPVI\b|desligament"), ("RAP, receitas e tarifas de transmissão", r"(?<!An[aá]lise de Perturba[cç][aã]o )(?<!Perturba[cç][aã]o \()\bRAP\b(?! \d+/\d{4})|receita anual|TUST|tarifa"),
          ("Recursos, penalidades e fiscalização", r"\bmulta|caducidade|auto de infra|penalid"),
          ("Outorgas, reforços e ampliações", r"refor[cç]o|amplia[cç]|outorga|autoriza|leil[aã]o|concess"), ("Acesso e conexão", r"acesso|conex|\bCUST\b|\bCCT\b"),
          ("Procedimentos de Rede e regulação", r"procedimentos de rede|subm[oó]dulo|regulament|resolu[cç][aã]o normativa|consulta p|audi[eê]ncia p"),
          ("Recursos, penalidades e fiscalização", r"recurso|multa|auto de infra|penalid|fiscaliza")]
SETOR = arg("--setor", "transmissão")
_dest = re.compile(arg("--destaque"), re.I) if arg("--destaque") else None
_dl = [i for i in IT if _dest and papel_dest(i)]
DEST_TXT = (f"<b>{arg('--destaque-nome', 'A entidade em destaque')}</b> aparece nominalmente em {len(_dl)} desses itens (tabela abaixo); nos demais, o item é do setor. ") if _dest else ""
if arg("--grupos"): GRUPOS = [tuple(x) for x in json.load(open(arg("--grupos")))]
OUTROS = f"Outros temas de {SETOR}"
grupo = lambda i: next((g for g, rx in GRUPOS if re.search(rx, i["assunto"] or "", re.I)), next((g for g, rx in GRUPOS if re.search(rx, f"{i['assunto']} {i['resumo']}", re.I)), OUTROS))  # assunto primeiro; resumo só se o assunto não casar
board, ult = previsao.colegiado_atual(c)
MAND = json.load(open(f"{D}/mandatos.json")) if os.path.exists(f"{D}/mandatos.json") else []
board = d.ordem_diretoria(board, MAND)
PV = {r[0]: (r[1], r[2]) for r in c.execute("select v.diretor, min(substr(r.data,1,10)), max(substr(r.data,1,10)) from votos v join itens i on i.id=v.item_id join reunioes r on r.id=i.reuniao_id group by v.diretor")}  # 1º e último voto de cada pessoa na base
FALTA_MAND = set()  # votantes sem entrada em mandatos.json (erro de nome entre análises e mandatos: docs/erros_documentos.md)
def nomed(n):
    """Nome da pessoa. Ex-diretor leva SEMPRE «(ex-diretor, AAAA–AAAA)» (cada página é lida sozinha); nome só com sobrenome («Saboia») sai com o nome completo."""
    if "identific" in n or n.startswith("não"): return n
    if n in board: return n
    m = [x for x in MAND if x["diretor"] == n]
    if not m:
        FALTA_MAND.add(n); return f"{n} (ex-diretor; votos na base de {PV[n][0][:4]} a {PV[n][1][:4]})" if n in PV and n not in board else n
    a = min([str(x.get("inicio") or "9999")[:4] for x in m] + ([PV[n][0][:4]] if n in PV else []))  # início = o mais antigo entre o mandato e o 1º voto na base
    b = max(str(x.get("fim_real") or x.get("saida") or x.get("fim_legal") or x.get("fim") or "")[:4] for x in m) or (PV[n][1][:4] if n in PV else "")
    fem = str(m[0].get("cargo", "")).startswith("Diretora")
    dg = any(re.match(r"Diretor[a]?-Geral$", str(x.get("cargo", "")).strip()) for x in m)
    nome = (m[0].get("nome_completo") or n) if len(n.split()) == 1 else n
    return f"{nome} (ex-{'diretora' if fem else 'Diretor-Geral' if dg else 'diretor'}, {a}–{b})"
def _ex_um(t):
    """Ex-diretor que as análises escrevem só pelo sobrenome («Saboia») sai com nome completo e período, como em nomed()."""
    t = re.sub(r"\bEfraim(?: Cruz)?\b(?!\s*\()", lambda m_: nomed("Efrain Cruz"), t or "")  # grafia das análises
    for x in MAND:
        n = x["diretor"]
        if " " in n or n in board or not x.get("nome_completo") or n not in t: continue
        t = re.sub(r"(?:" + re.escape(x["nome_completo"].split()[0]) + r" )?\b" + re.escape(n) + r"\b(?!\s*\(ex-)", lambda m: nomed(n), t)
    return t
import pdf_leve
pdf_leve.EX_ANOS = {n: m_.group(1) for n in {x["diretor"] for x in MAND} if " " in n and n not in board for m_ in [re.search(r"(\d{4}–\d{4})", nomed(n))] if m_}  # marca_ex (pdf_leve) também escreve o período
VAC = json.load(open(f"{D}/vacancias.json")) if os.path.exists(f"{D}/vacancias.json") else []
OMIT = re.compile(arg("--omitir-minibio"), re.I) if arg("--omitir-minibio") else None
_eh_sub = lambda n: any(x["diretor"] == n and "substitut" in (x.get("situacao", "") + x.get("cargo", "")).lower() for x in MAND)
N_SUB = sum(1 for n in board if _eh_sub(n)); N_TIT = len(board) - N_SUB
ini_base = c.execute("select min(data) from reunioes where data>=?", (DESDE,)).fetchone()[0]  # a base começa na 1ª reunião gravada, não no ano pedido
mm_aaaa = lambda s: f"{str(s)[5:7]}/{str(s)[:4]}"
DESDE_TXT = mm_aaaa(ini_base)
LAC = {a: v for a, v in QL.clipes_sem_analise(AG).items() if a >= str(ini_base)[:4]}  # anos com clipes por item ainda não lidos (lacuna real)
LAC_CURTO = (" (" + ", ".join(LAC) + " incompleto: clipes por item ainda não lidos)") if LAC else ""
_n_pend_v = sum(1 for i in vist if FINAL[i["id"]] in DF.SEM_DECISAO)
_n_ret = sum(1 for i in vist if re.search(r"retorno de vista|ap[óo]s pedido de vista", i["assunto"] or "", re.I) and CL[i["id"]] != "vista" and not any(v["categoria"] == "vista" for v in VOT[i["id"]]))
_MULTI = re.compile(r"diesel|gasolina|etanol|combust[ií]veis|querosene|asfalto|\bGNV\b|biodiesel|lubrificante|derivados|g[aá]s natural|produtos", re.I)
_n_multi = sum(1 for i in IT if MODO_SETOR and _MULTI.search(i["assunto"] or ""))  # dossiê de setor: itens em que o foco (ex.: GLP) é um entre vários produtos
S = [d.capa(KIT["capa"], "50% 55%", f"Dossiê completo · {d.NOME_AG.get(AG, AG.upper())}", TIT, arg("--subtitulo", "Diretoria, processos e decisões que afetam a entidade"),
            f"Reuniões públicas da diretoria de {DESDE_TXT} a {fmtd(ult)}{LAC_CURTO}. Só fontes públicas.",
            [(len(IT), (f"itens de {SETOR} desde {DESDE_TXT}" + (" (n pequeno" + (f"; em {_n_multi} o {SETOR} é um entre vários produtos" if _n_multi else "") + ")" if len(IT) < 40 else "")) if MODO_SETOR else "itens no tema desde " + DESDE_TXT),
             (f"{len(dec) - len(div)} de {len(dec)}", f"decididos sem voto divergente ({N_SESS} na sessão + {len(dec_dep)} depois); {N_PEND} sem decisão"),
             (f"{len(vist)} de {len(IT)}", "itens tiveram pedido de vista"), (f"{N_TIT} + {N_SUB}", f"{N_TIT} titulares + {N_SUB} substitut{'a' if N_SUB == 1 else 'os'} em exercício")], logo_cliente=arg("--logo"))]

# 1. diretoria atual
DIRIG = {n: next((x for x in (json.load(open(f)) for f in glob.glob(f"{D}/dirigentes/*.json")) if x.get("diretor") == n or x.get("nome_chave") == n), {}) for n in board}
DTA = {r["id"]: r["data"][:10] for r in ALL}  # data de cada item da base
ORIG = {}  # item (1ª sessão ou decisão posterior) -> item do recorte a que pertence
for _i in IT:
    ORIG[_i["id"]] = _i
    if DEP.get(_i["id"]): ORIG[DEP[_i["id"]]["id"]] = _i
ASTER = set()
def ficha(nome):
    """Cartão da diretoria atual: (foto, nome completo, cargo, linhas). Mandato conforme mandatos.json (nome completo e datas conferidos); incerteza vai com «*»."""
    p = DIRIG.get(nome, {}); hoje = datetime.date.today().isoformat()
    m = next((x for x in MAND if x["diretor"] == nome and (x.get("fim_legal") or x.get("fim") or "9") >= hoje), {})
    foto = p.get("foto") if p.get("foto") and os.path.exists(p["foto"]) else None
    fh = f'<div class="av" style="background-image:url({d.b64(foto)});width:1.05in;height:1.05in;border-radius:50%;background-size:cover;flex:none"></div>' if foto else '<div class="av ini">' + E("".join(w[0] for w in nome.split()[:2])) + "</div>"
    V = votos_dir(nome)
    sit = m.get("situacao") or p.get("status") or ""
    ato = str(m.get("ato_dou") or ""); fim = m.get("fim_legal") or m.get("fim") or p.get("fim")
    incerto = (not ato) or bool(re.search(r"segundo|n[ãa]o aberto|n[ãa]o localizad|conferir", ato + " " + str(m.get("observacoes", "")))) or bool(m.get("pendente")) or m.get("confianca", "alta") != "alta" or bool(m.get("verificar"))
    _ast = " *" if incerto else ""
    if incerto: ASTER.add(nome)
    if "substitut" in sit:
        _pt = re.match(r"(Portaria[^,;(]*)", ato)
        _m = (f"<b>Substitut{'a' if str(m.get('cargo', '')).startswith('Diretora') else 'o'}</b> desde {fmtd(m.get('inicio') or p.get('mandato_inicio'))}"
              + (f" ({E((_pt.group(1).strip() if _pt else corte(ato, 40)).replace('Portaria ANEEL', 'Portaria'))}" if ato else " (designação") + (f"; até {fmtd(fim)} ou nomeação do titular" if fim else "; até 180 dias ou posse do titular") + f"){_ast}")
    else:
        per = m.get("periodos") or []
        if len(per) >= 2 and per[0].get("de") and per[0].get("ate") and per[-1].get("de"):
            _m = f"<b>Mandato:</b> 1º mandato {fmtd(per[0]['de'])} a {fmtd(per[0]['ate'])}; recondução desde {fmtd(per[-1]['de'])} até {fmtd(fim)}{_ast}"
        elif m.get("posse") and m["posse"] != m.get("inicio"):
            _m = f"<b>Mandato:</b> {fmtd(m.get('inicio'))} a {fmtd(fim)} (posse {fmtd(m['posse'])}" + (f"; {E(corte(ato, 40))}" if ato else "") + f"){_ast}"
        else:
            _m = f"<b>Mandato:</b> {fmtd(m.get('inicio') or p.get('mandato_inicio'))} a {fmtd(fim)}{_ast}"
        if "data de fim" in str(m.get("verificar", "")) + ato or "não traz a data de fim" in ato: _m += " · fim não confirmado no DOU"
    n_cit = sum(1 for v in V if ORIG.get(v["item_id"], {}).get("_cit"))
    n_vv = sum(1 for i in IT if nome in AUT_VISTA[i["id"]])
    _n_it_v = len({v["item_id"] for v in V}); _ret_rel = [i for i in IT if _canon(i["relator"] or "") == nome and re.match(r"\s*retirad", i["resultado"] or "", re.I)]
    linhas = [_m, f"<b>No recorte:</b> " + (f"{len(V)} voto{'s' if len(V) != 1 else ''}" if _n_it_v == len(V) else f"{len(V)} registros de voto em {_n_it_v} itens") + f"{' (n baixo)' if len(V) < 20 else ''}"
              + (f", {n_cit} em itens só citada" if n_cit else "") + f"; relatou {sum(1 for v in V if v['eh_relator']) + len(relator_ausente(nome))}" + (f" ({len(relator_ausente(nome))} com o relator ausente: voto lido por outro diretor)" if relator_ausente(nome) else "") + (f" ({len(_ret_rel)} retirado{'s' if len(_ret_rel) > 1 else ''} de pauta não conta)" if _ret_rel else "") + f", divergiu ou vencido {sum(1 for v in V if _div_regra(v))}, pediu vista {n_vv}"]
    d0 = min((DTA[v["item_id"]] for v in V if v["item_id"] in DTA), default=None)
    ini_m = str(m.get("posse") or m.get("inicio") or "")[:10]
    ma = m.get("mandato_anterior")
    if d0 and ini_m and d0 < (datetime.date.fromisoformat(ini_m) - datetime.timedelta(days=30)).isoformat():
        if ma: linhas.insert(1, f"<b>Antes:</b> {E(ma['cargo'].replace('Diretora substituta', 'substituta'))} {('de ' + (fmtd(ma['de']) if len(str(ma['de'])) >= 10 else str(ma['de'])) + ' a ' + fmtd(ma['ate'])) if ma.get('ate') else ('desde ' + (fmtd(ma['de']) if len(str(ma['de'])) >= 10 else str(ma['de'])))}" + (f" ({E(ma['obs'])})" if ma.get("obs") else "") + ("" if ma.get("ato") or not re.search(r"n[ãa]o localizad", str(ma.get("fonte", ""))) else " (1º voto na base)"))
        else: linhas.insert(1, f"<b>Votos antes do ato acima:</b> no recorte desde {fmtd(d0)} (período anterior, como substitut{'a' if str(m.get('cargo', '')).startswith('Diretora') else 'o'} ou em mandato anterior; ainda não cadastrado em mandatos.json)")
    vg = next((x for x in VAC if x.get("fim") is None and nome in str(x.get("interinos", ""))), None)
    if vg:
        ant = re.search(r"mandato de ([^,)]+)", vg["cadeira"]); ant = ant.group(1).strip() if ant else ""
        nc = next((x.get("nome_completo") for x in MAND if x["diretor"] == ant), ant)
        conf = str(m.get("dou_conferido") or "")[:10]
        linhas.insert(1, f"<b>Cadeira:</b> vaga de {E(nomed(ant))}")
    return (fh, re.sub(r"\s*\(substitut[ao]\)", "", m.get("nome_completo") or p.get("nome_completo") or nome), re.sub(r"\s*\([^)]*\)|;.*", "", m.get("cargo") or p.get("cargo") or ""), linhas)
def _fotos_nota():
    gov, flick, ini = [], {}, []
    for n in board:
        p = DIRIG.get(n, {})
        if not (p.get("foto") and os.path.exists(p["foto"])): ini.append(n); continue
        cred = re.search(r"cr[eé]dito:?\s*([^;]+)$", p.get("foto_licenca") or "")
        if "flickr" in (p.get("foto_fonte") or ""): flick.setdefault(cred.group(1).strip() if cred else AG.upper(), []).append(n)
        else: gov.append(n)
    partes = ([f"gov.br/{AG.upper()} ({', '.join(gov)})"] if gov else []) + [f"Flickr oficial da {AG.upper()}, crédito {k} ({', '.join(v)})" for k, v in flick.items()]
    return "Fotos: " + "; ".join(partes) + "." + (f" Sem retrato oficial com resolução suficiente (iniciais): {', '.join(ini)}." if ini else "") if partes else (f"Sem retrato oficial com resolução suficiente (iniciais): {', '.join(ini)}." if ini else "")
_cards = [ficha(n) for n in board]
S.append(d.tecnica("01 · Quem decide", "Diretoria em exercício (Diretor-Geral primeiro)", d.quem_decide(_cards), AG,
                   _fotos_nota() + " Contagens: itens deste recorte." + (f" * {', '.join(sorted(ASTER))}: ato conforme Senado, imprensa ou página oficial (DOU não conferido) ou decreto sem data de fim." if ASTER else "")))

# 2. processos por tema e ano
anos = sorted({i["data"][:4] for i in IT}); cnt = collections.Counter((grupo(i), i["data"][:4]) for i in IT)
gs = list(dict.fromkeys(g for g, _ in GRUPOS)) + [OUTROS]  # o mesmo tema pode ter 2 regex: uma linha só
tab = d.tabela(["Tema"] + anos + ["Total"], [[E(g)] + [cnt[(g, a)] or "" for a in anos] + [sum(cnt[(g, a)] for a in anos)] for g in gs if any(cnt[(g, a)] for a in anos)])
NOME_EMP = arg("--destaque-nome", "a empresa"); NOME_L = re.sub(r"^(A|O) ", lambda m: m.group(1).lower() + " ", NOME_EMP)  # no meio da frase
_n_cit = sum(1 for i in IT if i.get("_cit")); _n_parte = len(IT) - _n_cit
_cf = collections.Counter(FINAL.values())
_barras = d.barras([(DF.ROT_CLASSE[k], n, "") for k, n in _cf.most_common()]).replace('<div class="br">', '<div class="br" style="grid-template-columns:3.1in 1fr .4in 0;margin:0">')  # rótulos longos: coluna larga
_vtxt = (f"{len(vist)} item teve pedido de vista" if len(vist) == 1 else f"{len(vist)} itens tiveram pedido de vista") + (f" ({_n_pend_v} ainda sem decisão)" if _n_pend_v else " (todos já decididos)") + (f"; {_n_ret} {'deles é retorno' if _n_ret == 1 else 'deles são retorno'} de vista (pedido feito em sessão anterior)" if _n_ret else "") + "."
_pref = f"{len(IT)} itens do setor ({E(SETOR)}) desde {DESDE_TXT}" if MODO_SETOR else f"{len(IT)} itens desde {DESDE_TXT} citam a entidade em tema de {E(SETOR)}"
_recorte_padrao = ("O recorte é o setor inteiro no tema do foco; a empresa em destaque é mostrada à parte." if MODO_SETOR
                   else "O recorte é transmissão (linhas, subestações, RAP, CUST/MUST, parcela variável, acesso à rede); geração, distribuição e comercialização só entram quando o item trata de CUST/MUST ou do acesso à rede de transmissão.")
_recorte_curto = ("setor inteiro no tema do foco; a empresa em destaque aparece à parte." if MODO_SETOR
                  else "transmissão (linhas, subestações, RAP, CUST/MUST, parcela variável, acesso à rede); geração e distribuição só com CUST/MUST ou acesso à rede.")
S.append(d.tecnica("02 · Processos", (f"{len(IT)} itens do setor por tema e ano; {NOME_L} aparece nominalmente em {len(_dl)}" if _dest else f"Itens por tema e ano: {_n_parte} em que é parte, {_n_cit} só citada"),
                   tab + d.grade(d.conceito("", "Desfechos (situação final de cada item, pelo campo «resultado» da ata)", "", texto=_barras),
                   d.conceito("", "A conta fecha", "", texto=d.legenda_visual((len(IT), "itens no recorte"), [(N_SESS, "decididos na sessão"), (len(dec_dep), "decididos depois (vista, retirada…)"), (N_PEND, "sem decisão na base")],
                                                                                [("recorte: " + SETOR + (" (setor inteiro)" if MODO_SETOR else "")), (f"{len(vist)} com pedido de vista" + (f" ({_n_pend_v} sem decisão)" if _n_pend_v else " (todos decididos)")),
                                                                                 (f"{NOME_EMP.replace('A ', '', 1) if NOME_EMP.startswith('A ') else NOME_EMP}: {len(_dl)} itens nomeada" if _dest else "")])), cols=2), AG,
                   "Recorte: " + arg("--recorte-texto", _recorte_curto) + " Tema: palavras do assunto (ou, se nenhuma casar, do resumo). Desfecho: só o campo «resultado», nunca o resumo."))
_lim2 = (datetime.date.today() - datetime.timedelta(days=730)).isoformat()
rec = [i for i in reversed(IT) if i["data"] >= _lim2][:4]
n2 = sum(1 for i in IT if i["data"] >= _lim2)
S.append(d.tecnica("02 · Processos", f"Itens de {SETOR} mais recentes (últimos 2 anos: {n2} itens" + (", todos mostrados)" if n2 <= 4 else ", 4 mais recentes)"), d.tabela(["Sessão", "Tema", "Interessados, assunto e motivo de inclusão", "Relator", "Resultado"],
         [[f"{fmtd(i['data'])} · {numr(i)}", E(grupo(i)), E(intr(i)) + "<br>" + E(corte_a(limpa(i["assunto"]), 190)), E(nomed(i["relator"] or "—")), E(res(i, 190))] for i in rec], ["10%", "13%", "40%", "14%", "23%"]), AG))
_pend_l = sorted((i for i in IT if FINAL[i["id"]] in DF.SEM_DECISAO), key=lambda x: (x["data"], x["id"]), reverse=True)
if _pend_l:
    S.append(d.tecnica("02 · Processos", f"Itens sem decisão na base ({len(_pend_l)})", d.tabela(["Sessão", "Assunto", "Situação"], [[f"{fmtd(i['data'])} · {numr(i)}", E(corte_a(limpa(i["assunto"]), 170)), E(res(i, 170))] for i in _pend_l[:6]], ["16%", "46%", "38%"]), AG,
             f"Itens que entraram em pauta e não tiveram decisão localizada nas reuniões lidas até {fmtd(ULT)}; pode haver decisão em sessão sem legenda ou ainda não coletada." + (f" Mostrados os 6 mais recentes de {len(_pend_l)}." if len(_pend_l) > 6 else "")))
if _dest and _dl:
    _dls = sorted(_dl, key=lambda x: (x["data"], x["id"]), reverse=True)
    S.append(d.tecnica("02 · Processos", f"Onde {NOME_L} é nomeada ({len(_dl)} itens" + (f"; {min(len(_dls), 8)} mais recentes" if len(_dls) > 8 else "") + ")",
             d.tabela(["Sessão", "Como aparece", "Assunto", "Resultado"], [[f"{fmtd(i['data'])} · {numr(i)}", E(papel_dest(i) or "—") + (f'<br><i>«{E(corte(mencao(i)[2], 120))}»</i> <a href="{mapa_tema.link(i["video_id"], i["ts"], mencao(i)[1])}">▶ minuto</a>' if mencao(i)[0] and "discussão" in (papel_dest(i) or "") else ""), E(corte_a(limpa(i["assunto"]), 170)), E(res(i, 160))] for i in _dls[:8]], ["13%", "22%", "38%", "27%"]), AG,
             arg("--nota-destaque", "") + " «Parte» = nomeada no núcleo do campo interessado; «nomeada no campo interessado» = consta da lista mas não é a parte principal; «citada no assunto/resumo» = aparece no texto (precedente ou comparação); «citada na discussão» = nomeada na fala durante o item (frase literal e link no minuto)."))

# 3. decisões relevantes (divergência, vista, recurso, regra) com votos
_FIMM = {}
for _x in MAND:
    _f = _x.get("fim_real") or _x.get("saida") or _x.get("fim_legal") or _x.get("fim")
    if _f and _f > _FIMM.get(_x["diretor"], ""): _FIMM[_x["diretor"]] = _f
_DATA = {i["id"]: i["data"][:10] for i in IT + IT2}
FALA_VOTO = re.compile(r"\bvoto\b|conhe[çc]|provimento|\bnego\b|negar|acompanho|aprov|defiro|indefiro|proponho|divirjo|diverg", re.I)
FALA_FORA = re.compile(r"regimento|quest[ãa]o de ordem|n[ãa]o tenho certeza|ordem regimental", re.I)
POSICAO = ("diverge", "revisor_diverge", "vencido", "vista")  # posições que o documento afirma: precisam de fala literal do próprio diretor
def rot(v, i):
    """Rótulo do voto. Quem apresentou o voto-vista é «voto-vista: …»; quem só o seguiu nunca é «voto-vista vencedor»; relator vencido aparece como tal."""
    t = (v["voto"] or "").lower(); tr = (v["trecho"] or "").lower(); cat = v["categoria"]; r0 = (CASO.get(i["id"]) or RESV.get(i["id"]) or ""); r = r0
    nv = _nomeado_vencido(v, r0)  # o próprio resultado nomeia o diretor como vencido: o rótulo tem de dizer o mesmo que a contagem
    if "sucessor" in t: return None
    fim = _FIMM.get(v["diretor"])
    if fim and _DATA.get(i["id"], "") > fim:
        return "vencido (voto proferido em sessão anterior; ex-diretor)" if ("vencid" in t or cat == "vencido") else "voto proferido em sessão anterior (ex-diretor)"
    if v["eh_relator"] or cat == "relator":
        _ven_dep = {x["diretor"] for x in VOT.get(DEP[i["id"]]["id"], []) if x["categoria"] == "vencido"} if DEP.get(i["id"]) else set()
        return "relator(a)" + (", vencido(a) (conforme o resultado)" if DF.relator_vencido(r) or "vencid" in t or nv else (", vencido(a) na decisão posterior" if v["diretor"] in _ven_dep else ""))
    if cat == "vista": return "pediu vista" if vista_conferida(i, v) else "vista (autoria não confirmada pela ata)"
    aut = AUT_VISTA[i["id"]] | ({_canon(i["revisor"])} - {None} if i["revisor"] else set())
    if v["diretor"] in vista_no_assunto(i) and v["diretor"] not in (autores_vv(i) | ({_canon(i["revisor"])} if i["revisor"] else set())):  # consta só do assunto («retorno de vista de X»): o pedido foi em sessão anterior; nesta sessão não há voto-vista dele
        return "retorno de vista (pedido em sessão anterior); " + ("concordou com a retirada" if CL[i["id"]] == "retirado" else "sem voto-vista nesta sessão")
    if v["diretor"] in aut:  # autor do voto-vista (ata/resultado/campo revisor): nunca «acompanhou o voto-vista»
        vv = "prevaleceu" if _vv_vence(r) else ("vencido" if re.search(r"voto-vista[^.;]{0,40}vencid", r.lower()) or "vencid" in t or cat == "vencido" else "")
        return "apresentou o voto-vista" + (f" ({vv})" if vv else "")
    if cat == "revisor_acompanha": return "acompanhou o voto-vista"
    if "vencid" in t or cat == "vencido":
        if re.search(r"acompanho o voto[ -]vista|conforme o voto[ -]vista|voto com (o )?relator|acompanho o relator", tr): return "vencido (rótulo não confirmado pela fala)"
        return "vencido(a)"
    if cat in ("diverge", "revisor_diverge"): return "divergiu do relator; prevaleceu o voto-vista" if _vv_vence(r) else "divergiu"
    if cat == "acompanha":
        if DF.relator_vencido(r): return "acompanhou o relator (vencido, conforme o resultado)"
        if nv: return "vencido(a) (conforme o resultado)"
        return "acompanhou o relator" if re.search(r"acompanha o (voto do )?relator|voto do relator", t) else "acompanhou"
    return corte(v["voto"], 36) or "—"
def _celula_fala(i, v, rv, vis):
    """Fala do diretor no minuto. Nunca mostra fala de outro como dele: relator só com fala de voto; posição (divergiu, vencido, vista) sem fala literal dele → «a conferir na gravação»."""
    t = v["trecho"] or ""; cat = v["categoria"]
    if cat in ("nao_votou", "outro", "nao_captado") or "sessão anterior" in rv or "não confirmado" in rv: return "—"
    if cat == "vista" and not vista_conferida(i, v): return "a conferir na gravação (autoria da vista não confirmada pela ata)"
    if not t: return "a conferir na gravação (sem trecho literal)" if cat in POSICAO else "—"
    if (v["eh_relator"] or cat == "relator") and (not FALA_VOTO.search(corte(semnome(t), 80)) or FALA_FORA.search(t)): return "—"  # o que aparece no documento (80 caracteres) tem de ser fala de voto
    if t in vis: return "trecho comum à votação (mesma passagem da linha acima)"
    vis.add(t)
    lk = f' <a href="{mapa_tema.link(i["video_id"], v["ts"] or i["ts"], v["trecho_t"])}">▶ minuto</a>'
    if cat in POSICAO and v["trecho_tipo"] != "fala_no_minuto": return f"a conferir na gravação (trecho da proclamação do item, não fala dele): {TR(t)}{lk}"
    if cat in ("acompanha", "revisor_acompanha") and v["trecho_tipo"] != "fala_no_minuto": return f"consta da proclamação do item (sem fala própria; minuto aproximado){lk}"  # o trecho da janela costuma ser a fala de quem preside, não do diretor
    return f"{TR(t)}{lk}"
def _dep_linha(i):
    """Votos da decisão posterior (relator, voto-vista, vencidos) e outras sessões da mesma matéria, numa linha."""
    p = []; j = DEP.get(i["id"])
    if j:
        vs = VOT.get(j["id"], []); rs = j["resultado"] or ""
        rel = [nomed(v["diretor"]) for v in vs if v["eh_relator"] or v["categoria"] == "relator"]
        dv = [nomed(v["diretor"]) for v in vs if _div_regra(v) and not (v["eh_relator"] or v["categoria"] == "relator")]
        vv = [nomed(n) for n in sorted(autores_vv(i))]
        q = ([f"relatou {', '.join(rel)}" + (" (vencido)" if DF.relator_vencido(rs) else "")] if rel else []) + ([f"voto-vista de {', '.join(vv)}"] if vv else []) + ([f"vencido(s) ou divergente(s): {', '.join(dv)}"] if dv else [])
        if q: p.append(f"<b>Na decisão de {fmtd(j['data'])}:</b> " + "; ".join(q) + ".")
    ms = MAIS.get(i["id"], [])
    if ms: p.append("<b>Mesma matéria também em pauta em:</b> " + ", ".join(fmtd(m["data"]) for m in ms) + " (contada uma vez).")
    return ("<br>" + "<br>".join(p)) if p else ""
def _rot_j(v, j):
    """Rótulo curto do voto na DECISÃO posterior (o item j não está no recorte, então rot() não se aplica)."""
    r0 = CASO.get(j["id"]) or RESV.get(j["id"]) or ""; cat = v["categoria"]
    if v["eh_relator"] or cat == "relator": return "relator(a)" + (", vencido(a) (conforme o resultado)" if DF.relator_vencido(r0) else "")
    if v["diretor"] in autores_vv(j): return "apresentou o voto-vista" + (" (prevaleceu)" if _vv_vence(r0) else "")
    if cat == "vencido" or _nomeado_vencido(v, r0): return "vencido(a)"
    if cat in ("diverge", "revisor_diverge"): return "divergiu"
    return "acompanhou"
def _caso_html(i, n_ass=170, n_dec=260, larg=("27%", "27%", "46%"), sufixo=""):
    rows, _vis = [], set()
    ordem = {n: k for k, n in enumerate(d.ordem_diretoria(sorted({v["diretor"] for v in VOT[i["id"]]}), MAND))}
    _sem_voto = []; _j = DEP.get(i["id"])
    _vj = {v["diretor"]: v for v in VOT.get(_j["id"], []) if v["categoria"] not in ("nao_votou", "outro", "nao_captado")} if _j else {}
    for v in sorted(VOT[i["id"]], key=lambda v: (not (v["eh_relator"] or v["categoria"] == "relator"), ordem.get(v["diretor"], 99), v["id"])):
        rv = rot(v, i)
        if not rv: continue
        if v["categoria"] in ("nao_votou", "outro", "nao_captado") and not (v["eh_relator"] or v["diretor"] in AUT_VISTA[i["id"]]):
            if v["diretor"] in _vj:  # não votou na 1ª sessão (vista, empate, ausência) mas votou na decisão posterior: mostra esse voto
                rows.append([f"<b>{E(nomed(v['diretor']))}</b>", E(_rot_j(_vj[v["diretor"]], _j) + f" (na decisão de {fmtd(_j['data'])})"), "—"]); continue
            _sem_voto.append(nomed(v["diretor"])); continue  # sem voto registrado (ausente, impedido, vista de outro): uma linha só
        rows.append([f"<b>{E(nomed(v['diretor']))}</b>", E(rv), _celula_fala(i, v, rv, _vis)])
    _rel = _canon(i["relator"] or "")
    if _rel and not re.match(r"\s*retirad", i["resultado"] or "", re.I) and not any(r[0] == f"<b>{E(nomed(_rel))}</b>" for r in rows) and nomed(_rel) not in _sem_voto:  # relator da ata sem linha de voto (ausente, voto lido por outro; ou análise incompleta)
        rows.insert(0, [f"<b>{E(nomed(_rel))}</b>", "relator(a) (sem linha de voto na análise do item" + ("; voto lido por outro diretor" if re.search(r"ausente", i["relator_texto"] or "", re.I) else "") + ")", "—"])
    if DF.maioria_ou_vencido(FINALRES[i["id"]]) and rows and not any(re.search(r"vencid|diverg", r[1]) for r in rows):
        rows.append(["<b>Vencido(s)</b>", "não identificado(s) na análise do item", "o resultado diz «por maioria»; a análise não registrou quem ficou vencido"])
    if _sem_voto and rows: rows.append(["<b>Sem voto registrado</b>", "não votou, ausente, impedido ou aguardou a vista", E("; ".join(_sem_voto))])
    if not rows: rows = [["—", "sem votação na sessão", "Retirado de pauta, adiado ou sem voto registrado; veja a decisão posterior no campo «Decisão»."]]
    sem_dec = f" · <b>ainda sem decisão ({ {'retirado': 'retirado de pauta', 'adiado': 'adiado', 'vista': 'vista concedida', 'sem_delib': 'sem deliberação'}[FINAL[i['id']]] })</b>" if FINAL[i["id"]] in DF.SEM_DECISAO else ""
    return (f'<h3>{fmtd(i["data"])} · {numr(i)}, item {E(str(i["item"]))} · {E(grupo(i))}</h3><p><b>Interessados:</b> {E(intr(i))}<br><b>Em julgamento:</b> {E(corte_a(limpa(i["assunto"] if len(i["assunto"] or "") > 45 else (i["resumo"] or i["assunto"])), n_ass))}<br><b>Decisão:</b> {E(res(i, n_dec))}'
            f'{_dep_linha(i)}<br><b>Por que está aqui:</b> {E(motivo(i))}{sem_dec}</p>' + d.tabela(["Diretor", "Voto", "Fala no minuto (legenda automática)"], rows, list(larg)))
peso = lambda i: (3 if i in div else 0) + (2 if i in vist else 0) + (1 if re.search(r"recurso|procedimentos de rede|regulament|resolu", i["assunto"] or "", re.I) else 0)
_cand = [i for i in sorted(IT, key=lambda x: (peso(x), x["data"], x["id"]), reverse=True) if peso(i) > 0 and i["data"] >= arg("--casos-desde", "2022-01-01")]
_fora = (lambda i: papel_dest(i) is None) if MODO_SETOR else (lambda i: bool(i.get("_cit")))  # setor: a empresa em destaque nomeada vem primeiro; senão: entidade parte primeiro
_div = [i for i in _cand if i in div]; _parte = [i for i in _cand if not _fora(i)]
REL = sorted({i["id"]: i for i in (_div + _parte + (_cand if MODO_SETOR else []))[:8]}.values(), key=lambda i: (_fora(i), [-ord(ch) for ch in i["data"]]))
MENC = [] if MODO_SETOR else [i for i in reversed(IT) if i.get("_cit") and i not in REL][:7]
GR, cur = [], []
for i in REL:
    # orçamento de linhas por página: cabeçalho do caso (≈5 linhas) + texto longo + linhas de voto; acima de 15 vai para a página seguinte
    _alt = lambda x: 5 + len(intr(x) + (x["assunto"] or "") + (x["resultado"] or "")) // 160 + max(1, len(VOT[x["id"]])) + (1 if DEP.get(x["id"]) or MAIS.get(x["id"]) else 0)
    if cur and _alt(cur[0]) + _alt(i) > 15: GR.append(cur); cur = []
    cur.append(i)
    if len(cur) == 2: GR.append(cur); cur = []
if cur: GR.append(cur)
_tit03 = "Divergência, vista, recurso e regra nova (" + ("empresa nomeada primeiro" if MODO_SETOR else "parte primeiro") + "; depois, mais recentes)"
for _gi, g in enumerate(GR):
    S.append(d.tecnica("03 · Decisões", _tit03, "".join(_caso_html(i) for i in g), AG, "Quem só acompanhou o relator aparece com o link da proclamação do item (sem fala própria); o minuto desses votos é aproximado. «A conferir na gravação» = posição registrada na análise sem fala literal do próprio diretor." + (" Cartões: as divergências desde " + fmtd(arg("--casos-desde", "2022-01-01")) + " e, depois, os itens de parte mais recentes; divergências anteriores e vistas sem divergência não têm cartão (ver seção 04)." + (" As linhas de voto cobrem os diretores cadastrados na base; votos de ex-diretores (ex.: Elisa Bastos, Efrain Cruz, André Pepitone) aparecem só no resumo do item." if AG == "aneel" else "") if _gi == 0 else "")))

if MENC:
    _todos3 = all(NCIT(i) >= 3 for i in MENC)
    S.append(d.tecnica("03 · Decisões", "Itens em que a entidade só é citada (não é parte)", d.tabela(["Sessão", "Assunto", "Motivo de inclusão", "Resultado"],
             [[f"{fmtd(i['data'])} · {numr(i)}", E(corte_a(limpa(i["assunto"]), 120)), E(motivo(i)), E(res(i, 100))] for i in MENC], ["16%", "42%", "20%", "22%"]), AG,
             f"Lista curta ({len(MENC)} mais recentes de {_n_cit}): a entidade não é interessada. " + ("Entra porque é citada ao menos 3 vezes na fala do item." if _todos3 else "Entra por citação (≥ 3 vezes na fala) ou por constar do campo interessado como sócia, SPE ou sustentação; veja a coluna.")))

# 4. como vota a diretoria atual + prazos
rows = []
for n in board:
    V = votos_dir(n)
    rl = [v for v in V if v["eh_relator"]]; dv = [v for v in V if _div_regra(v)]; dv_nr = [v for v in dv if not v["eh_relator"]]
    ac = [v for v in V if not v["eh_relator"] and v not in dv and v["categoria"] in ("acompanha", "revisor_acompanha")]
    nvv = sum(1 for i in IT if n in AUT_VISTA[i["id"]])
    if os.environ.get("DEBUG_DIV"): print("DIV", n, [(v["item_id"], v["categoria"], (v["voto"] or "")[:60], (RESV.get(v["item_id"]) or "")[:80]) for v in dv], file=sys.stderr)
    aus = len(relator_ausente(n))  # relator ausente, voto lido por outro: conta como relatoria e como participação
    rows.append([E(n), f"{len(V) + aus}" + (" (n baixo)" if len(V) + aus < 20 else ""), len(rl) + aus, len(ac), len(dv), nvv, len(V) - len(rl) - len(ac) - len(dv_nr)])
_st = sorted((datetime.date.fromisoformat(DEP[i["id"]]["data"][:10]) - datetime.date.fromisoformat(i["data"][:10])).days for i in dec_dep)
_q1, _q3 = ((lambda q: (q[0], q[2]))(statistics.quantiles(_st, n=4, method="inclusive")) if len(_st) >= 2 else (0, 0))
pz = (f"<p>Dos {len(dec_dep)} itens decididos em sessão posterior, a mediana foi de <b>{statistics.median(_st):.0f} dias</b> entre a 1ª sessão em que o item entrou e a decisão (intervalo interquartil {_q1:.0f}–{_q3:.0f} dias; n = {len(_st)}, só itens cuja 1ª sessão também está no recorte{'; indicativo' if len(_st) < 10 else ''}). Itens decididos na própria sessão ({N_SESS}) e itens ainda sem decisão ({N_PEND}) não entram no cálculo.</p>" if len(_st) >= 3
      else f"<p>{'Nenhum item' if not _st else 'Só 1 item' if len(_st) == 1 else f'Só {len(_st)} itens'} do recorte {'foi' if len(_st) <= 1 else 'foram'} decidido{'s' if len(_st) > 1 else ''} em sessão posterior; n pequeno demais para mediana.</p>")
S.append(d.tecnica("04 · Como a diretoria atual vota", "Votos dos diretores em exercício nos itens do recorte", d.tabela(["Diretor", "Participações (registros de voto)", "Relatou", "Acompanhou", "Divergiu ou vencido", "Pediu vista", "Outros (vista, não votou, só presidiu)"], rows)
                   + f"<p>Itens decididos com voto divergente ou vencido (na sessão ou na decisão posterior, mesma regra): <b>{len(div)} de {len(dec)}</b>. Itens com pedido de vista: <b>{len(vist)} de {len(IT)}</b>.</p><h3>Quanto tempo leva</h3>" + pz, AG,
                   "Contagens a partir das reuniões gravadas; «acompanhou» inclui quem só disse que acompanha o relator. «Relatou» e «Divergiu ou vencido» podem coincidir (relator vencido conta nos dois); «Relatou», «Acompanhou», «Divergiu ou vencido» (exceto relator) e «Outros» somam as participações, e «Pediu vista» se sobrepõe a elas; «Acompanhou» inclui o voto-vista que prevaleceu; «divergiu» não significa «perdeu» (quem diverge pode ter integrado a maioria, como numa proposta rejeitada). «Pediu vista» conta itens em que a ata nomeia quem pediu; vista sem autor identificado não é contada. Diretores com menos de 20 participações têm «n baixo»."))

# 5. o que não está coberto
V = {}
for l in open(f"{D}/videos.jsonl"):
    x = json.loads(l)
    ano_t = max([int(a) for a in re.findall(r"\b(20[12]\d)\b", x.get("titulo", ""))] or [0])
    if x.get("tipo") == "diretoria" and not x.get("duplicata_de") and ((x.get("data") or "") >= DESDE or (not x.get("data") and ano_t >= int(DESDE[:4]))): V[x["id"]] = x
SEMLEG = {json.loads(l)["id"] for l in open(f"{D}/sem_legenda.jsonl") if l.strip()} if os.path.exists(f"{D}/sem_legenda.jsonl") else set()
datas_an = {r[0][:10] for r in c.execute("select data from reunioes")}
_MESES = {m: k + 1 for k, m in enumerate("janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split())}
def _data_titulo(x):
    m = re.search(r"(\d{1,2})\s+de\s+(\w+)\s+de\s+(20\d\d)", x.get("titulo", ""), re.I)
    return f"{m.group(3)}-{_MESES[m.group(2).lower()]:02d}-{int(m.group(1)):02d}" if m and m.group(2).lower() in _MESES else None
semtx = sorted(((x.get("data") or _data_titulo(x) or "9999-" + x.get("titulo", "")[:2], x.get("titulo", ""), i in SEMLEG) for i, x in V.items() if not os.path.exists(f"{D}/transcricoes/{i}.json") and (x.get("data") or "")[:10] not in datas_an), reverse=True)
ult_txt = c.execute("select max(data) from reunioes").fetchone()[0]
antigas = [x for x in semtx if not str(x[0]).startswith("9999") and str(x[0]) < ult_txt[:4]]
semtx = [x for x in semtx if x not in antigas]
_ent_txt = ("O recorte do setor é definido pelo foco (ex.: GLP) no assunto ou no interessado de cada item (menção só no resumo não entra); a empresa em destaque é localizada pelo nome nesses campos e na fala durante o item (transcrição). Poucos processos de GLP por empresa chegam à diretoria. " if MODO_SETOR
            else "A entidade é localizada tanto como interessada quanto quando é citada na discussão do item (relator, área técnica ou sustentação). ")
def _n_reunioes():
    """Reuniões distintas desde DESDE: datas vizinhas (≤ 1 dia) com o mesmo nº e tipo são partes da mesma reunião; data inválida (ex.: «2020») fica fora."""
    ss = []
    for dt, nm in sorted({(r[0][:10], str(r[1] or "")) for r in c.execute("select data, numero from reunioes where data>=? and coalesce(formato, '') not like '%comemorativ%'", (DESDE,)) if re.match(r"\d{4}-\d{2}-\d{2}", r[0] or "")}):
        mn = re.match(r"\s*(\d+)", nm); k = (mn.group(1) if mn else "", "E" if re.search(r"extraordin|RPE", nm, re.I) else "O"); d0 = datetime.date.fromisoformat(dt)
        if ss and k[0] and ss[-1][1] == k and (d0 - ss[-1][0]).days <= 1: continue
        ss.append((d0, k))
    return len(ss)
_cal_rows = []
if os.path.exists(f"{D}/calendario.json"):  # sessões do calendário oficial sem registro na base (passadas) ou ainda por ocorrer
    _hoje = datetime.date.today().isoformat(); _datas_b = [datetime.date.fromisoformat(a) for a in datas_an if re.match(r"\d{4}-\d{2}-\d{2}$", a)]
    for _x in sorted(json.load(open(f"{D}/calendario.json")), key=lambda x: x.get("data", "")):
        _dt = _x.get("data") or ""
        if not re.match(r"RP[OE]", _x.get("reuniao", "")) or not re.match(r"\d{4}-\d{2}-\d{2}$", _dt) or _dt < (ult_txt or "")[:4] + "-01-01": continue
        if _dt > _hoje: _cal_rows.append([fmtd(_dt), E(f"{_x['reuniao']} (calendário oficial da agência)"), "prevista (ainda não ocorreu)"])
        elif not any(abs((datetime.date.fromisoformat(_dt) - b).days) <= 1 for b in _datas_b): _cal_rows.append([fmtd(_dt), E(f"{_x['reuniao']} (calendário oficial da agência)"), "sem registro na base (não localizada no canal)"])
    _sr = [r for r in _cal_rows if r[2].startswith("sem registro")]
    if len(_sr) > 1:  # sessões passadas sem registro: uma linha só
        _cal_rows = [r for r in _cal_rows if r not in _sr] + [[" e ".join(r[0] for r in _sr), _sr[0][1], "sem registro na base (não localizadas no canal)"]]
        _cal_rows.sort(key=lambda r: 0 if r[2].startswith("sem registro") else 1)
    _cal_rows = _cal_rows[:3]
cob = (f"<p><b>Atualizado até a reunião de {fmtd(ult_txt)}.</b> De {DESDE_TXT} a {fmtd(ult_txt)}, {_n_reunioes()} sessões de diretoria (datas distintas) lidas item a item; item repetido na mesma sessão conta uma vez. "
       + ("".join(f"<b>{a} incompleto:</b> a agência publicou ≈{v['por_data']:.0f} clipes por data (um por item) e {v['n_sem']} ainda não foram lidos; os itens de {a} estão subcontados. " for a, v in LAC.items()))
       + _ent_txt
       + ("As sessões abaixo ainda não entram na base: «em processamento» entram na próxima edição; «sem legenda publicada» dependem da transcrição do áudio.</p>" if (semtx or _cal_rows) else "</p>")
       + (f"<p style='font-size:8.5pt'>Sessões antigas sem gravação ou legenda publicada pela agência: {len(antigas)} ({', '.join(fmtd(a) for a, _, _s in antigas[:6])}).</p>" if antigas else "")
       + (d.tabela(["Data", "Sessão", "Situação"], [[fmtd(a) if not str(a).startswith("9999") else f"após {fmtd(ult_txt)}", E(corte(t, 80)), "sem legenda publicada; depende de áudio (Whisper)" if sl else ("agendada ou em processamento (data a confirmar)" if str(a).startswith("9999") else "em processamento")] for a, t, sl in semtx[:7]] + _cal_rows, ["20%", "40%", "40%"]) if (semtx or _cal_rows) else ""))
cob += (("<h3>Glossário</h3><p>" + open(arg("--glossario")).read().strip() + "</p>") if arg("--glossario") else "<h3>Glossário</h3><p><b>RAP</b>: Receita Anual Permitida da transmissora. <b>PVI</b>: parcela variável por indisponibilidade da instalação. <b>CUST</b>: contrato de uso do sistema de transmissão; <b>MUST</b>: montante de uso contratado; <b>EUST/ADCUST</b>: encargo e adicional de uso do sistema de transmissão. <b>RBSE</b>: rede básica do sistema existente. <b>REH</b>: resolução homologatória. <b>PRORET</b>: procedimentos de regulação tarifária. <b>CP</b>: consulta pública. <b>RPO</b>: reunião pública ordinária. <b>Procedimentos de Rede</b>: regras do ONS aprovadas pela ANEEL.</p>")
def _qualidade_auto():
    """Taxas da conferência cega lidas de agencias/<ag>/qualidade/conferencia_*.md (com «x de n»), no formato curto do rodapé."""
    v, r = [], []
    for f in sorted(glob.glob(f"agencias/{AG}/qualidade/conferencia_*.md")):
        if "evento" in f: continue
        txt = open(f).read(); per = re.search(r"(20\d\d)_(20\d\d)", f); per = f"{per.group(1)}–{per.group(2)}" if per else ""
        a = re.search(r"Voto por diretor[^*]*\*\*([\d.]+)% \((\d+)/(\d+)\)", txt); b = re.search(r"Relator:\s*\*\*([\d.]+)% \((\d+)/(\d+)\)", txt)
        if a: v.append(f"{float(a.group(1)):.0f}% ({a.group(2)}/{a.group(3)}{', ' + per if per else ''})")
        if b: r.append(f"{float(b.group(1)):.0f}% ({b.group(2)}/{b.group(3)})")
    amostra = QL.resumo(AG, detalhe=False) or ""
    am = re.search(r"amostra de (\d+) itens de ([\d.]+) na base \(([\d.]+)%\)", amostra)
    return ("voto por diretor " + " e ".join(v) + ("; relator " + " e ".join(r) if r else "") + (f"; amostra de {am.group(1)} itens ({am.group(3).replace('.', ',')}% da base)" if am else "")) if v else "taxa da conferência cega não disponível para esta agência"
S.append(d.tecnica("05 · Base e atualização", "Fontes e atualização desta edição", cob, AG, "Conferência cega por amostra: " + arg("--qualidade", _qualidade_auto()) + "; mede consistência, não verdade absoluta. Rótulos de voto dependem da legenda automática, que pode errar nomes e números."))
if IT2:
    XT = arg("--extra-titulo", "Bloco adicional")
    S.append(d.tecnica("06 · " + XT, f"Processos mais recentes (desde {fmtd(arg('--extra-desde', '2025-06-01'))}), do mais novo para o mais antigo",
             d.tabela(["Sessão", "Tema", "Interessados e assunto", "Relator", "Resultado"], [[f"{fmtd(i['data'])} · {numr(i)}", E(grupo(i)), E(intr(i)) + "<br>" + E(corte_a(limpa(i["assunto"]), 130)), E(nomed(i["relator"] or "—")), E(res(i, 110))] for i in list(reversed(IT2))[:7]], ["10%", "13%", "40%", "14%", "23%"]), AG,
             (f"{len(IT2)} itens no período (todos mostrados)." if len(IT2) <= 7 else f"{len(IT2)} itens no período; mostrados os 7 mais recentes.")))
    for i in [x for x in reversed(IT2) if FINAL[x["id"]] not in DF.SEM_DECISAO][:3]:
        S.append(d.tecnica("06 · " + XT, "Decisões mais recentes e o voto de cada diretor", _caso_html(i, 220, 200), AG, "Quem só acompanhou o relator aparece com o link da proclamação do item (sem fala própria); o minuto desses votos é aproximado."))
S.append(d.fim("Dossiê feito só com fontes públicas: reuniões gravadas da diretoria, pautas, Diário Oficial e páginas oficiais da agência.", "Grupo Nery · inteligência regulatória", KIT["capa"]))
_blocos = [("Quem decide", "Diretoria em exercício, mandato e votos no recorte"), ("Processos", "Itens por tema e ano, mais recentes primeiro"),
           ("Decisões", "Divergência, vista, recurso e regra nova" + ("" if MODO_SETOR else "; menções")), ("Como a diretoria atual vota", "Voto de cada diretor nos itens do recorte"),
           ("Base e atualização", "Até que reunião a base vai e o que está em processamento")] + ([(arg("--extra-titulo", "Bloco adicional"), "Processos e decisões mais recentes")] if IT2 else [])
S.insert(1, d.conteudo(_blocos, KIT["divisores"][0] if KIT.get("divisores") else KIT["capa"]))
if FALTA_MAND: print("ATENÇÃO: votantes sem entrada em mandatos.json (nome diferente entre análise e mandatos):", sorted(FALTA_MAND), file=sys.stderr)
print(d.documento(S, TIT, f"{OUT}/{NOME_ARQ}"), len(S), "páginas")
