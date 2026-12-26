# Todos os documentos — o que temos e o que podemos fazer

*Gerado por `python3 pipeline/inventario_documentos.py` em 26/12/2026. Toda entrega pergunta a marca antes (IRIS, Circle ou só Grupo Nery) e passa por auditar_falas + auditor-respostas + conferente-final.*

## 1. Documentos que sabemos gerar

Guias passo a passo: `documentos/jornada/` (Abordagem → Diagnóstico → Piloto → Contrato mensal → Fato urgente) e `documentos/pacote/` (um guia por documento), gerados por `pipeline/guias_documentos.py`.

| Grupo | Documento | O que traz | Script (`pipeline/`) | Skill |
|---|---|---|---|---|
| Cliente (pacote mensal) | **Relatório da empresa** | processos, calendário, diretoria com foto/minibio/mandato, decisões do setor, previsão com backtest | `relatorio_empresa.py / relatorio_nery.py` | relatorio-empresa |
| Cliente (pacote mensal) | **Boletim mensal** | mês em números, decisões por tema, vistas, divergências, empresas em pauta, diretoria | `boletim_cliente.py / boletim.py` | boletim-mensal |
| Cliente (pacote mensal) | **Raio-X dos processos** | linha do tempo, prazo esperado × ≥20 semelhantes, condicionantes | `raio_x.py` | raio-x-processos |
| Cliente (pacote mensal) | **Agenda comparativa** | próximas pautas, precedentes, contradições | `agenda_comparativa.py` | agenda-comparativa |
| Cliente (pacote mensal) | **Planilha do cliente** | votos, processos e prazos em Excel | `planilha_cliente.py / planilha_votos.py` | pacote-mensal |
| Cliente (pacote mensal) | **Pacote completo (4 PDFs + planilha)** | os quatro acima com todas as checagens | `bash pacote_mensal.sh` | pacote-mensal |
| Cliente (sob demanda) | **Monitoramento de processos — 8 blocos** | 1 a 3 processos do cliente em 8 visões | `monitor_8blocos.py` | monitoramento-8-blocos |
| Cliente (sob demanda) | **Relatório para escritório de advocacia** | agenda, como a diretoria votou em pautas parecidas, acompanhamento | `relatorio_escritorio.py --marca` | relatorio-escritorio |
| Cliente (sob demanda) | **Dossiê de empresa/entidade** | processos e decisões que afetam a empresa (como interessada ou citada na discussão), diretoria, votos, prazos | `dossie_entidade.py` | ordem-cronologica |
| Cliente (sob demanda) | **Dossiê de ativo (terminal, concessão)** | todas as deliberações sobre o ativo, empresas afetadas, quadro de votos | `dossie_ativo.py` | ordem-cronologica |
| Cliente (sob demanda) | **Dossiê de perguntas com evidência** | N perguntas → 1 página por pergunta, fala literal e link no minuto | `relatorio_v2.py` | relatorio-cliente |
| Cliente (sob demanda) | **Quadro da diretoria + comparador** | todos os diretores lado a lado, superintendentes | `relatorio_diretoria.py` | comparar-diretores |
| Cliente (contínuo) | **Radar de Previsibilidade (semanal)** | 4 sinais: pauta, retirada, sucessão de diretoria, prazo × esperado | `radar.py` | monitoramento-continuo |
| Cliente (contínuo) | **Alerta pré-pauta** | item do cliente na pauta: relator, votos em casos parecidos, previsão (inferência) | `alerta_pauta.py` | alerta-pre-pauta |
| Cliente (contínuo) | **Indicador de retirada de pauta** | retiradas por relator e por empresa | `retiradas.py` | previsibilidade-regulatoria |
| Agência (público) | **Panorama da agência** | números, temas, quem decide, quanto tempo leva | `documentos_agencia.py / relatorio_agencia.py` | nova-agencia |
| Agência (público) | **Diretorias hoje (12 agências)** | quem está, fim de mandato, ato no DOU, vagas, fins em 6 meses | `diretorias_hoje.py` | atualizar-mandatos |
| Agência (público) | **Vacância de diretoria** | dias-cadeira vagos, comparativo | `vacancias.py` | vacancia-agencia |
| Agência (público) | **Transparência comparada** | nota por critério, 12 agências | `transparencia.py` | transparencia-agencias |
| Agência (público) | **Faltantes / completude** | vídeos no canal × com texto × analisados | `faltantes.py / completude` | completude |
| Agência (público) | **Exportações (CSV, XLSX, banco)** | reuniões, itens, votos, falas, trechos | `organizar.py` | cuidados-pipeline |
| Agência (público) | **Dashboard geral** | 8 abas, filtro por empresa/período/agência | `dashboard_geral.py` | — |
| Comercial | **Apresentação institucional + one-pager** | posicionamento e produtos | `apresentacao_nery.py` | proposta-comercial |
| Comercial | **Demo de prospecção (4 páginas)** | gancho com dado público da empresa-alvo | `demo_empresa.py` | demo-prospect |
| Comercial | **Prévia completa gratuita** | versão cheia para converter prospect | `previa_completa.py` | proposta-comercial |
| Comercial | **Posts/carrossel** | números agregados por setor | `—` | post-setor |
| Comercial | **Stories 1080×1920 (palavra gigante com foto)** | Radar, agências, setores, sinais, verbos | `post_story.py` | post-setor |
| Cliente (contínuo) | **Fato urgente (1 página, no mesmo dia)** | o que aconteceu, por que importa, o que fazer, evidência | `— (texto) + alerta_pauta.py` | fato-urgente |
| Agência (público) | **Demo de agência** | diretoria, temas, prazos, retiradas, falas no minuto | `relatorio_agencia.py` | demo-agencia |
| Comercial | **Planilha de prospects com contatos** | empresas-alvo, motivo, contato institucional | `contatos_xlsx.py` | prospeccao |
| Contratos | **Minuta parceiro / cliente final / DPA** | cláusulas e checklist | `documentos/contratos/` | contratos |

## 2. Possibilidades de documentos novos

| Documento | Para quem | O que já temos | O que falta |
|---|---|---|---|
| **Dossiê de entidade para outras empresas (CCR, EcoRodovias, Vinci, aéreas, portos)** | concessionárias, Circle | gerador pronto (dossie_entidade.py) | só escolher a regex da empresa e a marca |
| **Dossiê de ativo para outros terminais/rodovias/aeroportos** | arrendatários, escritórios | gerador pronto (dossie_ativo.py) | lista de ativos-alvo |
| **Mapa de tema multiagência (ex.: reequilíbrio em ANTT × ANTAQ × ANAC)** | escritórios, associações | mapa_tema.py por agência | juntar agências num PDF |
| **Radar de sanções e recursos de multa** | empresas multadas | votos em recursos, prazos | CSV de multas (ANTT/ANP confirmados) |
| **Monitor de consultas públicas** | empresas reguladas, associações | voto/fala no item que aprova a norma | tabelas de contribuição por CNPJ |
| **Calendário de obrigações regulatórias** | compliance | condicionantes com prazo | cadastro de obrigações por setor |
| **Risco TCU e judicial por tema** | jurídico | itens decididos por tema | acórdãos TCU, DataJud |
| **Benchmark do mesmo tema entre agências (estudo)** | governo, associações | vacância, transparência, prazos, votos | agendas regulatórias |
| **Perfil de um diretor recém-nomeado (sabatina + primeiros votos)** | todos os clientes do setor | falas, votos, Senado/DOU | nada: gerar a cada nomeação |
| **Relatório de sucessão de diretoria (quem sai em 6 meses e o efeito na pauta)** | Circle, concessionárias | diretorias_hoje.md, previsão de voto | nada |
| **Boletim setorial público (marketing)** | LinkedIn | números agregados | revisão comercial |
| **Relatórios ANP, ANA e ANAC** | energia, saneamento, aviação | vídeos coletados | análise dos lotes |

Detalhes de preço e prioridade: `documentos/produto/catalogo_entregas.md` e `documentos/comercial/produtos_empresas_reguladas.md`.

## 3. Inventário de arquivos no repositório

### Documentos prontos (comercial, contratos, agências, produto, marketing) — `documentos/` (153 arquivos)

- `documentos/`: README.md
- `documentos/agencias/aneel/`: panorama_aneel.html, panorama_aneel.pdf
- `documentos/agencias/anm/`: panorama_anm.html, panorama_anm.pdf
- `documentos/agencias/antaq/`: panorama_antaq.html, panorama_antaq.pdf
- `documentos/agencias/antt/`: panorama_antt.html, panorama_antt.pdf
- `documentos/agencias/`: auditoria_mandatos.md, auditoria_quorum.md, conferencia_inventario.md, conferencia_mandatos.md, dados_abertos_e_normas.md, diretorias_e_mandatos.html, diretorias_e_mandatos.pdf, diretorias_hoje.md, faltantes.md, mandatos_todos.csv, mandatos_todos.md, prazos_mandatos.md, provas_mandatos.csv, provas_mandatos.md, quadro_agencias.csv, quadro_agencias.md, quorum_hoje.md, quorum_medido.md, transparencia_agencias.md, vacancia_12_agencias.md, valor_analises.md
- `documentos/comercial/`: IRIS_SIMULACAO_INTERNA_cotas.docx, IRIS_pacotes_processos_agencias.docx, IRIS_servico_monitoramento_cotas.docx, apresentacao_grupo_nery.html, apresentacao_grupo_nery.pdf, casos_detalhados.md, concorrentes.md, contatos_escritorios_associacoes.csv, contatos_portos_energia_mineracao.csv, contatos_rodovias_aviacao.csv, copy_inteligencia_regulatoria.md, emails.md, empresas_por_agencia.csv, empresas_por_agencia.md, estrategia.md, exemplos_de_valor.md, one_pager_grupo_nery.html, one_pager_grupo_nery.pdf, pesquisa_dados_alto_impacto.md, plano_clientes_circle.md, precos.md, produto_compliance_regulatorio.md, produtos_empresas_reguladas.md, prospects.csv, prospects.xlsx, prospects_contatos.xlsx, prospects_painel.xlsx, referencia_palantir.md, valor_e_produtos.md
- `documentos/contratos/`: checklist_contrato.md, clausulas_cliente_final.md, clausulas_parceiro.md, dpa_lgpd.md
- `documentos/dashboard/demo/`: index.html, index_circle.html, index_iris.html
- `documentos/dashboard/`: index.html
- `documentos/exemplos/`: dashboard_exemplo_santos_brasil.html
- `documentos/jornada/`: 01_abordagem.md, 02_diagnostico.md, 03_piloto.md, 04_contrato_mensal.md, 05_fato_urgente.md, README.md
- `documentos/marketing/briefings/`: _comum.md, diretorias_incompletas.md, produtos_grupo_nery.md
- `documentos/marketing/`: carrossel_cs_portos.md, ecossistema_posts.md, post_grupo_nery.md, posts_inteligencia_regulatoria.md, posts_servicos.md
- `documentos/marketing/stories/agencias/`: 01_antaq.jpg, 02_antt.jpg, 03_aneel.jpg, 04_anm.jpg, 05_anp.jpg
- `documentos/marketing/stories/radar/`: 01_radar.jpg, 02_retirada.jpg, 03_sucessao.jpg, 04_prazo.jpg, 05_consulta.jpg
- `documentos/marketing/stories/setores/`: 01_portos.jpg, 02_energia.jpg, 03_rodovias.jpg, 04_mineracao.jpg
- `documentos/marketing/stories/sinais/`: 01_retirada.jpg, 02_sucessao.jpg, 03_prazo.jpg, 04_consulta.jpg
- `documentos/marketing/stories/verbos/`: 01_monitorar.jpg, 02_analisar.jpg, 03_antecipar.jpg
- `documentos/pacote/`: README.md, agenda_comparativa.md, alerta_pre_pauta.md, boletim_mensal.md, dashboard.md, demo_agencia.md, demo_empresa.md, diretoria_comparador.md, dossie_ativo.md, dossie_entidade.md, fato_urgente.md, monitoramento_8_blocos.md, pacote_mensal.md, panorama_agencias.md, radar_previsibilidade.md, raio_x_processos.md, relatorio_empresa.md, relatorio_escritorio.md, stories_posts.md
- `documentos/produto/`: README.md, catalogo_entregas.md, como_comecar.md, conhecimento.md, dashboard_demo.md, dashboard_monitoramento.md, modelo_comercial.md, novas_agencias.md, operacao.md, publico_alvo.md, roadmap.md, situacao_dados.md
- `documentos/projetos/diretorias_incompletas/`: README.md, cobertura.md, diretorias_incompletas.auditoria_falas.json, diretorias_incompletas.html, diretorias_incompletas.pdf, pedido_lai.md, processos_parados.html, processos_parados.pdf
- `documentos/projetos/diretorias_incompletas/atas/`: README.md
- `documentos/projetos/diretorias_incompletas/atas/anp/`: 2026-04-02_ata-1179.pdf
- `documentos/projetos/diretorias_incompletas/atas/antt/`: 2026-12-16_pauta-1048.pdf
- `documentos/projetos/diretorias_incompletas/planilhas/imprensa/`: itens_sem_decisao.csv, parados_por_falta_de_voto.csv, pendentes.csv
- `documentos/projetos/diretorias_incompletas/planilhas/`: itens_sem_decisao.csv, itens_sem_decisao.json, parados_por_falta_de_voto.csv, pendentes.csv, sessoes.csv

### Documentação interna (roteiro, métodos, Mac, lotes, leis) — `docs/` (316 arquivos)

- `docs/`: AUDITORIA.md, AUDITORIA_dados.json, AUDITORIA_respostas.md, BAIXAR_DOU_NO_MAC.md, CONTINUAR.md, DOCUMENTOS.md, HISTORICO_E_DECISOES.md, LEVAR_PARA_OUTRA_CONTA.md, MAC_COMANDOS.md, MAPA.md, NO_GITHUB.md, OUTRAS_AGENCIAS.md, PACOTE_CLIENTE_SPEC.md, PLANOS_E_DOCUMENTOS.md, PLANOS_E_DOCUMENTOS.xlsx, PRODUTO_CONSULTORIA.md, PRODUTO_COTAS_DOCUMENTOS.md, SABADO.md, checagem_mensal.md, erros_documentos.md, lotes.md, metodologia.md, perguntas_modelo.md, tarefa_semanal.txt
- `docs/leis/`: README.md, dl-4657-1942-lindb.md, lei-10233-2001.md, lei-12527-2011-lai.md, lei-12813-2013.md, lei-12815-2013.md, lei-12846-2013.md, lei-13575-2017.md, lei-13709-2018-lgpd.md, lei-13848-2019.md, lei-9427-1996.md, lei-9478-1997.md, lei-9784-1999.md, lei-9986-2000.md, quorum_agencias.md
- `docs/lotes/`: analise-lote-aneel.js, analise-lote.js, aneel_fila_2026-11-16.json, aneel_lote3.json, aneel_lote4.json, aneel_lote5.json, aneel_restante.json, fila_anp_ana_anac_2026-11-30.json, fila_anvisa_ans_anatel_2026-12-02.json, onda1_2026-12-07.json, onda2_2026-12-08.json, reanalise-lote-aneel-opus.js, wf_73310614-164.json
- `docs/marca/agencias/`: ana.png, ana_claro.png, ana_claro_folha.png, ana_semfundo.png, ana_semfundo_folha.png, anac.png, anac_claro.png, anac_claro_folha.png, anac_semfundo.png, anac_semfundo_folha.png, anatel.png, anatel_claro.png, anatel_claro_folha.png, anatel_semfundo.png, anatel_semfundo_folha.png, ancine.png, ancine_claro.png, ancine_claro_folha.png, ancine_semfundo.png, ancine_semfundo_folha.png, aneel.png, aneel_claro.png, aneel_claro_folha.png, aneel_semfundo.png, aneel_semfundo_folha.png, anm.jpg, anm_claro.png, anm_claro_folha.png, anm_semfundo.png, anm_semfundo_folha.png, anp.jpg, anp_claro.png, anp_claro_folha.png, anp_semfundo.png, anp_semfundo_folha.png, anpd.png, anpd_claro.png, anpd_claro_folha.png, anpd_semfundo.png, anpd_semfundo_folha.png … (+26)
- `docs/marca/circle/`: logo_circle_branco.png, logo_circle_preto.png
- `docs/marca/clientes/`: brasilcom.png, brasilcom_claro.png, brasilcom_claro_folha.png, brasilcom_semfundo.png, brasilcom_semfundo_folha.png, copa-energia.jpg, copa-energia_claro.png, copa-energia_semfundo.png, epe.png, epe_claro.png, epe_claro_folha.png, epe_semfundo.png, epe_semfundo_folha.png, franklin.jpg, franklin_claro.png, franklin_claro_folha.png, franklin_semfundo.png, franklin_semfundo_folha.png, huawei.png, huawei_branco.png, huawei_claro.png, huawei_claro_folha.png, huawei_semfundo.png, huawei_semfundo_folha.png, ons.jpeg, ons_claro.png, ons_semfundo.png, vmb-advogados.png, vmb-advogados_claro.png, vmb-advogados_claro_folha.png, vmb-advogados_semfundo.png, vmb-advogados_semfundo_folha.png
- `docs/marca/fontes/`: anton-latin-400-normal.woff2, oswald-latin-400-normal.woff2, oswald-latin-700-normal.woff2
- `docs/marca/grupo_nery/`: logo_azul.png, logo_branco.png, logo_preto.png, simbolo_branco.png, simbolo_lilas.png
- `docs/marca/ilustracoes/`: ana_claro.png, ana_escuro.png, anac_claro.png, anac_escuro.png, anatel_claro.png, anatel_escuro.png, ancine_claro.png, ancine_escuro.png, aneel_claro.png, aneel_escuro.png, anm_claro.png, anm_escuro.png, anp_claro.png, anp_escuro.png, anpd_claro.png, anpd_escuro.png, ans_claro.png, ans_escuro.png, antaq_claro.png, antaq_escuro.png, antt_claro.png, antt_escuro.png, anvisa_claro.png, anvisa_escuro.png
- `docs/marca/iris/`: logo_iris_azul.png, logo_iris_branco.png
- `docs/marca/`: logo_grupo_nery.png
- `docs/marca/setores/`: CREDITOS.md, barragens.jpg, capa_processos_parados.jpg, energia.jpg, ferrovias.jpg, foco.json, kit.json, mineracao.jpg, mosaico_quorum.jpg, navegacao.jpg, onibus.jpg, portos.jpg, rodovias.jpg
- `docs/marca/setores/kit/`: agua.svg, agua_capa.jpg, agua_divisor_1.jpg, agua_divisor_2.jpg, combustiveis_capa.jpg, combustiveis_divisor_1.jpg, combustiveis_divisor_2.jpg, combustiveis_folha.jpg, energia.svg, energia_capa.jpg, energia_divisor_1.jpg, energia_divisor_2.jpg, ferrovias.svg, ferrovias_capa.jpg, ferrovias_divisor_1.jpg, ferrovias_divisor_2.jpg, folha.jpg, glp_capa.jpg, glp_divisor_1.jpg, glp_divisor_2.jpg, glp_folha.jpg, mineracao.svg, mineracao_capa.jpg, mineracao_divisor_1.jpg, mineracao_divisor_2.jpg, petroleo_gas.svg, petroleo_gas_capa.jpg, petroleo_gas_divisor_1.jpg, petroleo_gas_divisor_2.jpg, portos.svg, portos_capa.jpg, portos_divisor_1.jpg, portos_divisor_2.jpg, rodovias.svg, rodovias_capa.jpg, rodovias_divisor_1.jpg, rodovias_divisor_2.jpg, telecom_capa.jpg, telecom_divisor_1.jpg, telecom_divisor_2.jpg … (+1)
- `docs/marca/setores/opcoes/`: aviacao_civil_1.jpg, barragens_1.jpg, barragens_2.jpg, barragens_3.jpg, barragens_r2_1.jpg, barragens_r2_2.jpg, barragens_r2_3.jpg, cinema_1.jpg, cinema_2.jpg, energia_1.jpg, energia_2.jpg, ferrovias_1.jpg, ferrovias_2.jpg, ferrovias_3.jpg, folha_quorum.jpg, folha_r2.jpg, mineracao_1.jpg, mineracao_2.jpg, mineracao_3.jpg, mineracao_r2_1.jpg, mineracao_r2_2.jpg, mineracao_r2_3.jpg, navegacao_1.jpg, navegacao_2.jpg, navegacao_3.jpg, onibus_1.jpg, onibus_2.jpg, onibus_3.jpg, onibus_r2_1.jpg, onibus_r2_2.jpg, portos_1.jpg, portos_2.jpg, portos_3.jpg, protecao_dados_1.jpg, protecao_dados_2.jpg, rodovias_1.jpg, rodovias_2.jpg, rodovias_3.jpg, rodovias_r2_1.jpg, rodovias_r2_2.jpg … (+5)
- `docs/marca/setores/recortes/`: barragens_capa.jpg, barragens_cartao.jpg, barragens_painel.jpg, energia_capa.jpg, energia_cartao.jpg, energia_painel.jpg, ferrovias_capa.jpg, ferrovias_cartao.jpg, ferrovias_painel.jpg, mineracao_capa.jpg, mineracao_cartao.jpg, mineracao_painel.jpg, navegacao_capa.jpg, navegacao_cartao.jpg, navegacao_painel.jpg, onibus_capa.jpg, onibus_cartao.jpg, onibus_painel.jpg, portos_capa.jpg, portos_cartao.jpg, portos_painel.jpg, rodovias_capa.jpg, rodovias_cartao.jpg, rodovias_painel.jpg
- `docs/referencias/`: README.md, logistica-folheto-company-profile.avif, logistica-folheto-maritimo-azul.jpg, logistica-site-azul-transport-logistics.jpg, logistica-site-laranja-russo.jpg, logistica-site-verde-logisticexpert.jpg

### Árvore organizada por agência (exportações, diretores, temas) — `agencias/` (150 arquivos)

- `agencias/`: README.md, VACANCIA_AGENCIAS.md
- `agencias/ana/qualidade/`: conferencia_ana_teste.csv, conferencia_ana_teste.md
- `agencias/anac/mandatos/`: README.md, vacancias.csv
- `agencias/anac/qualidade/`: conferencia_anac_teste.csv, conferencia_anac_teste.md
- `agencias/anatel/mandatos/`: README.md, vacancias.csv
- `agencias/anatel/qualidade/`: conferencia_anatel_2021_22_b.csv, conferencia_anatel_2021_22_b.md, conferencia_anatel_2021_22_c.csv, conferencia_anatel_2021_22_c.md, conferencia_anatel_2021_22_lote.csv, conferencia_anatel_2021_22_lote.md, conferencia_anatel_lote60.csv, conferencia_anatel_lote60.md, conferencia_anatel_lote60_b.csv, conferencia_anatel_lote60_b.md, conferencia_anatel_onda1.csv, conferencia_anatel_onda1.md, conferencia_anatel_piloto_2021_22.csv, conferencia_anatel_piloto_2021_22.md, conferencia_anatel_teste.csv, conferencia_anatel_teste.md
- `agencias/aneel/`: COBERTURA.md, README.md, inventario.jsonl, mandatos.json, sem_transcricao.md
- `agencias/aneel/exportacoes/`: falas_audiencias.csv, itens.csv, reunioes.csv, votos.csv, votos_diretores.xlsx
- `agencias/aneel/mandatos/`: README.md, vacancias.csv
- `agencias/aneel/qualidade/`: conferencia_aneel_2018_2023.csv, conferencia_aneel_2018_2023.md, conferencia_aneel_2024_2026.csv, conferencia_aneel_2024_2026.md, conferencia_aneel_clipes_2018.csv, conferencia_aneel_clipes_2018.md, conferencia_eventos.csv, conferencia_eventos.md, conferencia_eventos_trechos.csv
- `agencias/anm/`: COBERTURA.md, README.md, inventario.jsonl, mandatos.json, sem_transcricao.md
- `agencias/anm/apresentacao/`: perguntas.md, relatorio.html, relatorio.pdf
- `agencias/anm/apresentacao/respostas/`: 01.md, 02.md, 03.md, 04.md, 05.md, 06.md, 07.md, 08.md, 09.md, 10.md, 11.md, 12.md, 13.md
- `agencias/anm/boletins/`: boletim_anm_2026-10.pdf
- `agencias/anm/diretoria/`: diretoria_anm.html, diretoria_anm.pdf
- `agencias/anm/exportacoes/`: falas_audiencias.csv, itens.csv, reunioes.csv, votos.csv, votos_diretores.xlsx
- `agencias/anm/mandatos/`: README.md, vacancias.csv
- `agencias/anm/qualidade/`: README.md, conferencia_anm_2019_2026.csv, conferencia_anm_2019_2026.md, conferencia_eventos_trechos.csv, cruzamento_atas.csv, cruzamento_atas.md
- `agencias/anp/qualidade/`: conferencia_anp_teste.csv, conferencia_anp_teste.md, conferencia_eventos.csv, conferencia_eventos.md, conferencia_eventos_trechos.csv
- `agencias/anpd/qualidade/`: conferencia_atas_cd.md
- `agencias/ans/qualidade/`: conferencia_ans_2018_22.csv, conferencia_ans_2018_22.md, conferencia_ans_onda1.csv, conferencia_ans_onda1.md, conferencia_ans_onda2.csv, conferencia_ans_onda2.md, conferencia_ans_teste.csv, conferencia_ans_teste.md
- `agencias/antaq/`: COBERTURA.md, README.md, inventario.jsonl, mandatos.json, sem_transcricao.md
- `agencias/antaq/boletins/`: boletim_antaq_2026-10.pdf
- `agencias/antaq/diretoria/`: diretoria_antaq.html, diretoria_antaq.pdf
- `agencias/antaq/exportacoes/`: falas_audiencias.csv, itens.csv, reunioes.csv, votos.csv, votos_diretores.xlsx
- `agencias/antaq/mandatos/`: README.md, vacancias.csv
- `agencias/antaq/qualidade/`: conferencia_antaq_2015_2018.csv, conferencia_antaq_2015_2018.md, conferencia_antaq_2019_2026.csv, conferencia_antaq_2019_2026.md
- `agencias/antt/`: COBERTURA.md, README.md, inventario.jsonl, mandatos.json, sem_transcricao.md
- `agencias/antt/boletins/`: boletim_antt_2026-10.pdf
- `agencias/antt/exportacoes/`: falas_audiencias.csv, itens.csv, reunioes.csv, votos.csv, votos_diretores.xlsx
- `agencias/antt/mandatos/`: README.md, vacancias.csv
- `agencias/antt/qualidade/`: README.md, conferencia_2019_2024_b.csv, conferencia_2019_2024_b.md, conferencia_2025_2026.csv, conferencia_2025_2026.md, conferencia_amostra.csv, conferencia_amostra.md, conferencia_antt_c_2019_2026.csv, conferencia_antt_c_2019_2026.md, conferencia_eventos.csv, conferencia_eventos.md, conferencia_eventos_trechos.csv
- `agencias/anvisa/qualidade/`: conferencia_anvisa_2018_22.csv, conferencia_anvisa_2018_22.md, conferencia_anvisa_onda1.csv, conferencia_anvisa_onda1.md, conferencia_anvisa_onda2.csv, conferencia_anvisa_onda2.md, conferencia_anvisa_teste.csv, conferencia_anvisa_teste.md

### Entregas a clientes e prospects — `clientes/` (fora do GitHub)

11 PDFs gerados localmente; nomes e dados de cliente não são listados aqui (LGPD e confidencialidade).

