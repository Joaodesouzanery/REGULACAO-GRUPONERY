# Lotes de análise (skill retomar-workflow)

| Data | Agência | Lote | Reuniões | runId | Situação |
|---|---|---|---|---|---|
| 16/11/2026 | ANEEL | piloto | 60 | wf_4f0cc294-270 | concluído: 60/60 válidas, 413 itens, 1.619 votos |
| 16/11/2026 | ANEEL | 2 | 200 (lista em `docs/lotes/wf_73310614-164.json`) | wf_73310614-164 | **pausado** pelo usuário (~50 feitas). Retomar: `Workflow({scriptPath: <script de analise-lote-aneel>, resumeFromRunId: "wf_73310614-164", args: <lista>})`; se a sessão for outra, recalcular a fila (só .md sem .analise.json) |

Script do workflow: `docs/lotes/analise-lote-aneel.js`. Fila completa de 16/11: `docs/lotes/aneel_fila_2026-11-16.json` (727 reuniões, da mais recente para a mais antiga).
| 17/11/2026 | ANEEL | 4 | 150 | wf_6190a8e4-c14 | parcial: parte dos analistas não gravou (modo de planejamento ativado durante o lote) |
| 17/11/2026 | ANEEL | 5 | 150 (`docs/lotes/aneel_lote5.json`, inclui os não gravados do lote 4) | wf_642a8778-40b | rodando |

**Atas da ANEEL:** o site das atas (www2.aneel.gov.br) responde com desafio anti-robô (Cloudflare). Não contornamos. Qualidade da ANEEL melhora pelas regras de proclamação no prompt (desde o lote 4) e por amostra de atas baixada à mão para conferência.

- 17/11/2026 · lote 5 concluído (150/150 válidas, 875 itens, 3.650 votos). Lote 6 lançado: run wf_4cf76a3b-7e4, task whq63j35e, 150 reuniões (lista em scratchpad lote6.json; retomar com resumeFromRunId).
- 17/11/2026 · lote 6 concluído (150/150, 667 itens, 2.801 votos). Lote 7 lançado: run wf_5be5043c-0da, task wgkzm4ao7, 150 das 210 restantes (as 60 finais vão no lote 8).
- 17/11/2026 · lote 7 (Opus) pausado pelo usuário com ~38 prontas. A partir daqui o padrão é **Sonnet** (model: sonnet no script). Lote 8: run wf_8848ffa5-bec, task w0o2am2q3, 150 reuniões; restam 22 para o lote 9.
- 18/11/2026 · corrigido o bug vista/não-votou em amostra.py e 05_indexar.py (votos 2018-2023: 77,2% -> 85,4%; 2024-2026 seguem 87,3%). Reanálise com Opus das reuniões ANEEL 2022-2023 (187 no total): lote 1/2 com 94, run wf_63e9521a-afa, task w6xeb0do1; lote 2/2 com as 93 restantes fica para depois.
- 18/11/2026 · reanálise Opus ANEEL 2022-2023: lote 1/2 concluído (94/94, 539 itens, 2.192 votos). Lote 2/2 lançado: run wf_ef0a9c60-2a0, task w3ucekkpj, 93 reuniões.
- 18/11/2026 · reanálise Opus ANEEL 2022-2023 lote 2/2 (93 reuniões) **pausada a pedido do usuário** (gasto de token), não por limite. 0/93 feitas. Retomar com Workflow resumeFromRunId wf_ef0a9c60-2a0 quando o usuário autorizar.

- 18/11/2026 · ANAC: usuário achou a playlist oficial "Reuniões da Diretoria Colegiada" (850 vídeos) no canal @OficialANAC — nossa coleta só tinha 11. Passar o comando `coletar_tudo_e_enviar.sh anac @OficialANAC --total` no Mac para recoletar com playlists. NÃO lançar análise até combinar o tamanho real pós-coleta. ANA (163 vs 158) está ok, diferença normal.
- 18/11/2026 · ARTESP: usuário pediu para abrir como agência nova (contato com Metrô-SP). Pesquisa do canal/diretoria/mandatos em andamento (agente a9f6143682d51a24e).

- 18/11/2026 · ARTESP: pesquisa achou que a diretoria delibera por "Deliberação" publicada no DOE-SP, com processo em SEI — NENHUM canal oficial do YouTube nem evidência de reunião gravada em vídeo foi localizado. Rascunho de mandatos em data/artesp/mandatos.json (incompleto, bloqueio de rede). SEM a gravação em vídeo, o método do projeto (trecho literal + link no minuto) não se aplica à ARTESP como está — avaliar com o usuário antes de seguir.

| 30/11/2026 | ANP/ANA/ANAC | lote 1 de ~6 | 100 (34 ANP, 33 ANA, 33 ANAC; fila em docs/lotes/fila_anp_ana_anac_2026-11-30.json, mais recentes primeiro) | analise-lote.js | iniciado. Teste (60) aprovado na conferência cega: ANP 100/100/100%, ANA 94/100/94%, ANAC 100/87/100% (relator/resultado/votos) |
| 30/11/2026 | ANP/ANA/ANAC | lote 2 | 100 (34/33/33) | analise-lote.js | iniciado; lote 1 concluído: 100/100 válidas |
| 30/11/2026 | ANP/ANA/ANAC | lote 3 | 100 (34/33/33) | analise-lote.js | iniciado; lote 2 concluído 100/100 |
| 02/12/2026 | ANA | lote final | 44 (as que faltavam) | analise-lote.js | iniciado |
| 02/12/2026 | ANVISA/ANS/ANATEL | lote de teste | 60 (20 por agência, mais recentes) | analise-lote.js | iniciado; fila completa em `docs/lotes/fila_anvisa_ans_anatel_2026-12-02.json`; depois conferência cega e lotes de 63 |

## Lote 07/12/2026: eventos ANPD (19) e ANATEL (70) + piloto ANATEL 2021–22 (8 reuniões)
- Eventos: 89 de 89 analisados (analista-evento, 4 por agente, 23 agentes), validados e indexados. ANPD 37 falas de diretor; ANATEL 111. A maioria das audiências/workshops não tem fala de conselheiro (registrado em `limites_da_analise`).
- **Custo**: declarado ≈0,3 M tokens; medido 1,68 M (≈5,6×, acima do teto de 1,5×; a trava não foi acionada a tempo porque o workflow rodou de uma vez). Lição: em lotes de eventos, rodar primeiro 1 agente e medir.
- Prompts `prompt_evento.txt` da ANATEL e da ANPD estavam copiados da ANTAQ (nome e lista de diretores errados): corrigidos antes do lote.
- Piloto: 8 reuniões (895ª, 897ª, 899ª, 900ª, 909ª–912ª; 2021–22), 40–110 mil tokens por reunião; 2–12 itens por reunião (a pauta aprovada em bloco não é descrita na gravação). Votos de «quem só acompanha» e o presidente da sessão são inferidos (legenda ruidosa). Conferência cega: ver `data/anatel/qualidade/anatel_piloto_2021_22/`.
- **Conferência cega do piloto ANATEL 2021–22** (12 itens, 6 reuniões, n pequeno): relator 91,7% (11/12), resultado 91,7% (11/12), voto por diretor 81,5% (44/54). Passa o critério (≥90% em relator e resultado), mas voto por diretor fica abaixo da faixa de 94–95% das outras agências: votos de quem só acompanha são inferidos (legenda sem rótulo de falante). Custo da conferência ≈0,16 M tokens. Próximo lote ANATEL (2021–24, ≈90 reuniões) só com aprovação do usuário.
- **Lote ANATEL 2021–22 (24 reuniões, 07/12/2026)**: custo medido ≈1,80 M tokens (declarado ≈1,6 M, 1,13×). Validadas 24/24, indexadas (ANATEL: 50 reuniões, 350 itens, 1.151 votos). **Conferência cega (38 itens, 19 reuniões)**: relator 89,5% (34/38), **resultado 71,1% (27/38)**, voto por diretor 78,8% (123/156). **Abaixo do critério de 90%: 2023–24 NÃO iniciado.** Divergências de resultado (11): itens informativos/extrapauta («outro» × «unânime»), vista × diligência × maioria e itens de bloco; a legenda não rotula falantes, então o que o conferente e o analista inferem difere. Resultado de 2021–22 deve ser lido como «indicativo»; antes de seguir, ajustar as regras de classificação em `data/anatel/prompt_analise.txt` e refazer a amostra.
