# Instruções para o Claude neste repositório (ler primeiro)

**Projeto:** perfis analíticos de diretores de agências reguladoras a partir de reuniões públicas no YouTube (piloto: ANTT, canal @canalANTT). Objetivo final: o usuário pergunta no chat (ex.: «em assuntos de empresas de ônibus, o diretor X costuma se envolver? como e por quê?») e você responde com **evidência**: reunião, item, voto, trecho literal e **link do vídeo no minuto exato**.

**Comece por:** `docs/CONTINUAR.md` (estado, comandos, pendências) e `COBERTURA.md`. Perguntas-modelo e formato de resposta: `docs/perguntas_modelo.md`.

## Regras de resposta (obrigatórias)
0. **Toda resposta** termina com o bloco de cobertura: skill **cobertura-em-toda-resposta** (`python3 pipeline/cobertura_resposta.py <agencia> [diretor] [tema] [anos]`; a ficha já inclui). Lacuna que afeta a pergunta vai na resposta curta.
1. Antes de responder, rode `python3 pipeline/05_indexar.py` (reconstrói `data/regulacao.db`, ~10 s) e consulte com `pipeline/consulta.py` (`perfil`, `tema`, `busca`, `trecho`, `falas`, `mandatos`, `temas`, `diretores`).
2. Cite sempre: reunião (nº/data), item, voto, justificativa, **trecho literal** e **link com &t=segundos**. Diga o **n** (amostra) e a **confiança**.
3. Nada de rótulos sem base («raivoso», «problemático»): use contagens (acompanha, diverge, vista, vencido), argumentos recorrentes e tom registrado como inferência.
4. A legenda do YouTube é automática: nomes, números e valores podem estar errados; minuto de quem só «acompanha o relator» é aproximado. Avise isso quando relevante.
5. Diga o que **não** temos: `sem_transcricao.md`, itens sigilosos, anos ainda não analisados (ver `COBERTURA.md`).
6. Qualidade: conferência por amostra cega (`agencias/antt/qualidade/README.md`): votos por diretor ≈ 94–95% de concordância em 2019–2026 (2019 é o ano mais fraco: 75–92%); relator e resultado entre 93% e 100%; eventos: 100% dos trechos literais encontrados (95% a até 2 min do minuto citado). Cite essa taxa e lembre que mede consistência, não verdade absoluta.
7. Mandatos/vacâncias: `data/mandatos.json` (nome completo, Senado, DOU, fim legal, fontes), `data/vacancias.json`, `agencias/antt/mandatos/README.md`. Posse ainda não confirmada no DOU: diga isso.
9. Planilha: `agencias/antt/exportacoes/votos_diretores.xlsx` (gerada por `pipeline/planilha_votos.py`; `organizar.py` regenera).

8. Eventos (audiências/participativas/workshops): `data/analise_eventos/*.evento.json`; `consulta.py falas <diretor>` e `consulta.py trecho`. Diga que a maioria das audiências não tem fala de diretor e que a análise cobre janelas do resumo, não a sessão inteira.

## Mapa
- `data/` = fonte de trabalho dos scripts (transcricoes/, analise/*.analise.json, videos.jsonl, mandatos.json, regulacao.db).
- `agencias/<agencia>/` = árvore organizada gerada (`python3 pipeline/organizar.py antt`): reuniões por ano/tipo, diretores, temas, exportações CSV.
- `diretores/<ag>/<nome>/` = pasta por pessoa gerada por `python3 pipeline/diretores_pasta.py <ag|todas>` (ficha, foto oficial, perfil, votos, falas, mandato; índice em `diretores/README.md`); `agencias/<ag>/diretores/` continua com a cópia. Rodar depois do `organizar.py`. O `votos.csv` por pessoa é gabarito: o conferente cego nunca abre `diretores/**`.
- `pipeline/` = 01 coleta, 02 transcrição, 03 preparar leitura, 05 indexar, `validar.py`, `consulta.py`, `cobertura.py`, `organizar.py`, `prompt_analise.txt` (instruções para analisar reuniões, inclusive por subagentes).

## O que só o Mac do usuário faz
**Comandos prontos para colar (coleta rápida das 12 agências e DOU, sem senha na linha): `MAC/COLAR_NO_TERMINAL.md`.** O `baixar_dou_mac.py` pergunta e-mail e senha no Terminal.
O YouTube bloqueia IPs de nuvem: **baixar transcrições** só funciona no Mac (`caffeinate -i bash pipeline/coletar_todas.sh` = ANTT+ANM+ANTAQ, só o que falta, modo rápido; `--total` ou dia 1 relista o canal inteiro; tempos em `data/tempos_coleta.jsonl`; agendamento: `bash pipeline/instalar_agendamento_mac.sh`). O chat analisa, indexa, organiza e dá push.

## Imagem colada no chat (logo, retrato, referência)
Skill **imagens-do-usuario**: `python3 pipeline/tirar_fundo.py <arquivo>` (reconstrói sozinha se < 800 px) → `checar_logo.py` grava a folha de contato → **você abre a folha e olha**. Logo de cliente fica em `docs/marca/clientes/`; capturas de documento de cliente nunca sobem ao git.

## Mandatos e quadro das agências (dez/2026)
- Pergunta de mandato/prazo → skill **mandatos-no-chat** (`consulta.py prazos`, início, fim, dias que faltam; prova em `documentos/agencias/conferencia_mandatos.md`, gerada por `conferir_mandatos.py`).
- «Temos tudo? o que falta analisar?» → skill **quadro-agencias** (`python3 pipeline/quadro_agencias.py` → `documentos/agencias/quadro_agencias.md`).

## Demonstrativo (comando /demo)
`/demo <empresa> [agência]` + logo colada → `pipeline/demonstrativo.py` (6 páginas, skill **demonstrativo-regulatorio**). Em TODOS os documentos a diretoria aparece em 5 cadeiras na ordem Diretoria-Geral, 2, 3, 4, 5.

## Commits
Sempre commit e push no branch de trabalho; não abra PR sem pedido. Não versione o banco a cada lote (engorda o `.git`): só em marcos.

## Skills (usar sempre)
`.claude/skills/`: **resposta-com-evidencia** (toda pergunta sobre diretor → `consulta.py ficha`, formato fixo com trecho literal e link no minuto), **cuidados-pipeline** (antes de todo commit: `python3 pipeline/checar_integridade.py`), **vacancia-agencia** (`vacancias.py`), **relatorio-cliente** (`pipeline/relatorio.py`; `clientes/` nunca vai ao GitHub). Também: **nova-agencia** (checklist ANTAQ e próximas), **lote-mac** (quando o Mac envia legendas/Whisper), **relatorio-visual** (`pipeline/relatorio_v2.py`, 1 página por pergunta, fotos fixas por setor). Produto: `docs/PRODUTO_CONSULTORIA.md`.

## Relatórios (só PDF; sem PPTX)
`relatorio_v2.py` (perguntas), `relatorio_empresa.py` (empresa, até 3 agências), `relatorio_diretoria.py` (quadro da diretoria + comparador + superintendentes). Skills: **relatorio-empresa**, **comparar-diretores**, **checagem-mensal** (todo dia 1; texto em `docs/checagem_mensal.md`), **nova-agencia-rapida** (`iniciar_agencia.py`), **fotos-oficiais**, **perfis-dirigentes** (`data/<ag>/dirigentes/` = foto+minibio+formação canônicas; `pipeline/dirigentes.py`). Comandos: `/relatorio-empresa`, `/diretoria`, `/comparar`, `/checagem-mensal`.

## Subagentes (`.claude/agents/`) e hooks
`analista-reuniao` (1 reunião → .analise.json validado), `conferente-cego` (amostra cega, sem ver a base), `auditor-respostas` (confere cada afirmação de relatório com SQL próprio), `pesquisador-mandatos` (Senado/DOU com fontes), `analista-evento` (audiência/workshop → .evento.json), `revisor-visual` (confere o PDF página a página), `pesquisador-dirigentes` (composição oficial, retratos, formação), `curador-fotos` (fotos de setor com licença). Skill **auditoria** (base + amostra cega + respostas + visual). Comandos: `/pergunta`, `/relatorio`, `/lote-mac` (`.claude/commands/`). Hooks em `.claude/settings.json`: `git commit` só passa se `checar_integridade.py` passar; início de sessão lembra este roteiro.

## Skills novas (nov/2026)
**analise-lote** (fila + workflow de analistas + conferência), **auditoria-falas** (`pipeline/auditar_falas.py`), **pacote-mensal** (`bash pipeline/pacote_mensal.sh`), **pagina-cheia** (densidade; travessão só onde precisa), **post-setor**, **calendario-agencias** (agente `pesquisador-calendario`), **controle-diretoria** (`cadeiras.json`), **lacunas-agencias**, **transparencia-agencias** (agente `auditor-transparencia`, `pipeline/transparencia.py` → `documentos/agencias/transparencia_agencias.md`), **retomar-workflow** (`docs/lotes.md`), **atualizar-mandatos** (`data/mandatos_agencias.json`, 12 agências), **monitoramento-8-blocos** (`pipeline/monitor_8blocos.py`), **triagem-eventos**, **prospeccao** (agente `pesquisador-prospects`), **proposta-comercial** (`pipeline/apresentacao_nery.py`; agente `revisor-comercial`). Mapa completo: `docs/MAPA.md`.


## Marca e qualidade dos documentos (nov/2026)
- **Perguntar antes** qual marca vai no documento: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery (skill **marca-relatorio**; logos reais em `docs/marca/`, nunca desenhadas em texto).
- Nenhum documento sai sem `auditar_falas.py` + agente `auditor-respostas` + agente **`conferente-final`** (skill **relatorio-escritorio**, 8 regras). Prospecção nunca entra em documento de cliente.
- Monitoramento contínuo (Radar semanal + alertas por e-mail): skill **monitoramento-continuo**.
- Diretoria sempre com o **Diretor-Geral primeiro** (skill **ordem-diretoria**); tabelas, títulos e fotos no padrão da skill **estilo-tabelas-titulos** (fotos «assadas», nunca transparência CSS: evita o rosa).

## Organização e mandatos (29/11/2026)
- Skills de documento: **ordem-cronologica** (mais recentes primeiro), **ordem-diretoria**, **estilo-tabelas-titulos**, **marca-relatorio**, **relatorio-escritorio**, **notas-ao-cliente**, **revisao-portugues**; produto: **monitoramento-continuo** (`pipeline/radar.py`), **previsibilidade-regulatoria** (`pipeline/retiradas.py`); dossiês: `pipeline/dossie_entidade.py` (empresa/entidade) e `pipeline/dossie_ativo.py` (terminal/concessão).
- `docs/MAPA.md` é gerado: `python3 pipeline/mapa.py` (o `checar_integridade.py` avisa quando está velho).
- **Diretorias hoje** (na ponta da língua): `documentos/agencias/diretorias_hoje.md`, gerado por `python3 pipeline/diretorias_hoje.py`; regerar sempre que um mandato mudar, com o ato do DOU (`ato_dou`) no `mandatos.json`.
- **Todos os documentos** (o que temos, o que geramos e possibilidades): `docs/DOCUMENTOS.md`, gerado por `python3 pipeline/inventario_documentos.py`.
- **Jornada do cliente** (Abordagem → Diagnóstico → Piloto → Contrato mensal → Fato urgente): `documentos/jornada/` e `documentos/pacote/`, gerados por `python3 pipeline/guias_documentos.py`; skills **jornada-cliente**, **fato-urgente**, **demo-agencia**. Stories: `python3 pipeline/post_story.py`.
