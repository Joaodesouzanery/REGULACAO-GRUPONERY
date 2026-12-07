# Checagem do dia 1 — texto para colar no chat (todo mês)

> Checagem mensal: rode a skill `checagem-mensal` para ANTT, ANM e ANTAQ (e, se der tempo, as demais agências de `data/mandatos_agencias.json`). Comece por `python3 pipeline/checagem_mensal.py` e `python3 pipeline/senado_indicacoes.py --atualizar` (Senado, abre da nuvem). Confira no gov.br da agência e em notícias o que mudou no último mês (nomeações, reconduções, renúncias, substitutos, vagas, superintendentes). O DOU do mês anterior vem do Mac (`baixar_dou_mac.py --dias 35`, arquivos em `data/fontes_dou/`): se ainda não chegou, siga sem ele e marque «ato a confirmar». Atualize mandatos/vacâncias/bios/superintendentes com fonte (sem ato: `ato_dou` null, `ato_status` `nao_localizado`, `fonte_alternativa` e `verificar`), rode `python3 pipeline/diretorias_hoje.py`, regenere os PDFs de diretoria (`python3 pipeline/relatorio_diretoria.py <ag>`) e me diga o que mudou. Commit e push.

## Fluxo de mandatos, DOU e diretoria (por cadência)

| Cadência | Fonte principal | Fonte de conferência | Quem roda | Sem ato (ainda) |
|---|---|---|---|---|
| **Semanal** (Radar, bloco 2 «Sucessão»; Panorama, bloco 4 «Diretoria») | Senado: `python3 pipeline/senado_indicacoes.py --atualizar` grava `data/sabatinas.json` (sabatina, votação, DOU citado pelo Senado) | DOU dos últimos 7–14 dias por agência: `python3 pipeline/baixar_dou_mac.py --dias 14` (**Mac**, manual; ainda sem automação) | Senado: chat/nuvem. DOU: o usuário no Mac | A Sucessão mostra só o que o Senado informa, com a data da última atualização; nada de data ou ato inventados |
| **Dia 1** (checagem mensal) | DOU do mês anterior, `DO2` + `DO2E`: `python3 pipeline/baixar_dou_mac.py --todas --dias 35` (**Mac**) | gov.br da agência (composição da diretoria) + Senado (`senado_indicacoes.py --atualizar`) | DOU: usuário no Mac («mandei o DOU»). Resto: chat/nuvem | Fecha vacâncias, substitutos e `cadeiras.json`; o que o DOU não confirmou fica «ato a confirmar» até a próxima rodada |

Fontes que **abrem** da nuvem: Senado (`legis.senado.leg.br/dadosabertos/processo?sigla=MSF&ano=AAAA` e `www25.senado.leg.br`), gov.br das agências (se vier HTTP 429, tente de novo mais tarde) e notícias. **Bloqueadas** da nuvem: in.gov.br, INLABS, Planalto, DOE-SP, ARTESP e ALESP; não perca tempo tentando. Ato do DOU só entra se veio do Mac (`data/fontes_dou/<ag>/`, `data/auditoria_mandatos/dou/`) ou de PDF que o usuário mandou. A ARTESP é estadual (DOE-SP): fora do `baixar_dou_mac.py` e fora do `senado_indicacoes.py`.

## Nos documentos do cliente
- **Doc1 «Diretoria e mandatos»** (`relatorio_diretoria.py`): por linha, o **tipo, a data e o link do ato** (decreto, portaria, termo). Vaga mostra «**vaga desde** <data>» e a fonte. Mandato sem ato mostra «**ato a confirmar**» (asterisco), nunca um ato inventado; ato não localizado mostra «ato não localizado no DOU até <data da conferência>», com a fonte alternativa quando houver.
- **Boletim e Radar** repetem a situação da diretoria com a **data da última conferência** (campo `dou_conferido` do mandato; a data do último `senado_indicacoes.py --atualizar` vale para a Sucessão). Hoje o Doc1A (`pacote_mandatos.ato_info`) e o dossiê de entidade já usam `dou_conferido`; boletim e radar ainda não imprimem essa data (pendência em `docs/CONTINUAR.md`).

## Regra de ouro
Sem ato: `ato_dou` **null**, `ato_status` **`nao_localizado`**, `fonte_alternativa` (`{"descricao": ..., "url": ...}`: o que o Senado, o gov.br ou a notícia dizem) e `verificar` (o que falta: qual ato, qual data, qual fonte abrir). O documento escreve «ato a confirmar». Nunca inventar data, ato ou número; notícia vale como fonte secundária e o texto diz isso.

## Depois de mudar qualquer mandato
1. `ato_dou`/`ato_dou_url` e `dou_conferido` (AAAA-MM-DD) preenchidos só com ato lido. 2. `python3 pipeline/diretorias_hoje.py` (regera `documentos/agencias/diretorias_hoje.md`, com a coluna do ato). 3. `python3 pipeline/relatorio_diretoria.py <ag>` se a agência tem cliente. 4. `python3 pipeline/checar_integridade.py`; commit e push no mesmo dia.
