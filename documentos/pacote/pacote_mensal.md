# Pacote mensal completo

**O que é:** Relatório da empresa + boletim + raio-X + agenda comparativa + planilha, com todas as checagens, copiado para `entrega/`.

**Para quem:** Cliente em contrato.

| | |
|---|---|
| Entrada | pasta do cliente + mês |
| Como gerar | `bash pipeline/pacote_mensal.sh clientes/<x>/<pasta> AAAA-MM` |
| Saída | `<pasta>/entrega/` |
| Skill | pacote-mensal |
| Cuidado | Roda densidade, falas, auditor e guardião de dados. |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
