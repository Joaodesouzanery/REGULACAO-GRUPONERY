# Quórum medido na base de votos (desde 2023-01-01)

Gerado por `python3 pipeline/quorum_agencias.py` em 20/12/2026 e conferido pela auditoria de 20/12/2026 (`documentos/agencias/auditoria_quorum.md`). Só reuniões analisadas e transmitidas; ANPD e ARTESP não têm base de votos. «Presentes» inclui substitutos (que votam, leitura da Lei 9.986 art. 10: não há regra expressa). Legenda automática: placar e nomes podem errar.

## 1. Sessões por número de diretores presentes

A unidade é a **sessão**: vídeos da mesma sessão (Parte 1, Parte 2 e gravação integral, comuns na ANEEL) entram uma vez, com o maior número de presentes. A ANS tem uma sessão com 6 presentes, contada em «5 ou mais».

| Agência | vídeos | sessões | 5 ou mais | 4 | 3 | 2 ou menos | com número par (4 ou 2) |
|---|---:|---:|---:|---:|---:|---:|---:|
| ANTT | 123 | 123 | 72 | 29 | 22 | 0 | 29 (24%) |
| ANA | 101 | 101 | 34 | 48 | 18 | 1 | 49 (49%) |
| ANAC | 64 | 64 | 8 | 46 | 10 | 0 | 46 (72%) |
| ANATEL | 45 | 45 | 35 | 10 | 0 | 0 | 10 (22%) |
| ANEEL | 305 | 194 | 68 | 88 | 37 | 1 | 88 (45%) |
| ANM | 58 | 55 | 29 | 24 | 1 | 1 | 25 (45%) |
| ANP | 93 | 91 | 53 | 33 | 5 | 0 | 33 (36%) |
| ANPD | 0 | 0 | 0 | 0 | 0 | 0 | 0 (—) |
| ANS | 92 | 92 | 59 | 25 | 7 | 1 | 27 (29%) |
| ANTAQ | 44 | 44 | 33 | 9 | 2 | 0 | 9 (20%) |
| ANVISA | 83 | 79 | 40 | 23 | 16 | 0 | 23 (29%) |

## 2. Empates: casos distintos (não registros)

Um **caso** é um processo (ou item) que a sessão descreve como empate, desempate ou voto de qualidade; o mesmo processo lido em dois vídeos ou em duas reuniões conta uma vez. **Voto de qualidade** só nas agências em que a norma o prevê (ANTT, ANTAQ, ANM, ANAC, ANA); nas demais, o empate se desfaz pelo voto do último votante (na ANATEL, o presidente), sem norma de voto de qualidade localizada.

| Agência | registros que citam empate | casos distintos | sem deliberação | desfeito por voto de qualidade (norma) | desfeito pelo último votante / desempate | evitado ou só citado |
|---|---:|---:|---:|---:|---:|---:|
| ANTT | 0 | 0 | 0 | 0 | 0 | 0 |
| ANA | 0 | 0 | 0 | 0 | 0 | 0 |
| ANAC | 0 | 0 | 0 | 0 | 0 | 0 |
| ANATEL | 6 | 4 | 0 | 0 | 4 | 0 |
| ANEEL | 31 | 25 | 23 | 0 | 1 | 1 |
| ANM | 6 | 6 | 0 | 5 | 1 | 0 |
| ANP | 1 | 1 | 0 | 0 | 1 | 0 |
| ANPD | 0 | 0 | 0 | 0 | 0 | 0 |
| ANS | 0 | 0 | 0 | 0 | 0 | 0 |
| ANTAQ | 0 | 0 | 0 | 0 | 0 | 0 |
| ANVISA | 3 | 2 | 1 | 0 | 1 | 0 |

Por ano (casos): ANATEL 2023: 2, 2024: 1, 2026: 1; ANEEL 2023: 2, 2024: 17, 2025: 3, 2026: 3; ANM 2025: 2, 2026: 4; ANP 2026: 1; ANVISA 2023: 2

Limite: a detecção depende de o resultado, o resumo ou a justificativa dizerem «empate», «empatado», «desempate» ou «voto de qualidade»; empates descritos de outro jeito não entram, e a contagem de casos é por nº de processo lido da legenda (erro de leitura pode separar um caso em dois).

## 3. Itens que não foram decididos na sessão: 4 presentes × 5 presentes

Critério estrito: retirado de pauta, vista pedida ou concedida, adiado, sobrestado e votação suspensa. «Voto-vista» já consumado e suspensão de sanção ou efeito suspensivo **não** contam (o critério anterior contava e inflava, sobretudo na ANAC).

| Agência | itens com 5 presentes | % não decididos | itens com 4 presentes | % não decididos |
|---|---:|---:|---:|---:|
| ANTT | 609 | 5% | 211 | 2% |
| ANA | 206 | 5% | 223 | 6% |
| ANAC | 32 | 6% | 221 | 11% |
| ANATEL | 316 | 28% | 59 | 29% |
| ANEEL | 501 | 22% | 689 | 17% |
| ANM | 1283 | 16% | 685 | 7% |
| ANP | 469 | 17% | 285 | 11% |
| ANPD | 0 | — | 0 | — |
| ANS | 447 | 3% | 127 | 2% |
| ANTAQ | 1041 | 10% | 230 | 11% |
| ANVISA | 500 | 8% | 202 | 5% |

Leitura: n pequeno (< 30 itens) não permite comparar; vista e retirada têm várias causas, não só a composição do colegiado.

### Casos «sem deliberação por empate»: quando o processo voltou

| Agência | casos sem deliberação | com nova aparição rastreada | dias até voltar (mediana · máx.) |
|---|---:|---:|---|
| ANEEL | 23 | 11 | 71 · 203 (valores: 6, 7, 28, 42, 50, 71, 83, 98, 111, 155, 203) |
| ANVISA | 1 | 1 | 14 · 14 (valores: 14) |

A nova aparição só é achada quando o número do processo foi lido na legenda, e a data de volta pode ser a da próxima sessão em que o item reaparece (não prova decisão). É um piso, não o total; «não rastreada» não quer dizer que o processo continuou parado.

## 4. Casos de empate (os 5 mais recentes de cada agência; o link abre no minuto do último voto registrado do item)

- **ANATEL** 2026-03-12, reunião 951, item PV-10/11 (4 presentes na lista) · desfeito pelo desempate do último votante (sem voto de qualidade em norma localizada): Recursos contra despachos decisórios 291/2025 e 428/2022 que aplicaram multas por descumprimento do RGC (cobra → «provido (descaracterização das infrações), voto de qualidade/desempate do presidente Relator: dar provimento e descaracterizar as infrações. Pieranti (vista) divergiu: culpa exclusiva de terceiros não afasta a infração. Holanda divergiu par» [vídeo](https://www.youtube.com/watch?v=Fh_-jKvscgY&t=4817s)
- **ANATEL** 2024-02-08, reunião 929, item 71 (5 presentes na lista) · desfeito pelo desempate do último votante: Pedido de reconsideração contra o Acórdão 327/2023 que indeferiu a anuência prévia para transferência do contr → «aprovado por maioria (vencidos: Artur Coimbra e Raphael Garcia): pedido de reconsideração indeferido, mantida a negativa de anuência; versões públicas dos documentos determinadas Relator Freire: admite o pedido, afasta as preliminares (cont» [vídeo](https://www.youtube.com/watch?v=HcR8J_TiZWY&t=9815s)
- **ANATEL** 2023-10-26, reunião 926, item vista-Winit (5 presentes na lista) · desfeito pelo desempate do último votante: Pedido de anuência prévia para contrato de exploração industrial de radiofrequências (EIR) e contrato de cessã → «aprovado por maioria (vencidos: Alexandre Freire, relator, e Artur Coimbra, na versão do relator com as contribuições de Artur; prevalece o voto de Moisés Moreira) Vicente (vista) acompanha o relator com os acréscimos de Moisés (voto 10/202» [vídeo](https://www.youtube.com/watch?v=kXj4iOXHYLQ&t=9923s)
- **ANATEL** 2023-08-03, reunião 924, item pedido de vista 1 (5 presentes na lista) · desfeito pelo desempate do último votante: Recurso contra sanção por descumprimento do art. 4º, par. 6º da Resolução Conjunta Aneel/Anatel 4/2014 (cronog → «aprovado por maioria (vencidos: Alexandre Freire e Artur Coimbra); recurso conhecido e negado provimento, mantida multa de R$ 1,2 milhão da SCO Voto-vista de Moisés Moreira: conhecer e negar provimento, afastando a metodologia de obrigações» [vídeo](https://www.youtube.com/watch?v=8vbEOP2Ms8g&t=8027s)
- **ANEEL** 2026-11-17, reunião 23, item 11 (5 presentes na lista) · desfeito pelo voto do último votante (Diretor-Geral; sem 3 votos convergentes antes): Recurso administrativo da Voltalia contra o despacho 1956/2026 da SCE, que indeferiu a outorga de autorização  → «decidido por maioria: recurso conhecido e provido em parte (voto divergente de Gentil Nogueira prevaleceu, com o voto de desempate do Diretor-Geral) Resultado proclamado: reformar o despacho 1956/2026 e emitir as outorgas de autorização par» [vídeo](https://www.youtube.com/watch?v=QHzI-Brg1_I&t=12653s)
- **ANEEL** 2026-06-30, reunião 13ª Reunião Pública Ordinária de 2026, item 6 (4 presentes na lista) · empate evitado (o relator mudou o voto e houve maioria): Pedido de reconsideração contra despacho que aprovou avaliação inicial de propostas de P&D da Chamada 23 (hidr → «negado provimento por maioria (voto-vista de Willam Frota); Gentil mudou o voto para evitar empate Fase de votação. Relator havia votado pelo provimento, acompanhado por Agnes; Willam apresentou voto-vista negando provimento. Fernando decla» [vídeo](https://www.youtube.com/watch?v=ZTSS83pM5PA&t=8282s)
- **ANEEL** 2026-06-30, reunião 13ª Reunião Pública Ordinária de 2026, item 8 (4 presentes na lista) · sem deliberação por empate: Anuência prévia à transferência de controle societário indireto com alteração do cronograma de implantação (CC → «sem deliberação: empate 2x2; retorna com a diretora Agnes presente Gentil (relator) anui e aprova novo cronograma até 30/08/2027 (precedente ETTM); aceita acrescentar que o novo cronograma não elide responsabilidade pelo atraso. Fernando (v» [vídeo](https://www.youtube.com/watch?v=ZTSS83pM5PA&t=16444s)
- **ANEEL** 2025-05-13, reunião 16ª Reunião Pública Ordinária de 2025 (Parte 1), item 5 (4 presentes na lista) · sem deliberação por empate: Recurso administrativo contra o Despacho 2258/2022 da SRM que negou prorrogação/manutenção dos efeitos tarifár → «permanece empatado; sem três votos convergentes, sem resultado Processo iniciado na RPO de 6/5/2025 e empatado; nesta sessão um diretor declarou acompanhar o voto divergente e o processo segue empatado.» [vídeo](https://www.youtube.com/watch?v=7LRVRCVyf1g&t=399s)
- **ANEEL** 2025-05-13, reunião 16ª RPO 2025 (parte 2), item 1 (4 presentes na lista) · sem deliberação por empate: Reajuste tarifário anual 2025 da CPFL Santa Cruz: voto-vista sobre pedido de diferimento positivo de cerca de  → «sem decisão (empate); retorna automaticamente na próxima pauta Na 8ª RPO (18/3/2025) Agnes votou por homologar efeito médio de -3,44% sem diferimento, acompanhada por Ludimila; Mosna pediu vista. Voto-vista de Mosna: com base nas contribuiç» [vídeo](https://www.youtube.com/watch?v=jy7jE2z1FL0&t=6257s)
- **ANM** 2026-09-30, reunião 89, item 1.2.1 (4 presentes na lista) · desfeito por voto de qualidade (previsto em norma): Voto-vista em pedido de reconsideração contra decisão colegiada (78ª RO) que manteve indeferimento de registro → «aprovado por maioria (voto-vista do DG), com empate 2 a 2 decidido pelo voto de qualidade do Diretor-Geral Revisor Mauro Sousa: não conhece do pedido de reconsideração (decisão colegiada em última instância exaure a esfera; art. 61 do regim» [vídeo](https://www.youtube.com/watch?v=hZP6lChllO8&t=7095s)
- **ANM** 2026-09-30, reunião 89, item 4.1.1 (4 presentes na lista) · desfeito por voto de qualidade (previsto em norma): Voto-vista: recurso por retificação de titularidade e de prazo (1 para 3 anos) da prorrogação da guia de utili → «aprovado por maioria o voto do relator (Paniago), com empate 2 a 2 decidido pelo voto de qualidade do Diretor-Geral Relator (88ª RO) acolhia integralmente: retificar titularidade e prazo de 3 anos. Voto-vista de José Fernando: acompanha a r» [vídeo](https://www.youtube.com/watch?v=hZP6lChllO8&t=20931s)
- **ANM** 2026-06-30, reunião 86, item 1.1.1 (4 presentes na lista) · desfeito por voto de qualidade (previsto em norma): Voto-vista em recurso contra CFEM de argila (jan/1991–dez/2007) para cimento: alegada falta de isonomia no pon → «aprovado por maioria com voto de qualidade do Diretor-Geral: prevalece o voto-vista de Mauro Sousa (acompanha o mérito do relator e acrescenta envio à SAR para apurar inconsistências em cobranças análogas) Relator (85ª ROP, voto GAB D4 117)» [vídeo](https://www.youtube.com/watch?v=1-hle_rf12Y&t=15534s)
- **ANM** 2026-03-25, reunião 83ª Reunião Ordinária Pública, item 2.7.2 (4 presentes na lista) · desfeito pelo voto ordinário do último votante (Fábio Borges; não é voto de qualidade): Voto-vista (vista de Tasso Mendonça) em recurso contra inabilitação em edital de disponibilidade (art. 32 da P → «aprovado por maioria o voto-vista (provimento; autos à SOT) Paniago diverge de CS 407; Mauro reitera divergência de sessão anterior; empate 2x2 desfeito por Fábio; Caio e Guilherme vencidos; José Fernando não vota.» [vídeo](https://www.youtube.com/watch?v=iiNV2edIFTw&t=17884s)
- **ANM** 2025-12-17, reunião 80ª Reunião Ordinária Pública, item 4.3.1–4.3.2 (4 presentes na lista) · desfeito por voto de qualidade (previsto em norma): Voto-vista: recurso contra indeferimento de prorrogação de alvará de pesquisa e auto de infração por não apres → «aprovado por maioria o voto-vista (empate desfeito por voto de qualidade do DG) Relator Roger reformou o indeferimento (ingresso judicial tempestivo para acesso à área) mas manteve a multa; José Fernando acompanha a reforma e diverge para c» [vídeo](https://www.youtube.com/watch?v=47nlOlfELSQ&t=7361s)
- **ANP** 2026-04-10, reunião 1180, item 1 (5 presentes na lista) · desfeito pelo desempate do último votante: Ação regulatória 3.3: serviço de armazenagem (cessão de espaço) por produtores/refinarias e alteração da Resol → «Aprovado por maioria (3x2): AIR aprovado, opção regulatória 6 destacada como mais adequada; consulta pública de 45 dias e audiência pública sobre minuta compatível com a opção 6 (artigos 26 e 42 conforme AIR), com dois ajustes propostos pel» [vídeo](https://www.youtube.com/watch?v=uzA1iXXIlZM&t=10569s)
- **ANVISA** 2023-12-08, reunião 20 (continuação), item 2.6 (5 presentes na lista) · desfeito pelo desempate do último votante: Retorno de vista: proposta de RDC sobre investigações clínicas com dispositivos médicos no Brasil (revisão da  → «aprovado por maioria nos termos do voto-vista Vista de Meiruze Freitas em 10/05/2023 (relator original Alex Campos, voto 57/2023). Voto-vista 326/2023 restringe a abrangência a investigações clínicas para fins de registro de dispositivos cl» [vídeo](https://www.youtube.com/watch?v=1CldF0yynD0&t=15255s)
- **ANVISA** 2023-07-19, reunião 10, item 2.5.5 (5 presentes na lista) · sem deliberação por empate: Revisão da Portaria 488/2021 (competências e procedimentos de revisão e consolidação de atos normativos, Decre → «decisão sobrestada para a próxima reunião (empate 2 a 2 com ausência de Alex Campos; sem uso do voto de qualidade) Voto-vista (nº 190/2023) rejeita a minuta original e apresenta nova portaria: abertura única pela ASREG, ferramenta automatiz» [vídeo](https://www.youtube.com/watch?v=Lqx555i8MDw&t=24441s)

## 5. Itens que a auditoria tirou da contagem

- ANEEL 2024-07-09, item 10: 3 presentes, relator vencido por 2×1 sem 3 votos convergentes
- ANEEL 2024-10-29, item bloco: bloco-espelho (itens 6 e 17 já contados)
- ANEEL 2024-10-30, item bloco: bloco-espelho (itens 6 e 17 já contados)
- ANEEL 2024-11-19, item bloco: bloco de 8 itens; placar 1×2, não 2×2
- ANEEL 2024-10-01, item R-2RPE-1: ratificação de votos da 2ª RPE (27/09)
- ANEEL 2024-10-01, item R-2RPE-2: ratificação de votos da 2ª RPE (27/09)
- ANEEL 2024-10-02, item RPE2-item1: ratificação de votos da 2ª RPE (27/09)
- ANEEL 2024-10-02, item RPE2-item2: ratificação de votos da 2ª RPE (27/09)
- ANEEL 2025-09-16, item 9: conclusão de julgamento já empatado em sessão anterior (resolve caso antigo, não é caso novo)
