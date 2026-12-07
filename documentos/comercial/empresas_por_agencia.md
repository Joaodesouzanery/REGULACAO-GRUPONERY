# Empresas com itens nas reuniões de diretoria, por agência

Gerado por `python3 pipeline/empresas_por_agencia.py` a partir das análises (campo «interessado»). Só dado público; sem pessoas físicas; nomes juntos por normalização (sufixos S.A./Ltda., parênteses) e, na ANTT, por `data/entidades.json`. **Itens** = itens de pauta em que a empresa aparece como interessada (parte ou citada), não decisões a favor ou contra.

| Agência | itens analisados | com interessado identificado | % | empresas | com 10+ itens | com 5+ itens |
|---|---:|---:|---:|---:|---:|---:|
| ANTT | 2382 | 1686 | 71% | 702 | 29 | 65 |
| ANM | 3619 | 2668 | 74% | 2032 | 5 | 33 |
| ANTAQ | 5190 | 4271 | 82% | 2561 | 55 | 155 |
| ANEEL | 3923 | 2924 | 75% | 2194 | 27 | 78 |
| ANP | 2067 | 1382 | 67% | 971 | 8 | 25 |
| ANA | 732 | 544 | 74% | 384 | 1 | 7 |
| ANAC | 1304 | 819 | 63% | 408 | 5 | 12 |
| ANATEL | 162 | 97 | 60% | 62 | 0 | 4 |
| ANVISA | 251 | 200 | 80% | 127 | 1 | 7 |
| ANS | 135 | 86 | 64% | 41 | 1 | 5 |

Total: 9482 empresas/entidades; 132 com 10+ itens; 391 com 5+. Atenção: o campo «interessado» é preenchido pelo analista a partir da legenda automática, então grafias e valores podem errar, e itens em bloco («diversos») ficam de fora.
