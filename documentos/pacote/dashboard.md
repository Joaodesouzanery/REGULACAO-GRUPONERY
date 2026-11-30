# Dashboard de monitoramento

**O que é:** Painel com as camadas monitorar, analisar e antecipar (8 blocos), geral ou por cliente.

**Para quem:** Parceiros (Circle, IRIS); clientes grandes.

| | |
|---|---|
| Entrada | base consolidada |
| Como gerar | `python3 pipeline/dashboard_geral.py`; DEMO: `python3 pipeline/dashboard_demo.py [--parceiro circle|iris]` |
| Saída | `documentos/dashboard/index.html`; `documentos/dashboard/demo/` |
| Skill | — |
| Cuidado | Proposta: `documentos/produto/dashboard_monitoramento.md`; roteiro da DEMO: `documentos/produto/dashboard_demo.md`. Conferir que nenhum nome real escapou da máscara. |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
