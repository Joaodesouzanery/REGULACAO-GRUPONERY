#!/usr/bin/env python3
"""Gera a pasta «COTAS - PRODUTOS/» na raiz: uma subpasta por cota (Bronze, Prata, Ouro, Platinum; sem Apoiador desde 08/12/2026)
e um .md por documento entregue (semana 1–4 e mensais), com o que traz e o gerador. Fonte: IRIS_cotas_Novo_Servico_4.docx + ajuste do usuário (Platinum = 10 agências).
Uso: python3 pipeline/cotas_produtos.py"""
import os, re, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = f"{R}/COTAS - PRODUTOS"
RADAR = "Radar de previsibilidade: retirada de pauta com a frase dita na sessão e o histórico do relator; mandatos vencendo, vagas e sabatinas; prazo real × esperado; consultas públicas abertas com prazo para contribuir"
DIR = "diretoria e mandatos: quem decide, fim de mandato, vagas, substitutos e ato no Diário Oficial"
TEMAS = "temas mais votados do mês com 3 decisões de destaque (relator, resultado, voto de cada diretor e link no minuto)"
COMP = "inteligência comparativa: como a diretoria decidiu casos parecidos e possíveis contradições (como inferência)"
AG = "agenda: próximas pautas dos temas do associado"
RX = "raio-x do processo: linha do tempo, etapa atual, relator e prazo esperado × 20 casos parecidos"
CAL = "calendário: reuniões do mês seguinte e pautas já publicadas"
BOL = "Boletim: resposta a 5 perguntas do associado, cada uma com decisão, voto, fala literal e link no minuto, e a taxa de conferência da base"
B8 = "visão geral, mapeamento, prazo, agenda, agência, busca, comparativa, visão do cliente"
G = dict(radar="pipeline/radar.py", dir="pipeline/relatorio_diretoria.py", temas="pipeline/pacote_demo.sh", comp="pipeline/agenda_comparativa.py",
         rx="pipeline/raio_x.py", cal="pipeline/pautas.py", bol="pipeline/boletim_cliente.py (skill boletim-mensal)", b8="pipeline/monitor_8blocos.py")
COTAS = {
 "Bronze": dict(valor="R$ 10.000", publico="Escritórios", ag="1 agência", proc="1 processo", nery="R$ 2.150", docs=[
   ("Semana 1", "Diretoria e mandatos + Raio-X do processo", "quem decide, fim de mandato, vagas, substitutos, ato no Diário Oficial; " + RX, ["dir", "rx"]),
   ("Semana 2", "Temas mais votados + atualização do Raio-X", TEMAS + "; o que mudou no processo", ["temas", "rx"]),
   ("Semana 3", "Agenda e inteligência comparativa", AG + "; " + COMP, ["comp"]),
   ("Semana 4", "Decisões do tema + calendário + Raio-X", "decisões do mês no tema do associado (relator e resultado); " + CAL + "; fechamento do Raio-X", ["temas", "cal", "rx"])]),
 "Prata": dict(valor="R$ 20.000", publico="Associações", ag="2 agências", proc="1 processo", nery="R$ 3.500", docs=[
   ("Semana 1", "Radar + diretoria das 2 agências", RADAR + "; " + DIR, ["radar", "dir"]),
   ("Semana 2", "Radar + temas mais votados + Raio-X", RADAR + "; " + TEMAS + "; " + RX, ["radar", "temas", "rx"]),
   ("Semana 3", "Radar + agenda e inteligência comparativa", RADAR + "; " + AG + "; " + COMP, ["radar", "comp"]),
   ("Semana 4", "Radar + decisões do tema + calendário", RADAR + "; decisões do mês no tema do associado, por relator, com o voto de cada diretor; " + CAL, ["radar", "temas", "cal"]),
   ("Quando houver", "Alerta pré-pauta (1 página)", "no dia em que um item do associado entra em pauta", ["radar"])]),
 "Ouro": dict(valor="R$ 30.000", publico="Empresas privadas", ag="3 agências", proc="3 processos", nery="R$ 5.000", docs=[
   ("Semana 1", "Radar + diretoria das 3 agências + Raio-X dos 3 processos", RADAR + "; " + DIR + "; " + RX, ["radar", "dir", "rx"]),
   ("Semana 2", "Radar + temas mais votados + agenda e inteligência comparativa", RADAR + "; " + TEMAS + "; " + AG + "; " + COMP, ["radar", "temas", "comp"]),
   ("Semana 3", "Radar + Raio-X dos 3 processos", RADAR + "; " + RX, ["radar", "rx"]),
   ("Semana 4", "Radar + calendário", RADAR + "; " + CAL, ["radar", "cal"]),
   ("Mensal", "Boletim mensal: 5 perguntas", "respostas a 5 perguntas do associado, cada resposta com fala literal e link no minuto", ["bol"])]),
 "Platinum": dict(valor="R$ 45.000", publico="Empresas privadas", ag="10 agências", proc="5 processos", nery="R$ 5.250", docs=[
   ("Semana 1", "Radar + diretoria das 10 agências", RADAR + "; " + DIR, ["radar", "dir"]),
   ("Semana 2", "Radar + temas mais votados + inteligência comparativa", RADAR + "; " + TEMAS + "; " + COMP, ["radar", "temas", "comp"]),
   ("Semana 3", "Radar + Raio-X dos 5 processos", RADAR + "; " + RX, ["radar", "rx"]),
   ("Semana 4", "Radar + calendário", RADAR + "; " + CAL, ["radar", "cal"]),
   ("Mensal", "Boletim mensal: 5 perguntas", BOL, ["bol"]),
   ("Mensal", "Monitoramento mensal em 8 blocos dos processos", B8, ["b8"])]),
}
slug = lambda s: re.sub(r"_+", "_", re.sub(r"[^a-z0-9]+", "_", s.lower().translate(str.maketrans("áàâãéêíóôõúç×", "aaaaeeiooouc_")))).strip("_")[:70]
if os.path.isdir(D):
    for x in os.listdir(D):
        if x in COTAS: shutil.rmtree(f"{D}/{x}")
os.makedirs(D, exist_ok=True)
idx = ["# COTAS - PRODUTOS", "", "O que cada cota do serviço Grupo Nery para associados do IRIS entrega (cota Apoiador retirada em 08/12/2026). Gerado por `python3 pipeline/cotas_produtos.py`; documento-base: `IRIS_cotas_Novo_Servico_4.docx`.", "",
       "Cada afirmação dos documentos traz fonte: reunião, item, voto, fala literal e link no minuto do vídeo. Cada cota inclui o conteúdo das anteriores.", "",
       "| Cota | Valor mensal | Público | Agências | Processos | Documentos no mês | Parte Grupo Nery |", "|---|---:|---|---|---|---:|---:|"]
for c, v in COTAS.items():
    os.makedirs(f"{D}/{c}"); n = sum(1 for d in v["docs"] if d[0] != "Quando houver")
    idx.append(f"| [{c}]({c}/README.md) | {v['valor']} | {v['publico']} | {v['ag']} | {v['proc']} | {n} | {v['nery']} |")
    rd = [f"# Cota {c} · {v['valor']}/mês · {v['ag']} · {v['proc']}", "", f"Público: {v['publico']}. Parte do Grupo Nery: {v['nery']}/mês.", "", "| Quando | Documento (PDF) | Arquivo |", "|---|---|---|"]
    for k, (q, t, o, gs) in enumerate(v["docs"], 1):
        f = f"{k}_{slug(q)}_{slug(t)}.md"
        open(f"{D}/{c}/{f}", "w").write(f"# {c} · {q}: {t}\n\n**O que traz:** {o}.\n\n**Gerado por:** " + ", ".join(f"`{G[g]}`" for g in gs) +
            "\n\n**Regras:** fonte em toda afirmação (reunião, item, voto, fala literal, link no minuto); marca do parceiro + Grupo Nery; Diretor-Geral primeiro; mais recente primeiro; bloco «Cobertura» no fim; conferências (`checar_documento`, `auditar_falas`, conferentes) antes do envio.\n")
        rd.append(f"| {q} | {t} | [{f}]({f}) |")
    open(f"{D}/{c}/README.md", "w").write("\n".join(rd) + "\n")
open(f"{D}/README.md", "w").write("\n".join(idx) + "\n"); print("ok:", D)
