# Fato urgente (1 página)

**O que é:** O que aconteceu, por que importa ao cliente, o que fazer, evidência (fala e minuto ou ato do DOU).

**Para quem:** Cliente em contrato.

| | |
|---|---|
| Entrada | evento do dia |
| Como gerar | Escrever com a skill `fato-urgente` (alerta pré-pauta quando for pauta) |
| Saída | e-mail + PDF de 1 página |
| Skill | fato-urgente |
| Cuidado | Fato, não opinião; nunca atribuir motivo a diretor. |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
