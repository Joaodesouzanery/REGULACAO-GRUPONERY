---
name: quadro-agencias
description: Quadro comparativo das 12 agências (vídeos no canal × com texto × analisados × falta analisar × sem legenda × última coleta × mandatos sem DOU × próxima reunião) e fila de análise por prioridade. Use quando perguntarem «temos tudo?», «o que falta analisar?», «a coleta da semana funcionou?», depois de cada lote do Mac e antes de decidir o que analisar.
---
# Quadro das agências
1. `git pull --no-edit` (traz o que o Mac coletou) → `bash pipeline/ag.sh <ag> python3 pipeline/05_indexar.py` das agências com vídeo novo.
2. `python3 pipeline/quadro_agencias.py` → `documentos/agencias/quadro_agencias.md` e `.csv` (versionados; mostre a tabela inteira ao usuário).
3. Leia a coluna **Alertas**: «sem vídeo novo há 45+ dias», «coleta com mais de 14 dias», «sem registro de coleta». Para cada alerta, confira no canal (pelo Mac) se a agência de fato não publicou; não conclua por conta própria.
4. **Coleta semanal funcionou?** compare `quadro_agencias.csv` antes e depois do pull: vídeos e «com texto» devem crescer juntos; vídeo crescendo sem texto = legenda indisponível (ver `sem_legenda.jsonl`, Whisper no Mac).
5. Fila de análise: ordem comercial ANEEL → ANP → ANTAQ → ANTT → ANM → ANAC → ANA → ANATEL → ANS → ANVISA. Para analisar, skill **analise-lote**.
6. Termine a resposta com o bloco «Cobertura desta resposta».
