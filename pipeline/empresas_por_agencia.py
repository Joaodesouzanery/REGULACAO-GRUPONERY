#!/usr/bin/env python3
"""Empresas com itens nas reuniões de diretoria, por agência (zero token: só lê os .analise.json).
Uso: python3 pipeline/empresas_por_agencia.py [--min 1]
Saída pública: documentos/comercial/empresas_por_agencia.csv + documentos/comercial/empresas_por_agencia.md (cobertura do campo «interessado»).
Nada de nome de advogado; pessoa física fica fora (marcada «pessoa_fisica?» só na coluna tipo e excluída do CSV)."""
import csv, glob, json, os, re, sys, unicodedata, collections
sys.path.insert(0, os.path.dirname(__file__))
import desfecho as DF
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGS = ["antt", "anm", "antaq", "aneel", "anp", "ana", "anac", "anatel", "anvisa", "ans", "anpd"]
def pasta(ag): return os.path.join(RAIZ, "data/analise" if ag == "antt" else f"data/{ag}/analise")
def norm(t): return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode())).strip()
SUF = re.compile(r"\b(s ?a|sa|ltda|eireli|me|epp|cia|companhia|s ?/ ?a)\b")
GENERICO = re.compile(r"^(diversos|varios|todos|nao identificad\w*|nao informad\w*|sem interessado|n a|nenhum|distribuidoras?|transmissoras?|geradoras?|concessionarias?|agentes?|empresas?|operadoras?|usuarios?|consumidores?|setor|mercado|sociedade|publico|interessados?)\b")
ORGAO = re.compile(r"^(diretoria|conselho|superintendencia|agencia|ministerio|uniao|governo|prefeitura|estado d|municipio|camara|senado|tribunal|tcu|mpf|ministerio publico|procuradoria|secretaria|presidencia|ouvidoria|comissao|sgm|sfe|sft|sfg|sre|sdp|srd|srg|spe|suroc|supas|sufer|sutra|sudef|suinf|sucar|suaer|sutar|sufis|sfc|sdr|gab|cade|cgu|anpd|ccee|ons|epe|mme|bndes|ibama|antaq|antt|anm|aneel|anp|ana|anac|anatel|anvisa|ans)\b")
EMP = re.compile(r"\b(energia|eletric\w*|transmissao|distribuicao|distribuidora|geradora|hidreletrica|usina|eolic\w*|solar|petroleo|gas|rodovia|concessionaria|logistica|transportes?|terminal|porto|ferrovia\w*|mineracao|saneamento|telecom\w*|telefonica|banco|seguros?|saude|operadora|laboratorio|farmaceutic\w*|aeroporto\w*|aerea|linhas aereas|holding|participacoes|empreendimentos|servicos|industria|comercio|associacao|sindicato|federacao|instituto|fundacao|cooperativa|consorcio|spe)\b")
def limpa(nome):
    n = re.sub(r"\([^)]*\)", " ", nome); n = re.sub(r"\s+", " ", n).strip(" .,-–")
    return n
def alias(nome, mapa):
    m = mapa.get(nome)
    if m: return m
    return None
def partes(raw):
    for p in re.split(r"\s*;\s*|\s+/\s+| e demais | e outras? ", raw or ""):
        p = p.strip()
        if p: yield p
def tipo_de(n):
    if EMP.search(norm(n)): return "empresa_ou_entidade"
    toks = n.split()
    if len(toks) <= 3 and not any(t.isupper() and len(t) > 2 for t in toks): return "pessoa_fisica?"
    return "a_classificar"
def main():
    mapa, ents = {}, {}
    if os.path.exists(os.path.join(RAIZ, "data/entidades.json")):
        E = json.load(open(os.path.join(RAIZ, "data/entidades.json"))); mapa = E.get("mapa", {}); ents = E.get("entidades", {})
        if isinstance(ents, list): ents = {}
    linhas, cob = [], []
    for ag in AGS:
        arqs = sorted(glob.glob(pasta(ag) + "/*.analise.json"))
        if not arqs: continue
        acc = collections.defaultdict(lambda: {"nomes": collections.Counter(), "n": 0, "dec": 0, "maioria": 0, "anos": set(), "proc": set()})
        total = com_int = 0
        for f in arqs:
            try: d = json.load(open(f))
            except Exception: continue
            data = str((d.get("reuniao") or {}).get("data") or "")[:4]
            for it in d.get("itens", []):
                total += 1; raw = (it.get("interessado") or "").strip()
                achou = False
                for p in partes(raw):
                    nome = limpa(p); k = norm(nome)
                    if not k or GENERICO.match(k) or ORGAO.match(k) or len(k) < 3: continue
                    if re.fullmatch(r"S[A-Z]{2,3}", nome) or re.match(r"^(ager|arsesp|arce|agepar|agenersa)", k): continue   # siglas de superintendência e agências estaduais
                    chave = mapa.get(p) or mapa.get(nome)
                    if chave and chave in ents: gk, gn = chave, ents[chave].get("nome") or nome
                    else: gk, gn = SUF.sub("", k).strip() or k, nome
                    a = acc[gk]; a["nomes"][gn] += 1; a["n"] += 1; achou = True
                    if data.isdigit(): a["anos"].add(int(data))
                    pr = norm(it.get("processo") or "")
                    if pr and not pr.startswith("nao") and not pr.startswith("itens"): a["proc"].add(pr)
                    res = it.get("resultado") or ""
                    if DF.eh_decisao(res):
                        a["dec"] += 1
                        if DF.classe(res) == "maioria": a["maioria"] += 1
                if achou: com_int += 1
        cob.append((ag, total, com_int))
        for gk, a in acc.items():
            nome = a["nomes"].most_common(1)[0][0]
            linhas.append({"agencia": ag.upper(), "empresa": nome, "tipo": tipo_de(nome), "itens": a["n"], "primeiro_ano": min(a["anos"]) if a["anos"] else "", "ultimo_ano": max(a["anos"]) if a["anos"] else "",
                           "processos": len(a["proc"]), "decididos": a["dec"], "pct_aprovado_por_maioria": f"{100 * a['maioria'] / a['dec']:.0f}%" if a["dec"] >= 5 else "n baixo"})
    linhas = [l for l in linhas if l["tipo"] != "pessoa_fisica?"]
    linhas.sort(key=lambda l: (l["agencia"], -l["itens"], l["empresa"]))
    os.makedirs(os.path.join(RAIZ, "documentos/comercial"), exist_ok=True)
    with open(os.path.join(RAIZ, "documentos/comercial/empresas_por_agencia.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
    md = ["# Empresas com itens nas reuniões de diretoria, por agência", "", "Gerado por `python3 pipeline/empresas_por_agencia.py` a partir das análises (campo «interessado»). Só dado público; sem pessoas físicas; nomes juntos por normalização (sufixos S.A./Ltda., parênteses) e, na ANTT, por `data/entidades.json`. **Itens** = itens de pauta em que a empresa aparece como interessada (parte ou citada), não decisões a favor ou contra.", "",
          "| Agência | itens analisados | com interessado identificado | % | empresas | com 10+ itens | com 5+ itens |", "|---|---:|---:|---:|---:|---:|---:|"]
    for ag, total, ci in cob:
        ls = [l for l in linhas if l["agencia"] == ag.upper()]
        md.append(f"| {ag.upper()} | {total} | {ci} | {100 * ci / max(total, 1):.0f}% | {len(ls)} | {sum(l['itens'] >= 10 for l in ls)} | {sum(l['itens'] >= 5 for l in ls)} |")
    md += ["", f"Total: {len(linhas)} empresas/entidades; {sum(l['itens'] >= 10 for l in linhas)} com 10+ itens; {sum(l['itens'] >= 5 for l in linhas)} com 5+. Atenção: o campo «interessado» é preenchido pelo analista a partir da legenda automática, então grafias e valores podem errar, e itens em bloco («diversos») ficam de fora."]
    open(os.path.join(RAIZ, "documentos/comercial/empresas_por_agencia.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md[4:]))
main()
