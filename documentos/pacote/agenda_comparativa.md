# Agenda e inteligência comparativa

**O que é:** Próximas pautas nos temas do cliente, precedentes (como a diretoria já votou) e possíveis contradições.

**Para quem:** Cliente em contrato.

| | |
|---|---|
| Entrada | pasta do cliente + pautas publicadas |
| Como gerar | `python3 pipeline/agenda_comparativa.py clientes/<x>/<pasta>` |
| Saída | `<pasta>/agenda_comparativa.pdf` |
| Skill | agenda-comparativa, casos-semelhantes |
| Cuidado | Contradição é inferência: mostrar as duas justificativas lado a lado. |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
