# Pacote de documentos

Gerado por `python3 pipeline/guias_documentos.py`. Cada guia diz o que é, para quem, como gerar e o cuidado.

| Documento | Para quem | Como gerar |
|---|---|---|
| [Radar de Previsibilidade](radar_previsibilidade.md) | Cliente em piloto ou contrato; parceiros (Circle). | `python3 pipeline/radar.py <slug>` (`--novidades` para alerta) |
| [Relatório da empresa](relatorio_empresa.md) | Cliente; prospect quente. | `python3 pipeline/relatorio_empresa.py clientes/<x>/<pasta>` |
| [Boletim mensal](boletim_mensal.md) | Cliente em contrato. | `python3 pipeline/boletim_cliente.py clientes/<x>/<pasta> AAAA-MM` |
| [Raio-X dos processos](raio_x_processos.md) | Cliente em piloto ou contrato. | `python3 pipeline/raio_x.py clientes/<x>/<pasta>` |
| [Agenda e inteligência comparativa](agenda_comparativa.md) | Cliente em contrato. | `python3 pipeline/agenda_comparativa.py clientes/<x>/<pasta>` |
| [Monitoramento 8 blocos](monitoramento_8_blocos.md) | Piloto; cliente com processos específicos. | `python3 pipeline/monitor_8blocos.py clientes/<x>/<pasta> "<proc1>" "<proc2>"` |
| [Pacote mensal completo](pacote_mensal.md) | Cliente em contrato. | `bash pipeline/pacote_mensal.sh clientes/<x>/<pasta> AAAA-MM` |
| [Alerta pré-pauta](alerta_pre_pauta.md) | Cliente; fato urgente. | `python3 pipeline/alerta_pauta.py clientes/<x>/<pasta> --agencia antaq` |
| [Fato urgente (1 página)](fato_urgente.md) | Cliente em contrato. | Escrever com a skill `fato-urgente` (alerta pré-pauta quando for pauta) |
| [Dossiê de empresa/entidade](dossie_entidade.md) | Diagnóstico; prospect grande. | `python3 pipeline/dossie_entidade.py <ag> "<empresa>" "<tema>" "<título>" --marca … --nome … --debate-entidade …` |
| [Dossiê de ativo (terminal, concessão)](dossie_ativo.md) | Arrendatários, escritórios, investidores. | `python3 pipeline/dossie_ativo.py <ag> "<ativo>" "<título>" --marca …` |
| [Relatório para escritório de advocacia](relatorio_escritorio.md) | Escritórios e associações. | `python3 pipeline/relatorio_escritorio.py "<escritório>" --marca …` |
| [Panorama das agências reguladoras](panorama_agencias.md) | Marketing, abordagem, parceiros. | `python3 pipeline/documentos_agencia.py <ag>`; `python3 pipeline/diretorias_hoje.py`; `python3 pipeline/vacancias.py`; `python3 pipeline/transparencia.py` |
| [Demo de empresa (4 páginas)](demo_empresa.md) | Abordagem. | `python3 pipeline/demo_empresa.py <ag> "<Empresa>" "<alias1|alias2>"` (versão cheia: `previa_completa.py`) |
| [Demo de agência](demo_agencia.md) | Abordagem setorial; associações. | `python3 pipeline/relatorio_agencia.py <ag>` |
| [Quadro da diretoria + comparador](diretoria_comparador.md) | Cliente; diagnóstico. | `python3 pipeline/relatorio_diretoria.py <ag>` |
| [Stories e posts](stories_posts.md) | Instagram/LinkedIn. | `python3 pipeline/post_story.py radar|agencias|setores|sinais|verbos|todas` |
| [Dashboard de monitoramento](dashboard.md) | Parceiros (Circle, IRIS); clientes grandes. | `python3 pipeline/dashboard_geral.py`; DEMO: `python3 pipeline/dashboard_demo.py [--parceiro circle|iris]` |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
