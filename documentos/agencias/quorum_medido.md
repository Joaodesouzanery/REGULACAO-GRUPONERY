# Quórum medido na base de votos (desde 2023-01-01)

Gerado por `python3 pipeline/quorum_agencias.py` em 28/12/2026 e conferido pelas auditorias de 20 e 22/12/2026 (`documentos/agencias/auditoria_quorum.md`). Só reuniões analisadas e transmitidas; a ANPD fica fora desta tabela de sessões, porque decide por circuito eletrônico (176 circuitos de 2021 a 2026 lidos nas atas, todos sem voto contrário); ARTESP não tem base de votos. «Presentes» inclui substitutos (que votam, leitura da Lei 9.986 art. 10: não há regra expressa). Legenda automática: placar e nomes podem errar.

## 1. Sessões por número de diretores presentes

A unidade é a **sessão**: vídeos da mesma sessão (Parte 1, Parte 2 e gravação integral, comuns na ANEEL) entram uma vez, com o maior número de presentes. A ANS tem uma sessão com 6 presentes, contada em «5 ou mais».

| Agência | vídeos | sessões | 5 ou mais | 4 | 3 | 2 ou menos | com número par (4 ou 2) |
|---|---:|---:|---:|---:|---:|---:|---:|
| ANTT | 124 | 124 | 73 | 29 | 22 | 0 | 29 (23%) |
| ANA | 102 | 102 | 34 | 49 | 18 | 1 | 50 (49%) |
| ANAC | 64 | 64 | 8 | 46 | 10 | 0 | 46 (72%) |
| ANATEL | 45 | 45 | 35 | 10 | 0 | 0 | 10 (22%) |
| ANEEL | 307 | 169 | 61 | 76 | 31 | 1 | 76 (45%) |
| ANM | 58 | 55 | 29 | 24 | 1 | 1 | 25 (45%) |
| ANP | 95 | 93 | 55 | 33 | 5 | 0 | 33 (35%) |
| ANS | 94 | 94 | 60 | 26 | 7 | 1 | 27 (29%) |
| ANTAQ | 45 | 45 | 34 | 9 | 2 | 0 | 9 (20%) |
| ANVISA | 83 | 78 | 40 | 23 | 15 | 0 | 23 (29%) |

## 2. Processos sem decisão por empate ou falta do terceiro voto, por causa

Lista curada em `data/quorum_casos.json` (releitura cega de 22/12/2026, um caso por processo; vídeos da mesma sessão contam uma vez). Só a primeira tabela responde «parou porque falta diretor».

### Cadeira vaga (ANEEL, maio de 2024 a janeiro de 2025): 24 processos

A quinta cadeira ficou sem ninguém depois da saída de Hélvio Guerra (maio de 2024) até a estreia da substituta Ludimila Lima (28/01/2025). 19 destes processos são os que a própria ANEEL contou como «empatados por falta de quórum na diretoria» ([vídeo de 01/07/2025](https://www.youtube.com/watch?v=zwmZqcBj-Tc&t=1647s)); os outros são DEMEI/Eletrocar, Transmissora Acre, Amazonas Energia, Eletronorte e Eldorado. Nos sete da Âmbar houve também uma suspeição. A lista dos 19 foi publicada em 13/01/2025 pela [agência eixos](https://eixos.com.br/energia-eletrica/diretora-substituta-da-aneel-pode-desempatar-processos-de-quitacao-de-emprestimos-e-descontos-por-uso-da-rede-veja-lista-completa/).

Até a decisão: mediana de 70 dias, de 0 a 203 (21 de 24 com decisão rastreada).

| Agência | Travou em | Interessado | Assunto | Placar | Decidido em | Dias | Prova |
|---|---|---|---|---|---|---:|---|
| ANEEL | [10/12/2024](https://www.youtube.com/watch?v=p_V-R366tX0&t=27779s) | PCH Mantovilis | Excludente de responsabilidade por atraso (data e motivo do empate ditos na sessão de 04/02/2025) | 2 x 2 | [28/01/2025](https://www.youtube.com/watch?v=L6ZbLyfEICo&t=3974s): indeferido por maioria | 49 | vídeo + imprensa |
| ANEEL | [10/12/2024](https://www.youtube.com/watch?v=OmKQFBnGDBU&t=17601s) | Geradores da MP 1.212 (CP 28/2024) | Postergação dos contratos de uso da transmissão | 2 x 2 | [01/07/2025](https://www.youtube.com/watch?v=zwmZqcBj-Tc&t=7490s): aprovada resolução por maioria | 203 | vídeo + imprensa |
| ANEEL | [10/12/2024](https://www.youtube.com/watch?v=OmKQFBnGDBU&t=19011s) | Eldorado (UTE Onça Pintada) | Excludente de responsabilidade por atraso e multa (varredura de 22/12/2026, confirmada por segundo leitor) | 2 x 1 | [18/02/2025](https://www.youtube.com/watch?v=on4zt4X86Z8&t=26380s): reconsideração negada e multa mantida, por maioria | 70 | só vídeo |
| ANEEL | [19/11/2024](https://www.youtube.com/watch?v=eLVLEmlZ-6k&t=2198s) | Barra Bonita Óleo e Gás | Extinção de processos da UTE Barra Bonita I (placar do bloco deduzido) | 2 x 2 | [28/01/2025](https://www.youtube.com/watch?v=L6ZbLyfEICo&t=11143s): extinto por perda de objeto, por maioria | 70 | vídeo + imprensa |
| ANEEL | [19/11/2024](https://www.youtube.com/watch?v=eLVLEmlZ-6k&t=8591s) | Echoenergia e Neoenergia | Prazo da REN 1.080/2023 (só parte dos pedidos empatou) | 2 x 2 | [28/01/2025](https://www.youtube.com/watch?v=L6ZbLyfEICo&t=3672s): indeferido por maioria | 70 | vídeo + imprensa |
| ANEEL | [19/11/2024](https://www.youtube.com/watch?v=eLVLEmlZ-6k&t=8693s) | Grupo Âmbar (EPP e Edlux X) (7 processos) | Extinção de sete processos por perda de objeto | 1 x 2, com uma suspeição | [28/01/2025](https://www.youtube.com/watch?v=L6ZbLyfEICo&t=10838s): extintos por maioria | 70 | vídeo + imprensa |
| ANEEL | [29/10/2024](https://www.youtube.com/watch?v=XDe2usRj5Q0&t=1112s) | CEEE-D | Recurso contra auto de infração 2/2022 da AGERGS (placar do bloco deduzido) | 2 x 2 | [28/01/2025](https://www.youtube.com/watch?v=L6ZbLyfEICo&t=4931s): multa mantida por maioria | 91 | vídeo + imprensa |
| ANEEL | [29/10/2024](https://www.youtube.com/watch?v=XDe2usRj5Q0&t=1112s) | Atmo Comercializadora | Efeito suspensivo contra desligamento da CCEE (placar do bloco deduzido) | 2 x 2 | [28/01/2025](https://www.youtube.com/watch?v=L6ZbLyfEICo&t=5268s): efeito suspensivo concedido por maioria | 91 | vídeo + imprensa |
| ANEEL | [29/10/2024](https://www.youtube.com/watch?v=XDe2usRj5Q0&t=7073s) | CCEE e distribuidoras | Contas Covid e Escassez Hídrica: envio do caso à CGU, ao Congresso e ao TCU (só os itens 3, 4 e 5 empataram; a consulta pública foi aprovada por unanimidade no mesmo dia) | 2 x 2 | [28/01/2025](https://www.youtube.com/watch?v=L6ZbLyfEICo&t=2996s): por maioria, não enviar | 91 | vídeo + imprensa |
| ANEEL | [29/10/2024](https://www.youtube.com/watch?v=XDe2usRj5Q0&t=9279s) | Casa dos Ventos e Parnaíba Geração | TUST do ciclo 2023-2024 (em 18/02/2025 formou-se maioria, mas houve pedido de vista; decisão final não rastreada) | 2 x 2 | não rastreada |  | vídeo + imprensa |
| ANEEL | [27/09/2024](https://www.youtube.com/watch?v=EdGyWXxFIs0&t=16278s) | Amazonas Energia | Transferência do controle societário (plano da empresa) (em 01/10/2024 (vídeo 3qiBtNsJWGY) a maioria (3 x 1) aprovou a transferência nos termos da área técnica; o plano da empresa seguiu empatado) | 2 x 2 | não rastreada |  | vídeo + imprensa |
| ANEEL | [27/09/2024](https://www.youtube.com/watch?v=EdGyWXxFIs0&t=17097s) | Eletronorte, Amazonas Energia e CCEE | Conversão de contratos de termelétricas (CP 22/2024) (empate mantido em 01/10/2024; volta à pauta não rastreada) | 2 x 2 | não rastreada |  | só vídeo |
| ANEEL | [24/09/2024](https://www.youtube.com/watch?v=tXK9fRz8vcU&t=8320s) | Kamai Solar Power | Cautelar para orçamento de conexão de 7 usinas solares | 2 x 2 | [28/01/2025](https://www.youtube.com/watch?v=L6ZbLyfEICo&t=5442s): cautelar negada | 126 | vídeo + imprensa |
| ANEEL | [17/09/2024](https://www.youtube.com/watch?v=8kVPPBxd7Rk&t=8619s) | Transmissora Acre | Flexibilização do contrato de concessão 11/2020 | 2 x 2 | [10/12/2024](https://www.youtube.com/watch?v=WCXtTuoWY2s&t=9121s): acatado em parte por maioria (3 x 1), ainda com quatro diretores | 84 | só vídeo |
| ANEEL | [03/09/2024](https://www.youtube.com/watch?v=0YT2fUpwTyE&t=7405s) | PCH Cazuza Ferreira | Prazo da outorga (Lei 14.120/2021) (um dos quatro votos tinha sido dado em sessão anterior) | 2 x 2 | [28/01/2025](https://www.youtube.com/watch?v=L6ZbLyfEICo&t=7250s): indeferido por maioria | 147 | vídeo + imprensa |
| ANEEL | [27/08/2024](https://www.youtube.com/watch?v=maSjttQyFhI&t=5224s) | CEEE-D | Auto de infração 1/2022 da AGERGS: multa ou advertência por não enviar no prazo informações sobre o temporal de 06/03/2022 | 2 x 2 | [28/01/2025](https://www.youtube.com/watch?v=L6ZbLyfEICo&t=4204s): multa mantida por maioria | 154 | vídeo + imprensa |
| ANEEL | [23/07/2024](https://www.youtube.com/watch?v=gcVkwhTOgcE&t=6854s) | São Martinho | Interligação das usinas Boa Vista e São Martinho | 2 x 2 | [28/01/2025](https://www.youtube.com/watch?v=L6ZbLyfEICo&t=5040s): negado por maioria | 189 | vídeo + imprensa |
| ANEEL | [16/07/2024](https://www.youtube.com/watch?v=6mu5123YTI8&t=4922s) | DEMEI e Eletrocar | Reajuste tarifário 2024 (empate de manhã, decidido no mesmo dia: não conta como processo parado) | 2 x 2 | [16/07/2024](https://www.youtube.com/watch?v=23teYK_otG8&t=7507s): empresas retiraram o pedido à tarde; homologado por unanimidade | 0 | só vídeo |

### Duas cadeiras vagas (ANVISA, dezembro de 2024 a agosto de 2025): 1 processo

Não é empate: com três diretores, qualquer divergência impede os três votos exigidos. A presidência avisou em [05/02/2025](https://www.youtube.com/watch?v=gBV0W7-RBBQ&t=1689s) que, sem três votos coincidentes, a deliberação ficaria suspensa até a composição do colegiado.

Até a decisão: mediana de 308 dias, de 308 a 308 (1 de 1 com decisão rastreada).

| Agência | Travou em | Interessado | Assunto | Placar | Decidido em | Dias | Prova |
|---|---|---|---|---|---|---:|---|
| ANVISA | [26/03/2025](https://www.youtube.com/watch?v=KlH1Km6FSAk&t=10542s) | RDC 660/2022 (importação de produtos de cannabis) | Incluir a mudança da norma na consulta pública da RDC 327 (a consulta pública principal foi aprovada; só esse ponto ficou suspenso até a recomposição do quórum; o colegiado voltou a cinco em setembro de 2025) | sem três votos (três diretores, duas cadeiras vagas) | [28/01/2026](https://www.youtube.com/watch?v=P23Ig88vx_k&t=10783s): aberto o processo de revisão, por unanimidade | 308 | só vídeo |

### Vaga somada à ausência de um diretor (só três presentes): 7 processos

Mesmo período; a mesa citou a ausência, mas com a cadeira ocupada haveria quatro votos.

Até a decisão: mediana de 10.5 dias, de 7 a 126 (6 de 7 com decisão rastreada).

| Agência | Travou em | Interessado | Assunto | Placar | Decidido em | Dias | Prova |
|---|---|---|---|---|---|---:|---|
| ANEEL | [12/11/2024](https://www.youtube.com/watch?v=Dn7JfPVjIic&t=3205s) | Comercializadoras do grupo Âmbar (2 processos) | Intimação de comercializadoras (itens 21 e 22 do bloco) (Diretor-Geral ausente e um diretor suspeito, com a quinta cadeira vaga) | só dois votos (faltou o 3º voto) | [19/11/2024](https://www.youtube.com/watch?v=eLVLEmlZ-6k&t=2130s): aprovados com o voto que faltava | 7 | só vídeo |
| ANEEL | [13/08/2024](https://www.youtube.com/watch?v=uz86LqeSd9U&t=3105s) | PCH Lúcia Cherobim | Excludente de responsabilidade | 2 x 1 (faltou o 3º voto) | [20/08/2024](https://www.youtube.com/watch?v=gYVnjL9-Y90&t=839s): provido em parte, 3 x 1 | 7 | só vídeo |
| ANEEL | [30/07/2024](https://www.youtube.com/watch?v=98fX2CP7x-Q&t=6948s) | Azulão Geração (UTE Jaguatirica II) | Excludente de responsabilidade (placar confirmado na sessão de 03/12/2024; parte da espera foi pedido de vista de 20/08/2024) | 2 x 1 (faltou o 3º voto) | [03/12/2024](https://www.youtube.com/watch?v=EXzAaDz1x-I&t=6363s): provido em parte por unanimidade | 126 | só vídeo |
| ANEEL | [09/07/2024](https://www.youtube.com/watch?v=VJKFCjhb-9Q&t=9714s) | Petrobras (UTE Nova Piratininga) | Custos da usina em 2021 (em 16/07/2024 houve pedido de vista; decisão posterior (Despacho 1798/2025) sem data rastreada) | 1 x 2 (faltou o 3º voto) | não rastreada |  | só vídeo |
| ANEEL | [09/07/2024](https://www.youtube.com/watch?v=VJKFCjhb-9Q&t=29464s) | Consulta Pública 3/2024 | Regras do Minha Casa Minha Vida (retirado em 16/07/2024) | 1 x 1 x 1 | [23/07/2024](): aprovado por unanimidade | 14 | só vídeo |
| ANEEL | [02/07/2024](https://www.youtube.com/watch?v=VK7QoNG4WJ4&t=9666s) | Dunamis | Cronograma de usinas fotovoltaicas | 2 x 1 (faltou o 3º voto) | [16/07/2024](https://www.youtube.com/watch?v=6mu5123YTI8&t=12213s): negado por maioria | 14 | só vídeo |

### Ausência, impedimento, férias, missão ou vista: 20 processos

A cadeira estava ocupada. Nem todos têm decisão rastreada.

Até a decisão: mediana de 17.5 dias, de 7 a 541 (16 de 20 com decisão rastreada).

| Agência | Travou em | Interessado | Assunto | Placar | Decidido em | Dias | Prova |
|---|---|---|---|---|---|---:|---|
| ANVISA | [25/11/2026](https://www.youtube.com/watch?v=4-LIw6JHZwA&t=6184s) | Norma (GGFIS): insumos de agonistas de GLP-1 | Importação de insumos de agonistas de GLP-1 para manipulação; retirado de pauta em 25/11/2026 por falta de quórum, como dito na sessão de 16/12/2026 (motivo dito em 16/12/2026 por Thiago Campos; em 25/11 a retirada foi anunciada sem motivo) | sem votação | [16/12/2026](https://www.youtube.com/watch?v=4-LIw6JHZwA&t=14721s): proposta do relator rejeitada por maioria; prevaleceu o voto-vista | 21 | só vídeo |
| ANEEL | [20/10/2026](https://www.youtube.com/watch?v=i3EJEj76hOI&t=8372s) | Energisa Mato Grosso | Recurso contra auto de infração (ICMS de consumidores com geração própria) (varredura de 22/12/2026, confirmada por segundo leitor) | 2 x 1 | não rastreada |  | só vídeo |
| ANEEL | [20/10/2026](https://www.youtube.com/watch?v=i3EJEj76hOI&t=9703s) | Voltalia (eólicas Potiguar C11 e C12) | Recurso contra indeferimento de outorga (varredura de 22/12/2026, confirmada por segundo leitor; pelos votos registrados (relatora e Willamy Frota de um lado, Gentil Nogueira e o Diretor-Geral do outro) o placar seria 2 a 2; a sessão não falou em voto de desempate nem citou norma) | 2 x 1 | [17/11/2026](https://www.youtube.com/watch?v=QHzI-Brg1_I&t=12612s): provido em parte: o Diretor-Geral, ausente em 20/10, votou com a divergência e proclamou a decisão por maioria | 28 | só vídeo |
| ANEEL | [30/06/2026](https://www.youtube.com/watch?v=ZTSS83pM5PA&t=16440s) | São Francisco Transmissão | Transferência de controle e cronograma | 2 x 2 | [11/08/2026](https://www.youtube.com/watch?v=34M8aLZY57k&t=13409s): aprovado por maioria | 42 | só vídeo |
| ANEEL | [30/06/2026](https://www.youtube.com/watch?v=ZTSS83pM5PA&t=8375s) | Hospital Haroldo Juaçaba | Compensação financeira (retorno não rastreado) | 2 x 2 | não rastreada |  | só vídeo |
| ANEEL | [16/06/2026](https://www.youtube.com/watch?v=jgFV8heabWw&t=521s) | Itapebi Geração | Pedido de reconsideração (varredura de 22/12/2026, confirmada por segundo leitor) | 2 x 1 | [30/06/2026](https://www.youtube.com/watch?v=ZTSS83pM5PA&t=8043s): recurso negado por maioria | 14 | só vídeo |
| ANEEL | [16/06/2026](https://www.youtube.com/watch?v=Lhl19fS3jnU&t=8783s) | Autoprodutores de energia (CP) | Regras da autoprodução (art. 16-B da Lei 9.074/1995) (varredura de 22/12/2026, confirmada por segundo leitor) | 2 x 1 | [30/06/2026](https://www.youtube.com/watch?v=ZTSS83pM5PA&t=7538s): decidido | 14 | só vídeo |
| ANEEL | [02/09/2025](https://www.youtube.com/watch?v=H7Swctf5EG0&t=6946s) | Grupo J&F (item 10 do bloco) | Matéria não enunciada na sessão (varredura de 22/12/2026, confirmada por segundo leitor) | sem quórum | não rastreada |  | só vídeo |
| ANS | [14/07/2025](https://www.youtube.com/watch?v=jUXf2xri04I&t=2597s) | Processo 33910243/2024 | Retirado do bloco por não somar três votos (férias); número incompleto no registro (varredura de 22/12/2026, confirmada por segundo leitor) | sem três votos | não rastreada |  | só vídeo |
| ANEEL | [13/05/2025](https://www.youtube.com/watch?v=7LRVRCVyf1g&t=441s) | Eletricidade da Amazônia | Prorrogação do contrato 192/98 | 2 x 2 | [20/05/2025](https://www.youtube.com/watch?v=pOwwTTVncx8&t=4513s): provido por maioria | 7 | só vídeo |
| ANEEL | [13/05/2025](https://www.youtube.com/watch?v=jy7jE2z1FL0&t=6263s) | CPFL Santa Cruz | Reajuste tarifário 2025: diferimento de cerca de R$ 111,7 milhões (varredura de 22/12/2026, confirmada por segundo leitor) | 2 x 2* | [20/05/2025](https://www.youtube.com/watch?v=pOwwTTVncx8&t=4304s): diferimento de R$ 100 milhões, efeito médio de +2,62% | 7 | só vídeo |
| ANEEL | [11/02/2025](https://www.youtube.com/watch?v=IGPSW33IiHA&t=6594s) | Abradee | Cautelar sobre perdas não técnicas | 2 x 2 | [18/02/2025](https://www.youtube.com/watch?v=L6NLXMpzLL8&t=8746s): negada por maioria | 7 | só vídeo |
| ANM | [02/12/2024](https://www.youtube.com/watch?v=gcl-4SBqMu0&t=4456s) | Ical | Prazo para cumprir exigência (diretoria completa no dia) | 2 x 2 | [27/05/2026](https://www.youtube.com/watch?v=cJ4QPb_jVZs&t=15371s): negado por maioria, 3 x 2 | 541 | vídeo + ata |
| ANEEL | [12/11/2024](https://www.youtube.com/watch?v=Dn7JfPVjIic&t=25489s) | Abradee e Neoenergia | Prazo de aporte (REN 948/2021) | 2 x 1 em um ponto | [20/05/2025](https://www.youtube.com/watch?v=pOwwTTVncx8&t=13050s): decidido por maioria nesse ponto | 189 | só vídeo |
| ANEEL | [10/09/2024](https://www.youtube.com/watch?v=ajea66yqJpY&t=495s) | ONS e transmissoras | Encargos de uso da transmissão (CP 75/2020) (cadeira já vaga, mas o ex-diretor havia votado; faltava só o voto de quem estava em missão) | 2 x 2 | [17/09/2024](https://www.youtube.com/watch?v=8kVPPBxd7Rk&t=2124s): decidido por maioria | 7 | só vídeo |
| ANEEL | [16/04/2024](https://www.youtube.com/watch?v=Od2lXz8l758&t=7627s) | Belo Monte Transmissora | Cancelamento de liberações e redução de receita | 2 x 2 | [28/05/2024](https://www.youtube.com/watch?v=SON4hNr9oVc&t=3329s): provido em parte, 3 x 2 | 42 | só vídeo |
| ANEEL | [12/03/2024](https://www.youtube.com/watch?v=ZfFga5mHzWw&t=8064s) | Enel Rio | Reajuste tarifário 2024 | 2 x 2 | [19/03/2024](https://www.youtube.com/watch?v=C_yXsuqfFN8&t=5979s): homologado, 3 x 2 | 7 | só vídeo |
| ANEEL | [12/12/2023](https://www.youtube.com/watch?v=rpYRLb5eUDE&t=36492s) | Coremas I a III | Compartilhamento de instalações | 2 x 2 | [30/01/2024](https://www.youtube.com/watch?v=er9N7y5E_R4&t=6903s): decidido por maioria | 49 | só vídeo |
| ANVISA | [19/07/2023](https://www.youtube.com/watch?v=Lqx555i8MDw&t=24513s) | Norma interna | Revisão da Portaria 488/2021 (o presidente abriu mão do desempate) | 2 x 2 | [02/08/2023](https://www.youtube.com/watch?v=F84CJUgxIrc&t=16524s): aprovado por unanimidade | 14 | só vídeo |
| ANEEL | [11/07/2023](https://www.youtube.com/watch?v=bW9p0mAUux0&t=11535s) | UTEs Camaçari Muricy 2 e Pecém 2 | Características técnicas | 2 x 2 | [17/10/2023](https://www.youtube.com/watch?v=FwdI7J21BHQ&t=9203s): aprovado, 3 x 2 | 98 | só vídeo |

### Empates resolvidos na hora pelo voto de qualidade (ANM): 6 processos

Quatro votantes porque o diretor Caio Seabra foi afastado por decisão judicial; a agência disse em 15/10/2025 que isso não é vacância. Nenhum processo parou. Conferido nas atas oficiais da 79ª, 80ª, 86ª e 89ª reuniões.

| Agência | Travou em | Interessado | Assunto | Placar | Decidido em | Dias | Prova |
|---|---|---|---|---|---|---:|---|
| ANM | [30/09/2026](https://www.youtube.com/watch?v=hZP6lChllO8&t=7095s) | Martins (extração de areia) | Registro de licença | 2 x 2 | [30/09/2026](https://www.youtube.com/watch?v=hZP6lChllO8&t=7095s): resolvido na sessão pelo voto de qualidade do Diretor-Geral | 0 | vídeo + ata |
| ANM | [30/09/2026](https://www.youtube.com/watch?v=hZP6lChllO8&t=20918s) | Centro-Oeste Golden Mine | Guia de utilização (ouro) | 2 x 2 | [30/09/2026](https://www.youtube.com/watch?v=hZP6lChllO8&t=20918s): resolvido na sessão pelo voto de qualidade do Diretor-Geral | 0 | vídeo + ata |
| ANM | [30/06/2026](https://www.youtube.com/watch?v=1-hle_rf12Y&t=15566s) | Empresa cimenteira | Cobrança de CFEM | 2 x 2 | [30/06/2026](https://www.youtube.com/watch?v=1-hle_rf12Y&t=15566s): resolvido na sessão pelo voto de qualidade do Diretor-Geral | 0 | vídeo + ata |
| ANM | [17/12/2025](https://www.youtube.com/watch?v=47nlOlfELSQ&t=7382s) | Guidon Brasil (2 processos) | Prorrogação de alvará e auto de infração | 2 x 2 | [17/12/2025](https://www.youtube.com/watch?v=47nlOlfELSQ&t=7382s): resolvido na sessão pelo voto de qualidade do Diretor-Geral | 0 | vídeo + ata |
| ANM | [26/11/2025](https://www.youtube.com/watch?v=uTZCHK8PV6E&t=5244s) | Titular do processo 896684/2001 | Relatório final de pesquisa | 2 x 2 | [26/11/2025](https://www.youtube.com/watch?v=uTZCHK8PV6E&t=5244s): resolvido na sessão pelo voto de qualidade do Diretor-Geral | 0 | vídeo + ata |

### Citam empate, mas não travaram por falta de diretor: 5 processos

Colegiado completo: na ANATEL o presidente deu o último voto; na ANP havia três posições diferentes.

Até a decisão: mediana de 0 dias, de 0 a 28 (5 de 5 com decisão rastreada).

| Agência | Travou em | Interessado | Assunto | Placar | Decidido em | Dias | Prova |
|---|---|---|---|---|---|---:|---|
| ANP | [13/03/2026](https://www.youtube.com/watch?v=Ls8VtnIGOSM&t=20147s) | Ação regulatória 3.3 (armazenagem) | Resolução ANP 852/2021 | 2 x 1 x 1 | [10/04/2026](https://www.youtube.com/watch?v=uzA1iXXIlZM&t=10569s): aprovado por maioria, 3 x 2 | 28 | vídeo + ata |
| ANATEL | [12/03/2026](https://www.youtube.com/watch?v=Fh_-jKvscgY&t=4822s) | TIM | Presidente deu o último voto | 3 x 1 x 1 | [12/03/2026](https://www.youtube.com/watch?v=Fh_-jKvscgY&t=4822s): decidido na sessão, com cinco votos | 0 | só vídeo |
| ANATEL | [08/02/2024](https://www.youtube.com/watch?v=HcR8J_TiZWY&t=9819s) | Surf Telecom | Presidente deu o último voto | 3 x 2 | [08/02/2024](https://www.youtube.com/watch?v=HcR8J_TiZWY&t=9819s): decidido na sessão, com cinco votos | 0 | só vídeo |
| ANATEL | [26/10/2023](https://www.youtube.com/watch?v=kXj4iOXHYLQ&t=9928s) | Winity e Telefônica | Presidente deu o último voto | 3 x 2 | [26/10/2023](https://www.youtube.com/watch?v=kXj4iOXHYLQ&t=9928s): decidido na sessão, com cinco votos | 0 | só vídeo |
| ANATEL | [03/08/2023](https://www.youtube.com/watch?v=8vbEOP2Ms8g&t=8027s) | Telefônica, TIM e Claro (3 itens) | Presidente deu o último voto | 3 x 2 | [03/08/2023](https://www.youtube.com/watch?v=8vbEOP2Ms8g&t=8027s): decidido na sessão, com cinco votos | 0 | só vídeo |

Sem nenhum caso encontrado desde 2023 nas sessões analisadas: ANTT, ANTAQ, ANAC e ANA (busca da palavra «empate» em todas as transcrições) e ANPD (atas dos circuitos deliberativos de 2021 a 2026).

## 3. Itens que não foram decididos na sessão: 4 presentes × 5 presentes

Critério estrito: retirado de pauta, vista pedida ou concedida, adiado, sobrestado e votação suspensa. «Voto-vista» já consumado e suspensão de sanção ou efeito suspensivo **não** contam (o critério anterior contava e inflava, sobretudo na ANAC).

| Agência | itens com 5 presentes | % não decididos | itens com 4 presentes | % não decididos |
|---|---:|---:|---:|---:|
| ANTT | 632 | 6% | 211 | 2% |
| ANA | 206 | 5% | 231 | 6% |
| ANAC | 32 | 6% | 221 | 11% |
| ANATEL | 316 | 28% | 59 | 29% |
| ANEEL | 522 | 22% | 688 | 17% |
| ANM | 1283 | 16% | 685 | 7% |
| ANP | 487 | 16% | 285 | 11% |
| ANS | 459 | 3% | 139 | 1% |
| ANTAQ | 1079 | 10% | 230 | 11% |
| ANVISA | 500 | 8% | 230 | 5% |

Leitura: n pequeno (< 30 itens) não permite comparar; vista e retirada têm várias causas, não só a composição do colegiado.

