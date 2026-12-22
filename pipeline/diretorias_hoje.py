"""Quem está HOJE em cada diretoria (12 agências federais da tabela IRIS + ARTESP, estadual): cargo, início, fim, titular/substituto,
ato (tipo, data e link; «ato a confirmar» quando ato_dou é null) e vagas.
Fonte: data/<ag>/mandatos.json (ANTT = data/mandatos.json) quando existe; senão data/mandatos_agencias.json (tabela IRIS).
Vagas: data/<ag>/vacancias.json (cadeiras abertas, sem «fim») quando o arquivo tem registros; senão a tabela IRIS.
ARTESP não está na tabela IRIS: vem só de mandatos.json/vacancias.json (atos no DOE-SP e aprovação na ALESP, não DOU/Senado).
Saída: documentos/agencias/diretorias_hoje.md. Rodar sempre que um mandato mudar (skill atualizar-mandatos) e na checagem do dia 1.
Uso: python3 pipeline/diretorias_hoje.py [AAAA-MM-DD]"""
import json, os, re, sys, datetime, unicodedata
HOJE = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()
HD = datetime.date.fromisoformat(HOJE)
dia = lambda s: str(s)[:10] if re.match(r"^\d{4}-\d{2}-\d{2}", str(s or "")) else None
def fmt(s):
    """AAAA-MM-DD -> DD/MM/AAAA; AAAA-MM -> MM/AAAA; outro texto como está."""
    if dia(s): return datetime.date.fromisoformat(dia(s)).strftime("%d/%m/%Y")
    m = re.match(r"^(\d{4})-(\d{2})$", str(s or ""))
    return f"{m[2]}/{m[1]}" if m else (s or "—")
norm = lambda s: unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
cel = lambda s: str(s).replace("|", "/").replace("\n", " ")
PRESID = re.compile(r"presid|geral", re.I); INTERINO = re.compile(r"interin|substitut", re.I)
dg = lambda c: 0 if PRESID.search(c or "") and not INTERINO.search(c or "") else 1  # Diretor-Geral/Presidente titular
EXTRAS = {"ARTESP": "agência estadual (SP): atos no DOE-SP e aprovação na ALESP (não DOU/Senado); DOE-SP e ALESP não abrem a partir da nuvem; o fim do mandato é o fim legal informado por notícia ou parecer, não por decreto lido"}  # fora da tabela IRIS
TAB = json.load(open("data/mandatos_agencias.json"))["agencias"]
AGS = list(TAB) + [a for a in EXTRAS if a not in TAB]


def lista(p):
    """Lista de objetos de um JSON, ou None se o arquivo não existe/é inválido/não é lista (aí vale a tabela IRIS)."""
    try: x = json.load(open(p)) if os.path.exists(p) else None
    except Exception: return None
    if isinstance(x, dict): x = x.get("diretores")
    return [i for i in x if isinstance(i, dict)] if isinstance(x, list) else None


def cmp_hoje(x):
    """-1 / 0 / 1: a data x (ano, ano-mês ou completa) está antes / no mesmo período / depois de hoje; None se não for data."""
    m = re.match(r"^\d{4}(-\d{2}(-\d{2})?)?", str(x or ""))
    if not m: return None
    k = len(m.group(0)); a, b = m.group(0), HOJE[:k]
    return (a > b) - (a < b)


def periodo_atual(d):
    """Substituto com vários períodos (campo periodos): início do período em curso hoje (ex.: nova convocação em 2026), senão None."""
    for p in reversed(d.get("periodos") or []):
        if isinstance(p, dict) and dia(p.get("de")) and cmp_hoje(p.get("de")) != 1 and (p.get("ate") is None or cmp_hoje(p.get("ate")) != -1): return dia(p["de"])
    return None


def ato_celula(d):
    """Coluna do ato: tipo e data (texto do ato_dou), link, e se o texto foi lido; ato_dou null = «ato a confirmar» com o que há de pista."""
    veic = "DOE-SP" if str(d.get("veiculo_oficial") or "").startswith("DOE") else "DOU"
    if d.get("ato_dou"):
        s = cel(d["ato_dou"]) + (f" [link {veic}]({d['ato_dou_url']})" if d.get("ato_dou_url") else " (sem link)")
        s += f" · texto lido em {fmt(d['dou_conferido'])}" if dia(d.get("dou_conferido")) else " · texto não conferido"
    else:
        s = "**ato a confirmar**"; pistas = []
        if dia(d.get("nomeacao_dou")): pistas.append(f"o cadastro cita nomeação de {fmt(d['nomeacao_dou'])} ({veic})")
        fa = d.get("fonte_alternativa") if isinstance(d.get("fonte_alternativa"), dict) else {}
        if fa.get("url"): pistas.append(f"[fonte alternativa]({fa['url']})")
        pistas.append("ato não localizado" if d.get("ato_status") == "nao_localizado" else "ato ainda não registrado em `ato_dou`")
        s += f" ({'; '.join(pistas)})"
    ac = d.get("ato_complementar") if isinstance(d.get("ato_complementar"), dict) else None
    if ac and ac.get("ato") and norm(ac["ato"])[:25] not in norm(d.get("ato_dou")):
        s += f"<br>+ {cel(ac['ato'])}" + (f" [link]({ac['url']})" if ac.get("url") else "") + (f" · texto lido em {fmt(ac['conferido'])}" if dia(ac.get("conferido")) else " · texto não aberto")
    return s


def nome_na_vaga(d, textos):
    """O nome (sem acento; todas as partes) aparece como substituto/interino em alguma vaga aberta?"""
    for nome in (d.get("diretor"), d.get("nome_completo")):  # a chave de votos pode ter grafia diferente do ato (ex.: «Luís Paniago» × «Luiz Paniago Neves»)
        ps = [p for p in re.split(r"\W+", norm(nome)) if len(p) > 2]
        if ps and any(all(p in norm(t) for p in ps) for t in textos): return True
    return False


def vaga_linha(v):
    """Linha de vaga a partir de data/<ag>/vacancias.json (início = dia seguinte ao fim do mandato)."""
    cad = str(v.get("cadeira") or "Diretoria"); cargo = re.sub(r"\s*\(.*\)\s*$", "", cad).strip() or cad
    ex = v.get("ex_ocupante") or (re.search(r"(?:mandato|vaga) d[eo]s? ([^,()]+?)(?:,| em \d|\)|$)", cad) or [None, None])[1]
    ex = re.sub(r"\s*\(.*$", "", ex).strip() if ex else None
    return f"| *vaga* (ex-{ex or '—'}) | {cel(cargo)} | vaga desde {fmt(v.get('inicio'))} | — | — | substituto(s): {cel(v.get('interinos') or 'sem informação')} |", cargo, ex


out = [f"# Diretorias hoje ({fmt(HOJE)})", "",
       "Gerado por `pipeline/diretorias_hoje.py` a partir de `data/<ag>/mandatos.json` (com ato do DOU onde conferido) e, para agências sem arquivo próprio, da tabela IRIS em `data/mandatos_agencias.json`; "
       "vagas de `data/<ag>/vacancias.json` quando tem registros (início da vaga = dia seguinte ao fim do mandato), senão da tabela IRIS (que mostra o último dia do mandato; a vaga começa no dia seguinte). "
       "Diretor-Geral/Presidente primeiro (sem titular no cargo, a vaga da presidência e quem a exerce vêm primeiro). "
       "Coluna **Ato**: tipo e data como no `ato_dou`, link e se o texto foi lido; **ato a confirmar** quando `ato_dou` é null. **Regerar sempre que um mandato mudar.**", ""]
alertas, resumo, checks = [], [], []
for AG in AGS:
    ag = AG.lower(); f = "data/mandatos.json" if ag == "antt" else f"data/{ag}/mandatos.json"; fv = "data/vacancias.json" if ag == "antt" else f"data/{ag}/vacancias.json"
    M = lista(f); V = lista(fv)
    vagas_iris = [v for v in TAB.get(AG, []) if v.get("tipo") == "vaga"]
    vagas_json = [v for v in V if not v.get("fim")] if V else None  # arquivo vazio = vacâncias ainda não levantadas (vale a tabela IRIS)
    interinos = [str(v.get("interinos") or "") + " " + str(v.get("preenchida_por") or "") for v in (vagas_json or [])] + [str(v.get("substituto") or "") for v in vagas_iris]
    linhas = []
    for d in (M or []):
        ini = dia(d.get("inicio")) or (str(d["inicio"]) if cmp_hoje(d.get("inicio")) is not None else None)  # aceita mês/ano soltos
        sit = str(d.get("situacao") or "")
        fim = d.get("fim") if cmp_hoje(d.get("fim")) is not None else d.get("fim_legal")
        if sit.startswith("ex-") or d.get("saida") or cmp_hoje(d.get("inicio")) == 1 or cmp_hoje(fim) == -1: continue
        subst = sit != "titular" and not sit.startswith("titular")
        na_vaga = nome_na_vaga(d, interinos)
        if not ini and subst and not na_vaga: continue  # substituto sem data de início e fora das vagas abertas: sem como saber se está em exercício
        if subst and not na_vaga and ini and cmp_hoje(fim) is None and INTERINO.search(sit + (d.get("cargo") or "")) and ini < (HD - datetime.timedelta(days=365)).isoformat(): continue  # substituto antigo sem fim registrado e fora das vagas abertas
        ini_show = (periodo_atual(d) if subst else None) or ini
        pres_interina = bool(PRESID.search(d.get("cargo") or "")) and bool(INTERINO.search((d.get("cargo") or "") + sit))
        linhas.append(dict(dg=dg(d.get("cargo")), pres=pres_interina, subst=subst, ini=ini_show or "9999", nome=d.get("nome_completo") or d["diretor"], cargo=d.get("cargo"),
                           sit=sit or "situação a confirmar", i=fmt(ini_show) if ini_show else "início não localizado", fim=fim, ato=ato_celula(d), com_ato=bool(d.get("ato_dou")), com_link=bool(d.get("ato_dou") and d.get("ato_dou_url")), link_lido=bool(d.get("ato_dou") and d.get("ato_dou_url") and dia(d.get("dou_conferido"))), posse_nula=("posse" in d and d["posse"] is None and bool(ini))))
    fonte = f"`{f}`"
    if M is None or not linhas:
        fonte = "tabela IRIS (`data/mandatos_agencias.json`)"
        for v in TAB.get(AG, []):
            if v.get("tipo") == "vaga": continue
            linhas.append(dict(dg=dg(v.get("cargo")), pres=bool(PRESID.search(v.get("cargo") or "")) and bool(INTERINO.search(v.get("cargo") or "")), subst=v.get("tipo") != "titular", ini=v.get("inicio") or "9999", nome=v["nome"], cargo=v.get("cargo"),
                               sit=v.get("tipo") or "situação a confirmar", i=fmt(v.get("inicio")), fim=v.get("fim"), ato="**ato a confirmar** (só na tabela IRIS; o link do DOU está no original, não transcrito)", com_ato=False, com_link=False, posse_nula=False))
    tem_dg = any(l["dg"] == 0 for l in linhas)
    linhas.sort(key=lambda l: (0 if l["dg"] == 0 else (0.5 if l["pres"] and not tem_dg else 1), l["subst"], l["ini"], l["nome"]))
    # vagas: vacancias.json (se o arquivo existe) ou tabela IRIS
    vag_rows = []  # (é da presidência?, texto da linha)
    if vagas_json is not None:
        for v in vagas_json:
            txt, cargo, ex = vaga_linha(v); vag_rows.append((bool(PRESID.search(cargo)), txt))
        fonte += f"; vagas: `{fv}`"
        if V is not None and TAB.get(AG) and len(vagas_json) != len(vagas_iris): checks.append(f"{AG}: {len(vagas_json)} vaga(s) aberta(s) em vacancias.json × {len(vagas_iris)} na tabela IRIS (conferir)")
    else:
        for v in vagas_iris:
            vag_rows.append((bool(PRESID.search(v.get("cargo") or "")), f"| *vaga* (ex-{v.get('ex_titular') or '—'}) | {v.get('cargo')} | vaga desde {fmt(v.get('vaga_desde'))} | — | — | substituto: {v.get('substituto') or '—'} |"))
        if vagas_iris: fonte += "; vagas: tabela IRIS"
    n_ato = sum(l["com_ato"] for l in linhas); n_link = sum(l["com_link"] for l in linhas); n_lido = sum(l.get("link_lido", False) for l in linhas); resumo.append((AG, len(linhas), n_ato, n_link, n_lido))
    out += [f"## {AG}" + (" (estadual)" if AG in EXTRAS else ""), "", f"Fonte: {fonte}. Atos: {n_ato} de {len(linhas)} em exercício com `ato_dou` ({n_lido} com link lido" + (f", {n_link - n_lido} com link não lido" if n_link > n_lido else "") + ")" + (f"; {len(linhas) - n_ato} a confirmar" if len(linhas) > n_ato else "") + ".", ""]
    if AG in EXTRAS: out += [f"Nota: {EXTRAS[AG]}.", ""]
    out += ["| Nome | Cargo | Situação | Início | Fim | Ato |", "|---|---|---|---|---|---|"]
    if not tem_dg:  # cadeira da presidência sem titular: a vaga vem primeiro, depois quem a exerce
        for pres, txt in vag_rows:
            if pres: out.append(txt)
    for l in linhas:
        out.append(f"| {cel(l['nome'])} | {cel(l['cargo'] or '—')} | {cel(l['sit'])} | {l['i']} | {fmt(l['fim']) if l['fim'] else '—'} | {l['ato']} |")
        if l["fim"] and dia(l["fim"]) and dia(l["fim"]) <= (HD + datetime.timedelta(days=180)).isoformat(): alertas.append(f"{AG}: {l['nome']} termina em {fmt(l['fim'])}")
    for pres, txt in vag_rows:
        if tem_dg or not pres: out.append(txt)
    if not linhas: out.append("| *sem diretor em exercício registrado* | — | situação a confirmar | — | — | — |")
    if any(l["posse_nula"] for l in linhas): out += ["", "Linhas sem posse registrada (campo `posse` vazio): o início é a data do ato ou do exercício, não da posse."]
    out.append("")
    # conferências do próprio script: DG/presidência primeiro e nenhuma linha sem situação
    if tem_dg and linhas[0]["dg"] != 0: checks.append(f"{AG}: Diretor-Geral não está na primeira linha")
    if any(not l["sit"].strip() for l in linhas): checks.append(f"{AG}: linha sem situação")
tot_ato = sum(r[2] for r in resumo); tot = sum(r[1] for r in resumo); tot_link = sum(r[3] for r in resumo); tot_lido = sum(r[4] for r in resumo)
out[4:4] = [f"**Termina em até 6 meses:** " + ("; ".join(alertas) if alertas else "nenhum") + ".", "",
            f"**Atos:** {tot_ato} de {tot} em exercício com `ato_dou` ({tot_lido} com link lido, {tot_link - tot_lido} com link não lido); {tot - tot_ato} com **ato a confirmar**." + (f" **Atenção ao gerar:** {'; '.join(checks)}." if checks else ""), ""]
os.makedirs("documentos/agencias", exist_ok=True)
open("documentos/agencias/diretorias_hoje.md", "w").write("\n".join(out) + "\n")
print("documentos/agencias/diretorias_hoje.md", len(AGS), "agências;", len(alertas), "fins em 6 meses;", f"{tot_ato}/{tot} com ato_dou ({tot_lido} com link lido, {tot_link - tot_lido} com link não lido)")
for c in checks: print("aviso:", c)
