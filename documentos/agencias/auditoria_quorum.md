# Auditoria dos números de quórum (20/12/2026)

Conferência independente (agente `auditor-respostas`, SQL próprio nos bancos `data/<ag>/regulacao.db`, sem usar o script) de `quorum_medido.md`, `quorum_hoje.md` e `docs/leis/quorum_agencias.md`. As correções foram aplicadas em `pipeline/quorum_agencias.py` e nos três documentos. Legenda automática: nomes, números e placar podem errar; a leitura de casos distintos é manual em parte.

| Afirmação | Resultado da auditoria | Estado depois da correção |
|---|---|---|
| Sessões por nº de presentes (seção 1) | contagens reproduzidas; na ANEEL a unidade era o vídeo (305 vídeos ≈ 194 sessões; Parte 1, Parte 2 e integral) | tabela por sessão, com vídeos ao lado |
| ANEEL: 35 «empates» | imprecisa: eram registros (duplicatas de vídeo, ratificações, 1 empate evitado, 2 itens que não são 2×2) | 25 casos distintos no período: 24 empates reais (23 sem deliberação, 1 desfeito) + 1 empate evitado |
| ANEEL: 3 «desempatados por voto de qualidade» | imprecisa: a ANEEL não tem voto de qualidade em norma localizada; 17/10/2023, 11/08/2026 e 17/11/2026 saíram pelo voto do último votante | rótulo «desfeito pelo voto do último votante» |
| ANEEL: mediana de 50 dias até voltar | imprecisa: o «1» era o mesmo item em dois vídeos | mediana 71 dias, 11 casos, faixa 6 a 203 (piso) |
| ANM: 6 por voto de qualidade do DG | imprecisa: 5 por voto de qualidade; o de 25/03/2026 (item 2.7.2) foi desfeito pelo voto ordinário de Fábio Borges | 5 + 1 |
| ANATEL: 1 desempate | imprecisa: 4 (03/08/2023, 26/10/2023, 08/02/2024, 12/03/2026); o presidente votou por último | 4 |
| ANVISA: 1 sem deliberação | imprecisa: 2 casos (19/07/2023 e 08/12/2023); o de 19/07 voltou em 14 dias | 2 |
| ANP, ANTT, ANA, ANTAQ, ANAC, ANS: nenhum empate | ANTT, ANA, ANTAQ, ANAC e ANS confirmados; a ANP tem 1 caso em 10/04/2026 (item 1: «Artur Neto desempata»), com 5 presentes, o último voto decidiu | corrigido: ANP 1 |
| Seção 3: itens não decididos | valores reproduzidos, mas o critério contava «voto-vista» já consumado e «suspensão» de sanção | critério estrito: ANEEL 22% (5) e 17% (4); ANAC 6% (2 itens de 32) e 11%; ANM 16% e 7%; sem diferença clara por nº de presentes |
| 10 casos conferidos na transcrição | 8 sustentam o rótulo; ANEEL 30/06/2026 item 6 era «empate evitado» (Gentil mudou o voto); ANEEL 17/11/2026 e 11/08/2026 eram voto do último votante | rótulos corrigidos; o link abre no minuto do último voto do item |
| ANVISA 19/07/2023: «5 presentes» e relatoria | a base conta 5 na lista, mas Alex Campos estava ausente na hora do voto; o relator original foi o Presidente | observação registrada |
| `quorum_hoje.md` | ANA: Larissa Rêgo como interina **confere** (Portarias ANA 565, 577 e 585, DOU de 26/11, 01/12 e 07/12, assinadas por ela como Diretora-Presidente Interina; o auditor usou fontes mais antigas); ANS: 5 no papel, 4 presentes observados; ANM Portarias 682 e 684 lidas; Honorato (Portaria de Pessoal 190, 19/03/2026) não lida; prazos de 18 e 20/02/2027 sem efeito escrito; ARTESP sem fonte primária de nº de cadeiras | corrigidos |
| `docs/leis/quorum_agencias.md` | artigos [P] com lei em `docs/leis/` batem; três «a conferir» já provados no repositório; ANM faltava na regra geral do voto de qualidade | corrigido; 25 linhas [S] marcadas «(a conferir)»; decretos e leis fora de `docs/leis/` listados |

**Nota de leitura.** Com 5 presentes, o «desempate» é só o último voto fechando um 2×2 de quatro votos: não trava o processo. O travamento aparece com 4 presentes e sem voto de qualidade (ANEEL, ANP): o item fica «sem deliberação» até o quinto diretor voltar.

**Limites.** Só reuniões analisadas e transmitidas; processos que não chegaram à pauta não aparecem; «nova aparição» só quando o número do processo foi lido; a detecção depende das palavras «empate», «desempate», «empatado» ou «voto de qualidade» no texto da análise; o número de casos distintos tem margem de erro de 2 a 3.


## Segunda auditoria (22/12/2026)

Releitura cega de todas as menções a empate na transcrição, duas revisões independentes e conferência final na gravação. Fonte única dos casos: `data/quorum_casos.json`.

- Os casos passaram a ser separados por causa: cadeira vaga, ausência ou vista, voto de qualidade. Só cadeira vaga responde «parou porque falta diretor».
- ANEEL: 23 processos por cadeira vaga (16 em 2 x 2 e 7 da Âmbar), 19 com decisão localizada, mediana de 70 dias (49 a 203). Mais 5 em que a vaga se somou à ausência de um diretor. Os 19 da contagem da agência batem um a um com a lista da agência eixos (13/01/2025).
- ANVISA: caso novo, 26/03/2025 (norma de importação de cannabis), suspenso com três diretores até recompor o quórum.
- ANM: cinco votações empatadas (seis processos) conferidas nas atas 79ª, 80ª, 86ª e 89ª; nenhuma parou.
- Corrigidos: descrição do auto 1/2022 da CEEE-D, alcance do empate das contas Covid, Abradee (houve vista), decisão do Minha Casa Minha Vida (23/07/2024).
- Limites: sem atas da ANEEL; legenda automática; placar deduzido em três empates; algumas gravações ainda sem análise.

**22/12/2026, atualização:** a 593ª reunião da ANS (14/08/2023, 5 presentes) entrou na base depois da auditoria. O total passa de 888 para 889 sessões; a transcrição não traz empate, desempate nem quórum, e nenhum caso muda.

**22/12/2026, segunda atualização: 890 sessões.** Saem 2 da ANVISA (uma parte reservada da 22ª reunião de 2022 estava com a data de publicação do vídeo, janeiro de 2023; outra parte reservada, da 18ª de 2023, contava em dobro em 2024; a da 2ª de 2023 também foi unida à sessão certa) e um vídeo sem deliberação. Entram 2 da ANEEL (dezembro de 2026) e 1 da ANTAQ (10/12/2026), já analisadas em 14/12 e fora do banco usado antes. Nenhuma das acrescentadas tem empate nem falta de quórum. ANVISA 77, ANEEL 196, ANTAQ 45; demais sem mudança.

**22/12/2026, terceira atualização: 863 sessões (vale esta).** A ANEEL tinha 27 sessões contadas em dobro: quando o cadastro trazia só o número («18»), a gravação não era reunida às outras da mesma sessão («18ª RPO 2025»). `quorum_agencias.py` corrigido: ANEEL 169 (155 ordinárias e 14 extraordinárias, conferidas pela numeração) e total 863; as outras nove agências não mudaram. Os totais 889 e 890 estão superados. No mesmo dia entraram 2 processos da ANEEL (12/11/2024, itens 21 e 22) em «ausência + cadeira vaga»: de 5 para 7, e a soma com a cadeira vaga, de 28 para 30.
