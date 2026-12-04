"""Votos por diretor para os documentos do pacote «cliente completo» (Doc1A comparadores; reaproveitável por boletim e radar).
Mesma regra de divergência do dossie_entidade.py (_div_regra), sem a decisão posterior (cada item vale pelo próprio resultado da sessão).
Nada de rótulo de ganho ou perda: só contagens (relatou, acompanhou, divergiu ou vencido, vista) e o rótulo factual de desfecho (desfecho.rotulo_item).
Funções:
  carregar(c, desde, ate)            → votos (dicts) da janela, sem linhas de itens em bloco
  classificar(votos)                 → acrescenta v["b"] (relatou|acompanhou|divergiu|vista|outro), v["dec"] (item decidido), v["rel_vencida"]
  resumo(votos_do_diretor)           → contagens e denominadores
  fala_posicao(v)                    → trecho literal do PRÓPRIO diretor (primeiro segmento antes de «>>», com marca de posição) ou None
  link(v)                            → URL do vídeo no minuto
"""
import re, collections
import desfecho as DF, design as d, mapa_tema

SQL = """select v.id vid, v.item_id, v.diretor, v.voto, v.categoria, v.ts vts, v.eh_relator, v.trecho, v.trecho_tipo, v.trecho_t,
 i.item, i.ts its, i.assunto, i.interessado, i.resultado, i.relator, i.relator_texto, i.revisor, i.resumo, i.processo, r.data, r.numero, r.video_id
 from votos v join itens i on i.id=v.item_id join reunioes r on r.id=i.reuniao_id where r.data>=? and r.data<=? order by r.data, i.id, v.id"""

_NM = r"[A-ZÁÉÍÓÚÂÊÔ][\wÀ-ú]+(?: (?:d[aeo]s? )?[A-ZÁÉÍÓÚÂÊÔ][\wÀ-ú]+)*"


def carregar(c, desde, ate="9999-12-31", item_ids=None):
    rows = [dict(r) for r in c.execute(SQL, (desde, ate))]
    rows = [r for r in rows if not d.eh_bloco(r) and (item_ids is None or r["item_id"] in item_ids)]
    return rows


def _canon(t, nomes):
    t = (t or "").strip(" .;,()")
    for n in sorted(nomes, key=len, reverse=True):
        if n.lower() == t.lower() or (n.split()[-1].lower() in [w.lower() for w in re.findall(r"[\wÀ-ú]+", t)] and len(n.split()[-1]) > 3): return n
    return None


def _vista_conferida(i, v):
    nm = [w for w in v["diretor"].split() if len(w) > 3]
    return any(re.search(w, i["resultado"] or "", re.I) for w in nm)


def _autores_vista(i, vi, nomes):
    """Quem pediu vista com autoria confirmada pela ata/resultado (voto «vista» conferido, voto-vista apresentado, nome no assunto)."""
    out = {v["diretor"] for v in vi if v["categoria"] == "vista" and "identific" not in v["diretor"] and _vista_conferida(i, v)}
    for m in re.finditer(r"voto[- ]vista(?: de| do| da|:)?\s*(" + _NM + ")", f"{i['relator_texto'] or ''} {i['resultado'] or ''}"):
        n = _canon(m.group(1), nomes); n and out.add(n)
    for m in re.finditer("(" + _NM + r")\s*\(voto[- ]vista\)", i["relator_texto"] or ""):
        n = _canon(m.group(1), nomes); n and out.add(n)
    for v in vi:
        if (v["voto"] or "").lower().startswith("voto-vista"): out.add(v["diretor"])
    return out


def _vv_vence(r):
    r = (r or "").lower()
    return bool(re.search(r"voto-vista|voto vista|nos termos do voto|proposta alternativa|conforme o voto", r)) and not re.search(r"voto-vista[^.;]{0,40}vencid", r)


def _nomeado_vencido(v, r):
    ws = [w.lower() for w in re.findall(r"[\wÀ-ú]+", v["diretor"]) if len(w) > 3]
    if not ws: return False
    for cl in re.split(r";", r or ""):
        for m in re.finditer(r"vencid[oa]s?", cl, re.I):
            depois_ = cl[m.end():m.end() + 90]; antes = cl[max(0, m.start() - 40):m.start()]
            alvo = depois_ if re.search(r"[A-ZÁÉÍÓÚ]", depois_[:60]) else antes
            if any(re.search(r"\b" + re.escape(w) + r"\b", alvo, re.I) for w in ws): return True
    return False


def div_voto(v, vi):
    """«Divergiu ou vencido»: voto vencido; divergência de quem perdeu; relator vencido e quem o acompanhou. Voto-vista vencedor (e quem o seguiu) NÃO é divergência."""
    r0 = v["resultado"] or ""; r = r0.lower(); cat = v["categoria"]
    if cat == "revisor_diverge" and any(x["categoria"] == "vencido" and x["diretor"] != v["diretor"] for x in vi) and not any(x["categoria"] == "vencido" and x["diretor"] == v["diretor"] for x in vi): return False
    if cat in ("revisor_diverge", "diverge") and _vv_vence(r): return False
    if DF.relator_vencido(r) and (v["eh_relator"] or cat in ("relator", "acompanha")): return True
    if _nomeado_vencido(v, r0): return True
    return cat in ("vencido", "revisor_diverge", "diverge") or "vencid" in (v["voto"] or "").lower()


def classificar(votos):
    """Acrescenta a cada voto: b (relatou|acompanhou|divergiu|vista|outro), dec (a diretoria deliberou no item), rel_vencida, rotulo/classe do desfecho."""
    por_item = collections.defaultdict(list)
    for v in votos: por_item[v["item_id"]].append(v)
    nomes = {v["diretor"] for v in votos}
    aut = {k: _autores_vista(vi[0], vi, nomes) for k, vi in por_item.items()}  # uma vez por item
    for v in votos:
        vi = por_item[v["item_id"]]; res = v["resultado"] or ""
        cls = DF.classe(res)
        v["classe"] = cls; v["rotulo"] = DF.ROT_CURTO[cls]; v["dec"] = DF.eh_decisao(res)
        v["rel_vencida"] = False; cat = v["categoria"]
        if v["eh_relator"] or cat == "relator":
            if cls == "retirado": v["b"] = "retirada"  # relatoria de item retirado de pauta não é decisão e não conta
            else:
                v["b"] = "relatou"; v["rel_vencida"] = bool(DF.relator_vencido(res) or "vencid" in (v["voto"] or "").lower() or _nomeado_vencido(v, res))
        elif cat in ("nao_votou", "nao_captado"): v["b"] = "outro"
        elif v["diretor"] in aut[v["item_id"]] or (cat == "vista" and _vista_conferida(v, v)): v["b"] = "vista"
        elif div_voto(v, vi): v["b"] = "divergiu"
        elif cat in ("acompanha", "revisor_acompanha"): v["b"] = "acompanhou"
        else: v["b"] = "outro"
    return votos


def resumo(vs):
    """Contagens de um diretor. n = registros de voto em itens (sem linhas de bloco); decididos = itens em que a diretoria deliberou (retirada, adiamento e vista não são decisão)."""
    b = collections.Counter(v["b"] for v in vs)
    nao_rel = [v for v in vs if v["b"] in ("acompanhou", "divergiu") and v["dec"]]
    rel = [v for v in vs if v["b"] == "relatou"]
    rel_dec = [v for v in rel if v["dec"]]
    return {"n": len(vs), "relatou": b["relatou"], "acompanhou": b["acompanhou"], "divergiu": b["divergiu"], "vista": b["vista"],
            "outro": b["outro"] + b["retirada"], "retirada": b["retirada"],
            "base_pos": len(nao_rel), "acomp_dec": sum(1 for v in nao_rel if v["b"] == "acompanhou"), "div_dec": sum(1 for v in nao_rel if v["b"] == "divergiu"),
            "rel_dec": len(rel_dec), "rel_vencida": sum(1 for v in rel_dec if v["rel_vencida"]),
            "desfechos": collections.Counter(v["rotulo"] for v in rel)}


def pct(a, n):
    return f"{100 * a / n:.0f}%".replace(".", ",") if n else "—"


def corte_limpo(s, n):
    """d.corte sem terminar em palavra curta (de, da, dos, não…) nem em parêntese aberto: o «…» fica depois de uma palavra inteira."""
    t = re.sub(r"…[)\]»\"']+$", "…", d.corte(s, n))  # d.corte pode fechar o parêntese depois do «…»
    if not t.endswith("…"): return t
    base = t[:-1].rstrip(" ,;:-")
    while True:
        if base.count("(") > base.count(")") and base.rfind("(") >= 15: base = base[:base.rfind("(")].rstrip(" ,;:-"); continue
        m = re.search(r"[\s(]([\wÀ-ú]{1,3}|[A-Za-zÀ-ú]*[a-zà-ú]{2})$", base)  # palavra curta ou que termina em letra que o checar_documento lê como palavra cortada (Light, Rio-Madeira…)
        if m and len(m.group(1)) > 3 and re.search(r"[aeiouáéíóúâêôãõslmrzxn]$", m.group(1), re.I): m = None
        if not m or m.start() < 15: break
        base = base[:m.start()].rstrip(" ,;:-")
    return base + "…"


_SEG = re.compile(r"\s*>>\s*")
_CUE = {"vista": re.compile(r"\bpe[çc]o\b[^.,;]{0,30}\bvistas?\b|vou pedir vistas?|pedido de vistas?|solicito[^.,;]{0,20}\bvistas?\b|pedir vistas?|gostaria de pedir vistas?", re.I),
        "posicao": re.compile(r"\bdiverg|\bdivirjo|n[ãa]o acompanho|\bvencid[oa]|voto (é )?contr[aá]rio|n[ãa]o conhe[çc]o|nego provimento|acompanho o voto[- ]vista", re.I)}
_CONFLITO = re.compile(r"conflito de interesse", re.I)
_ADV = re.compile(r"\b(Dr|Dra|doutora?)\.?\s+[A-ZÁÉÍÓÚÂÊÔ]", re.I)


def fala_posicao(v, maxlen=150):
    """Trecho literal do próprio diretor numa posição (divergiu, vencido, vista): só `fala_no_minuto`, só o PRIMEIRO segmento antes de «>>» (troca de falante) e só se esse
    segmento traz a marca da posição. Trecho de proclamação, de conflito de interesse ou com tratamento a advogado («Dr. …») não é exibido."""
    t = v.get("trecho") or ""
    if v.get("trecho_tipo") != "fala_no_minuto" or not t.strip() or _CONFLITO.search(t): return None
    seg = _SEG.split(t.strip(), maxsplit=1)[0].strip() if not t.lstrip().startswith(">>") else ""
    if len(seg) < 25 or _ADV.search(seg): return None
    cue = _CUE["vista"] if v["b"] == "vista" else _CUE["posicao"]
    m = cue.search(seg)
    if not m: return None
    ini = ""
    if m.end() > maxlen - 15:  # a marca da posição ficaria fora do corte: começa uns 45 caracteres antes dela, em início de palavra
        k = seg.rfind(" ", 0, max(0, m.start() - 45)) + 1
        seg, ini = seg[k:], "…"
    seg = corte_limpo(seg, maxlen).strip()
    return ini + seg.rstrip(".,;:… ") + ("…" if seg.endswith("…") else "")


def link(v):
    return mapa_tema.link(v["video_id"], v["vts"] or v["its"], v["trecho_t"])


def link_item(v):
    return mapa_tema.link(v["video_id"], v["its"])
