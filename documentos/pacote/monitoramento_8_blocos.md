# Monitoramento 8 blocos

**O que é:** Para 1–3 processos: visão geral, mapeamento, prazo, agenda, agência, busca, comparativa, visão do cliente.

**Para quem:** Piloto; cliente com processos específicos.

| | |
|---|---|
| Entrada | `processos.json` + nº dos processos |
| Como gerar | `python3 pipeline/monitor_8blocos.py clientes/<x>/<pasta> "<proc1>" "<proc2>"` |
| Saída | `<pasta>/monitor_8blocos.pdf` |
| Skill | monitoramento-8-blocos |
| Cuidado | Movimentação SEI vem do cliente ou consulta pública (Mac). |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
