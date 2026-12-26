# Diretorias hoje (26/12/2026)

Gerado por `pipeline/diretorias_hoje.py` a partir de `data/<ag>/mandatos.json` (com ato do DOU onde conferido) e, para agências sem arquivo próprio, da tabela IRIS em `data/mandatos_agencias.json`; vagas de `data/<ag>/vacancias.json` quando tem registros (início da vaga = dia seguinte ao fim do mandato), senão da tabela IRIS (que mostra o último dia do mandato; a vaga começa no dia seguinte). Diretor-Geral/Presidente primeiro (sem titular no cargo, a vaga da presidência e quem a exerce vêm primeiro). Coluna **Ato**: tipo e data como no `ato_dou`, link e se o texto foi lido; **ato a confirmar** quando `ato_dou` é null. **Regerar sempre que um mandato mudar.**

**Termina em até 6 meses:** ANA: Ana Paula Fioreze termina em 01/01/2027; ANCINE: Paulo Xavier Alcoforado termina em 24/06/2027; ANEEL: Ludimila Lima da Silva termina em 08/01/2027; ANP: Symone Christine de Santana Araújo termina em 27/03/2027; ANTAQ: Wilson Pereira de Lima Filho termina em 18/02/2027; ANTAQ: Alexandre Palmieri Florambel termina em 18/02/2027; ANTT: Felipe Queiroz termina em 18/02/2027; ANTT: Marcelo Cardoso Fonseca termina em 20/02/2027.

**Atos:** 47 de 58 em exercício com `ato_dou` (26 com link lido, 8 com link não lido); 11 com **ato a confirmar**.

## ANA

Fonte: `data/ana/mandatos.json`; vagas: tabela IRIS. Atos: 4 de 4 em exercício com `ato_dou` (0 com link lido).

| Nome | Cargo | Situação | Início | Fim | Ato |
|---|---|---|---|---|---|
| *vaga* (ex-Veronica Sánchez) | Diretor-Presidente | vaga desde 15/01/2026 | — | — | substituto: Larissa Oliveira Rêgo (interina; assina ao menos desde a Portaria ANA 565, DOU 26/11/2026) |
| Larissa Oliveira Rêgo | Diretora; Diretora-Presidente interina | titular | 01/09/2025 | 16/07/2029 | Decreto de 28/08/2025 (DOU 29/08/2025) (sem link) · texto não conferido |
| Cristiane Collet Battiston | Diretora | titular | 02/09/2025 | 15/01/2030 | Decreto de 28/08/2025 (DOU 29/08/2025) (sem link) · texto não conferido |
| Leonardo Góes Silva | Diretor | titular | 09/09/2025 | 15/01/2029 | Decreto de 28/08/2025 (DOU 29/08/2025) (sem link) · texto não conferido |
| Ana Paula Fioreze | Diretora interina | substituto | 06/07/2026 | 01/01/2027 | Portaria ANA 270/2026 (DOU) (sem link) · texto não conferido |
| *vaga* (ex-Ana Carolina Argolo Nascimento de Castro) | Diretoria | vaga desde 05/07/2026 | — | — | substituto: Ana Paula Fioreze (interina 06/07/2026 a 01/01/2027) |

## ANAC

Fonte: `data/anac/mandatos.json`; vagas: `data/anac/vacancias.json`. Atos: 4 de 5 em exercício com `ato_dou` (3 com link lido, 1 com link não lido); 1 a confirmar.

| Nome | Cargo | Situação | Início | Fim | Ato |
|---|---|---|---|---|---|
| Tiago Chagas Faierstein | Diretor-Presidente | titular | 17/09/2025 | 19/03/2030 | Decretos de 28/08/2025 (DOU 29/08/2025) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-28-de-agosto-de-2025-651738086) · texto lido em 16/11/2026 |
| Antonio Mathias Nogueira Moreira | Diretor | titular | 17/09/2025 | 19/03/2030 | Decretos de 28/08/2025 (DOU 29/08/2025) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-28-de-agosto-de-2025-651738086) · texto lido em 16/11/2026 |
| Rui Chagas Mesquita | Diretor | titular | 17/09/2025 | 07/08/2029 | Decretos de 28/08/2025 (DOU 29/08/2025) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-28-de-agosto-de-2025-651738086) · texto lido em 16/11/2026 |
| Roberto José Silveira Honorato | Diretor-Presidente substituto (2025); Diretor substituto (2026) | substituto | 23/03/2026 | — | Portaria de Pessoal nº 190, de 19/03/2026 (DOU 23/03/2026) [link DOU](https://www.in.gov.br/web/dou/-/portaria-de-pessoal-n-190-de-19-de-marco-de-2026-694504360) · texto não conferido |
| Cláudio Beschizza Ianelli | Diretor substituto | substituto | 24/04/2026 | — | **ato a confirmar** ([fonte alternativa](https://agenciainfra.com/blog/anac-convoca-substitutos-apos-lista-triplice-perder-validade/); ato não localizado)<br>+ Portaria de Pessoal nº 852, de 19/10/2026 (DOU 22/10/2026, Seção 2) [link](https://www.in.gov.br/web/dou/-/portaria-de-pessoal-n-852-de-19-de-outubro-de-2026-739760543) · texto lido em 17/11/2026 |
| *vaga* (ex-Tiago Sousa Pereira) | Diretoria | vaga desde 01/02/2026 | — | — | substituto(s): Cláudio Ianelli (substituto desde 24/04/2026); Mariana Altoé (substituta de 12/02/2026 a 24/04/2026) |
| *vaga* (ex-Luiz Ricardo de Souza Nascimento) | Diretoria | vaga desde 20/03/2026 | — | — | substituto(s): Roberto Honorato (substituto desde 23/03/2026) |

Linhas sem posse registrada (campo `posse` vazio): o início é a data do ato ou do exercício, não da posse.

## ANCINE

Fonte: `data/ancine/mandatos.json`; vagas: tabela IRIS. Atos: 1 de 4 em exercício com `ato_dou` (1 com link lido); 3 a confirmar.

| Nome | Cargo | Situação | Início | Fim | Ato |
|---|---|---|---|---|---|
| *vaga* (ex-Alex Braga Muniz) | Diretor-Presidente | vaga desde 19/10/2026 | — | — | substituto: Patrícia Barcelos (presidência interina); Fernanda Nunes Galantine (diretora substituta, Portaria 181-E, DOU 04/11/2026) |
| Patrícia Barcelos | Diretora; Diretora-Presidente interina (ato da interinidade a confirmar) | titular | 02/09/2025 | 30/09/2029 | **ato a confirmar** (o cadastro cita nomeação de 02/09/2025 (DOU); ato ainda não registrado em `ato_dou`) |
| Paulo Xavier Alcoforado | Diretor (mandato-tampão, vaga de Mariana Ribas) | titular | 31/10/2023 | 24/06/2027 | **ato a confirmar** (o cadastro cita nomeação de 30/10/2023 (DOU); ato ainda não registrado em `ato_dou`) |
| Fernanda Nunes Galantine | Diretora substituta (vaga de Alex Braga Muniz) | substituto | 04/11/2026 | — | Portaria ANCINE nº 181-E, de 20/10/2026 (DOU 04/11/2026, Seção 2, pág. 9) [link DOU](http://pesquisa.in.gov.br/imprensa/jsp/visualiza/index.jsp?data=04/11/2026&jornal=529&pagina=9) · texto lido em 22/12/2026 |
| Leandro de Sousa Mendes | Diretor substituto (4ª Diretoria, vaga de Vinicius Clay) | substituto | início não localizado | — | **ato a confirmar** (ato ainda não registrado em `ato_dou`) |
| *vaga* (ex-Vinicius Clay) | 4ª Diretoria | vaga desde 14/05/2026 | — | — | substituto: Leandro de Sousa Mendes |

## ANEEL

Fonte: `data/aneel/mandatos.json`; vagas: `data/aneel/vacancias.json`. Atos: 5 de 5 em exercício com `ato_dou` (5 com link lido).

| Nome | Cargo | Situação | Início | Fim | Ato |
|---|---|---|---|---|---|
| Sandoval de Araújo Feitosa Neto | Diretor-Geral | titular | 15/08/2022 | 13/08/2027 | Decreto de 18/04/2022 (DOU) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-18-de-abril-de-2022-393860187) · texto lido em 29/11/2026 |
| Agnes Maria de Aragão da Costa | Diretora | titular | 03/12/2022 | 02/12/2028 | Decreto de 18/04/2022 (DOU) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-18-de-abril-de-2022-393860187) · texto lido em 29/11/2026 |
| Gentil Nogueira de Sá Júnior | Diretor | titular | 29/08/2025 | 24/05/2030 | Decretos de 29/08/2025 (DOU nº 164-A, Seção 2, Edição Extra A, 29/08/2025): nomeado na vaga de Ricardo Lavorato Tili; o ato não traz a data de fim [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-29-de-agosto-de-2025-652030387) · texto lido em 29/11/2026 |
| Willamy Moreira Frota | Diretor | titular | 29/08/2025 | 24/05/2029 | Decreto de 29/08/2025 (DOU; o ato não traz a data de fim) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-29-de-agosto-de-2025-652030387) · texto lido em 29/11/2026 |
| Ludimila Lima da Silva | Diretora substituta (lista tríplice; superintendente SCE) | substituta | 14/08/2026 | 08/01/2027 | Portaria ANEEL nº 249, de 13/08/2026 (DOU 14/08/2026, Seção 2, pág. 58) [link DOU](https://www.in.gov.br/web/dou/-/portaria-n-249-de-13-de-agosto-de-2026-725519096) · texto lido em 22/12/2026 |
| *vaga* (ex-Fernando Mosna) | Diretoria | vaga desde 14/08/2026 | — | — | substituto(s): Ludimila Lima da Silva (substituta desde 14/08/2026) |

## ANM

Fonte: `data/anm/mandatos.json`; vagas: `data/anm/vacancias.json`. Atos: 3 de 3 em exercício com `ato_dou` (3 com link lido).

| Nome | Cargo | Situação | Início | Fim | Ato |
|---|---|---|---|---|---|
| *vaga* (ex-Mauro Sousa) | Diretoria-Geral | vaga desde 05/12/2026 | — | — | substituto(s): José Fernando Gomes responde como DG substituto |
| José Fernando de Mendonça Gomes Júnior | Diretor | titular | 01/09/2025 | 04/12/2028 | Nomeação: decreto de 28 de agosto de 2025 (DOU) [link DOU](https://www.in.gov.br/web/dou/-/decreto-de-28-de-agosto-de-2025-651712105) · texto lido em 29/11/2026 |
| Fábio Fernando Borges | Diretor substituto | substituto na vaga de Roger Romão Cabral | 12/2025 | — | Decretos de 30/01/2025 (DOU 31/01/2025, Seção 2, designação para a lista de substituição, terceiro substituto) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-30-de-janeiro-de-2025-610203719) · texto lido em 16/11/2026 |
| Luiz Paniago Neves | Diretor substituto | substituto na vaga de Tasso Mendonça Júnior | início não localizado | — | Decretos de 30/01/2025 (DOU 31/01/2025, Seção 2, designação para a lista de substituição, primeiro substituto) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-30-de-janeiro-de-2025-610203719) · texto lido em 04/12/2026 |
| *vaga* (ex-Tasso Mendonça) | Diretoria | vaga desde 05/12/2025 | — | — | substituto(s): Fábio Fernando Borges até 29/11/2026; Luiz Paniago Neves desde 30/11/2026 (Portaria ANM 682) |
| *vaga* (ex-Roger Cabral) | Diretoria | vaga desde 05/12/2025 | — | — | substituto(s): Luiz Paniago Neves até 29/11/2026; Fábio Fernando Borges desde 30/11/2026 (Portaria ANM 682) |
| *vaga* (ex-Caio Seabra) | Diretoria | vaga desde 05/12/2026 | — | — | substituto(s): sem informação |

Linhas sem posse registrada (campo `posse` vazio): o início é a data do ato ou do exercício, não da posse.

## ANP

Fonte: `data/anp/mandatos.json`; vagas: tabela IRIS. Atos: 5 de 5 em exercício com `ato_dou` (0 com link lido).

| Nome | Cargo | Situação | Início | Fim | Ato |
|---|---|---|---|---|---|
| Artur Watt Neto | Diretor-Geral | titular | 29/08/2025 | 22/12/2029 | Decreto de 28/08/2025 (DOU 29/08/2025, nº 164, Seção II, p. 2, segundo o Senado) (sem link) · texto não conferido |
| Symone Christine de Santana Araújo | Diretora | titular | 10/11/2020 | 27/03/2027 | 1º mandato: Decreto de 09/11/2020 (DOU 10/11/2020); recondução: Decreto de 18/04/2022 (DOU 18/04/2022, edição extra) (sem link) · texto não conferido |
| Pietro Adamo Sampaio Mendes | Diretor | titular | 29/08/2025 | 22/12/2028 | Decreto de 28/08/2025 (DOU 29/08/2025, nº 164, Seção II, p. 2, segundo o Senado) (sem link) · texto não conferido |
| Julio Cesar Candia Nishida | Diretor substituto (Diretoria 2) | substituto | 13/10/2026 | — | noticiada em 07/10/2026 (iNFRA), portaria a confirmar; lista de substituição: Decretos de 10/03/2026 (sem link) · texto não conferido |
| Amanda Duarte Gondim | Diretora substituta (Diretoria 3) | substituto | 10/11/2026 | — | Portaria ANP nº 387, de 04/11/2026 (DOU 05/11/2026, Seção 2) (sem link) · texto lido em 22/12/2026 |
| *vaga* (ex-Daniel Maia Vieira) | Diretoria | vaga desde 10/10/2026 | — | — | substituto: Julio Cesar Candia Nishida (desde 13/10/2026) |
| *vaga* (ex-Fernando Moura Alves) | Diretoria | vaga desde 09/11/2026 | — | — | substituto: Amanda Duarte Gondim (desde 10/11/2026) |

Linhas sem posse registrada (campo `posse` vazio): o início é a data do ato ou do exercício, não da posse.

## ANATEL

Fonte: `data/anatel/mandatos.json`; vagas: `data/anatel/vacancias.json`. Atos: 5 de 5 em exercício com `ato_dou` (5 com link lido).

| Nome | Cargo | Situação | Início | Fim | Ato |
|---|---|---|---|---|---|
| *vaga* (ex-Carlos Manuel Baigorri) | Presidência do Conselho Diretor | vaga desde 05/11/2026 | — | — | substituto(s): Alexandre Freire (Presidente substituto, Portaria de Pessoal nº 1.077/2026, lida, a partir de 05/11/2026 até a investidura de novo Presidente); Nilo Pasquali (conselheiro substituto, Portaria nº 1.048/2026, lida) |
| Alexandre Reis Siqueira Freire | Conselheiro; Presidente substituto (designado pela Portaria de Pessoal nº 1.133/2025; exerce interinamente a Presidência desde 05/11/2026) | titular | 08/12/2022 | 04/11/2027 | Decreto de 29/11/2022 (DOU 30/11/2022, Seção 2, Edição Extra B) [link DOU](https://www.in.gov.br/web/dou/-/decreto-de-29-de-novembro-de-2022-446942644) · texto lido em 17/11/2026<br>+ Portaria de Pessoal nº 1.077, de 29/10/2026 (DOU 03/11/2026, Seção 2) [link](https://www.in.gov.br/web/dou/-/portaria-de-pessoal-n-1.077-de-29-de-outubro-de-2026-741249639) · texto lido em 17/11/2026 |
| Edson Victor Eugenio de Holanda | Conselheiro | titular | 01/09/2025 | 04/11/2029 | Decretos de 28/08/2025 (DOU 29/08/2025, Seção 2), primeiro decreto [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-28-de-agosto-de-2025-651712128) · texto lido em 16/11/2026 |
| Octavio Penna Pieranti | Conselheiro | titular | 01/09/2025 | 04/11/2028 | Decretos de 28/08/2025 (DOU 29/08/2025, Seção 2), segundo decreto [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-28-de-agosto-de-2025-651712128) · texto lido em 16/11/2026 |
| Nilo Pasquali | Conselheiro substituto (superintendente de Planejamento e Regulamentação) | substituto | 04/11/2022 | — | Portaria de Pessoal nº 1.048, de 23/10/2026 (DOU 26/10/2026, Seção 2): convoca a partir de 05/11/2026 [link DOU](https://www.in.gov.br/web/dou/-/portaria-de-pessoal-n-1.048-de-23-de-outubro-de-2026-740384729) · texto lido em 17/11/2026 |
| Suzana Silva Rodrigues | Conselheira substituta | substituto | 01/09/2026 | — | Portaria de Pessoal nº 846, de 31/08/2026 (DOU 01/09/2026, Seção 2): convoca a partir de 01/09/2026 [link DOU](https://www.in.gov.br/web/dou/-/portaria-de-pessoal-n-846-de-31-de-agosto-de-2026-729346535) · texto lido em 17/11/2026 |
| *vaga* (ex-Vicente Bandeira de Aquino Neto) | 5º assento do Conselho Diretor | vaga desde 05/11/2025 | — | — | substituto(s): Cristiana Camarate (05/11/2025 a ~03/03/2026), Nilo Pasquali (a partir de 04/03/2026) e Suzana Rodrigues (a partir de 01/09/2026, Portaria de Pessoal nº 846/2026 lida) |

Linhas sem posse registrada (campo `posse` vazio): o início é a data do ato ou do exercício, não da posse.

## ANVISA

Fonte: `data/anvisa/mandatos.json`; vagas: tabela IRIS. Atos: 4 de 5 em exercício com `ato_dou` (0 com link lido, 4 com link não lido); 1 a confirmar.

| Nome | Cargo | Situação | Início | Fim | Ato |
|---|---|---|---|---|---|
| Leandro Pinheiro Safatle | Diretor-Presidente | titular | 29/08/2025 | 21/12/2029 | Decretos de 28/08/2025 (DOU 29/08/2025) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-28-de-agosto-de-2025-651773350) · texto não conferido |
| Daniel Meirelles Fernandes Pereira | Diretor (3ª, depois 5ª e 2ª diretorias; hoje 4ª Diretoria) | titular | 25/07/2022 | 24/07/2027 | Decretos de 25/04/2022 (DOU) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-25-de-abril-de-2022-394914132) · texto não conferido |
| Daniela Marreco Cerqueira | Diretora (2ª, depois 3ª Diretoria) | titular | 29/08/2025 | 12/12/2029 | Decretos de 28/08/2025 (DOU 29/08/2025) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-28-de-agosto-de-2025-651773350) · texto não conferido |
| Thiago Lopes Cardoso Campos | Diretor (5ª Diretoria) | titular | 29/08/2025 | 31/03/2030 | Decretos de 28/08/2025 (DOU 29/08/2025) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-28-de-agosto-de-2025-651773350) · texto não conferido |
| Marcelo Mario Matos Moreira | Diretor Interino (2023) e Diretor Substituto (4ª Diretoria desde dez/2025) | substituto | 20/12/2025 | — | **ato a confirmar** (ato ainda não registrado em `ato_dou`) |
| *vaga* (ex-Rômison Mota) | 3ª Diretoria | vaga desde 19/12/2025 | — | — | substituto: Marcelo Mario Matos Moreira |

## ANS

Fonte: `data/ans/mandatos.json`; vagas: tabela IRIS. Atos: 4 de 5 em exercício com `ato_dou` (0 com link lido, 3 com link não lido); 1 a confirmar.

| Nome | Cargo | Situação | Início | Fim | Ato |
|---|---|---|---|---|---|
| Wadih Nemer Damous Filho | Diretor-Presidente | titular | 02/09/2025 | 22/12/2029 | Decretos de 28/08/2025 (DOU 29/08/2025) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-28-de-agosto-de-2025-651770818) · texto não conferido |
| Lenise Barcellos de Mello Secchin | Diretora (DIPRO) | titular | 02/09/2025 | 25/05/2030 | Decretos de 28/08/2025 (DOU 29/08/2025) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-28-de-agosto-de-2025-651770818) · texto não conferido |
| Carla de Figueiredo Soares | Diretora Interina (Diretor-Presidente Interino de 31/01/2025 a 28/08/2025; responsável pela DIOPE desde 09/2026); 1ª substituta da lista de substituição | substituto | 31/01/2025 | — | **ato a confirmar** (o cadastro cita nomeação de 03/09/2026 (DOU); ato ainda não registrado em `ato_dou`) |
| Francisco José D'Ângelo Pinto | Diretor substituto (vaga de Jorge Aquino); responsável pela DIGES | substituto | 03/09/2026 | — | Portaria de Pessoal ANS nº 250, de 03/09/2026 (DOU 04/09/2026; publicada como nº 249 e retificada no DOU de 08/09/2026) (sem link) · texto lido em 22/12/2026 |
| Celina Maria Ferro de Oliveira | Diretora Interina (DIFIS) | substituto | 25/09/2026 | — | Portaria de Pessoal ANS nº 273, de 25/09/2026 [link DOU](https://www.in.gov.br/web/dou/-/portaria-de-pessoal-ans-n-273-de-25-de-setembro-de-2026-734892745) · texto não conferido |
| *vaga* (ex-Mauricio Nunes da Silva) | DIGES | vaga desde 07/09/2025 | — | — | substituto: Carla de Figueiredo Soares (convocada em 03/09/2026, DOU 04/09/2026; responsável pela DIOPE) |
| *vaga* (ex-Jorge Aquino Lopes) | DIOPE | vaga desde 26/08/2026 | — | — | substituto: Francisco José D'Ângelo Pinto (Portaria de Pessoal ANS 250, DOU 04/09/2026; responsável pela DIGES) |
| *vaga* (ex-Eliane Medeiros) | DIFIS | vaga desde 24/09/2026 | — | — | substituto: Celina Maria Ferro de Oliveira (interina) |

## ANTAQ

Fonte: `data/antaq/mandatos.json`; vagas: `data/antaq/vacancias.json`. Atos: 5 de 5 em exercício com `ato_dou` (3 com link lido).

| Nome | Cargo | Situação | Início | Fim | Ato |
|---|---|---|---|---|---|
| Frederico Carvalho Dias | Diretor-Geral | titular | 28/08/2025 | 18/02/2030 | Nomeação: Decretos de 28 de agosto de 2025 (DOU) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-28-de-agosto-de-2025-651717433) · texto lido em 29/11/2026 |
| Caio César Farias Leôncio | Diretor (Diretor-Geral substituto/interino 20/02/2025–ago/2025) | titular | 14/12/2022 | 13/12/2027 | Nomeação: Decretos de 13 de dezembro de 2022 (DOU) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-13-de-dezembro-de-2022-450251524) · texto lido em 29/11/2026 |
| Wilson Pereira de Lima Filho | Diretor | titular | 14/12/2022 | 18/02/2027 | Nomeação: Decreto de 29 de novembro de 2022 (DOU) [link DOU](https://www.in.gov.br/web/dou/-/decreto-de-29-de-novembro-de-2022-446942807) · texto lido em 29/11/2026 |
| Alexandre Palmieri Florambel | Diretor substituto | substituto | 18/08/2026 | 18/02/2027 | Portaria de Pessoal nº 21/DG, de 17/08/2026 (DOU 18/08/2026, Seção 2) (sem link) · texto lido em 22/12/2026 |
| Cristina Castro Lucas de Souza | Diretora substituta (vaga de Alber Vasconcelos) | substituto | 15/12/2026 | — | Portaria de Pessoal nº 33/DG, de 14/12/2026 (DOU 15/12/2026, Seção 2, pág. 38) (sem link) · texto lido em 22/12/2026 |
| *vaga* (ex-Flávia Takafashi) | Diretoria | vaga desde 19/02/2026 | — | — | substituto(s): Cristina Castro (substituta, fev–ago/2026); Alexandre Florambel (substituto desde 18/08/2026) |
| *vaga* (ex-Alber Vasconcelos) | Diretoria | vaga desde 14/12/2026 | — | — | substituto(s): Cristina Castro Lucas de Souza (substituta, Portaria de Pessoal 33/DG) |

Linhas sem posse registrada (campo `posse` vazio): o início é a data do ato ou do exercício, não da posse.

## ANTT

Fonte: `data/mandatos.json`; vagas: `data/vacancias.json`. Atos: 5 de 5 em exercício com `ato_dou` (4 com link lido).

| Nome | Cargo | Situação | Início | Fim | Ato |
|---|---|---|---|---|---|
| Guilherme Theo Rodrigues da Rocha Sampaio | Diretor-Geral (diretor desde 2021) | titular | 29/08/2025 | 18/02/2030 | Nomeação: decreto de 28 de agosto de 2025 (DOU) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-28-de-agosto-de-2025-651758500) · texto lido em 29/11/2026 |
| Felipe Queiroz | Diretor | titular | 23/12/2022 | 18/02/2027 | Nomeação: decreto de 6 de dezembro de 2022 (DOU) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-6-de-dezembro-de-2022-448599384) · texto lido em 29/11/2026 |
| Lucas Asfor Rocha Lima | Diretor | titular | 19/02/2023 | 18/02/2028 | Nomeação: decreto de 6 de dezembro de 2022 (DOU) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-6-de-dezembro-de-2022-448599384) · texto lido em 29/11/2026 |
| Alex Antonio de Azevedo Cruz | Diretor | titular | 29/08/2025 | 18/02/2030 | Nomeação: decreto de 28 de agosto de 2025 (DOU) [link DOU](https://www.in.gov.br/web/dou/-/decretos-de-28-de-agosto-de-2025-651758500) · texto lido em 29/11/2026 |
| Marcelo Cardoso Fonseca | Diretor substituto, Diretoria 4 (Marcelo Cardoso Fonseca) | substituto | 24/08/2026 | 20/02/2027 | Portaria DG nº 190, de 20/08/2026 (DOU 24/08/2026, Seção 2) (sem link) · texto lido em 22/12/2026 |
| *vaga* (ex-Severino Neto) | Diretoria 4 | vaga desde 19/02/2026 | — | — | substituto(s): Alessandro Baumgartner (20/02–21/08/2026); Marcelo Fonseca (24/08/2026–) |

## ANPD

Fonte: `data/anpd/mandatos.json`; vagas: `data/anpd/vacancias.json`. Atos: 2 de 2 em exercício com `ato_dou` (2 com link lido).

| Nome | Cargo | Situação | Início | Fim | Ato |
|---|---|---|---|---|---|
| *vaga* (ex-Waldemar Ortunho) | Diretor-Presidente | vaga desde 06/11/2026 | — | — | substituto(s): Iagê Miola (Diretor-Presidente Interino pela Portaria GABPR/ANPD 758/2026) |
| Iagê Zendron Miola | Diretor (Diretor-Presidente Interino desde 06/11/2026, Portaria GABPR/ANPD 758/2026) | titular | 23/12/2024 | 22/12/2028 | Decreto de 20/12/2024 (DOU nº 246, 23/12/2024, Seção 2), mandato de quatro anos; interinidade: Portaria GABPR/ANPD nº 758, de 05/11/2026 (DOU nº 209, 06/11/2026, Seção 2) [link DOU](https://www.in.gov.br/web/dou/-/decreto-de-20-de-dezembro-de-2024-603362933) · texto lido em 16/11/2026 |
| Lorena Giuberti Coutinho | Diretora | titular | 29/08/2025 | 28/08/2029 | Decreto de 28/08/2025 (DOU nº 164, 29/08/2025, Seção 2), mandato de quatro anos, na vaga decorrente do término do mandato de Joacil Basílio Rael [link DOU](https://www.in.gov.br/web/dou/-/decreto-de-28-de-agosto-de-2025-651761551) · texto lido em 16/11/2026 |
| *vaga* (ex-Arthur Sabbat) | 5º assento | vaga desde 06/11/2025 | — | — | substituto(s): sem substituto designado |
| *vaga* (ex-Miriam Wimmer) | Diretoria | vaga desde 16/12/2026 | — | — | substituto(s): sem informação |

Linhas sem posse registrada (campo `posse` vazio): o início é a data do ato ou do exercício, não da posse.

## ARTESP (estadual)

Fonte: `data/artesp/mandatos.json`. Atos: 0 de 5 em exercício com `ato_dou` (0 com link lido); 5 a confirmar.

Nota: agência estadual (SP): atos no DOE-SP e aprovação na ALESP (não DOU/Senado); DOE-SP e ALESP não abrem a partir da nuvem; o fim do mandato é o fim legal informado por notícia ou parecer, não por decreto lido.

| Nome | Cargo | Situação | Início | Fim | Ato |
|---|---|---|---|---|---|
| André Isper Rodrigues Barnabé | Diretor-Presidente | titular | 07/10/2024 | 30/06/2029 | **ato a confirmar** (o cadastro cita nomeação de 07/10/2024 (DOE-SP); [fonte alternativa](https://diariodotransporte.com.br/2024/10/07/tarcisio-de-freitas-nomeia-andre-isper-para-o-cargo-de-diretor-presidente-da-artesp/); ato não localizado)<br>+ Decreto Legislativo nº 2.554, de 10/09/2024 (ALESP) [link](https://www.al.sp.gov.br/repositorio/legislacao/decreto.legislativo/2024/decreto.legislativo-2554-10.09.2024.html) · texto não aberto |
| Diego Albert Zanatto | Diretor (nomeado como Diretor de Controle Econômico e Financeiro; nas atas, Diretoria 2 - DIR-DZ) | titular | 07/10/2024 | 30/06/2030 | **ato a confirmar** (o cadastro cita nomeação de 07/10/2024 (DOE-SP); [fonte alternativa](https://diariodotransporte.com.br/2024/10/07/tarcisio-de-freitas-nomeia-andre-isper-para-o-cargo-de-diretor-presidente-da-artesp/); ato não localizado) |
| Guilherme Martins Pellegrini | Diretor | titular | 09/10/2026 | 01/07/2032 | **ato a confirmar** (o cadastro cita nomeação de 09/10/2026 (DOE-SP); [fonte alternativa](https://diariodotransporte.com.br/2026/10/09/guilherme-martins-pellegrini-e-nomeado-diretor-da-artesp-com-mandato-ate-julho-de-2032/); ato não localizado) |
| Fernanda Esbízaro Rodrigues Rudnik | Diretora (nas atas, Diretoria 3 - DIR-FR; foco metroferroviário) | titular | início não localizado | — | **ato a confirmar** ([fonte alternativa](https://www.dgabc.com.br/Noticia/4254003/advogada-assume-diretoria-da-artesp-com-foco-no-setor-metroferroviario); ato não localizado) |
| Raquel França Carneiro | Diretora (nas atas, Diretoria 4 - DIR-RC) | titular | início não localizado | 01/07/2031 | **ato a confirmar** ([fonte alternativa](https://www.al.sp.gov.br/repositorio/legislacao/decreto.legislativo/2025/decreto.legislativo-2563-14.05.2025.html); ato não localizado)<br>+ Decreto Legislativo nº 2.563, de 14/05/2025 (ALESP) [link](https://www.al.sp.gov.br/repositorio/legislacao/decreto.legislativo/2025/decreto.legislativo-2563-14.05.2025.html) · texto não aberto |

Linhas sem posse registrada (campo `posse` vazio): o início é a data do ato ou do exercício, não da posse.

