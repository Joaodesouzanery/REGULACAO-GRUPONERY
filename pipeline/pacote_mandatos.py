"""Mandatos, atos do DOU e cadeiras para os documentos do pacote «cliente completo» (Doc1A diretoria e mandatos; reaproveitável por boletim, radar e dossiês).
Sem argv e sem banco: lê data/<ag>/ (mandatos.json, vacancias.json, cadeiras.json, dirigentes/) e devolve estruturas prontas.
Tolerante a campo ausente: os mandatos são atualizados por outro processo (ato_dou, ato_dou_url, ato_status, fonte_alternativa, dou_conferido).
Funções principais:
  carregar(ag)                  → dict(mand, vac, cad, dirig)
  ato_info(m)                   → {"label", "url", "conferido", "motivo", "incerto"}: ato de nomeação/designação, com link do DOU quando houver
  cadeiras(ag, hoje)            → lista de cadeiras no formato de data/antaq/cadeiras.json / design.quadro_mandatos
                                   (cadeiras.json se existir; senão construída de mandatos.json + vacancias.json)
  ex_marca(nome, mand)          → «Nome Completo (ex-diretor, AAAA–AAAA)»"""
import os, re, json, glob, datetime, unicodedata

ld = lambda p, x: json.load(open(p, encoding="utf-8")) if os.path.exists(p) else x
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()).strip("-")
DIR = lambda ag: "data" if ag == "antt" else f"data/{ag}"
_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}")


def fmtd(s, vazio="—"):
    """dd/mm/aaaa (data completa), mm/aaaa (só mês) ou aaaa."""
    s = str(s or "")
    if _ISO.match(s): return datetime.date.fromisoformat(s[:10]).strftime("%d/%m/%Y")
    if re.match(r"^\d{4}-\d{2}$", s): return f"{s[5:7]}/{s[:4]}"
    return s or vazio


def dt(s, fim=False):
    """data (ISO completa, aaaa-mm ou aaaa) → datetime.date; aaaa-mm vale o 1º dia (ou o último, se fim)."""
    s = str(s or "").strip()
    if not s or s.lower() == "none": return None
    try:
        if _ISO.match(s): return datetime.date.fromisoformat(s[:10])
        if re.match(r"^\d{4}-\d{2}$", s):
            a, m = int(s[:4]), int(s[5:7])
            if fim: return (datetime.date(a + (m == 12), m % 12 + 1, 1) - datetime.timedelta(days=1))
            return datetime.date(a, m, 1)
        if re.match(r"^\d{4}$", s): return datetime.date(int(s), 12, 31) if fim else datetime.date(int(s), 1, 1)
    except ValueError:
        return None
    return None


iso = lambda d: d.isoformat() if d else None


def carregar(ag):
    D = DIR(ag)
    dirig = {}
    for f in glob.glob(f"{D}/dirigentes/*.json"):
        try: p = json.load(open(f, encoding="utf-8"))
        except Exception: continue
        for k in (p.get("nome_chave"), p.get("diretor"), p.get("nome")):
            if k: dirig.setdefault(k, p)
    return {"mand": ld(f"{D}/mandatos.json", []), "vac": ld(f"{D}/vacancias.json", []), "cad": (ld(f"{D}/cadeiras.json", {}) or {}).get("cadeiras"), "dirig": dirig}


def eh_dg(cargo):
    c = cargo or ""
    return bool(re.search(r"\b(Geral|Presidente)\b", c)) and not re.search(r"interin|substitut", c, re.I)


def eh_sub(m):
    t = (str(m.get("situacao", "")) + " " + str(m.get("cargo", ""))).lower()
    return t.strip().startswith("substitut") or str(m.get("situacao", "")).lower().startswith("substitut") or "interin" in str(m.get("situacao", "")).lower()


def fem(m):
    return str(m.get("cargo", "")).strip().lower().startswith("diretora")


# ---------------------------------------------------------------- atos do DOU
_SEG = re.compile(r"\s*,?\s*\((?:[^()]*?)(?:segundo|conforme|DOU n[ãa]o aberto|n[ãa]o conferid)[^()]*\)|\s*,\s*segundo [^;()]*$", re.I)


def _clausula(ato):
    """Cláusula do ato do mandato ATUAL quando o texto traz vários («1º mandato: …; recondução: …» → a recondução); lista de portarias vai para fora."""
    partes = [p.strip() for p in re.split(r";(?![^()]*\))", str(ato)) if p.strip()]
    if len(partes) <= 1: return str(ato).strip()
    rec = [p for p in partes if re.search(r"recondu", p, re.I)]
    if rec: return re.sub(r"^recondu[cç][aã]o:\s*", "", rec[-1], flags=re.I).strip() + " §REC"
    return partes[0]


def _limpa_ato(t):
    """«Decreto de 28/08/2025 (DOU 29/08/2025, nº 164, Seção II, p. 2, segundo o Senado)» → «Decreto de 28/08/2025 (DOU 29/08/2025)»;
    mesma data do ato e do DOU → «Decreto de 18/04/2022 (DOU)»; vários decretos → «Decretos de A e B (DOU)»."""
    rec = "§REC" in t or bool(re.search(r",\s*recondu[cç][aã]o", t))
    t = t.replace(" §REC", "").replace("§REC", "")
    t = re.sub(r",\s*recondu[cç][aã]o", "", t)
    t = re.sub(r"\s*\((?:[^()]*?)(?:segundo|conforme|DOU n[ãa]o aberto|n[ãa]o conferid)[^()]*\)", "", t, flags=re.I) if re.match(r"^[^()]*\((?!DOU)[^()]*(?:segundo|conforme|n[ãa]o aberto|n[ãa]o conferid)", t) or re.search(r"\d{4}\s*\((?:segundo|conforme)", t) else t
    def _dou(m):
        d = re.search(r"\d{1,2}(?:-\d{1,2})?/\d{2}/\d{4}", m.group(0))
        return f"(DOU {d.group(0)})" if d else "(DOU)"
    t = re.sub(r"\(DOU[^()]*\)", _dou, t)
    t = re.sub(r",\s*segundo [^;()]*$", "", t)
    if re.match(r"^Decretos de", t):
        t = re.sub(r"\s*\(DOU[^()]*\)", "", t) + " (DOU)"
    else:
        d0 = re.match(r"^\w+ de (\d{2}/\d{2}/\d{4})", t)
        if d0: t = re.sub(r"\(DOU " + re.escape(d0.group(1)) + r"\)", "(DOU)", t)
    if rec: t = re.sub(r"^(.*?)(\s*\(DOU[^()]*\))?$", lambda m: m.group(1).rstrip() + ", recondução" + (m.group(2) or ""), t)
    t = re.sub(r"\s{2,}", " ", t).strip(" ,;")
    if t.count("(") > t.count(")"): t += ")"
    if t.count(")") > t.count("("): t = t.rstrip(")")
    return t


def ato_info(m, corte=64):
    """Ato de nomeação/designação de um mandato.
    label: «Decreto de 18/04/2022 (DOU)» | «ato a confirmar» | «ato não localizado no DOU»
    url: link do ato no DOU (ato_dou_url) ou, se o ato não foi localizado, a fonte alternativa
    incerto/motivo: asterisco do ATO (sem link do DOU, sem conferência registrada, não localizado ou citado só por fonte secundária)
    nota: pendência do fim/posse (campos verificar, pendente, confiança), separada do asterisco do ato"""
    ato = str(m.get("ato_dou") or "").strip()
    url = str(m.get("ato_dou_url") or "").strip()
    st = re.sub(r"[\s-]+", "_", unicodedata.normalize("NFKD", str(m.get("ato_status") or "")).encode("ascii", "ignore").decode().lower())
    alt = m.get("fonte_alternativa")
    alt_url = alt.get("url") if isinstance(alt, dict) else (alt[0] if isinstance(alt, list) and alt and isinstance(alt[0], str) else alt if isinstance(alt, str) else "")
    alt_url = alt_url if str(alt_url).startswith("http") else ""
    alt_txt = (alt.get("descricao") or alt.get("texto") or alt.get("fonte") or "") if isinstance(alt, dict) else (alt if isinstance(alt, str) and not alt.startswith("http") else "")
    conf = str(m.get("dou_conferido") or "")[:10]
    label, link, motivo = "", url, None
    secundaria = bool(re.search(r"segundo|n[ãa]o aberto|n[ãa]o conferid", ato, re.I))
    if "nao_localizado" in st:
        label = "ato não localizado no DOU" + (f" até {fmtd(conf)}" if conf else "")
        link = url or alt_url
        motivo = "ato não localizado no DOU" + (f"; fonte alternativa: {alt_txt}" if alt_txt else ("; fonte alternativa com link" if alt_url else ""))
    elif not ato:
        label = "ato a confirmar"
        link = alt_url or url
        motivo = "ato a confirmar no DOU"
    else:
        label = _limpa_ato(_clausula(ato))
        if len(label) > corte:
            cut = label[:corte].rsplit(" ", 1)[0].rstrip(",;:( ")
            label = cut + (")" if cut.count("(") > cut.count(")") else "")
        if url and conf and st not in ("pendente", "a_confirmar") and not secundaria:
            pass
        elif url and secundaria:
            motivo = "ato citado por fonte secundária; link do DOU sem conferência"
        elif url:
            motivo = "link do DOU sem conferência registrada"
        else:
            motivo = "DOU não conferido" + (" (ato citado por fonte secundária)" if secundaria else "")
            link = alt_url
    nota = "; ".join(x for x in (str(m.get("verificar") or ""), ("pendente: " + str(m["pendente"])) if m.get("pendente") else "") if x)
    fim_inc = bool(nota) or str(m.get("fim_tipo") or "") in ("estimado",) or str(m.get("confianca", "alta")).lower() not in ("alta", "")
    return {"label": label, "url": link, "conferido": motivo is None, "motivo": motivo, "incerto": motivo is not None, "nota": nota, "fim_incerto": fim_inc}


# ---------------------------------------------------------------- nomes e marcas
def curto(m):
    """Nome curto para quadros e linhas do tempo: «diretor» de mandatos.json; nome de uma palavra ganha o prenome («Rodolfo Saboia»)."""
    n = m.get("diretor") or m.get("nome") or ""
    if " " not in n and m.get("nome_completo") and " " in m["nome_completo"]: return f"{m['nome_completo'].split()[0]} {n}"
    return n


def anos(m):
    a = str(m.get("inicio") or "")[:4]
    b = str(m.get("saida") or m.get("fim_real") or m.get("fim") or m.get("fim_legal") or "")[:4]
    for p in m.get("periodos") or []:
        a = min(a, str(p.get("de") or "9999")[:4]) if a else str(p.get("de") or "")[:4]
    return f"{a}–{b}" if a and b else a


def ex_marca(nome, mand, completo=True):
    """«Nome Completo (ex-diretor, AAAA–AAAA)»; ex-Diretor-Geral e ex-diretora conforme o cargo."""
    ms = [x for x in mand if x.get("diretor") == nome]
    if not ms: return nome
    m = ms[-1]
    cargo = str(m.get("cargo", ""))
    conselho = bool(re.search(r"Conselh", cargo, re.I))
    papel = "ex-diretora" if cargo.startswith("Diretora") else (("ex-Presidente" if conselho else "ex-Diretor-Geral") if eh_dg(cargo) else ("ex-conselheiro" if conselho else "ex-diretor"))
    if eh_sub(m): papel = "ex-substituta" if fem(m) else "ex-substituto"
    return f"{m.get('nome_completo') or nome if completo else nome} ({papel}, {anos({**m, 'inicio': min([str(x.get('inicio') or '9999') for x in ms])})})"


# ---------------------------------------------------------------- cadeiras
def _ocupacoes(mand, vac, hoje):
    """Titulares e substitutos como ocupações (um mandato = uma ocupação), a partir de mandatos.json e dos interinos de vacancias.json."""
    tit, sub = [], []
    known = [(x.get("diretor") or "", x.get("nome_completo") or "") for x in mand]
    for m in mand:
        nome = curto(m)
        ato = ato_info(m)
        base = {"nome": nome, "nome_chave": m.get("diretor") or nome, "nome_completo": m.get("nome_completo") or m.get("diretor"), "cargo": m.get("cargo"), "ato": ato, "decreto": ato["label"],
                "a_confirmar": ato["incerto"], "fontes": [u for u in (ato["url"], m.get("fonte_url")) if u], "_m": m, "_fem": fem(m)}
        if eh_sub(m):
            per = m.get("periodos") or [{"de": m.get("inicio"), "ate": m.get("saida") or m.get("fim_real") or m.get("fim")}]
            for p in per:
                ini = dt(p.get("de")); fim = dt(p.get("ate"), fim=True)
                if not ini: continue
                tp = str(p.get("tipo") or m.get("cargo") or "")
                dg = bool(re.search(r"Geral", tp))
                rot = ("interina" if base["_fem"] else "interino") if re.search(r"interin", tp, re.I) and not re.search(r"substitut", tp, re.I) else ("substituta" if base["_fem"] else "substituto")
                sub.append({**base, "tipo": rot + (" (DG)" if dg else ""), "_dg": dg, "inicio": iso(ini), "posse": iso(ini), "fim_legal": None, "saida": iso(fim) if fim and fim < hoje else None, "ordem_mandato": None, "_ini": ini, "_fim": fim if fim and fim < hoje else None, "_obs": str(m.get("observacoes") or "")})
            ma = m.get("mandato_anterior")
            if ma and ma.get("de"):  # ex.: «Diretora substituta de 28/01/2025 a …» antes da designação atual
                sub.append({**base, "tipo": "substituta" if base["_fem"] else "substituto", "_dg": False, "inicio": iso(dt(ma["de"])), "posse": iso(dt(ma["de"])), "fim_legal": None, "saida": iso(dt(ma.get("ate"), True)) if ma.get("ate") else None,
                            "ordem_mandato": None, "_ini": dt(ma["de"]), "_fim": dt(ma.get("ate"), True) if ma.get("ate") else None, "_obs": "", "a_confirmar": True, "decreto": "ato a confirmar", "_anterior": True})
            continue
        per = [p for p in (m.get("periodos") or []) if p.get("de")]
        ini = dt(per[0]["de"]) if per else dt(m.get("inicio"))
        if not ini: continue
        fl = dt(m.get("fim_legal"), True) or (dt(m.get("fim"), True) if dt(m.get("fim"), True) and dt(m.get("fim"), True) >= hoje else None)
        sai = dt(m.get("saida")) or dt(m.get("fim_real")) or (dt(m.get("fim"), True) if m.get("fim") else None) or (fl if fl and fl < hoje else None)
        if sai and sai >= hoje: sai = None
        recond = sum(1 for p in per if re.search(r"recondu", str(p.get("tipo", "")), re.I)) or (1 if re.search(r"recondu", str(m.get("ato_dou", "")), re.I) and not per else 0)
        posse = dt(m.get("posse")) or ini
        tit.append({**base, "tipo": "titular", "_dg": eh_dg(m.get("cargo")), "inicio": iso(ini), "posse": iso(posse), "fim_legal": iso(fl), "saida": iso(sai), "ordem_mandato": (recond + 1) if recond else None,
                    "_ini": ini, "_fim": sai, "_fl": fl, "_mes": bool(m.get("fim")) and len(str(m.get("fim"))) == 7, "_mes_fim": bool(m.get("fim")) and len(str(m.get("fim"))) == 7})
        ma = m.get("mandato_anterior")
        if ma and ma.get("de") and ma.get("ate"):  # mandato anterior em outra cadeira (ex.: Diretor 2018–2022, depois Diretor-Geral)
            ini2, fim2 = dt(ma["de"]), dt(ma["ate"], True)
            tit.append({**base, "tipo": "titular", "cargo": ma.get("cargo") or "Diretor", "_dg": eh_dg(ma.get("cargo")), "inicio": iso(ini2), "posse": iso(ini2), "fim_legal": iso(fim2), "saida": iso(fim2), "ordem_mandato": None,
                        "ato": {"label": "ato a confirmar", "url": "", "conferido": False, "motivo": str(ma.get("fonte") or "ato de nomeação não conferido no DOU"), "incerto": True}, "decreto": "ato a confirmar", "a_confirmar": True,
                        "_ini": ini2, "_fim": fim2, "_fl": fim2, "_mes": False, "_anterior": True})
    # interinos citados só em vacancias.json (ex.: «Daniel Danna»), com as datas da vaga
    for v in vac:
        v0, v1 = dt(v.get("inicio")), dt(v.get("fim"), True)
        for t in re.split(r";|\s+e\s+|,", str(v.get("interinos") or "")):
            t = re.sub(r"\([^)]*\)", "", t).strip(" .")
            if not t or re.match(r"(lista|vaga|—|-|sem )", t, re.I) or len(t.split()) < 2: continue
            if any(t.lower() == k.lower() or (nc and t.lower() in nc.lower()) or (k and k.lower() in t.lower()) for k, nc in known): continue
            if not v0: continue
            sub.append({"nome": t, "nome_chave": t, "nome_completo": t, "cargo": "Diretor interino", "tipo": "interino", "_dg": False, "inicio": iso(v0), "posse": iso(v0), "fim_legal": None, "saida": iso(v1) if v1 and v1 < hoje else None, "ordem_mandato": None,
                        "ato": {"label": "ato a confirmar", "url": "", "conferido": False, "motivo": "interino citado em vacancias.json; datas = período da vaga", "incerto": True}, "decreto": "ato a confirmar", "a_confirmar": True,
                        "fontes": [], "_m": {}, "_fem": False, "_ini": v0, "_fim": v1 if v1 and v1 < hoje else None, "_obs": "", "_vac": v})
    return tit, sub


def _fl_mmdd(o):
    d = o.get("_fl")
    return (d.month, d.day) if d else None


def _aniv(a, b):
    """mesmo dia/mês do fim legal (±3 dias)? Fim só com mês vale por mês."""
    if not a or not b: return False
    da = datetime.date(2001, a[0], min(a[1], 28)); db = datetime.date(2001, b[0], min(b[1], 28))
    return abs((da - db).days) <= 3 or abs((da - db).days) >= 362


def _vagas(seat, hoje):
    """intervalos sem titular: entre titulares consecutivos e depois do último (aberto)."""
    out = []; ts = seat["tit"]
    for k, o in enumerate(ts):
        if not o["_fim"]: continue
        v0 = o["_fim"] + datetime.timedelta(days=1)
        prox = ts[k + 1] if k + 1 < len(ts) else None
        v1 = (dt(prox["posse"]) or prox["_ini"]) - datetime.timedelta(days=1) if prox else None
        if v1 is None or v1 >= v0: out.append((v0, v1))
    return out


def _nomeia(x, o):
    """x (texto de vacancias.json/observações) cita o ocupante o?"""
    x = (x or "").strip()
    return bool(x) and (x in (o["nome_chave"], o["nome_completo"], o["nome"]) or (len(x) > 5 and x in (o["nome_completo"] or "")))


def construir(ag, hoje=None, mand=None, vac=None, dirig=None):
    """Cadeiras a partir de mandatos.json + vacancias.json (agências sem cadeiras.json).
    1) titulares em ordem de início; cada novo titular entra na cadeira cujo último ocupante já saiu: vence o vínculo explícito de vacancias.json
       («fim do mandato de X» + preenchida_por), depois o aniversário do fim legal (mesmo dia/mês), depois a menor distância; Diretor-Geral só encadeia com Diretor-Geral;
       fim só com mês (aaaa-mm) que cai no mês da posse do sucessor é cortado na véspera da posse;
    2) substitutos e interinos entram na vaga (intervalo sem titular) da cadeira com maior sobreposição de datas (vínculo de vacancias.json primeiro);
       DG interino só na Diretoria-Geral."""
    hoje = hoje or datetime.date.today()
    if mand is None: c = carregar(ag); mand, vac, dirig = c["mand"], c["vac"], c["dirig"]
    vac = vac or []
    dirig = dirig or {}
    tit, sub = _ocupacoes(mand, vac, hoje)
    dia = datetime.timedelta(days=1)
    seats = []
    for o in sorted(tit, key=lambda x: (x["_ini"], not x["_dg"])):
        cands = []
        for s_ in seats:
            if s_["dg"] != o["_dg"]: continue
            u = s_["tit"][-1]
            if u["_fim"] is None: continue
            if u["_fim"] > o["_ini"] + 3 * dia and not (u.get("_mes") and (u["_fim"] - o["_ini"]).days <= 31) and not (u.get("_mes_fim") and (u["_fim"] - o["_ini"]).days <= 31): continue
            cands.append(s_)
        pick = None
        if cands:
            for v in vac:  # vínculo explícito
                m_ = re.search(r"mandato de ([^,)]+)", str(v.get("cadeira", "")))
                if m_ and _nomeia(str(v.get("preenchida_por") or ""), o):
                    pick = next((s_ for s_ in cands if _nomeia(m_.group(1), s_["tit"][-1])), None)
                    if pick: break
            if not pick:
                an = [s_ for s_ in cands if _aniv(_fl_mmdd(o), _fl_mmdd(s_["tit"][-1]))]
                if an: pick = min(an, key=lambda s_: abs((o["_ini"] - s_["tit"][-1]["_fim"]).days))
            if not pick: pick = min(cands, key=lambda s_: abs((o["_ini"] - s_["tit"][-1]["_fim"]).days))
        if pick:
            u = pick["tit"][-1]
            if u["_fim"] >= o["_ini"]:  # fim só com mês: corta na véspera da posse do sucessor
                u["_fim"] = o["_ini"] - dia; u["saida"] = iso(u["_fim"])
            pick["tit"].append(o)
        else: seats.append({"dg": o["_dg"], "tit": [o], "sub": []})
    # substitutos e interinos nas vagas
    for o in sorted(sub, key=lambda x: x["_ini"]):
        fim = o["_fim"] or hoje
        melhor = None
        v_ref = (o.get("_vac") or {}).get("cadeira", "")
        m_ref = re.search(r"mandato de ([^,)]+)", str(v_ref))
        ref_obs = re.search(r"(?:vaga de|substitu\w+ de) ([A-ZÁÉÍÓÚ][\wÀ-ú]+(?: [A-ZÁÉÍÓÚ][\wÀ-ú]+)*)", o.get("_obs", "") or str((o.get("_m") or {}).get("observacoes", "")))
        for s_ in seats:
            if s_["dg"] != o["_dg"]: continue
            ov = 0
            for v0, v1 in _vagas(s_, hoje):
                a_, b_ = max(o["_ini"], v0), min(fim, v1 or hoje)
                ov = max(ov, (b_ - a_).days + 1 if b_ >= a_ else 0)
            if ov <= 0: continue
            ocupada = any(not (x["_fim"] or hoje) < o["_ini"] and not (x["_ini"] > fim) for x in s_["sub"])
            ref = bool((m_ref and any(_nomeia(m_ref.group(1), t) for t in s_["tit"])) or (ref_obs and any(_nomeia(ref_obs.group(1), t) for t in s_["tit"])))
            chave = (ref, not ocupada, ov, -min([v0.toordinal() for v0, _ in _vagas(s_, hoje)] or [0]))
            if melhor is None or chave > melhor[0]: melhor = (chave, s_)
        if melhor:
            s_ = melhor[1]
            for v0, v1 in _vagas(s_, hoje):  # substituto sem data de saída: vai até o fim da vaga (posse do titular) quando ela já acabou
                if o["_fim"] is None and v1 and v1 < hoje and v0 <= o["_ini"] <= v1:
                    o["_fim"] = v1; o["saida"] = iso(v1); o["a_confirmar"] = True
            s_["sub"].append(o)
    # nomes das cadeiras: «Diretoria-Geral», «Diretoria GAB-II» (ANEEL), «Diretoria II (DIR 2)» (ANP)
    def _unid(s_):
        for o in reversed(s_["tit"] + sorted(s_["sub"], key=lambda x: x["_ini"])):
            u = str((dirig.get(o["nome_chave"]) or {}).get("unidade") or "")
            if u and (o["_fim"] is None or o is s_["tit"][-1]): return u
        for o in reversed(s_["tit"]):
            u = str((dirig.get(o["nome_chave"]) or {}).get("unidade") or "")
            if u: return u
        return ""
    ordem = sorted(seats, key=lambda x: (not x["dg"], _unid(x), x["tit"][0]["_ini"]))
    cad = []
    for k, s_ in enumerate(ordem):
        u = _unid(s_)
        if s_["dg"]: nome = "Diretoria-Geral"
        elif re.search(r"GAB-[IVX]+", u): nome = "Diretoria " + re.search(r"GAB-[IVX]+", u).group(0)
        elif re.match(r"Diretoria [IVX]+", u): nome = u
        else: nome = f"Diretoria {k}"
        oc = [dict(o) for o in sorted(s_["tit"] + s_["sub"], key=lambda x: (x["_ini"], x["tipo"] != "titular"))]
        vagas = _vagas(s_, hoje); aberta = next(((v0, v1) for v0, v1 in vagas if v1 is None), None)
        ult = s_["tit"][-1]
        cad.append({"cadeira": nome, "ocupantes": oc, "lista_triplice": None, "_vaga_desde": iso(aberta[0]) if aberta else None, "_ex_titular": ult["nome_chave"] if aberta else None, "_dg": s_["dg"]})
    # substituto em exercício: «cadeira sem titular desde dd/mm/aaaa» (o quadro grafa o papel ao lado do nome)
    for cdr in cad:
        if cdr["_vaga_desde"]:
            for o in cdr["ocupantes"]:
                if o["tipo"] != "titular" and not o.get("saida") and not o.get("_anterior"):
                    o["tipo_curto"] = o["tipo"]
                    o["tipo"] = f"cadeira sem titular desde {fmtd(cdr['_vaga_desde'])}"
    return cad


def _cadeiras_bruto(ag, hoje=None):
    """cadeiras.json da agência (modelo ANTAQ) com o link do ato extraído das fontes; sem o arquivo, construída de mandatos.json + vacancias.json."""
    hoje = hoje or datetime.date.today()
    c = carregar(ag)
    if c["cad"]:
        out = []
        for cd in c["cad"]:
            oc = []
            for o in cd.get("ocupantes", []):
                u = next((f for f in (o.get("fontes") or []) if str(f).startswith("http") and "in.gov.br" in str(f)), "")
                o = dict(o); o["ato"] = {"label": o.get("decreto") or "ato a confirmar", "url": u, "conferido": bool(u) and not o.get("a_confirmar"), "motivo": "ato a confirmar" if o.get("a_confirmar") or not o.get("decreto") else None, "incerto": bool(o.get("a_confirmar") or not o.get("decreto"))}
                if not o.get("decreto"): o["decreto"] = "ato a confirmar"
                oc.append(o)
            ab = next((o for o in oc if not o.get("saida") and (o.get("tipo") or "titular").lower().startswith("tit")), None)
            out.append({**cd, "ocupantes": oc, "_vaga_desde": None if ab else next((o["saida"] for o in reversed(oc) if o.get("saida") and (o.get("tipo") or "titular").lower().startswith("tit")), None), "_dg": "Geral" in cd.get("cadeira", "")})
        return out
    return construir(ag, hoje, c["mand"], c["vac"], c["dirig"])


CONSELHO = {"anatel"}

def cadeiras(ag, hoje=None):
    """Cadeiras em ORDEM FIXA e nomes padrão em todos os documentos: Diretoria-Geral, Diretoria 2, 3, 4, 5 (regra de 07/12/2026).
    O nome oficial da agência (ex.: «Diretoria GAB-II», «Diretoria I (DIR 1)») fica em `cadeira_oficial`."""
    cs = _cadeiras_bruto(ag, hoje)
    _top = lambda cd: cd.get("_dg") or "Geral" in cd.get("cadeira", "") or "Presid" in cd.get("cadeira", "")
    cs = sorted(cs, key=lambda cd: 0 if _top(cd) else 1)  # sort estável: demais mantêm a ordem
    conselho = ag in CONSELHO   # agências com Conselho Diretor (ANATEL): Presidência e Conselheiro 2…5
    n = 2
    for cd in cs:
        cd.setdefault("cadeira_oficial", cd.get("cadeira"))
        if _top(cd): cd["cadeira"] = "Presidência" if conselho else "Diretoria-Geral"
        else: cd["cadeira"] = f"{'Conselheiro' if conselho else 'Diretoria'} {n}"; n += 1
    return cs
