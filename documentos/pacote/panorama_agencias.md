# Panorama das agências reguladoras

**O que é:** Por agência: números e temas, quem decide (mandatos e cadeiras), quanto tempo leva, transparência; e o quadro das 12 agências (diretorias hoje, vacância, transparência).

**Para quem:** Marketing, abordagem, parceiros.

| | |
|---|---|
| Entrada | base da agência |
| Como gerar | `python3 pipeline/documentos_agencia.py <ag>`; `python3 pipeline/diretorias_hoje.py`; `python3 pipeline/vacancias.py`; `python3 pipeline/transparencia.py` |
| Saída | `documentos/agencias/` |
| Skill | nova-agencia, vacancia-agencia, transparencia-agencias |
| Cuidado | Público: pode ir ao GitHub. |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
