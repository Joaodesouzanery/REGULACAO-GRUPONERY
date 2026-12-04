"""Pasta por pessoa na raiz: diretores/<agência>/<nome>/ (ficha.md, foto oficial, perfil.md, votos.csv, falas.md, mandato.md) + índices README.
Uso: python3 pipeline/diretores_pasta.py <antt|anm|antaq|aneel|anp|todas> [--corrigir-agencias]
Lê o banco (antt: data/regulacao.db; demais: data/<ag>/regulacao.db), data/<ag>/mandatos.json e data/<ag>/dirigentes (antt: data/dirigentes), tudo SÓ para leitura.
Nunca apaga nada (ex-diretor permanece): só sobrescreve os arquivos que ele mesmo gera; só copia foto que o perfil já traz (não baixa nada).
Chave da pessoa = nome_chave do perfil == votos.diretor (exato); quem vota sem perfil ganha ficha mínima. Superintendentes não têm pasta aqui.
--corrigir-agencias: reescreve SÓ agencias/<ag>/diretores/<nome>/mandato.md e falas_audiencias.md (casamento exato, sem «primeiro nome») e cria agencias/<ag>/diretores/README.md.
Depois de rodar organizar.py (que recria agencias/<ag>/diretores/), rode este script de novo. Funções em pipeline/diretores_lib.py."""
import atexit, csv, datetime, glob, io, json, os, shutil, sqlite3, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import diretores_lib as L

REPO = os.environ.get("REPO_ROOT") or ""
REPO = os.path.realpath(REPO) if REPO and os.path.isabs(REPO) and os.path.isdir(os.path.join(REPO, "pipeline")) else os.path.dirname(HERE)
AGS = ("antt", "anm", "antaq", "aneel", "anp")
HOJE = datetime.date.today()
_raizes, _tmp = {}, []


def caminhos(ag):
    D = "data" if ag == "antt" else f"data/{ag}"
    return {"db": f"{REPO}/{D}/regulacao.db", "mand": f"{REPO}/{D}/mandatos.json", "perf": f"{REPO}/{D}/dirigentes" if ag != "antt" else f"{REPO}/data/dirigentes"}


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
    """Escreve só se mudou; devolve True se gravou."""
    if os.path.exists(caminho) and open(caminho, encoding="utf-8", newline="").read() == texto: return False
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="") as f: f.write(texto)
    return True


def votos_csv(conn, nome):
    """Mesmo conteúdo que organizar.py gera em agencias/<ag>/diretores/<nome>/votos.csv."""
    buf = io.StringIO(); w = csv.writer(buf); w.writerow(["data", "reuniao", "item", "relator", "assunto", "voto", "categoria", "ts", "justificativa", "confianca", "link"])
    for r in conn.execute("select r.data, r.numero, i.item, i.relator, i.assunto, v.voto, v.categoria, v.ts, v.justificativa, v.confianca, r.video_id from votos v join itens i on i.id=v.item_id join reunioes r on r.id=i.reuniao_id where v.diretor=? order by r.data", (nome,)):
        h = [int(x) for x in (r[7] or "0:0:0").split(":")][-3:]; s = sum(a * b for a, b in zip(reversed(h), (1, 60, 3600)))
        w.writerow([*list(r)[:10], f"https://www.youtube.com/watch?v={r[10]}&t={s}s"])
    return buf.getvalue()


def corte(t, n=70):
    t = str(t or "")
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"


def carregar(ag):
    p = caminhos(ag)
    conn = sqlite3.connect(f"file:{p['db']}?mode=ro", uri=True)
    votantes = conn.execute("select v.diretor, count(*), min(r.data), max(r.data) from votos v join itens i on i.id=v.item_id join reunioes r on r.id=i.reuniao_id group by 1 order by 2 desc").fetchall()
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
    base = f"{REPO}/diretores/{ag}"; linhas = []; geradas = set()
    for (nome, perfil, regra), sl in zip(pessoas, slugs):
        pasta = f"{base}/{sl}"; geradas.add(sl); v = info.get(nome)
        achados, _, _ = L.casar_mandatos(nome, mand)
        foto = None
        if perfil and perfil.get("foto") and os.path.exists(f"{REPO}/{perfil['foto']}"):
            foto = "foto" + os.path.splitext(perfil["foto"])[1].lower(); src = f"{REPO}/{perfil['foto']}"; os.makedirs(pasta, exist_ok=True)
            if not os.path.exists(f"{pasta}/{foto}") or open(src, "rb").read() != open(f"{pasta}/{foto}", "rb").read(): shutil.copyfile(src, f"{pasta}/{foto}")
            st["fotos"] += 1
        elif perfil and perfil.get("foto"): st["foto_ausente"].append(nome)
        if v:
            perfil_md, csv_txt = cons(ag, "perfil", nome), votos_csv(conn, nome)
            origem = f"{REPO}/agencias/{ag}/diretores/{sl}"
            if os.path.exists(f"{origem}/perfil.md"):
                st["perfil_igual" if open(f"{origem}/perfil.md", encoding="utf-8").read() == perfil_md else "perfil_difere"].append(nome)
            if os.path.exists(f"{origem}/votos.csv"):
                st["votos_igual" if open(f"{origem}/votos.csv", encoding="utf-8", newline="").read() == csv_txt else "votos_difere"].append(nome)
        else: perfil_md, csv_txt = f"# Perfil analítico — {nome}\n\nSem votos desta pessoa na base (perfil de diretor sem votos analisados).\n", None
        gravar(f"{pasta}/perfil.md", perfil_md)
        if csv_txt is not None: gravar(f"{pasta}/votos.csv", csv_txt)
        falas = L.falas_do_diretor(conn, nome)
        gravar(f"{pasta}/falas.md", f"# Falas em audiências, participativas e workshops — {nome}\n\n" + (falas + "\nMostra até 40 falas; a análise cobre janelas do resumo do evento, não a sessão inteira, e a maioria das audiências não tem fala de diretor. Legenda automática.\n" if falas else "Nenhuma fala ou menção registrada na base para este nome.\n"))
        gravar(f"{pasta}/mandato.md", L.mandato_md(nome, mand))
        tem_ag = os.path.isdir(f"{REPO}/agencias/{ag}/diretores/{sl}")
        gravar(f"{pasta}/ficha.md", L.ficha_md(perfil, achados, ag=ag, nome=nome, pasta=sl if tem_ag else "", n_votos=v[1] if v else 0, periodo=(v[2], v[3]) if v else None, regra_perfil=regra, similar=similares.get(nome), foto=foto, hoje=HOJE))
        sit = L.situacao(achados, perfil, HOJE)
        cargo = (perfil or {}).get("cargo") or (achados[-1].get("cargo") if achados else "") or "—"
        completo = (perfil or {}).get("nome_completo") or (achados[-1].get("nome_completo") if achados else None) or "—"
        linhas.append((L.chave_ordem(nome, achados, perfil, HOJE), nome, completo, cargo, sit[1], v[1] if v else 0, sl, perfil is not None))
        st["pastas"] += 1; st["sem_perfil"] += perfil is None; st["assoc_aprox"] += bool(regra and not regra.startswith(("nome_chave igual", "perfil de diretor")))
        if perfil is None: st["sem_perfil_nomes"].append(nome)
        elif regra and regra.startswith("nomes contidos"): st["assoc_nomes"].append(f"{nome} ↔ {perfil.get('nome_chave')}")
        if not achados: st["sem_mandato"].append(nome)
    linhas.sort()
    t = [f"# {ag.upper()} — diretores (uma pasta por pessoa)", "",
         f"{len(linhas)} pessoas: quem tem votos na base (`votos.diretor`) e diretores com perfil canônico. Ordem: em exercício, depois ex-dirigentes, depois sem mandato registrado; em cada bloco, Diretor-Geral primeiro, titulares por início de mandato e substitutos por último (skill ordem-diretoria). Situação calculada em {HOJE.isoformat()} a partir de `mandatos.json`.", "",
         "| Nome (base) | Nome completo | Cargo | Situação | Votos | Pasta |", "|---|---|---|---|---|---|"]
    for _, nome, completo, cargo, sit, nv, sl, tem in linhas:
        t.append(f"| {nome} | {corte(completo, 60)} | {corte(cargo)} | {sit} | {nv} | [{sl}/]({sl}/ficha.md){'' if tem else ' (ficha mínima)'} |")
    t += ["", f"Cada pasta: `ficha.md`, `foto.*` (só retrato oficial já guardado no perfil), `perfil.md`, `votos.csv`, `falas.md`, `mandato.md`. Perfil por tema (`perfil_<tema>.md`): [agencias/{ag}/diretores/](../../agencias/{ag}/diretores/). Volta ao [índice geral](../README.md).", ""]
    gravar(f"{base}/README.md", "\n".join(t))
    antigas = sorted(d for d in os.listdir(base) if os.path.isdir(f"{base}/{d}") and d not in geradas) if os.path.isdir(base) else []
    st["mantidas"] = antigas
    return [(sl, nome) for (_, nome, _, _, _, _, sl, _) in linhas], conn, votantes, mand


def corrigir_agencia(ag, conn, votantes, mand, st):
    R = f"{REPO}/agencias/{ag}/diretores"
    if not os.path.isdir(R): st["agencias"] = "pasta agencias/%s/diretores não existe (organizar.py nunca rodou): nada a corrigir" % ag; return
    n = 0; ndiff = 0
    for nome, *_ in votantes:
        p = f"{R}/{L.slug(nome)}"
        if not os.path.isdir(p): continue
        n += 1
        ndiff += gravar(f"{p}/mandato.md", L.mandato_md(nome, mand)) + gravar(f"{p}/falas_audiencias.md", L.falas_do_diretor(conn, nome))
    st["agencias"] = f"{n} pastas conferidas, {ndiff} arquivos reescritos"


def readme_agencia(ag, lista):
    R = f"{REPO}/agencias/{ag}/diretores"
    t = [f"# {ag.upper()} — diretores (cópia por agência)", "",
         f"Aqui ficam os arquivos que o `organizar.py` gera por pessoa (`perfil.md`, `perfil_<tema>.md`, `votos.csv`, `mandato.md`, `falas_audiencias.md`). A pasta por pessoa, com **ficha** (nome completo, cargo, minibio, formação, mandato com ato do DOU, fontes), foto oficial, perfil, votos, falas e mandato, está em [`diretores/{ag}/`](../../../diretores/{ag}/README.md) na raiz do repositório.", "",
         "| Pessoa | Aqui | Ficha (raiz) |", "|---|---|---|"]
    for sl, nome in lista:
        aqui = f"[{sl}/]({sl}/)" if os.path.isdir(f"{R}/{sl}") else "(ainda não gerada: rode `organizar.py`)"
        t.append(f"| {nome} | {aqui} | [diretores/{ag}/{sl}/](../../../diretores/{ag}/{sl}/ficha.md) |")
    t += ["", "Depois de `organizar.py {ag}` (que recria esta pasta), rode `python3 pipeline/diretores_pasta.py {ag} --corrigir-agencias` para refazer este índice e os arquivos de mandato e falas.".replace("{ag}", ag), ""]
    gravar(f"{R}/README.md", "\n".join(t))


def readme_geral():
    base = f"{REPO}/diretores"; linhas = []
    for ag in AGS:
        d = f"{base}/{ag}"
        if os.path.isdir(d): linhas.append(f"| {ag.upper()} | {len(glob.glob(f'{d}/*/ficha.md'))} | [diretores/{ag}/](./{ag}/README.md) | [agencias/{ag}/](../agencias/{ag}/) |")
    t = ["# Diretores: uma pasta por pessoa", "",
         "Busca por **pessoa**: `diretores/<agência>/<nome>/`. Busca por **agência** (reuniões, temas, exportações): `agencias/<agência>/`. As duas árvores são geradas dos mesmos dados e se apontam uma à outra: `agencias/<ag>/diretores/` continua com a cópia (perfil por tema) e traz um índice para cá.", "",
         "| Agência | Pastas | Índice dos diretores | Pasta da agência |", "|---|---|---|---|", *linhas, "",
         "## O que tem em cada pasta", "",
         "- `ficha.md`: nome completo, cargo, status, situação do mandato, minibio, formação, mandato com datas e ato do DOU (com link quando há), fontes e links para a pasta da agência.",
         "- `foto.*`: só o retrato oficial que o perfil já traz (`data/<ag>/dirigentes/`); sem retrato oficial, sem foto.",
         "- `perfil.md`: votos, relatorias, acompanha/diverge/vista, argumentos recorrentes e evidências com link no minuto (`consulta.py perfil`).",
         "- `votos.csv`: todos os votos com justificativa e link do vídeo no minuto.",
         "- `falas.md`: falas e menções em audiências, participativas e workshops.",
         "- `mandato.md`: registro de `mandatos.json` associado ao nome completo (não ao primeiro nome); ambíguo ou ausente vem escrito.", "",
         "## Regras", "",
         "- Chave: `nome_chave` do perfil igual a `votos.diretor`. Quem vota e não tem perfil ganha ficha mínima; correspondência aproximada de perfil (nomes contidos, candidato único) vem marcada na ficha.",
         "- Ex-diretores e substitutos permanecem, marcados como na fonte. Superintendentes não têm pasta aqui (perfis em `data/<ag>/dirigentes/`).",
         "- A legenda do YouTube é automática: nomes, números e valores podem estar errados; o minuto de quem só acompanha o relator é aproximado.",
         "- `votos.csv` é o gabarito da conferência cega: o conferente nunca abre `diretores/**`.",
         "- Repositório público: só dado público, retratos oficiais e minibios de fonte pública.", "",
         "## Regerar", "",
         "`python3 pipeline/05_indexar.py && python3 pipeline/diretores_pasta.py todas` (ou uma agência: `antt`, `anm`, `antaq`, `aneel`, `anp`). Para agências fora da ANTT o script monta a raiz virtual por conta própria e lê `data/<ag>/regulacao.db`. Com `--corrigir-agencias` também reescreve `mandato.md` e `falas_audiencias.md` em `agencias/<ag>/diretores/<nome>/`.", ""]
    gravar(f"{base}/README.md", "\n".join(t))


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a or (a[0] != "todas" and a[0] not in AGS): sys.exit(__doc__)
    alvo = AGS if a[0] == "todas" else (a[0],)
    for ag in alvo:
        st = {"pastas": 0, "sem_perfil": 0, "assoc_aprox": 0, "fotos": 0, "foto_ausente": [], "perfil_igual": [], "perfil_difere": [], "votos_igual": [], "votos_difere": [],
              "sem_perfil_nomes": [], "assoc_nomes": [], "sem_mandato": [], "mantidas": []}
        lista, conn, votantes, mand = gerar(ag, st)
        if "--corrigir-agencias" in sys.argv: corrigir_agencia(ag, conn, votantes, mand, st)
        if os.path.isdir(f"{REPO}/agencias/{ag}/diretores"): readme_agencia(ag, lista)
        conn.close()
        print(f"{ag}: {st['pastas']} pastas ({st['sem_perfil']} sem perfil canônico, {st['fotos']} com foto) · superintendentes fora: {st['superintendentes_ignorados']}")
        print(f"   perfil.md igual/difere da cópia em agencias: {len(st['perfil_igual'])}/{len(st['perfil_difere'])} · votos.csv: {len(st['votos_igual'])}/{len(st['votos_difere'])}")
        for k in ("assoc_nomes", "sem_mandato", "foto_ausente", "mantidas"):
            if st[k]: print(f"   {k}: {st[k]}")
        if "agencias" in st: print(f"   agencias: {st['agencias']}")
    readme_geral()


if __name__ == "__main__": main()
