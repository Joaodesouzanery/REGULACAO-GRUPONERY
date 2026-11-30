# Quadro da diretoria + comparador

**O que é:** Todos os diretores em exercício lado a lado, superintendentes.

**Para quem:** Cliente; diagnóstico.

| | |
|---|---|
| Entrada | sigla |
| Como gerar | `python3 pipeline/relatorio_diretoria.py <ag>` |
| Saída | `documentos/agencias/<ag>/` |
| Skill | comparar-diretores |
| Cuidado | Mesmos indicadores para todos. |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
