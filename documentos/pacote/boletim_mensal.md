# Boletim mensal

**O que é:** Mês em números, decisões por tema, vistas e divergências, quem relatou, empresas em pauta, diretoria e vagas, eventos, o que esperar.

**Para quem:** Cliente em contrato.

| | |
|---|---|
| Entrada | pasta do cliente + mês |
| Como gerar | `python3 pipeline/boletim_cliente.py clientes/<x>/<pasta> AAAA-MM` |
| Saída | `<pasta>/boletim_cliente_AAAA-MM.pdf` |
| Skill | boletim-mensal |
| Cuidado | Lembrete no dia 25. |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
