"""Pasta por pessoa na raiz: diretores/<agência>/<nome>/ (ficha.md, foto oficial, perfil.md, votos.csv, falas.md, mandato.md) + índices README.
Uso: python3 pipeline/diretores_pasta.py <antt|anm|antaq|aneel|anp|todas> [--corrigir-agencias]
DIRETORES_HOJE=AAAA-MM-DD fixa a data da «situação calculada» (padrão: hoje); com a mesma data a regeração é reprodutível.
Lê o banco (antt: data/regulacao.db; demais: data/<ag>/regulacao.db), data/<ag>/mandatos.json e data/<ag>/dirigentes (antt: data/dirigentes), tudo SÓ para leitura.
Nunca apaga nada (ex-diretor permanece): só sobrescreve os arquivos que ele mesmo gera; só copia foto que o perfil já traz E que tem foto_fonte registrada (não baixa nada).
Chave da pessoa = nome_chave do perfil == votos.diretor (exato); quem vota sem perfil ganha ficha mínima. Superintendentes não têm pasta aqui.
--corrigir-agencias: reescreve SÓ agencias/<ag>/diretores/<nome>/mandato.md, falas_audiencias.md e votos.csv (casamento exato, sem «primeiro nome»; votos.csv com o link
de ata no lugar do link inexistente do YouTube, mesma função L.votos_csv do organizar.py) e cria agencias/<ag>/diretores/README.md.
Depois de rodar organizar.py (que recria agencias/<ag>/diretores/), rode este script de novo. Funções em pipeline/diretores_lib.py."""
import atexit, csv, datetime, glob, io, itertools, json, os, shutil, sqlite3, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import diretores_lib as L

REPO = os.environ.get("REPO_ROOT") or ""
REPO = os.path.realpath(REPO) if REPO and os.path.isabs(REPO) and os.path.isdir(os.path.join(REPO, "pipeline")) else os.path.dirname(HERE)
AGS = ("antt", "anm", "antaq", "aneel", "anp")
def _hoje():
    """Data da «situação calculada»: hoje, ou DIRETORES_HOJE=AAAA-MM-DD (regerar de forma reprodutível)."""
    v = os.environ.get("DIRETORES_HOJE")
    if not v: return datetime.date.today()
    try: return datetime.date.fromisoformat(v)
    except ValueError: sys.exit(f"DIRETORES_HOJE inválida: {v!r} (use AAAA-MM-DD)")


HOJE = _hoje()
_raizes, _tmp, _escritos = {}, [], []


def caminhos(ag):
    D = "data" if ag == "antt" else f"data/{ag}"
    return {"db": f"{REPO}/{D}/regulacao.db", "mand": f"{REPO}/{D}/mandatos.json", "perf": f"{REPO}/{D}/dirigentes" if ag != "antt" else f"{REPO}/data/dirigentes",
            "analise": f"{REPO}/{D}/analise"}  # analise: onde está meta.url das atas «ata_*» (sem vídeo no YouTube)


def raiz(ag):
    """Raiz virtual (como pipeline/ag.sh) para o consulta.py, criada FORA do repositório; nunca escreve em data/<ag>/.raiz."""
    if ag == "antt": return REPO
    if ag not in _raizes:
        w = tempfile.mkdtemp(prefix=f"raiz_{ag}_"); _tmp.append(w)
        for n, t in (("data", f"{REPO}/data/{ag}"), ("pipeline", f"{REPO}/pipeline"), ("agencias", f"{REPO}/agencias"), ("docs", f"{REPO}/docs"), (".claude", f"{REPO}/.claude")):
            os.symlink(t, f"{w}/{n}")
        _raizes[ag] = w
    return _raizes[ag]


atexit.register(lambda: [shutil.rmtree(w, ignore_errors=True) for w in _tmp])


def cons(ag, *a):
    r = subprocess.run([sys.executable, "-I", f"{REPO}/pipeline/consulta.py", *a], capture_output=True, text=True, cwd=raiz(ag), env={**os.environ, "AGENCIA": ag, "REPO_ROOT": REPO})
    if r.returncode and not r.stdout: print(f"  aviso: consulta.py {' '.join(a)} falhou: {r.stderr.strip().splitlines()[-1:]}", file=sys.stderr)
    return r.stdout


def gravar(caminho, texto):
    """Escreve só se mudou; devolve True se gravou (e conta em _escritos: a 2ª rodada seguida deve reescrever 0 arquivos)."""
    if os.path.exists(caminho) and open(caminho, encoding="utf-8", newline="").read() == texto: return False
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="") as f: f.write(texto)
    _escritos.append(caminho)
    return True


def dim_imagem(caminho):
    """(largura, altura) de JPEG/PNG sem dependências; None se não conseguir ler."""
    try:
        b = open(caminho, "rb").read()
    except OSError: return None
    if b[:8] == b"\x89PNG\r\n\x1a\n": return int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")
    if b[:2] == b"\xff\xd8":
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF: i += 1; continue
            mk = b[i + 1]
            if mk in (0xD8, 0x01) or 0xD0 <= mk <= 0xD7: i += 2; continue
            if mk == 0xFF: i += 1; continue
            if 0xC0 <= mk <= 0xCF and mk not in (0xC4, 0xC8, 0xCC): return int.from_bytes(b[i + 7:i + 9], "big"), int.from_bytes(b[i + 5:i + 7], "big")
            i += 2 + int.from_bytes(b[i + 2:i + 4], "big")
    return None


def foto_da_pasta(perfil, pasta, st, nome):
    """Só copia o retrato do perfil se houver foto_fonte registrada. Foto que já existe na pasta fica (nunca apagamos), com aviso se a fonte não está
    registrada; foto com menos de 600 px também avisa. → (arquivo relativo à pasta ou None, avisos para a ficha)."""
    p = perfil or {}; avisos = []
    src = f"{REPO}/{p['foto']}" if p.get("foto") and os.path.exists(f"{REPO}/{p['foto']}") else None
    existente = sorted(glob.glob(f"{pasta}/foto.*")); arq = None
    if src and p.get("foto_fonte"):
        arq = "foto" + os.path.splitext(p["foto"])[1].lower(); os.makedirs(pasta, exist_ok=True)
        if not os.path.exists(f"{pasta}/{arq}") or open(src, "rb").read() != open(f"{pasta}/{arq}", "rb").read(): shutil.copyfile(src, f"{pasta}/{arq}"); _escritos.append(f"{pasta}/{arq}")
        st["fotos"] += 1
    elif existente: arq = os.path.basename(existente[0])
    elif src: avisos.append("foto: fonte não registrada (retrato do perfil não copiado)"); st["foto_sem_fonte"].append(nome)
    elif p.get("foto"): st["foto_ausente"].append(nome)
    if arq:
        if not p.get("foto_fonte"): avisos.append("foto: fonte não registrada"); st["foto_sem_fonte"].append(nome)
        d = dim_imagem(f"{pasta}/{arq}")
        if d and min(d) < 600: avisos.append(f"foto abaixo de 600 px ({d[0]}×{d[1]})"); st["foto_pequena"].append(nome)
    return arq, avisos


def base_info(conn):
    """(primeira data de reunião com voto, última data, nº de votos) da base lida."""
    a, b = conn.execute("select min(r.data), max(r.data) from votos v join itens i on i.id=v.item_id join reunioes r on r.id=i.reuniao_id").fetchone()
    return a, b, conn.execute("select count(*) from votos").fetchone()[0]


def base_agencia(ag):
    if not os.path.exists(caminhos(ag)["db"]): return None, None, 0
    c = sqlite3.connect(f"file:{caminhos(ag)['db']}?mode=ro", uri=True)
    try: return base_info(c)
    finally: c.close()


def votos_csv(conn, nome, ag):
    """Mesmo conteúdo que organizar.py gera em agencias/<ag>/diretores/<nome>/votos.csv (função única: L.votos_csv). Ata sem vídeo → link da ata."""
    return L.votos_csv(conn, nome, caminhos(ag)["analise"])


def corte(t, n=70):
    t = str(t or "")
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"


def carregar(ag):
    p = caminhos(ag)
    conn = sqlite3.connect(f"file:{p['db']}?mode=ro", uri=True)
    votantes = conn.execute("select v.diretor, count(*), min(r.data), max(r.data), sum(v.eh_relator) from votos v join itens i on i.id=v.item_id join reunioes r on r.id=i.reuniao_id group by 1 order by 2 desc").fetchall()
    mand = json.load(open(p["mand"], encoding="utf-8")) if os.path.exists(p["mand"]) else []
    perfis = [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(f"{p['perf']}/*.json"))]
    return conn, votantes, mand, perfis


def gerar(ag, st):
    conn, votantes, mand, perfis = carregar(ag)
    nomes = [v[0] for v in votantes]; info = {v[0]: v for v in votantes}
    assoc, sobras, similares = L.associar_perfis(nomes, perfis)
    pessoas = [(n, *assoc.get(n, (None, None))) for n in nomes]
    sem_voto = [p for p in sobras if p.get("tipo") == "diretor"]
    pessoas += [(p.get("nome_chave") or p.get("diretor"), p, "perfil de diretor sem votos na base") for p in sem_voto]
    st["superintendentes_ignorados"] = len(sobras) - len(sem_voto)
    slugs = [L.slug(n) for n, _, _ in pessoas]
    assert len(set(slugs)) == len(slugs), f"{ag}: slug repetido {[s for s in slugs if slugs.count(s) > 1]}"
    primeira, ultima, nvotos = base_info(conn); st["base"] = (primeira, ultima, nvotos)
    hip = {n: [h for o in nomes if o != n for h in [L.hipotese_nomes(conn, n, o)] if h] for n in nomes}
    st["hipoteses"] = [n for n, h in hip.items() if h]; st["motivo_omitido"] = L.motivos_omitidos(mand)
    base = f"{REPO}/diretores/{ag}"; linhas = []; geradas = set(); tem_agencia = os.path.isdir(f"{REPO}/agencias/{ag}")
    for (nome, perfil, regra), sl in zip(pessoas, slugs):
        pasta = f"{base}/{sl}"; geradas.add(sl); v = info.get(nome)
        achados, _, regra_m = L.casar_mandatos(nome, mand)
        if "campos completados" in regra_m: st["duplicatas"].append(f"{nome}: {regra_m}")
        foto, foto_notas = foto_da_pasta(perfil, pasta, st, nome)
        if v:
            perfil_md, csv_txt = cons(ag, "perfil", nome), votos_csv(conn, nome, ag)
            origem = f"{REPO}/agencias/{ag}/diretores/{sl}"
            if os.path.exists(f"{origem}/perfil.md"):
                st["perfil_igual" if open(f"{origem}/perfil.md", encoding="utf-8").read() == perfil_md else "perfil_difere"].append(nome)
            if os.path.exists(f"{origem}/votos.csv"):
                st["votos_igual" if open(f"{origem}/votos.csv", encoding="utf-8", newline="").read() == csv_txt else "votos_difere"].append(nome)
        else: perfil_md, csv_txt = f"# Perfil analítico — {nome}\n\nSem votos desta pessoa na base (perfil de diretor sem votos analisados).\n", None
        gravar(f"{pasta}/perfil.md", perfil_md)
        if csv_txt is not None: gravar(f"{pasta}/votos.csv", csv_txt)
        falas = L.falas_do_diretor(conn, nome, analise_dir=caminhos(ag)["analise"])
        gravar(f"{pasta}/falas.md", f"# Falas em audiências, participativas e workshops — {nome}\n\n" + (falas + "\nMostra até 40 falas; a análise cobre janelas do resumo do evento, não a sessão inteira, e a maioria das audiências não tem fala de diretor. Legenda automática.\n" if falas else L.FALAS_VAZIAS))
        gravar(f"{pasta}/mandato.md", L.mandato_md(nome, mand))
        tem_ag = os.path.isdir(f"{REPO}/agencias/{ag}/diretores/{sl}"); ult = v[3] if v else None; prim = v[2] if v else None
        votos = {"n": v[1], "rel": v[4] or 0, "primeiro": v[2], "ultimo": v[3]} if v else None
        gravar(f"{pasta}/ficha.md", L.ficha_md(perfil, achados, ag=ag, nome=nome, pasta=sl if tem_ag else "", n_votos=v[1] if v else 0, periodo=(v[2], v[3]) if v else None, regra_perfil=regra,
                                              similar=similares.get(nome), foto=foto, hoje=HOJE, foto_notas=foto_notas, tem_agencia=tem_agencia, hipoteses=hip.get(nome), n_relator=v[4] if v else None))
        sit = L.situacao(achados, perfil, HOJE, ult, votos)
        if achados and L.cargo_diverge(perfil, achados[-1]): st["cargo_diverge"].append(nome)
        cargo = L.texto_publico((perfil or {}).get("cargo")) or L.texto_publico(achados[-1].get("cargo") if achados else "") or "—"
        cargo_m = L.cargo_mandatos_se_grupo_difere(perfil, achados)  # † no índice: a ordem do grupo vem de mandatos.json e o cargo mostrado vem do perfil
        completo = (perfil or {}).get("nome_completo") or (achados[-1].get("nome_completo") if achados else None) or "—"
        if L.inicio_ordem(achados, perfil, prim, primeira)[2]: st["inicio_incerto"].append(nome)
        if L.nomeacao_ignorada(achados, perfil): st["nomeacao_ignorada"].append(nome)
        linhas.append((L.chave_ordem(nome, achados, perfil, HOJE, ult, prim, votos, primeira), nome, completo, cargo, cargo_m, sit[1], v[1] if v else 0, sl, perfil is not None))
        if cargo_m: st["cargo_grupo_difere"].append(f"{nome}: perfil «{cargo}» × mandatos.json «{cargo_m}»")
        st["pastas"] += 1; st["sem_perfil"] += perfil is None; st["assoc_aprox"] += bool(regra and not regra.startswith(("nome_chave igual", "perfil de diretor")))
        if perfil is None: st["sem_perfil_nomes"].append(nome)
        elif regra and regra.startswith("nomes contidos"): st["assoc_nomes"].append(f"{nome} ↔ {perfil.get('nome_chave')}")
        if not achados: st["sem_mandato"].append(nome)
    linhas.sort()
    copia = f"[agencias/{ag}/diretores/](../../agencias/{ag}/diretores/)" if os.path.isdir(f"{REPO}/agencias/{ag}/diretores") else f"`agencias/{ag}/diretores/` (ainda não gerada; rode `organizar.py {ag}`)"
    fim_de = lambda n, ch: (lambda f: f if f < "9999" else "sem fim registrado")(ch[-2])
    t = [f"# {ag.upper()} — diretores (uma pasta por pessoa)", "",
         f"Base de {primeira} a {ultima} ({nvotos} votos). {len(linhas)} pessoas: quem tem votos na base (`votos.diretor`) e diretores com perfil canônico. Ordem: em exercício, depois ex-dirigentes, depois sem mandato registrado; em cada bloco, Diretor-Geral primeiro (só pelo cargo, não pelo histórico entre parênteses), titulares por início de mandato e substitutos por último (skill ordem-diretoria). Início do mandato = primeira data disponível entre `inicio`, `posse`, `nomeacao_dou` e `nomeacao` de `mandatos.json` (a `nomeacao_dou` não vale quando `mandatos.json` diz Diretor-Geral e o perfil só Diretor, marcado †: ela é a nomeação do cargo anterior); sem data própria, vale o menor `inicio` dos períodos do mesmo cargo e, por fim, a data do primeiro voto na base; sem nenhuma, vai ao fim do grupo. **Empate de início: quem saiu antes (fim legal; senão fim) vem antes e só depois o nome.** Situação calculada em {HOJE.isoformat()} a partir de `mandatos.json`.", "",
         "| Nome (base) | Nome completo | Cargo | Situação | Votos | Pasta |", "|---|---|---|---|---|---|"]
    for _, nome, completo, cargo, cargo_m, sit, nv, sl, tem in linhas:
        c = corte(cargo) + (f" † Cargo (mandatos.json): {corte(cargo_m, 40)}" if cargo_m else "")
        t.append(f"| {nome} | {corte(completo, 60)} | {c} | {sit} | {nv} | [{sl}/]({sl}/ficha.md){'' if tem else ' (ficha mínima)'} |")
    inc = [f"{x[1]} (fim {fim_de(x[1], x[0])})" for x in linhas if x[1] in st["inicio_incerto"]]
    ign = [x[1] for x in linhas if x[1] in st["nomeacao_ignorada"]]
    if inc: t += ["", f"Empate na primeira data da base ({primeira}) significa «início anterior ou desconhecido»: o primeiro voto na base só limita o início por cima, não é a data de posse. Pessoas nesse caso (ordem final): {', '.join(inc)}. Entre elas, e em qualquer outro empate de início, quem saiu antes vem antes e só depois o nome."]
    if ign: t += ["", f"A `nomeacao_dou` de {', '.join(ign)} foi ignorada como início: `mandatos.json` diz Diretor-Geral e o perfil registra só Diretor (†), então a data é a nomeação do cargo anterior, e não o início da Direção-Geral; a ordem usa o menor `inicio` dos períodos do cargo e, sem ele, o primeiro voto na base (limite superior)."]
    if any(x[5].endswith("\\*") for x in linhas): t += ["", "\\* sem ato conferido no DOU (`mandatos.json` não traz `dou_conferido` nem `ato_dou_url` para o mandato). Com ato conferido e posse/fim ainda por confirmar, a situação diz «ato conferido no DOU em <data>; confirmação de posse/fim pendente»."]
    if any(x[4] for x in linhas): t += ["", "† A ordem do grupo (Diretor-Geral, titulares, substitutos) vem do cargo de `mandatos.json`, que difere do cargo do perfil mostrado na coluna Cargo."]
    t += ["", "Votos de uma pessoa antes do início do mandato registrado (por exemplo, Sandoval Feitosa como Diretor antes de assumir a Direção-Geral da ANEEL) não são erro: a ficha mostra os períodos de `mandatos.json` e o primeiro voto na base.", "",
          f"Cada pasta: `ficha.md`, `foto.*` (retrato oficial já guardado no perfil; quando a fonte não está registrada a ficha avisa), `perfil.md`, `votos.csv`, `falas.md`, `mandato.md`. Perfil por tema (`perfil_<tema>.md`): {copia}; a cópia em `agencias/` pode estar defasada até o próximo `organizar.py`. Volta ao [índice geral](../README.md).", ""]
    gravar(f"{base}/README.md", "\n".join(t))
    antigas = sorted(d for d in os.listdir(base) if os.path.isdir(f"{base}/{d}") and d not in geradas) if os.path.isdir(base) else []
    st["mantidas"] = antigas
    return [(sl, nome) for (_, nome, _, _, _, _, _, sl, _) in linhas], conn, votantes, mand


def corrigir_agencia(ag, conn, votantes, mand, st):
    R = f"{REPO}/agencias/{ag}/diretores"
    if not os.path.isdir(R): st["agencias"] = "pasta agencias/%s/diretores não existe (organizar.py nunca rodou): nada a corrigir" % ag; return
    n = 0; ndiff = 0
    for nome, *_ in votantes:
        p = f"{R}/{L.slug(nome)}"
        if not os.path.isdir(p): continue
        n += 1
        ndiff += gravar(f"{p}/mandato.md", L.mandato_md(nome, mand)) + gravar(f"{p}/falas_audiencias.md", L.falas_do_diretor(conn, nome, analise_dir=caminhos(ag)["analise"]) or L.FALAS_VAZIAS)
        ndiff += gravar(f"{p}/votos.csv", votos_csv(conn, nome, ag))
    st["agencias"] = f"{n} pastas conferidas, {ndiff} arquivos reescritos"


def readme_agencia(ag, lista):
    R = f"{REPO}/agencias/{ag}/diretores"
    t = [f"# {ag.upper()} — diretores (cópia por agência)", "",
         f"Aqui ficam os arquivos que o `organizar.py` gera por pessoa (`perfil.md`, `perfil_<tema>.md`, `votos.csv`, `mandato.md`, `falas_audiencias.md`). A pasta por pessoa, com **ficha** (nome completo, cargo, minibio, formação, mandato com ato do DOU, fontes), foto oficial, perfil, votos, falas e mandato, está em [`diretores/{ag}/`](../../../diretores/{ag}/README.md) na raiz do repositório.", "",
         "| Pessoa | Aqui | Ficha (raiz) |", "|---|---|---|"]
    for sl, nome in lista:
        aqui = f"[{sl}/]({sl}/)" if os.path.isdir(f"{R}/{sl}") else "(ainda não gerada: rode `organizar.py`)"
        t.append(f"| {nome} | {aqui} | [diretores/{ag}/{sl}/](../../../diretores/{ag}/{sl}/ficha.md) |")
    t += ["", "Esta cópia pode estar defasada até o próximo `organizar.py`. Depois de `organizar.py {ag}` (que recria esta pasta), rode `python3 pipeline/diretores_pasta.py {ag} --corrigir-agencias` para refazer este índice e os arquivos de mandato, falas e votos (link de ata no lugar do link inexistente do YouTube).".replace("{ag}", ag), ""]
    gravar(f"{R}/README.md", "\n".join(t))


def readme_geral():
    base = f"{REPO}/diretores"; linhas = []
    for ag in AGS:
        d = f"{base}/{ag}"
        if not os.path.isdir(d): continue
        pri, ult, nv = base_agencia(ag)
        copia = f"[agencias/{ag}/diretores/](../agencias/{ag}/diretores/)" if os.path.isdir(f"{REPO}/agencias/{ag}/diretores") else "ainda não gerada"
        pasta_ag = f"[agencias/{ag}/](../agencias/{ag}/)" if os.path.isdir(f"{REPO}/agencias/{ag}") else "ainda não gerada"
        linhas.append(f"| {ag.upper()} | {len(glob.glob(f'{d}/*/ficha.md'))} | base de {pri} a {ult} ({nv} votos) | [diretores/{ag}/](./{ag}/README.md) | {copia} | {pasta_ag} |")
    t = ["# Diretores: uma pasta por pessoa", "",
         "Busca por **pessoa**: `diretores/<agência>/<nome>/`. Busca por **agência** (reuniões, temas, exportações): `agencias/<agência>/`. Esta árvore é gerada do banco e de `mandatos.json` na data da última rodada; a cópia em `agencias/` pode estar defasada até o próximo `organizar.py`. Onde existe, `agencias/<ag>/diretores/` guarda o perfil por tema e aponta para cá.", "",
         "| Agência | Pastas | Base | Índice dos diretores | Cópia (perfil por tema) | Pasta da agência |", "|---|---|---|---|---|---|", *linhas, "",
         "## O que tem em cada pasta", "",
         "- `ficha.md`: nome completo, cargo, status, situação do mandato (calculada na data indicada na ficha; asterisco = sem ato conferido no DOU; «fim legal» só quando o fim consta de ato do DOU (`fim_dou`) ou o registro está `confirmado: sim`, sem confiança baixa e sem renúncia; prazo legal sem ato (`fim_legal_tipo: legal`) vem como «prazo legal (a confirmar em ato)»; «fim (estimado)» para tipo estimado/inferido; «fim (a confirmar)» para confiança baixa, `confirmado: nao`, renúncia ou sem confirmação; `dou_conferido`/`ato_dou_url` são da nomeação e não confirmam o fim), minibio, formação, mandato com datas e ato do DOU (com link quando há; sem ato, «a confirmar»), fontes e links para a pasta da agência.",
         "- `foto.*`: retrato oficial já guardado no perfil (`data/<ag>/dirigentes/`); quando a fonte (`foto_fonte`) não está registrada a ficha avisa, e também avisa foto abaixo de 600 px. Sem retrato oficial, sem foto.",
         "- `perfil.md`: votos, relatorias, acompanha/diverge/vista, argumentos recorrentes e evidências com link no minuto (`consulta.py perfil`).",
         "- `votos.csv`: todos os votos com justificativa e link do vídeo no minuto. Ata oficial sem vídeo (`ata_*`, ANM): a coluna link traz o PDF da ata (sem minuto) ou fica vazia; nunca um link do YouTube que não existe.",
         "- `falas.md`: falas e menções em audiências, participativas e workshops.",
         "- `mandato.md`: registro de `mandatos.json` associado ao nome completo (não ao primeiro nome); ambíguo ou ausente vem escrito.", "",
         "## Regras", "",
         "- Chave: `nome_chave` do perfil igual a `votos.diretor`. Quem vota e não tem perfil ganha ficha mínima (lacuna de dados, não ausência de mandato); correspondência aproximada de perfil (nomes contidos, candidato único) vem marcada na ficha. Nomes parecidos não são fundidos: só entra «hipótese a confirmar» quando há evidência objetiva nos votos.",
         "- Ex-diretores e substitutos permanecem, marcados como na fonte. Superintendentes não têm pasta aqui (perfis em `data/<ag>/dirigentes/`); quem o perfil diz que não é diretor mas vota na base (ex.: secretário que vota como substituto) tem pasta, com «não é diretor: cargo …; votos registrados como … entre <datas>».",
         "- Ordem do índice: em exercício, ex-dirigentes, sem mandato registrado; em cada bloco, Diretor-Geral/Presidente primeiro (só pelo cargo), titulares por início de mandato, substitutos por último. Início = primeira data disponível entre `inicio`, `posse`, `nomeacao_dou` e `nomeacao` de `mandatos.json`; a `nomeacao_dou` não vale quando `mandatos.json` diz Diretor-Geral e o perfil só Diretor (é a nomeação do cargo anterior); sem data própria, o menor `inicio` dos períodos do mesmo cargo e, por fim, a data do primeiro voto na base. Empate na primeira data da base significa «início anterior ou desconhecido» (o primeiro voto só limita o início por cima). Empate de início: quem saiu antes (fim legal; senão fim) vem antes e só depois o nome. † no índice: a ordem do grupo vem do cargo de `mandatos.json`, que difere do cargo do perfil mostrado.",
         "- Votos de uma pessoa antes do início do mandato registrado (por exemplo, Sandoval Feitosa como Diretor antes de assumir a Direção-Geral da ANEEL) não são erro: a ficha mostra os períodos de `mandatos.json` e o primeiro voto na base.",
         "- «Base de <primeira data com voto> a <última data>» nos índices é o intervalo de reuniões com votos no banco da agência.",
         "- A legenda do YouTube é automática: nomes, números e valores podem estar errados; o minuto de quem só acompanha o relator é aproximado.",
         "- `votos.csv` é o gabarito da conferência cega: o conferente nunca abre `diretores/**`.",
         "- Repositório público: só dado público, retratos oficiais e minibios de fonte pública. Motivo de saída ou afastamento de pessoa só aparece com URL pública no próprio texto; sem URL, fica apenas o fato oficial (data e ato). Nada de fonte interna ou de terceiros recebida do usuário.", "",
         "## Regerar", "",
         "`python3 pipeline/05_indexar.py && python3 pipeline/diretores_pasta.py todas` (ou uma agência: `antt`, `anm`, `antaq`, `aneel`, `anp`). Para agências fora da ANTT o script monta a raiz virtual por conta própria e lê `data/<ag>/regulacao.db`. Com `--corrigir-agencias` também reescreve `mandato.md`, `falas_audiencias.md` e `votos.csv` em `agencias/<ag>/diretores/<nome>/`. A segunda rodada seguida deve reescrever 0 arquivos. A «situação calculada» usa a data de hoje; para regerar de forma reprodutível fixe `DIRETORES_HOJE=AAAA-MM-DD`.", ""]
    gravar(f"{base}/README.md", "\n".join(t))


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a or (a[0] != "todas" and a[0] not in AGS): sys.exit(__doc__)
    alvo = AGS if a[0] == "todas" else (a[0],)
    for ag in alvo:
        st = {"pastas": 0, "sem_perfil": 0, "assoc_aprox": 0, "fotos": 0, "foto_ausente": [], "foto_sem_fonte": [], "foto_pequena": [], "perfil_igual": [], "perfil_difere": [], "votos_igual": [], "votos_difere": [],
              "sem_perfil_nomes": [], "assoc_nomes": [], "sem_mandato": [], "mantidas": [], "duplicatas": [], "cargo_diverge": [], "cargo_grupo_difere": [], "inicio_incerto": [], "nomeacao_ignorada": []}
        antes = len(_escritos)
        lista, conn, votantes, mand = gerar(ag, st)
        if "--corrigir-agencias" in sys.argv: corrigir_agencia(ag, conn, votantes, mand, st)
        if os.path.isdir(f"{REPO}/agencias/{ag}/diretores"): readme_agencia(ag, lista)
        conn.close()
        print(f"{ag}: {st['pastas']} pastas ({st['sem_perfil']} sem perfil canônico, {st['fotos']} com foto) · superintendentes fora: {st['superintendentes_ignorados']} · base de {st['base'][0]} a {st['base'][1]} ({st['base'][2]} votos)")
        print(f"   perfil.md igual/difere da cópia em agencias: {len(st['perfil_igual'])}/{len(st['perfil_difere'])} · votos.csv: {len(st['votos_igual'])}/{len(st['votos_difere'])}")
        for k in ("assoc_nomes", "sem_mandato", "foto_ausente", "foto_sem_fonte", "foto_pequena", "mantidas", "duplicatas", "cargo_diverge", "cargo_grupo_difere", "hipoteses", "motivo_omitido"):
            if st.get(k): print(f"   {k}: {st[k]}")
        if "agencias" in st: print(f"   agencias: {st['agencias']}")
        print(f"   arquivos reescritos nesta rodada ({ag}): {len(_escritos) - antes}")
    antes = len(_escritos); readme_geral()
    print(f"total de arquivos reescritos: {len(_escritos)} (índice geral: {len(_escritos) - antes})")


if __name__ == "__main__": main()
