# Dossiê de ativo (terminal, concessão)

**O que é:** Todas as deliberações sobre um ativo, empresas afetadas, voto de cada diretor e quadro de votos.

**Para quem:** Arrendatários, escritórios, investidores.

| | |
|---|---|
| Entrada | regex do ativo |
| Como gerar | `python3 pipeline/dossie_ativo.py <ag> "<ativo>" "<título>" --marca …` |
| Saída | `clientes/_prospeccao/<slug>/DEMO_<EMPRESA>.pdf` (flag `--demo`; sem ela, `dossie.pdf`) |
| Skill | ordem-cronologica |
| Cuidado | — |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
