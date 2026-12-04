"""Checagem do dia 1 (rodar em outro chat todo mês): o que mudou ou precisa conferir na diretoria de cada agência.
Uso: python3 pipeline/checagem_mensal.py [antt anm antaq anpd artesp ...]   (sem argumentos: antt anm antaq anpd artesp)
Mostra: quem votou nas últimas reuniões e não está em mandatos/bios (substituto novo?), mandatos que vencem em 90 dias,
vagas abertas, indicações em andamento no Senado (data/sabatinas.json), atos do DOU que faltam (ato_dou), diretores sem
minibio/formação/foto, superintendentes ausentes e idade da última verificação.
Agência sem base de votos (ANPD e ARTESP: sem data/<ag>/regulacao.db) não quebra: o colegiado em exercício vem de mandatos.json
e a checagem de «vota mas não está em mandatos» é pulada. Arquivo ausente, JSON inválido ou esquema diferente também não derrubam."""
import sys, os, json, datetime, re, unicodedata, sqlite3, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import previsao
H = datetime.date.today(); HI = H.isoformat()
PADRAO = ["antt", "anm", "antaq", "anpd", "artesp"]
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip("-")
dia = lambda s: str(s)[:10] if re.match(r"^\d{4}-\d{2}-\d{2}", str(s or "")) else None  # só data completa
fmtd = lambda s: datetime.date.fromisoformat(s).strftime("%d/%m/%Y") if dia(s) else (s or "—")


def lista(p):
    """Lista de objetos de um JSON; ausente, inválido, dicionário (esquema antigo) ou item que não é objeto => ignorado."""
    try: x = json.load(open(p)) if os.path.exists(p) else []
    except Exception: return []
    if isinstance(x, dict): x = next((x[k] for k in ("diretores", "mandatos", "vacancias", "indicacoes") if isinstance(x.get(k), list)), [])
    return [i for i in x if isinstance(i, dict)] if isinstance(x, list) else []


def base(ag):
    """Conexão com a base de votos da agência, ou None (sem regulacao.db, ou banco sem tabelas)."""
    p = previsao.DB.get(ag) or f"data/{ag}/regulacao.db"
    if not os.path.exists(p): return None
    try:
        c = sqlite3.connect(p); c.execute("select 1 from reunioes limit 1"); return c
    except sqlite3.Error: return None


def cmp_hoje(x):
    """-1 / 0 / 1: a data x (ano, ano-mês ou data completa) está antes / no mesmo período / depois de hoje; None se não for data."""
    m = re.match(r"^\d{4}(-\d{2}(-\d{2})?)?", str(x or ""))
    if not m: return None
    k = len(m.group(0)); a, b = m.group(0), HI[:k]
    return (a > b) - (a < b)


def ativo(m):
    """Mandato/designação em vigor hoje: não é ex-titular nem saída, já começou (se há início) e não terminou (se há fim; aceita mês/ano soltos)."""
    if str(m.get("situacao") or "").startswith("ex-") or m.get("saida") or not m.get("diretor"): return False
    fim = m.get("fim") if cmp_hoje(m.get("fim")) is not None else m.get("fim_legal")
    return not (cmp_hoje(m.get("inicio")) == 1 or cmp_hoje(fim) == -1)


def em_exercicio(mand):
    """Nomes em exercício hoje segundo mandatos.json (sem base de votos); DG/Presidente primeiro, depois por início."""
    r = []
    for m in filter(ativo, mand):
        dg = any(k in str(m.get("cargo")) for k in ("Geral", "Presidente")) and not re.search(r"interin|substitut", str(m.get("cargo")) + str(m.get("situacao")), re.I)
        r.append((not dg, dia(m.get("inicio")) or "9999", m["diretor"]))
    return [n for _, _, n in sorted(r)]


SAB = lista("data/sabatinas.json")  # pipeline/senado_indicacoes.py (Dados Abertos do Senado)
for ag in (sys.argv[1:] or PADRAO):
    D = "data" if ag == "antt" else f"data/{ag}"
    c = base(ag)
    mand = lista(f"{D}/mandatos.json"); bios = {b.get("diretor"): b for b in lista(f"{D}/bios.json")}
    nomes_m = {m.get("diretor") for m in mand}
    if c is not None:
        board, ult = previsao.colegiado_atual(c, reunioes=3)
        print(f"\n## {ag.upper()} — base até {ult}; em exercício: {', '.join(board)}")
    else:
        board = em_exercicio(mand)
        print(f"\n## {ag.upper()} — sem base de votos (sem regulacao.db); em exercício segundo mandatos.json: {', '.join(board) or 'nenhum'}")
        if not mand: print(f"- ⚠️ {D}/mandatos.json ausente, vazio ou em esquema diferente (lista de objetos esperada)")
    for d in board:
        if c is not None and d not in nomes_m: print(f"- ⚠️ {d} vota mas não está em mandatos.json (substituto novo?)")
    if not bios and board: print(f"- sem bios.json: minibio, formação e foto de {len(board)} diretor(es) por levantar (agente pesquisador-dirigentes)")
    else:
        for d in board:
            b = bios.get(d, {})
            falta = [k for k in ("minibio", "formacao") if not b.get(k)] + ([] if b.get("foto") or os.path.exists(f"docs/marca/diretores/{ag}/{slug(d)}.jpg") else ["foto"])
            if falta: print(f"- {d}: falta {', '.join(falta)}")
            v = b.get("verificado_em")
            if v and dia(v) and (H - datetime.date.fromisoformat(dia(v))).days > 35: print(f"- {d}: minibio verificada em {v} (> 35 dias)")
    for m in mand:
        f = dia(m.get("fim")) or dia(m.get("fim_legal")) or dia(m.get("fim_mandato"))
        if not f or str(m.get("situacao") or "").startswith("ex-") or not m.get("diretor"): continue
        dd = datetime.date.fromisoformat(f)
        if H <= dd <= H + datetime.timedelta(days=90): print(f"- ⏳ mandato de {m['diretor']} termina em {dd:%d/%m/%Y}")
    for v in lista(f"{D}/vacancias.json"):
        if not v.get("fim"): print(f"- 🔴 vaga aberta desde {v.get('inicio') or '—'}: {v.get('cadeira')} (interinos: {v.get('interinos')})")
    # atos do DOU (ANPD/ARTESP: ato_dou null = «ato a confirmar»; ARTESP publica no DOE-SP, não no DOU)
    at = [m for m in mand if m.get("diretor") in board and ativo(m)]
    sem = [m["diretor"] for m in at if not m.get("ato_dou")]; nao_lido = [m["diretor"] for m in at if m.get("ato_dou") and not dia(m.get("dou_conferido"))]
    if at: print(f"- 📄 atos de nomeação/designação: {len(at) - len(sem)} de {len(at)} em exercício com ato_dou" + (f"; sem ato (ato a confirmar): {', '.join(sem)}" if sem else "") + (f"; ato citado sem texto conferido (dou_conferido vazio): {', '.join(nao_lido)}" if nao_lido else "") + (" — ARTESP: ato no DOE-SP e aprovação na ALESP (bloqueados desta nuvem; conferir no Mac)" if ag == "artesp" else ""))
    # indicações em andamento no Senado (pendente = sem deliberação e «Em tramitação»; as demais já têm desfecho)
    if ag != "artesp":
        pend = [s for s in SAB if s.get("ag") == ag and s.get("situacao_codigo") is None and s.get("situacao") == "Em tramitação"]
        for s in pend:
            ds = dia(s.get("data_sabatina")) or dia(s.get("data_sabatina_agendada"))
            print(f"- 🏛️ Senado: indicação de {s.get('nome') or 'pessoa indicada'} ({s.get('numero_msf')}) em tramitação" + (f"; sabatina {'marcada para' if ds >= HI else 'em'} {fmtd(ds)}" if ds else "; sem sabatina marcada") + f" — {s.get('fonte') or 'sem fonte'}")
        if not pend: print("- 🏛️ Senado: nenhuma indicação em tramitação para a agência em data/sabatinas.json (atualizar: python3 pipeline/senado_indicacoes.py --atualizar)")
    sups = lista(f"{D}/superintendentes.json")
    print(f"- superintendentes registrados: {len(sups)}" + ("" if sups else " — ⚠️ levantar (agente pesquisador-superintendentes)"))
print("\n## Perfis (dirigentes.py faltas)")
r = subprocess.run([sys.executable, "pipeline/dirigentes.py", "faltas"], capture_output=True, text=True)
print(r.stdout.strip() or (f"- ⚠️ dirigentes.py faltas falhou (código {r.returncode}): {(r.stderr.strip().splitlines() or ['sem mensagem'])[-1]}" if r.returncode else "- todos com perfil completo"))
print("\nDepois: pesquisar Senado/DOU/Agência iNFRA do mês (skill checagem-mensal), atualizar os JSON, rodar vacancias.py e relatorio_diretoria.py.")
