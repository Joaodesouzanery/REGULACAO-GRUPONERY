"""ANPD: transforma as atas dos circuitos deliberativos (data/anpd/atas/txt, de baixar_atas_anpd.py) em .analise.json.
Uso: python3 pipeline/atas_anpd_para_analise.py  (depois: bash pipeline/ag.sh anpd python3 pipeline/05_indexar.py)
A ANPD não transmite reunião: a prova é a ata (link do PDF), não o minuto. Votante = quem a ata lista em «Votos proferidos».
Se «Não acompanha o relator» = 0, todos os demais acompanharam; se > 0, a ata não diz quem divergiu e o voto fica «não captado»."""
import glob, json, os, re
CFG = json.load(open("data/anpd/config_agencia.json"))
IDX = {}
for r in json.load(open("data/anpd/atas/indice.json")):
    m = re.search(r"(\d+)\s*/\s*(20\d\d)", r["celulas"][0] if r["celulas"] else "")
    if m: IDX[(int(m[1]), int(m[2]))] = r
iso = lambda d: "-".join(reversed(d.split("/"))) if d else None
limpa = lambda s: re.sub(r"\s+", " ", s or "").strip(" .")
# código do gabinete no número do voto: identifica o diretor quando o OCR perde o nome
COD = {"MW": "Miriam Wimmer", "GABDIR1": "Miriam Wimmer", "AS": "Arthur Sabbat", "JR": "Joacil Rael", "NR": "Nairane Rabelo", "IM": "Iagê Miola", "GABDIR2": "Iagê Miola", "LC": "Lorena Coutinho", "GABDIR3": "Lorena Coutinho"}
def nomes(t):
    ach = [(m.start(), n) for n, rx in CFG["alias"].items() for m in re.finditer(rx, t, re.I)]
    ach += [(m.start(), COD[m[1]]) for m in re.finditer(r"[/-](GABDIR\d|MW|AS|JR|NR|IM|LC)(?=/)", t) if m[1] in COD]
    out = []
    for _, n in sorted(ach):
        if n not in out: out.append(n)
    return out
def num(rx, t):
    m = re.search(rx, t, re.I); return int(m[1]) if m else None
def chave(f, t):
    m = re.search(r"cd-?0*(\d+)-(20\d\d)", os.path.basename(f)) or re.search(r"ATA DE CIRCUITO DELIBERATIVO\D{0,40}?0*(\d+)\s*/\s*(20\d\d)", t, re.I)  # o nome do arquivo vale mais: a ata do 2/2024 traz «01/2024» no título
    if m: return int(m[1]), int(m[2])
    m = re.search(r"cd-?0*(\d+)", os.path.basename(f)); return (int(m[1]), 2021) if m else None
for velho in glob.glob("data/anpd/analise/ata_CD_*.analise.json"): os.remove(velho)
CONFERIDO = {(19, 2025): (2, 0)}  # placar lido na imagem do PDF em 22/12/2026 (o OCR perde o número)
feitos, avisos, vistos = [], [], {}
for f in sorted(glob.glob("data/anpd/atas/txt/*[Aa]ta*.txt")):
    bruto = open(f).read(); url = bruto.split("\n", 1)[0].replace("FONTE:", "").strip()
    t = re.sub(r"\n[^\n]*SEI [\d./-]+ ?/ pg\. \d+[^\n]*", "\n", bruto.split("\n", 1)[1]); t = re.sub(r"\s+", " ", t).replace("lagê", "Iagê")
    k = chave(f, t)
    if not k: avisos.append((f, "sem número")); continue
    r = IDX.get(k, {}); cel = r.get("celulas", [])
    datas = re.findall(r"\d{2}/\d{2}/\d{4}", t[max(t.find("Período"), 0):t.find("Decisão do Circ")]) or [c for c in cel if re.fullmatch(r"\d{2}/\d{2}/\d{4}", c)]
    ini, fim = (datas + [None, None])[:2]
    ass_em = re.search(r"assinado eletronicamente por.{0,120}? em (\d{2}/\d{2}/\d{4})", t)
    if ini and fim and iso(ini) > iso(fim) and ass_em and iso(ini) <= iso(ass_em[1]): ini, fim = fim, ini  # colunas trocadas na ata (8/2021)
    bloco = t[t.find("Votos proferidos"):] if "Votos proferidos" in t else ""
    imp = set()
    bloco = re.split(r"Documento assinado|[A-ZÀ-Ú]{4,}(?: [A-ZÀ-Ú]{2,})+ Diretora?-Presidente", bloco)[0]  # corta a assinatura
    vot = nomes(bloco)
    for m in re.finditer(r"Declaração de Impedimento|Impedid[oa]|Suspeição", bloco): imp.update(nomes(bloco[:m.start()])[-1:])
    antes = t.split("Decisão do Circuito")[0]
    cab = nomes(antes[max(antes.find("Período"), 0):]); rel = cab[0] if cab else None  # relatoria: 1º nome (ou código do voto) do cabeçalho; quem preside vem por último
    if rel and rel not in vot: vot.insert(0, rel)  # em 2022 a ata lista só os demais votos
    tot = num(r"Total de votos.*?(?:do|da|Relatora?\)?)\s*\)?\s*(\d+)\b", t); ac = num(r"(?<!Não )Acompanham? [oa] relatora? (\d+)", t); na = num(r"Não acompanham? [oa] relatora? (\d+)", t)
    if k in CONFERIDO: ac, na = CONFERIDO[k]
    fer = set()
    for m in re.finditer(r"\b(?:de|em) f[ée]rias|Não votou", bloco): fer.update(nomes(bloco[:m.start()])[-1:])
    aus = len(imp) + len(fer); inferido = False
    if ac is None or na is None:  # número perdido no OCR: só completa se a conta fecha com os nomes listados
        z = re.search(r"Não acompanha [oa] relatora? \[[0O8E] ?", t)
        if ac is not None and ac == len(vot) - aus - 1: na, inferido = 0, True
        elif z and ac is None and vot: ac, na, inferido = len(vot) - aus - 1, 0, True
    levar = re.search(r"Levar à Reunião Deliberativa:? ?(Sim|Não|\d)", t); levar = levar and levar[1] not in ("Não", "0")
    ass = limpa(cel[1]) if len(cel) > 1 else limpa((re.search(r"Assunto (.*?) Diretor", t) or [0, ""])[1])
    pr = re.search(r"Processo nº:? ?([\d.]+/\d{4}-\d\d)", t); it = re.search(r"Interessad[oa]\(?s?\)?:? (.{2,120}?) (?:Período|Natureza|Circuito)", t)
    if ac is not None and na == 0 and ac == len(vot) - aus: ac -= 1  # algumas atas de 2021 contam o relator entre os que acompanham
    if ac is None or len(vot) - aus != ac + (na or 0) + 1: avisos.append((f"{k[0]}/{k[1]}", f"placar {ac}/{na} × nomes {len(vot)}"))
    votos = []
    for n in vot:
        if n in fer: v = "não votou (férias, segundo a ata)"
        elif n in imp: v = "impedido (segundo a ata)"
        elif n == rel: v = "relator, voto aprovado (segundo a ata)" if not levar else "relator"
        elif na == 0: v = "acompanha o relator (segundo a ata)"
        else: v = "voto não captado (a ata não diz quem divergiu)"
        votos.append({"diretor": n, "voto": v, "ts": None, "justificativa": None, "confianca": "ata"})
    res = "levado à reunião deliberativa" if levar else "aprovado por unanimidade" if na == 0 else "aprovado por maioria" if na and ac is not None and ac + 1 > na else "resultado não captado na ata"
    vid = f"ata_CD_{k[1]}_{k[0]:02d}"
    out = {"meta": {"video_id": vid, "fonte": "ata oficial (sem vídeo)", "url": url, "ata": ["CD", *k], "versao_esquema": 1},
           "reuniao": {"numero": f"Circuito Deliberativo {k[0]}/{k[1]}", "data": iso(fim or ini), "formato": "circuito deliberativo eletrônico (sem vídeo)", "presidente_da_sessao": None,
                       "diretores_presentes": [n for n in vot if n not in fer], "ausentes": sorted(fer), "observacoes": [f"aberto em {ini}, encerrado em {fim}", "dados da ata oficial; sem trecho literal nem minuto"]},
           "itens": [{"id": f"CD {k[0]}/{k[1]}", "ts": None, "processo": pr[1] if pr else None, "interessado": limpa(it[1]) if it else None, "assunto": ass or "(ata sem assunto lido)", "tema": [ass[:300]],
                      "relator": rel, "resultado": res, "resumo_voto": f"Placar da ata: relator + {ac} acompanham, {na} não acompanham." + (" Parte do placar completada pelos nomes listados (ata em imagem)." if inferido else ""), "votos": votos}],
           "retirados": [], "limites_da_analise": ["Fonte única: ata oficial do circuito deliberativo. Temas não classificados; razões do voto não resumidas (documento «votos» ao lado da ata)."]}
    json.dump(out, open(f"data/anpd/analise/{vid}.analise.json", "w"), ensure_ascii=False, indent=1)
    if vid in vistos: avisos.append((f, "mesmo número de", vistos[vid]))
    vistos[vid] = f; feitos.append((k, len(vot), ac, na, res, rel, iso(fim or ini)))
print(len(feitos), "circuitos gravados;", len(avisos), "a conferir")
for a in avisos: print("  ", *a)
if __name__ == "__main__":
    import collections
    print("votantes por circuito:", dict(collections.Counter((k[1], n) for k, n, *_ in feitos)))
    print("com divergência ou levados à reunião:", [x for x in feitos if x[3] or "levado" in x[4] or "não captado" in x[4]])
    print("sem data/relator:", [x[0] for x in feitos if not x[5] or not x[6]])
