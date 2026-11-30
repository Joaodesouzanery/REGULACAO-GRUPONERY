# Relatório da empresa

**O que é:** Processos e calendário, diretoria com foto/minibio/mandato, decisões do setor, previsão com backtest, cobertura.

**Para quem:** Cliente; prospect quente.

| | |
|---|---|
| Entrada | `clientes/<x>/<pasta>/empresa.json` |
| Como gerar | `python3 pipeline/relatorio_empresa.py clientes/<x>/<pasta>` |
| Saída | `<pasta>/relatorio_empresa.pdf` |
| Skill | relatorio-empresa |
| Cuidado | Previsão sempre rotulada como inferência, com n e backtest. |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
