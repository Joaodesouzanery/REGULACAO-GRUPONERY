# Stories e posts

**O que é:** Imagens 1080×1920 com palavra gigante e foto do setor (Radar, agências, setores, sinais, verbos) e carrosséis.

**Para quem:** Instagram/LinkedIn.

| | |
|---|---|
| Entrada | série |
| Como gerar | `python3 pipeline/post_story.py radar|agencias|setores|sinais|verbos|todas` |
| Saída | `documentos/marketing/stories/` |
| Skill | post-setor |
| Cuidado | Só número agregado; sem cliente, sem método de coleta. |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
