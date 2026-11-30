# Alerta pré-pauta

**O que é:** Item do cliente na pauta publicada: relator, como cada diretor votou em casos parecidos, previsão rotulada.

**Para quem:** Cliente; fato urgente.

| | |
|---|---|
| Entrada | pasta do cliente + pauta nova |
| Como gerar | `python3 pipeline/alerta_pauta.py clientes/<x>/<pasta> --agencia antaq` |
| Saída | `<pasta>/alerta_<ag>_<reunião>.pdf` |
| Skill | alerta-pre-pauta |
| Cuidado | Enviar no mesmo dia em que a pauta sai. |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
