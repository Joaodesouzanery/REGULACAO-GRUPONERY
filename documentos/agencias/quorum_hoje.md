# Quórum hoje: quantos votam em cada agência (18/12/2026; auditado em 20/12/2026)

Instantâneo montado a partir de pesquisa de mandatos em 18/12/2026 (Senado, páginas oficiais das agências, DOU lido na base até 07/12/2026 e notícias). **Os cadastros `mandatos.json`, `vacancias.json` e `cadeiras.json` não foram alterados**: o que não tem ato do DOU lido fica «a confirmar». O DOU de 08 a 20/12 só chega pelo Mac (comando em `MAC/COLAR_NO_TERMINAL.md`); até lá, tudo posterior a 07/12 vem de notícia e fica «a confirmar».

Regra de leitura: «votantes» = titulares em exercício + substitutos de lista (Lei 9.986, art. 10: o substituto «exerce o cargo vago»; **não há regra expressa sobre o voto e o quórum do substituto**, é leitura nossa). Maioria absoluta de 5 cadeiras = 3 (a base do cálculo, 5 cadeiras ou membros em exercício, não é resolvida por norma). Voto de qualidade: ver `docs/leis/quorum_agencias.md`.

| Agência | Cadeiras | Titulares | Substitutos | Votantes hoje | Cadeiras sem ninguém | Par? (risco de 2×2) | Desempate (norma) |
|---|---:|---:|---:|---:|---:|---|---|
| ANTT | 5 | 4 | 1 (Fonseca, até 20/02/2027; Portaria DG 190/2026, lida) | 5 | 0 | não | Diretor-Geral (Lei 10.233, art. 67) |
| ANTAQ | 5 | 3 | 2 (Florambel, Portaria de Pessoal 21-DG de 17/08/2026, lida, sem data de fim no texto; Castro só por notícia) | 5 (4 se Castro não valer) | 0 | não (sim, se 4) | Diretor-Geral (Decreto 4.122, art. 12) |
| ANM | 5 | 1 | 2 (Borges e Paniago, Portaria ANM 682, DOU 02/12, por até 180 dias a contar de 30/11/2026; José Fernando é substituto eventual do DG, Portaria SGP/ANM 684, DOU 07/12, sem prazo) | 3 | 2 | não, mas 3 é o mínimo: qualquer ausência trava | Diretor-Geral (Lei 13.575, art. 11 §2º); DG vago desde 05/12 |
| ANATEL | 5 | 3 | 2 | 5 | 0 | não | norma não localizada; na prática o presidente vota por último e «desempata» (03/08/2023, 26/10/2023, 08/02/2024 e 12/03/2026, este com 4 presentes) |
| ANP | 5 | 3 | 2 | 5 | 0 | não | não localizado (mínimo 3 votos convergentes) |
| ANPD | 5 | 2 | 0 | 2 | 3 | sim | divergência entre Decreto 12.881 e Regimento; 2 votantes ficam abaixo de 3 |
| ANS | 5 | 2 | 3 (Carla Soares, Francisco José D'Ângelo Pinto, Celina Oliveira; DOU de 03 e 04/09/2026, lidos) | 5 no papel; só 4 presentes nas reuniões de 10/10 e 04/11 | 0 | sim, se só 4 | não localizado |
| ANVISA | 5 | 4 | 1 (Moreira, ato não localizado) | 5 no papel; 4 com Meirelles de férias desde 03/12 | 0 | sim, se Meirelles ausente | não localizado |
| ANA | 5 | 3 | 1 (Fioreze, até 01/01/2027, Portaria 270/2026 não lida) | 4 | 1 (Presidência, acumulada por Larissa Rêgo: Portarias ANA 565, 577 e 585, DOU de 26/11, 01/12 e 07/12, assinadas por ela como Diretora-Presidente Interina; o início em 16/11 é inferência do rodízio, Góes assinava como interino até 11/11) | **sim (4)**; 3 depois de 01/01/2027 | presidente da reunião (Res. 259/2025, art. 24) |
| ANAC | 5 | 3 | 2 (a confirmar prazo) | 5 | 0 | não | Diretor-Presidente (Lei 13.848, art. 45) |
| ANCINE | **4** | 2 | 2 | 4 | 0 | **sim (4)**; 3 depois de 30/12/2026 | não localizado |
| ANEEL | 5 | 4 | 1 (Ludimila, até 08/01/2027) | 5 | 0 | não; 4 depois de 08/01/2027 | **sem voto de qualidade em norma localizada**; nas sessões de 11/08/2026 e 17/11/2026 a decisão saiu pelo voto do último votante (a diretora Agnes da Costa ao retornar; o Diretor-Geral, respectivamente), não por voto de qualidade |
| ARTESP | 5 (só no cadastro; `docs/leis/quorum_agencias.md` diz «não localizado em fonte primária») | 5 | 0 | 5 (atos do DOE-SP a confirmar) | 0 | não | indício: Diretor-Presidente |

## Prazos que mudam o quadro nas próximas semanas

| Data | Agência | Quem sai | Efeito |
|---|---|---|---|
| 30/12/2026 | ANCINE | Leandro Mendes (substituto) | de 4 para 3 votantes |
| 01/01/2027 | ANA | Ana Paula Fioreze (interina) | de 4 para 3 votantes |
| 08/01/2027 | ANEEL | Ludimila Lima (substituta) | de 5 para 4 (par) |
| 18/02/2027 | ANTT e ANTAQ | Felipe Queiroz; Wilson Lima Filho (titulares) | fim legal: ANTT de 5 para 4; ANTAQ de 5 para 3 (2 se Castro não valer), se ninguém for convocado |
| 20/02/2027 | ANTT | Marcelo Fonseca (substituto) | de 4 para 3, se Queiroz já saiu e ninguém for convocado |

Senado: nenhuma indicação de diretor (MSF) para as agências em 2026; sabatinas podem ficar para 2027.

## Atos a confirmar (não viram dado)

ANA: Portaria 270/2026 (Fioreze) e início da presidência interina de Larissa (16/11 é inferência). ANAC: convocação de Ianelli (24/04/2026) e de Honorato (Portaria de Pessoal 190, de 19/03/2026, DOU 23/03; texto não lido); 180 dias de Ianelli venceriam por volta de 21/10 e ainda aparecem em novembro. ANCINE: portaria de Mendes (03/07/2026). ANEEL: fim do mandato de Gentil (2029 ou 2030). ANM: Portaria 682 troca Borges e Paniago de vaga em relação ao cadastro. ANVISA: ato de Moreira e «Meirelles de férias desde 03/12» (só notícia). ANTAQ: ato de Cristina Castro. ANPD: Miriam Wimmer saiu em 15/12. ARTESP: DOE-SP bloqueado.

## Correções já identificadas para o cadastro (ainda não aplicadas)

1. ANA: a presidência interina está com Larissa Rêgo, não com Cristiane Battiston.
2. ANCINE: falta Fernanda Nunes Galantine (substituta desde 04/11/2026, Portaria 181-E).
3. ANEEL: o texto da Portaria 249 confirma o fim de Ludimila em 08/01/2027; o `fim_nota` de `data/aneel/mandatos.json` diz o contrário e está errado.
4. ANEEL: o fim de Agnes da Costa (02/12/2028) está confirmado no texto do decreto.
5. ANS: falta Francisco José D'Ângelo Pinto (DIGES) no cadastro (DOU de 03 e 04/09/2026, lidos).
6. ANM: a Portaria 682 põe Borges na vaga de Roger Cabral e Paniago na de Tasso Mendonça, o inverso do cadastro; a Portaria SGP/ANM 684 (DOU 07/12) designa José Fernando substituto eventual do Diretor-Geral.
