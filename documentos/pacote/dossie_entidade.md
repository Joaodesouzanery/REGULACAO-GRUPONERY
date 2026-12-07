# Dossiê de empresa/entidade

**O que é:** Tudo que a diretoria decidiu que afeta uma empresa (como interessada ou citada na discussão do item), diretoria, votos, prazos, decisões recentes primeiro.

**Para quem:** Diagnóstico; prospect grande.

| | |
|---|---|
| Entrada | regex da empresa e do tema |
| Como gerar | `python3 pipeline/dossie_entidade.py <ag> "<empresa>" "<tema>" "<título>" --marca … --nome … --debate-entidade …` |
| Saída | `clientes/_prospeccao/<slug>/DEMO_<EMPRESA>.pdf` (flag `--demo`; sem ela, `dossie.pdf`) |
| Skill | ordem-cronologica, marca-relatorio |
| Cuidado | Conferir falso positivo de «citada na discussão»; excluir temas fora do recorte com `--excluir`. |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
