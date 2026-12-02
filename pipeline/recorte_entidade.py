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
    return (re.compile(ent, re.I), re.compile(emp["regex_tema"], re.I) if emp.get("regex_tema") else None,
            re.compile(emp["regex_excluir"], re.I) if emp.get("regex_excluir") else None, bool(emp.get("regex_entidade")))


def da_entidade(emp, interessado, assunto, resumo=""):
    """True se o item (ou item de pauta) é da entidade, pela regra do dossiê."""
    RXE, RXT, EXC, estrito = regras(emp)
    interessado, assunto, resumo = interessado or "", assunto or "", resumo or ""
    if not estrito: return bool(RXE.search(f"{interessado} {assunto}"))
    if BLOCO.search(f"{interessado} {assunto}"): return False
    if EXC and EXC.search(f"{assunto} {interessado}"): return False
    if RXT and not RXT.search(RAP_PERT.sub("", f"{assunto} {resumo}")): return False
    return bool(RXE.search(interessado or assunto))


def chave_sessao(i):
    k = prazos.chave(i["processo"]) if "processo" in i.keys() else None
    return (str(i["data"])[:10], k or re.sub(r"\W+", " ", (i["assunto"] or "").lower()).strip()[:80])


def dedup(lst):
    """Mesma data e mesmo processo/assunto (reunião gravada em duas partes ou duplicada; como no dossiê, até 2 dias de
    diferença quando o nº do processo é o mesmo): fica o último registro (o da sessão que decidiu)."""
    out = []
    for i in lst:
        d, k = chave_sessao(i)
        di = datetime.date.fromisoformat(d)
        j = next((n for n, x in enumerate(out) if (chave_sessao(x) == (d, k)) or (re.match(r"\d", k) and chave_sessao(x)[1] == k
                  and abs((datetime.date.fromisoformat(chave_sessao(x)[0]) - di).days) <= 2)), None)
        if j is None: out.append(i)
        else: out[j] = i
    return out


def itens(c, emp, desde="2018-01-01"):
    rs = c.execute("select i.*, r.numero, r.data, r.video_id from itens i join reunioes r on r.id=i.reuniao_id where r.data>=? order by r.data, i.id", (desde,))
    return dedup([r for r in rs if da_entidade(emp, r["interessado"], r["assunto"], r["resumo"] if "resumo" in r.keys() else "")])
