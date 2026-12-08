# Evolução: 4 produtos novos do Grupo Nery

Pesquisa feita em 08/12/2026. Regra deste documento: toda afirmação factual vem com URL. Quando a fonte é secundária (blog, notícia, escritório) ou não foi possível abrir o texto da norma, isso está escrito. Preços sem fonte pública são **estimativas internas**, marcadas assim.

**Base que já temos** (ver `docs/CONTINUAR.md`, `COBERTURA.md`, `docs/MAPA.md`): votos por diretor e relator por item (`data/analise/*.analise.json`, `data/regulacao.db`), falas literais com link no minuto (`consulta.py trecho/falas`), mandatos e vacâncias (`data/mandatos*.json`), pautas e calendário (`pautas.py`), precedentes (`similares.py`), previsão com backtest (`previsao.py`), retiradas de pauta (`retiradas.py`), base legal (`consulta.py lei`). A maior profundidade está na ANTT; ANTAQ, ANM, ANEEL e ANP estão em níveis diferentes (ver `documentos/agencias/quadro_agencias.md`).

---

## Tabela-resumo

| Produto | Ticket (estimativa interna) | Esforço para lançar | Prontidão com o que já temos | Risco principal |
|---|---|---|---|---|
| 1. Red team regulatório | R$ 15–40 mil por pedido | Médio (2–4 semanas) | **Alta** na ANTT; média nas demais | Parecer jurídico = atividade privativa (OAB) |
| 2. Kit de 72 horas (incidente) | R$ 5–15 mil por incidente, ou adicional mensal | Baixo–médio (3–5 semanas para 6 agências) | Média: temos votos e base legal; falta base de prazos e dosimetria por agência | Erro de prazo = dano ao cliente |
| 3. Estudos sob encomenda | R$ 20–80 mil por estudo | Baixo por estudo (1–3 semanas) | **Alta** | Uso público do estudo sem revisão |
| 4. Padrão de relatoria e distribuição | Entra nos pacotes; avulso R$ 5–10 mil | Baixo (1–2 semanas por agência) | Alta na ANTT (relator já extraído); ANAC/ANTAQ/ANEEL publicam sorteios | Sugerir «escolher relator» |

**Ordem recomendada:** 4 → 3 → 1 → 2 (justificativa no fim).

---

## 1. «Red team regulatório» / «debate regulatório»

### O que é
Antes de o cliente protocolar um pedido (reequilíbrio, revisão tarifária, prorrogação, anuência, recurso), simulamos como ele será lido por quem decide e opina: relator, área técnica (superintendência), Procuradoria Federal junto à agência e o colegiado. É o equivalente regulatório de um teste de invasão: procurar as falhas antes do adversário (aqui, o próprio processo decisório).

### Referências
- **Legal red teaming**: a DLA Piper descreve um método que usa lei e regulação como moldura para testes adversariais (aplicado a IA; serve de analogia de método): https://www.dlapiper.com/insights/publications/2025/06/legal-red-teaming-one-year-in-reports-from-the-field
- Definição de red teaming como «esforço estruturado de teste para encontrar falhas e vulnerabilidades» (ordem executiva dos EUA, citada pela IAPP): https://iapp.org/news/a/emerging-trends-in-regulating-generative-ai-how-red-teaming-is-shaping-the-landscape
- Crítica: red teaming não substitui requisito regulatório nem deve virar resposta genérica (arXiv): https://arxiv.org/pdf/2401.15897v2.pdf
- Moot courts (tribunais simulados) e «análise de pré-mortem» são práticas conhecidas de preparação de sustentação; **não encontrei** nesta pesquisa fonte pública de serviço equivalente vendido para agências reguladoras no Brasil. Tratar como hipótese de diferencial, não fato.

### Formato do debate (proposta)
1. **Entrada**: minuta do pedido + documentos públicos do processo (SEI público, quando houver) + perguntas do cliente.
2. **Papéis simulados** (cada um com instrução própria e só com dado público):
   - *Relator provável* (ou cada diretor, se o relator não estiver sorteado): usa os votos, justificativas e falas literais dele em temas parecidos (`mapa_tema.py`, `similares.py`, `consulta.py falas`). Pergunta-guia: «o que ele já disse que contradiz este pedido?».
   - *Área técnica*: lê com base em notas técnicas e decisões anteriores da superintendência que aparecem nas reuniões; procura lacuna de dado, metodologia e precedente.
   - *Procuradoria*: lê pela legalidade, competência, motivação (Lei 9.784/1999, art. 50: https://www.planalto.gov.br/ccivil_03/leis/l9784.htm) e LINDB.
   - *Diretor divergente*: o voto vencido mais provável, com base em quem diverge no tema.
   - *Terceiro interessado* (usuário, concorrente) se houver consulta pública.
3. **Rodadas**: ataque (cada papel lista pontos fracos) → resposta (o que o cliente já tem para rebater) → réplica.
4. **Saída**: relatório de 6–10 páginas — matriz de pontos fracos (gravidade × probabilidade), cada ponto com o precedente ou fala que o fundamenta (reunião, item, voto, trecho literal, link no minuto), resposta sugerida (argumento + documento a juntar), placar estimado com rótulo «inferência» e n por diretor, e bloco de cobertura.

### Como faríamos com o que temos
`similares.py` + `mapa_tema.py` + `previsao.py` + `consulta.py trecho/lei` já entregam 70–80% do insumo. Falta: um roteiro de prompts por papel, um modelo de relatório e uma conferência (agente `auditor-respostas`).

### Dados necessários
- Abertos: reuniões gravadas (temos), pautas e atas, votos escritos e relatórios publicados, pareceres da Procuradoria publicados pela AGU (há exemplos públicos para ANTT, ANEEL e ANATEL: https://www.gov.br/agu/pt-br/composicao/procuradoria-geral-federal-1/subprocuradoria-federal-de-consultoria-juridica/PARECERn.000022023PFANTTPGFAGU.NUP.50500.268997202254Seq.3.pdf), notas técnicas no SEI público.
- Não abertos: minuta do cliente e documentos do processo dele (entram só pelo cliente, ficam em `clientes/`, fora do git).
- Coleta nas 13 (12 + ARTESP): reuniões no YouTube (Mac), pautas/atas no gov.br de cada agência, pareceres da AGU (busca por «PFE<agência>»), SEI público. ANPD e ANCINE: verificar se transmitem reuniões; não confirmei.

### Quem compra
Concessionárias (rodovia, ferrovia, porto, energia), escritórios de advocacia regulatória (como insumo da peça), consultorias econômicas.

### Preço de referência
Não achei preço público de serviço equivalente. **Estimativa interna**: R$ 15–40 mil por pedido, conforme agência e complexidade.

### Concorrentes
Escritórios de advocacia regulatória e consultorias econômicas fazem isso de forma artesanal, dentro do honorário. Serviços de monitoramento (eixos PRO: https://eixos.com.br/eixos-pro/ ; Agência iNFRA: https://agenciainfra.com/blog/assine-nossos-servicos/ ; JOTA PRO) vendem informação e análise, não simulação por diretor — **não confirmado** que não ofereçam algo parecido.

### Riscos jurídicos e éticos
- **Advocacia**: consultoria e assessoria jurídicas são privativas de advogado (Lei 8.906/1994, art. 1º, II: https://www.planalto.gov.br/ccivil_03/leis/l8906.htm). Saída: o produto é **análise de dados e de risco decisório**, entregue ao jurídico do cliente ou em parceria com escritório; nunca parecer nem peça.
- Nada de informação privilegiada: só dado público; nada de contato com servidores para «testar» a tese.
- Toda previsão é inferência com n e backtest; o relatório diz que não garante resultado.

### Custo e prazo
2–4 semanas para o primeiro modelo (prompts, modelo de relatório, um piloto na ANTT). Custo marginal por pedido: 2–4 dias de analista + revisão.

---

## 2. Resposta a incidentes: kit das primeiras 72 horas

### O que é
Quando chega auto de infração, sanção ou medida cautelar: em 72 horas o cliente recebe (a) o prazo de defesa/recurso calculado com a norma, (b) quem acionar (jurídico, regulatório, diretoria, seguradora, RI se for companhia aberta), (c) precedentes de dosimetria e de como a diretoria decidiu recursos parecidos, com link no minuto, (d) checklist de documentos a reunir.

### Prazos de defesa e recurso (o que confirmamos)

| Agência | Defesa | Recurso | Base e fonte | Situação |
|---|---|---|---|---|
| ANTT | 30 dias da intimação (improrrogável) | 30 dias após a notificação de penalidade (fonte secundária) | Res. ANTT 5.083/2016, alterada pela Res. 6.051/2024: https://www.lex.com.br/resolucao-antt-no-6-051-de-17-de-outubro-de-2024/ ; recurso: https://ambitojuridico.com.br/recurso-de-multa-antt/ | Defesa confirmada em texto da resolução; recurso **não confirmado** na norma |
| ANTAQ | — | — | Res. ANTAQ 3.259/2014 trata de metodologia de penalidades (https://www.gov.br/antaq/pt-br/acesso-a-informacao/acoes-e-programas/governanca-regulatoria/agenda-regulatoria-ar/AR25283reviso.pdf); normas em https://www.gov.br/antaq/pt-br/assuntos/fiscalizacao/normativos | **Não confirmei** o prazo; abrir a norma de fiscalização vigente |
| ANEEL | — | 10 dias (indício) | REN 846/2019: https://www.normasbrasil.com.br/norma/resolucao-normativa-846-2019_378638.html ; o único documento com «10 dias» é um auto da AGR-GO citando o art. 29: https://goias.gov.br/agr/wp-content/uploads/sites/43/2025/06/AI-no-0001-de-2024-AGR-SFT.pdf | **Não confirmado** no texto da REN |
| ANP | 15 dias do recebimento da citação | Não confirmado | Decreto 2.953/1999, art. 8º: https://www.planalto.gov.br/ccivil_03/decreto/d2953.htm (art. 11 alterado pelo Decreto 12.437/2025, conteúdo não conferido: https://www2.camara.leg.br/legin/fed/decret/1999/decreto-2953-28-janeiro-1999-369311-normaatualizada-pe.pdf) | Defesa confirmada |
| ANATEL | Não confirmado | 10 dias (texto antigo) | Regimento Interno, Res. 612/2013 (PADO), com prazos reduzíveis no art. 82, §1º: https://jus.com.br/artigos/29096/o-procedimento-de-apuracao-de-descumprimento-de-obrigacoes-no-ambito-da-anatel ; https://jus.com.br/artigos/24014/apontamentos-sobre-o-novo-regulamento-de-aplicacao-de-sancoes-administrativas-da-anatel/2 | **Não confirmado** no texto vigente |
| ANVISA | 15 dias da notificação | 20 dias da intimação/ciência | Lei 6.437/1977, arts. 22 e 30: https://www.planalto.gov.br/ccivil_03/Leis/L6437compilado.htm ; RDC 266/2019, art. 9º, aplicada em voto da Diretoria: https://www.gov.br/anvisa/pt-br/composicao/diretoria-colegiada/reunioes-da-diretoria/votos-dos-circuitos-deliberativos-1/2024/cd-256-2024-voto.pdf ; desconto de 20% se pagar em 20 dias (art. 12, mesma lei) | Confirmado |
| Regra geral | — | 10 dias, se a norma específica não disser outro | Lei 9.784/1999, art. 59: https://www.planalto.gov.br/ccivil_03/leis/l9784.htm | Supletiva |

ANAC, ANA, ANS, ANM, ANPD, ANCINE e ARTESP: **não pesquisados** nesta rodada.

### Como faríamos com o que temos
Base legal (`consulta.py lei`) + recursos de multa julgados pela diretoria nas reuniões analisadas (filtro por tema «penalidade/recurso») + `similares.py` para dosimetria + `fato-urgente` como formato de entrega. Falta: tabela de prazos conferida por agência (com contagem em dias úteis/corridos), metodologias de dosimetria (ANTAQ 3.259, ANEEL 846, ANATEL), roteiro e lista de contatos do cliente.

### Dados
- Abertos: normas, votos e decisões de recurso, editais de autos no DOU (a ANTT publica autos em lote por edital, com 30 dias para defesa contados da publicação, segundo resultado de busca não aberto; conferir antes de usar).
- Não abertos: o auto do cliente e a data exata da ciência (o termo inicial varia entre notificação, intimação e ciência; ver fontes da ANVISA acima).

### Quem compra
Operadoras de ônibus e transportadoras (volume alto de autos ANTT), distribuidoras, postos/distribuidoras de combustível (ANP), indústria regulada pela ANVISA, operadoras de telecom. Bom como **adicional do contrato mensal** (retentor).

### Preço de referência
Sem fonte pública. **Estimativa interna**: R$ 5–15 mil por incidente, ou R$ 2–5 mil/mês como prontidão.

### Concorrentes
Escritórios de defesa de multas (há muitos para ANTT: https://doutormultas.com.br/como-recorrer-multa-antt/) e escritórios regulatórios. Nosso diferencial é a jurisprudência da diretoria com link no minuto, não a peça.

### Riscos
- Maior risco: **errar prazo**. Todo kit diz «confira a data no documento recebido e valide com o advogado»; nunca calculamos prazo sem a norma aberta.
- Não redigir defesa (atividade privativa de advogado, Lei 8.906/1994).
- Dados do auto do cliente: LGPD e `clientes/` fora do git.

### Custo e prazo
3–5 semanas para fechar a tabela das 6 agências acima com a norma aberta e conferida (agente `pesquisador-mandatos` adaptado + revisão humana); +1 semana por agência adicional.

---

## 3. Estudos sob encomenda com dados abertos

### O que é
Estudo analítico sob pedido, com dados públicos das reuniões e de bases abertas, ex.:
- «Como a diretoria da ANTT decidiu reequilíbrios de rodovias 2019–2026»: taxa de deferimento, tempo, vistas, votos por diretor.
- «Retiradas de pauta e tempo de decisão por agência» (previsibilidade; `retiradas.py`).
- «Efeito da troca de diretoria»: antes × depois de um mandato em um tema.
- «Mapa de consultas públicas e o que mudou entre minuta e norma».
- Comparativo entre agências num tema (penalidades, prorrogação antecipada).

Referência de formato público: o boletim «Regulação em Números» da FGV Direito Rio: https://regulacaoemnumeros-direitorio.fgv.br/sites/regulacaoemnumeros-direitorio.fgv.br/files/relatorios/2025_9_15_-_boletim_regulatorio_-_65a_edicao.pdf

### Formatos
PDF de 10–25 páginas + planilha + apresentação de 30 min; versão pública resumida (marketing, com post-setor) quando o cliente autorizar.

### Como faríamos
Tudo já está no `regulacao.db`; os geradores de PDF (`relatorio_v2.py`, `boletim`) servem de base. Esforço é análise e redação.

### Dados
- Abertos: reuniões (temos), DOU, dados.gov.br, painéis das agências.
- Não abertos: nenhum obrigatório; o cliente pode dar o recorte de interesse.

### Quem compra
Associações setoriais, escritórios (artigos e eventos), investidores e bancos (due diligence regulatória), imprensa especializada, universidades.

### Preço
Sem fonte pública de preço. **Estimativa interna**: R$ 20–80 mil por estudo.

### Concorrentes
FGV (acadêmico, gratuito), consultorias econômicas, eixos PRO e Agência iNFRA (jornalismo e análise).

### Riscos
Estudo usado publicamente fora do contexto; exigir revisão do texto final antes da divulgação e manter aviso de cobertura e de estimativa.

### Custo e prazo
1–3 semanas por estudo; sem investimento prévio.

---

## 4. Padrão de relatoria e distribuição de processos

### O que é
Mostrar como os processos são distribuídos entre diretores (sorteio, prevenção, redistribuição na saída de diretor) e o que isso significa: quem tende a relatar o tema do cliente, quanto tempo cada relator leva, o que acontece com a relatoria quando um mandato acaba.

### Onde está publicado
- **ANEEL**: página «Distribuição de processos»: https://www.gov.br/aneel/pt-br/reunioes-publicas/distribuicao-de-processos (conteúdo não aberto nesta pesquisa). Notícias de sorteio: relator para processos da reforma tributária (https://www.reformatributaria.com/reforma-tributaria-setor-energia/aneel-sorteia-relator-para-tratar-de-processos-sobre-efeitos-da-reforma-tributaria/) e 42 processos redistribuídos por sorteio no fim de mandato (https://eixos.com.br/energia-eletrica/mandato-de-ricardo-tili-se-encerra-na-aneel/).
- **ANTAQ**: relatórios do sistema de sorteio de relatoria em PDF: https://www.gov.br/antaq/pt-br/acesso-a-informacao/institucional/reunioes-deliberativas/RelSorteio0712_1112.pdf
- **ANAC**: IN 33/2010 prevê relatoria por diretor sorteado, em rodadas: https://www.anac.gov.br/assuntos/legislacao/legislacao-1/instrucoes-normativas/instrucoes-normativas-2010/instrucao-normativa-no-033-de-12-01-2010/@@display-file/arquivo_norma/IN2010-0033.pdf
- **ANTT**: Regimento Interno (Res. 5.888/2020): https://www.gov.br/antt/pt-br/assuntos/cargas/arquivos/arquivos-conheca-a-suroc/regimento-interno-antt.pdf ; a regra de sorteio **não foi conferida** no texto. Temos o relator por item extraído das reuniões.
- ANP, ANATEL, ANVISA, ANS, ANA, ANM, ANPD, ANCINE, ARTESP: **não pesquisados**.

### O que dá para inferir (e o que não)
- Dá: carga por relator, temas por relator, tempo de relatoria (distribuição → pauta), efeito de fim de mandato (redistribuição), taxa de vista/retirada por relator.
- Não dá: «escolher» relator (sorteio); prever o sorteio; qualquer leitura de motivo pessoal.

### Como faríamos
Raspar os PDFs/páginas de sorteio (ANTAQ, ANEEL), cruzar com o relator já extraído (ANTT) e com `mandatos.json`; nova tabela `distribuicao` no banco; seção no Radar e no relatório de diretoria.

### Quem compra
Já é parte natural do Radar e do pacote mensal; avulso para escritórios.

### Preço
Embutido; **estimativa** avulsa R$ 5–10 mil.

### Riscos
Baixo. Linguagem: «padrão observado», nunca insinuar direcionamento.

### Custo e prazo
1–2 semanas por agência com publicação estruturada.

---

## Recomendação de ordem
1. **Padrão de relatoria (4)**: barato, reforça o Radar já vendido, usa dado oficial.
2. **Estudos sob encomenda (3)**: sem investimento, gera caixa e marketing.
3. **Red team regulatório (1)**: maior ticket e diferencial; lançar na ANTT com um escritório parceiro (resolve a questão da OAB).
4. **Kit 72 horas (2)**: alto valor, mas exige tabela de prazos conferida norma a norma; só lançar depois de fechar ANTAQ, ANEEL e ANATEL acima.

## O que não confirmei
Prazos de defesa da ANTAQ, ANEEL e ANATEL e de recurso da ANTT e da ANP no texto vigente; conteúdo da página de distribuição da ANEEL e regra de sorteio da ANTT; preços de JOTA PRO, eixos PRO e Agência iNFRA; existência de concorrente direto de red team regulatório; agências não pesquisadas citadas em cada seção.
