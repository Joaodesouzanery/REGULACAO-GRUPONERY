"""Funções compartilhadas do organizar.py e do diretores_pasta.py (pasta por pessoa diretores/<ag>/<nome>/):
slug, casamento EXATO e conservador de mandato (sem «primeiro nome»), falas por nome completo, associação perfil × votos e ficha.
Regras: igualdade normalizada do campo diretor; senão do nome_completo; senão nomes contidos (≥ 2 palavras) com candidato ÚNICO; ambíguo → nada.
Uso: import diretores_lib as L (os scripts põem pipeline/ no sys.path)."""
import datetime, json, re, unicodedata

STOP = {"de", "da", "do", "dos", "das", "e"}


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


def casar_mandatos(nome, lista):
    """→ (achados, ambiguos, regra). achados = todos os períodos da MESMA pessoa em mandatos.json (ordem por início);
    ambiguos = nomes dos registros concorrentes quando mais de uma pessoa serve (então achados = [])."""
    n = norm(nome)
    for campo, regra in (("diretor", "igualdade do campo diretor"), ("nome_completo", "igualdade com nome_completo")):
        hit = [m for m in lista if m.get(campo) and norm(m[campo]) == n]
        pessoas = sorted({m.get("diretor") for m in hit})
        if len(pessoas) > 1: return [], pessoas, "ambíguo"
        if hit: return sorted(hit, key=lambda m: m.get("inicio") or ""), [], regra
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


def mandato_md(nome, lista):
    """Conteúdo de mandato.md (organizar.py e diretores_pasta.py usam a mesma função)."""
    achados, amb, regra = casar_mandatos(nome, lista)
    cab = f"# Mandato — {nome}\n\n"
    if achados:
        return cab + "\n\n".join(json.dumps(m, ensure_ascii=False, indent=1) for m in achados) + f"\n\nAssociação ao mandatos.json: {regra}\n"
    if amb: return cab + f"sem registro único em mandatos.json (ambíguo: {', '.join(amb)})\n"
    return cab + "sem registro em mandatos.json\n"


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


def _fim(m): return (m or {}).get("fim") or (m or {}).get("fim_legal")


def situacao(mandatos, perfil, hoje=None):
    """(bloco, texto): 0 em exercício · 1 encerrado · 2 sem mandato registrado. Calculado de mandatos.json (e status do perfil)."""
    hoje = (hoje or datetime.date.today()).isoformat()
    m = mandatos[-1] if mandatos else None
    ex = (perfil or {}).get("status") == "ex-dirigente"
    if m:
        f = _fim(m)
        if ex or (f and str(f) < hoje): return 1, f"ex-dirigente (fim {f or perfil.get('data_saida') or 'não informado'})"
        s = m.get("situacao") or ""
        return 0, "em exercício" + (f" · {s[:70]}" if s else "")
    if ex: return 1, f"ex-dirigente (saída {perfil.get('data_saida') or 'não informada'})"
    return 2, "sem mandato registrado"


def grupo_ordem(mandatos):
    """0 Diretor-Geral/Presidente · 1 titular · 2 substituto ou sem mandato (skill ordem-diretoria)."""
    m = mandatos[-1] if mandatos else None
    if not m: return 2
    cargo = (m.get("cargo") or "").lower(); sub = "substitut" in ((m.get("situacao") or "").lower() + cargo)
    return 0 if (("geral" in cargo or "presidente" in cargo) and not sub) else 2 if sub else 1


def chave_ordem(nome, mandatos, perfil, hoje=None):
    return (situacao(mandatos, perfil, hoje)[0], grupo_ordem(mandatos), (mandatos[-1].get("inicio") if mandatos else None) or "9", nome)


def _lista(v): return v if isinstance(v, list) else ([v] if v else [])


def _fonte_md(u):
    u = str(u)
    return f"<{u}>" if u.startswith("http") else f"`{u}`"


def ficha_md(perfil, mandatos, ag="", nome="", pasta="", n_votos=None, periodo=None, regra_perfil=None, similar=None, foto=None, hoje=None):
    """ficha.md da pessoa. perfil = JSON de data/<ag>/dirigentes (ou None), mandatos = lista de períodos casados (ou dict/None)."""
    mandatos = _lista(mandatos); p = perfil or {}; AG = ag.upper()
    m = mandatos[-1] if mandatos else {}
    nome_completo = p.get("nome_completo") or m.get("nome_completo") or "não informado"
    cargo = p.get("cargo") or m.get("cargo") or "não informado"
    _, sit = situacao(mandatos, perfil, hoje)
    L = [f"# {nome or p.get('nome_chave') or 'sem nome'} — {AG}", ""]
    if foto: L += [f"![{nome}]({foto})", ""]
    L += ["| Campo | Informação |", "|---|---|", f"| Nome completo | {nome_completo} |", f"| Agência | {AG} |", f"| Cargo | {cargo} |",
          f"| Status no perfil | {p.get('status') or 'sem perfil canônico'}" + (f" (saída {p['data_saida']})" if p.get("data_saida") else "") + " |",
          f"| Situação (calculada de mandatos.json) | {sit} |"]
    if n_votos is not None: L.append(f"| Votos na base | {n_votos}" + (f" ({periodo[0]} a {periodo[1]})" if periodo and periodo[0] else "") + " |")
    if p.get("formacao"): L.append(f"| Formação | {p['formacao']} |")
    if p.get("unidade"): L.append(f"| Unidade | {p['unidade']} |")
    L.append("")
    if not perfil:
        L += ["> Sem perfil canônico; ver `pesquisador-dirigentes` (skill `perfis-dirigentes`).", ""]
        if similar: L += [f"> Há perfil com nome parecido («{similar}»), mas não foi associado (cargo diferente ou correspondência não única); conferir com o `pesquisador-dirigentes`.", ""]
    elif regra_perfil and not regra_perfil.startswith("nome_chave igual"):
        L += [f"> Perfil associado ao nome dos votos por correspondência de nomes (`{p.get('nome_chave')}`): {regra_perfil}.", ""]
    if p.get("minibio"): L += ["## Minibio", "", p["minibio"], ""]
    L += ["## Mandato (mandatos.json)", ""]
    if not mandatos: L += ["Sem registro único em `data/<ag>/mandatos.json` para este nome (ver `mandato.md`).", ""]
    rot = (("cargo", "Cargo"), ("situacao", "Situação"), ("senado", "Senado"), ("nomeacao_dou", "Nomeação (DOU)"), ("posse", "Posse"), ("inicio", "Início"), ("inicio_tipo", "Início (nota)"),
           ("fim", "Fim"), ("fim_tipo", "Fim (nota)"), ("fim_nota", "Fim (nota)"), ("fim_legal", "Fim legal"), ("confianca", "Confiança"), ("confirmado", "Confirmado"), ("dou_conferido", "DOU conferido"))
    for i, mm in enumerate(mandatos, 1):
        if len(mandatos) > 1: L += [f"**Período {i}**", ""]
        for k, rotulo in rot:
            if mm.get(k) not in (None, ""): L.append(f"- {rotulo}: {mm[k]}")
        if mm.get("ato_dou") or mm.get("ato_dou_url"):
            L.append("- Ato no DOU: " + (f"[{mm.get('ato_dou') or mm['ato_dou_url']}]({mm['ato_dou_url']})" if mm.get("ato_dou_url") else mm["ato_dou"]))
        for k in ("fonte_url", "fonte_url_govbr", "fonte_iris"):
            if mm.get(k): L.append(f"- {'Fonte' if k != 'fonte_iris' else 'Fonte IRIS'}: {_fonte_md(mm[k]) if str(mm[k]).startswith('http') else mm[k]}")
        for k in ("obs", "obs_pesquisa", "observacoes", "nota_cargo", "verificar"):
            if mm.get(k): L.append(f"- Nota ({k}): {mm[k]}")
        L.append("")
    if p.get("mandato_inicio") or p.get("fim"):
        L += [f"No perfil: mandato de {p.get('mandato_inicio') or '?'} a {p.get('fim') or '?'}" + (f" ({p['mandato_nota']})" if p.get("mandato_nota") else ""), ""]
    L += ["Registro completo: [mandato.md](mandato.md). Data confirmada só com fonte; estimativa vem marcada como tal na própria fonte.", ""]
    fontes = _lista(p.get("fontes"))
    if fontes or p.get("verificado_em"):
        L += ["## Fontes do perfil", ""] + [f"- {_fonte_md(u)}" for u in fontes]
        if p.get("verificado_em"): L.append(f"- Verificado em {p['verificado_em']} · confiança {p.get('confianca') or 'não informada'}")
        L.append("")
    if p.get("foto") and foto:
        cred = [x for x in (p.get("foto_fonte"), p.get("foto_licenca")) if x]
        if cred: L += ["Foto: " + " · ".join(cred), ""]
    L += ["## Nesta pasta", "", "- [perfil.md](perfil.md): votos, relatorias, acompanha/diverge/vista, argumentos recorrentes e evidências",
          "- [votos.csv](votos.csv): todos os votos com link do vídeo no minuto", "- [falas.md](falas.md): falas em audiências, participativas e workshops",
          "- [mandato.md](mandato.md): registro de mandato", ""]
    if pasta:
        L += ["## Na pasta da agência", "", f"- [agencias/{ag}/diretores/{pasta}/](../../../agencias/{ag}/diretores/{pasta}/): cópia por agência, com `perfil_<tema>.md` (perfil por tema)",
              f"- [agencias/{ag}/](../../../agencias/{ag}/): reuniões, temas e exportações", ""]
    L += ["Aviso: a legenda do YouTube é automática (nomes, números e valores podem estar errados); o minuto de quem só acompanha o relator é aproximado.", ""]
    return "\n".join(L)
