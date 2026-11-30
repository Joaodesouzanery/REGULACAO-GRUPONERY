# Relatório para escritório de advocacia

**O que é:** Agenda, como a diretoria votou em pautas parecidas com as do escritório, acompanhamento.

**Para quem:** Escritórios e associações.

| | |
|---|---|
| Entrada | nome do escritório + temas |
| Como gerar | `python3 pipeline/relatorio_escritorio.py "<escritório>" --marca …` |
| Saída | `clientes/_prospeccao/<slug>/` |
| Skill | relatorio-escritorio |
| Cuidado | Prospecção só com `--interno`. |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
