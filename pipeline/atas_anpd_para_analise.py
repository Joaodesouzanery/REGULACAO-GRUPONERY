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
def nomes(t):
    ach = [(m.start(), n) for n, rx in CFG["alias"].items() for m in re.finditer(rx, t, re.I)]
    out = []
    for _, n in sorted(ach):
        if n not in out: out.append(n)
    return out
def num(rx, t):
    m = re.search(rx, t, re.I); return int(m[1]) if m else None
def chave(f, t):
    m = re.search(r"ATA DE CIRCUITO DELIBERATIVO\D{0,40}?0*(\d+)\s*/\s*(20\d\d)", t, re.I) or re.search(r"cd-?0*(\d+)-(20\d\d)", os.path.basename(f))
    if m: return int(m[1]), int(m[2])
    m = re.search(r"cd-?0*(\d+)", os.path.basename(f)); return (int(m[1]), 2021) if m else None  # nomes sem ano: página de 2021
for velho in glob.glob("data/anpd/analise/ata_CD_*.analise.json"): os.remove(velho)
feitos, avisos, vistos = [], [], {}
for f in sorted(glob.glob("data/anpd/atas/txt/*ata*.txt")):
    bruto = open(f).read(); url = bruto.split("\n", 1)[0].replace("FONTE:", "").strip()
    t = re.sub(r"\n[^\n]*SEI [\d./-]+ ?/ pg\. \d+[^\n]*", "\n", bruto.split("\n", 1)[1]); t = re.sub(r"\s+", " ", t)
    k = chave(f, t)
    if not k: avisos.append((f, "sem número")); continue
    r = IDX.get(k, {}); cel = r.get("celulas", [])
    datas = re.findall(r"\d{2}/\d{2}/\d{4}", t[:t.find("Assunto")] if "Assunto" in t else "") or [c for c in cel if re.fullmatch(r"\d{2}/\d{2}/\d{4}", c)]
    ini, fim = (datas + [None, None])[:2]
    bloco = t[t.find("Votos proferidos"):] if "Votos proferidos" in t else ""
    imp = set()
    bloco = re.split(r"Documento assinado|\b[A-ZÀ-Ú]{4,} [A-ZÀ-Ú]{4,} [A-ZÀ-Ú]{4,}", bloco)[0]  # corta a assinatura
    vot = nomes(bloco)
    for m in re.finditer(r"Declaração de Impedimento|Impedid[oa]|Suspeição", bloco): imp.update(nomes(bloco[:m.start()])[-1:])
    antes = t.split("Decisão do Circuito")[0]
    mr = re.search(r"Diretor\(?a?\)? (?:Relator\(?a?\)? )?(.{5,80}?)(?:Relator|Voto)", antes[antes.find("Assunto"):]); rel = (nomes(mr[1]) or [None])[0] if mr else None
    if not rel and vot: rel = vot[0]
    tot = num(r"Total de votos.*?(?:do|da|Relatora?\)?)\s*\)?\s*(\d+)\b", t); ac = num(r"(?<!Não )Acompanham? [oa] relatora? (\d+)", t); na = num(r"Não acompanham? [oa] relatora? (\d+)", t)
    levar = re.search(r"Levar à Reunião Deliberativa\W*(Sim|Não|\d)", t); levar = levar and levar[1] not in ("Não", "0")
    ass = limpa(cel[1]) if len(cel) > 1 else limpa((re.search(r"Assunto (.*?) Diretor", t) or [0, ""])[1])
    pr = re.search(r"Processo nº:? ?([\d.]+/\d{4}-\d\d)", t); it = re.search(r"Interessad[oa]\(?s?\)?:? (.{2,120}?) (?:Período|Natureza|Circuito)", t)
    if ac is None or len(vot) - len(imp) != ac + (na or 0) + 1: avisos.append((f"{k[0]}/{k[1]}", f"placar {ac}/{na} × nomes {len(vot)}"))
    votos = []
    for n in vot:
        if n in imp: v = "impedido (segundo a ata)"
        elif n == rel: v = "relator, voto aprovado (segundo a ata)" if not levar else "relator"
        elif na == 0: v = "acompanha o relator (segundo a ata)"
        else: v = "voto não captado (a ata não diz quem divergiu)"
        votos.append({"diretor": n, "voto": v, "ts": None, "justificativa": None, "confianca": "ata"})
    res = "levado à reunião deliberativa" if levar else "aprovado por unanimidade" if na == 0 else "aprovado por maioria" if na and ac is not None and ac + 1 > na else "resultado não captado na ata"
    vid = f"ata_CD_{k[1]}_{k[0]:02d}"
    out = {"meta": {"video_id": vid, "fonte": "ata oficial (sem vídeo)", "url": url, "ata": ["CD", *k], "versao_esquema": 1},
           "reuniao": {"numero": f"Circuito Deliberativo {k[0]}/{k[1]}", "data": iso(fim or ini), "formato": "circuito deliberativo eletrônico (sem vídeo)", "presidente_da_sessao": None,
                       "diretores_presentes": vot, "ausentes": [], "observacoes": [f"aberto em {ini}, encerrado em {fim}", "dados da ata oficial; sem trecho literal nem minuto"]},
           "itens": [{"id": "1", "ts": None, "processo": pr[1] if pr else None, "interessado": limpa(it[1]) if it else None, "assunto": ass or "(ata sem assunto lido)", "tema": [ass[:300]],
                      "relator": rel, "resultado": res, "resumo_voto": f"Placar da ata: relator + {ac} acompanham, {na} não acompanham.", "votos": votos}],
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
