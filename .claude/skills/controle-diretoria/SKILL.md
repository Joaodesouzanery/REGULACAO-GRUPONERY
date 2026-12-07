---
name: controle-diretoria
description: Monta e mantém o controle da diretoria por cadeira (como o painel da ANTT) para cada agência — data/<ag>/cadeiras.json com cadeira, ocupantes, nº do mandato, titular/substituto, decreto, posse, saída, vagas, ex-diretores e lista tríplice — e o quadro «Controle da diretoria» no relatório. Use ao iniciar agência, quando entra/sai diretor ou na checagem mensal.
---
# Controle da diretoria
1. Agente `pesquisador-mandatos` com o pedido «formato cadeiras.json» (modelo: `data/antaq/cadeiras.json`), a partir de `mandatos.json`/`vacancias.json` + Senado + DOU + página da agência. Campos sem fonte: `a_confirmar: true`.
2. O quadro sai sozinho no relatório (`design.quadro_mandatos(..., ex=True)`): atual em azul, ex em cinza, substitutos em lilás, vago hachurado, faixa «Saíram do colegiado».
3. Confirmar no DOU os campos `a_confirmar` (skill `lacunas-agencias`). O DOU chega pelo Mac (`baixar_dou_mac.py`; atos em `data/fontes_dou/<ag>/` e `data/auditoria_mandatos/dou/`); da nuvem só abrem Senado (`data/sabatinas.json`, `senado_indicacoes.py --atualizar`), gov.br das agências e notícias. Bloqueados: in.gov.br, INLABS, Planalto, DOE-SP, ARTESP, ALESP.
3b. **Sem ato:** a cadeira mantém `a_confirmar: true`; no `mandatos.json`, `ato_dou` null, `ato_status` `nao_localizado`, `fonte_alternativa` e `verificar`. O quadro e o Doc1 dizem «ato a confirmar» (nunca ato inventado) e a vaga mostra «vaga desde» com a fonte. Fecha vacâncias, substitutos e `cadeiras.json` na checagem do dia 1; depois `python3 pipeline/diretorias_hoje.py`.
4. Agências feitas: ANTAQ. Pendentes: ANTT, ANM, ANEEL.
