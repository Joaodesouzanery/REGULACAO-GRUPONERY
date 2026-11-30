# Radar de Previsibilidade

**O que é:** 4 sinais por empresa, toda semana: (1) retirada de pauta com o motivo dito na sessão e o histórico do relator; (2) sucessão de diretoria (mandato vencendo, vaga, substituto, sabatina); (3) prazo real × prazo esperado; (4) consultas públicas abertas no setor.

**Para quem:** Cliente em piloto ou contrato; parceiros (Circle).

| | |
|---|---|
| Entrada | `data/radar/<slug>.json` (empresas, processos, temas, agências) |
| Como gerar | `python3 pipeline/radar.py <slug>` (`--novidades` para alerta) |
| Saída | `clientes/<slug>/radar/` |
| Skill | monitoramento-continuo, previsibilidade-regulatoria |
| Cuidado | Sinal 2 usa `documentos/agencias/diretorias_hoje.md` (regerar antes); sinais 1 e 4 dependem da coleta de sábado no Mac. |

**Antes de gerar:** perguntar a marca (skill `marca-relatorio`: IRIS + Grupo Nery, Circle + Grupo Nery ou só Grupo Nery). **Antes de enviar:** `python3 pipeline/auditar_falas.py <html>` + agente `auditor-respostas` + agente `conferente-final`; mais recentes primeiro (`ordem-cronologica`), Diretor-Geral primeiro (`ordem-diretoria`), sem prospecção, sem nome de advogado, sem insinuar motivo de diretor. Arquivos de cliente ficam em `clientes/` (fora do GitHub).
