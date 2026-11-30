# Demo de empresa (4 páginas)

**O que é:** Gancho comercial com dado público da empresa-alvo.

**Para quem:** Abordagem.

| | |
|---|---|
| Entrada | nome e aliases da empresa |
| Como gerar | `python3 pipeline/demo_empresa.py <ag> "<Empresa>" "<alias1|alias2>"` (versão cheia: `previa_completa.py`) |
| Saída | `clientes/demo/` |
| Skill | demo-prospect, proposta-comercial |
| Cuidado | Revisor-comercial antes de enviar. |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
