# Evolução: Índice de Risco Regulatório Setorial (IRR)

Rascunho de produto e metodologia, dezembro de 2026. Pesquisa feita na web nesta data. **Nada aqui é código nem foi commitado.**
Convenção: toda afirmação factual tem URL. Onde está escrito **[não confirmado]**, a busca não trouxe a prova e é preciso conferir antes de usar em material de venda.

**O produto em uma frase:** um índice **0–100 por indicador** (100 = mais risco para quem investe), semestral, com componentes e pesos à vista, metodologia aberta e backtest. Começa em transporte (ANTT + ANTAQ) e depois vai para energia (ANEEL, ANP). É vendido por assinatura a investidores, bancos de project finance, seguradoras (garantia/seguro-garantia) e associações setoriais.
**O que não é:** nota, ranking ou «avaliação» de agência. A pergunta é *«quanto a regulação deste setor pode mudar o fluxo de caixa ou o prazo do meu ativo no próximo semestre?»*, não *«a agência é boa?»*.

---

## 1. Referências institucionais (o que aproveitar)

| Referência | O que mede | URL | O que aproveitar |
|---|---|---|---|
| OCDE: Indicators on the Governance of Sector Regulators (GSR), irmãos do PMR | Governança de reguladores econômicos (energia, telecom, ferrovia, aéreo, água) em 3 pilares: **independência, accountability, escopo de ação**. A rodada de 2018 cobriu 130 reguladores em 38 países, a de 2023 cobriu 149 reguladores em 42 países | https://www.oecd.org/en/publications/the-2023-indicators-on-the-governance-of-sector-regulators_dc22e402-en.html · https://www.oecd.org/economics/the-2018-indicators-on-the-governance-of-sector-regulators-part-of-the-product-market-regulation-pmr-survey_a0a28908-en · https://www.oecd.org/en/publications/oecd-regulatory-policy-outlook-2021_38b0fdb1-en/full-report/the-governance-of-sector-regulators_88e78a18.html | Estrutura em pilares, pontuação por questão com pesos publicados e escala normalizada. **Diferença:** a OCDE mede desenho *de jure* (o que a lei diz); nós medimos comportamento *de facto* (o que a diretoria faz). Usar o GSR como «linha de base estrutural» citada, sem pontuar. Se o Brasil consta da rodada de 2023: **[não confirmado]** |
| OCDE: iREG (Indicators of Regulatory Policy and Governance) | Práticas de política regulatória do país: engajamento de partes interessadas, AIR e avaliação ex post (Recomendação de 2012) | https://t4.oecd.org/regreform/indicators-regulatory-policy-and-governance.htm · https://search.oecd.org/gov/regulatory-policy/governance-indicators.htm | Modelo para a dimensão **pipeline normativo** (consulta, AIR, ex post): metodologia aberta e composição por critérios simples (existe? é sistemático? é transparente?) |
| OCDE: Product Market Regulation (PMR) | Restrições regulatórias à concorrência por país/setor | https://www.oecd.org/economics/regulatory-management-practices-in-oecd-countries_5jm0qwm7825h-en (relacionado) | Mostra a granularidade setorial e a publicação dos pesos. Não entra no índice |
| OCDE/JRC: Handbook on Constructing Composite Indicators (2008) | Manual de construção: arcabouço teórico, normalização, ponderação, agregação, incerteza e sensibilidade | https://www.oecd.org/en/publications/handbook-on-constructing-composite-indicators-methodology-and-user-guide_9789264043466-en.html · PDF: https://knowledge4policy.ec.europa.eu/sites/default/files/jrc47008_handbook_final.pdf | **Checklist metodológico obrigatório** (seção 5). Usar a sequência de 10 passos e a análise de sensibilidade dos pesos |
| Banco Mundial: WGI, *Regulatory Quality* | Percepção da capacidade do governo de formular e aplicar regulação pró-setor privado. Publicado como estimativa (−2,5 a +2,5) e como score 0–100 | https://data.worldbank.org/indicator/GOV_WGI_RQ_SC · metodologia 2026: https://www.worldbank.org/content/dam/sites/govindicators/doc/The%20Worldwide%20Governance%20Indicators%202026%20Methodology.pdf | Mostrar **intervalo de incerteza** junto com o número, como faz o WGI. Usar como contexto país (não setorial) na capa do relatório |
| Banco Mundial: Global Indicators of Regulatory Governance (GIRG) | Transparência e participação na produção normativa (consulta, AIR, acesso às normas). Escala 0–5, 186 países, **não faz ranking** | https://rulemaking.worldbank.org/en/methodology · https://rulemaking.worldbank.org/en/about-us | Precedente útil de discurso: «medimos práticas, não ranqueamos». As perguntas do GIRG servem de base para o indicador de consulta/AIR |
| Banco Mundial: Correa et al. (2007), governança regulatória e percepção de risco em infraestrutura | Liga governança regulatória à percepção de risco e à disponibilidade de capital privado em infraestrutura | https://documents1.worldbank.org/curated/en/519461468020397397/pdf/363060Regulato101OFFICIAL0USE0ONLY1.pdf · https://openknowledge.worldbank.org/entities/publication/b87dc5e9-58c8-57f2-8b70-8e9cdfa472a1 | Justificativa teórica: risco regulatório → custo de capital. Citar na metodologia |
| TCU: iGG / iESGo (governança pública) | Índice integrado de governança de órgãos federais (2014, 2017, 2021). Em 2024 virou iESGo (Acórdão 1.913/2024-Plenário) | https://portal.tcu.gov.br/data/files/B6/50/E5/3C/CD3E29102B9F7619F18818A8/Levantamento%20iESGo%202024.pdf · https://portal.tcu.gov.br/data/files/4B/62/5D/1B/8EBEB710C74E7EB7E18818A8/011.574-2021-6-BD%20-%20IGG2021.pdf | Contexto institucional por agência (nota pública do TCU). **Não entra na fórmula**: é autoavaliação e tem ciclo irregular |
| TCU: avaliação de governança das agências de infraestrutura (2015) | Auditoria de governança das agências de energia, comunicações e transportes | https://www.gov.br/casacivil/pt-br/ocultadas/backup-regulacao/pastas-retiradas-da-publicacao/noticias/2015/fevereiro/governanca-das-agencias-reguladoras-e-avaliada-pelo-tcu | Lista de fragilidades usadas como hipóteses (vacâncias, interinos). Número do acórdão: **[não confirmado]** |
| Dantas e Ávila (RDA/FGV): governança das agências × intensidade do controle do TCU | Testa se mais governança (iGG) leva a menos determinações/recomendações do TCU | https://periodicos.fgv.br/rda/article/download/98378/91376?inline=1 | Ideia de usar **determinações e recomendações do TCU** como variável mensurável (dimensão C) |
| CGU/QualiREG: I-CIR (Índice de Capacidade Institucional para Regulação) | Maturidade regulatória, aplicado em 23 agências | https://www.gov.br/cgu/pt-br/assuntos/auditoria-e-fiscalizacao/qualireg/arquivos/diagnostico-da-capacidade-institucional-para-regulacao-qualireg.pdf · https://www.gov.br/cgu/pt-br/assuntos/auditoria-e-fiscalizacao/qualireg/arquivos/RelatriodeAvaliaoQualiREG2021.pdf | Precedente brasileiro de índice sobre agências. **Diferenciar-se**: o I-CIR mede capacidade (nota da agência); o IRR mede exposição do investidor |
| Ipea: NT Diset nº 99 (2022), risco regulatório | Divide o risco em: risco **da regulação**, risco **do regime regulatório** e risco **institucional e de intervenção política**. Estima o impacto do PDL 94/2022 | https://repositorio.ipea.gov.br/bitstream/11058/11207/2/NT_99_Diset_Risco_Regulatorio.pdf | **Taxonomia de base** das nossas dimensões. Citar como referência nacional |
| Holperin e Rocha (Ipea/GESEL, 2023) | Estimam que um choque de risco regulatório reduziria cerca de 30% do investimento privado em infraestrutura (estimativa preliminar) | https://gesel.ie.ufrj.br/wp-content/uploads/2023/03/Holperin_2023_03_02.pdf | Argumento de venda («por que medir»), com a ressalva de que a estimativa é preliminar |
| Ipea: capítulo com Peci e Ragazzo sobre risco regulatório e prêmio de risco | «O Brasil possui alto risco regulatório»; quantifica o papel do risco no prêmio de projetos | https://repositorio.ipea.gov.br/server/api/core/bitstreams/5009bfd1-5ee4-4418-8e3e-dc1a19683fc9/content | Referência acadêmica brasileira. Peci também fez benchmarking para o MDIC em 2026: https://www.gov.br/mdic/pt-br/assuntos/reg/relatorios/20260302_relatorio-2_alketa-peci_benchmarking-e-proposicao_vf.pdf (não lido em detalhe) |
| Privados: PRS Group / ICRG | Risco país (político, financeiro, econômico) | https://epub.prsgroup.com/products/researcher-dataset-icrg-t3b-political-risk · https://www.prsgroup.com/explore-our-products/cdo/ | Formato de produto (série histórica vendida por tabela/assinatura) e referência de preço (seção 6) |
| Privados: Verisk Maplecroft Country Risk | Mais de 150 índices por país (político, direitos humanos, ambiental) | https://www.maplecroft.com/siteassets/images/pdfs/verisk-maplecroft_country_risk_insight_factsheet.pdf | Formato «índice 0–10 por tema com tendência». Preço não é público |
| Privados: IJGlobal / VfR, «Brazil political risk for infra investors» | Risco regulatório expresso em **pontos-base**. Diferença de 50 a 150 bps entre o risco «real» e o usado por investidores em fases de reforma | https://ijglobal.com/articles/144189/brazil-political-risk-for-infra-investors | Ideia para a v2: traduzir o índice em bps de prêmio. Só depois de ter backtest |
| Privados: CMS Infrastructure Index | Atratividade de infraestrutura em 50 jurisdições, 9 critérios | https://cms.law/en/content/download/669583/file/CMS%20Infrastructure%20Index%202023_5%20Feb%202024.pdf | Concorrente de «visão país». Não desce a setor e agência |
| Fitch Solutions/BMI, Moody's | Risco país e operacional por assinatura | — | Metodologia e preço **[não confirmado]**: a busca não trouxe nada público |

**Lacuna de mercado (inferência):** as referências acima são de jure (OCDE, GSR), de percepção (WGI), de capacidade (I-CIR, iGG) ou de país (ICRG, Maplecroft, CMS). Não encontramos índice **setorial, comportamental (de facto) e semestral** sobre agências brasileiras para investidores. A base de votos, retiradas, mandatos e falas no minuto que já temos é justamente esse tipo de dado.

---

## 2. Dimensões e indicadores

**Convenção de escala:** cada indicador vira **0–100, onde 100 = mais risco**. Normalização padrão: *min–max* contra uma janela histórica fixa da própria agência (2019–2026), com limites p5/p95 para não estourar com outliers:
`s = 100 × clip((x − p5) / (p95 − p5), 0, 1)`; quando «mais x = menos risco», usar `100 − s`.
Para comparar setores entre si (ANTT × ANEEL), usar a mesma janela e os mesmos limites para todas as agências da dimensão. Publicar sempre **o valor bruto, o score e o n**.

Legenda «Temos?»: ✅ já calculável com o repositório · 🟡 dado parcial, falta script · ❌ coleta nova.

### A. Estabilidade institucional
| # | Indicador | Definição | Fórmula 0–100 | Fonte | Temos? | Período |
|---|---|---|---|---|---|---|
| A1 | Mandatos que vencem em 12 meses | Cadeiras titulares cujo mandato termina em até 365 dias da data-base | `100 × n_vencem_12m / 5` | `data/mandatos.json`, `data/<ag>/mandatos.json`, `cadeiras.json`. Lei 13.848/2019 (mandato de 5 anos, sem recondução): https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2019/lei/l13848.htm | ✅ (`prazos_mandatos.py`, `consulta.py prazos`) | Semestral |
| A2 | Vacância | Fração dos dias-cadeira vagos (sem titular) no semestre | `100 × dias_cadeira_vagos / (5 × dias_semestre)` | `data/<ag>/vacancias.json` | ✅ (`vacancias.py` já calcula a fração desde 2023) | Semestral |
| A3 | Diretoria interina | Fração dos dias-cadeira ocupados por substituto/interino | idem A2, com substitutos | `cadeiras.json` (titular/substituto) | 🟡 (dado existe, falta somar) | Semestral |
| A4 | Indicação pendente no Senado | Cadeira vaga ou que vence em 6 meses, sem indicado aprovado | `100 × cadeiras_sem_indicado / 5` | `data/sabatinas.json` (`senado_indicacoes.py`) | 🟡 | Semestral |
| A5 | Quórum em risco | Sessões no semestre com 3 diretores ou menos presentes | `100 × sessões_quórum_mínimo / sessões` | tabela `presenca` | ✅ | Semestral |

### B. Previsibilidade decisória
| # | Indicador | Definição | Fórmula | Fonte | Temos? | Período |
|---|---|---|---|---|---|---|
| B1 | Divergência | % de itens deliberativos com ao menos um voto divergente | `s(100 − %unânime)` | `itens.unanime`, `votos.categoria` | ✅ | Semestral |
| B2 | Desalinhamento com a área técnica | % de itens em que a decisão contraria o parecer da superintendência ou da procuradoria | `s(%contraria)` | Não há campo hoje. Exige marcar no `.analise.json` («acompanha área técnica: sim/não/não dito») e ler votos e relatórios no SEI | ❌ (mudar `prompt_analise.txt` numa v1) | Semestral |
| B3 | Vistas | Pedidos de vista por 100 itens | `s(taxa)` | `votos.categoria`/`resultado` | ✅ (`retiradas.py`, `radar.py`) | Semestral |
| B4 | Retiradas de pauta | Itens retirados, sobrestados ou adiados por 100 itens | `s(taxa)` | `retiradas.py` | ✅ | Semestral |
| B5 | Tempo até decidir | Mediana de dias entre a 1ª aparição em pauta e a decisão, para processos com mais de uma sessão | `s(mediana_dias)` | `prazos.py` (`duracoes()`) | ✅ (só processos com nº legível na legenda) | Semestral |
| B6 | Pauta cumprida | % das pautas publicadas que foram decididas na mesma sessão | `100 − %decididos` | `pautas.py`, `data/<ag>/pautas/` | 🟡 (ANTAQ tem pautas; ANTT parcial) | Semestral |

### C. Reversão e judicialização
| # | Indicador | Definição | Fórmula | Fonte | Temos? | Período |
|---|---|---|---|---|---|---|
| C1 | Reconsideração / recurso à diretoria | % de itens que são recurso, pedido de reconsideração ou revisão de decisão anterior, e % providos | `s(%recursos) × 0,5 + s(%providos) × 0,5` | `itens.assunto` (regex «recurso\|reconsidera»), `item_microtema` | 🟡 (regex simples, precisa conferência) | Semestral |
| C2 | Liminares contra a agência | Novas ações (com liminar) contra ANTT/ANTAQ por classe/assunto | `s(n)` | DataJud, API pública do CNJ (exige chave, sem processos sigilosos, um endpoint por tribunal, foco em TRF1 e STJ): https://www.cnj.jus.br/sistemas/datajud/api-publica/ · https://www.cnj.jus.br/wp-content/uploads/2023/05/tutorial-api-publica-datajud-beta.pdf | ❌ | Semestral |
| C3 | Acórdãos do TCU sobre o setor | Acórdãos com determinação à agência ou que suspendem leilão/aditivo/reequilíbrio | `s(n_determinações)` | Pesquisa de jurisprudência do TCU: https://pesquisa.apps.tcu.gov.br/ (API de dados abertos **[não confirmado]**). Ideia de método em Dantas e Ávila (RDA) | ❌ | Semestral |
| C4 | Decisão revertida | Itens em que a diretoria desfaz ou modifica decisão própria em até 24 meses | `s(%)` | `prazos.py` + `item_entidade` (mesmo processo) | 🟡 | Anual (amostra pequena) |

### D. Estoque de conflito
| # | Indicador | Definição | Fórmula | Fonte | Temos? | Período |
|---|---|---|---|---|---|---|
| D1 | Reequilíbrios em aberto | Pedidos de reequilíbrio econômico-financeiro e revisões que já foram à diretoria sem decisão final | `s(n_abertos / n_contratos)` | Base de itens (microtema «reequilíbrio») + `data/concessoes/contratos_f1.json` | 🟡 | Semestral |
| D2 | Idade do estoque | Mediana de dias desde a 1ª aparição dos itens de D1 | `s(mediana)` | `prazos.py` | 🟡 | Semestral |
| D3 | Contratos em relicitação, caducidade ou repactuação | Fração dos contratos do setor nessa situação | `100 × n / contratos` | ANTT, páginas de concessões. ANTAQ, arrendamentos **[fonte estruturada não confirmada]** | ❌ | Semestral |

### E. Fiscalização
| # | Indicador | Definição | Fórmula | Fonte | Temos? | Período |
|---|---|---|---|---|---|---|
| E1 | Intensidade de autuação | Autos de infração por período, com variação sobre a média de 4 semestres | `s(Δ%)` | ANTT: dados abertos SISMULTAS (ex.: autos de passageiros 2025, atualizado em 01/12/2025): https://dados.antt.gov.br/id/dataset/ca8a6851-d941-478e-b97c-d760d51fadaa/resource/c5f6e8c1-16d2-4f75-9a44-93f7207247d1 · painéis: https://www.gov.br/antt/pt-br/assuntos/fiscalizacao-e-multas/paineis-interativos · PDA: https://www.gov.br/antt/pt-br/acesso-a-informacao/PlanodeDadosAbertos_ANTT_2025_2027_atualizado_dez_2025.pdf. ANTAQ: https://www.gov.br/antaq/pt-br/acesso-a-informacao/sancoes-administrativas e https://www.gov.br/antaq/pt-br/acesso-a-informacao/dados-abertos (dataset de multas **[não confirmado]**). ANEEL: a dissertação da UnB usa séries de autos (https://repositorio.unb.br/bitstream/10482/17112/1/2013_EduardoRossiFernandes.pdf). O dataset no portal dadosabertos.aneel.gov.br **[não confirmado nesta busca]** | ❌ | Semestral |
| E2 | Sanções a concessionárias | Valor de multas e processos sancionadores a concessionárias de rodovia/ferrovia/porto que chegam à diretoria | `s(n)` | Itens da base (microtema sanção/penalidade) | ✅/🟡 | Semestral |

**Cuidado em E:** autuação a caminhoneiro ou a empresa de ônibus (a maior parte do SISMULTAS) **não é** risco do investidor em concessão. Separar por tipo de agente, ou usar só E2 na v0.

### F. Pipeline normativo
| # | Indicador | Definição | Fórmula | Fonte | Temos? | Período |
|---|---|---|---|---|---|---|
| F1 | Normas relevantes em curso | Itens da agenda regulatória que alteram regra econômica (tarifa, reequilíbrio, ROF, marco de ferrovias) | `s(n)` | ANTT: Agenda 2025/2026 (https://www.gov.br/antt/pt-br/acesso-a-informacao/acoes-e-programas/agenda-regulatoria); a construção da agenda 2027/2028 está em tomada de subsídios: https://setcesp.org.br/?p=204650233. ANTAQ: agenda **[URL não confirmada nesta busca]** | 🟡 | Semestral |
| F2 | Cumprimento da agenda (ao contrário) | 100 − ICAR. A ANTT informou ICAR de 70,15% em 2025 | `100 − ICAR` | Relatório de Gestão ANTT 2025: https://www.gov.br/antt/pt-br/acesso-a-informacao/transparencia-e-prestacao-de-contas/prestacao-de-contas-anuais/2025/relatorio-de-gestao-antt-2025-27-04.pdf/@@download/file | ❌ (manual, anual) | Anual |
| F3 | Consultas e audiências abertas | Consultas, audiências e tomadas de subsídio abertas no semestre que tocam regra econômica | `s(n)` | Participa + Brasil (ANTT): https://www.gov.br/participamaisbrasil/agencia-nacional-de-transportes-terrestres · `data/<ag>/consultas.json` (radar) · `eventos` | 🟡 | Semestral |
| F4 | Norma sem AIR | % das normas aprovadas sem AIR ou com dispensa | `s(%)` | Decreto 10.411/2020 (AIR obrigatória, hipóteses de dispensa): https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2020/decreto/d10411.htm | ❌ | Semestral |

---

## 3. Proposta v0: transporte (ANTT + ANTAQ)

Critério: só entra o que **já sai do repositório** ou com coleta de poucos dias. Todos são de facto, reproduzíveis e com link de prova (reunião, item, minuto).

| Indicador | Peso | Justificativa |
|---|---|---|
| A1 Mandatos que vencem em 12 meses | 15% | Troca de maioria muda a orientação. Dado conferido no DOU, sem ambiguidade |
| A2+A3 Vacância e interinidade (média) | 15% | Diretoria incompleta ou interina adia decisões estruturais (hipótese testada no backtest) |
| B1 Divergência | 10% | Sinal de dissenso. Mais divergência, placar menos previsível |
| B3+B4 Vistas e retiradas (média) | 20% | É o que mais afeta o prazo do investidor. `retiradas.py` já mede, inclusive por relator |
| B5 Tempo até decidir | 15% | Atraso tem custo financeiro direto (carregamento, multa, *covenant*) |
| D1+D2 Reequilíbrios em aberto e idade | 15% | Estoque de conflito em fluxo de caixa. É o tema que banco e seguradora mais perguntam (inferência) |
| F3 Consultas sobre regra econômica | 10% | Mudança de regra à frente |

Índice do setor = `Σ peso × score`, publicado **ao lado** dos componentes (nunca só o total). Versões:
- **Igualitária** (todos com o mesmo peso), para teste de sensibilidade;
- **Por especialista** (tabela acima), que é a principal;
- v1: pesos calibrados no backtest (regressão do «evento ruim» contra os componentes), só se o n permitir.

Os pesos são uma proposta nossa, não validada. Por isso a sensibilidade publicada é obrigatória (seção 5).

Notas da v0:
- ANTT tem a base de votos de 2019 a 2026. A ANTAQ tem `data/antaq/regulacao.db`, pautas e calendário. A cobertura da ANTAQ por ano está em `COBERTURA.md`/`quadro_agencias.py`: indicador com n < 30 itens no semestre sai como «n insuficiente», não como número.
- A legenda automática do YouTube cria erros em nº de processo (afeta B5 e D2) e a conferência cega mede consistência (~94–95% nos votos da ANTT), não verdade absoluta. Isso vai na nota metodológica.
- Ficam fora da v0: B2 (área técnica), C2 (DataJud), C3 (TCU) e E1 (autos). Entram na v1.

---

## 4. Backtest

Pergunta: **o índice do semestre t antecipou eventos ruins para o investidor no semestre t+1?**

1. **Reconstruir a série** de 2019-S1 a 2026-S2 (16 semestres) só com a informação disponível em cada data-base (sem olhar o futuro: o mandato conta como «vence em 12 meses» pelo que se sabia na época).
2. **Variáveis-alvo** (definidas *antes* de olhar os resultados e registradas no repositório):
   - atraso: processos de reequilíbrio/revisão com decisão em mais de X dias (X = mediana histórica) iniciados em t+1;
   - reversão: decisão reconsiderada ou suspensa (TCU/Justiça) em t+1/t+2;
   - retirada de itens de concessão em t+1;
   - opcional: evento de mercado (spread de debênture de infraestrutura do setor, ANBIMA), que depende de dado pago ou de coleta manual **[fonte e acesso não confirmados]**.
3. **Testes:** correlação de Spearman entre índice(t) e alvo(t+1); AUC do índice para prever «semestre ruim» (acima da mediana do alvo); comparação com o modelo ingênuo (alvo(t) prevê alvo(t+1)). O índice só vale se superar o ingênuo.
4. **Por componente:** mostrar qual componente carrega o sinal. Componente sem sinal perde peso na v1, com a decisão publicada.
5. **Estudos de caso** (narrativa com link no minuto): semestres com vacância alta × atrasos em revisões quinquenais e relicitações. Usar `retiradas.py`, `prazos.py` e os trechos literais.
6. **Limites a declarar:** n pequeno (16 pontos por agência), mudanças de regimento interno, pandemia (2020–21) e erro de legenda. O resultado é «indício», não «prova».

---

## 5. Cuidados

- **Críticas conhecidas a índices compostos:** os pesos são arbitrários e somar coisas diferentes esconde o que importa. Resposta seguindo o Handbook OCDE/JRC (https://knowledge4policy.ec.europa.eu/sites/default/files/jrc47008_handbook_final.pdf): publicar arcabouço, dados brutos, normalização, pesos alternativos e análise de sensibilidade (quanto o total muda com ±10 p.p. em cada peso).
- **Sempre o painel de componentes primeiro**, o total por último. Nunca mostrar só o total na capa.
- **Incerteza visível:** faixa ou intervalo (como o WGI), n por indicador e «n insuficiente» quando for o caso.
- **Não parecer ataque às agências.** Usar «risco para o investidor», «previsibilidade» e «estoque de processos», nunca «nota da agência», «ruim» ou «ineficiente». Lembrar no texto que vista, divergência e retirada são instrumentos legítimos (Lei 13.848/2019) e que muitos indicadores refletem fatores externos à agência (indicação do Executivo, sabatina no Senado, orçamento: a própria ANTT atribui parte do ICAR de 70% a restrição orçamentária, conforme o relatório de gestão citado). Seguir a postura do GIRG («não ranqueamos»).
- **Não comparar agências de setores diferentes em ranking.** Comparar cada setor com a própria história. Entre setores, só lado a lado e com ressalva.
- **Pessoas:** indicadores no nível da diretoria. Taxas por relator só no produto de consultoria, com contagem e sem adjetivo (regras do CLAUDE.md e da skill previsibilidade-regulatoria).
- **Metodologia versionada** (v0, v1...) com mudanças registradas. Sem revisão retroativa silenciosa.
- **Conflito de interesse:** declarar se houver cliente regulado no setor indexado.

---

## 6. Mercado

**Quem compra (hipóteses, a validar em entrevistas):**
- **Bancos de project finance e de desenvolvimento** (análise de crédito de concessões, *covenants*): usam o índice e os componentes no memorando de crédito.
- **Investidores** (fundos de infraestrutura, FIP-IE, gestores de debêntures incentivadas e estrangeiros): precificam prêmio de risco. Pela tese da VfR/IJGlobal, existe diferença de 50 a 150 bps entre o risco real e o usado (https://ijglobal.com/articles/144189/brazil-political-risk-for-infra-investors).
- **Seguradoras e resseguradoras** (seguro-garantia de concessões, risco político): subscrição.
- **Associações setoriais** (concessionárias rodoviárias, ferroviárias, terminais portuários): uso institucional e advocacy. Exige cuidado redobrado com a linguagem da seção 5.

**Preços de referência encontrados:**
- PRS Group / ICRG: CountryData a partir de **US$ 7.400**. Tabelas avulsas de dados ICRG de US$ 105 a cerca de US$ 995. Histórico completo como add-on de cerca de **US$ 13.371** (https://epub.prsgroup.com/products/researcher-dataset-icrg-t3b-political-risk · https://epub.prsgroup.com/products/icrg-historical-data). Valores da loja online, sujeitos a configuração.
- Verisk Maplecroft, Fitch Solutions/BMI e Moody's: **preço não público [não confirmado]**.

**Proposta de preço (inferência nossa, a testar):**
- Relatório semestral setorial + painel de componentes: **R$ 3–6 mil por semestre** por setor.
- Assinatura institucional (2 setores, dados brutos em CSV, metodologia, 1 *briefing*): **R$ 30–60 mil por ano**.
- Associações: licença institucional com direito de citação, **R$ 40–80 mil por ano**.
- Versão pública resumida (só o índice total e os componentes, com atraso de 1 semestre) como vitrine e credibilidade.

---

## 7. Custo e prazo (estimativa)

| Fase | Entrega | Prazo | Esforço |
|---|---|---|---|
| 0. Metodologia v0 escrita e revisada | Este documento + nota metodológica de 6–8 páginas | 1–2 semanas | Baixo (texto) |
| 1. Script `indice_risco.py` com os 7 indicadores da v0 (lendo `regulacao.db`, mandatos, vacâncias, `prazos.py`, `retiradas.py`) | CSV por semestre + página de componentes | 2–3 semanas | Médio |
| 2. Série 2019–2026 e backtest (ANTT completo, ANTAQ onde houver cobertura) | Relatório de backtest | 2–3 semanas | Médio. Depende da conferência de nº de processo |
| 3. Piloto com 3–5 clientes (banco, fundo, seguradora, associação) | Feedback sobre pesos e formato | 1–2 meses | Comercial |
| 4. v1: DataJud, TCU, autos, campo «área técnica» na análise | Novos componentes C2, C3, E1, B2 | 2–3 meses | Alto (coleta nova + reanálise) |
| 5. Energia: ANEEL, depois ANP | Mesmo índice. Depende do avanço da análise ANEEL (`quadro_agencias.py`) | +3–4 meses | Alto |

Custo direto: baixo, porque a infraestrutura de coleta e análise já existe (Mac + chat). O principal custo é o tempo de conferência humana e os custos de API ou dados pagos que surgirem (DataJud é gratuito com chave; spreads de mercado podem exigir dado pago **[não confirmado]**).

---

### O que não confirmei nesta pesquisa
Número do acórdão do TCU de 2015 sobre governança das agências de infraestrutura; dataset aberto de autos de infração da ANEEL (URL exata); dataset aberto de multas da ANTAQ; URL da agenda regulatória da ANTAQ; API de dados abertos de acórdãos do TCU; se o Brasil está na rodada GSR 2023 da OCDE; preços de Fitch/BMI, Moody's e Maplecroft; fonte de spreads de debêntures de infraestrutura para o backtest.
