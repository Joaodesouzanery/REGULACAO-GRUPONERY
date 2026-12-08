"""Recorte por entidade para os documentos do pacote (raio-X, agenda, temas do mês, radar, alerta), com a mesma regra do
dossie_entidade.py: entidade no INTERESSADO (ou, sem interessado, no assunto), tema no assunto/resumo, exclusões, e sem
itens-bloco («diversos», circuito deliberativo). Duplicatas de sessão (mesma data e mesmo processo ou assunto) saem.
Config em empresa.json: "regex_entidade", "regex_tema" (opcional), "regex_excluir" (opcional), "limite_raio_x" (opcional).
Sem "regex_entidade", cai na regra antiga (aliases em interessado+assunto)."""
import re, datetime
import prazos

RAP_PERT = re.compile(r"Relat[oó]rio de An[aá]lise de Perturba[cç][aã]o\s*(\(RAP\))?|\(RAP\)", re.I)
BLOCO = re.compile(r"\bdiversos\b|circuito deliberativo|^\s*bloco", re.I)


def regras(emp):
    ent = emp.get("regex_entidade") or "|".join(re.escape(a) for a in emp.get("aliases", [])) or r"$^"
    return (re.compile(r"\b(?:" + ent + r")\b", re.I), re.compile(emp["regex_tema"], re.I) if emp.get("regex_tema") else None,
            re.compile(emp["regex_excluir"], re.I) if emp.get("regex_excluir") else None, bool(emp.get("regex_entidade")))


ORGAO = re.compile(r"^\s*(S[A-Z]{2,3}|Procuradoria( Federal)?( junto à ANEEL)?|ANEEL|Diretoria|área técnica)(\s*/ANEEL)?\s*$", re.I)


def nucleo(t):
    """Núcleo do campo interessado (mesma regra do dossie_entidade.py): sem sustentações, sem «afetados», sem parênteses
    (ex.: «LT 230 kV Rondonópolis-Rio Verde (Furnas)» não faz de Furnas parte) e sem órgãos da ANEEL."""
    t = ";".join(x for x in re.split(r";", t or "") if not re.search(r"\bafetad", x, re.I))
    t = re.sub(r"[;,]?\s*sustenta[cç](?:[aã]o|[oõ]es)[^;)]*", "", t, flags=re.I)
    t = re.sub(r"((?:transmissoras|empresas|concession[aá]rias|geradoras|distribuidoras|agentes|recorrentes|requerentes|licitadas)[^();]{0,50})\(((?:[^()]|\([^()]*\))*)\)", r"\1, \2", t, flags=re.I)
    # sigla da própria razão social entre parênteses («Companhia Hidro Elétrica do São Francisco (Chesf)»): é a parte, não um ativo citado
    t = re.sub(r"((?:S\.?A\.?|Ltda\.?|Companhia|Centrais|El[eé]tric[ao]s?|Energia|Transmiss[aã]o|Francisco|Brasil)\s*)\(([A-Za-zÀ-ú][\w .-]{1,25})\)", r"\1 \2 ", t)  # «transmissoras (Eletrobras, Chesf…)»: partes
    while re.search(r"\([^()]*\)", t): t = re.sub(r"\([^()]*\)", "", t)
    return "; ".join(x.strip() for x in re.split(r";", t) if x.strip() and not ORGAO.match(x))


def da_entidade(emp, interessado, assunto, resumo=""):
    """True se o item (ou item de pauta) é da entidade, pela regra do dossiê."""
    RXE, RXT, EXC, estrito = regras(emp)
    interessado, assunto, resumo = interessado or "", assunto or "", resumo or ""
    if not estrito: return bool(RXE.search(f"{interessado} {assunto}"))
    if BLOCO.search(f"{interessado} {assunto}"): return False
    if EXC and EXC.search(f"{assunto} {interessado}"): return False
    if RXT and not RXT.search(RAP_PERT.sub("", f"{assunto} {resumo}")): return False
    return bool(RXE.search(nucleo(interessado) if interessado else assunto))  # parte, não só citada


def chave_sessao(i):
    k = prazos.chave(i["processo"]) if "processo" in i.keys() else None
    return (str(i["data"])[:10], k or re.sub(r"\W+", " ", (i["assunto"] or "").lower()).strip()[:80])


def _w(s): return set(re.findall(r"\w{5,}", (s or "").lower()))


def _parecido(a, b):
    """Mesmo assunto com outro nº de processo (legenda leu o número diferente, ex.: 000846 × 008462): Jaccard ≥ 0,6."""
    sa = re.search(r"/\d{4}-\d{2}", a["processo"] or "") if "processo" in a.keys() else None
    sb = re.search(r"/\d{4}-\d{2}", b["processo"] or "") if "processo" in b.keys() else None
    if sa and sb and sa.group() == sb.group() and str(a["data"])[:10] == str(b["data"])[:10]: return True  # mesmo ano e dígito, mesma sessão
    A, B = _w(a["assunto"]), _w(b["assunto"])
    return bool(A | B) and len(A & B) / len(A | B) >= 0.6


def dedup(lst):
    """Mesma data e mesmo processo/assunto (reunião gravada em duas partes ou duplicada; como no dossiê, até 2 dias de
    diferença quando o nº do processo é o mesmo): fica o último registro (o da sessão que decidiu)."""
    out = []
    for i in lst:
        d, k = chave_sessao(i)
        di = datetime.date.fromisoformat((d + "-01-01")[:10] if len(d) < 10 else d)
        j = next((n for n, x in enumerate(out) if (chave_sessao(x) == (d, k)) or (re.match(r"\d", k) and chave_sessao(x)[1] == k
                  and abs((datetime.date.fromisoformat((chave_sessao(x)[0] + "-01-01")[:10] if len(chave_sessao(x)[0]) < 10 else chave_sessao(x)[0]) - di).days) <= 2)
                  or (abs((datetime.date.fromisoformat((chave_sessao(x)[0] + "-01-01")[:10] if len(chave_sessao(x)[0]) < 10 else chave_sessao(x)[0]) - di).days) <= 2 and _parecido(x, i))), None)
        if j is None: out.append(i)
        else: out[j] = i
    return out


def itens(c, emp, desde="2018-01-01"):
    rs = c.execute("select i.*, r.numero, r.data, r.video_id from itens i join reunioes r on r.id=i.reuniao_id where r.data>=? order by r.data, i.id", (desde,))
    return dedup([r for r in rs if da_entidade(emp, r["interessado"], r["assunto"], r["resumo"] if "resumo" in r.keys() else "")])
