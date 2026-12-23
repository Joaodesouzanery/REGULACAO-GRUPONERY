#!/usr/bin/env python3
"""Processos sem decisão desde 2023: o que aconteceu depois (decidido ou pendente) e ligação com falta de diretor.
Uso: python3 pipeline/pendentes.py preparar <pasta> [n_lotes]   (monta os lotes de leitura)
     python3 pipeline/pendentes.py consolidar <pasta> <saida>  (junta as leituras e grava as planilhas)
     python3 pipeline/pendentes.py busca <ag> "<termo>" [data_min]  (itens da agência com o termo, a partir da data)
"""
import sys, os, re, json, sqlite3, unicodedata
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
AGS = ["aneel", "anm", "antaq", "anatel", "anp", "antt", "anvisa", "anac", "ans", "ana"]
SEM = ("retir", "adia", "sobrest", "suspens", "vista", "não delib", "nao delib", "sem delib", "empat", "prejudic", "não conclu", "nao conclu", "sem decis")
base = lambda ag: "data/" if ag == "antt" else f"data/{ag}/"
PARA = set("energia eletrica geracao transmissao distribuicao distribuidora companhia empresa brasil brasileira associacao nacional agencia sociedade grupo servicos participacoes mineracao ltda transportes concessionaria superintendencia processo outros informado identificado interessado".split())

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFD", (s or "").lower()) if unicodedata.category(c) != "Mn")

def nums(p):
    return {re.sub(r"\D", "", m) for m in re.findall(r"\d[\d\.\-/ ]{6,}\d", p or "") if len(re.sub(r"\D", "", m)) >= 9}

def toks(s):
    return {w for w in re.findall(r"[a-z]{5,}", norm(s)) if w not in PARA}

def seg(ts):
    n = 0
    try:
        for p in str(ts or "0").split(":"):
            n = n * 60 + float(p or 0)
    except ValueError:
        return 0
    return n

def itens(ag):
    c = sqlite3.connect(base(ag) + "regulacao.db")
    q = "select i.id, r.id, r.video_id, r.data, r.numero, i.item, i.ts, i.processo, i.interessado, i.assunto, i.relator, i.resultado, i.resumo from itens i join reunioes r on r.id=i.reuniao_id where r.data>='2023' order by r.data, r.id, i.id"
    ks = "id rid video data reuniao item ts processo interessado assunto relator resultado resumo".split()
    return [dict(zip(ks, x)) for x in c.execute(q)]

def igual_num(a, b):
    return any(x == y or (len(x) >= 11 and len(y) >= 11 and x[:11] == y[:11]) for x in a for y in b)

def preparar(out, n_lotes):
    os.makedirs(out, exist_ok=True)
    ja = {}
    varr = os.path.join(os.path.dirname(out.rstrip("/")), "varr")
    for f in ("res_aneel1", "res_aneel2", "res_t", "res_u"):
        p = f"{varr}/{f}.json"
        if os.path.exists(p):
            d = json.load(open(p)); L = d if isinstance(d, list) else d.get("itens", [])
            for x in L:
                if isinstance(x, dict) and x.get("id") and x.get("classe"):
                    ja[(x.get("ag") or "aneel", x["id"])] = x["classe"]
    todos = []
    for ag in AGS:
        I = itens(ag); TR = {}
        por_reu = {}
        for x in I: por_reu.setdefault(x["rid"], []).append(seg(x["ts"]))
        for k, x in enumerate(I):
            if not any(t in (x["resultado"] or "").lower() for t in SEM): continue
            nx, tx = nums(x["processo"]), toks(x["interessado"])
            cand = []
            for y in I[k + 1:]:
                if y["data"] < x["data"] or (y["data"] == x["data"] and y["rid"] == x["rid"]): continue
                como = "número" if nx and igual_num(nx, nums(y["processo"])) else ("interessado" if len(tx & toks(y["interessado"])) >= 2 else None)
                if como: cand.append(dict(id=y["id"], data=y["data"], video=y["video"], t=int(seg(y["ts"])), como=como, processo=(y["processo"] or "")[:60], interessado=(y["interessado"] or "")[:70], assunto=(y["assunto"] or "")[:110], resultado=(y["resultado"] or "")[:170]))
            cand = sorted(cand, key=lambda c: (c["como"] != "número", c["data"]))[:6]
            v = x["video"]
            if v not in TR:
                p = f"{base(ag)}transcricoes/{v}.json"; TR[v] = json.load(open(p)) if os.path.exists(p) else []
            ini = seg(x["ts"]); fim = min([t for t in por_reu[x["rid"]] if t > ini + 30] + [ini + 3600])
            falas = [s for s in TR[v] if ini - 20 <= s["t"] < fim]
            txt = " ".join(s["x"] for s in falas)
            if len(txt) > 3400:
                t2 = next((int(s["t"]) for s in falas if len(" ".join(y["x"] for y in falas[falas.index(s):])) <= 1900), int(fim))
                txt = txt[:1400] + f" [...] (a partir de {t2}s) " + txt[-1900:]
            todos.append(dict(ag=ag, id=x["id"], data=x["data"], reuniao=x["reuniao"], item=x["item"], video=v, t=int(ini), processo=x["processo"], interessado=x["interessado"], assunto=(x["assunto"] or "")[:200], relator=x["relator"], resultado=x["resultado"], resumo=(x["resumo"] or "")[:500], classe_ja_lida=ja.get((ag, x["id"])), fala=txt, depois=cand))
    json.dump(todos, open(f"{out}/todos.json", "w"), ensure_ascii=False)
    todos.sort(key=lambda x: (x["ag"], x["data"]))
    lotes = [todos[i::n_lotes] for i in range(n_lotes)]
    for i, L in enumerate(lotes):
        json.dump(L, open(f"{out}/lote_{i:02d}.json", "w"), ensure_ascii=False)
        print(i, len(L), len(json.dumps(L, ensure_ascii=False)))
    print("itens:", len(todos), "| sem candidato depois:", sum(1 for x in todos if not x["depois"]), "| já lidos (causa):", sum(1 for x in todos if x["classe_ja_lida"]))

def busca(ag, termo, dmin="2023"):
    t = norm(termo)
    for x in itens(ag):
        if x["data"] >= dmin and t in norm(" ".join(str(x[k] or "") for k in ("processo", "interessado", "assunto", "resumo"))):
            print(f'{x["data"]} id={x["id"]} video={x["video"]} t={int(seg(x["ts"]))} item={x["item"]} | {(x["processo"] or "")[:40]} | {(x["interessado"] or "")[:60]} | {(x["assunto"] or "")[:90]} | RESULTADO: {(x["resultado"] or "")[:160]}')

def consolidar(pasta, saida):
    """Junta as leituras, tira repetição do mesmo processo e cruza com a composição de 22/12/2026."""
    import glob, csv, datetime
    T = {(x["ag"], x["id"]): x for x in json.load(open(f"{pasta}/todos.json"))}
    R = {}
    for f in sorted(glob.glob(f"{pasta}/res_*.json")):
        d = json.load(open(f))
        for x in (d if isinstance(d, list) else d.get("itens", [])):
            if isinstance(x, dict) and "id" in x: R[(x.get("ag"), x["id"])] = x
    for k, v in json.load(open("data/pendentes_ajustes.json")).items():
        if not k.startswith("_"):
            kk = (k.split(":")[0], int(k.split(":")[1])); R[kk].update(v)
            if "data" in v: T[kk]["data"] = v["data"]      # data da sessão, quando o banco guarda a de publicação
    comp = json.load(open("data/quorum_composicao.json")); HOJE = datetime.date.fromisoformat(comp["data"])
    def mesmo(a, b):
        ta, tb = toks_lista(a), toks_lista(b)
        if not ta or not tb: return False
        return len(set(ta) & set(tb)) >= min(2, len(ta)) or (ta[-1] == tb[-1] and ta[0][:3] == tb[0][:3])
    def pessoa(ag, nome):
        """em exercício | saiu | não identificado, pela composição atual e pelos mandatos."""
        if not toks_lista(nome): return ""
        if any(mesmo(nome, c[1]) for c in comp["agencias"][ag]["cadeiras"] if c[1]): return "em exercício"
        M = json.load(open("data/mandatos.json" if ag == "antt" else f"data/{ag}/mandatos.json"))
        if any(mesmo(nome, m.get("diretor", "")) or mesmo(nome, m.get("nome_completo", "")) for m in M): return "saiu"
        return "não identificado"
    vagas = {ag: sum(1 for c in a["cadeiras"] if c[0] == "V") for ag, a in comp["agencias"].items()}
    linhas, vistos = [], {}
    for k, r in R.items():
        if r.get("situacao") == "duplicado": continue
        x = T[k]; ag = k[0]
        n = sorted(nums(x["processo"]))
        chave = (ag, n[0][:11]) if n else (ag, "id", k[1])
        vista = re.split(r"[(;,]", r.get("vista_de") or "")[0].strip()
        sr, sv = pessoa(ag, x["relator"]), pessoa(ag, vista)
        causa = r.get("causa") or ""
        if r.get("situacao") == "pendente":
            grau = ("1 dito na sessão: empate ou falta de votos" if causa == "A" else "1 dito na sessão: esperava diretor" if causa == "B" else "2 ausência pontual de diretor" if causa == "C"
                    else "3 com relator ou vista de quem saiu (inferência)" if (sv if vista else sr) == "saiu" else "4 agência com cadeira vaga hoje (inferência)" if vagas.get(ag) else "5 sem ligação com falta de diretor")
        else: grau = ""
        L = dict(agencia=ag.upper(), parou_em=x["data"], ano=x["data"][:4], reuniao=x["reuniao"], item=x["item"], processo=x["processo"] or "", interessado=x["interessado"] or "", assunto=x["assunto"] or "",
                 relator=x["relator"] or "", relator_hoje=sr, vista_de=vista, vista_hoje=sv, resultado_na_sessao=x["resultado"] or "", tipo_parada=r.get("tipo_parada") or "", situacao=r.get("situacao"),
                 decidido_em=r.get("decisao_data") or "", decisao=r.get("decisao_resultado") or "", ultima_ocorrencia=r.get("ultima_ocorrencia") or "", causa=causa, frase=r.get("frase") or "",
                 dias_sem_decisao=(HOJE - datetime.date.fromisoformat(x["data"])).days if r.get("situacao") == "pendente" else "", ligacao_com_falta_de_diretor=grau,
                 link=f'https://www.youtube.com/watch?v={x["video"]}&t={r.get("segundo") or x["t"]}s', link_decisao=f'https://www.youtube.com/watch?v={r["decisao_video"]}&t={r.get("decisao_t") or 0}s' if r.get("decisao_video") else "", nota=r.get("nota") or "", _k=chave)
        linhas.append(L)
    # um processo = uma linha: fica a ocorrência mais recente; se alguma ocorrência posterior decidiu, vale a decisão
    grupos = {}
    for L in linhas: grupos.setdefault(L["_k"], []).append(L)
    unicos = []
    ordem = {"extinto": 0, "decidido_depois": 0, "decidido_na_sessao": 1, "pendente": 2, "incerto": 3}
    for k, G in grupos.items():
        G.sort(key=lambda L: L["parou_em"])
        ult = G[-1]
        dec = [L for L in G if L["situacao"] in ("decidido_depois", "decidido_na_sessao", "extinto")]
        fica = dict(dec[-1] if dec and dec[-1]["parou_em"] >= ult["parou_em"] or (dec and ult["situacao"] != "pendente") else ult)
        fica["dito_em"] = fica["parou_em"]
        if fica["situacao"] == "pendente":
            fica["parou_em"], fica["ano"] = G[0]["parou_em"], G[0]["parou_em"][:4]
            fica["ultima_ocorrencia"] = ult["parou_em"] if len(G) > 1 else fica["ultima_ocorrencia"]
            fica["dias_sem_decisao"] = (HOJE - datetime.date.fromisoformat(G[0]["parou_em"])).days
            g1 = sorted(L["ligacao_com_falta_de_diretor"] for L in G if L["ligacao_com_falta_de_diretor"][:1] in ("1", "2"))
            if g1: fica["ligacao_com_falta_de_diretor"] = g1[0]          # o dito em sessão vale em qualquer ocorrência; relator e vista, só os da última
            fr = [L for L in G if L["frase"]]
            if fr and not fica["frase"]: fica["frase"], fica["link"], fica["dito_em"] = fr[0]["frase"], fr[0]["link"], fr[0]["parou_em"]
        fica["ocorrencias"] = len(G); unicos.append(fica)
    cols = [c for c in unicos[0] if c != "_k"] + [c for c in ("ocorrencias", "dito_em") if c not in unicos[0]]
    for x in json.load(open("data/pendentes_ajustes.json")).get("_extras", []):   # votações eletrônicas da ANPD (sem sessão gravada)
        unicos.append(dict({c: "" for c in cols}, **x, dias_sem_decisao=(HOJE - datetime.date.fromisoformat(x["parou_em"])).days, dito_em=x["parou_em"]))
    os.makedirs(saida, exist_ok=True)
    for nome, sel in (("itens_sem_decisao.csv", unicos), ("pendentes.csv", [L for L in unicos if L["situacao"] == "pendente"])):
        with open(f"{saida}/{nome}", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=";"); w.writerow(cols)
            for L in sorted(sel, key=lambda L: (L["agencia"], L["parou_em"]), reverse=True): w.writerow([L[c] for c in cols])
    json.dump([{c: L[c] for c in cols} for L in unicos], open(f"{saida}/itens_sem_decisao.json", "w"), ensure_ascii=False, indent=0)
    import collections
    C = collections.Counter
    print("itens lidos:", len(linhas), "| processos distintos:", len(unicos), C(L["situacao"] for L in unicos))
    pe = [L for L in unicos if L["situacao"] == "pendente"]
    print("pendentes por agência:", sorted(C(L["agencia"] for L in pe).items()))
    print("por ligação:", sorted(C(L["ligacao_com_falta_de_diretor"] for L in pe).items()))
    print("por ano:", sorted(C(L["ano"] for L in pe).items()))

def toks_lista(s):
    return [w for w in re.findall(r"[a-z]{3,}", norm(re.sub(r"\(.*?\)", "", s or ""))) if w not in ("diretor", "diretora", "relator", "relatora", "presidente", "geral", "dos", "das", "nao", "identificado", "informado", "substituto", "substituta")]

if __name__ == "__main__":
    if sys.argv[1] == "preparar": preparar(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 16)
    elif sys.argv[1] == "busca": busca(*sys.argv[2:5])
    elif sys.argv[1] == "consolidar": consolidar(sys.argv[2], sys.argv[3])
