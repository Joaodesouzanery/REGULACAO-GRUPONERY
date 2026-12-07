---
name: mandatos-no-chat
description: Responde no chat sobre mandatos de diretores de qualquer das 12 agências — nome completo, início, fim, dias decorridos e dias que faltam hoje, titular/substituto, ato do DOU e se a prova está conferida. Use quando o usuário mandar nomes, uma agência ou perguntar «quando acaba o mandato de X», «quem sai primeiro», «quantos dias faltam».
---
# Mandatos no chat
- `python3 pipeline/consulta.py prazos [--ag anac,antt] [--nome texto] [--todos] [--hoje AAAA-MM-DD]` (lê `data/<ag>/mandatos.json`; ANTT em `data/mandatos.json`). Sem `--todos` mostra só quem está em exercício hoje, ordenado por quem sai primeiro.
- Responda com a tabela do comando (nome completo, cargo/situação, início, fim e o tipo do fim: legal, do ato ou estimado, dias decorridos, dias que faltam, prova).
- A prova vem de `python3 pipeline/conferir_mandatos.py` (`documentos/agencias/conferencia_mandatos.md`): confirmado em 2 fontes (DOU + Senado), só DOU, só Senado, só agência, a confirmar. Diga o que está «a confirmar» e nunca preencha data sem fonte.
- Diretor-Geral primeiro; substitutos depois. Mandato que mudou: atualize `mandatos.json` com `ato_dou`, rode `diretorias_hoje.py` e `conferir_mandatos.py`.
- Termine com «Cobertura desta resposta».
