"""Gera docs/DOCUMENTOS.md: TODOS os documentos que o projeto tem (arquivos no repositório), os que sabe GERAR (script + skill)
e as POSSIBILIDADES de documentos novos. Arquivos de clientes/ não entram (nunca vão ao GitHub): só a contagem.
Uso: python3 pipeline/inventario_documentos.py   (rodar sempre que criar documento ou gerador novo)"""
import glob, os, datetime, re
HOJE = datetime.date.today().strftime("%d/%m/%Y")

GERAVEIS = [  # (grupo, documento, o que traz, comando, skill)
    ("Cliente (pacote mensal)", "Relatório da empresa", "processos, calendário, diretoria com foto/minibio/mandato, decisões do setor, previsão com backtest", "relatorio_empresa.py / relatorio_nery.py", "relatorio-empresa"),
    ("Cliente (pacote mensal)", "Boletim mensal", "mês em números, decisões por tema, vistas, divergências, empresas em pauta, diretoria", "boletim_cliente.py / boletim.py", "boletim-mensal"),
    ("Cliente (pacote mensal)", "Raio-X dos processos", "linha do tempo, prazo esperado × ≥20 semelhantes, condicionantes", "raio_x.py", "raio-x-processos"),
    ("Cliente (pacote mensal)", "Agenda comparativa", "próximas pautas, precedentes, contradições", "agenda_comparativa.py", "agenda-comparativa"),
    ("Cliente (pacote mensal)", "Planilha do cliente", "votos, processos e prazos em Excel", "planilha_cliente.py / planilha_votos.py", "pacote-mensal"),
    ("Cliente (pacote mensal)", "Pacote completo (4 PDFs + planilha)", "os quatro acima com todas as checagens", "bash pacote_mensal.sh", "pacote-mensal"),
    ("Cliente (sob demanda)", "Monitoramento de processos — 8 blocos", "1 a 3 processos do cliente em 8 visões", "monitor_8blocos.py", "monitoramento-8-blocos"),
    ("Cliente (sob demanda)", "Relatório para escritório de advocacia", "agenda, como a diretoria votou em pautas parecidas, acompanhamento", "relatorio_escritorio.py --marca", "relatorio-escritorio"),
    ("Cliente (sob demanda)", "Dossiê de empresa/entidade", "processos e decisões que afetam a empresa (como interessada ou citada na discussão), diretoria, votos, prazos", "dossie_entidade.py", "ordem-cronologica"),
    ("Cliente (sob demanda)", "Dossiê de ativo (terminal, concessão)", "todas as deliberações sobre o ativo, empresas afetadas, quadro de votos", "dossie_ativo.py", "ordem-cronologica"),
    ("Cliente (sob demanda)", "Dossiê de perguntas com evidência", "N perguntas → 1 página por pergunta, fala literal e link no minuto", "relatorio_v2.py", "relatorio-cliente"),
    ("Cliente (sob demanda)", "Quadro da diretoria + comparador", "todos os diretores lado a lado, superintendentes", "relatorio_diretoria.py", "comparar-diretores"),
    ("Cliente (contínuo)", "Radar de Previsibilidade (semanal)", "4 sinais: pauta, retirada, sucessão de diretoria, prazo × esperado", "radar.py", "monitoramento-continuo"),
    ("Cliente (contínuo)", "Alerta pré-pauta", "item do cliente na pauta: relator, votos em casos parecidos, previsão (inferência)", "alerta_pauta.py", "alerta-pre-pauta"),
    ("Cliente (contínuo)", "Indicador de retirada de pauta", "retiradas por relator e por empresa", "retiradas.py", "previsibilidade-regulatoria"),
    ("Agência (público)", "Panorama da agência", "números, temas, quem decide, quanto tempo leva", "documentos_agencia.py / relatorio_agencia.py", "nova-agencia"),
    ("Agência (público)", "Diretorias hoje (12 agências)", "quem está, fim de mandato, ato no DOU, vagas, fins em 6 meses", "diretorias_hoje.py", "atualizar-mandatos"),
    ("Agência (público)", "Vacância de diretoria", "dias-cadeira vagos, comparativo", "vacancias.py", "vacancia-agencia"),
    ("Agência (público)", "Transparência comparada", "nota por critério, 12 agências", "transparencia.py", "transparencia-agencias"),
    ("Agência (público)", "Faltantes / completude", "vídeos no canal × com texto × analisados", "faltantes.py / completude", "completude"),
    ("Agência (público)", "Exportações (CSV, XLSX, banco)", "reuniões, itens, votos, falas, trechos", "organizar.py", "cuidados-pipeline"),
    ("Agência (público)", "Dashboard geral", "8 abas, filtro por empresa/período/agência", "dashboard_geral.py", "—"),
    ("Comercial", "Apresentação institucional + one-pager", "posicionamento e produtos", "apresentacao_nery.py", "proposta-comercial"),
    ("Comercial", "Demo de prospecção (4 páginas)", "gancho com dado público da empresa-alvo", "demo_empresa.py", "demo-prospect"),
    ("Comercial", "Prévia completa gratuita", "versão cheia para converter prospect", "previa_completa.py", "proposta-comercial"),
    ("Comercial", "Posts/carrossel", "números agregados por setor", "—", "post-setor"),
    ("Comercial", "Stories 1080×1920 (palavra gigante com foto)", "Radar, agências, setores, sinais, verbos", "post_story.py", "post-setor"),
    ("Cliente (contínuo)", "Fato urgente (1 página, no mesmo dia)", "o que aconteceu, por que importa, o que fazer, evidência", "— (texto) + alerta_pauta.py", "fato-urgente"),
    ("Agência (público)", "Demo de agência", "diretoria, temas, prazos, retiradas, falas no minuto", "relatorio_agencia.py", "demo-agencia"),
    ("Comercial", "Planilha de prospects com contatos", "empresas-alvo, motivo, contato institucional", "contatos_xlsx.py", "prospeccao"),
    ("Contratos", "Minuta parceiro / cliente final / DPA", "cláusulas e checklist", "documentos/contratos/", "contratos"),
]

POSSIBILIDADES = [  # (documento, para quem, o que já temos, o que falta)
    ("Dossiê de entidade para outras empresas (CCR, EcoRodovias, Vinci, aéreas, portos)", "concessionárias, Circle", "gerador pronto (dossie_entidade.py)", "só escolher a regex da empresa e a marca"),
    ("Dossiê de ativo para outros terminais/rodovias/aeroportos", "arrendatários, escritórios", "gerador pronto (dossie_ativo.py)", "lista de ativos-alvo"),
    ("Mapa de tema multiagência (ex.: reequilíbrio em ANTT × ANTAQ × ANAC)", "escritórios, associações", "mapa_tema.py por agência", "juntar agências num PDF"),
    ("Radar de sanções e recursos de multa", "empresas multadas", "votos em recursos, prazos", "CSV de multas (ANTT/ANP confirmados)"),
    ("Monitor de consultas públicas", "empresas reguladas, associações", "voto/fala no item que aprova a norma", "tabelas de contribuição por CNPJ"),
    ("Calendário de obrigações regulatórias", "compliance", "condicionantes com prazo", "cadastro de obrigações por setor"),
    ("Risco TCU e judicial por tema", "jurídico", "itens decididos por tema", "acórdãos TCU, DataJud"),
    ("Benchmark do mesmo tema entre agências (estudo)", "governo, associações", "vacância, transparência, prazos, votos", "agendas regulatórias"),
    ("Perfil de um diretor recém-nomeado (sabatina + primeiros votos)", "todos os clientes do setor", "falas, votos, Senado/DOU", "nada: gerar a cada nomeação"),
    ("Relatório de sucessão de diretoria (quem sai em 6 meses e o efeito na pauta)", "Circle, concessionárias", "diretorias_hoje.md, previsão de voto", "nada"),
    ("Boletim setorial público (marketing)", "LinkedIn", "números agregados", "revisão comercial"),
    ("Relatórios ANP, ANA e ANAC", "energia, saneamento, aviação", "vídeos coletados", "análise dos lotes"),
]


def inventario():
    L = []
    pastas = [("documentos", "Documentos prontos (comercial, contratos, agências, produto, marketing)"), ("docs", "Documentação interna (roteiro, métodos, Mac, lotes, leis)"),
              ("agencias", "Árvore organizada por agência (exportações, diretores, temas)")]
    for p, tit in pastas:
        fs = sorted(f for f in glob.glob(f"{p}/**/*", recursive=True) if os.path.isfile(f) and not re.search(r"/(reunioes|diretores|temas)/|\.gz$|/fotos?/", f))
        L += [f"### {tit} — `{p}/` ({len(fs)} arquivos)", ""]
        por = {}
        for f in fs: por.setdefault(os.path.dirname(f), []).append(os.path.basename(f))
        for dirn, nomes in por.items():
            L.append(f"- `{dirn}/`: " + ", ".join(nomes[:40]) + (f" … (+{len(nomes) - 40})" if len(nomes) > 40 else ""))
        L.append("")
    n_cli = len([f for f in glob.glob("clientes/**/*.pdf", recursive=True)])
    L += [f"### Entregas a clientes e prospects — `clientes/` (fora do GitHub)", "", f"{n_cli} PDFs gerados localmente; nomes e dados de cliente não são listados aqui (LGPD e confidencialidade).", ""]
    return L


out = [f"# Todos os documentos — o que temos e o que podemos fazer", "",
       f"*Gerado por `python3 pipeline/inventario_documentos.py` em {HOJE}. Toda entrega pergunta a marca antes (IRIS, Circle ou só Grupo Nery) e passa por auditar_falas + auditor-respostas + conferente-final.*", "",
       "## 1. Documentos que sabemos gerar", "", "Guias passo a passo: `documentos/jornada/` (Abordagem → Diagnóstico → Piloto → Contrato mensal → Fato urgente) e `documentos/pacote/` (um guia por documento), gerados por `pipeline/guias_documentos.py`.", "", "| Grupo | Documento | O que traz | Script (`pipeline/`) | Skill |", "|---|---|---|---|---|"]
out += [f"| {g} | **{d}** | {o} | `{c}` | {s} |" for g, d, o, c, s in GERAVEIS]
out += ["", "## 2. Possibilidades de documentos novos", "", "| Documento | Para quem | O que já temos | O que falta |", "|---|---|---|---|"]
out += [f"| **{d}** | {p} | {t} | {f} |" for d, p, t, f in POSSIBILIDADES]
out += ["", "Detalhes de preço e prioridade: `documentos/produto/catalogo_entregas.md` e `documentos/comercial/produtos_empresas_reguladas.md`.", "",
        "## 3. Inventário de arquivos no repositório", ""] + inventario()
open("docs/DOCUMENTOS.md", "w").write("\n".join(out) + "\n")
print("docs/DOCUMENTOS.md:", len(GERAVEIS), "geráveis,", len(POSSIBILIDADES), "possibilidades")
