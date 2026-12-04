"""Alerta pré-pauta (produto D) do pacote «cliente completo» (docs/PACOTE_CLIENTE_SPEC.md): 1 a 2 páginas no padrão do dossiê (design.py), sem capa.
  página 1  item do cliente na pauta publicada (relator, situação), caixa «O que observar» (máx. 5), como cada diretor votou em casos parecidos (n, link no minuto)
            e previsão rotulada «inferência» com backtest.
  página 2  cobertura (legenda visual) e fontes.
Sem pauta publicada com item do cliente, o alerta diz isso com a data («pauta de <reunião> sem item do cliente»), mostra a próxima reunião do calendário oficial e os temas
do cliente que historicamente chegam à pauta (n, última vez, resultado), sem inventar item; os casos mostrados aí são «referência» do tema, nunca item da pauta.
Uso: python3 pipeline/alerta_pauta.py <pasta> [--agencia <ag>]      (<pasta>/empresa.json; interface do pacote_demo.sh)
Saída: <pasta>/alerta_<ag>_<AAAA-MM-DD da reunião de referência>.pdf e .html (fora do git).
Reaproveita os componentes já aprovados de pipeline/agenda_comparativa.py (recorte, papel da entidade, precedentes, estatística por diretor, backtest, cobertura) para os números
do alerta e do Doc 3 saírem da mesma regra. Agnóstico de agência: nome, setor e foto vêm de design.NOME_AG/SETOR_AG e do empresa.json; nenhum número fixo: tudo vem da base.
Pautas e calendário lidos com tolerância (arquivo ou campo ausente vira «não localizado em <fonte> até <data>»). Rótulos de desfecho só por desfecho.rotulo_item.
Ganchos de teste: AGENDA_HOJE=AAAA-MM-DD, AGENDA_PAUTAS_DIR=<pasta> (os mesmos do agenda_comparativa.py)."""
import sys, os, re, json, glob, datetime, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as d
import agenda_comparativa as AC
import desfecho as DF, mapa_tema, prazos

E = d.E
fmtd, fmtdm, mm_aaaa, plural, corte, nomed, canon, sess, rot, W = AC.fmtd, AC.fmtdm, AC.mm_aaaa, AC.plural, AC.corte, AC.nomed, AC.canon, AC.sess, AC.rot, AC.W
MAX_NOTAS = 5


def _css():
    AC._css()
    d.CSS += f"""
.al3{{display:grid;grid-template-columns:1.45fr 1fr;gap:.3in;align-items:start}}.al3>div>h3.sm{{margin-top:.04in}}.al3 .nbx{{margin:0}}
.alp{{display:grid;grid-template-columns:repeat(3,1fr);gap:.25in;margin:.04in 0 .02in}}.alp div{{border-top:2px solid {d.LILAS};padding:.04in 0}}.alp b{{font-size:14pt;font-weight:300;color:{d.AZUL};display:block;line-height:1.05}}.alp span{{font-size:10.5pt;line-height:1.3;display:block}}
.al3 ul.arr{{font-size:10.5pt;line-height:1.35}}.al3 ul.arr li{{margin-bottom:.03in}}
"""


def _url(txt):
    m = re.search(r"https?://[^\s)]+", txt or "")
    return m.group(0).rstrip(".,;") if m else ""


def escolhe_pauta(cal_fut_datas):
    """Pautas publicadas (com itens) em ordem de preferência: a da próxima reunião a ocorrer (a mais próxima a partir de hoje) e, depois, as já realizadas da mais recente à mais antiga."""
    hoje = AC.HOJE.isoformat()
    com = [p for p in AC.PAUTAS if p.get("itens") and re.match(r"\d{4}-\d\d-\d\d", str(p.get("data") or ""))]
    fut = sorted([p for p in com if str(p["data"])[:10] >= hoje], key=lambda p: (str(p["data"])[:10], str(p.get("reuniao"))))
    pas = sorted([p for p in com if str(p["data"])[:10] < hoje], key=lambda p: (str(p["data"])[:10], str(p.get("reuniao"))), reverse=True)
    return fut + pas


def reuniao_cal(p):
    """Entrada do calendário oficial da mesma data/número (ou uma entrada mínima montada da própria pauta)."""
    for x in AC.CAL:
        if x["data"] == str(p["data"])[:10] and (str(x.get("reuniao") or "") == str(p.get("reuniao") or "") or not x["_circ"]): return x
    return dict(p, data=str(p["data"])[:10], _circ=False)


def itens_cliente(p):
    its = []
    for k, it in enumerate(AC.itens_pauta(p)):
        it["_k"] = k; it["_papel"] = AC.papel(it["interessado"], it["assunto"])
        if str(it["item"]) in [str(x) for x in AC.EMP.get("itens_acompanhar", [])] and it["_papel"] not in AC.NO_RECORTE: it["_papel"] = "parte"
        its.append(it)
    return its


def situacao_pauta(it, p, its_base):
    """Item de pauta já realizada: resultado no vídeo (base) pelo número do processo; futura: «em pauta»."""
    if str(p["data"])[:10] >= AC.HOJE.isoformat(): return "em pauta (reunião ainda não realizada)"
    k = prazos.chave(it["processo"]) if it["processo"] else None
    for i in AC.itens_do_dia(its_base, str(p["data"])[:10]):
        if k and prazos.chave(i["processo"]) == k:
            r, _ = rot(i)
            return f'{E(r)} <a href="{AC.link_item(i)}">▶</a>'
    if AC.na_base(str(p["data"])[:10]): return "reunião na base; item não localizado no vídeo"
    return f"reunião ainda sem registro na base (até {fmtd(AC.ULT)})"


def matriz(precs, st, rel_foco, com_grupo=True):
    """Casos parecidos (mais recentes primeiro) × diretores de hoje; última linha: estimativa de acompanhar o relator (inferência, com n)."""
    cols = AC.BOARD
    def cab(n):
        m = next((x for x in AC.MAND if x["diretor"] == n and (x.get("fim_legal") or x.get("fim") or "9") >= AC.HOJE.isoformat()), {})
        cargo = re.sub(r"\s*\([^)]*\)|;.*", "", m.get("cargo") or "")
        return f'<th>{E(n)}' + ("" if "substitut" in (n + cargo).lower() else f"<small>{E(cargo)}</small>") + "</th>"
    corpo = ""; n_prec = 0
    for fo, ps in precs:
        ps = sorted(ps, key=lambda x: (x[0]["data"][:10], x[0]["id"]), reverse=True)
        if not ps: continue
        n_prec += len(ps)
        n_s = sum(1 for _, t in ps if t == "setorial")
        if com_grupo: corpo += f'<tr class="gh"><td colspan="{len(cols) + 3}">Para {E(fo["rot"])}: {E(corte(fo["txt"], 70))} ({plural(len(ps), "caso semelhante", "casos semelhantes")}' + (f"; {n_s} precedente setorial: mesmo tema, outra parte" if n_s else "") + ")</td></tr>"
        for i, tipo in ps:
            r, k = rot(i)
            vs = {v["diretor"]: v for v in AC.VOT_ITEM.get(i["id"], [])}
            cel = ""
            for n in cols:
                v = vs.get(n); lb = AC.voto_lbl(v) if v else "—"
                cls = " r" if v and v["b"] == "relatou" else (" x" if v and (v["b"] == "divergiu" or v["rel_vencida"]) else "")
                cel += f'<td class="v{cls}">{E(lb)}</td>'
            rel = canon(i["relator"] or "") or (i["relator"] or "").strip(" ,;") or "não identificado"
            corpo += (f'<tr><td><b>{fmtd(i["data"])}</b> · {E(sess(i))}, item {E(str(i["item"])[:12])} <a href="{AC.link_item(i)}">▶</a><span class="mt">{E(corte(AC.limpa(i["assunto"]), AC.cap(33, 9.5)))}'
                      + (" · precedente setorial" if tipo == "setorial" else "") + f'</span></td><td>{E(r)}</td><td style="font-size:9.5pt">{E(nomed(rel) if rel != "não identificado" else rel)}</td>{cel}</tr>')
    est = ""
    for n in cols:
        s = st.get(n)
        if n == rel_foco: est += '<td class="v r">relator(a)</td>'; continue
        if not s or not s["base_pos"]: est += f'<td class="v">{AC.PRIOR:.0%}<span class="mt">sem voto no tema (n=0)</span></td>'; continue
        est += f'<td class="v">{100 * s["p"]:.0f}%<span class="mt">n={s["base_pos"]}{"; amostra insuficiente" if s["base_pos"] < 5 else ""}</span></td>'
    corpo += f'<tr class="gh"><td colspan="{len(cols) + 3}">Estimativa de acompanhar o relator no tema <span class="est2">inferência</span></td></tr><tr><td colspan="3" style="font-size:9.5pt">3 anos até {fmtd(AC.ULT)}; (acompanhou + {AC.PESO} × {AC.PRIOR:.2f}) ÷ (decididos + {AC.PESO})</td>{est}</tr>' if st else ""
    cab_h = f'<tr><th style="width:30%">Caso (data, sessão, item e assunto)</th><th style="width:10%">Resultado</th><th style="width:15%">Relator(a)</th>{"".join(cab(n) for n in cols)}</tr>'
    return f'<table class="vm">{cab_h}{corpo}</table>', n_prec


def main(P):
    P = P.rstrip("/")
    AC._init(P); _css()
    if _arg('--agencia') and _arg('--agencia') != AC.AG: print(f"aviso: --agencia {_arg('--agencia')} difere de empresa.json ({AC.AG}); vale o empresa.json", file=sys.stderr)
    HOJE = AC.HOJE; hoje = HOJE.isoformat(); AG = AC.AG; NAG = AC.NAG; EMP = AC.EMP; NOME = AC.NOME_EMP; ULT = AC.ULT
    its = AC.recorte(); ids_rec = {i["id"] for i in its}
    AC.TEMA_REC = [t for t, _ in collections.Counter(t for i in its for t in AC.ITEM_TEMAS.get(i["id"], [])[:1] if not AC.PROC.search(t)).most_common(1)]
    fut = [x for x in AC.CAL if x["data"] >= hoje and not x["_circ"]]
    PX = fut[0] if fut else None
    cands = escolhe_pauta(None)
    # pauta com item do cliente (primeira na ordem de preferência); senão a preferida, dita «sem item do cliente»
    PA = ITP = None; ref = None
    if cands:  # só a pauta publicada mais relevante (próxima a ocorrer ou, sem futura, a mais recente): item velho de pauta antiga não vira alerta
        ii = itens_cliente(cands[0])
        if any(x["_papel"] in AC.NO_RECORTE for x in ii): PA, ITP = cands[0], ii
        else: ref = cands[0]; ITP_ref = ii
    cli = sorted([x for x in (ITP or []) if x["_papel"] in AC.NO_RECORTE], key=lambda x: x["_k"]) if PA else []
    P_REF = PA or ref                      # pauta de referência do texto (None = nenhuma publicada/legível)
    X_REF = reuniao_cal(P_REF) if P_REF else PX
    rotulo = AC.rotulo_reuniao(X_REF) if X_REF else "reunião"
    # itens do recorte parados (vista, retirada, adiamento) sem decisão posterior
    lim_j = (HOJE - datetime.timedelta(days=AC.JANELA_ABERTO * 365)).isoformat()
    pk = [p for p in AC.parados(its) if p["i"]["data"][:10] >= lim_j]
    # matérias em foco: itens do cliente na pauta; sem eles, referência do tema (parados e decisões mais recentes), rotulada como tal
    focos = []
    for it in cli[:2]:
        focos.append({"kind": "pauta", "txt": it["assunto"], "rot": f"item {it['item']} da pauta de {fmtdm(PA['data'])}", "relator": canon(it["relator"]) or it["relator"], "item": None, "proc": it["processo"]})
    if not focos:
        for p in pk[:1]:
            i = p["i"]
            focos.append({"kind": "aberto", "txt": AC.limpa(i["assunto"]), "rot": f"o item parado de {fmtdm(i['data'])}/{i['data'][2:4]} ({sess(i)}, item {str(i['item'])[:10]})", "relator": canon(i["relator"] or "") or (i["relator"] or "").strip(" ,;"), "item": i, "proc": i["processo"]})
        for i in sorted([x for x in its if DF.eh_decisao(x["resultado"])], key=lambda x: (x["data"], x["id"]), reverse=True):
            if len(focos) >= 1: break
            focos.append({"kind": "recente", "txt": AC.limpa(i["assunto"]), "rot": f"a decisão mais recente do recorte ({fmtdm(i['data'])}/{i['data'][2:4]}, {sess(i)})", "relator": canon(i["relator"] or "") or (i["relator"] or "").strip(" ,;"), "item": i, "proc": i["processo"]})
    n_por = 3 if (len(focos) <= 1 and cli) else 2  # layout: 1 página
    precs = [(f_, AC.precedentes(f_, ids_rec, n=n_por)) for f_ in focos]
    ct = collections.Counter()
    for f_, pr in precs:
        for t in AC.temas_do_foco(f_, pr): ct[t] += 1
    if not ct: ct.update(AC.TEMA_REC)
    temas = [t for t, _ in ct.most_common(1)]
    desde3 = (AC.dt(ULT) - datetime.timedelta(days=3 * 365)).isoformat()
    st = AC.stats(temas, desde3, ULT) if temas else {}
    teste = (f"{int(ULT[:4]) - 1}-01-01", ULT)
    bt = AC.backtest(temas, *teste) if temas else (0, 0, 0)
    rel0 = (focos[0]["relator"] if focos else None)
    rel0 = rel0 if rel0 in AC.BOARD else None
    pu, pdv, nv = AC.previsao_item(rel0, st) if st else (None, None, 0)
    nome_t = " e ".join(AC.rtema(t) for t in temas) or "tema do cliente"
    FONTE_CAL = AC.FONTE_CAL; COLETA = AC.COLETA or HOJE

    # ---------------------------------------------------------------- notas «O que observar» (máx. 5, por urgência)
    notas = []
    if X_REF and X_REF["data"] >= hoje:
        tx, tv = AC.transmissao(X_REF)
        notas.append((X_REF["data"], f"<b>{fmtd(X_REF['data'])}</b> · {E(rotulo)} ({E(re.split(r' (?:no|na|em|por|com) ', str(X_REF.get('formato') or 'formato não informado'))[0])}; {E(tx)})." + (" Sem transmissão: o resultado só aparece na ata." if tv is False else " Transmitida: o resultado vem com link no minuto no dia seguinte.")))
    elif not AC.CAL or all(x["data"] < hoje for x in AC.CAL):
        notas.append(("9", f"Próxima reunião oficial: não localizada em {E(FONTE_CAL)} até {fmtd(COLETA)}; o calendário é recoletado todo dia 1 e quando a agência publica pauta."))
    for it in cli[:3]:
        rel = canon(it["relator"]) or it["relator"]
        m = next((x for x in AC.MAND if rel and x["diretor"] == rel), None)
        fim = str((m or {}).get("saida") or (m or {}).get("fim_real") or (m or {}).get("fim_legal") or "")[:10]
        if m and fim and fim < hoje: notas.append((fim, f"O relator do item {E(str(it['item']))}, {E(nomed(rel))}, já não integra a diretoria (mandato até {fmtd(fim)}); o item pode mudar de relator."))
        elif m and fim and fim <= (HOJE + datetime.timedelta(days=120)).isoformat() and not str(m.get("situacao") or "").startswith("substitut"):
            notas.append((fim, f"O mandato do relator do item {E(str(it['item']))} ({E(rel)}) termina em <b>{fmtd(fim)}</b>."))
        elif m and "substitut" in (str(m.get("situacao") or "") + str(m.get("cargo") or "")).lower():
            notas.append(("8", f"O relator do item {E(str(it['item']))} ({E(nomed(rel))}) é substituto(a) em exercício."))
        if it.get("obs"): notas.append(("7", f"Item {E(str(it['item']))}: {E(corte(it['obs'], 150))}"))
    if pdv is not None and cli:
        notas.append(("6", f"Inferência: chance de pelo menos um voto divergente no item {E(str(cli[0]['item']))} de <b>{100 * pdv:.0f}%</b> (tema «{E(nome_t)}»; teste da regra: {bt[0]} de {bt[1]} acertos{', n baixo' if bt[1] < 20 else ''})."))
    if pk:
        na = [p for p in pk if ITP and any((prazos.chave(x["processo"]) and prazos.chave(x["processo"]) == prazos.chave(p["i"]["processo"])) or AC.RG.mesma_materia(p["i"], {"assunto": x["assunto"], "processo": x["processo"], "interessado": x["interessado"]}) for x in ITP)]
        notas.append(("9", f"{plural(len(pk), 'item do recorte está', 'itens do recorte estão')} sem decisão posterior na base (vista, retirada ou adiamento); " + (f"{len(na)} já aparece{'m' if len(na) != 1 else ''} nesta pauta." if na else ("nenhum aparece nesta pauta." if P_REF else "a pauta que dirá se voltam ainda não foi localizada."))))
    sem_reg = [x for x in AC.CAL if hoje > x["data"] > ULT and not x["_circ"] and not AC.na_base(x["data"])]
    if sem_reg: notas.append((sem_reg[0]["data"], f"A base vai até {fmtd(ULT)}: {plural(len(sem_reg), 'reunião oficial já realizada', 'reuniões oficiais já realizadas')} depois disso ({', '.join(fmtdm(x['data']) for x in sem_reg[:3])}) ainda sem registro na base."))
    notas.sort(key=lambda x: x[0])
    notas = [("", "", t) for _, t in notas[:MAX_NOTAS]]

    # ---------------------------------------------------------------- página 1
    pub = f" em {fmtd(P_REF['pauta_publicada_em'])}" if P_REF and P_REF.get("pauta_publicada_em") else ""
    lk = f' · <a href="{P_REF["pauta"]}">pauta oficial</a>' if P_REF and P_REF.get("pauta") else ""
    prox_txt = ""
    if PX and not (P_REF and str(P_REF["data"])[:10] == PX["data"]):
        tx, tv = AC.transmissao(PX)
        prox_txt = f'<div class="pst"><b>Próxima reunião: {fmtd(PX["data"])}</b><span>{E(AC.rotulo_reuniao(PX))}, {E(re.split(r" (?:no|na|em|por|com) ", str(PX.get("formato") or "formato não informado"))[0])}; {E(tx)}{"; resultado só na ata" if tv is False else ""}</span></div>'
    if PA:
        status = f'<div class="pst"><b>Pauta de {E(rotulo)}, {fmtd(PA["data"])}</b><span>publicada{pub}, {plural(len(ITP), "item", "itens")}, {len(cli)} do recorte do cliente{lk}</span></div>'
        rows = []
        for it in cli[:3]:
            rel = canon(it["relator"]) or it["relator"].strip() or "—"
            quem = {"parte": f"{NOME} é parte", "nomeada": f"{NOME} nomeada", "par": "par: " + (AC.par_do_setor(it["interessado"], it["assunto"]) or "setor"), "setor": "item do setor"}[it["_papel"]]
            rows.append([f"<b>{E(it['item'])}</b>", E(it["processo"]) or "—", W(nomed(rel)), W(corte(it["assunto"], 110)), E(quem), situacao_pauta(it, PA, AC.ALL)])
        resto = len(cli) - len(rows)
        esq = d.tabela(["Item", "Processo", "Relator(a)", "Assunto", "Papel", "Situação"], rows, ["5%", "17%", "15%", "35%", "13%", "15%"]).replace('class="tt"', 'class="tt cmp"')
        esq += f'<p style="font-size:10pt;margin:0">+ {plural(resto, "item do cliente", "itens do cliente")} na pauta não mostrados (pauta completa no link).</p>' if resto > 0 else ""
    else:
        if ref:
            status = f'<div class="pst"><b>Pauta de {E(rotulo)}, {fmtd(ref["data"])}</b><span>sem item do cliente: {plural(len(ITP_ref), "item", "itens")} na pauta, nenhum no recorte{lk}</span></div>'
        elif PX:
            status = f'<div class="pst"><b>Pauta de {E(AC.rotulo_reuniao(PX))}, {fmtd(PX["data"])}</b><span>não localizada em {E(FONTE_CAL)} até {fmtd(COLETA)}; o alerta com os itens sai quando ela for publicada</span></div>'
        else:
            status = f'<div class="pst"><b>Pauta</b><span>sem reunião futura nem pauta publicada localizadas em {E(FONTE_CAL)} até {fmtd(COLETA)}</span></div>'
        # temas do cliente que historicamente chegam à pauta (n, última vez, resultado), sem inventar item
        lim3 = (HOJE - datetime.timedelta(days=3 * 365)).isoformat()
        por_t = collections.defaultdict(list)
        for i in its:
            if i["data"][:10] < lim3 or d.eh_bloco(i): continue
            t = next((x for x in AC.ITEM_TEMAS.get(i["id"], []) if not AC.PROC.search(x)), None)
            if t: por_t[t].append(i)
        rows = []
        for t, ls in sorted(por_t.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:4]:
            u = max(ls, key=lambda x: (x["data"], x["id"])); r, _ = rot(u)
            rows.append([W(AC.rtema(t)), f"{len(ls)}", f"<b>{fmtd(u['data'])}</b> · {E(sess(u))}, item {E(str(u['item'])[:10])}", f'{E(r)} <a href="{AC.link_item(u)}">▶</a>'])
        n3 = sum(len(v) for v in por_t.values())
        if rows:
            esq = (f'<h3 class="sm">Temas do cliente que historicamente chegam à pauta (últimos 3 anos, n={n3}{"; n baixo" if n3 < 20 else ""})</h3>'
                   + d.tabela(["Tema", "Itens", "Última vez na pauta", "Resultado"], rows, ["34%", "9%", "33%", "24%"]).replace('class="tt"', 'class="tt cmp"'))
        else:
            esq = f'<p>Nenhum item do recorte nos últimos 3 anos na base até {fmtd(ULT)}: não há tema do cliente com histórico de pauta para mostrar.</p>'
    topo = f'<div class="al3"><div>{esq}</div><div>{d.notas_box(notas)}</div></div>'
    mat, n_prec = matriz(precs, st, rel0, len(focos) > 1) if precs else ("", 0)
    if n_prec:
        ref_txt = "" if (PA and cli) else ' <span class="est2">referência do tema, não é item da pauta</span>'
        if pdv is None: pv = ""
        elif bt[1]:
            pv = (f'<div class="pst"><b>Previsão <span class="est2">inferência</span></b><span>chance de ao menos um voto divergente{" no item " + E(str(cli[0]["item"])) if PA and cli else " num caso do tema"}: <b>{100 * pdv:.0f}%</b> ({nv} diretor(es) de hoje). '
                  f'Backtest: <b>{bt[0]} de {bt[1]}</b> acertos da regra «unânime se a estimativa conjunta passa de 50%», {mm_aaaa(teste[0])} a {mm_aaaa(teste[1])}{" (n baixo)" if bt[1] < 20 else ""}. Tema: {E(nome_t)}.</span></div>')
        else:
            pv = f'<div class="pst"><b>Previsão <span class="est2">inferência</span></b><span>backtest com n insuficiente (nenhuma decisão do tema com relator e votos entre {mm_aaaa(teste[0])} e {mm_aaaa(teste[1])}): sem previsão numérica.</span></div>'
        corpo = status + prox_txt + topo + f'<h3 class="sm">Como cada diretor votou em casos parecidos (mais recentes primeiro){ref_txt}</h3>{mat}{pv}'
    else:
        corpo = status + prox_txt + topo + f'<p>Casos parecidos: nenhum caso decidido com ligação de tema e de entidade localizado na base até {fmtd(ULT)}.</p>'
    if PA and cli:
        tit = f"Alerta pré-pauta: {plural(len(cli), 'item do cliente', 'itens do cliente')} na pauta de {fmtdm(PA['data'])}/{PA['data'][2:4]} ({rotulo})"
    elif ref:
        tit = f"Alerta pré-pauta: pauta de {fmtdm(ref['data'])}/{ref['data'][2:4]} ({rotulo}) sem item do cliente"
    else:
        tit = "Alerta pré-pauta: pauta ainda não localizada" + (f"; próxima reunião em {fmtd(PX['data'])}" if PX else "")
    rod = (f"Recorte: {E(corte(EMP.get('recorte_rotulo') or 'entidade como parte', 90))}. Só a pauta oficial define o que será votado. «—» = não votou ou ainda não era diretor; lilás = divergência ou voto vencido. "
           f"Base até a reunião de {fmtd(ULT)}. Emitido em {HOJE:%d/%m/%Y}.")
    S = [d.tecnica("01 · Alerta", tit, corpo, AG, rod, logo_cliente=EMP.get("logo"))]

    # ---------------------------------------------------------------- página 2: cobertura e fontes
    nv_, na_, nt_, ns_ = AC._videos()
    leg = d.legenda_visual((nv_, f"vídeos de diretoria no canal desde {AC.DESDE_TXT}"), [(na_, "analisados, item a item"), (nt_, "com texto, ainda sem análise"), (ns_, "sem texto (sem legenda ou aguardando transcrição do áudio)")],
                           [f"{AC._n_sessoes()} sessões (datas distintas) de {AC.DESDE_TXT} a {mm_aaaa(ULT)}", "atualizado até " + fmtd(ULT), ("n baixo: " + plural(len(its), "item", "itens") + " no recorte") if len(its) < 20 else f"{len(its)} itens no recorte"])
    q = (AC.QL.resumo(AG) or "taxa da conferência cega não disponível para esta agência").replace("**", "").replace("→ ", "")
    lac = "".join(f"<li><b>{a} parcial:</b> a agência publicou ≈{v['por_data']:.0f} clipes por data (um por item) e {v['n_sem']} ainda não foram lidos; os itens de {a} estão subcontados.</li>" for a, v in AC.LAC.items())
    falta = [f"<li><b>Base:</b> de {fmtd(AC.INI_BASE)} a {fmtd(ULT)}; nada fora desse intervalo está nestas contagens.</li>"]
    sem_all = [x for x in AC.CAL if x["data"] < hoje and not x["_circ"] and not AC.na_base(x["data"])]
    if sem_all: falta.append(f"<li><b>Reuniões do calendário oficial já realizadas e sem registro na base:</b> {', '.join(fmtdm(x['data']) + ' (' + E(AC.rotulo_reuniao(x)) + ')' for x in sem_all[:4])}{'…' if len(sem_all) > 4 else ''}. Ficam fora das contagens até a legenda ser lida.</li>")
    if not AC.CAL: falta.append(f"<li><b>Calendário oficial:</b> não localizado em {E(FONTE_CAL)} até {fmtd(COLETA)}.</li>")
    else:
        uc = max(x["data"] for x in AC.CAL)
        falta.append(f"<li><b>Calendário oficial:</b> {len(AC.CAL)} datas de {fmtd(min(x['data'] for x in AC.CAL))} a {fmtd(uc)} ({E(FONTE_CAL)}, coleta de {fmtd(COLETA)})" + (f"; depois de {fmtd(uc)}: não localizado até {fmtd(COLETA)}." if uc < (HOJE + datetime.timedelta(days=45)).isoformat() else ".") + "</li>")
    npa = sum(1 for p in AC.PAUTAS if p.get("itens"))
    falta.append(f"<li><b>Pauta:</b> " + (f"a de {fmtd(PA['data'])} foi lida e tem item do cliente" if PA else (f"a de {fmtd(ref['data'])} foi lida e não tem item do cliente" if ref else f"nenhuma pauta publicada localizada em {E(FONTE_CAL)} até {fmtd(COLETA)}")) + f"; {plural(npa, 'pauta lida', 'pautas lidas')} no total.</li>")
    falta.append(f"<li><b>Fora da base:</b> circuitos deliberativos, itens sigilosos e votos escritos (SEI) não estão nos vídeos.</li>")
    fontes = []
    if P_REF and P_REF.get("pauta"): fontes.append(f'<li>Pauta de {fmtd(P_REF["data"])}: <a href="{P_REF["pauta"]}">{E(AC.fonte_curta(P_REF["pauta"], 4))}</a></li>')
    urls = [(_url(x.get("fonte")), x) for x in AC.CAL if _url(x.get("fonte"))]
    if urls: fontes.append(f'<li>Calendário oficial: <a href="{urls[0][0]}">{E(AC.fonte_curta(urls[0][0], 4))}</a>{", coleta de " + fmtd(COLETA) if AC.COLETA else ""}</li>')
    fontes.append(f"<li>Vídeos oficiais das reuniões no canal da {E(NAG)} (cada caso traz o link no minuto).</li>")
    fontes.append("<li>Mandatos e atos de nomeação: Diário Oficial da União e Senado Federal, conforme <i>mandatos</i> da base.</li>")
    corpo2 = (leg + f'<div class="qa2"><div class="it"><b class="q">Conferência cega (amostra de itens lida por um 2º leitor)</b><p>{E(q)}. Mede a consistência entre dois leitores da mesma legenda, não a verdade absoluta.</p></div>'
              f'<div class="it"><b class="q">Previsão</b><p>Inferência, com n por diretor, backtest e rótulo; não substitui a publicação oficial nem orientação jurídica. Legenda automática: nomes e números podem estar errados.</p></div></div>'
              f'<div class="al3"><div><h3 class="sm">O que não está coberto</h3><ul class="arr">{lac}{"".join(falta)}</ul></div><div><h3 class="sm">Fontes</h3><ul class="arr fnt">{"".join(fontes)}</ul></div></div>')
    exemplo = "Exemplo com dados públicos. " if ("_prospeccao" in P or EMP.get("demo")) else ""
    S.append(d.tecnica("02 · Cobertura", "Cobertura e fontes: até onde vai a base e o que falta", corpo2, AG,
                       f"{exemplo}Recorte: {E(EMP.get('recorte_rotulo') or 'entidade como parte')}; {len(its)} itens no recorte (n). Fontes públicas: vídeos oficiais, pautas e calendário da agência.", logo_cliente=EMP.get("logo")))

    ref_nome = (P_REF["data"][:10] if P_REF else (PX["data"] if PX else hoje))
    for f in glob.glob(f"{P}/alerta_{AG}_*"):  # versões antigas do alerta saem (o pacote pega o mais recente)
        try: os.remove(f)
        except OSError: pass
    out = f"{P}/alerta_{AG}_{re.sub(r'[^0-9A-Za-z-]', '', str(ref_nome))}"
    d.documento(S, f"Alerta pré-pauta: {NOME}", out)
    print(out + ".pdf", len(S), "páginas", os.path.getsize(out + ".pdf") // 1024, "KB")
    return 0


def _arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
