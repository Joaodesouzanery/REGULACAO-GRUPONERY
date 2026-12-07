---
description: Demonstrativo de Inteligência Regulatória (6 páginas) para uma empresa nova — nome + logo colada [+ agência]
argument-hint: "<nome da empresa> [agência]  (cole o logo na mesma mensagem)"
---
Pedido: $ARGUMENTS

Siga a skill `demonstrativo-regulatorio` (passos 1–7). Resumo: (1) logo colada → `imagens-do-usuario` (`tirar_fundo.py` + `checar_logo.py` e olhe a folha de contato); (2) agência e aliases: se faltarem, procure o nome em `documentos/comercial/empresas_por_agencia.csv` e nas bases, e pergunte só se houver ambiguidade; (3) pergunte a marca (IRIS+Grupo Nery, Circle+Grupo Nery ou só Grupo Nery) se o usuário não disse; (4) crie `clientes/_prospeccao/<slug>/empresa.json`; (5) `python3 pipeline/demonstrativo.py <slug> --marca <m>`; (6) `checar_documento.py`, `auditar_falas.py`, `confere_links.py` (±15 s) e os agentes `conferente-recorte`, `conferente-contagens`, `conferente-pessoas`, depois `conferente-final`; (7) envie o PDF com a lista do que ficou «não localizado» e o bloco «Cobertura desta resposta». `clientes/` nunca vai ao GitHub.
