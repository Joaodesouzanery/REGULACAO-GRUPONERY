---
name: ordem-cronologica
description: Em todo documento de cliente ou prospect, decisões, casos, linhas do tempo de acompanhamento e listas de processos vêm das MAIS RECENTES para as mais antigas, e o documento diz até que reunião a base vai (e quais reuniões recentes ainda faltam). Use ao gerar ou revisar qualquer relatório, dossiê, radar ou alerta.
---
# Mais recentes primeiro
1. Listas de decisões, casos, itens e processos: ordem decrescente de data (`sorted(..., key=data, reverse=True)`).
   Exceção: «linha do tempo» histórica de um ativo pode ser crescente, mas o documento abre com as decisões mais recentes.
2. Antes de gerar: `git pull` e `python3 pipeline/faltantes.py` — confirmar a última reunião analisada da agência (`select max(data) from reunioes`) e listar no documento as reuniões mais novas que ainda não têm texto (ex.: «24ª e 25ª RPO de 2026 ainda sem legenda»).
3. Se houver reunião nova com texto e sem análise: preparar (`03_preparar.py`), analisar (analista-reuniao, Sonnet), indexar e só então gerar.
4. O agente `conferente-final` confere a ordem e a data da última reunião.
