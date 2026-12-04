"""Documento 1B «Raio-X dos processos» do pacote cliente completo (docs/PACOTE_CLIENTE_SPEC.md, 04/12/2026).
PDF AUTÔNOMO de 7 páginas, com capa própria (design.capa), padrão do dossiê (design.py):
  capa · 01 processos · 02 linha do tempo das últimas etapas · 03 inteligência de prazo · 04 casos semelhantes e o voto de cada diretor
  · 05 busca e banco de dados · 06 cobertura (a última página).
Não depende de PAG_INICIO / PAG_TOTAL / SEM_CAPA (o pacote não junta mais este documento com o da diretoria).
Uso (interface do pacote_demo.sh):  python3 pipeline/monitoramento.py <pasta> raio_x     (despacha para main() deste módulo)
                                     python3 pipeline/pacote_raio_x.py <pasta>
Entrada: <pasta>/empresa.json (agencias, nome, logo, foto_capa, regex_entidade/regex_tema/regex_excluir, recorte_rotulo, pares, limite_raio_x)
         <pasta>/processos.json (opcional, do cliente; fora do git). Sem ele, usa PROCESSOS PÚBLICOS do recorte, marcados «exemplo (processo público)».
Saída: <pasta>/raio_x_processos.pdf e .html (fora do git).
Agnóstico de agência (setor, foto e nome vêm de design.SETOR_AG / design.NOME_AG e do empresa.json); nenhum número fixo: tudo vem da base.
Modo setor (empresa.json com «pares» ou «modo»: «setor»): o recorte é o tema do setor (ex.: GLP) e a entidade é marcada onde é parte ou citada.
Rótulos de desfecho: só desfecho.rotulo_item (campo «resultado»); retirada, adiamento e vista não são decisão (desfecho.SEM_DECISAO)."""
import sys, os, re, json, glob, datetime, collections, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as d, previsao, mapa_tema, similares, prazos, recorte_entidade as RE_, dossie_regras as RG, desfecho as DF, qualidade_lib as QL
import pdf_leve

E = d.E
HOJE = datetime.date.today()
ld = lambda p, x: json.load(open(p, encoding="utf-8")) if os.path.exists(p) else x
fmtd = lambda s: datetime.date.fromisoformat(str(s)[:10]).strftime("%d/%m/%Y") if s and re.match(r"\d{4}-\d\d-\d\d", str(s)) else str(s or "—")
mm_aaaa = lambda s: f"{str(s)[5:7]}/{str(s)[:4]}"
FALA_VOTO = re.compile(r"\bvoto\b|conhe[çc]|provimento|\bnego\b|negar|acompanho|aprov|defiro|indefiro|proponho|divirjo|diverg", re.I)
FALA_FORA = re.compile(r"regimento|quest[ãa]o de ordem|n[ãa]o tenho certeza|ordem regimental|conflito de interesse|chamar o item|pr[óo]ximo item|passa(r|mos) (para|ao) (o )?item|bom dia|boa tarde", re.I)
PL_VOTO = {"Acompanhou": ("acompanhou", "acompanharam"), "Divergiu": ("divergiu", "divergiram"), "Vista": ("pediu vista", "pediram vista"), "Voto-vista, divergiu": ("voto-vista divergente", "votos-vista divergentes"),
           "Seguiu o voto-vista": ("seguiu o voto-vista", "seguiram o voto-vista"), "Vencido(a)": ("vencido", "vencidos"), "Acompanhou (vencido)": ("acompanhou (vencido)", "acompanharam (vencidos)")}
ROT_VOTO = {"relator": "Relator(a)", "acompanha": "Acompanhou", "revisor_acompanha": "Seguiu o voto-vista", "revisor_diverge": "Voto-vista, divergiu", "diverge": "Divergiu", "vencido": "Vencido(a)", "vista": "Vista"}


# ------------------------------------------------------------------ texto
STOP = {"a", "o", "as", "os", "e", "ou", "de", "da", "do", "das", "dos", "em", "no", "na", "nos", "nas", "ao", "aos", "à", "às", "para", "pelo", "pela", "com", "sem", "por", "que", "contra", "sobre", "entre", "um", "uma", "se", "ao"}


def corte(t, n):
    """Corta no fim de frase (se houver depois de 60% do limite) ou de palavra; nunca deixa parêntese aberto (mesma regra do dossie_entidade)."""
    t = t or ""
    if len(t) <= n: return t
    a = t[:n]; m = max(a.rfind(". "), a.rfind("; "))
    if m >= n * 0.6: a = a[:m + 1]
    else:
        a = a.rsplit(" ", 1)[0].rstrip(",;:( ")
        while " " in a and (a.rsplit(" ", 1)[1].lower().strip(",;:") in STOP or (lambda w: w.isalpha() and len(w) <= 3 and not w.isupper())(a.rsplit(" ", 1)[1].strip(",;:"))): a = a.rsplit(" ", 1)[0].rstrip(",;:( ")  # nunca termina em «da», «de», «que»…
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
    """Texto de ata para exibição: sem marcas da legenda, sem nome de advogado/representante e sem «atribuição provável» (LGPD; docs/erros_documentos.md 12, 14, 43)."""
    t = re.sub(r"\s*\((?:legenda|inferido|grafia|n[uú]mero lido|como dito|conforme a legenda|segundo a legenda|mesmo processo)[^)]*\)", "", t or "", flags=re.I)
    t = re.sub(r"[;,]?\s*\(?\s*(sustenta[cç][aã]o oral|advogad[oa]s?|representante legal)\b[^;)]*\)?", "", t, flags=re.I)
    t = re.sub(r"\b(de|do|da)\s+[A-ZÁÉÍÓÚ][a-záéíóúç]+\s+\((S[A-Z]{2,4})\)", r"da área técnica (\2)", t)
    t = re.sub(r"[,;]?\s*\(?atribui[cç][aã]o prov[aá]vel\)?", "", t, flags=re.I).replace("(?)", "")
    t = re.sub(r"\s*\((?:(?:[A-ZÁÉÍÓÚÂÊÔÃÕ][a-záéíóúâêôãõç]+|de|da|do|dos|das)\.?\s){1,5}[A-ZÁÉÍÓÚÂÊÔÃÕ][a-záéíóúâêôãõç]+\)", "", t)
    t = re.sub(r"\s+", " ", t)
    return bal(t.strip(" ;,"))


def plural(n, s, p): return f"{n} {s if n == 1 else p}"


def cap(pct, pt=10.5, tab_px=1166):
    """Caracteres que cabem numa linha de uma coluna de pct% da tabela (medido no navegador: ≈ 0,52 em por caractere, 16 px de respiro)."""
    return max(12, int((pct / 100 * tab_px - 16) / (pt / 10.5 * 7.6)))


_TEMA_ACENTO = {"gas natural": "Gás natural", "regulamentacao": "Regulamentação", "exploracao producao": "Exploração e produção", "leiloes": "Leilões"}
def rtema(t):
    """Rótulo de tema com acento. pdf_leve.TEMAS só cobre os temas da ANEEL; os demais voltam como slug capitalizado e são corrigidos aqui."""
    k = (t or "").replace("_", " ").lower(); r = d.rotulo_tema(t or "outros")
    if r == k.capitalize(): r = _TEMA_ACENTO.get(k) or re.sub(r"coes\b", "ções", re.sub(r"cao\b", "ção", r))
    return r


# ------------------------------------------------------------------ estado (preenchido em _init)
EMP = AG = D = NAG = c = MAND = RXE = RXP = RXT = EXC = None
MODO_SETOR = False; NOME_EMP = ""; PJ = {}; CAL = []; ALL = []; ALL_ID = {}; DUR = {}; APAR = {}; BOARD = []; PV = {}; DESDE = ""; ULT = ""
INI_BASE = DESDE_TXT = ""; LAC = {}; CITA = {}; ITEM_TEMAS = {}; MEMB = {}; TEMA_REC = collections.Counter(); _EST = {}


def _init(P):
    global EMP, AG, D, NAG, c, MAND, RXE, RXP, RXT, EXC, MODO_SETOR, NOME_EMP, PJ, CAL, ALL, ALL_ID, DUR, APAR, BOARD, PV, ULT, INI_BASE, DESDE_TXT, LAC, ITEM_TEMAS, MEMB, DESDE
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
    px = ld(f"{P}/processos.json", [])
    PJ = {prazos.chave(x.get("processo")): x for x in (px.get("processos", []) if isinstance(px, dict) else px) if prazos.chave(x.get("processo"))}
    ULT = c.execute("select max(data) from reunioes").fetchone()[0][:10]
    DESDE = INI_BASE = c.execute("select min(data) from reunioes where data glob '[12][0-9][0-9][0-9]-*'").fetchone()[0][:10]  # a base começa onde a agência tem sessão lida (nenhum ano fixo no código)
    DESDE_TXT = mm_aaaa(INI_BASE)
    CAL = sorted([x for x in ld(f"{D}/calendario.json", []) if (x.get("data") or "") >= HOJE.isoformat() and "circuito" not in (x.get("formato") or "").lower()], key=lambda x: x["data"])
    LAC = {a: v for a, v in QL.clipes_sem_analise(AG).items() if a >= INI_BASE[:4]}
    ALL = [dict(r) for r in c.execute("select i.*, r.numero, r.data, r.video_id from itens i join reunioes r on r.id=i.reuniao_id where r.data>=? order by r.data, i.id", (DESDE,))]
    ALL_ID = {i["id"]: i for i in ALL}
    DUR = prazos.duracoes(AG, DESDE)
    APAR = collections.defaultdict(list)
    for i in ALL:
        k = prazos.chave(i["processo"])
        if k: APAR[k].append(i)
    ITEM_TEMAS = {}
    for r in c.execute("select item_id, tema from item_temas order by rowid"): ITEM_TEMAS.setdefault(r[0], []).append(r[1])
    MEMB = {}  # tema -> {processo: duração}: um item tem vários temas; o processo conta em cada tema do seu 1º item (não só no 1º da lista)
    for k, v in DUR.items():
        ap = sorted(APAR.get(k, []), key=lambda x: (x["data"], x["id"]))
        for t in (ITEM_TEMAS.get(ap[0]["id"], []) if ap else []): MEMB.setdefault(t, {})[k] = (v[0], t, v[2], v[3])
    BOARD = d.ordem_diretoria(previsao.colegiado_atual(c)[0], MAND)
    PV = {r[0]: (r[1], r[2]) for r in c.execute("select v.diretor, min(substr(r.data,1,10)), max(substr(r.data,1,10)) from votos v join itens i on i.id=v.item_id join reunioes r on r.id=i.reuniao_id group by v.diretor")}
    pdf_leve.EX_ANOS = {n: m_.group(1) for n in {x["diretor"] for x in MAND} if " " in n and n not in BOARD for m_ in [re.search(r"(\d{4}–\d{4})", nomed(n))] if m_}  # ex-diretor leva o período em todo texto


FMT_SESSAO = {"anp": "RD {n}", "aneel": "{n}ª RPO {ano}"}  # convenção de cada agência para «nº da reunião»; as demais: «nª reunião»


def sess(i):
    """Rótulo curto da sessão: ANP «RD n», ANEEL «nª RPO AAAA», outras «nª reunião»; numeração com texto (RPE, partes) é abreviada."""
    n = str(i["numero"]); ano = str(i["data"])[:4]
    if n.isdigit(): return FMT_SESSAO.get(AG, "{n}ª reunião").format(n=n, ano=ano)
    n = re.sub(r"Reuni[aã]o P[uú]blica Ordin[aá]ria( da Diretoria)?( d[aeo]s? [A-Z]{3,6})?( de)?", "RPO", n)
    n = re.sub(r"Reuni[aã]o P[uú]blica Extraordin[aá]ria( da Diretoria)?( d[aeo]s? [A-Z]{3,6})?( de)?", "RPE", n)
    return ("RD " + n) if FMT_SESSAO.get(AG, "").startswith("RD") and re.match(r"\d", n) else n


def nomed(n):
    """Nome de pessoa. Quem não está na diretoria hoje leva «(ex-diretor, AAAA–AAAA)»; nome de uma palavra sai completo (docs/erros_documentos.md 5, 35, 67)."""
    if not n or "identific" in n or n.startswith("não"): return n or "—"
    if n in BOARD: return n
    m = [x for x in MAND if x["diretor"] == n]
    if not m: return (f"{n} (ex-diretor; votos na base " + (f"em {PV[n][0][:4]})" if PV[n][0][:4] == PV[n][1][:4] else f"de {PV[n][0][:4]} a {PV[n][1][:4]})")) if n in PV else n
    a = min([str(x.get("inicio") or "9999")[:4] for x in m] + ([PV[n][0][:4]] if n in PV else []))
    b = max(str(x.get("fim_real") or x.get("saida") or x.get("fim_legal") or x.get("fim") or "")[:4] for x in m) or (PV[n][1][:4] if n in PV else "")
    fem = str(m[0].get("cargo", "")).startswith("Diretora")
    dg = any(re.match(r"Diretor[a]?-Geral$", str(x.get("cargo", "")).strip()) for x in m)
    nome = (m[0].get("nome_completo") or n) if len(n.split()) == 1 else n
    return f"{nome} (ex-{'diretora' if fem else 'Diretor-Geral' if dg else 'diretor'}, {a}–{b})"


NOMES_CONH = None
def canon(t):
    """Nome escrito no campo relator → nome usado nas análises (pelo sobrenome); None se não reconhecer."""
    global NOMES_CONH
    if NOMES_CONH is None: NOMES_CONH = {r[0] for r in c.execute("select distinct diretor from votos")}
    t = (t or "").strip(" .;,()")
    if not t: return None
    for n in sorted(NOMES_CONH, key=len, reverse=True):
        if n.lower() == t.lower() or (len(n.split()[-1]) > 3 and n.split()[-1].lower() in [w.lower() for w in re.findall(r"[\wÀ-ú]+", t)]): return n
    return None


# ------------------------------------------------------------------ recorte e papel da entidade
def _recorte():
    """Itens do recorte: entidade parte (recorte_entidade, com o tema sensível a maiúsculas) ou, no modo setor, todo o tema do setor (foco em interessado + assunto)."""
    if MODO_SETOR:
        rs = [i for i in ALL if not RE_.BLOCO.search(f"{i['interessado'] or ''} {i['assunto'] or ''}") and not d.eh_bloco(i) and RXT.search(f"{i['interessado'] or ''} {i['assunto'] or ''}")
              and not (EXC and EXC.search(f"{i['assunto'] or ''} {i['interessado'] or ''}"))]
        return [dict(i) for i in RE_.dedup(rs)]
    its = [dict(i) for i in RE_.itens(c, EMP, DESDE)]
    return [i for i in its if not RXT or RXT.search(RE_.RAP_PERT.sub("", f"{i['assunto'] or ''} {i['resumo'] or ''}"))]  # recorte_entidade compila o tema sem o «SE» sensível a maiúsculas


def _seg(s): return sum(int(float(x)) * 60 ** k for k, x in enumerate(reversed(str(s).split(":")))) if s not in (None, "") and re.match(r"^[\d:.]+$", str(s)) else None
_MENC = {}
def mencao(i):
    """Entidade nomeada na FALA durante o item (transcrição entre o minuto do item e o do próximo): (n de menções, minuto, frase literal)."""
    if i["id"] not in _MENC:
        n, t0, fr = 0, None, ""
        a = _seg(i["ts"])
        if a is not None:
            prox = [b for b in (_seg(r[0]) for r in c.execute("select ts from itens where reuniao_id=?", (i["reuniao_id"],))) if b is not None and b > a]
            for t, tx in c.execute("select t, texto from trechos where video_id=? and t>=? and t<? order by t", (i["video_id"], a, min(prox) if prox else a + 3600)):
                for m in RXE.finditer(tx):
                    n += 1
                    if t0 is None: t0, fr = t, tx[max(0, m.start() - 70):m.end() + 70].strip()
        _MENC[i["id"]] = (n, t0, fr)
    return _MENC[i["id"]]


def papel(i):
    """(chave, texto curto) do papel da entidade no item. Fora do modo setor todo item do recorte é «parte» por construção."""
    if not MODO_SETOR: return "parte", "é parte"
    it, a, r = i["interessado"] or "", i["assunto"] or "", i["resumo"] or ""
    if RXE.search(RE_.nucleo(it) if it else a): return "parte", "é parte"
    if RXE.search(it): return "nomeada", "nomeada no interessado (não é a parte)"
    if RXE.search(a): return "assunto", "citada no assunto"
    n = mencao(i)[0]
    if n: return "discussao", f"citada na discussão ({plural(n, 'menção', 'menções')} na fala)"
    if RXE.search(r): return "resumo", "citada só no resumo"
    par = par_do_setor(i)
    return ("par", f"item do setor (par: {par})") if par else ("setor", "item do setor")


def par_do_setor(i):
    """Concorrente (empresa em «pares» do empresa.json) parte do item: só no modo setor. A legenda escreve «Ultragaz»/«Ultragás»: testa também com z→s."""
    if not (MODO_SETOR and RXP): return None
    t = f"{i['interessado'] or ''} {i['assunto'] or ''}"
    m = RXP.search(t) or RXP.search(t.replace("z", "s").replace("Z", "S"))
    return m.group(0).replace("Ultragaz", "Ultragás") if m else None


# ------------------------------------------------------------------ processos
def _wj(a, b): return (lambda x, y: len(x & y) / max(1, len(x | y)))(set(re.findall(r"\w{5,}", (a or "").lower())), set(re.findall(r"\w{5,}", (b or "").lower())))


def rotulo_proc(k, lst):
    """Nº do processo; sem nº legível, o id da matéria (REH, CP, PA…) e, na falta, a sessão e o item (ex.: «RD 1184, item 2»), que localizam o processo no vídeo."""
    if prazos.chave(k) == k: return k
    for i in lst[::-1]:
        ids = sorted(RG.ids_materia(f"{i['assunto']} {i['processo']}"))
        if ids:
            t, n, y = ids[0]
            return f"{t.upper() if t != 'desp' else 'Despacho'} {n:,}".replace(",", ".") + (f"/{y}" if y else "")
    for i in lst[::-1]:
        m = re.search(r"\bPA\s*\d+/\d{4}", f"{i['item']} {i['assunto']}")
        if m: return re.sub(r"\s+", " ", m.group(0))
    if lst: return f"{re.sub(chr(92) + 's*[(][^)]*[)]', '', sess(lst[-1]))}, item {str(lst[-1]['item'])[:14]}"
    return "sem nº legível"


def _agrupar(its, MAN):
    """Processo = nº do processo (com os aliases do cliente, números lidos de forma diferente pela legenda e sessões sem nº juntos pelo assunto);
    item parado em retirada/adiamento/vista leva, no mesmo processo, a decisão posterior da MESMA matéria (dossie_regras.mesma_materia)."""
    ALI, ITEM_PROC = MAN.get("_processos_alias", {}), MAN.get("_item_processo", {})
    gr = collections.OrderedDict()
    for i in its:
        k = ITEM_PROC.get(str(i["id"])) or prazos.chave(i["processo"]); k = ALI.get(k, k) if k else k
        gr.setdefault(k or f"nº não identificado ({i['data'][:10]}, item {i['item']})", []).append(i)
    for k in list(gr):  # mesmo processo lido com nº diferente pela legenda, ou sem nº na mesma sessão: junta pelo assunto parecido
        if k not in gr: continue
        for k2 in list(gr):
            if k2 == k or k2 not in gr or k not in gr: continue
            if any(_wj(x["assunto"], y["assunto"]) >= 0.5 and (x["data"][:10] == y["data"][:10] or "não identificado" in k2 or "não identificado" in k
                   or (lambda m1, m2: bool(m1 and m2 and m1.group() == m2.group()))(re.search(r"/\d{4}-\d{2}", x["processo"] or ""), re.search(r"/\d{4}-\d{2}", y["processo"] or ""))) for x in gr[k] for y in gr[k2]):
                keep, drop = (k, k2) if "não identificado" not in k else (k2, k)
                gr[keep] = sorted({x["id"]: x for x in gr[keep] + gr[drop]}.values(), key=lambda x: (x["data"], x["id"])); del gr[drop]
    for k in gr: gr[k] = sorted(gr[k], key=lambda x: (x["data"], x["id"]))
    # sessões do mesmo nº de processo que o recorte não pegou (ex.: sem a entidade no interessado) entram na linha do tempo: é o mesmo processo
    for k in list(gr):
        if prazos.chave(k) == k:
            ids = {x["id"] for x in gr[k]}
            gr[k] = [dict(x) for x in RE_.dedup(sorted(gr[k] + [dict(x) for x in APAR.get(k, []) if x["id"] not in ids], key=lambda x: (x["data"], x["id"])))]
    for k, lst in gr.items():  # parado sem decisão → decisão posterior da mesma matéria
        if not lst or DF.classe(lst[-1]["resultado"]) not in DF.SEM_DECISAO: continue
        u = lst[-1]; ii = RG.ids_materia(u["assunto"])
        cand = [j for j in ALL if j["data"][:10] > u["data"][:10] and str(j["item"]).lower() != "bloco" and DF.eh_decisao(j["resultado"]) and RG.mesma_materia(u, j)]
        if cand:
            j = min(cand, key=lambda j: (j["data"][:10], -len(ii & RG.ids_materia(j["assunto"])), j["id"])); lst.append(dict(j, _depois=True))
    ids_dep = {i["id"] for lst in gr.values() for i in lst if i.get("_depois")}
    for k in list(gr):  # a sessão de decisão que também caiu no recorte como processo próprio é absorvida (docs/erros_documentos.md 24)
        if k in gr and not any(i.get("_depois") for i in gr[k]) and gr[k] and all(i["id"] in ids_dep for i in gr[k]): del gr[k]
    return gr


def _proc(k, lst, pj):
    """Ficha do processo: sessões (mais antigas → mais recentes), situação, prazo, papel da entidade, tema."""
    lst = sorted(lst, key=lambda x: (x["data"], x["id"]))
    u = lst[-1] if lst else None
    cls = DF.classe(u["resultado"]) if u else None
    aberto = (not lst) or cls in DF.SEM_DECISAO
    datas = sorted({x["data"][:10] for x in lst})
    dec = next((x for x in lst[::-1] if DF.eh_decisao(x["resultado"])), None)
    fim = datetime.date.fromisoformat(dec["data"][:10]) if (dec and not aberto) else HOJE
    dias = (fim - datetime.date.fromisoformat(datas[0])).days if datas else None
    tema = tema_prazo(k, lst)
    return {"k": k, "rot": rotulo_proc(k, lst), "lst": lst, "u": u, "cls": cls, "aberto": aberto, "datas": datas, "n_sess": len(datas), "dias": dias, "decisao": dec if not aberto else None,
            "tema": tema, "pj": pj, "papel": (papel(u) if u else ("", "")), "legivel": prazos.chave(k) == k, "depois": any(x.get("_depois") for x in lst)}


def rot(i):
    """(rótulo factual, classe) do item pelo campo resultado (desfecho.rotulo_item). Classe «outro» = resultado misto: o texto vem ao lado."""
    r, k = DF.rotulo_item(c, i["id"])
    return ("Ver resultado" if k == "outro" else r), k


def assunto_de(p, n):
    pj = p["pj"] or {}
    if pj.get("sigiloso"): return "processo sigiloso (assunto não exibido)"
    t = pj.get("titulo") or (p["u"]["assunto"] if p["u"] else "")
    return corte(limpa(t), n)


# ------------------------------------------------------------------ prazo (analista-prazos: n, mediana, faixa, mín–máx, posição; n < 20 = amostra pequena)
def _xs(tema):
    src = MEMB.get(tema, {}) if tema else DUR
    return sorted(x for x, t, n, ok in src.values() if ok and n > 1 and x > 1)


def estat(tema):
    """{n, mediana, p25, p75, min, max, xs, rot, pool} do tema; sem base (menos de 5 processos com mais de uma sessão), cai no conjunto de todos os temas da agência."""
    if tema in _EST: return _EST[tema]
    e = prazos.estatistica(MEMB[tema], tema) if tema and tema in MEMB else None
    pool = False
    if not e: e = prazos.estatistica(DUR); pool = True
    if not e: _EST[tema] = None; return None
    xs = _xs(None if pool else tema)
    _EST[tema] = dict(e, xs=xs, min=xs[0], pool=pool, rot=("todos os temas da agência" if pool else rtema(tema)))
    return _EST[tema]


def tema_prazo(k, lst):
    """Tema do processo para comparar prazo: entre os temas do 1º item, o que tem base (5 ou mais processos) e é o mais frequente no recorte da empresa."""
    ap = sorted(APAR.get(k, []), key=lambda x: (x["data"], x["id"]))
    ts = ITEM_TEMAS.get(ap[0]["id"], []) if ap else (ITEM_TEMAS.get(lst[0]["id"], []) if lst else [])
    ok = [t for t in ts if estat(t) and not estat(t)["pool"]]
    if not ok: return ts[0] if ts else None
    return max(ok, key=lambda t: (TEMA_REC.get(t, 0), -ts.index(t)))


def prazo_de(p):
    """Compara o processo com os semelhantes: posição na faixa, percentil e, se em aberto, o que os semelhantes que passaram do mesmo tempo levaram a mais (estimativa)."""
    r = {"dias": p["dias"], "n_sess": p["n_sess"], "e": None, "pos": None, "pct": None, "faixa": None, "texto": ""}
    if not p["lst"]: r["texto"] = f"sem sessão da diretoria na base até {fmtd(ULT)}: ainda não há prazo a comparar"; return r
    if not p["legivel"] or p["dias"] is None: r["texto"] = "nº do processo não legível na legenda: sem comparação de prazo"; return r
    e = estat(p["tema"]); r["e"] = e
    if not e: r["texto"] = "sem base comparável (menos de 5 processos semelhantes com mais de uma sessão)"; return r
    if p["aberto"]:
        base = datetime.date.fromisoformat(p["datas"][0])
        mais = [x - p["dias"] for x in e["xs"] if x > p["dias"]]
        r["pct"] = round(100 * sum(1 for x in e["xs"] if x <= p["dias"]) / e["n"])
        if len(mais) >= 3:
            q = statistics.quantiles(mais, n=4, method="inclusive") if len(mais) >= 5 else (min(mais), statistics.median(mais), max(mais))
            lo, hi = (q[0], q[2]) if len(mais) >= 5 else (min(mais), max(mais))
            r["faixa"] = (HOJE + datetime.timedelta(days=round(lo)), HOJE + datetime.timedelta(days=round(hi)), len(mais), statistics.median(mais))
        r["pos"] = "acima" if p["dias"] > e["p75"] else "abaixo" if p["dias"] < e["p25"] else "dentro"
    elif p["n_sess"] > 1:
        r["pct"] = round(100 * sum(1 for x in e["xs"] if x <= p["dias"]) / e["n"])
        r["pos"] = "acima" if p["dias"] > e["p75"] else "abaixo" if p["dias"] < e["p25"] else "dentro"
    else: r["texto"] = "decidido na 1ª sessão (sem vista, retirada ou retorno): fora da comparação"
    return r


# ------------------------------------------------------------------ votos e falas
def _vencido(v, rv):
    """O nome do diretor aparece na lista de «vencidos» do resultado da ata (ex.: «vencidos Pietro Mendes e Symone Araújo»)."""
    m = re.search(r"vencid[oa]s?\s*:?\s*([^).;]*)", rv or "", re.I)
    if not m: return False
    return any(re.search(r"\b" + re.escape(w) + r"\b", m.group(1), re.I) for w in re.findall(r"[\wÀ-ú]+", v["diretor"]) if len(w) > 3)


def voto_cel(v, i):
    cat = v["categoria"]; rv = i["resultado"] or ""; venc = DF.relator_vencido(rv) or _vencido(v, rv)
    if v["eh_relator"] or cat == "relator": return "Relator(a)" + (", vencido(a)" if venc else "")
    t = ROT_VOTO.get(cat)
    if not t: return "—"
    return t + (" (vencido)" if cat == "acompanha" and venc else "")


def fala(i):
    """Melhor fala LITERAL do item, com link no minuto: relator primeiro, só trecho_tipo fala_no_minuto, só a 1ª fala (a seguinte é de outra pessoa),
    relator só com fala de voto, nada dirigido ao próprio votante, sem nome de advogado (docs/erros_documentos.md 12, 48, 49, 65)."""
    dirs = {m["diretor"].split()[0].lower() for m in MAND}
    for v in c.execute("select * from votos where item_id=? and trecho is not null and trecho!='' and trecho_tipo='fala_no_minuto' order by eh_relator desc, id", (i["id"],)):
        its_ = re.findall(r"\bitem (\d+)", v["trecho"], re.I)
        if its_ and str(i["item"]).split()[-1] not in its_: continue
        seg = [x.strip() for x in v["trecho"].split(">>") if x.strip()]
        tr = seg[0] if seg else v["trecho"]
        if FALA_FORA.search(tr) or len(tr) < 30: continue
        if not FALA_VOTO.search(corte(tr, 150)): continue
        if re.search(r"\bdiretor(a)?\s+" + re.escape(v["diretor"].split()[0]), tr[:80], re.I): continue
        tr = re.sub(r"\b(doutora?|Dra?\.?)\s+([A-ZÁÉÍÓÚ][a-záéíóúãõç]+)", lambda m: m.group(0) if m.group(2).lower() in dirs else "[representante]", tr)
        return {"quem": v["diretor"], "rel": bool(v["eh_relator"] or v["categoria"] == "relator"), "voto": voto_cel(v, i), "texto": corte(tr, 150),
                "link": mapa_tema.link(i["video_id"], v["ts"] or i["ts"], v["trecho_t"])}
    return None


def casos_semelhantes(p, ids_recorte, n=3):
    """Casos semelhantes a um processo: decididos, com ligação de tema E de entidade (itens do recorte; no modo setor, o tema do setor, com os pares marcados).
    Se o recorte tem menos de 2, completa com «precedente setorial» (mesmo tema, outra parte) rotulado (skill recorte-entidade, item 5)."""
    txt = (p["pj"] or {}).get("titulo") or (p["u"]["assunto"] if p["u"] else "") or ""
    mesmos = {x["id"] for x in p["lst"]}
    kk = {prazos.chave(x["processo"]) for x in p["lst"]} - {None}
    out, vistos = [], set()
    def aceita(x):
        i = ALL_ID.get(x["id"])
        if not i or x["id"] in mesmos or d.eh_bloco(i) or "não lido" in (i["assunto"] or ""): return None
        if prazos.chave(i["processo"]) in kk or not DF.eh_decisao(i["resultado"]): return None
        if RXT and not RXT.search(RE_.RAP_PERT.sub("", f"{i['assunto'] or ''} {i['resumo'] or ''}")): return None
        ch = prazos.chave(i["processo"]) or (i["data"][:10], str(i["item"]))
        if ch in vistos: return None
        return i
    cands = similares.similares(AG, txt, 80) if txt else []
    for x in cands:
        i = aceita(x)
        if i and i["id"] in ids_recorte: vistos.add(prazos.chave(i["processo"]) or (i["data"][:10], str(i["item"]))); out.append((i, "recorte"))
        if len(out) >= n: break
    if len(out) < 2:
        for x in cands:
            i = aceita(x)
            if i and i["id"] not in ids_recorte: vistos.add(prazos.chave(i["processo"]) or (i["data"][:10], str(i["item"]))); out.append((i, "setorial"))
            if len(out) >= n: break
    return out


# ------------------------------------------------------------------ cobertura
def _n_sessoes():
    """Sessões distintas desde DESDE: datas vizinhas (≤ 1 dia) com o mesmo nº e tipo são partes da mesma sessão."""
    ss = []
    for dt, nm in sorted({(r[0][:10], str(r[1] or "")) for r in c.execute("select data, numero from reunioes where data>=? and coalesce(formato, '') not like '%comemorativ%'", (DESDE,)) if re.match(r"\d{4}-\d{2}-\d{2}", r[0] or "")}):
        mn = re.match(r"\s*(\d+)", nm); k = (mn.group(1) if mn else "", "E" if re.search(r"extraordin|RPE", nm, re.I) else "O"); d0 = datetime.date.fromisoformat(dt)
        if ss and k[0] and ss[-1][1] == k and (d0 - ss[-1][0]).days <= 1: continue
        ss.append((d0, k))
    return len(ss)


def _videos():
    """Vídeos de diretoria no canal desde DESDE: (total, analisados, com texto sem análise, sem texto)."""
    V = []
    for l in open(f"{D}/videos.jsonl", encoding="utf-8"):
        if not l.strip(): continue
        x = json.loads(l)
        ano_t = max([int(a) for a in re.findall(r"\b(20[12]\d)\b", x.get("titulo", ""))] or [0])
        if x.get("tipo") == "diretoria" and not x.get("duplicata_de") and ((x.get("data") or "") >= DESDE or (not x.get("data") and ano_t >= int(DESDE[:4]))): V.append(x)
    tx = lambda v: os.path.exists(f"{D}/transcricoes/{v['id']}.json"); an = lambda v: os.path.exists(f"{D}/analise/{v['id']}.analise.json")
    a = sum(1 for v in V if an(v)); t = sum(1 for v in V if tx(v) and not an(v)); s = len(V) - a - t
    return len(V), a, t, s, sum(1 for v in V if not tx(v) and not an(v) and os.path.exists(f"{D}/sem_legenda.jsonl") and v["id"] in {json.loads(l)["id"] for l in open(f"{D}/sem_legenda.jsonl", encoding="utf-8") if l.strip()})


ENT = ("parte", "nomeada", "assunto", "discussao", "resumo")  # papéis em que a empresa aparece no item (modo setor)
LINHAS_MAX = 13  # layout: linhas de 1 linha que cabem na página 2 junto com a legenda visual
N_FOCO = 3       # layout: processos em foco (linha do tempo, prazo e casos semelhantes)


# ------------------------------------------------------------------ CSS local (design.py não é editado)
def _css():
    d.CSS += f"""
.tt.cmp{{margin-bottom:.06in;table-layout:fixed}}.tt.cmp td{{padding:2px 8px;line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}.tt.cmp th{{padding:4px 8px}}.tt.cmp.qw td{{white-space:normal}}
.pill{{display:inline-block;font-size:9.5pt;font-weight:600;border-radius:999px;padding:1px 9px;white-space:nowrap;line-height:1.35}}.pill.dec{{background:{d.AZUL};color:#fff}}.pill.abt{{background:{d.LILAS};color:{d.AZUL}}}.pill.sem{{background:{d.FIO};color:{d.TINTA}}}
.tl{{width:100%;border-collapse:collapse;font-size:10.5pt;table-layout:fixed}}.tl th{{text-align:left;font-weight:500;color:{d.AZUL};font-size:9.5pt;letter-spacing:.06em;text-transform:uppercase;background:#E6EEF5;border-bottom:2px solid {d.AZUL};padding:5px 8px}}
.tl td{{border-bottom:1px solid {d.FIO};padding:6px 8px;vertical-align:top;line-height:1.35}}.tl tr:nth-child(even) td{{background:#F4F7FA}}.tl .ev b{{font-weight:600;color:{d.AZUL}}}.tl .ev span{{display:block;color:{d.CINZA};font-size:9.5pt}}.tl .ev i{{display:block;font-style:normal;color:{d.TINTA};font-size:9.5pt;margin-top:2px}}
.tl .ev span.pill{{display:inline-block;font-size:9.5pt;margin-top:2px;color:{d.AZUL}}}.tl .ev span.pill.dec{{color:#fff}}.tl .pc{{font-weight:600;color:{d.AZUL}}}.tl .as{{display:block;color:{d.TINTA};font-size:9.5pt;margin-top:3px}}.tl .hj{{font-size:10pt}}
.pzg3{{display:grid;grid-template-columns:repeat(3,1fr);gap:.3in}}.pzc{{border-top:2px solid {d.LILAS};padding:.06in 0 .06in}}.pzc b.k{{font-size:10.5pt;color:{d.AZUL};font-weight:600}}.pzc .big{{font-size:20pt;font-weight:300;color:{d.AZUL};line-height:1.05}}.pzc p{{margin:.03in 0 0;font-size:10.5pt;line-height:1.3}}.pzc .est{{font-size:9.5pt;color:{d.AZUL2};font-weight:600;letter-spacing:.04em;text-transform:uppercase}}
.pbg{{display:grid;grid-template-columns:1fr 1fr;gap:0 .45in}}
.pbar{{display:grid;grid-template-columns:1.75in 1fr .55in .5in;gap:8px;align-items:center;font-size:10.5pt;margin:3px 0}}.pbar .bt{{position:relative;height:13px;background:{d.NEVOA};border-radius:7px}}.pbar .iqr{{position:absolute;top:0;bottom:0;background:{d.TONS[3]};border-radius:7px}}.pbar .md{{position:absolute;top:-3px;width:4px;height:19px;background:{d.AZUL};border-radius:2px}}.pbar em{{font-size:9.5pt;color:{d.CINZA};font-style:normal}}.pbar.dest span:first-child{{font-weight:600;color:{d.AZUL}}}
.lgx{{font-size:9.5pt;color:{d.CINZA};margin-bottom:.06in}}.lgx i{{display:inline-block;width:16px;height:9px;margin:0 4px 0 10px;border-radius:3px;background:{d.TONS[3]};vertical-align:middle}}.lgx i.m{{width:4px;height:13px;background:{d.AZUL};border-radius:2px}}
.vm{{width:100%;border-collapse:collapse;font-size:10.5pt;table-layout:fixed}}.vm th{{text-align:left;font-weight:500;color:{d.AZUL};font-size:9.5pt;background:#E6EEF5;border-bottom:2px solid {d.AZUL};padding:4px 6px;vertical-align:bottom;line-height:1.2}}.vm td{{border-bottom:1px solid {d.FIO};padding:3px 6px;vertical-align:top;line-height:1.3}}
.vm tr.gh td{{background:{d.NEVOA};color:{d.AZUL};font-weight:600;border-bottom:1px solid {d.AZUL2};padding:4px 6px}}.vm td.v{{text-align:center;font-size:10pt}}.vm td.v.r{{font-weight:600;color:{d.AZUL}}}.vm td.v.x{{font-weight:600;color:{d.TINTA};background:{d.LILAS}}}.vm .ini{{display:inline-block;width:.26in;height:.26in;border-radius:50%;background:{d.NEVOA};color:{d.AZUL2};font-size:9pt;line-height:.26in;text-align:center;margin-right:4px;font-weight:600}}.vm th small{{display:block;color:{d.CINZA};font-size:9pt;font-weight:400}}.vm .mt{{display:block;color:{d.CINZA};font-size:9.5pt}}
.qa2{{display:grid;grid-template-columns:1fr 1fr;gap:.12in .35in}}.qa2 .it{{border-top:2px solid {d.LILAS};padding:.06in 0 .06in}}.qa2 .it b.q{{display:block;font-size:10.5pt;color:{d.AZUL};font-weight:600}}.qa2 .it p{{margin:.03in 0 0;font-size:10.5pt;line-height:1.35}}
"""


# ------------------------------------------------------------------ páginas
def _status_pill(p):
    if not p["lst"]: return '<span class="pill sem">Sem sessão na diretoria</span>'
    r, k = rot(p["u"])
    return f'<span class="pill {"abt" if p["aberto"] else "dec"}">{E(r)}</span>'


def pag_processos(PR, total, limite, partes, chips, n_base_proc):
    sem_pj = not PJ
    linhas = []
    for p in PR:
        u = p["u"]
        sit = _status_pill(p)
        cel = [fmtd(u["data"]) if u else "—", f'<b>{E(p["rot"])}</b>', E(assunto_de(p, cap(27 if MODO_SETOR else 36))), sit, str(p["n_sess"]) if p["lst"] else "—"]
        if MODO_SETOR: cel.append(E(("par: " + par_do_setor(u)) if (u and papel(u)[0] == "par") else (p["papel"][1].split(" (")[0] if p["papel"][1] else "—")))
        pj = p["pj"]
        cel.append(E("cliente: " + (pj.get("etapa_sei") or "etapa a informar") if pj else "exemplo (processo público)"))
        linhas.append(cel)
    cab = ["Última sessão", "Processo", "Assunto", "Situação", "Sessões"] + ([f"{NOME_EMP}"] if MODO_SETOR else []) + ["Origem"]
    larg = (["9%", "14%", "27%", "13%", "6%", "13%", "18%"] if MODO_SETOR else ["10%", "14%", "36%", "14%", "6%", "20%"])
    tab = d.tabela(cab, linhas, larg).replace('class="tt"', 'class="tt cmp"')
    leg = d.legenda_visual((len(PR), "processos no raio-X"), partes, chips)
    rod = ("Recorte: " + EMP.get("recorte_rotulo", "itens da agência em que a entidade é parte") + ". " + ((f"Mostrados {len(PR)} de {total} no recorte: os {sum(1 for p in PR if p['papel'][0] in ENT)} em que {NOME_EMP} aparece e os mais recentes do setor. " if MODO_SETOR and any(p["papel"][0] in ENT for p in PR) else f"Mostrados os {len(PR)} mais recentes de {total} no recorte. ") if total > len(PR) else "")
           + ("Origem «exemplo (processo público)»: o cliente ainda não informou os seus processos. " if sem_pj else (f"Os {sum(1 for p in PR if p['pj'])} primeiros são os processos informados pelo cliente; " + ("os demais, «exemplo (processo público)» do recorte, para comparação. " if any(not p["pj"] for p in PR) else "") if True else ""))
           + f"Situação = campo «resultado» da ata na última sessão; vista, retirada e adiamento não são decisão. Base até a reunião de {fmtd(ULT)}.")
    return d.tecnica("01 · Processos", f"Onde está cada processo: {sum(1 for p in PR if p['aberto'])} em aberto e {sum(1 for p in PR if not p['aberto'])} com decisão", leg + tab, AG, rod)


def _ev_cel(e, mais=False):
    lk = f' <a href="{e["link"]}">▶ minuto</a>' if e.get("link") else ""
    rot_ = f'<span class="pill {e["cls"]}">{E(e["rot"])}</span>' if e.get("rot") else '<span class="pill sem">SEI (cliente)</span>'
    tx = f'<i>{E(corte(limpa(e["txt"]), 78 if not mais else 150))}</i>' if e.get("txt") and (mais or e.get("k") == "outro" or not e.get("rot")) else ""
    return f'<div class="ev"><b>{fmtd(e["data"])}</b>{lk}<span>{E(e["quem"])}</span>{rot_}{tx}</div>'


def eventos(p):
    ev = [dict(data=a["data"], quem="SEI, informado pelo cliente", rot=None, cls="sem", txt=a["texto"], link=None, k="sei", id=0) for a in (p["pj"] or {}).get("andamentos", [])] if not (p["pj"] or {}).get("sigiloso") else []
    for i in p["lst"]:
        r, k = rot(i)
        ev.append(dict(data=i["data"][:10], quem=f"{sess(i)} · item {str(i['item'])[:14]}", rot=r, cls=("abt" if k in DF.SEM_DECISAO else "dec"), txt=i["resultado"], link=mapa_tema.link(i["video_id"], i["ts"]), k=k, id=i["id"]))
    return sorted(ev, key=lambda e: (e["data"], e["id"]), reverse=True)


def hoje_de(p):
    if not p["lst"]: return f"Sem sessão na diretoria na base até {fmtd(ULT)}."
    if p["aberto"]:
        t = f"Sem retorno à pauta na base até {fmtd(ULT)}."
        return t + (f" Próxima reunião oficial: {fmtd(CAL[0]['data'])}." if CAL else "")
    return f"Decidido em {fmtd(p['decisao']['data'])}. Recurso e cumprimento depois da decisão não são monitorados nesta base."


def notas_obs(FOCO, PZ):
    """«O que observar» (skill notas-ao-cliente): só fatos que existem, no máximo 4, por urgência. Cada um sai da base."""
    out = []
    if CAL:
        x = CAL[0]; virt = x.get("formato") == "virtual" or x.get("transmitida") is False
        pauta = ("pauta publicada: " + f'<a href="{x["pauta"]}">link</a>') if x.get("pauta") else f"pauta não localizada nas pautas publicadas pela {NAG} até {fmtd(HOJE)}"
        out.append((x["data"], f"<b>{fmtd(x['data'])}</b> · próxima reunião oficial ({E(str(x.get('formato') or 'formato não informado'))}); {pauta}." + (" Sem transmissão: o resultado só aparece na ata." if virt else "")))
    else: out.append(("9", f"Próxima reunião oficial: não localizada no calendário oficial da {NAG} até {fmtd(HOJE)}."))
    por_rel = collections.OrderedDict()
    for p in FOCO:  # mandato do relator da última sessão (processos em aberto); o mesmo relator em dois processos vira uma nota só
        if not p["aberto"] or not p["u"]: continue
        rel = canon(p["u"]["relator"] or "")
        m = next((x for x in MAND if rel and x["diretor"] == rel), None)
        fim = str((m or {}).get("saida") or (m or {}).get("fim_legal") or "")[:10]
        if m and fim and fim < HOJE.isoformat(): por_rel.setdefault((rel, "saiu", fim), []).append(p["rot"])
        elif m and fim and fim <= (HOJE + datetime.timedelta(days=120)).isoformat() and m.get("situacao") != "substituta": por_rel.setdefault((rel, "termina", fim), []).append(p["rot"])
    for (rel, kind, fim), rots in por_rel.items():
        lista = " e ".join(f"<b>{E(r)}</b>" for r in rots)
        if kind == "saiu": out.append((fim, f"{lista}: o relator da última sessão, {E(nomed(rel))}, já não integra a diretoria (mandato até {fmtd(fim)}); ao voltar, o processo pode mudar de relator."))
        else: out.append((fim, f"{lista}: o mandato do relator ({E(rel)}) termina em <b>{fmtd(fim)}</b>; se o processo voltar depois, pode mudar de relator."))
    for a_ in range(len(FOCO)):  # vínculo entre processos: citam a mesma norma (REH/CP/AI…)
        for b_ in range(a_ + 1, len(FOCO)):
            ia = RG.ids_materia(" ".join(x["assunto"] or "" for x in FOCO[a_]["lst"])); ib = RG.ids_materia(" ".join(x["assunto"] or "" for x in FOCO[b_]["lst"]))
            com = sorted(x for x in ia if any(x[0] == y[0] and x[1] == y[1] and (x[2] == y[2] or not x[2] or not y[2]) for y in ib))
            if com and len(com) <= 3 and FOCO[a_]["rot"] != FOCO[b_]["rot"]:
                t, n_, y = com[0]
                out.append(("9", f"<b>{E(FOCO[a_]['rot'])}</b> e <b>{E(FOCO[b_]['rot'])}</b> citam a mesma matéria ({t.upper() if t != 'desp' else 'Despacho'} {n_:,}".replace(",", ".") + (f"/{y}" if y else "") + "): o que a diretoria decidir num pode valer para o outro."))
    out.sort(key=lambda x: x[0])
    return [("", "", t) for _, t in out[:4]]


def pag_timeline(FOCO, PZ):
    linhas = ""
    for p in FOCO:
        ev = eventos(p)[:3]
        cels = "".join(f"<td>{_ev_cel(e, mais=(k == 0))}</td>" for k, e in enumerate(ev)) + "<td></td>" * (3 - len(ev))
        pill = _status_pill(p)
        origem = ' · exemplo (processo público)' if not p["pj"] else ' · cliente (SEI)'
        linhas += (f'<tr><td><span class="pc">{E(p["rot"])}</span> {pill}<span class="as">{E(assunto_de(p, 96))}</span><span class="as" style="color:{d.CINZA}">{E(papel_txt(p))}{origem}</span></td>{cels}<td class="hj">{E(hoje_de(p))}</td></tr>')
    cab = "<tr><th style='width:23%'>Processo</th><th style='width:20%'>Última etapa</th><th style='width:19%'>Etapa anterior</th><th style='width:19%'>Antes disso</th><th>Hoje</th></tr>"
    obs = d.notas_box(notas_obs(FOCO, PZ))
    n_ab = sum(1 for p in FOCO if p["aberto"])
    return d.tecnica("02 · Linha do tempo", f"Últimas etapas dos {len(FOCO)} processos em foco, da mais recente para a mais antiga", f'<table class="tl">{cab}{linhas}</table>{obs}', AG,
                     f"Etapa = sessão da diretoria em que o processo foi pautado, com o «resultado» da ata; ▶ abre o vídeo no minuto do item. Em foco: {'os em aberto e, para completar, ' if n_ab else ''}os mais recentes{' do recorte' if MODO_SETOR else ''}"
                     + (f" que citam {NOME_EMP}" if MODO_SETOR else "") + ". Fora da linha do tempo: sessões sem legenda e circuitos deliberativos." + (" Etapas do SEI vêm do cliente." if PJ else ""))


def papel_txt(p):
    if not MODO_SETOR: return f"{NOME_EMP} é parte"
    k, t = p["papel"]
    return f"{NOME_EMP}: {t}" if k != "setor" and k != "par" else t


def pag_prazo(FOCO, PZ, temas_foco):
    # cartões: um por processo em foco (3 colunas)
    cards = ""
    for p, r in zip(FOCO, PZ):
        e = r["e"]; head = f'<b class="k">{E(p["rot"])}</b> {_status_pill(p)}'
        if not e or r["pos"] is None:
            corpo = f'<p><span class="big">{p["dias"] if p["dias"] is not None else "—"}</span> dias</p><p>{E(r["texto"] or "sem comparação de prazo para este processo")}</p>'
        else:
            nb = " (n baixo: amostra pequena)" if e["n"] < 20 else ""
            ref = f'{E(e["rot"])}, n={e["n"]}{nb}: mediana <b>{e["mediana"]:.0f}</b> dias, faixa típica {e["p25"]:.0f} a {e["p75"]:.0f}, mínimo {e["min"]}, máximo {e["max"]}'
            pos = {"acima": "acima da faixa típica", "abaixo": "abaixo da faixa típica", "dentro": "dentro da faixa típica"}[r["pos"]]
            est_txt = ""
            if p["aberto"]:
                est_txt = (f'<p><span class="est">estimativa</span> decisão entre <b>{fmtd(r["faixa"][0])}</b> e <b>{fmtd(r["faixa"][1])}</b>: dos {r["faixa"][2]} semelhantes que passaram de {p["dias"]} dias, a decisão levou mais {r["faixa"][3]:.0f} dias (mediana).</p>'
                           if r["faixa"] else '<p><span class="est">estimativa</span> sem data: menos de 3 semelhantes passaram do mesmo tempo; o prazo já está além do observado.</p>')
            corpo = (f'<p><span class="big">{p["dias"]}</span> dias {"em aberto, desde a 1ª sessão" if p["aberto"] else "da 1ª sessão até a decisão"} · {plural(p["n_sess"], "sessão", "sessões")}</p>'
                     f'<p><b>{pos}</b>, percentil {r["pct"]} dos semelhantes · {ref}</p>{est_txt}')
        cards += f'<div class="pzc">{head}{corpo}</div>'
    topo = f'<h3>O prazo de cada processo em foco</h3><div class="pzg3">{cards}</div>'
    # barras: mediana e faixa típica por tema (os temas dos processos em foco primeiro)
    est = [(t, estat(t)) for t in MEMB]; est = [(t, e) for t, e in est if e and not e["pool"]]
    est = sorted(sorted(est, key=lambda x: (x[0] not in temas_foco, -x[1]["n"]))[:8], key=lambda x: x[1]["mediana"])
    mx = max([e["p75"] for _, e in est] + [1])
    bar = lambda t, e: f'<div class="pbar{" dest" if t in temas_foco else ""}"><span>{E(rtema(t))}</span><span class="bt"><i class="iqr" style="left:{100 * e["p25"] / mx:.0f}%;width:{max(100 * (e["p75"] - e["p25"]) / mx, 1):.0f}%"></i><i class="md" style="left:{100 * e["mediana"] / mx:.0f}%"></i></span><b>{e["mediana"]:.0f} d</b><em>n={e["n"]}</em></div>'
    if est:
        h = (len(est) + 1) // 2
        base = (f'<h3>Dias da 1ª sessão até a decisão, por tema</h3><div class="lgx"><i></i>faixa típica (25% a 75%)<i class="m"></i>mediana · n = processos com mais de uma sessão (um processo pode contar em mais de um tema) · em negrito, o tema dos processos em foco</div>'
                f'<div class="pbg"><div>{"".join(bar(t, e) for t, e in est[:h])}</div><div>{"".join(bar(t, e) for t, e in est[h:])}</div></div>')
    else: base = "<h3>Dias da 1ª sessão até a decisão, por tema</h3><p>Sem base comparável por tema (menos de 5 processos com mais de uma sessão em cada tema).</p>"
    pool = any(r["e"] and r["e"]["pool"] for r in PZ)
    rod = ("Prazo = da 1ª sessão da diretoria até a decisão (campo «resultado»), só processos com mais de uma sessão (vista, retirada, retorno), desde " + DESDE_TXT + "; duração de 0 a 1 dia fica fora. Semelhantes = mesmo tema na agência"
           + ("; sem 5 processos no tema, vale o conjunto de todos os temas" if pool else "") + ". Estimativa, não certeza: não inclui o tempo na área técnica nem circuito deliberativo. n < 20 = amostra pequena.")
    return d.tecnica("03 · Prazo", "Inteligência de prazo: quanto tempo a diretoria leva e onde cada processo está", topo + base, AG, rod)


def pag_semelhantes(FOCO, ids_recorte):
    cols = [n for n in BOARD]
    def cab(n):
        m = next((x for x in MAND if x["diretor"] == n and (x.get("fim_legal") or x.get("fim") or "9") >= HOJE.isoformat()), {})
        cargo = re.sub(r"\s*\([^)]*\)|;.*", "", m.get("cargo") or "")
        ini = "".join(w[0] for w in n.split()[:2] if w[0].isalpha()).upper()
        return f'<th><span class="ini">{E(ini)}</span>{E(n)}<small>{E(cargo)}</small></th>'
    corpo, usados = "", set()
    ncol = len(cols)
    for p in FOCO:
        cand = [(i, t) for i, t in casos_semelhantes(p, ids_recorte, n=8) if i["id"] not in usados]
        com_voto = lambda i: any(r_[0] in BOARD for r_ in c.execute("select diretor from votos where item_id=? and categoria not in ('nao_votou','outro','nao_captado')", (i["id"],)))
        cs = sorted(enumerate(cand), key=lambda x: (x[1][1] != "recorte", not com_voto(x[1][0]), x[0]))[:2]  # caso do recorte primeiro; entre eles, os que têm voto de diretor de hoje
        cs = [x[1] for x in sorted(cs, key=lambda x: (x[1][0]["data"][:10], x[1][0]["id"]), reverse=True)]
        if not cs: continue
        usados |= {i["id"] for i, _ in cs}
        n_s = sum(1 for _, t in cs if t == "setorial")
        corpo += f'<tr class="gh"><td colspan="{ncol + 3}">Para {E(p["rot"])} ({E(assunto_de(p, 64))}): {plural(len(cs), "caso semelhante", "casos semelhantes")}' + (f" ({n_s} precedente setorial: outra parte, mesmo tema)" if n_s else "") + '</td></tr>'
        for i, tipo in cs:
            r, k = rot(i)
            vs = {v["diretor"]: v for v in c.execute("select * from votos where item_id=?", (i["id"],))}
            cel = "".join((lambda v: f'<td class="v{" r" if v and (v["eh_relator"] or v["categoria"] == "relator") else (" x" if v and (v["categoria"] in ("vencido", "diverge", "revisor_diverge") or "vencid" in voto_cel(v, i)) else "")}">{E(voto_cel(v, i)) if v else "—"}</td>')(vs.get(n)) for n in cols)
            ex = [(n, v) for n, v in vs.items() if n not in BOARD and v["categoria"] not in ("nao_votou", "outro", "nao_captado")]
            rel = canon(i["relator"] or "") or (i["relator"] or "").strip(" ,;") or "não identificado"
            ex_txt = ""
            if rel not in BOARD and rel != "não identificado": ex_txt = f"Relatou: {nomed(rel)}"
            outros = [(n, v) for n, v in ex if n != rel]
            if outros:
                ct = collections.Counter(voto_cel(v, i) for n, v in outros)
                ex_txt += ("; " if ex_txt else "") + ", ".join(f"{q} {PL_VOTO.get(t, (t.lower(), t.lower()))[0 if q == 1 else 1]}" for t, q in ct.most_common())
            pk = papel(i)[0] if MODO_SETOR else ""
            ctx = f"{NOME_EMP}: {papel(i)[1].split(' (')[0]}. " if pk in ENT else (f"par: {par_do_setor(i)}. " if pk == "par" else "")
            corpo += (f'<tr><td><b>{fmtd(i["data"])}</b> · {E(re.sub(r"\s*\([^)]*\)", "", sess(i)))}, item {E(str(i["item"])[:12])}<span class="mt">{E(ctx)}{E(corte(limpa(i["assunto"]), max(20, cap(30, 9.5) - len(ctx))))}</span></td>'
                      f'<td>{E(r)}</td>{cel}<td>{E(ex_txt) or "—"}</td></tr>')
    wc = 7.2
    cab_h = f'<tr><th style="width:{100 - wc * ncol - 10 - 24:.0f}%">Caso (data, sessão, item e assunto)</th><th style="width:10%">Resultado</th>{"".join(cab(n) for n in cols)}<th style="width:24%">Voto dos ex-diretores (e relator)</th></tr>'
    tab = f'<table class="vm">{cab_h}{corpo}</table>'
    return d.tecnica("04 · Casos semelhantes", "Casos semelhantes decididos e o voto de cada diretor", tab, AG,
                     "Voto lido da análise de cada reunião; «acompanhou» vem da proclamação do item, sem fala própria. Caso = item decidido do recorte da empresa (mesmo tema e entidade) ou, se faltarem, «precedente setorial». «—» = não votou ou ainda não era diretor. Em lilás: voto vencido ou divergência.")


def pag_busca(its, falas_rows, perguntas):
    tot = c.execute("select count(*) from itens i join reunioes r on r.id=i.reuniao_id where r.data>=?", (DESDE,)).fetchone()[0]
    nv = c.execute("select count(*) from votos v join itens i on i.id=v.item_id join reunioes r on r.id=i.reuniao_id where r.data>=?", (DESDE,)).fetchone()[0]
    nums = d.numeros([(f"{tot:,}".replace(",", "."), f"itens de pauta da {NAG} ({DESDE_TXT} a {mm_aaaa(ULT)})"), (f"{nv:,}".replace(",", "."), "votos registrados, por diretor"),
                      (f"{_n_sessoes():,}".replace(",", "."), "sessões da diretoria lidas (datas distintas)"), (f"{len(DUR):,}".replace(",", "."), "processos com número legível na base")])
    qa = "".join(f'<div class="it"><b class="q">{E(q)}</b><p>{a}</p></div>' for q, a in perguntas)
    tab = d.tabela(["Sessão", "Processo e assunto", "Resultado", "Relator(a)", "Fala no minuto (legenda automática)"], falas_rows, ["10%", "28%", "10%", "14%", "38%"]).replace('class="tt"', 'class="tt cmp qw"')
    return d.tecnica("05 · Busca e banco", "O banco à disposição: o que ele responde sobre os seus processos", nums + f'<div class="qa2">{qa}</div><h3>Exemplo do que a base devolve: as decisões mais recentes do recorte, com a fala</h3>{tab}', AG,
                     "Busca por processo, empresa, tema ou diretor; cada resposta traz sessão, item, voto, resultado e link no minuto. Cada número vem do recorte desta empresa, com o n. Legenda automática: nomes e números podem estar errados.")


def pag_cobertura(its, PR, total_proc):
    nv, na, nt, ns, nsl = _videos()
    leg = d.legenda_visual((nv, f"vídeos de diretoria no canal desde {DESDE_TXT}"), [(na, "analisados, item a item"), (nt, "com texto, ainda sem análise"), (ns, "sem texto (sem legenda ou aguardando transcrição do áudio)")],
                           [f"{_n_sessoes()} sessões (datas distintas) de {DESDE_TXT} a {mm_aaaa(ULT)}", "atualizado até " + fmtd(ULT), "n baixo: " + f"{len(its)} itens no recorte" if len(its) < 20 else ""])
    q = (QL.resumo(AG) or "taxa da conferência cega não disponível para esta agência").replace("**", "").replace("→ ", "")
    lac = "".join(f"<li><b>{a} parcial:</b> a agência publicou ≈{v['por_data']:.0f} clipes por data (um por item) e {v['n_sem']} ainda não foram lidos; os itens de {a} estão subcontados.</li>" for a, v in LAC.items())
    falta = []
    falta.append(f"<li><b>Base:</b> a 1ª sessão lida é de {fmtd(INI_BASE)} e a última, de {fmtd(ULT)}; nada antes ou depois disso está nestas contagens.</li>")
    falta.append(("<li><b>Etapa no SEI e área técnica:</b> não localizado na lista de processos do cliente até " + fmtd(HOJE) + ". Para ativar, o cliente informa os números dos seus processos (e andamentos); os dados dele aparecem marcados «informado pelo cliente».</li>") if not PJ else
                 f"<li><b>SEI do cliente:</b> {len(PJ)} processos informados (fonte: {E(', '.join(sorted({str(x.get('fonte') or 'informado pelo cliente') for x in PJ.values()}))[:120])}); o que não foi informado fica «a informar».</li>")
    falta.append((f"<li><b>Calendário oficial:</b> próxima reunião em {fmtd(CAL[0]['data'])}; pauta " + ("publicada" if CAL[0].get("pauta") else f"não localizada nas pautas publicadas pela {NAG} até {fmtd(HOJE)}") + ".</li>") if CAL else f"<li><b>Calendário oficial:</b> não localizado no calendário oficial da {NAG} até {fmtd(HOJE)}.</li>")
    falta.append(f"<li><b>Fora da base:</b> itens sigilosos, circuitos deliberativos e votos escritos completos (SEI) não estão nos vídeos; {plural(ns, 'vídeo', 'vídeos')} sem texto{f' ({nsl} aguardando a transcrição do áudio)' if nsl else ''}.</li>")
    corpo = (leg + f'<div class="qa2"><div class="it"><b class="q">Conferência cega (amostra de itens lida por um 2º leitor)</b><p>{E(q)}. Mede a consistência entre dois leitores da mesma legenda, não a verdade absoluta.</p></div>'
             f'<div class="it"><b class="q">Prazos e previsões</b><p>Estimativas e inferências, com n e faixa; não substituem a publicação oficial nem orientação jurídica. A legenda do YouTube é automática: nomes, números e valores podem estar errados.</p></div></div>'
             f'<h3>O que não está coberto</h3><ul class="arr">{lac}{"".join(falta)}</ul>')
    rod = f"Recorte: {EMP.get('recorte_rotulo', 'itens da agência em que a entidade é parte')}; {len(its)} itens e {total_proc} processos no recorte (n). Fontes públicas: vídeos oficiais, pautas e calendário da agência."
    return d.tecnica("06 · Cobertura", "Cobertura e como ler: até onde vai a base e o que falta", corpo, AG, rod)


# ------------------------------------------------------------------ montagem
def main(P):
    P = P.rstrip("/")
    _init(P)
    _css()
    MAN = ld(f"{P}/desfechos_manuais.json", {})
    its = _recorte()
    ids_recorte = {i["id"] for i in its}
    TEMA_REC.update(t for i in its for t in ITEM_TEMAS.get(i["id"], []))
    gr = _agrupar(its, MAN)
    for k in PJ: gr.setdefault(k, [])
    todos = [_proc(k, lst, PJ.get(k)) for k, lst in gr.items()]  # os do cliente (processos.json) primeiro; os públicos do recorte entram como «exemplo (processo público)»
    todos.sort(key=lambda p: (p["pj"] is not None, p["u"]["data"][:10] if p["u"] else "9999-99-99", p["u"]["id"] if p["u"] else 0), reverse=True)
    lim = min(int(EMP.get("limite_raio_x") or 15), LINHAS_MAX)
    cli = [p for p in todos if p["pj"] is not None][:lim]
    ents = [p for p in todos if MODO_SETOR and p["pj"] is None and p["papel"][0] in ENT][:max(1, (lim - len(cli)) // 3)]  # modo setor: os processos em que a empresa aparece entram mesmo se não estão entre os mais recentes
    pub = sorted(ents + [p for p in todos if p["pj"] is None and p not in ents][:max(0, lim - len(cli) - len(ents))], key=lambda p: (p["u"]["data"][:10] if p["u"] else "", p["u"]["id"] if p["u"] else 0), reverse=True)
    PR = cli + pub  # cliente primeiro (ordem do mais recente ao mais antigo), depois os exemplos públicos
    if not PR: sys.exit("nenhum processo no recorte")
    # em foco (até 3): com nº legível (o prazo depende dele); em aberto primeiro; no modo setor, os que citam a empresa; depois os com mais de uma sessão; sempre do mais recente ao mais antigo
    def ordem(p):
        ent = MODO_SETOR and p["papel"][0] in ENT; multi = p["n_sess"] > 1
        dt = p["u"]["data"][:10] if p["u"] else "0000-00-00"
        return (p["pj"] is None, not p["legivel"], not p["aberto"], not (ent and multi), not ent, not multi, "".join(chr(255 - ord(ch)) if ch.isdigit() else ch for ch in dt))
    FOCO = sorted(PR, key=ordem)[:N_FOCO]
    PZ = [prazo_de(p) for p in FOCO]
    # contas do cabeçalho: decididos na 1ª sessão + decididos depois + em aberto = processos
    n_ab = sum(1 for p in PR if p["aberto"]); n_dep = sum(1 for p in PR if not p["aberto"] and p["n_sess"] > 1); n_dec1 = len(PR) - n_ab - n_dep
    ent_n = sum(1 for i in its if papel(i)[0] in ("parte", "nomeada", "assunto", "discussao", "resumo")) if MODO_SETOR else 0
    n_multi = sum(1 for i in its if MODO_SETOR and re.search(r"diesel|gasolina|etanol|combust[ií]veis|querosene|asfalto|\bGNV\b|biodiesel|lubrificante|derivados|g[aá]s natural|produtos", i["assunto"] or "", re.I))
    chips = [(f"{NOME_EMP}: nomeada em {ent_n} de {len(its)} itens do setor" if MODO_SETOR else ""),
             (f"{plural(len(PR), 'processo', 'processos')}" + (f", de {len(todos)} no recorte" if len(todos) > len(PR) else "") + (": n baixo" if len(PR) < 20 else ""))]
    if MODO_SETOR and n_multi: chips[0] += f"; em {n_multi} o tema é um entre vários produtos"
    partes = [(n_dec1, "decididos na 1ª sessão"), (n_dep, "decididos depois (vista, retirada, retorno)"), (n_ab, "em aberto: vista, retirada, adiamento ou sem pauta")]
    # capa
    e_pool = estat(None); e_tema = max((estat(p["tema"]) for p in FOCO if p["tema"] and estat(p["tema"]) and not estat(p["tema"])["pool"]), key=lambda e: e["n"], default=None) or e_pool
    kpi3 = (f'{e_tema["mediana"]:.0f} dias', f"mediana até a decisão ({e_tema['rot']}; n={e_tema['n']} processos com mais de uma sessão)") if e_tema else (_n_sessoes(), "sessões de diretoria lidas")
    SETOR = EMP.get("setor") or d.SETOR_AG.get(AG) or ""
    KIT = d.kit(SETOR); foto = EMP.get("foto_capa") if EMP.get("foto_capa") and os.path.exists(EMP["foto_capa"]) else KIT["capa"]
    exemplo = "Exemplo com dados públicos" if not PJ else "Processos do cliente e dados públicos"
    S = [d.capa(foto, EMP.get("foco", "50% 55%"), f"Raio-X dos processos · {NAG}", "Raio-X dos Processos", f"{NOME_EMP} · status, linha do tempo e prazo de cada processo",
                f"{exemplo} · reuniões públicas da diretoria de {DESDE_TXT} a {fmtd(ULT)} · emitido em {HOJE:%d/%m/%Y} · estimativas não são certeza",
                [(len(PR), f"processos no raio-X" + (f" (os mais recentes de {len(todos)} no recorte)" if len(todos) > len(PR) else "")), (f"{n_ab} de {len(PR)}", "em aberto: vista, retirada, adiamento ou sem pauta"), kpi3, (fmtd(ULT), "última reunião na base")],
                logo_cliente=EMP.get("logo"))]
    S.append(pag_processos(PR, len(todos), lim, partes, chips, len(DUR)))
    S.append(pag_timeline(FOCO, PZ))
    S.append(pag_prazo(FOCO, PZ, {p["tema"] for p in FOCO}))
    S.append(pag_semelhantes(FOCO, ids_recorte))
    # busca e banco: perguntas respondidas pela própria base (cada uma com n)
    perguntas = []
    if e_tema: perguntas.append((f"Quanto tempo a diretoria leva num processo como {'os do setor' if MODO_SETOR else 'os meus'}?", f"Mediana de <b>{e_tema['mediana']:.0f} dias</b> da 1ª sessão até a decisão, faixa típica {e_tema['p25']:.0f} a {e_tema['p75']:.0f} dias ({E(e_tema['rot'])}; n={e_tema['n']} processos com mais de uma sessão){' (amostra pequena)' if e_tema['n'] < 20 else ''}."))
    relc = collections.Counter(canon(i["relator"] or "") or (i["relator"] or "").strip(" ,;") for i in its if (i["relator"] or "").strip(" ,;"))
    if relc: perguntas.append((f"Quem costuma relatar {'os itens do setor' if MODO_SETOR else 'os meus itens'}?", E("; ".join(f"{nomed(k)} {v}" for k, v in relc.most_common(3))) + f" (3 mais frequentes, de {sum(relc.values())} itens com relator identificado em {len(its)} no recorte)."))
    sem_dec = sum(1 for i in its if DF.classe(i["resultado"]) in DF.SEM_DECISAO); vista = sum(1 for i in its if DF.classe(i["resultado"]) == "vista"); ret = sum(1 for i in its if DF.classe(i["resultado"]) == "retirado")
    perguntas.append((f"Quantos {'itens do setor' if MODO_SETOR else 'itens'} ficam sem decisão na sessão?", f"<b>{sem_dec} de {len(its)}</b> itens do recorte tiveram retirada, adiamento, vista ou ficaram sem deliberação ({vista} com vista, {ret} retirados de pauta)" + ("" if len(its) >= 20 else "; n baixo") + "."))
    tem = collections.Counter(rtema(t) for i in its for t in ITEM_TEMAS.get(i["id"], []))
    if tem: perguntas.append((f"Em que tipos de matéria {'o setor aparece' if MODO_SETOR else 'a empresa aparece'}?", E("; ".join(f"{k} {v}" for k, v in tem.most_common(4))) + f" (4 mais frequentes, de {len(its)} itens do recorte; um item pode ter mais de um tema)."))
    falas_rows = []
    for i in sorted([x for x in its if DF.eh_decisao(x["resultado"])], key=lambda x: (x["data"], x["id"]), reverse=True):
        f_ = fala(i)
        if not f_: continue
        r, k = rot(i); rel = canon(i["relator"] or "") or (i["relator"] or "").strip(" ,;") or "não identificado"
        falas_rows.append([f"{fmtd(i['data'])}<br>{E(sess(i))}, item {E(str(i['item'])[:12])}", f'<b>{E(prazos.chave(i["processo"]) or rotulo_proc("", [i]))}</b><br>{E(corte(limpa(i["assunto"]), 80))}', E(r), E(nomed(rel)),
                           f'<b>{E(nomed(f_["quem"]))}</b>, {"relator(a)" if f_["rel"] else f_["voto"].lower()}: <i>«{E(f_["texto"])}»</i> <a href="{f_["link"]}">▶ minuto</a>'])
        if len(falas_rows) >= 2: break
    S.append(pag_busca(its, falas_rows, perguntas))
    S.append(pag_cobertura(its, PR, len(todos)))
    out = f"{P}/raio_x_processos"
    d.documento(S, f"Raio-X dos Processos: {NOME_EMP}", out)
    print(out + ".pdf", len(S), "páginas", os.path.getsize(out + ".pdf") // 1024, "KB")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
