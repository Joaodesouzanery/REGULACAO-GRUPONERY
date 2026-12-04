"""Funções compartilhadas do organizar.py e do diretores_pasta.py (pasta por pessoa diretores/<ag>/<nome>/):
slug, casamento EXATO e conservador de mandato (sem «primeiro nome»), falas por nome completo, associação perfil × votos, situação e ficha.
Regras: igualdade normalizada do campo diretor; senão do nome_completo; senão nomes contidos (≥ 2 palavras) com candidato ÚNICO; ambíguo → nada.
Repositório público: nada de fonte_iris/IRIS nos textos gerados; motivo de saída ou afastamento de pessoa só aparece com URL pública no próprio texto
(sem URL, o motivo é omitido e fica só o fato oficial: data e ato). A omissão é listada por motivos_omitidos() para o trabalho de dados.
Uso: import diretores_lib as L (os scripts põem pipeline/ no sys.path)."""
import datetime, json, re, unicodedata

STOP = {"de", "da", "do", "dos", "das", "e"}
GENERICOS = {"filho", "junior", "neto", "sobrinho"}  # sufixos que não identificam pessoa
FALAS_VAZIAS = "Nenhuma fala registrada.\n"          # mesmo texto em diretores/…/falas.md e agencias/…/falas_audiencias.md


def slug(s):
    """Mesmo slug do organizar.py (nome da pasta da pessoa em agencias/<ag>/diretores/)."""
    return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()).strip("-")[:40] or "sem-numero"


def norm(s):
    """minúsculas, sem acento, só letras e dígitos separados por espaço."""
    return re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()).strip()


def tokens(s, dobrar=False):
    """palavras do nome sem preposições; dobrar=True iguala variantes de grafia (Luiz/Luís, Sousa/Souza)."""
    t = [w for w in norm(s).split() if w not in STOP]
    return {w.replace("z", "s").replace("y", "i") for w in t} if dobrar else set(t)


def _contido(a, b):
    """True se o conjunto de palavras do nome mais curto (≥ 2) está no mais longo."""
    c, l = (a, b) if len(a) <= len(b) else (b, a)
    return len(c) >= 2 and c <= l


def _vazio(v): return v in (None, "", [], {})


def _completo(m): return bool(m.get("inicio")) and bool(m.get("nome_completo"))


def _completar(hit, lista, nome):
    """Registro exato sem início ou nome_completo + OUTRO registro da mesma pessoa por nomes contidos (candidato único, ex.: «Amaral Filho»
    e «José Aires Amaral Filho»): usa os campos mais completos, sem editar mandatos.json. → (registros, nomes dos duplicados)."""
    nomes_hit = {m.get("diretor") for m in hit}; out, dup = [], []
    for m in hit:
        if _completo(m): out.append(m); continue
        a = [tokens(m.get(c), True) for c in ("diretor", "nome_completo") if m.get(c)] or [tokens(nome, True)]
        cand = [o for o in lista if o.get("diretor") not in nomes_hit and any(_contido(x, tokens(o.get(c), True)) for x in a for c in ("diretor", "nome_completo") if o.get(c))]
        if len({o.get("diretor") for o in cand}) != 1: out.append(m); continue
        outro = max(cand, key=lambda o: (_completo(o), sum(not _vazio(v) for v in o.values())))
        if not ((outro.get("inicio") and not m.get("inicio")) or (outro.get("nome_completo") and not m.get("nome_completo"))): out.append(m); continue
        base = dict(outro)
        for k, v in m.items():
            if _vazio(base.get(k)) and not _vazio(v): base[k] = v
        base["diretor"] = m.get("diretor") or base.get("diretor")
        base["duplicata_em_mandatos_json"] = f"campos completados pelo registro «{outro.get('diretor')}» (mesma pessoa por nomes contidos); unificar os dois registros em mandatos.json"
        out.append(base); dup.append(outro.get("diretor"))
    return out, dup


def casar_mandatos(nome, lista):
    """→ (achados, ambiguos, regra). achados = todos os períodos da MESMA pessoa em mandatos.json (ordem por início);
    ambiguos = nomes dos registros concorrentes quando mais de uma pessoa serve (então achados = [])."""
    n = norm(nome)
    for campo, regra in (("diretor", "igualdade do campo diretor"), ("nome_completo", "igualdade com nome_completo")):
        hit = [m for m in lista if m.get(campo) and norm(m[campo]) == n]
        pessoas = sorted({m.get("diretor") for m in hit})
        if len(pessoas) > 1: return [], pessoas, "ambíguo"
        if hit:
            hit, dup = _completar(sorted(hit, key=lambda m: m.get("inicio") or ""), lista, nome)
            if dup: regra += "; campos completados pelo registro " + ", ".join(f"«{d}»" for d in dup) + " (nomes contidos; duplicata em mandatos.json)"
            return sorted(hit, key=lambda m: m.get("inicio") or ""), [], regra
    if "(" in (nome or "") or not n: return [], [], "sem regra (nome com observação entre parênteses ou vazio)"
    t = tokens(nome, True)
    hit = [m for m in lista if any(_contido(t, tokens(m.get(c), True)) for c in ("diretor", "nome_completo") if m.get(c))]
    pessoas = sorted({m.get("diretor") for m in hit})
    if len(pessoas) > 1: return [], pessoas, "ambíguo"
    if hit: return sorted(hit, key=lambda m: m.get("inicio") or ""), [], "nomes contidos (candidato único)"
    return [], [], "sem registro"


def casar_mandato(nome_votos, lista_mandatos):
    """Registro de mandato da pessoa (o período mais recente se houver mais de um) ou None (sem registro ou ambíguo)."""
    achados, _, _ = casar_mandatos(nome_votos, lista_mandatos)
    return achados[-1] if achados else None


# ---------- texto público: sem IRIS e sem motivo de saída/afastamento sem URL ----------
_MOT = re.compile(r"(?i:pris[ãa]o|\bpres[oa]\b|pol[ií]cia|decis[ãa]o judicial|liminar|ren[úu]nc|n[ãa]o confirmado se foi|\bmotivo\b|faleceu|falecimento|den[úu]ncia|afastad\w+\s+(?:por|em raz[ãa]o))|(?i:opera[çc][ãa]o)\s+[A-ZÀ-Ý]")
_IRIS = re.compile(r"\bIRIS\b|recebido do usu[áa]rio")
_URL = re.compile(r"https?://")
_NOME = r"[A-ZÀ-Ý]\w*(?:\s+(?:d[aeo]s?\s+)?[A-ZÀ-Ý]\w*)*"
_TRIM = (re.compile(rf"\s*,?\s*(?:pela|por)\s+ren[úu]ncia(?:\s+d[eoa]s?\s+{_NOME})?"), re.compile(r"\s+por\s+decis[ãa]o\s+judicial"))
_PAREN = re.compile(r"\s*\([^()]*(?:" + _MOT.pattern + r")[^()]*\)")


def _limpar_txt(t):
    """→ (texto sem IRIS e sem motivo, motivo_omitido). Texto com URL pública fica intacto (motivo com fonte visível ao lado)."""
    if not isinstance(t, str) or _URL.search(t): return t, False
    orig = t
    for r in _TRIM: t = r.sub("", t)
    while True:
        n = _PAREN.sub("", t)
        if n == t: break
        t = n
    omit = t != orig
    pecas = re.split(r"\s+\|\s+|(?<=[.;])\s+", t); manter = []; cortou = False
    for p in pecas:
        if _IRIS.search(p): cortou = True; continue
        if _MOT.search(p): cortou = omit = True; continue
        manter.append(p.strip())
    if cortou:
        fim = t.rstrip().endswith(".")
        t = "; ".join(x for x in (re.sub(r"[;.\s]+$", "", p) for p in manter) if x)
        if t and fim: t += "."
    return t, omit


def _limpar(v):
    """_limpar_txt em str, listas e dicts. → (valor, motivo_omitido)."""
    if isinstance(v, str): return _limpar_txt(v)
    if isinstance(v, list):
        out, om = [], False
        for x in v:
            nx, o = _limpar(x); om = om or o
            if not _vazio(nx): out.append(nx)
        return out, om
    if isinstance(v, dict):
        out, om = {}, False
        for k, x in v.items():
            if k in ("fonte_iris", "obs_iris"): continue
            nx, o = _limpar(x); om = om or o
            if not _vazio(nx) or _vazio(x): out[k] = nx
        return out, om
    return v, False


def texto_publico(t): return _limpar_txt(t)[0] if isinstance(t, str) else t


def registro_publico(m):
    """Registro de mandatos.json pronto para texto público. → (registro, chaves cujo motivo foi omitido). Sem fonte_iris/obs_iris."""
    out, omit = {}, []
    for k, v in m.items():
        if k in ("fonte_iris", "obs_iris"): continue
        if k == "fim_legal_tipo" and norm(str(v)) in ("renuncia", "renunciou"): out[k] = "saída antes do fim legal"; omit.append(k); continue
        nv, o = _limpar(v)
        if o: omit.append(k)
        if _vazio(nv) and not _vazio(v): continue
        out[k] = nv
    return out, omit


def motivos_omitidos(mandatos):
    """[(diretor, [chaves])] dos registros de mandatos.json cujo motivo de saída/afastamento seria omitido do texto público (sem URL)."""
    return [(m.get("diretor"), o) for m in mandatos for o in [registro_publico(m)[1]] if o]


def mandato_md(nome, lista):
    """Conteúdo de mandato.md (organizar.py e diretores_pasta.py usam a mesma função)."""
    achados, amb, regra = casar_mandatos(nome, lista)
    cab = f"# Mandato — {nome}\n\n"
    if achados:
        return cab + "\n\n".join(json.dumps(registro_publico(m)[0], ensure_ascii=False, indent=1) for m in achados) + f"\n\nAssociação ao mandatos.json: {regra}\n"
    if amb: return cab + f"sem registro único em mandatos.json (ambíguo: {', '.join(amb)})\n"
    return cab + "sem registro em mandatos.json (lacuna de dados, não ausência de mandato)\n"


def _hms(t): return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}"


def falas_do_diretor(conexao, nome, limite=40):
    """Falas/menções em audiências, participativas e workshops, por NOME COMPLETO normalizado (não pelo primeiro nome).
    Mesma consulta e mesmo formato de `consulta.py falas`, filtrando por igualdade do nome."""
    cur = conexao.execute("select f.*, v.titulo from falas_diretores f join videos v on v.id=f.video_id order by (f.fonte='estruturada') desc, f.video_id, f.t")
    cols = [d[0] for d in cur.description]; n = norm(nome); out = []
    for linha in cur:
        r = dict(zip(cols, linha))
        if norm(r["diretor"]) != n: continue
        out.append(f"- {r['tipo_video']}: {(r['titulo'] or '')[:60]} · [{_hms(r['t'])}](https://www.youtube.com/watch?v={r['video_id']}&t={r['t']}s) — {('**' + r['resumo'] + '** ') if r['resumo'] else ''}«{(r['texto'] or '')[:260]}…» ({r['fonte']})")
        if len(out) >= limite: break
    return "\n".join(out) + ("\n" if out else "")


def associar_perfis(nomes_votos, perfis):
    """Liga cada nome de votos.diretor ao perfil canônico. → ({nome: (perfil, regra)}, perfis_sem_ligacao, similares_nao_associados).
    1) nome_chave == votos.diretor (exato). 2) só para quem sobrou: nomes contidos (≥ 2 palavras), candidato ÚNICO e não disputado,
    e o perfil precisa ser de diretor (tipo «diretor» ou cargo/minibio que diga «diretor»); superintendente de nome parecido NÃO é associado."""
    chave = lambda p: p.get("nome_chave") or p.get("diretor") or p.get("nome") or ""
    exato = {}
    for p in perfis: exato.setdefault(chave(p), p)
    res = {n: (exato[n], "nome_chave igual a votos.diretor") for n in nomes_votos if n in exato}
    usados = {id(p) for p, _ in res.values()}
    livres = [p for p in perfis if id(p) not in usados]
    falta = [n for n in nomes_votos if n not in res and "(" not in n]
    cand = {}
    for n in falta:
        t = tokens(n, True)
        cand[n] = [p for p in livres if _contido(t, tokens(chave(p), True))]
    similares = {}
    for n, ps in cand.items():
        if len(ps) != 1: continue
        p = ps[0]; disputado = sum(1 for o, q in cand.items() if o != n and p in q) > 0
        eh_dir = p.get("tipo") == "diretor" or re.search(r"\bdiretor", f"{p.get('cargo') or ''} {p.get('minibio') or ''}", re.I)
        if disputado or not eh_dir: similares[n] = chave(p); continue
        res[n] = (p, "nomes contidos, candidato único (conferir)"); usados.add(id(p))
    sobras = [p for p in perfis if id(p) not in usados]
    return res, sobras, similares


def hipotese_nomes(conexao, a, b):
    """Hipótese a confirmar entre dois nomes de votos.diretor da MESMA agência, sem fundir. Só com evidência objetiva: sobrenome em comum
    (não só o primeiro nome), pelo menos uma reunião em que os dois votam e nenhum item em que os dois votam. → texto ou None."""
    ta, tb = tokens(a, True) - GENERICOS, tokens(b, True) - GENERICOS
    dob = lambda w: w.replace("z", "s").replace("y", "i")
    pa, pb = dob((norm(a).split() or [""])[0]), dob((norm(b).split() or [""])[0])
    com = sorted(t for t in ta & tb if not (t == pa and t == pb))
    if not com: return None
    if conexao.execute("select count(*) from votos x join votos y on x.item_id=y.item_id where x.diretor=? and y.diretor=?", (a, b)).fetchone()[0]: return None
    reun = conexao.execute("select min(r.data), max(r.data), count(*), sum(na), sum(nb) from (select r.id, r.data, sum(v.diretor=?) na, sum(v.diretor=?) nb from votos v join itens i on i.id=v.item_id join reunioes r on r.id=i.reuniao_id where v.diretor in (?,?) group by r.id having na>0 and nb>0) r", (a, b, a, b)).fetchone()
    if not reun or not reun[2]: return None
    per = lambda n: conexao.execute("select min(r.data), max(r.data) from votos v join itens i on i.id=v.item_id join reunioes r on r.id=i.reuniao_id where v.diretor=?", (n,)).fetchone()
    pa_, pb_ = per(a), per(b)
    sob = next((w for w in b.split() if dob(norm(w)) == com[0]), com[0])
    quando = f"em {reun[0]}" if reun[0] == reun[1] else f"de {reun[0]} a {reun[1]}"
    return (f"«{b}» (votos de {pb_[0]} a {pb_[1]}) tem o sobrenome «{sob}» em comum com «{a}» (votos de {pa_[0]} a {pa_[1]}) e os dois votam na mesma reunião {quando} "
            f"({reun[3]} votos de «{a}» e {reun[4]} de «{b}»), mas nenhum item tem os dois nomes; a legenda automática pode ter trocado um nome pelo outro. "
            f"Hipótese a confirmar; os registros não foram fundidos.") if reun[2] == 1 else (
            f"«{b}» (votos de {pb_[0]} a {pb_[1]}) tem o sobrenome «{sob}» em comum com «{a}» (votos de {pa_[0]} a {pa_[1]}) e os dois votam nas mesmas {reun[2]} reuniões, {quando} "
            f"({reun[3]} votos de «{a}» e {reun[4]} de «{b}»), mas nenhum item tem os dois nomes; a legenda automática pode ter trocado um nome pelo outro. "
            f"Hipótese a confirmar; os registros não foram fundidos.")


# ---------- situação, ordem e ficha ----------
_MES = {"jan": 1, "fev": 2, "mar": 3, "abr": 4, "mai": 5, "jun": 6, "jul": 7, "ago": 8, "set": 9, "out": 10, "nov": 11, "dez": 12}
_RE_SUB_CARGO = re.compile(r"^\s*dir(?:etor|etora)\s+substitut", re.I)
_RE_DG = re.compile(r"dir(?:etor|etora)[\s-]+geral(?!\s+(?:substitut|interin))|presidente", re.I)


def _ate(s):
    """Último dia possível de uma data parcial (AAAA, AAAA-MM, AAAA-MM-DD), para comparar sem erro com «hoje»."""
    s = str(s or "")
    return s + "-12-31" if re.fullmatch(r"\d{4}", s) else s + "-31" if re.fullmatch(r"\d{4}-\d{2}", s) else s[:10]


def _iso_br(d):
    m = re.fullmatch(r"(\d{2})/(\d{2})/(\d{4})", d or "")
    return f"{m[3]}-{m[2]}-{m[1]}" if m else None


def _eh_substituto(m):
    return norm((m or {}).get("situacao") or "").startswith("substitut") or bool(_RE_SUB_CARGO.match((m or {}).get("cargo") or ""))


def _periodo_perfil(p):
    """Fim de período indicado pelo perfil (texto «dd/mm/aaaa–dd/mm/aaaa» no cargo/nota, ou campo fim ISO) → (texto como na fonte, ISO) ou None."""
    for c in ("cargo", "mandato_nota"):
        r = re.search(r"(\d{2}/\d{2}/\d{4})\s*[–-]\s*(\d{2}/\d{2}/\d{4})", p.get(c) or "")
        if r: return r[2], _iso_br(r[2])
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(p.get("fim") or "")): return p["fim"], p["fim"]
    return None


def _fim_txt(m, hoje):
    fim, fl = m.get("fim"), m.get("fim_legal")
    if not fim and not fl: return "sem data de fim registrada"
    if fl == hoje or (not fl and fim == hoje): return "último dia do mandato" + (f"; fim legal {fl}" if fl else "")
    if fim and fl and fim != fl: return f"fim {fim}; fim legal {fl}"
    return f"fim legal {fl}" if fl else f"fim {fim}"


def situacao_info(mandatos, perfil, hoje=None, ultimo_voto=None):
    """Situação calculada de mandatos.json (e status/período do perfil). → dict(bloco, texto, asterisco).
    bloco: 0 em exercício · 1 encerrado · 2 sem mandato registrado. asterisco: mandato não conferido no DOU (confirmado = não ou dou_conferido ausente)."""
    hoje = (hoje or datetime.date.today()).isoformat(); p = perfil or {}
    m = mandatos[-1] if mandatos else None
    ex = p.get("status") == "ex-dirigente"
    if not m:
        if ex: return {"bloco": 1, "texto": f"ex-dirigente (saída {p.get('data_saida') or 'não informada'}; mandato ainda não levantado)", "asterisco": False}
        return {"bloco": 2, "texto": "sem mandato registrado (lacuna de dados, não ausência de mandato)", "asterisco": False}
    ast = norm(str(m.get("confirmado") or "")).startswith("nao") or not m.get("dou_conferido")
    fim, fl = m.get("fim"), m.get("fim_legal"); ref = fim or fl
    renunc = norm(str(m.get("fim_legal_tipo") or "")) == "renuncia"
    depois = bool(ultimo_voto and fim and ultimo_voto > _ate(fim))
    encerrado = ex or bool(ref and _ate(ref) < hoje)
    sit = texto_publico(m.get("situacao") or "")
    if encerrado:
        if renunc or depois:
            real = fim if (renunc and fim and fim != fl) else ultimo_voto
            cab = f"fim legal {fl}; " if fl else (f"fim registrado {fim}; " if fim else "")
            if real: det = f"saída real ~{real} (último voto {ultimo_voto})" if ultimo_voto else f"saída real ~{real} (sem votos na base)"
            else: det = "saída antes do fim legal (data não registrada)"
            if depois and not renunc: det += "; voto posterior ao fim registrado" + (f" {fim}" if fl and fim != fl else "") + "; conferir"
            return {"bloco": 1, "texto": f"ex-dirigente ({cab}{det})", "asterisco": ast}
        if ref and _ate(ref) < hoje: return {"bloco": 1, "texto": f"ex-dirigente ({_fim_txt(m, hoje)})", "asterisco": ast}
        return {"bloco": 1, "texto": f"ex-dirigente (saída {p.get('data_saida') or 'não informada'}, segundo o perfil; mandatos.json: {_fim_txt(m, hoje)})", "asterisco": ast}
    pp = _periodo_perfil(p)
    if pp and pp[1] and pp[1] < hoje:
        return {"bloco": 0, "texto": f"período do perfil encerrado em {pp[0]}; conferir (mandatos.json: {_fim_txt(m, hoje)})", "asterisco": ast}
    if sit.lower().startswith("afastad"):
        txt = f"{sit}; {_fim_txt(m, hoje)}"
        a = re.search(r"desde\s+([a-zç]{3})\w*/(\d{4})", sit.lower())
        if a and a[1] in _MES and ultimo_voto and ultimo_voto > f"{a[2]}-{_MES[a[1]]:02d}-31":
            txt += f"; último voto na base em {ultimo_voto}, posterior ao afastamento registrado; conferir"
        return {"bloco": 0, "texto": txt, "asterisco": ast}
    return {"bloco": 0, "texto": "em exercício (" + ("substituto; " if _eh_substituto(m) else "") + _fim_txt(m, hoje) + ")", "asterisco": ast}


def situacao(mandatos, perfil, hoje=None, ultimo_voto=None):
    """(bloco, texto): 0 em exercício · 1 encerrado · 2 sem mandato registrado. Texto termina em \\* quando o mandato não foi conferido no DOU."""
    i = situacao_info(mandatos, perfil, hoje, ultimo_voto)
    return i["bloco"], i["texto"] + ("\\*" if i["asterisco"] else "")


def grupo_ordem(mandatos):
    """0 Diretor-Geral/Presidente (só pelo cargo) · 1 titular · 2 substituto (situacao começa com «substitut» ou cargo começa com
    «Diretor substituto»/«Diretora substituta») ou sem mandato (skill ordem-diretoria)."""
    m = mandatos[-1] if mandatos else None
    if not m: return 2
    if _eh_substituto(m): return 2
    return 0 if _RE_DG.search(m.get("cargo") or "") else 1


def chave_ordem(nome, mandatos, perfil, hoje=None, ultimo_voto=None):
    return (situacao_info(mandatos, perfil, hoje, ultimo_voto)["bloco"], grupo_ordem(mandatos), (mandatos[-1].get("inicio") if mandatos else None) or "9", nome)


def _tipo_cargo(c):
    cab = re.split(r"[(;]", c or "")[0]
    return "substituto" if re.search(r"substitut|interin", norm(cab)) else "geral" if _RE_DG.search(c or "") else "diretor"


def cargo_diverge(perfil, mandato):
    """Texto de aviso quando o cargo do perfil e o de mandatos.json divergem (tipo: geral, titular, substituto/interino); senão None."""
    cp, cm = (perfil or {}).get("cargo"), (mandato or {}).get("cargo")
    if cp and cm and _tipo_cargo(cp) != _tipo_cargo(cm): return f"perfil «{texto_publico(cp)}» × mandatos.json «{texto_publico(cm)}»"
    return None


def _lista(v): return v if isinstance(v, list) else ([v] if v else [])


def _fonte_md(u):
    u = str(u)
    return f"<{u}>" if u.startswith("http") else f"`{u}`"


def ficha_md(perfil, mandatos, ag="", nome="", pasta="", n_votos=None, periodo=None, regra_perfil=None, similar=None, foto=None, hoje=None,
             foto_notas=None, tem_agencia=False, hipoteses=None):
    """ficha.md da pessoa. perfil = JSON de data/<ag>/dirigentes (ou None), mandatos = lista de períodos casados (ou dict/None).
    foto_notas = avisos sobre a foto (fonte não registrada, abaixo de 600 px); tem_agencia = existe agencias/<ag>/; hipoteses = textos «a confirmar»."""
    mandatos = _lista(mandatos); p = perfil or {}; AG = ag.upper()
    hoje_d = hoje or datetime.date.today(); m = mandatos[-1] if mandatos else {}
    nome_completo = p.get("nome_completo") or m.get("nome_completo") or "não informado"
    cargo_p, cargo_m = texto_publico(p.get("cargo")), texto_publico(m.get("cargo"))
    div = cargo_diverge(perfil, m)
    cargo = f"perfil: {cargo_p} · mandatos.json: {cargo_m} (divergem; conferir)" if div else (cargo_p or cargo_m or "não informado")
    info = situacao_info(mandatos, perfil, hoje_d, periodo[1] if periodo else None)
    sit = info["texto"] + ("\\*" if info["asterisco"] else "")
    L = [f"# {nome or p.get('nome_chave') or 'sem nome'} — {AG}", ""]
    if foto: L += [f"![{nome}]({foto})", ""]
    L += ["| Campo | Informação |", "|---|---|", f"| Nome completo | {nome_completo} |", f"| Agência | {AG} |", f"| Cargo | {cargo} |",
          f"| Status no perfil | {p.get('status') or 'sem perfil canônico'}" + (f" (saída {p['data_saida']})" if p.get("data_saida") else "") + " |",
          f"| Situação (calculada de mandatos.json) | {sit} |"]
    if n_votos is not None: L.append(f"| Votos na base | {n_votos}" + (f" ({periodo[0]} a {periodo[1]})" if periodo and periodo[0] else "") + " |")
    if p.get("formacao"): L.append(f"| Formação | {p['formacao']} |")
    if p.get("unidade"): L.append(f"| Unidade | {p['unidade']} |")
    L += ["", f"Situação calculada em {hoje_d.isoformat()} a partir de `mandatos.json` (e do status do perfil)."
          + (" \\* mandato não conferido no DOU (`confirmado` = não ou `dou_conferido` ausente)." if info["asterisco"] else ""), ""]
    if not perfil and not mandatos:
        L += ["> Ficha mínima: lacuna de dados (mandato e perfil ainda não levantados), não ausência de mandato. Ver `pesquisador-dirigentes` (skill `perfis-dirigentes`).", ""]
    elif not perfil:
        L += ["> Sem perfil canônico: lacuna de dados (perfil ainda não levantado); o mandato vem de `mandatos.json`. Ver `pesquisador-dirigentes` (skill `perfis-dirigentes`).", ""]
    if not perfil and similar: L += [f"> Há perfil com nome parecido («{similar}»), mas não foi associado (cargo diferente ou correspondência não única); conferir com o `pesquisador-dirigentes`.", ""]
    if perfil and regra_perfil and not regra_perfil.startswith("nome_chave igual"):
        L += [f"> Perfil associado ao nome dos votos por correspondência de nomes (`{p.get('nome_chave')}`): {regra_perfil}.", ""]
    if perfil and p.get("status") == "ativo" and info["bloco"] == 1:
        L += ["> Status «ativo» no perfil diverge da situação calculada (mandato encerrado em `mandatos.json`): perfil a atualizar.", ""]
    if div: L += [f"> Cargo diverge: {div}.", ""]
    if mandatos and any(mm.get("duplicata_em_mandatos_json") for mm in mandatos): L += ["> Registro duplicado em `mandatos.json`: campos mais completos usados (ver Mandato abaixo).", ""]
    for h in hipoteses or []: L += [f"> Nomes parecidos, não fundidos: {h}", ""]
    if p.get("minibio"): L += ["## Minibio", "", texto_publico(p["minibio"]), ""]
    L += ["## Mandato (mandatos.json)", ""]
    if not mandatos: L += ["Sem registro único em `data/<ag>/mandatos.json` para este nome (lacuna de dados, não ausência de mandato; ver `mandato.md`).", ""]
    rot = (("cargo", "Cargo"), ("situacao", "Situação"), ("senado", "Senado"), ("nomeacao_dou", "Nomeação (DOU)"), ("posse", "Posse"), ("inicio", "Início"), ("inicio_tipo", "Início (nota)"),
           ("fim", "Fim"), ("fim_tipo", "Fim (nota)"), ("fim_nota", "Fim (nota)"), ("fim_legal", "Fim legal"), ("fim_legal_tipo", "Fim legal (tipo)"), ("fim_dou", "Fim (DOU)"),
           ("confianca", "Confiança"), ("confirmado", "Confirmado"), ("dou_conferido", "DOU conferido"))
    for i, mm0 in enumerate(mandatos, 1):
        mm = registro_publico(mm0)[0]
        if len(mandatos) > 1: L += [f"**Período {i}**", ""]
        for k, rotulo in rot:
            if mm.get(k) not in (None, ""): L.append(f"- {rotulo}: {mm[k]}")
        if mm.get("ato_dou") or mm.get("ato_dou_url"):
            L.append("- Ato no DOU: " + (f"[{mm.get('ato_dou') or mm['ato_dou_url']}]({mm['ato_dou_url']})" if mm.get("ato_dou_url") else mm["ato_dou"]))
        else: L.append("- Ato no DOU: a confirmar (nenhum ato registrado em `mandatos.json`)")
        for k in ("fonte_url", "fonte_url_govbr"):
            if mm.get(k): L.append(f"- Fonte: {_fonte_md(mm[k])}")
        for k in ("obs", "obs_pesquisa", "observacoes", "nota_cargo", "verificar", "duplicata_em_mandatos_json"):
            if mm.get(k): L.append(f"- Nota ({k}): {mm[k]}")
        L.append("")
    if p.get("mandato_inicio") or p.get("fim"):
        L += [f"No perfil: mandato de {p.get('mandato_inicio') or '?'} a {p.get('fim') or '?'}" + (f" ({texto_publico(p['mandato_nota'])})" if p.get("mandato_nota") else ""), ""]
    L += ["Registro completo: [mandato.md](mandato.md). Data confirmada só com fonte; estimativa vem marcada como tal na própria fonte.", ""]
    fontes = [f for f in _lista(p.get("fontes")) if not _IRIS.search(str(f))]
    if fontes or p.get("verificado_em"):
        L += ["## Fontes do perfil", ""] + [f"- {_fonte_md(u)}" for u in fontes]
        if p.get("verificado_em"): L.append(f"- Verificado em {p['verificado_em']} · confiança {p.get('confianca') or 'não informada'}")
        L.append("")
    fl = []
    if foto and p.get("foto_fonte"):
        fl.append("- foto: " + " · ".join(str(x) for x in (p.get("foto_fonte"), p.get("foto_licenca")) if x))
    fl += [f"- {x}" for x in (foto_notas or [])]
    if fl: L += ["## Foto", ""] + fl + [""]
    L += ["## Nesta pasta", "", "- [perfil.md](perfil.md): votos, relatorias, acompanha/diverge/vista, argumentos recorrentes e evidências",
          "- [votos.csv](votos.csv): todos os votos com link do vídeo no minuto", "- [falas.md](falas.md): falas em audiências, participativas e workshops",
          "- [mandato.md](mandato.md): registro de mandato", ""]
    L += ["## Na pasta da agência", ""]
    if pasta: L.append(f"- [agencias/{ag}/diretores/{pasta}/](../../../agencias/{ag}/diretores/{pasta}/): cópia por agência, com `perfil_<tema>.md` (perfil por tema); pode estar defasada até o próximo `organizar.py`")
    else: L.append(f"- `agencias/{ag}/diretores/` ainda não gerada para esta pessoa (rode `organizar.py {ag}` e depois `diretores_pasta.py {ag} --corrigir-agencias`)")
    if tem_agencia: L.append(f"- [agencias/{ag}/](../../../agencias/{ag}/): reuniões, temas e exportações")
    L += ["", "Aviso: a legenda do YouTube é automática (nomes, números e valores podem estar errados); o minuto de quem só acompanha o relator é aproximado.", ""]
    return "\n".join(L)
