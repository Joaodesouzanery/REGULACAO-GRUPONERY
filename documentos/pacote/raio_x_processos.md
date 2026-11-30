# Raio-X dos processos

**O que é:** Linha do tempo de cada processo do cliente, prazo esperado comparado a ≥ 20 casos parecidos, condicionantes com prazo.

**Para quem:** Cliente em piloto ou contrato.

| | |
|---|---|
| Entrada | `processos.json` do cliente |
| Como gerar | `python3 pipeline/raio_x.py clientes/<x>/<pasta>` |
| Saída | `<pasta>/raio_x.pdf` |
| Skill | raio-x-processos |
| Cuidado | Prazo é estimativa; dizer o n de casos comparados. |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
