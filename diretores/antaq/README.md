# ANTAQ — diretores (uma pasta por pessoa)

Base de 2015-01-28 a 2026-11-13 (16411 votos). 16 pessoas: quem tem votos na base (`votos.diretor`) e diretores com perfil canônico. Ordem: em exercício, depois ex-dirigentes, depois sem mandato registrado; em cada bloco, Diretor-Geral primeiro (só pelo cargo, não pelo histórico entre parênteses), titulares por início de mandato e substitutos por último (skill ordem-diretoria). Início do mandato = primeira data disponível entre `inicio`, `posse`, `nomeacao_dou` e `nomeacao` de `mandatos.json` (a `nomeacao_dou` não vale quando `mandatos.json` diz Diretor-Geral e o perfil só Diretor, marcado †: ela é a nomeação do cargo anterior); sem data própria, vale o menor `inicio` dos períodos do mesmo cargo e, por fim, a data do primeiro voto na base; sem nenhuma, vai ao fim do grupo. **Empate de início: quem saiu antes (fim legal; senão fim) vem antes e só depois o nome.** Situação calculada em 2026-12-04 a partir de `mandatos.json`.

| Nome (base) | Nome completo | Cargo | Situação | Votos | Pasta |
|---|---|---|---|---|---|
| Frederico Dias | Frederico Carvalho Dias | Diretor-Geral (mandato até 18/02/2030) | em exercício (fim (a confirmar) 2030-02-18); ato conferido no DOU em 2026-11-29; confirmação de posse/fim pendente | 353 | [frederico-dias/](frederico-dias/ficha.md) |
| Alber Vasconcelos | Alber Furtado de Vasconcelos Neto | Diretor (mandato até 13/12/2026) | em exercício (fim legal 2026-12-13) | 1251 | [alber-vasconcelos/](alber-vasconcelos/ficha.md) |
| Lima Filho | Wilson Pereira de Lima Filho | Diretor (mandato até 18/02/2027) | em exercício (fim legal 2027-02-18) | 1160 | [lima-filho/](lima-filho/ficha.md) |
| Caio Farias | Caio César Farias Leôncio | Diretor (mandato até 13/12/2027); DG interino 2025 | em exercício (fim legal 2027-12-13) | 1192 | [caio-farias/](caio-farias/ficha.md) |
| Alexandre Florambel | Alexandre Palmieri Florambel | Diretor substituto (desde ago/2026); superintendente SFC | em exercício (substituto; fim (a confirmar) 2027-02-18)\* | 74 | [alexandre-florambel/](alexandre-florambel/ficha.md) |
| Eduardo Nery | Eduardo Nery Machado Filho | Diretor-Geral (2020–2025) | ex-dirigente (fim legal 2025-02-18)\* | 1525 | [eduardo-nery/](eduardo-nery/ficha.md) |
| Fernando Fonseca | Fernando José de Pádua Costa Fonseca | Diretor (2014–2017) | ex-dirigente (fim legal 2017-02-18; último voto na base: 2018-10-10 (depois do fim registrado; conferir))\* | 766 | [fernando-fonseca/](fernando-fonseca/ficha.md) |
| Mário Povia | Mário Povia | Diretor-Geral (até fev/2020) † Cargo (mandatos.json): Diretor (Diretor-Geral a partir de… | ex-dirigente (fim legal 2020-02-18; último voto na base: 2020-03-06 (depois do fim registrado; conferir))\* | 2467 | [mario-povia/](mario-povia/ficha.md) |
| Francisval Mendes | Francisval Dias Mendes | Diretor (2017–2021); DG substituto 2020 | ex-dirigente (fim legal 2021-02-18; último voto na base: 2021-03-10 (depois do fim registrado; conferir))\* | 2094 | [francisval-mendes/](francisval-mendes/ficha.md) |
| Adalberto Tokarski | Adalberto Tokarski | Diretor (2014–2022); DG 2016–2018 | ex-dirigente (fim legal 2022-02-18; último voto na base: 2022-03-23 (depois do fim registrado; conferir))\* | 3272 | [adalberto-tokarski/](adalberto-tokarski/ficha.md) |
| Flávia Takafashi | Flávia Morais Lopes Takafashi | Diretora (2021–2026) | ex-dirigente (fim (a confirmar) 2026-02-18; último voto na base: 2026-03-24 (depois do fim registrado; conferir))\* | 1478 | [flavia-takafashi/](flavia-takafashi/ficha.md) |
| Gabriela Costa | Gabriela Coelho da Costa (nome completo provável) | Diretora interina (2020–2021); superintendente SFC | ex-dirigente (fim registrado 2021-07; último voto na base: 2021-11-11 (depois do fim registrado; conferir))\* | 380 | [gabriela-costa/](gabriela-costa/ficha.md) |
| Joelson Miranda | Joelson Miranda | Diretor interino (2020); superintendente SAF | ex-dirigente (fim 2026-02-18)\* | 66 | [joelson-miranda/](joelson-miranda/ficha.md) |
| José Renato Fialho | José Renato Ribas Fialho | Diretor substituto (2022); superintendente de Regulação | ex-dirigente (fim registrado 2022-09; último voto na base: 2023-04-04 (depois do fim registrado; conferir))\* | 111 | [jose-renato-fialho/](jose-renato-fialho/ficha.md) |
| Cristina Castro | Cristina Castro Lucas de Souza | Diretora substituta (fev–ago/2026); superintendente de ESG e Inovação | ex-dirigente (fim 2026-08)\* | 133 | [cristina-castro/](cristina-castro/ficha.md) |
| Alexandre Lopes | — | Diretor substituto (2022); superintendente SAF | sem mandato registrado (lacuna de dados, não ausência de mandato) | 89 | [alexandre-lopes/](alexandre-lopes/ficha.md) |

\* sem ato conferido no DOU (`mandatos.json` não traz `dou_conferido` nem `ato_dou_url` para o mandato). Com ato conferido e posse/fim ainda por confirmar, a situação diz «ato conferido no DOU em <data>; confirmação de posse/fim pendente».

† A ordem do grupo (Diretor-Geral, titulares, substitutos) vem do cargo de `mandatos.json`, que difere do cargo do perfil mostrado na coluna Cargo.

Votos de uma pessoa antes do início do mandato registrado (por exemplo, Sandoval Feitosa como Diretor antes de assumir a Direção-Geral da ANEEL) não são erro: a ficha mostra os períodos de `mandatos.json` e o primeiro voto na base.

Cada pasta: `ficha.md`, `foto.*` (retrato oficial já guardado no perfil; quando a fonte não está registrada a ficha avisa), `perfil.md`, `votos.csv`, `falas.md`, `mandato.md`. Perfil por tema (`perfil_<tema>.md`): [agencias/antaq/diretores/](../../agencias/antaq/diretores/); a cópia em `agencias/` pode estar defasada até o próximo `organizar.py`. Volta ao [índice geral](../README.md).
