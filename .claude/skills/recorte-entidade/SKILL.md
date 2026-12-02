---
name: recorte-entidade
description: Como decidir se um item de reunião é «da empresa» — classificar parte × citada × fora antes de qualquer dossiê, demo, alerta ou radar; regex de entidade e exclusões; precedentes só com ligação de tema e entidade. Use ao montar o recorte de uma entidade (dossie_entidade.py, pacote_demo.sh, radar.json, alerta_pauta.py).
---
# Recorte por entidade

Erros que isto evita: Heineken no Doc1 da Axia, Mestra 3 no dossiê da Axia, itens em que a ONS só é citada aparecendo como «da empresa», precedentes do alerta sem ligação, «nenhum item da empresa» com itens listados (`docs/erros_documentos.md`, tipos 1 e 19).

1. **Parte**: a entidade é interessada/requerente/titular/recorrente no item (ementa ou campo de interessado). Só estes entram como «da empresa».
2. **Citada**: aparece em fala, relatório ou como terceiro. Vai em seção à parte, rotulada «a entidade é citada».
3. **Fora**: casou o regex por coincidência (sigla, nome parecido). Excluir (`--excluir`).
4. Regex: preferir nomes completos e `\b`; testar em `consulta.py busca` e ler 10 itens ao acaso antes de gerar.
5. Precedentes/alertas: exigir mesmo tema **e** relação com a entidade ou com o mesmo tipo de ativo; senão, rotular «precedente setorial».
6. Toda frase de síntese («nenhum item», «N itens») sai da mesma lista que alimenta a tabela.
7. Conferir com o agente **conferente-recorte** antes de enviar.
