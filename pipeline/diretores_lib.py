"""Funções compartilhadas do organizar.py e do diretores_pasta.py (pasta por pessoa diretores/<ag>/<nome>/):
slug, casamento EXATO e conservador de mandato (sem «primeiro nome»), falas por nome completo, associação perfil × votos, situação e ficha.
Regras: igualdade normalizada do campo diretor; senão do nome_completo; senão nomes contidos (≥ 2 palavras) com candidato ÚNICO; ambíguo → nada.
Repositório público: nada de fonte_iris/IRIS nos textos gerados; motivo de saída ou afastamento de pessoa só aparece com URL pública no próprio texto
(sem URL, o motivo é omitido e fica só o fato oficial: data e ato). A omissão é listada por motivos_omitidos() para o trabalho de dados.
Links de ata: video_id «ata_*» não é vídeo do YouTube; o link vem de meta.url da análise (PDF da ata) e nunca recebe &t= (link_video); voto sem minuto (ts vazio/0:00:00)
também fica sem &t= (seg_link), nunca &t=0s.
Texto público: a menção à tabela IRIS cai sempre (até em texto com URL); o motivo de saída só é omitido sem URL; parênteses ficam balanceados (_cortar).
Ordem (chave_ordem/chave_grupo, usada também por design.ordem_diretoria): bloco · grupo (DG, titular, substituto) · início · fim legal · nome. Início: inicio_ordem().
Rótulo do fim: status_fim_legal() («fim legal» só com fim em ato ou confirmado = sim; «prazo legal (a confirmar em ato)»; «fim (estimado)»; «fim (a confirmar)»).
Uso: import diretores_lib as L (os scripts põem pipeline/ no sys.path)."""
import datetime, json, os, re, unicodedata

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


def segundos(ts):
    """'h:mm:ss' ou 'mm:ss' → segundos (None/vazio → 0, como o organizar.py sempre fez). Para montar link use seg_link()."""
    h = [int(x) for x in (ts or "0:0:0").split(":")][-3:]
    return sum(a * b for a, b in zip(reversed(h), (1, 60, 3600)))


def seg_link(ts):
    """Minuto para o &t= do link: segundos de 'h:mm:ss'/'mm:ss', ou None quando o voto não tem minuto (ts vazio/None ou «0:00:00», que é placeholder
    de «sem minuto» e não o início do vídeo). None → link sem &t= (nunca &t=0s)."""
    s = segundos(ts) if ts else 0
    return s or None


_ATAS = {}


def link_ata(video_id, analise_dir=None):
    """URL da ata oficial (meta.url de <analise_dir>/<video_id>.analise.json) ou '' (nunca um link do YouTube inexistente)."""
    chave = (analise_dir, video_id)
    if chave not in _ATAS:
        url = ""
        f = f"{analise_dir}/{video_id}.analise.json" if analise_dir else ""
        if f and os.path.exists(f):
            try: url = (json.load(open(f, encoding="utf-8")).get("meta") or {}).get("url") or ""
            except (OSError, ValueError): url = ""
        _ATAS[chave] = url
    return _ATAS[chave]


def link_video(video_id, seg=None, analise_dir=None):
    """Link do vídeo no minuto (&t=seg s). Para video_id «ata_*»: URL da ata oficial (ou vazio), sem &t=. seg None (sem minuto): link do vídeo SEM &t=, como
    consulta.link(). Para o minuto de um VOTO use seg_link(ts): ts vazio ou 0:00:00 vira None; um trecho/fala que de fato começa em 0 s mantém &t=0s."""
    if str(video_id).startswith("ata_"): return link_ata(video_id, analise_dir)
    return f"https://www.youtube.com/watch?v={video_id}" + (f"&t={seg}s" if seg is not None else "")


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
_TRIM = (re.compile(rf"\s*,?\s*(?:na\s+)?vaga\s+(?:(?:aberta|deixada|decorrente|originada)\s+)?(?:pel[ao]|d[aeo]s?)\s+ren[úu]ncia(?:\s+d[eoa]s?\s+{_NOME})?"),  # a oração inteira, não só a renúncia
         re.compile(rf"\s*,?\s*(?:pela|por)\s+ren[úu]ncia(?:\s+d[eoa]s?\s+{_NOME})?"), re.compile(r"\s+por\s+decis[ãa]o\s+judicial"))
_PAREN = re.compile(r"\s*\([^()]*(?:" + _MOT.pattern + r")[^()]*\)")
_VAGA_SOLTA = re.compile(r"\s*,?\s*(?:na\s+)?vaga\s+(?:aberta|deixada|decorrente|originada)(?=\s*(?:[(;.,|]|$))")  # sobra «na vaga aberta» sem complemento
_PAREN_VAZIO = re.compile(r"\s*\(\s*\)")
_PONTO_SOLTO = re.compile(r"\s*[;,]\s*(?=[.;])|\s*[;,]\s*$")  # «A;.» → «A.»  ·  «A;» → «A»


def _grupos(t):
    """[(i, j)] dos grupos de parênteses de nível 0 em t (t[i] == «(» e t[j-1] == «)»); abertura sem fecho fica de fora."""
    out, nivel, ini = [], 0, 0
    for k, ch in enumerate(t):
        if ch == "(":
            if nivel == 0: ini = k
            nivel += 1
        elif ch == ")" and nivel:
            nivel -= 1
            if nivel == 0: out.append((ini, k + 1))
    return out


def _pecas(t):
    """[(i, j)] das orações de t (separadas por « | » ou por «.»/«;» + espaço), sem separar o que está DENTRO de parênteses."""
    gs = _grupos(t); out, ini = [], 0
    for m in re.finditer(r"\s+\|\s+|(?<=[.;])\s+", t):
        if any(i < m.start() < j for i, j in gs): continue
        out.append((ini, m.start())); ini = m.end()
    return out + [(ini, len(t))]


def _cortar(t, motivo=True):
    """Tira de t as orações que citam a tabela IRIS (sempre) ou um motivo de saída/afastamento (só com motivo=True). → (texto, cortou, omitiu_motivo).
    Parênteses ficam balanceados: se a menção está DENTRO de um parêntese, só a oração de dentro cai e o texto de fora (ex.: o marcador «estimado»,
    «aproximado») permanece; se o parêntese ficar vazio, ele some. Sem nada a tirar devolve t intacto."""
    spans = _pecas(t); novas = []; cortou = omit = descartou = False
    for a, b in spans:
        p = t[a:b]; gs = _grupos(p)
        fora = "".join(p[x:y] for x, y in zip([0] + [j for _, j in gs], [i for i, _ in gs] + [len(p)]))  # a oração sem o conteúdo dos parênteses
        if _IRIS.search(fora): descartou = True; novas.append(None); continue
        if motivo and _MOT.search(fora): descartou = omit = True; novas.append(None); continue
        for i, j in reversed(gs):
            novo, c, o = _cortar(p[i + 1:j - 1], motivo)
            if not c: continue
            cortou = True; omit = omit or o
            p = (p[:i] + f"({novo})" + p[j:]) if novo.strip() else (p[:i].rstrip() + p[j:])
        novas.append(p)
    if not (descartou or cortou): return t, False, False
    if not descartou:  # só orações dentro de parênteses mudaram: os separadores de fora ficam como estavam
        r, ant = "", 0
        for (a, b), p in zip(spans, novas): r += t[ant:a] + p; ant = b
        return r + t[ant:], True, omit
    fim = t.rstrip().endswith(".")
    r = "; ".join(x for x in (re.sub(r"[;.\s]+$", "", p.strip()) for p in novas if p is not None) if x)
    return (r + "." if r and fim else r), True, omit


def _limpar_txt(t):
    """→ (texto sem IRIS e sem motivo, motivo_omitido). A menção à tabela IRIS cai SEMPRE, inclusive em texto com URL; o filtro de motivo só vale sem URL
    (texto com URL pública fica com o motivo, com a fonte visível ao lado).
    Ao tirar o motivo tira a oração inteira («na vaga aberta pela renúncia de X (MSF 24/2022)» → «(MSF 24/2022)»), nunca sobra «na vaga aberta» solto."""
    if not isinstance(t, str): return t, False
    com_url = bool(_URL.search(t)); omit = False
    if not com_url:
        orig = t
        while True:
            n = _PAREN.sub("", t)
            if n == t: break
            t = n
        for r in _TRIM: t = r.sub("", t)
        t = _VAGA_SOLTA.sub("", t); t = _PAREN_VAZIO.sub("", t); t = _PONTO_SOLTO.sub("", t)
        while True:
            n = _PAREN.sub("", t)
            if n == t: break
            t = n
        omit = t != orig
    t, _, om = _cortar(t, motivo=not com_url)
    return t, omit or om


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


def falas_do_diretor(conexao, nome, limite=40, analise_dir=None):
    """Falas/menções em audiências, participativas e workshops, por NOME COMPLETO normalizado (não pelo primeiro nome).
    Mesma consulta e mesmo formato de `consulta.py falas`, filtrando por igualdade do nome. analise_dir: onde achar a ata de video_id «ata_*»."""
    cur = conexao.execute("select f.*, v.titulo from falas_diretores f join videos v on v.id=f.video_id order by (f.fonte='estruturada') desc, f.video_id, f.t")
    cols = [d[0] for d in cur.description]; n = norm(nome); out = []
    for linha in cur:
        r = dict(zip(cols, linha))
        if norm(r["diretor"]) != n: continue
        lk = link_video(r["video_id"], r["t"], analise_dir)
        marca = f"[{_hms(r['t'])}]({lk})" if lk else _hms(r["t"])
        out.append(f"- {r['tipo_video']}: {(r['titulo'] or '')[:60]} · {marca} — {('**' + r['resumo'] + '** ') if r['resumo'] else ''}«{(r['texto'] or '')[:260]}…» ({r['fonte']})")
        if len(out) >= limite: break
    return "\n".join(out) + ("\n" if out else "")


def votos_csv(conn, nome, analise_dir=None):
    """votos.csv da pessoa (diretores/<ag>/<nome>/ e agencias/<ag>/diretores/<nome>/; organizar.py e diretores_pasta.py usam esta mesma função).
    Coluna link: vídeo no minuto (&t=segundos); voto sem minuto (ts vazio ou 0:00:00): link do vídeo sem &t=; para ata sem vídeo («ata_*») o PDF da ata (meta.url)
    sem &t=, ou vazio se a análise não tiver url."""
    import csv, io
    buf = io.StringIO(); w = csv.writer(buf); w.writerow(["data", "reuniao", "item", "relator", "assunto", "voto", "categoria", "ts", "justificativa", "confianca", "link"])
    for r in conn.execute("select r.data, r.numero, i.item, i.relator, i.assunto, v.voto, v.categoria, v.ts, v.justificativa, v.confianca, r.video_id from votos v join itens i on i.id=v.item_id join reunioes r on r.id=i.reuniao_id where v.diretor=? order by r.data", (nome,)):
        w.writerow([*list(r)[:10], link_video(r[10], seg_link(r[7]), analise_dir)])
    return buf.getvalue()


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
_RE_SUB_CARGO = re.compile(r"\bdir(?:etor|etora)\s+(?:substitut|interin)", re.I)
_RE_DG = re.compile(r"dir(?:etor|etora)[\s-]+geral(?!\s+(?:substitut|interin))|presidente", re.I)
INICIO_CAMPOS = ("inicio", "posse", "nomeacao_dou", "nomeacao")  # ordem de preferência da data de início (depois: primeiro voto na base)


def _cab(c):
    """Cargo propriamente dito: o texto antes do primeiro «(» ou «;» (o histórico entre parênteses não define o grupo de ordem)."""
    return re.split(r"[(;]", c or "")[0]


def _ate(s):
    """Último dia possível de uma data parcial (AAAA, AAAA-MM, AAAA-MM-DD), para comparar sem erro com «hoje»."""
    s = str(s or "")
    return s + "-12-31" if re.fullmatch(r"\d{4}", s) else s + "-31" if re.fullmatch(r"\d{4}-\d{2}", s) else s[:10]


def _iso_br(d):
    m = re.fullmatch(r"(\d{2})/(\d{2})/(\d{4})", d or "")
    return f"{m[3]}-{m[2]}-{m[1]}" if m else None


def _eh_substituto(m):
    return norm((m or {}).get("situacao") or "").startswith("substitut") or bool(_RE_SUB_CARGO.search(_cab((m or {}).get("cargo"))))


def _data_iso(v):
    """Primeira data de um valor (str com AAAA-MM-DD / AAAA-MM / dd/mm/aaaa, dict com «data», lista) em ISO; None se não houver."""
    if isinstance(v, dict): v = v.get("data") or v.get("inicio") or ""
    if isinstance(v, list): v = v[0] if v else ""
    t = str(v or "")
    r = re.search(r"\d{4}-\d{2}(?:-\d{2})?", t)
    if r: return r[0]
    r = re.search(r"(\d{2})/(\d{2})/(\d{4})", t)
    return f"{r[3]}-{r[2]}-{r[1]}" if r else None


def data_inicio(m, primeiro_voto=None):
    """Data de início para ordenar: primeira disponível entre inicio, posse, nomeacao_dou (data), nomeacao e, por fim, o primeiro voto na base.
    → (data ISO ou None, origem ou None)."""
    for c in INICIO_CAMPOS:
        d = _data_iso((m or {}).get(c))
        if d: return d, c
    return (primeiro_voto, "primeiro voto na base") if primeiro_voto else (None, None)


def nao_diretor(perfil):
    """True quando o perfil canônico diz que a pessoa não é diretor (tipo «superintendente», «secretário» etc.), mas aparece votando na base."""
    t = norm((perfil or {}).get("tipo") or "")
    return bool(t) and t != "diretor"


def _periodo_perfil(p):
    """Fim de período indicado pelo perfil (texto «dd/mm/aaaa–dd/mm/aaaa» no cargo/nota, ou campo fim ISO) → (texto como na fonte, ISO) ou None."""
    for c in ("cargo", "mandato_nota"):
        r = re.search(r"(\d{2}/\d{2}/\d{4})\s*[–-]\s*(\d{2}/\d{2}/\d{4})", p.get(c) or "")
        if r: return r[2], _iso_br(r[2])
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(p.get("fim") or "")): return p["fim"], p["fim"]
    return None


_FIM_EM_ATO = {"decreto", "ato", "dou", "lei", "portaria", "oficial", "confirmado"}  # fim_legal_tipo que já diz que o fim consta de ato


def status_fim_legal(m):
    """'legal' · 'prazo' · 'estimado' · 'a confirmar'. Só 'legal' autoriza o rótulo «fim legal»: o fim consta de ato (fim_dou/fim_dou_url) ou o registro está
    confirmado = sim, sem confiança baixa e sem renúncia. Regras, nesta ordem:
    tipo estimado/inferido → estimado · tipo «não confirmado»/«a confirmar», renúncia ou confiança baixa → a confirmar ·
    tipo «legal» (data derivada do prazo legal do mandato): legal só com confirmado = sim, ou com fim_dou e confirmado diferente de não; senão prazo
    («prazo legal (a confirmar em ato)») · tipo de ato (decreto, portaria…): legal, salvo confirmado = não · sem tipo: confirmado = não → a confirmar;
    fim_dou presente → legal; confirmado = sim → legal; o resto (inclusive dou_conferido/ato_dou_url, que são da NOMEAÇÃO e não provam o fim) → a confirmar."""
    t = norm(str(m.get("fim_legal_tipo") or "")); conf = norm(str(m.get("confirmado") or ""))
    nao, sim = conf.startswith("nao"), conf.startswith("sim")
    fim_dou = bool(m.get("fim_dou") or m.get("fim_dou_url"))
    if t.startswith(("estimad", "inferid")): return "estimado"
    if "confirmar" in t or t.startswith(("nao", "renunc")) or norm(str(m.get("confianca") or "")) == "baixa": return "a confirmar"
    if t == "legal": return "legal" if sim or (fim_dou and not nao) else "prazo"
    if t in _FIM_EM_ATO: return "a confirmar" if nao else "legal"
    if t or nao: return "a confirmar"
    return "legal" if fim_dou or sim else "a confirmar"


_ROT_FIM = {"legal": "fim legal", "prazo": "prazo legal (a confirmar em ato)", "estimado": "fim (estimado)", "a confirmar": "fim (a confirmar)"}


def rotulo_fim_legal(m): return _ROT_FIM[status_fim_legal(m)]


def _rotulo_fim_so(m):
    """Rótulo do `fim` quando não há fim_legal: «fim (estimado)» / «fim (a confirmar)» só se o tipo do registro disser; senão «fim»."""
    t = norm(str(m.get("fim_legal_tipo") or ""))
    return "fim (estimado)" if t.startswith(("estimad", "inferid")) else "fim (a confirmar)" if ("confirmar" in t or t.startswith("nao")) else "fim"


def _fim_txt(m, hoje):
    fim, fl = m.get("fim"), m.get("fim_legal"); rot = rotulo_fim_legal(m)
    if not fim and not fl: return "sem data de fim registrada"
    if fl == hoje or (not fl and fim == hoje): return "último dia do mandato" + (f"; {rot} {fl}" if fl else "")
    if fim and fl and fim != fl: return f"fim {fim}; {rot} {fl}"
    return f"{rot} {fl}" if fl else f"{_rotulo_fim_so(m)} {fim}"


def _fim_ref(m):
    """Data (dia) de fim registrada para comparar com o último voto: `fim` se for dia; `fim` parcial AAAA-MM com fim_legal do mesmo mês → o fim_legal
    (dia); `fim` parcial sozinho → último dia do mês; sem `fim` → fim_legal."""
    fim, fl = str(m.get("fim") or ""), str(m.get("fim_legal") or "")
    if len(fim) >= 10: return fim[:10]
    if fim and len(fl) >= 10 and fl.startswith(fim): return fl[:10]
    return _ate(fim) if fim else (fl[:10] if len(fl) >= 10 else None)


def _dou(m):
    """(asterisco, nota). Asterisco «sem ato conferido no DOU» só quando o registro NÃO traz dou_conferido nem ato_dou_url. Com ato conferido e confirmado
    = não/parcial: sem asterisco, nota «ato conferido no DOU em <data>; confirmação de posse/fim pendente»."""
    d, url = m.get("dou_conferido"), m.get("ato_dou_url")
    if not (d or url): return True, ""
    if not norm(str(m.get("confirmado") or "")).startswith(("nao", "parcial")): return False, ""
    return False, (f"ato conferido no DOU em {d}" if d else "ato com link do DOU em mandatos.json") + "; confirmação de posse/fim pendente"


def _substituicao(perfil, mandatos):
    """(papel, fonte) quando mandatos.json (cargo/situacao de qualquer período) ou o texto do perfil (cargo, minibio, mandato_nota, foto_nota) registra
    substituto/interino: papel «substituto», «interino» ou «substituto e interino»; fonte «mandatos.json», «minibio» ou «perfil, campo <cargo|mandato_nota|foto_nota>». Sem registro → ("", "")."""
    def achar(tx):
        n = norm(tx); return {w for w, rx in (("substituto", "substitut"), ("interino", "interin")) if re.search(rx, n)}
    ordem = lambda ws: " e ".join(w for w in ("substituto", "interino") if w in ws)
    pm = set().union(*[achar(f"{m.get('cargo') or ''} {m.get('situacao') or ''}") for m in mandatos]) if mandatos else set()
    if pm: return ordem(pm), "mandatos.json"
    p = perfil or {}; achados = [(k, achar(str(p.get(k) or ""))) for k in ("minibio", "cargo", "mandato_nota", "foto_nota")]
    achados = [(k, w) for k, w in achados if w]
    if not achados: return "", ""
    k0 = achados[0][0]  # primeiro campo do perfil que registra a substituição
    return ordem(set().union(*[w for _, w in achados])), "minibio" if k0 == "minibio" else f"perfil, campo {k0}"


_RE_CONVOCACAO = re.compile(r"convoca[çc][ãa]o\s+publicada\s+(?:no\s+DOU\s+)?(?:de|em)\s+(\d{2}/\d{2}/\d{4})", re.I)


def _data_br(d):
    """AAAA-MM-DD → dd/mm/aaaa (outra forma volta como veio)."""
    r = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", str(d or ""))
    return f"{r[3]}/{r[2]}/{r[1]}" if r else d


def convocacao_publicada(m, apos=None, hoje=None):
    """Data ISO da convocação mais recente que mandatos.json registra como «convocação publicada em/no DOU de dd/mm/aaaa» (campos ato_dou_detalhe, obs e
    mandato_anterior.obs do registro), só se for posterior a `apos` (ISO; None = qualquer) e não posterior a `hoje` (ISO). Senão None."""
    ma = (m or {}).get("mandato_anterior")
    textos = [str((m or {}).get(k) or "") for k in ("ato_dou_detalhe", "obs")] + [str(ma.get("obs") or "") if isinstance(ma, dict) else str(ma or "")]
    datas = [_iso_br(x) for t in textos for x in _RE_CONVOCACAO.findall(t)]
    datas = [d for d in datas if d and (not apos or d > apos) and (not hoje or d <= hoje)]
    return max(datas) if datas else None


def _situacao_mandato(mandatos, perfil, hoje, ultimo_voto):
    """(bloco, texto) só pelo mandato (sem asterisco, nota do DOU nem aviso de «não é diretor»)."""
    p = perfil or {}; m = mandatos[-1] if mandatos else None
    ex = p.get("status") == "ex-dirigente"
    if not m:
        if ex: return 1, f"ex-dirigente (saída {p.get('data_saida') or 'não informada'}; mandato ainda não levantado)"
        return 2, "sem mandato registrado (lacuna de dados, não ausência de mandato)"
    fim, fl = m.get("fim"), m.get("fim_legal"); ref = fim or fl
    renunc = norm(str(m.get("fim_legal_tipo") or "")) == "renuncia"
    fref = _fim_ref(m)
    depois = bool(ultimo_voto and fref and ultimo_voto > fref)
    encerrado = ex or bool(ref and _ate(ref) < hoje)
    sit = texto_publico(m.get("situacao") or "")
    if encerrado:
        if renunc or depois:
            partes = [f"{rotulo_fim_legal(m)} {fl}"] if fl else ([f"fim registrado {fim}"] if fim else [])
            if renunc:
                partes.append("saída antes do fim legal registrada em mandatos.json" + (f"; fim registrado {fim}" if fim and fl and fim != fl else "") + ("" if fim or fl else " (data não registrada)"))
            if ultimo_voto: partes.append(f"último voto na base: {ultimo_voto}" + (" (depois do fim registrado; conferir)" if depois else ""))
            elif renunc: partes.append("sem votos na base")
            return 1, f"ex-dirigente ({'; '.join(partes)})"
        if ref and _ate(ref) < hoje: return 1, f"ex-dirigente ({_fim_txt(m, hoje)})"
        return 1, f"ex-dirigente (saída {p.get('data_saida') or 'não informada'}, segundo o perfil; mandatos.json: {_fim_txt(m, hoje)})"
    pp = _periodo_perfil(p)
    if pp and pp[1] and pp[1] < hoje:
        if not fim and not fl: return 1, f"ex-dirigente (período do perfil encerrado em {pp[0]}; conferir; mandatos.json: {_fim_txt(m, hoje)})"
        return 0, f"período do perfil encerrado em {pp[0]}; conferir (mandatos.json: {_fim_txt(m, hoje)})"
    if sit.lower().startswith("afastad"):
        txt = f"{sit}; {_fim_txt(m, hoje)}"
        a = re.search(r"desde\s+([a-zç]{3})\w*/(\d{4})", sit.lower())
        if a and a[1] in _MES and ultimo_voto and ultimo_voto > f"{a[2]}-{_MES[a[1]]:02d}-31":
            txt += f"; último voto na base em {ultimo_voto}, posterior ao afastamento registrado; conferir"
        return 0, txt
    return 0, "em exercício (" + ("substituto; " if _eh_substituto(m) else "") + _fim_txt(m, hoje) + ")"


def situacao_info(mandatos, perfil, hoje=None, ultimo_voto=None, votos=None):
    """Situação calculada de mandatos.json (e status/período do perfil). → dict(bloco, texto, asterisco).
    bloco: 0 em exercício · 1 encerrado · 2 sem mandato registrado. asterisco: sem ato conferido no DOU (nem dou_conferido nem ato_dou_url no mandato);
    com ato conferido e confirmado = não/parcial o texto traz «ato conferido no DOU em <data>; confirmação de posse/fim pendente», sem asterisco.
    votos = {n, rel, primeiro, ultimo}: quem o perfil diz que não é diretor (superintendente etc.) e vota na base ganha
    «não é diretor: cargo X; votos registrados como … entre A e B» no lugar de «lacuna de dados»."""
    hoje = (hoje or datetime.date.today()).isoformat(); p = perfil or {}
    m = mandatos[-1] if mandatos else None
    bloco, texto = _situacao_mandato(mandatos, perfil, hoje, ultimo_voto)
    ast, nota = _dou(m) if m else (False, "")
    if nota: texto += "; " + nota
    conv = None
    if m and bloco == 1:  # encerrado, mas mandatos.json traz convocação publicada depois do fim registrado: não é «ex-dirigente» categórico
        pp = _periodo_perfil(p); conv = convocacao_publicada(m, _fim_ref(m) or (pp[1] if pp else None), hoje)
        if conv: texto += f"; nova convocação publicada no DOU de {_data_br(conv)} (fonte secundária; início e portaria a confirmar)"
    if nao_diretor(p) and votos and votos.get("n"):
        cargo = texto_publico(p.get("cargo")) or texto_publico(p.get("unidade")) or p.get("tipo")
        ate = f" entre {votos['primeiro']} e {votos['ultimo']}" if votos.get("primeiro") else ""
        rel = f"relator em {votos['rel']} itens" if votos.get("rel") else ""
        papel, fonte = _substituicao(p, mandatos)
        if papel:  # há registro de substituição/interinidade: não se diz «não é diretor» sem mais
            pre = f"perfil canônico é de {p.get('tipo')} (cargo {cargo}); atuou como {papel} (fonte: {fonte})" + (f"; {rel}" if rel else "") + f"; votos registrados{ate}"
        else: pre = f"não é diretor: cargo {cargo}; votos registrados como {rel or 'participante votante em itens'}{ate}"
        texto = pre + (f"; mandatos.json: {texto}" if m else "")
    return {"bloco": bloco, "texto": texto, "asterisco": ast, "convocacao": conv}


def situacao(mandatos, perfil, hoje=None, ultimo_voto=None, votos=None):
    """(bloco, texto): 0 em exercício · 1 encerrado · 2 sem mandato registrado. Texto termina em \\* quando o mandato não tem ato conferido no DOU."""
    i = situacao_info(mandatos, perfil, hoje, ultimo_voto, votos)
    return i["bloco"], i["texto"] + ("\\*" if i["asterisco"] else "")


def grupo_ordem(mandatos):
    """0 Diretor-Geral/Presidente (só pelo cargo, não pelo histórico entre parênteses) · 1 titular · 2 substituto (situacao começa com «substitut» ou cargo
    «Diretor substituto»/«Diretora substituta») ou sem mandato (skill ordem-diretoria)."""
    m = mandatos[-1] if mandatos else None
    if not m: return 2
    if _eh_substituto(m): return 2
    return 0 if _RE_DG.search(_cab(m.get("cargo"))) else 1


_NOMEACAO = ("nomeacao_dou", "nomeacao")


def _nomeacao_de_cargo_anterior(m, perfil):
    """True quando mandatos.json diz Diretor-Geral/Presidente e o perfil registra só Diretor (ou substituto): a nomeação do DOU é a de Diretor, cargo anterior ao
    de Direção-Geral (o † do índice), não o início no cargo do grupo. Sem perfil ou sem cargo não dá para saber → False."""
    cp = (perfil or {}).get("cargo")
    return bool(cp and (m or {}).get("cargo") and grupo_ordem([m]) == 0 and _grupo_cargo(cp) != 0)


def nomeacao_ignorada(mandatos, perfil=None):
    """True quando a única data de início do último período é uma nomeacao_dou/nomeacao de cargo anterior (ver _nomeacao_de_cargo_anterior) e por isso não vale."""
    ms = [x for x in _lista(mandatos) if x]; m = ms[-1] if ms else None
    d, o = data_inicio(m)
    return bool(d and o in _NOMEACAO and _nomeacao_de_cargo_anterior(m, perfil))


def inicio_ordem(mandatos, perfil=None, primeiro_voto=None, base_inicio=None):
    """Data de início para ORDENAR (não é data oficial). → (data ISO ou None, origem ou None, incerto).
    1) data_inicio() do último período (inicio → posse → nomeacao_dou → nomeacao), menos a nomeação de cargo anterior (ver _nomeacao_de_cargo_anterior);
    2) se não houver, o MENOR `inicio` entre os períodos do mesmo grupo de cargo (grupo_ordem);
    3) por fim, o primeiro voto na base. Se ele coincide com a primeira data da base (base_inicio), a data é censurada pelo início da base:
       «início anterior ou desconhecido» (incerto=True); o empate entre essas pessoas se resolve pelo fim legal e depois pelo nome (chave_grupo)."""
    ms = [x for x in _lista(mandatos) if x]; m = ms[-1] if ms else None
    d, o = (None, None) if nomeacao_ignorada(ms, perfil) else data_inicio(m)
    if d: return d, o, False
    if ms:
        g = grupo_ordem(ms)
        ini = sorted(i for x in ms for i in [_data_iso(x.get("inicio"))] if i and grupo_ordem([x]) == g)
        if ini: return ini[0], "inicio (primeiro período do cargo)", False
    if primeiro_voto: return primeiro_voto, "primeiro voto na base", bool(base_inicio and primeiro_voto <= base_inicio)
    return None, None, False


def _fim_ordem(mandatos):
    """Fim legal (senão `fim`) do último período, como último dia possível da data (quem saiu antes vem antes); sem fim, depois de todos."""
    m = mandatos[-1] if mandatos else None
    f = (m or {}).get("fim_legal") or (m or {}).get("fim")
    return _ate(f) if f else "9999-12-31"


def chave_grupo(mandatos, perfil=None, primeiro_voto=None, base_inicio=None):
    """(grupo, data de início, fim): a parte da ordem que não depende da situação. Índice (chave_ordem) e design.ordem_diretoria usam esta mesma função."""
    mandatos = _lista(mandatos)
    return (grupo_ordem(mandatos), inicio_ordem(mandatos, perfil, primeiro_voto, base_inicio)[0] or "9", _fim_ordem(mandatos))


def chave_ordem(nome, mandatos, perfil, hoje=None, ultimo_voto=None, primeiro_voto=None, votos=None, base_inicio=None):
    """(bloco, grupo, data de início, fim, nome). Início: inicio_ordem(); sem nenhuma data, vai ao fim do grupo. Empate de início: quem saiu antes (fim legal) vem
    antes e só depois o nome. base_inicio = primeira data de reunião com voto na base da agência (para reconhecer a data censurada)."""
    return (situacao_info(mandatos, perfil, hoje, ultimo_voto, votos)["bloco"], *chave_grupo(mandatos, perfil, primeiro_voto, base_inicio), nome)


def _tipos_cargo(c):
    """Tipos do cargo (texto inteiro): {geral, titular, interino, substituto}. «Diretor-Geral interino (2021) e diretor» → {interino, titular}."""
    t = norm(c); tp = set()
    if re.search(r"\binterin", t): tp.add("interino")
    if re.search(r"\bsubstitut", t): tp.add("substituto")
    if re.search(r"\b(?:diretora?\s+geral|dg|presidente)\b(?!\s+(?:substitut|interin))", t): tp.add("geral")
    resto = re.sub(r"\b(?:diretora?\s+geral|dg)\b(?:\s+(?:substitut\w*|interin\w*))?|\bdiretora?\s+(?:substitut\w*|interin\w*)|\bpresidente\b", " ", t)
    if re.search(r"\bdiretora?\b|\btitular\b", resto): tp.add("titular")
    return tp


def cargo_diverge(perfil, mandato):
    """Texto de aviso quando o cargo do perfil e o de mandatos.json divergem; senão None. Compara CONJUNTOS de tipos (geral, titular, interino, substituto):
    só diverge se nenhum contém o outro («Diretor (2021–2022)» × «Diretor-Geral interino (2021) e diretor» não diverge)."""
    cp, cm = (perfil or {}).get("cargo"), (mandato or {}).get("cargo")
    if not (cp and cm): return None
    a, b = _tipos_cargo(cp), _tipos_cargo(cm)
    if a and b and not (a <= b or b <= a): return f"perfil «{texto_publico(cp)}» × mandatos.json «{texto_publico(cm)}»"
    return None


def _grupo_cargo(c):
    """Grupo de ordem de um cargo em texto (mesma regra de grupo_ordem, só pelo cargo antes dos parênteses)."""
    h = _cab(c)
    return 2 if _RE_SUB_CARGO.search(h) else 0 if _RE_DG.search(h) else 1


def cargo_mandatos_se_grupo_difere(perfil, mandatos):
    """O índice mostra o cargo do perfil, mas a ordem do grupo vem de mandatos.json: se o grupo do cargo do perfil for outro, devolve o cargo de
    mandatos.json (para «Cargo (mandatos.json)» com †); senão None."""
    cp, m = (perfil or {}).get("cargo"), (mandatos[-1] if mandatos else None)
    if not (cp and m and m.get("cargo")): return None
    return texto_publico(m["cargo"]) if _grupo_cargo(cp) != grupo_ordem(mandatos) else None


def _lista(v): return v if isinstance(v, list) else ([v] if v else [])


def _fonte_md(u):
    u = str(u)
    return f"<{u}>" if u.startswith("http") else f"`{u}`"


def ficha_md(perfil, mandatos, ag="", nome="", pasta="", n_votos=None, periodo=None, regra_perfil=None, similar=None, foto=None, hoje=None,
             foto_notas=None, tem_agencia=False, hipoteses=None, n_relator=None):
    """ficha.md da pessoa. perfil = JSON de data/<ag>/dirigentes (ou None), mandatos = lista de períodos casados (ou dict/None).
    foto_notas = avisos sobre a foto (fonte não registrada, abaixo de 600 px); tem_agencia = existe agencias/<ag>/; hipoteses = textos «a confirmar»;
    n_relator = nº de votos como relator (para quem o perfil diz que não é diretor)."""
    mandatos = _lista(mandatos); p = perfil or {}; AG = ag.upper()
    hoje_d = hoje or datetime.date.today(); m = mandatos[-1] if mandatos else {}
    nome_completo = p.get("nome_completo") or m.get("nome_completo") or "não informado"
    cargo_p, cargo_m = texto_publico(p.get("cargo")), texto_publico(m.get("cargo"))
    div = cargo_diverge(perfil, m)
    cargo = f"perfil: {cargo_p} · mandatos.json: {cargo_m} (divergem; conferir)" if div else (cargo_p or cargo_m or "não informado")
    votos = {"n": n_votos, "rel": n_relator or 0, "primeiro": periodo[0], "ultimo": periodo[1]} if n_votos and periodo and periodo[0] else None
    info = situacao_info(mandatos, perfil, hoje_d, periodo[1] if periodo else None, votos)
    sit = info["texto"] + ("\\*" if info["asterisco"] else "")
    nd = nao_diretor(p) and bool(votos)
    L = [f"# {nome or p.get('nome_chave') or 'sem nome'} — {AG}", ""]
    if foto: L += [f"![{nome}]({foto})", ""]
    L += ["| Campo | Informação |", "|---|---|", f"| Nome completo | {nome_completo} |", f"| Agência | {AG} |", f"| Cargo | {cargo} |",
          f"| Status no perfil | {p.get('status') or 'sem perfil canônico'}" + (f" (saída {p['data_saida']})" if p.get("data_saida") else "") + " |",
          f"| Situação (calculada de mandatos.json) | {sit} |"]
    if n_votos is not None: L.append(f"| Votos na base | {n_votos}" + (f" (primeiro voto {periodo[0]}; último {periodo[1]})" if periodo and periodo[0] else "") + " |")
    if p.get("formacao"): L.append(f"| Formação | {p['formacao']} |")
    if p.get("unidade"): L.append(f"| Unidade | {p['unidade']} |")
    L += ["", f"Situação calculada em {hoje_d.isoformat()} a partir de `mandatos.json` (e do status do perfil)."
          + (" \\* sem ato conferido no DOU (`mandatos.json` não traz `dou_conferido` nem `ato_dou_url` para este mandato)." if info["asterisco"] else ""), ""]
    if not perfil and not mandatos:
        L += ["> Ficha mínima: lacuna de dados (mandato e perfil ainda não levantados), não ausência de mandato. Ver `pesquisador-dirigentes` (skill `perfis-dirigentes`).", ""]
    elif not perfil:
        L += ["> Sem perfil canônico: lacuna de dados (perfil ainda não levantado); o mandato vem de `mandatos.json`. Ver `pesquisador-dirigentes` (skill `perfis-dirigentes`).", ""]
    if not perfil and similar: L += [f"> Há perfil com nome parecido («{similar}»), mas não foi associado (cargo diferente ou correspondência não única); conferir com o `pesquisador-dirigentes`.", ""]
    if perfil and regra_perfil and not regra_perfil.startswith("nome_chave igual"):
        L += [f"> Perfil associado ao nome dos votos por correspondência de nomes (`{p.get('nome_chave')}`): {regra_perfil}.", ""]
    if nd:
        L += [f"> {info['texto'][0].upper() + info['texto'][1:]}. O perfil (tipo «{p.get('tipo')}») não o apresenta como diretor titular; a ficha lista os votos porque eles estão na base.", ""]
    elif perfil and p.get("status") == "ativo" and info["bloco"] == 1:
        if info.get("convocacao"):
            L += [f"> Status «ativo» no perfil diverge da situação calculada (mandato encerrado em `mandatos.json`): conferir; há nova convocação publicada no DOU de {_data_br(info['convocacao'])} (fonte secundária; início e portaria a confirmar).", ""]
        else: L += ["> Status «ativo» no perfil diverge da situação calculada (mandato encerrado em `mandatos.json`): perfil a atualizar.", ""]
    if div: L += [f"> Cargo diverge: {div}.", ""]
    if mandatos and any(mm.get("duplicata_em_mandatos_json") for mm in mandatos): L += ["> Registro duplicado em `mandatos.json`: campos mais completos usados (ver Mandato abaixo).", ""]
    for h in hipoteses or []: L += [f"> Nomes parecidos, não fundidos: {h}", ""]
    if p.get("minibio"): L += ["## Minibio", "", texto_publico(p["minibio"]), ""]
    L += ["## Mandato (mandatos.json)", ""]
    if not mandatos and nd: L += ["Sem registro em `data/<ag>/mandatos.json`: o perfil diz que a pessoa não é diretor (ver a situação acima); `mandatos.json` cobre diretores e substitutos de diretoria (ver `mandato.md`).", ""]
    elif not mandatos: L += ["Sem registro único em `data/<ag>/mandatos.json` para este nome (lacuna de dados, não ausência de mandato; ver `mandato.md`).", ""]
    if mandatos and periodo and periodo[0]:
        d0, o0 = data_inicio(mandatos[0])
        if d0 and periodo[0] < d0:
            if grupo_ordem([mandatos[0]]) == 0:  # o exemplo só vale quando o cargo do período é Diretor-Geral/Presidente
                L += [f"Primeiro voto na base ({periodo[0]}) é anterior ao início do mandato registrado ({d0}, campo `{o0}`): não é erro; a pessoa pode ter votado antes (por exemplo, como diretor antes de assumir a Direção-Geral) ou o período anterior não está em `mandatos.json`. Confira os períodos abaixo.", ""]
            else: L += [f"Primeiro voto na base ({periodo[0]}) antes do início registrado ({d0}, campo `{o0}`); conferir os períodos em `mandatos.json`.", ""]
    rot = (("cargo", "Cargo"), ("situacao", "Situação"), ("senado", "Senado"), ("nomeacao_dou", "Nomeação (DOU)"), ("posse", "Posse"), ("inicio", "Início"), ("inicio_tipo", "Início (nota)"),
           ("fim", "Fim"), ("fim_tipo", "Fim (nota)"), ("fim_nota", "Fim (nota)"), ("fim_legal", "Fim legal"), ("fim_legal_tipo", "Origem da data de fim (`fim_legal_tipo`)"), ("fim_dou", "Fim (DOU)"),
           ("confianca", "Confiança"), ("confirmado", "Confirmado"), ("dou_conferido", "DOU conferido"))
    for i, mm0 in enumerate(mandatos, 1):
        mm = registro_publico(mm0)[0]
        if len(mandatos) > 1: L += [f"**Período {i}**", ""]
        for k, rotulo in rot:
            if k == "fim_legal": rotulo = rotulo_fim_legal(mm0).capitalize()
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
