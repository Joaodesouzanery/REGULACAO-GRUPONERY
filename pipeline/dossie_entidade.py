"""Dossiê de uma ENTIDADE/EMPRESA num tema da agência (ex.: ONS em transmissão na ANEEL), para prospecção completa (não demo).
Uso: python3 pipeline/dossie_entidade.py <ag> "<regex entidade>" "<regex tema>" "<título>" --marca iris|circle|nery [--desde 2018-01-01] [--slug ons]
Seções: capa · diretoria atual (foto, mandato, minibio, formação) · processos por tema e ano · decisões relevantes com voto de cada diretor
e fala no minuto · como cada diretor atual vota · prazos · o que não está coberto. Regras: skill relatorio-escritorio. Saída fora do git."""
import sys, os, re, json, glob, datetime, collections, statistics, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import previsao, mapa_tema, prazos, design as d
num = lambda n: f"{n}ª" if str(n).isdigit() else re.sub(r"Reuni[aã]o P[uú]blica Ordin[aá]ria( da Diretoria)?( da ANEEL)?( de)?", "RPO", re.sub(r"Reuni[aã]o P[uú]blica Extraordin[aá]ria( da Diretoria)?( de)?", "RPE", str(n)))
from desfecho import desfecho_item, rotulo
E = d.E
arg = lambda k, x=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else x
AG, RXE, RXT, TIT = sys.argv[1].lower(), re.compile(sys.argv[2]), re.compile(sys.argv[3], re.I), sys.argv[4]
d.MARCA = arg("--marca") or sys.exit("Informe --marca (pergunte ao usuário).")
DESDE = arg("--desde", "2018-01-01"); EXC = re.compile(arg("--excluir"), re.I) if arg("--excluir") else None; D = "data" if AG == "antt" else f"data/{AG}"
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip("-")
OUT = f"clientes/_prospeccao/{arg('--slug') or slug(TIT)}"; os.makedirs(OUT, exist_ok=True)
fmtd = lambda s: datetime.date.fromisoformat(str(s)[:10]).strftime("%d/%m/%Y") if s and len(str(s)) >= 10 else (s or "—")
def corte(t, n):
    """Corta no fim de frase (se houver uma depois de 60% do limite) ou de palavra, e fecha parênteses abertos."""
    t = t or ""
    if len(t) <= n: return t
    a = t[:n]; m = max(a.rfind(". "), a.rfind("; "))
    a = a[:m + 1] if m >= n * 0.6 else a.rsplit(" ", 1)[0].rstrip(",;:( ") + "…"
    return a + ")" * max(0, a.count("(") - a.count(")"))
pct = lambda x: f"{x:.0f}".replace(".", ",")
limpa = lambda t: re.sub(r"\s*\((?:(?:[A-ZÁÉÍÓÚÂÊÔÃÕ][a-záéíóúâêôãõç]+|de|da|do|dos|das)\.?\s){1,5}[A-ZÁÉÍÓÚÂÊÔÃÕ][a-záéíóúâêôãõç]+\)", "", _limpa(t))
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
motivo = lambda i: (f"citada {NCIT(i)} vezes na discussão" if NCIT(i) >= 3 else "citada (não é interessada)") if i.get("_cit") else ("parte" if not globals().get("_dest") else ("a empresa em destaque é nomeada no item" if _dest.search(f"{i['interessado']} {i['assunto']}") else "item do setor (a empresa em destaque não é nomeada)"))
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
intr = lambda i: _bal(limpa(re.sub(r"\(\s*\)", "", re.sub(r"[;,]\s*sustenta[cç][aã]o (?:oral )?de [^;)]*", "", sem_orgao(i["interessado"]), flags=re.I)))) + (f" ({NOME_CITADA or 'entidade'} citada, não é interessada" + (f"; {NCIT(i)} menções na discussão)" if NCIT(i) >= 3 else ")") if i.get("_cit") else (f" ({NOME_CITADA or 'entidade'} é parte)" if not globals().get('_dest') or _dest.search(f"{i['interessado']}") else " (item do setor)"))
_NOME = r"[A-ZÁÉÍÓÚÂÊÔ][a-záéíóúâêôãõç]+(?:\s+(?:de|da|do|dos)?\s*[A-ZÁÉÍÓÚÂÊÔ][a-záéíóúâêôãõç]+)+"
TR = lambda s: "<i>trecho não exibido</i>" if re.search(r"conflito de interesse", s or "", re.I) else f"<i>«{E(corte(semnome(s), 80))}»</i>"
semnome = lambda s: "trecho não exibido" if re.search(r"conflito de interesse", s or "", re.I) else re.sub(r"\b(Dr|Dra|doutora?)\.?\s+" + _NOME, r"\1 […]", re.sub(_NOME + r"(?=,?\s+(?:pela|da|na)\s+sustenta)", "[…]", s or ""))
ORGAO = re.compile(r"^\s*(S[A-Z]{2,3}|SFT|SRT|SRG|SCT|STD|SGM|SEM|SRM|SFF|SFE|Procuradoria( Federal)?( junto à ANEEL)?|ANEEL|Diretoria|área técnica)(\s*/ANEEL)?\s*$", re.I)
_sem_afet = lambda t: ";".join(x for x in re.split(r";", t or "") if not re.search(r"\bafetad", x, re.I))
def sem_orgao(t):
    """Tira do campo interessado os órgãos da própria ANEEL (SFT, SRT, Procuradoria…): nunca são interessados."""
    return "; ".join(x.strip() for x in re.split(r";", t or "") if x.strip() and not ORGAO.match(x))
def nucleo_int(t):
    t = re.sub(r"[;,]?\s*sustenta[cç](?:[aã]o|[oõ]es)[^;)]*", "", _sem_afet(t), flags=re.I)
    # lista de empresas entre parênteses depois de um coletivo («transmissoras (Eletrobras, Chesf…)», «licitadas (inclui Eletronorte)»): são partes
    t = re.sub(r"((?:transmissoras|empresas|concession[aá]rias|geradoras|distribuidoras|agentes|recorrentes|requerentes|licitadas)[^();]{0,50})\(((?:[^()]|\([^()]*\))*)\)", r"\1, \2", t, flags=re.I)
    # sigla da própria razão social entre parênteses («Companhia Hidro Elétrica do São Francisco (Chesf)»): é a parte, não um ativo citado
    t = re.sub(r"((?:S\.?A\.?|Ltda\.?|Companhia|Centrais|El[eé]tric[ao]s?|Energia|Transmiss[aã]o|Francisco|Brasil)\s*)\(([A-Za-zÀ-ú][\w .-]{1,25})\)", r"\1 \2 ", t)
    while re.search(r"\([^()]*\)", t): t = re.sub(r"\([^()]*\)", "", t)
    return sem_orgao(t)
def filtrar(RXE, RXT, DESDE):
    IT = [i for i in c.execute("select i.*, r.data, r.numero, r.video_id from itens i join reunioes r on r.id=i.reuniao_id where r.data>=? order by r.data, i.id", (DESDE,))
          if not re.search(r"\bdiversos\b|circuito deliberativo|^\s*bloco", f"{i['interessado']} {i['assunto']}", re.I) and RXT.search(re.sub(r"Relat[oó]rio de An[aá]lise de Perturba[cç][aã]o\s*(\(RAP\))?|\(RAP\)", "", " ".join(x or "" for x in (i["assunto"], i["resumo"])), flags=re.I))
          and not (EXC and EXC.search(f"{i['assunto']} {i['interessado']}")) and (RXE.search(i["interessado"] or i["assunto"] or "") or citada_no_debate(i, RXE))]
    nv = lambda i: len(list(c.execute("select 1 from votos where item_id=?", (i["id"],))))
    out = []
    for i in IT:  # mesma reunião gravada duas vezes (partes, duplicatas, data trocada em 1 dia): fica o item com mais votos
        di = datetime.date.fromisoformat(i["data"][:10]); ki = prazos.chave(i["processo"]); it_n = str(i["item"]).split()[-1]
        _w2 = lambda s: set(re.findall(r"\w{5,}", (s or "").lower()))
        dup = next((j for j in out if abs((datetime.date.fromisoformat(j["data"][:10]) - di).days) <= 2 and (str(j["item"]).split()[-1] == it_n or (ki and prazos.chave(j["processo"]) == ki)
                    or (len(_w2(j["assunto"]) | _w2(i["assunto"])) > 0 and len(_w2(j["assunto"]) & _w2(i["assunto"])) / len(_w2(j["assunto"]) | _w2(i["assunto"])) >= 0.6))), None)
        if not dup: out.append(i)
        elif nv(i) > nv(dup): out[out.index(dup)] = i
    out = [dict(i) for i in out]
    for i in out:  # parte só se a entidade está no núcleo do campo interessado (fora de sustentações, parênteses e «afetados»)
        if not RXE.search(nucleo_int(i["interessado"]) if i["interessado"] else (i["assunto"] or "")):
            i["_cit"] = True
    out = [i for i in out if not i.get("_cit") or RXE.search(i["assunto"] or "") or RXE.search(_sem_afet(i["interessado"]))]  # sem menção visível no assunto nem como citada no interessado: fora
    return sorted(out, key=lambda i: (i["data"], i["id"]))
IT = filtrar(RXE, RXT, DESDE)
X_RXE = re.compile(arg("--extra-entidade")) if arg("--extra-entidade") else None
IT2 = filtrar(X_RXE, re.compile(arg("--extra-tema") or sys.argv[3], re.I), arg("--extra-desde", "2025-06-01")) if X_RXE else []
if not IT: sys.exit("nenhum item")
VOT = {i["id"]: list(c.execute("select * from votos where item_id=? order by eh_relator desc, id", (i["id"],))) for i in IT + IT2}
NAO_DEC = re.compile(r"\s*(retirad|pedido de vista|vista|sobrestad|adiad|convertid)", re.I)
DES = {i["id"]: desfecho_item(c, i["id"]) for i in IT + IT2}
RESV = {i["id"]: i["resultado"] or "" for i in IT + IT2}
ALL = list(c.execute("select i.id, i.processo, i.assunto, i.resultado, r.data from itens i join reunioes r on r.id=i.reuniao_id where r.data>=? order by r.data", (DESDE,)))
_W = lambda t: set(re.findall(r"\w{4,}", (t or "").lower()))
def depois(i):
    if DES[i["id"]] != "pendente" and not NAO_DEC.match(i["resultado"] or "") and not re.search(r"suspens|sem proclama", i["resultado"] or "", re.I): return None
    k = prazos.chave(i["processo"]); a = _W(i["assunto"])
    cand = []
    for j in ALL:
        if j["data"] <= i["data"] or NAO_DEC.match(j["resultado"] or "") or desfecho_item(c, j["id"]) == "pendente": continue
        kk = bool(k and prazos.chave(j["processo"]) == k); sim = len(a & _W(j["assunto"])) / len(a | _W(j["assunto"])) if a else 0
        if kk or sim >= 0.4:
            if cand and j["data"][:10] != cand[0][2]["data"][:10]: break
            cand.append((kk, sim, j))
    return max(cand, key=lambda x: (x[0], x[1]))[2] if cand else None  # mesma sessão com vários candidatos (ex.: REH 2.846 × REH 2.845/2.847): processo igual, depois o assunto mais parecido
DEP = {i["id"]: depois(i) for i in IT + IT2}
_ABS = {DEP[i["id"]]["id"] for i in IT if DEP[i["id"]]}
IT = [i for i in IT if i["id"] not in _ABS]  # a decisão posterior aparece no cartão da 1ª sessão («→ decidido depois, em …»), não em cartão próprio nem conta duas vezes
for _j in [DEP[i["id"]] for i in IT if DEP[i["id"]]]:
    RESV.setdefault(_j["id"], _j["resultado"] or "")
    if _j["id"] not in VOT: VOT[_j["id"]] = list(c.execute("select * from votos where item_id=? order by eh_relator desc, id", (_j["id"],)))
def votos_dir(nome):
    """Votos do diretor no recorte: itens da sessão + a decisão em sessão posterior (vencido/divergência no julgamento final conta);
    relatoria de item retirado de pauta não é decisão e não conta (docs/erros_documentos.md)."""
    out = []; _vis = set()
    for i in IT:
        _sess_div = False
        for v in VOT[i["id"]]:
            if v["diretor"] != nome: continue
            if re.match(r"\s*retirad", i["resultado"] or "", re.I) and v["categoria"] in ("relator", "outro", "nao_votou"): continue
            out.append(v); _vis.add(v["id"]); _sess_div = _sess_div or v["categoria"] in ("vencido", "diverge", "revisor_diverge")
        j = DEP[i["id"]]
        if j:  # mesmo caso: a divergência na 1ª sessão e o «vencido» no julgamento final contam uma vez só; a mesma decisão posterior não conta duas vezes
            for v in VOT[j["id"]]:
                if v["diretor"] != nome or v["id"] in _vis or v["categoria"] in ("relator", "acompanha", "revisor_acompanha"): continue
                if _sess_div and v["categoria"] in ("vencido", "diverge", "revisor_diverge"): continue
                out.append(v); _vis.add(v["id"])
    return out
def vista_conferida(i, v):
    """Autor da vista só vale se a ata/resultado o nomeia ou se a transcrição o identifica pelo nome; senão, «não identificado na gravação»."""
    nm = [w for w in v["diretor"].split() if len(w) > 3]
    if any(re.search(w, i["resultado"] or "", re.I) for w in nm): return True
    return any(re.search(rf"vistas?[^.]{{0,60}}\\b(diretora?|presidente)\\s+{w}|{w}[^.]{{0,40}}vistas?", v["trecho"] or "", re.I) for w in nm)
def res(i):
    j = DEP[i["id"]]
    if j: return f"{re.sub(r'^pendente:?\s*', '', (i['resultado'] or '').split(';')[0])} → decidido depois, em {fmtd(j['data'])}: {j['resultado'] or ''}"
    vs = [v["diretor"] for v in VOT[i["id"]] if v["categoria"] == "vista" and "identific" not in v["diretor"] and vista_conferida(i, v)]
    if DES[i["id"]] == "pendente" and re.search(r"vista", i["resultado"] or "", re.I) and not vs: return "pendente: pedido de vista (quem pediu: não identificado na gravação); ainda sem decisão"
    if re.match(r"\s*retirad", i["resultado"] or "", re.I): return (i["resultado"] or "") + " (sem retorno à pauta até a última reunião analisada; pode voltar)"
    return f"pendente, em vista de {', '.join(vs)}; ainda sem decisão" if DES[i["id"]] == "pendente" and vs else (i["resultado"] or "")
dec = [i for i in IT if DES[i["id"]] != "pendente" and not NAO_DEC.match(i["resultado"] or "")]  # decididos na própria sessão
div = [i for i in dec if any(v["categoria"] in ("vencido", "revisor_diverge", "diverge") for v in VOT[i["id"]])]  # item com voto divergente/vencido (o voto-vista vencedor também marca divergência do relator)
vist = [i for i in IT if any(v["categoria"] == "vista" for v in VOT[i["id"]])]
# status final (inclui o que foi decidido depois, em outra sessão)
_maio = lambda t: bool(re.search(r"maioria|vencid", t or "", re.I))
dec_dep = [i for i in IT if DEP.get(i["id"])]
div_dep = [i for i in dec_dep if _maio(DEP[i["id"]]["resultado"])]
dec = [i for i in dec if not DEP.get(i["id"])] + dec_dep; div = [i for i in div if not DEP.get(i["id"])] + div_dep  # sem contar o mesmo item duas vezes
N_SESS = len(dec) - len(dec_dep)
def _div_regra(v):
    _r = (RESV.get(v["item_id"]) or "").lower() if "RESV" in globals() else ""
    if v["categoria"] == "revisor_diverge" and any(x["categoria"] == "vencido" and x["diretor"] != v["diretor"] for x in VOT.get(v["item_id"], [])) and not any(x["categoria"] == "vencido" and x["diretor"] == v["diretor"] for x in VOT.get(v["item_id"], [])): return False  # voto-vista que prevaleceu (outro ficou vencido)
    if v["categoria"] in ("revisor_diverge", "diverge") and re.search(r"voto-vista|voto vista|nos termos do voto", _r) and not re.search(r"voto-vista[^.;]{0,40}vencid", _r): return False  # mesma regra nos cartões da seção 01 e na tabela da seção 04
    return (v["categoria"] in ("vencido", "revisor_diverge", "diverge") or "vencid" in (v["voto"] or "").lower()) 
FINAL = {i["id"]: (desfecho_item(c, DEP[i["id"]]["id"]) if DEP.get(i["id"]) else DES[i["id"]]) for i in IT}
N_PEND = len(IT) - len(dec)  # tudo o que não foi decidido (nem na sessão nem depois): 107 = decididos + pendentes
numr = lambda i: (f"{i['numero']}ª RPO {i['data'][:4]}" if str(i["numero"]).isdigit() else num(i["numero"]))
GRUPOS = [("Operação do sistema, perturbações e resposta da demanda", r"perturba[cç][aã]o|blecaute|apag[aã]o|sandbox|resposta (da|de) demanda|acionamento intermediado"), ("Indisponibilidade e parcela variável", r"indisponib|parcela vari[aá]vel|\bPVI\b|desligament"), ("RAP, receitas e tarifas de transmissão", r"(?<!An[aá]lise de Perturba[cç][aã]o )(?<!Perturba[cç][aã]o \()\bRAP\b(?! \d+/\d{4})|receita anual|TUST|tarifa"),
          ("Recursos, penalidades e fiscalização", r"\bmulta|caducidade|auto de infra|penalid"),
          ("Outorgas, reforços e ampliações", r"refor[cç]o|amplia[cç]|outorga|autoriza|leil[aã]o|concess"), ("Acesso e conexão", r"acesso|conex|\bCUST\b|\bCCT\b"),
          ("Procedimentos de Rede e regulação", r"procedimentos de rede|subm[oó]dulo|regulament|resolu[cç][aã]o normativa|consulta p|audi[eê]ncia p"),
          ("Recursos, penalidades e fiscalização", r"recurso|multa|auto de infra|penalid|fiscaliza")]
SETOR = arg("--setor", "transmissão")
_dest = re.compile(arg("--destaque"), re.I) if arg("--destaque") else None
_dl = [i for i in IT if _dest and _dest.search(f"{i['interessado']} {i['assunto']} {i['resumo']}")]
DEST_TXT = (f"<b>{arg('--destaque-nome', 'A entidade em destaque')}</b> aparece nominalmente em {len(_dl)} desses itens" + (" (" + ", ".join(fmtd(i['data']) for i in sorted(_dl, key=lambda x: x['data'], reverse=True)[:4]) + ")" if _dl else "") + "; nos demais, o item é do setor (outras distribuidoras ou regra geral). ") if _dest else ""
if arg("--grupos"): GRUPOS = [tuple(x) for x in json.load(open(arg("--grupos")))]
OUTROS = f"Outros temas de {SETOR}"
grupo = lambda i: next((g for g, rx in GRUPOS if re.search(rx, f"{i['assunto']} {i['resumo']}", re.I)), OUTROS)
board, ult = previsao.colegiado_atual(c)
MAND = json.load(open(f"{D}/mandatos.json")) if os.path.exists(f"{D}/mandatos.json") else []
board = d.ordem_diretoria(board, MAND)
_VISTOS = set()
def nomed(n):
    """Nome do diretor; ex-diretor recebe «(ex-diretor, AAAA–AAAA)» na primeira citação."""
    if n in board or n in _VISTOS or "identific" in n: return n
    _VISTOS.add(n); m = [x for x in MAND if x["diretor"] == n]
    if not m: return n
    a, b = min(str(x.get("inicio") or "")[:4] for x in m), max(str(x.get("fim_legal") or x.get("fim") or "")[:4] for x in m)
    return f"{n} (ex-diretor{'a' if str(m[0].get('cargo', '')).startswith('Diretora') else ''}, {a}–{b})"
VAC = json.load(open(f"{D}/vacancias.json")) if os.path.exists(f"{D}/vacancias.json") else []
OMIT = re.compile(arg("--omitir-minibio"), re.I) if arg("--omitir-minibio") else None
_eh_sub = lambda n: any(x["diretor"] == n and "substitut" in (x.get("situacao", "") + x.get("cargo", "")).lower() for x in MAND)
N_SUB = sum(1 for n in board if _eh_sub(n)); N_TIT = len(board) - N_SUB
S = [d.capa(KIT["capa"], "50% 55%", f"Dossiê completo · {d.NOME_AG.get(AG, AG.upper())}", TIT, arg("--subtitulo", "Diretoria, processos e decisões que afetam a entidade"),
            f"Reuniões públicas da diretoria de {DESDE[:4]} a {fmtd(ult)}. Só fontes públicas.",
            [(len(IT), "itens no tema desde " + DESDE[:4]), (f"{len(dec) - len(div)} de {len(dec)}", f"sem voto divergente, de {len(dec)} itens decididos ({N_SESS} na sessão + {len(dec_dep)} em sessão posterior; {N_PEND} de {len(IT)} sem decisão)"), (f"{len(vist)} de {len(IT)}", "itens tiveram pedido de vista"), (f"{N_TIT} + {N_SUB}", f"{N_TIT} titulares + {N_SUB} substitut{'a' if N_SUB == 1 else 'os'} em exercício")], logo_cliente=arg("--logo"))]

# 1. diretoria atual
def ficha(nome):
    js = [json.load(open(f)) for f in glob.glob(f"{D}/dirigentes/*.json")]; p = next((x for x in js if x.get("diretor") == nome or x.get("nome_chave") == nome), {})
    m = next((x for x in MAND if x["diretor"] == nome and (x.get("fim_legal") or x.get("fim") or "9") >= datetime.date.today().isoformat()), {})
    foto = p.get("foto") if p.get("foto") and os.path.exists(p["foto"]) else None
    fh = f'<div class="av" style="background-image:url({d.b64(foto)});width:1.05in;height:1.05in;border-radius:50%;background-size:cover;flex:none"></div>' if foto else '<div class="av ini">' + E("".join(w[0] for w in nome.split()[:2])) + "</div>"
    V = votos_dir(nome)
    sit = m.get("situacao") or p.get("status") or ""
    _ast = " *" if (m.get("verificar") or "não conferido" in str(m.get("fonte", ""))) and not m.get("nomeacao_dou") and not m.get("ato_dou") else ""
    if "substitut" in sit:
        _m = f"<b>Em exercício como substitut{'a' if str(m.get('cargo', '')).startswith('Diretora') else 'o'}</b> desde {fmtd(m.get('inicio') or p.get('mandato_inicio'))} (designação, sem mandato próprio; {'prazo legal de 180 dias, fim do ato não localizado' if not (m.get('fim_legal') or m.get('fim') or p.get('fim')) else 'prazo até ' + fmtd(m.get('fim_legal') or m.get('fim') or p.get('fim'))}){_ast}"
    else:
        _m = f"<b>Mandato:</b> {fmtd(m.get('inicio') or p.get('mandato_inicio'))} a {fmtd(m.get('fim_legal') or m.get('fim') or p.get('fim'))}{_ast}" + (" · fim não confirmado no DOU" if "data de fim" in str(m.get("verificar", "")) + str(m.get("ato_dou", "")) or not m.get("ato_dou") else "")
    ASTER.add(nome) if _ast else None
    linhas = [_m,
              f"<b>Formação:</b> {E(corte(p.get('formacao') or '—', 230))}", E(corte(" ".join(f for f in re.split(r"(?<=[.;])\s+", p.get("minibio") or "Minibio em preparação.") if not (OMIT and OMIT.search(f))), 340)),
              f"<b>Nos itens do tema:</b> {len(V)} voto{'s' if len(V) != 1 else ''}{' (n baixo)' if len(V) < 20 else ''}, relatou {sum(1 for v in V if v['eh_relator'])}, divergiu ou vencido {sum(1 for v in V if not v['eh_relator'] and _div_regra(v))}, pediu vista {sum(1 for v in V if v['categoria'] == 'vista')}"]
    vg = next((x for x in VAC if x.get("fim") is None and nome in str(x.get("interinos", ""))), None)
    if vg:
        ant = re.search(r"mandato de ([^,)]+)", vg["cadeira"]); ant = ant.group(1).strip() if ant else ""
        nc = next((x.get("nome_completo") for x in MAND if x["diretor"] == ant), ant)
        linhas.insert(1, f"<b>Cadeira:</b> vaga de {E(nc)} (ex-diretor); titular ainda não nomeado em {datetime.date.today().strftime('%m/%Y')}")
    return d.pessoa(fh, p.get("nome_completo") or m.get("nome_completo") or nome, re.sub(r"\s*\([^)]*\)|;.*", "", m.get("cargo") or p.get("cargo") or ""), linhas)
ASTER = set()
def _card(nome):
    h = ficha(nome)  # html da ficha completa (mantido para o cálculo de ASTER)
    js = [json.load(open(f)) for f in glob.glob(f"{D}/dirigentes/*.json")]; p = next((x for x in js if x.get("diretor") == nome or x.get("nome_chave") == nome), {})
    m = next((x for x in MAND if x["diretor"] == nome and (x.get("fim_legal") or x.get("fim") or "9") >= datetime.date.today().isoformat()), {})
    foto = p.get("foto") if p.get("foto") and os.path.exists(p["foto"]) else None
    fh = f'<div class="av" style="background-image:url({d.b64(foto)});width:1.05in;height:1.05in;border-radius:50%;background-size:cover;flex:none"></div>' if foto else '<div class="av ini">' + E("".join(w[0] for w in nome.split()[:2])) + "</div>"
    linhas = re.findall(r"<p>(.*?)</p>", h, re.S)
    ln = [x for x in linhas if x.startswith("<b>Mandato") or x.startswith("<b>Em exercício") or x.startswith("<b>Cadeira")]
    ln += [x for x in linhas if x.startswith("<b>Nos itens")]
    ln = [re.sub(r" \(designação, sem mandato próprio; prazo até", " (até", x) for x in ln]
    return (fh, p.get("nome_completo") or m.get("nome_completo") or nome, re.sub(r"\s*\([^)]*\)|;.*", "", m.get("cargo") or p.get("cargo") or ""), ln)
ASTER.clear(); _cards = [_card(n) for n in board]
S.append(d.tecnica("01 · Quem decide", "Diretoria em exercício (Diretor-Geral primeiro)", d.quem_decide(_cards), AG,
                   "Fotos de fontes oficiais (gov.br); formação e minibios no quadro da diretoria. Contagens: itens deste recorte." + (f" * {', '.join(sorted(ASTER))}: datas conforme Senado e imprensa; o ato de nomeação/posse ainda não foi conferido no Diário Oficial." if ASTER else "")))

# 2. processos por tema e ano
anos = sorted({i["data"][:4] for i in IT}); cnt = collections.Counter((grupo(i), i["data"][:4]) for i in IT)
gs = list(dict.fromkeys(g for g, _ in GRUPOS)) + [OUTROS]  # o mesmo tema pode ter 2 regex: uma linha só
tab = d.tabela(["Tema"] + anos + ["Total"], [[E(g)] + [cnt[(g, a)] or "" for a in anos] + [sum(cnt[(g, a)] for a in anos)] for g in gs if any(cnt[(g, a)] for a in anos)])
S.append(d.tecnica("02 · Processos", (f"Itens por tema e ano: {len(_dl)} citam {arg('--destaque-nome', 'a empresa')} nominalmente, {len(IT) - len(_dl)} são do setor" if _dest else f"Itens por tema e ano: {sum(1 for i in IT if not i.get('_cit'))} em que é parte, {sum(1 for i in IT if i.get('_cit'))} só citada"), tab + d.grade(d.conceito("", "Desfechos (situação final de cada item)", "", texto=d.barras([(rotulo(k), v, "itens") for k, v in collections.Counter(FINAL.values()).most_common()])),
                   d.conceito("", "Como ler", "", texto=f"<p>{len(IT)} itens desde {DESDE[:4]} citam a entidade em tema de {SETOR}; {N_SESS} foram decididos na própria sessão; {len(dec_dep)} ficaram em vista, retirada ou diligência e foram decididos depois; {N_PEND} {"segue" if N_PEND == 1 else "seguem"} sem decisão posterior na base. {DEST_TXT}{arg('--recorte-texto', 'O recorte é transmissão (linhas, subestações, RAP, CUST/MUST, parcela variável); itens da entidade em geração, multas de outros temas ou comercialização não entram.')} Os {len(vist)} itens com pedido de vista (inclui os ainda pendentes) estão contados entre os decididos quando foram decididos depois. «Sem decisão ainda» = vista, retirada ou diligência sem decisão posterior. Qualidade e limites da base: seção 05.</p>"), cols=2), AG,
                   "Classificação por tema feita por palavras do assunto; um item entra no primeiro tema que casar."))
rec = [i for i in reversed(IT) if i["data"] >= (datetime.date.today() - datetime.timedelta(days=730)).isoformat()][:4]
n2 = sum(1 for i in IT if i["data"] >= (datetime.date.today() - datetime.timedelta(days=730)).isoformat())
S.append(d.tecnica("02 · Processos", f"Itens de {SETOR} mais recentes (últimos 2 anos: {n2} itens" + (", todos mostrados)" if n2 <= 4 else ", 4 mais recentes)"), d.tabela(["Sessão", "Tema", "Interessados, assunto e motivo de inclusão", "Relator", "Resultado"],
         [[f"{fmtd(i['data'])} · {numr(i)}", E(grupo(i)), E(intr(i)) + "<br>" + E(corte(limpa(i["assunto"]), 190)), E(nomed(i["relator"] or "—")), E(corte(limpa(res(i)), 130))] for i in rec], ["11%", "16%", "45%", "11%", "17%"]), AG))

# 3. decisões relevantes (divergência, vista, recurso, regra) com votos
_FIMM = {}
for _x in MAND:
    _f = _x.get("fim_real") or _x.get("saida") or _x.get("fim_legal") or _x.get("fim")
    if _f and _f > _FIMM.get(_x["diretor"], ""): _FIMM[_x["diretor"]] = _f
_DATA = {i["id"]: i["data"][:10] for i in IT}
def _vv_vence(v):
    r = (RESV.get(v["item_id"]) or "").lower()
    return v["categoria"] in ("revisor_diverge", "diverge") and re.search(r"voto-vista|voto vista|nos termos do voto", r) and not re.search(r"voto-vista[^.;]{0,40}vencid", r)
def rot(v):
    t = (v["voto"] or "").lower(); tr = (v["trecho"] or "").lower()
    if "sucessor" in t: return None
    fim = _FIMM.get(v["diretor"])
    if fim and _DATA.get(v["item_id"], "") > fim:
        return "vencido (voto proferido em sessão anterior; ex-diretor)" if ("vencid" in t or v["categoria"] == "vencido") else "voto proferido em sessão anterior (ex-diretor)"
    if _vv_vence(v): return "voto-vista vencedor"
    if "vencid" in t:
        if re.search(r"acompanho o voto[ -]vista|conforme o voto[ -]vista|voto com (o )?relator|acompanho o relator", tr): return "vencido (rótulo não confirmado pela fala)"
        return "vencido(a)"
    if v["categoria"] == "relator": return "relator(a)"
    if re.search(r"acompanha o (voto do )?relator|voto do relator", t): return "acompanhou o relator"
    if v["categoria"] in ("revisor_diverge", "diverge") and v["diretor"].split()[-1] in (RESV.get(v["item_id"]) or "") and re.search(r"voto-vista|nos termos do voto", RESV.get(v["item_id"]) or ""): return "voto-vista vencedor"
    if re.search(r"voto-vista|revisor", t) and v["categoria"] in ("revisor_diverge", "diverge"): return "divergiu (voto-vista)"
    return _rot(v)
_rot = lambda v: ("relator(a)" if v["categoria"] == "relator" else "acompanhou" if v["categoria"] == "acompanha" else "acompanhou o voto-vista" if v["categoria"] == "revisor_acompanha"
                 else "divergiu" if v["categoria"] in ("revisor_diverge", "diverge") else "vencido(a)" if v["categoria"] == "vencido" else "pediu vista" if v["categoria"] == "vista" else corte(v["voto"], 30))
peso = lambda i: (3 if i in div else 0) + (2 if i in vist else 0) + (1 if re.search(r"recurso|procedimentos de rede|regulament|resolu", i["assunto"] or "", re.I) else 0)
_cand = [i for i in sorted(IT, key=peso, reverse=True) if peso(i) > 0 and i["data"] >= arg("--casos-desde", "2022-01-01")]
_div = [i for i in _cand if i in div]; _parte = [i for i in _cand if not i.get("_cit")]
REL = sorted({i["id"]: i for i in (_div + _parte)[:8]}.values(), key=lambda i: (bool(i.get("_cit")), [-ord(ch) for ch in i["data"]]))  # entidade parte primeiro; dentro, mais recentes primeiro
MENC = [i for i in reversed(IT) if i.get("_cit") and i not in REL][:8]
GR, cur = [], []
for i in REL:
    # orçamento de linhas por página: cabeçalho do caso (≈5 linhas) + texto longo + linhas de voto; acima de 15 vai para a página seguinte
    _alt = lambda x: 5 + len(intr(x) + (x["assunto"] or "") + (x["resultado"] or "")) // 160 + max(1, len(VOT[x["id"]]))
    if cur and _alt(cur[0]) + _alt(i) > 15: GR.append(cur); cur = []
    cur.append(i)
    if len(cur) == 2: GR.append(cur); cur = []
if cur: GR.append(cur)
for g in GR:
    corpo = ""
    for i in g:
        rows, _vis = [], set()
        for v in VOT[i["id"]]:
            rv = rot(v)
            if not rv: continue
            if v["categoria"] == "vista" and not vista_conferida(i, v): rv = "vista (autor não identificado na gravação)"
            sem = (not v["trecho"]) or v["trecho"] in _vis or "sessão anterior" in rv or "não confirmado" in rv or re.search(r"não votou|pediu vista", rv) and v["categoria"] != "vista" or v["categoria"] not in ("relator", "vista", "acompanha", "revisor_acompanha", "revisor_diverge", "diverge", "vencido")
            _vis.add(v["trecho"])
            rows.append([f"<b>{E(nomed(v['diretor']))}</b>", E(rv), "trecho não localizado" if sem and v["trecho"] else ("—" if sem else f'{TR(v["trecho"])} <a href="{mapa_tema.link(i["video_id"], v["ts"] or i["ts"], v["trecho_t"])}">▶ minuto</a>')])
        if not rows: rows = [["—", "sem votação na sessão", "Retirado de pauta ou sem voto registrado; veja a decisão posterior no campo «Decisão»."]]
        corpo += (f'<h3>{fmtd(i["data"])} · {numr(i)}, item {E(str(i["item"]))} · {E(grupo(i))}</h3><p><b>Interessados:</b> {E(intr(i))}<br><b>Em julgamento:</b> {E(corte(limpa(i["assunto"] if len(i["assunto"] or "") > 45 else (i["resumo"] or i["assunto"])), 170))}<br><b>Decisão:</b> {E(corte(limpa(res(i)), 260))}<br><b>Por que está aqui:</b> {E(motivo(i))}{" · <b>vista pendente: ainda sem decisão</b>" if FINAL[i["id"]] == "pendente" else ""}</p>'
                  + d.tabela(["Diretor", "Voto", "Fala no minuto (legenda automática)"], rows, ["18%", "24%", "58%"]))
    S.append(d.tecnica("03 · Decisões", "Divergência, vista, recurso e regra nova (entidade parte primeiro; depois, mais recentes primeiro)", corpo, AG, "Quem só acompanhou aparece com o trecho da proclamação; o minuto desses votos é aproximado."))

if MENC:
    S.append(d.tecnica("03 · Decisões", "Itens em que a entidade só é citada na discussão (não é parte)", d.tabela(["Sessão", "Assunto", "Motivo de inclusão", "Resultado"],
             [[f"{fmtd(i['data'])} · {numr(i)}", E(corte(limpa(i["assunto"]), 150)), E(motivo(i)), E(corte(limpa(res(i)), 110))] for i in MENC], ["16%", "44%", "18%", "22%"]), AG, "Lista curta: a entidade não é interessada; entra porque é citada ao menos 3 vezes na fala do item."))

# 4. como vota a diretoria atual + prazos
rows = []
for n in board:
    V = votos_dir(n)
    _rl = [v for v in V if v["eh_relator"]]; _ot = [v for v in V if not v["eh_relator"]]
    _dv = [v for v in _ot if _div_regra(v)]; _ac = [v for v in _ot if v not in _dv and v["categoria"] in ("acompanha", "revisor_acompanha")]
    if os.environ.get("DEBUG_DIV"): print("DIV", n, [(v["item_id"], v["categoria"], (v["voto"] or "")[:60], (RESV.get(v["item_id"]) or "")[:80]) for v in _dv], file=sys.stderr)
    _vi = [v for v in _ot if v not in _dv and v not in _ac and v["categoria"] == "vista"]
    rows.append([E(n), len(V), len(_rl), len(_ac), len(_dv), len(_vi), len(_ot) - len(_dv) - len(_ac) - len(_vi)])  # colunas exclusivas: somam o total
DUR = prazos.duracoes(AG, desde=DESDE); ks = {prazos.chave(i["processo"]) for i in IT} - {None}
st = sorted(v[0] for k, v in DUR.items() if k in ks and v[2] > 1 and v[3])
pz = (f"<p>Mediana de <b>{statistics.median(st):.0f} dias</b> entre a 1ª sessão e a decisão (intervalo interquartil {st[len(st) // 4]}–{st[3 * len(st) // 4]} dias), só processos deste recorte que passaram por mais de uma sessão desde {DESDE[:4]} (n = {len(st)}{'; indicativo' if len(st) < 10 else ''}).</p>" if len(st) >= 3 else f"<p>Só {len(st)} processo(s) do recorte passaram por mais de uma sessão; sem mediana.</p>")
S.append(d.tecnica("04 · Como a diretoria atual vota", "Votos dos diretores em exercício nos itens da entidade", d.tabela(["Diretor", "Participações", "Relatou", "Acompanhou", "Divergiu ou vencido", "Pediu vista", "Não votou (vista) ou só presidiu"], rows)
                   + f"<p>Itens decididos com voto divergente ou vencido (inclui decisões em sessão posterior): <b>{len(div)} de {len(dec)}</b>. Itens com pedido de vista: <b>{len(vist)} de {len(IT)}</b>.</p><h3>Quanto tempo leva</h3>" + pz, AG,
                   "Contagens a partir das reuniões gravadas; «acompanhou» inclui quem só disse que acompanha o relator. «Divergiu ou vencido» segue a mesma regra dos cartões da seção 03 (voto-vista vencedor não conta). As divergências do período são, em sua maioria, de diretores que já deixaram a diretoria; a tabela mostra as poucas divergências dos diretores atuais. Diretores com menos de 20 participações têm «n baixo»."))

# 5. o que não está coberto
V = {}
for l in open(f"{D}/videos.jsonl"):
    x = json.loads(l)
    ano_t = max([int(a) for a in re.findall(r"\b(20[12]\d)\b", x.get("titulo", ""))] or [0])
    if x.get("tipo") == "diretoria" and not x.get("duplicata_de") and ((x.get("data") or "") >= DESDE or (not x.get("data") and ano_t >= int(DESDE[:4]))): V[x["id"]] = x
datas_an = {r[0][:10] for r in c.execute("select data from reunioes")}
semtx = sorted(((x.get("data") or "9999-" + x.get("titulo", "")[:2], x.get("titulo", "") + (" (outra parte/versão da mesma reunião está analisada)" if (x.get("data") or "")[:10] in datas_an else "")) for i, x in V.items() if not os.path.exists(f"{D}/transcricoes/{i}.json") and (x.get("data") or "")[:10] not in datas_an), reverse=True)
sem_an = [i for i in V if os.path.exists(f"{D}/transcricoes/{i}.json") and not os.path.exists(f"{D}/analise/{i}.analise.json")]
ult_txt = c.execute("select max(data) from reunioes").fetchone()[0]
antigas = [x for x in semtx if not str(x[0]).startswith("9999") and str(x[0]) < ult_txt[:4]]
semtx = [x for x in semtx if x not in antigas]
cob = (f"<p><b>Atualizado até a reunião de {fmtd(ult_txt)}.</b> Desde {DESDE[:4]}, {c.execute("select count(distinct substr(data,1,10)) from reunioes where data>=?", (DESDE,)).fetchone()[0]} reuniões de diretoria (sessões distintas; partes da mesma reunião contadas uma vez) foram lidas item a item; itens repetidos na mesma sessão (mesma data e item ou processo) são contados uma vez. "
       f"A entidade é localizada tanto como interessada quanto quando é citada na discussão do item (relator, área técnica ou sustentação). "
       + (f"As sessões abaixo estão em processamento e entram na próxima edição.</p>" if semtx else "</p>")
       + (f"<p style='font-size:8.5pt'>Sessões antigas sem gravação ou legenda publicada pela agência: {len(antigas)} ({', '.join(fmtd(a) for a, _ in antigas[:6])}).</p>" if antigas else "")
       + (d.tabela(["Data", "Em processamento (mais recentes primeiro)"], [[fmtd(a) if not str(a).startswith("9999") else f"após {fmtd(ult_txt)} (data a confirmar na pauta)", E(corte(t, 90))] for a, t in semtx[:9]]) if semtx else ""))
cob += (("<h3>Glossário</h3><p>" + open(arg("--glossario")).read().strip() + "</p>") if arg("--glossario") else "<h3>Glossário</h3><p><b>RAP</b>: Receita Anual Permitida da transmissora. <b>PVI</b>: parcela variável por indisponibilidade (desconto na receita quando a instalação fica indisponível). <b>CUST</b>: contrato de uso do sistema de transmissão; <b>MUST</b>: montante de uso contratado; <b>EUST/ADCUST</b>: encargo e adicional de uso do sistema de transmissão. <b>RBSE</b>: rede básica do sistema existente (indenização das transmissoras). <b>REH</b>: resolução homologatória. <b>PRORET</b>: procedimentos de regulação tarifária. <b>CP</b>: consulta pública. <b>RPO</b>: reunião pública ordinária. <b>Procedimentos de Rede</b>: regras do ONS aprovadas pela ANEEL.</p>")
S.append(d.tecnica("05 · Base e atualização", "Fontes e atualização desta edição", cob, AG, "Os rótulos de voto dependem da legenda automática. Qualidade da base (conferência cega por amostra): " + arg("--qualidade", "voto por diretor 85% (2018–2023) e 87% (2024–2026) na ANEEL") + "; mede consistência, não verdade absoluta. Legenda automática pode errar nomes e números."))
if IT2:
    XT = arg("--extra-titulo", "Bloco adicional")
    S.append(d.tecnica("06 · " + XT, f"Processos mais recentes (desde {fmtd(arg('--extra-desde', '2025-06-01'))}), do mais novo para o mais antigo",
             d.tabela(["Sessão", "Tema", "Interessados e assunto", "Relator", "Resultado"], [[f"{fmtd(i['data'])} · {numr(i)}", E(grupo(i)), E(intr(i)) + "<br>" + E(corte(limpa(i["assunto"]), 130)), E(i["relator"] or "—"), E(corte(limpa(res(i)), 90))] for i in list(reversed(IT2))[:7]], ["11%", "16%", "45%", "11%", "17%"]), AG,
             (f"{len(IT2)} itens no período (todos mostrados)." if len(IT2) <= 7 else f"{len(IT2)} itens no período; mostrados os 7 mais recentes.")))
    for i in [x for x in reversed(IT2) if DES[x["id"]] != "pendente" or DEP.get(x["id"])][:3]:
        rows, _vis = [], set()
        for v in VOT[i["id"]]:
            rv = rot(v)
            if not rv: continue
            sem = (not v["trecho"]) or v["trecho"] in _vis or "sessão anterior" in rv or "não confirmado" in rv or re.search(r"não votou|pediu vista", rv) and v["categoria"] != "vista" or v["categoria"] not in ("relator", "vista", "acompanha", "revisor_acompanha", "revisor_diverge", "diverge", "vencido")
            _vis.add(v["trecho"])
            rows.append([f"<b>{E(nomed(v['diretor']))}</b>", E(rv), "trecho não localizado" if sem and v["trecho"] else ("—" if sem else f'{TR(v["trecho"])} <a href="{mapa_tema.link(i["video_id"], v["ts"] or i["ts"], v["trecho_t"])}">▶ minuto</a>')])
        S.append(d.tecnica("06 · " + XT, "Decisões mais recentes e o voto de cada diretor", f'<h3>{fmtd(i["data"])} · {numr(i)}, item {E(str(i["item"]))} · {E(grupo(i))}</h3><p><b>Interessados:</b> {E(intr(i))}<br><b>Em julgamento:</b> {E(corte(limpa(i["assunto"]), 220))}<br><b>Decisão:</b> {E(corte(limpa(res(i)), 200))}</p>'
                           + d.tabela(["Diretor", "Voto", "Fala no minuto (legenda automática)"], rows, ["18%", "18%", "64%"]), AG, "Quem só acompanhou aparece com o trecho da proclamação; o minuto desses votos é aproximado."))
S.append(d.fim("Dossiê feito só com fontes públicas: reuniões gravadas da diretoria, pautas, Diário Oficial e páginas oficiais da agência.", "Grupo Nery · inteligência regulatória", KIT["capa"]))
_blocos = [("Quem decide", "Diretoria em exercício, mandato e minibio"), ("Processos", "Itens por tema e ano, mais recentes primeiro"),
           ("Decisões", "Divergência, vista, recurso e regra nova; menções"), ("Como a diretoria atual vota", "Voto de cada diretor nos itens da entidade"),
           ("Base e atualização", "Até que reunião a base vai e o que está em processamento")] + ([(arg("--extra-titulo", "Bloco adicional"), "Processos e decisões mais recentes")] if IT2 else [])
S.insert(1, d.conteudo(_blocos, KIT["divisores"][0] if KIT.get("divisores") else KIT["capa"]))
print(d.documento(S, TIT, f"{OUT}/dossie"), len(S), "páginas")
