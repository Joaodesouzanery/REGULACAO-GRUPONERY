"""Radar de Previsibilidade Regulatória — monitoramento contínuo de um cliente (1–2 páginas + resumo para e-mail).
Quatro sinais + agenda, só FATOS com fonte (skill previsibilidade-regulatoria):
  0. Agenda: próximas reuniões e itens de pauta que tocam os temas/empresas do cliente.
  1. Retiradas de pauta e vistas nos últimos 30 dias (temas/empresas do cliente), com a frase dita na sessão + taxa do relator.
  2. Sucessão de diretoria: mandatos que vencem em 180 dias, vagas abertas e sabatinas marcadas (data/sabatinas.json).
  3. Prazo real × esperado dos processos do cliente (ou dos itens do tema sem decisão).
  4. Consultas públicas abertas no setor (data/<ag>/consultas.json, coletado no Mac).
Config pública (sem dado sigiloso): data/radar/<slug>.json = {nome, marca, agencias, temas:{ag: regex}, empresas:{ag: regex}, processos:{ag:[nº]}, emails}
Uso: python3 pipeline/radar.py <slug> [--novidades]   (--novidades: imprime só se houver alerta; código de saída 3 = sem novidade)"""
import sys, os, re, json, datetime, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import previsao, mapa_tema, prazos, retiradas, recorte_entidade as RE_, design as d
from desfecho import desfecho_item
E = d.E; HOJE = datetime.date.today(); H = HOJE.isoformat()
CFG = json.load(open(sys.argv[1] if sys.argv[1].endswith(".json") else f"data/radar/{sys.argv[1]}.json"))  # aceita caminho de config (ex.: demo em clientes/); d.MARCA = CFG.get("marca", "nery")
fmtd = lambda s: datetime.date.fromisoformat(str(s)[:10]).strftime("%d/%m/%Y") if s and len(str(s)) >= 10 else (s or "—")
ld = lambda p, x: json.load(open(p)) if os.path.exists(p) else x
Dd = lambda ag: "data" if ag == "antt" else f"data/{ag}"
ALERTAS, BLOCOS, MD = [], [], [f"# Radar de Previsibilidade · {CFG['nome']} · {fmtd(H)}", ""]
def motivo(c, r):  # frase dita na sessão perto do minuto do item que explica a retirada/vista
    s = r["ts"]; s = sum(int(float(x)) * 60 ** k for k, x in enumerate(reversed(str(s).split(":")))) if s and re.match(r"^[\d:.]+$", str(s)) else None
    if s is None: return None
    for t_, tx in c.execute("select t, texto from trechos where video_id=? and t between ? and ? order by t", (r["video_id"], s - 60, s + 900)):
        m = re.search(r"[^.]{0,140}\b(retir|vista|diligên|sobrest|adi[ao])\w*[^.]{0,160}", tx, re.I)
        if m: return t_, m.group(0).strip()
    return None
SAB = ld("data/sabatinas.json", [])  # [{ag, nome, cargo, data, fonte}] — preenchido à mão ou pelo Mac (Senado)
_ej = CFG.get("empresa_json") or (os.path.join(os.path.dirname(sys.argv[1]), "empresa.json") if sys.argv[1].endswith(".json") else "")
EMP = json.load(open(_ej)) if _ej and os.path.exists(_ej) and json.load(open(_ej)).get("regex_entidade") else None  # recorte por entidade (regra do dossiê)
desde30 = (HOJE - datetime.timedelta(days=30)).isoformat(); ate180 = (HOJE + datetime.timedelta(days=180)).isoformat()

for ag in CFG["agencias"]:
    c = previsao.conn(ag); rx = re.compile(CFG["temas"].get(ag, "$^") + ("|" + CFG["empresas"][ag] if CFG.get("empresas", {}).get(ag) else ""), re.I)
    toca = lambda t: bool(rx.search(t or ""))
    toca_it = (lambda interessado, assunto, resumo="": RE_.da_entidade(EMP, interessado, assunto, resumo)) if EMP and ag in EMP.get("agencias", [ag]) else (lambda interessado, assunto, resumo="": toca(f"{assunto} {interessado}"))
    # 0. agenda
    cal = [x for x in ld(f"{Dd(ag)}/calendario.json", []) if x["data"] >= H][:2]
    pautas = []
    for x in cal:
        p = ld(f"{Dd(ag)}/pautas/{x['reuniao']}.json", {})
        for it in p.get("itens", []):
            if toca_it(str(it.get("interessado", "")), f'{it.get("assunto", "")} {it.get("processo", "")}'): pautas.append((x, it))
    ag_html = d.agenda_cards(cal, 2) if cal else "<p>Calendário oficial ainda não coletado para esta agência.</p>"
    if pautas:
        ALERTAS.append(f"{ag.upper()}: {len(pautas)} item(ns) do seu tema na pauta de {fmtd(pautas[0][0]['data'])}")
        ag_html += d.tabela(["Reunião", "Processo", "Interessado", "Assunto", "Relator"], [[f"{x['reuniao']}ª · {fmtd(x['data'])}", E(it.get("processo", "")), E(it.get("interessado", "")), E(it.get("assunto", "")[:120]), E(it.get("relator", ""))] for x, it in pautas])
    elif cal:
        ag_html += "<p>Pauta publicada sem item do seu tema, ou pauta ainda não publicada.</p>"
    # 1. retiradas e vistas recentes
    rec = [r for r in c.execute("select i.id, i.processo, i.assunto, i.interessado, i.resumo, i.resultado, i.relator, i.ts, r.data, r.numero, r.video_id from itens i join reunioes r on r.id=i.reuniao_id where r.data>=?", (desde30,))
           if toca_it(r["interessado"], r["assunto"], r["resumo"]) and re.match(r"\s*(retirad|pedido de vista|vista|sobrestad|adiad)", r["resultado"] or "", re.I)]
    rec = RE_.dedup(rec)
    lin, med = retiradas.por_diretor(ag); taxa = {a: (n, t, x) for a, n, t, x, m, v, s in lin}
    if rec: ALERTAS.append(f"{ag.upper()}: {len(rec)} retirada(s)/vista(s) no seu tema nos últimos 30 dias")
    ret_html = d.tabela(["Sessão", "Assunto", "O que aconteceu", "Relator (retiradas ÷ itens relatados)"], [[f"{fmtd(r['data'])} · {r['numero']}ª", E((r['assunto'] or '')[:120]),
                         f"{E((r['resultado'] or '')[:90])}" + ((lambda mt: f"<br><i>«{E(mt[1][:200])}»</i> <a href='{mapa_tema.link(r['video_id'], str(datetime.timedelta(seconds=int(mt[0]))))}'>▶ minuto</a>" if mt else f" <a href='{mapa_tema.link(r['video_id'], r['ts'])}'>▶ minuto</a>")(motivo(c, r))), E(r["relator"] or "—") + (f" ({taxa[r['relator']][0]} ÷ {taxa[r['relator']][1]})" if r["relator"] in taxa else "")] for r in rec]) if rec else "<p>Nenhuma retirada ou vista no seu tema nos últimos 30 dias.</p>"
    # 2. sucessão
    ms = [m for m in ld(f"{Dd(ag)}/mandatos.json", []) if m.get("situacao") == "titular" and H <= (m.get("fim_legal") or m.get("fim") or "0") <= ate180]
    vag = [v for v in ld(f"{Dd(ag)}/vacancias.json", []) if not v.get("fim")]
    sab = [s for s in SAB if s.get("ag") == ag and (s.get("data") or "") >= H]
    if sab: ALERTAS.append(f"{ag.upper()}: sabatina no Senado em " + ", ".join(f"{fmtd(s['data'])} ({s.get('nome', 'indicado')})" for s in sab))
    if ms or vag: ALERTAS.append(f"{ag.upper()}: " + ", ".join([f"mandato de {m['diretor']} vence em {fmtd(m.get('fim_legal') or m.get('fim'))}" for m in ms] + [f"cadeira vaga desde {fmtd(v.get('inicio'))} ({v.get('cadeira', '').split('(')[0].strip()}), ocupada por substituto" for v in vag]))
    suc_html = ("".join(f"<p>• Mandato de <b>{E(m['diretor'])}</b> ({E(m.get('cargo', ''))}) vence em <b>{fmtd(m.get('fim_legal') or m.get('fim'))}</b>.</p>" for m in ms)
                + "".join(f"<p>• Cadeira sem titular desde {fmtd(v.get('inicio'))} ({E(v.get('cadeira', '').replace('Diretoria (', '').rstrip(')'))})" + (f"; exercida interinamente por {E(v['interinos'])}" if v.get("interinos") else "") + f". Fonte: {E(v.get('fonte', 'vacancias.json'))}.</p>" for v in vag)
                + "".join(f"<p>• Sabatina no Senado: <b>{E(s.get('nome', ''))}</b> em {fmtd(s['data'])} (<a href='{s.get('fonte', '')}'>fonte</a>).</p>" for s in sab)) or "<p>Nenhum mandato vencendo em 180 dias e nenhuma vaga aberta.</p>"
    # 3. prazo real × esperado
    DUR = prazos.duracoes(ag); procs = [prazos.chave(p) for p in CFG.get("processos", {}).get(ag, [])]
    alvo = [k for k in procs if k in DUR] if procs else []
    if not procs:
        _, AP = prazos.aparicoes(ag)
        ENTK = {prazos.chave(i["processo"]) for i in RE_.itens(c, EMP)} if EMP else None
        alvo = [k for k, v in DUR.items() if not v[3] and (k in ENTK if ENTK is not None else any(toca(f"{x['assunto']}") for x in AP[k])) and v[0] < 3 * 365]
    pr_rows = []
    for k in alvo[:6]:
        dias, tema, n, dec = DUR[k]; e = prazos.estatistica(DUR, tema)
        if not e: continue
        acima = dias > e["p75"]
        if acima and not dec and n > 1: ALERTAS.append(f"{ag.upper()}: processo {k} há {dias} dias sem decisão (75% dos parecidos decidem em até {e['p75']:.0f})")
        _um = (not dec) and n <= 1  # só 1 sessão gravada: os dias contam dessa sessão até hoje; a mediana mede processos com ≥ 2 sessões
        pr_rows.append([k + " (nº da legenda; confirmar no SEI)", tema.replace("_", " "), f"{dias} dias" + (" (decidido)" if dec else (" desde a única sessão gravada, em aberto" if _um else "")), f"{e['mediana']:.0f} dias (faixa {e['p25']:.0f}–{e['p75']:.0f}; n = {e['n']}{', amostra pequena' if e['n'] < 10 else ''})", "não comparável (1 sessão)" if _um else ("acima do normal" if acima else "dentro do normal")])
    pr_html = d.tabela(["Processo", "Tipo", "Tempo na diretoria", "Mediana dos parecidos", "Situação"], pr_rows) if pr_rows else "<p>Sem processo do cliente cadastrado nesta agência e sem item do tema parado.</p>"
    # 4. consultas públicas
    cp = [x for x in ld(f"{Dd(ag)}/consultas.json", []) if (x.get("fim") or "") >= H and (toca_it(x.get("interessado", ""), f"{x.get('titulo', '')} {x.get('tema', '')}") if EMP else toca(f"{x.get('titulo', '')} {x.get('tema', '')}"))]
    if cp: ALERTAS.append(f"{ag.upper()}: {len(cp)} consulta(s) pública(s) aberta(s) no seu tema")
    cp_html = d.tabela(["Consulta", "Tema", "Prazo para contribuir", "Link"], [[E(x.get("numero", "")), E(d.corte(x.get("titulo", ""), 120)), fmtd(x.get("fim")), f"<a href='{x.get('url', '')}'>abrir</a>"] for x in cp]) if cp else ("<p>Nenhuma consulta aberta no seu tema.</p>" if os.path.exists(f"{Dd(ag)}/consultas.json") else "<p>Consultas públicas: acompanhamento ainda não disponível nesta demonstração.</p>")
    # retiradas e consultas lado a lado: nada passa do pé da página
    corpo = (d.grade(d.conceito("", "Agenda", "", texto=ag_html), d.conceito("", "Sucessão de diretoria", "", texto=suc_html), cols=2)
             + d.grade("<div><h3>Retiradas de pauta e vistas (30 dias)</h3>" + ret_html + "</div>", "<div><h3>Consultas públicas abertas</h3>" + cp_html + "</div>", cols=2)
             + "<h3>Prazo real × esperado</h3>" + pr_html)
    BLOCOS.append(d.tecnica(f"Radar · {fmtd(H)}", f"{ag.upper()}: o que mudou e o que vem", corpo, ag, "Só fatos com fonte: pautas, calendário, reuniões gravadas e Diário Oficial. Prazos: mediana dos processos parecidos que passaram por mais de uma sessão (durações de 0–1 dia, mesma sessão ou duplicata, ficam fora; n = processos na conta)."))

MD += (["**Alertas:**"] + [f"- {a}" for a in ALERTAS]) if ALERTAS else ["Sem novidade que exija ação nesta semana."]
MD += ["", "PDF anexo. Fatos com fonte (pautas, reuniões gravadas, Diário Oficial); legenda automática pode errar nomes e números."]
if "--novidades" in sys.argv and not ALERTAS: print("sem novidades"); sys.exit(3)
out = sys.argv[sys.argv.index("--saida") + 1] if "--saida" in sys.argv else f"clientes/{sys.argv[1]}/radar"; os.makedirs(out, exist_ok=True)
pdf = d.documento(BLOCOS, f"Radar · {CFG['nome']}", f"{out}/radar_{H}")
open(f"{out}/radar_{H}.md", "w").write("\n".join(MD) + "\n")
print("\n".join(MD)); print(pdf)
