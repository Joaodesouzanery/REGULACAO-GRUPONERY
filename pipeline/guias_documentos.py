"""Gera os guias organizados de cada documento e de cada etapa da jornada do cliente:
documentos/jornada/<NN_etapa>.md e documentos/pacote/<documento>.md (+ README de cada pasta).
Fonte única: as tabelas JORNADA e PACOTE abaixo — mudou um gerador? edite aqui e rode: python3 pipeline/guias_documentos.py"""
import os

REGRAS = ("**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). "
          "**Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; "
          "mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, "
          "sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).")

JORNADA = [
    ("01_abordagem", "Abordagem", "Primeiro contato com empresa, escritório ou associação: mostrar em 4 páginas o que a diretoria decidiu sobre o setor ou a própria empresa, só com dado público.",
     "Lista de prospects priorizada (`documentos/comercial/prospects.xlsx`, aba Prioridade).",
     ["Demo de empresa", "Demo de agência", "Stories e posts", "E-mails da cadência"],
     "Agendar reunião de 30 min para o diagnóstico.", "gratuito", "proposta-comercial, demo-prospect, post-setor"),
    ("02_diagnostico", "Diagnóstico", "Reunião com o cliente + documento que mostra a exposição regulatória dele: processos em pauta, diretoria que decide, prazos, retiradas, precedentes.",
     "Nome, aliases e CNPJ da empresa; agências de interesse; processos que o cliente já sabe que tem.",
     ["Relatório da empresa", "Dossiê de entidade", "Dossiê de ativo", "Relatório para escritório"],
     "Escolher 2 a 3 processos para o piloto.", "gratuito ou prévia (`previa_completa.py`)", "relatorio-empresa, relatorio-escritorio"),
    ("03_piloto", "Piloto (2–3 processos monitorados)", "30 a 60 dias acompanhando 2–3 processos do cliente nos 8 blocos, com Radar semanal e alerta pré-pauta.",
     "`clientes/<x>/<pasta>/processos.json` (nº do processo, fonte, sigiloso) e `data/radar/<slug>.json`.",
     ["Monitoramento 8 blocos", "Radar de Previsibilidade", "Alerta pré-pauta", "Raio-X dos processos"],
     "Reunião de resultado: o que o cliente soube antes, com prova. Proposta do contrato mensal.", "R$ 6–7 mil (direto) ou via parceiro", "monitoramento-8-blocos, monitoramento-continuo, alerta-pre-pauta"),
    ("04_contrato_mensal", "Contrato mensal", "Pacote do mês por cliente + Radar toda semana + fato urgente no mesmo dia.",
     "Conversa mensal com o cliente (skill `consulta-mensal-cliente`) e processos atualizados.",
     ["Pacote mensal (4 PDFs + planilha)", "Radar de Previsibilidade", "Boletim mensal", "Agenda e inteligência comparativa"],
     "Renovação; ampliar para mais processos/agências.", "piso Grupo Nery R$ 6–7 mil/mês; via Circle R$ 10–20 mil/mês", "pacote-mensal, contratos, conformidade-entrega"),
    ("05_fato_urgente", "Fato urgente", "Algo aconteceu e o cliente precisa saber hoje: item entrou em pauta, foi retirado, pedido de vista, diretor saiu/entrou, consulta pública abriu com prazo curto.",
     "Pauta nova (Mac), resultado da reunião, DOU ou notícia oficial.",
     ["Alerta pré-pauta", "Fato urgente (1 página)"],
     "Enviar no mesmo dia; registrar no Radar da semana.", "incluso no contrato", "fato-urgente, alerta-pre-pauta"),
]

PACOTE = [  # arquivo, nome, o que é, para quem, entrada, comando, saída, skill, cuidado
    ("radar_previsibilidade", "Radar de Previsibilidade", "4 sinais por empresa, toda semana: (1) retirada de pauta com o motivo dito na sessão e o histórico do relator; (2) sucessão de diretoria (mandato vencendo, vaga, substituto, sabatina); (3) prazo real × prazo esperado; (4) consultas públicas abertas no setor.",
     "Cliente em piloto ou contrato; parceiros (Circle).", "`data/radar/<slug>.json` (empresas, processos, temas, agências)", "`python3 pipeline/radar.py <slug>` (`--novidades` para alerta)", "`clientes/<slug>/radar/`", "monitoramento-continuo, previsibilidade-regulatoria",
     "Sinal 2 usa `documentos/agencias/diretorias_hoje.md` (regerar antes); sinais 1 e 4 dependem da coleta de sábado no Mac."),
    ("relatorio_empresa", "Relatório da empresa", "Processos e calendário, diretoria com foto/minibio/mandato, decisões do setor, previsão com backtest, cobertura.",
     "Cliente; prospect quente.", "`clientes/<x>/<pasta>/empresa.json`", "`python3 pipeline/relatorio_empresa.py clientes/<x>/<pasta>`", "`<pasta>/relatorio_empresa.pdf`", "relatorio-empresa", "Previsão sempre rotulada como inferência, com n e backtest."),
    ("boletim_mensal", "Boletim mensal", "Mês em números, decisões por tema, vistas e divergências, quem relatou, empresas em pauta, diretoria e vagas, eventos, o que esperar.",
     "Cliente em contrato.", "pasta do cliente + mês", "`python3 pipeline/boletim_cliente.py clientes/<x>/<pasta> AAAA-MM`", "`<pasta>/boletim_cliente_AAAA-MM.pdf`", "boletim-mensal", "Lembrete no dia 25."),
    ("raio_x_processos", "Raio-X dos processos", "Linha do tempo de cada processo do cliente, prazo esperado comparado a ≥ 20 casos parecidos, condicionantes com prazo.",
     "Cliente em piloto ou contrato.", "`processos.json` do cliente", "`python3 pipeline/raio_x.py clientes/<x>/<pasta>`", "`<pasta>/raio_x.pdf`", "raio-x-processos", "Prazo é estimativa; dizer o n de casos comparados."),
    ("agenda_comparativa", "Agenda e inteligência comparativa", "Próximas pautas nos temas do cliente, precedentes (como a diretoria já votou) e possíveis contradições.",
     "Cliente em contrato.", "pasta do cliente + pautas publicadas", "`python3 pipeline/agenda_comparativa.py clientes/<x>/<pasta>`", "`<pasta>/agenda_comparativa.pdf`", "agenda-comparativa, casos-semelhantes", "Contradição é inferência: mostrar as duas justificativas lado a lado."),
    ("monitoramento_8_blocos", "Monitoramento 8 blocos", "Para 1–3 processos: visão geral, mapeamento, prazo, agenda, agência, busca, comparativa, visão do cliente.",
     "Piloto; cliente com processos específicos.", "`processos.json` + nº dos processos", "`python3 pipeline/monitor_8blocos.py clientes/<x>/<pasta> \"<proc1>\" \"<proc2>\"`", "`<pasta>/monitor_8blocos.pdf`", "monitoramento-8-blocos", "Movimentação SEI vem do cliente ou consulta pública (Mac)."),
    ("pacote_mensal", "Pacote mensal completo", "Relatório da empresa + boletim + raio-X + agenda comparativa + planilha, com todas as checagens, copiado para `entrega/`.",
     "Cliente em contrato.", "pasta do cliente + mês", "`bash pipeline/pacote_mensal.sh clientes/<x>/<pasta> AAAA-MM`", "`<pasta>/entrega/`", "pacote-mensal", "Roda densidade, falas, auditor e guardião de dados."),
    ("alerta_pre_pauta", "Alerta pré-pauta", "Item do cliente na pauta publicada: relator, como cada diretor votou em casos parecidos, previsão rotulada.",
     "Cliente; fato urgente.", "pasta do cliente + pauta nova", "`python3 pipeline/alerta_pauta.py clientes/<x>/<pasta> --agencia antaq`", "`<pasta>/alerta_<ag>_<reunião>.pdf`", "alerta-pre-pauta", "Enviar no mesmo dia em que a pauta sai."),
    ("fato_urgente", "Fato urgente (1 página)", "O que aconteceu, por que importa ao cliente, o que fazer, evidência (fala e minuto ou ato do DOU).",
     "Cliente em contrato.", "evento do dia", "Escrever com a skill `fato-urgente` (alerta pré-pauta quando for pauta)", "e-mail + PDF de 1 página", "fato-urgente", "Fato, não opinião; nunca atribuir motivo a diretor."),
    ("dossie_entidade", "Dossiê de empresa/entidade", "Tudo que a diretoria decidiu que afeta uma empresa (como interessada ou citada na discussão do item), diretoria, votos, prazos, decisões recentes primeiro.",
     "Diagnóstico; prospect grande.", "regex da empresa e do tema", "`python3 pipeline/dossie_entidade.py <ag> \"<empresa>\" \"<tema>\" \"<título>\" --marca … --nome … --debate-entidade …`", "`clientes/_prospeccao/<slug>/DEMO_<EMPRESA>.pdf` (flag `--demo`; sem ela, `dossie.pdf`)", "ordem-cronologica, marca-relatorio",
     "Conferir falso positivo de «citada na discussão»; excluir temas fora do recorte com `--excluir`."),
    ("dossie_ativo", "Dossiê de ativo (terminal, concessão)", "Todas as deliberações sobre um ativo, empresas afetadas, voto de cada diretor e quadro de votos.",
     "Arrendatários, escritórios, investidores.", "regex do ativo", "`python3 pipeline/dossie_ativo.py <ag> \"<ativo>\" \"<título>\" --marca …`", "`clientes/_prospeccao/<slug>/DEMO_<EMPRESA>.pdf` (flag `--demo`; sem ela, `dossie.pdf`)", "ordem-cronologica", "—"),
    ("relatorio_escritorio", "Relatório para escritório de advocacia", "Agenda, como a diretoria votou em pautas parecidas com as do escritório, acompanhamento.",
     "Escritórios e associações.", "nome do escritório + temas", "`python3 pipeline/relatorio_escritorio.py \"<escritório>\" --marca …`", "`clientes/_prospeccao/<slug>/`", "relatorio-escritorio", "Prospecção só com `--interno`."),
    ("panorama_agencias", "Panorama das agências reguladoras", "Por agência: números e temas, quem decide (mandatos e cadeiras), quanto tempo leva, transparência; e o quadro das 12 agências (diretorias hoje, vacância, transparência).",
     "Marketing, abordagem, parceiros.", "base da agência", "`python3 pipeline/documentos_agencia.py <ag>`; `python3 pipeline/diretorias_hoje.py`; `python3 pipeline/vacancias.py`; `python3 pipeline/transparencia.py`", "`documentos/agencias/`", "nova-agencia, vacancia-agencia, transparencia-agencias", "Público: pode ir ao GitHub."),
    ("demo_empresa", "Demo de empresa (4 páginas)", "Gancho comercial com dado público da empresa-alvo.",
     "Abordagem.", "nome e aliases da empresa", "`python3 pipeline/demo_empresa.py <ag> \"<Empresa>\" \"<alias1|alias2>\"` (versão cheia: `previa_completa.py`)", "`clientes/demo/`", "demo-prospect, proposta-comercial", "Revisor-comercial antes de enviar."),
    ("demo_agencia", "Demo de agência", "Apresentação da agência para quem atua no setor: diretoria, temas, prazos, retiradas e exemplos de fala no minuto.",
     "Abordagem setorial; associações.", "sigla da agência", "`python3 pipeline/relatorio_agencia.py <ag>`", "`documentos/agencias/<ag>/`", "demo-agencia", "Só dado agregado e público."),
    ("diretoria_comparador", "Quadro da diretoria + comparador", "Todos os diretores em exercício lado a lado, superintendentes.",
     "Cliente; diagnóstico.", "sigla", "`python3 pipeline/relatorio_diretoria.py <ag>`", "`documentos/agencias/<ag>/`", "comparar-diretores", "Mesmos indicadores para todos."),
    ("stories_posts", "Stories e posts", "Imagens 1080×1920 com palavra gigante e foto do setor (Radar, agências, setores, sinais, verbos) e carrosséis.",
     "Instagram/LinkedIn.", "série", "`python3 pipeline/post_story.py radar|agencias|setores|sinais|verbos|todas`", "`documentos/marketing/stories/`", "post-setor", "Só número agregado; sem cliente, sem método de coleta."),
    ("dashboard", "Dashboard de monitoramento", "Painel com as camadas monitorar, analisar e antecipar (8 blocos), geral ou por cliente.",
     "Parceiros (Circle, IRIS); clientes grandes.", "base consolidada", "`python3 pipeline/dashboard_geral.py`; DEMO: `python3 pipeline/dashboard_demo.py [--parceiro circle|iris]`", "`documentos/dashboard/index.html`; `documentos/dashboard/demo/`", "—", "Proposta: `documentos/produto/dashboard_monitoramento.md`; roteiro da DEMO: `documentos/produto/dashboard_demo.md`. Conferir que nenhum nome real escapou da máscara."),
]


def md_pacote(a, n, o, q, e, c, s, sk, cu):
    return (f"# {n}\n\n**O que é:** {o}\n\n**Para quem:** {q}\n\n| | |\n|---|---|\n| Entrada | {e} |\n| Como gerar | {c} |\n| Saída | {s} |\n| Skill | {sk} |\n| Cuidado | {cu} |\n\n{REGRAS}\n")


def md_etapa(a, n, o, e, docs, prox, preco, sk):
    ln = {x[1]: x[0] for x in PACOTE}
    dd = "\n".join(f"- [{d}](../pacote/{ln[d]}.md)" if d in ln else f"- {d}" for d in docs)
    return f"# {n}\n\n{o}\n\n**Entrada:** {e}\n\n**Documentos desta etapa:**\n{dd}\n\n**Próximo passo:** {prox}\n\n**Preço de referência:** {preco}\n\n**Skills:** {sk}\n\n{REGRAS}\n"


R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f"{R}/documentos/jornada", exist_ok=True); os.makedirs(f"{R}/documentos/pacote", exist_ok=True)
for j in JORNADA: open(f"{R}/documentos/jornada/{j[0]}.md", "w").write(md_etapa(*j))
for p in PACOTE: open(f"{R}/documentos/pacote/{p[0]}.md", "w").write(md_pacote(*p))
open(f"{R}/documentos/jornada/README.md", "w").write("# Jornada do cliente\n\nGerado por `python3 pipeline/guias_documentos.py`. Uma etapa leva à outra; cada uma diz quais documentos usar.\n\n"
    + "\n".join(f"{k}. [{j[1]}]({j[0]}.md): {j[2]}" for k, j in enumerate(JORNADA, 1)) + "\n\nTodos os documentos: [../pacote/README.md](../pacote/README.md). Skill: `jornada-cliente`.\n")
open(f"{R}/documentos/pacote/README.md", "w").write("# Pacote de documentos\n\nGerado por `python3 pipeline/guias_documentos.py`. Cada guia diz o que é, para quem, como gerar e o cuidado.\n\n| Documento | Para quem | Como gerar |\n|---|---|---|\n"
    + "\n".join(f"| [{p[1]}]({p[0]}.md) | {p[3]} | {p[5]} |" for p in PACOTE) + f"\n\n{REGRAS}\n")
print(len(JORNADA), "etapas,", len(PACOTE), "documentos")
