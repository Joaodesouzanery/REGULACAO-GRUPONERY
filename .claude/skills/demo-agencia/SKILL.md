---
name: demo-agencia
description: Demo de uma AGÊNCIA (não de empresa) para abordagem setorial e associações — diretoria atual com mandatos, temas mais decididos, prazos, retiradas por relator e 3 falas no minuto, só dado público agregado. Use quando pedirem «demo da ANTAQ», «material da agência X para o setor» ou para posts de agência.
---
# Demo de agência

1. `python3 pipeline/diretorias_hoje.py` (diretoria e fins de mandato atualizados).
2. `python3 pipeline/relatorio_agencia.py <ag>` (apresentação) ou `python3 pipeline/documentos_agencia.py <ag>` (panorama).
3. Retiradas por relator: `python3 pipeline/retiradas.py <ag> diretores`.
4. Marca perguntada antes; `revisor-comercial` se for material de prospecção; `conferente-final` sempre.
5. Imagem para redes: `python3 pipeline/post_story.py agencias`.
Público: pode ir ao GitHub em `documentos/agencias/<ag>/`.
