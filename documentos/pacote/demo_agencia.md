# Demo de agência

**O que é:** Apresentação da agência para quem atua no setor: diretoria, temas, prazos, retiradas e exemplos de fala no minuto.

**Para quem:** Abordagem setorial; associações.

| | |
|---|---|
| Entrada | sigla da agência |
| Como gerar | `python3 pipeline/relatorio_agencia.py <ag>` |
| Saída | `documentos/agencias/<ag>/` |
| Skill | demo-agencia |
| Cuidado | Só dado agregado e público. |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
