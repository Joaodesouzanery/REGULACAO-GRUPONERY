# Dados abertos e normas das agências: o que existe e o que vale coletar (levantamento de 11/12/2026)

**Para quê:** um bloco novo em todos os produtos (Radar, boletim, demo), «Normas publicadas no mês que afetam você», mais dados que mostram a exposição do cliente (multas, outorgas, reclamações).

**Atenção:** a pesquisa foi feita por busca; a rede desta sessão de nuvem bloqueia os portais (dados.antt, dadosabertos.aneel, dados.anvisa, dadosabertos.ans, pncp). Onde está «nv», a informação não foi verificada abrindo a página. Antes de construir a coleta, é preciso liberar os hosts ou rodar no Mac.

## Fonte comum a todas: DOU
As 12 agências publicam as normas no Diário Oficial da União (a ARTESP no DOE-SP). O `pipeline/baixar_dou_mac.py` (INLABS) já baixa o DOU. Filtrar por órgão e tipo de ato (resolução, portaria, deliberação) é o caminho mais robusto e uniforme para o «o que mudou».

## Por agência
| Agência | Dados abertos | API | Conjuntos mais úteis | Normas: onde | Utilidade para o cliente |
|---|---|---|---|---|---|
| ANTT | dados.antt.gov.br | CKAN (nv) | concessões rodoviárias, multas e autos, TRIP, RNTRC, pedágio, ferrovias (nv) | **ANTTlegis** (anttlegis.antt.gov.br), desde 2002, link por nº/ano e **aviso diário por assinatura** | norma nova × multas e autorizações da empresa |
| ANTAQ | gov.br/antaq/.../dados-abertos | não confirmada | **Estatístico Aquaviário** (carga mensal desde 2010), dados geográficos; outorgas e multas (nv) | PDFs no gov.br + DOU; Agenda Regulatória 2025–2028 | norma em revisão × volume do terminal |
| ANAC | dados.gov.br (organização ANAC), 74 conjuntos | CKAN do dados.gov.br (nv) | voos e atrasos, RAB, aeródromos, tarifas, autos (nv) | anac.gov.br/assuntos/legislacao, por ano | RBAC novo × operações e infrações |
| ARTESP | dadosabertos.artesp.sp.gov.br | **CKAN confirmado** | portarias como datasets; concessões e pedágio (nv) | portal CKAN + DOE-SP (deliberações só no DOE) | portaria nova capturada automaticamente |
| ANEEL | dadosabertos.aneel.gov.br | CKAN provável (nv) | tarifas e bandeiras, geração (SIGA), qualidade; multas e leilões (nv) | **Atos do dia**, biblioteca, estoque regulatório (gov.br/aneel/centrais-de-conteudos) | feed diário de REN/REA que citam a concessão |
| ANP | gov.br/anp/.../dados-abertos | CSV | preços de combustíveis (semanal), produção por poço, exploração | gov.br/anp/.../legislacao-da-anp + legislacao.anp.gov.br (nv) | nova especificação ou autorização × operação |
| ANA | gov.br/ana/.../dados-abertos | CKAN citado no PDA (nv) | outorgas, hidrologia, barragens (nv) | atos normativos no gov.br (consolidação em PDF) | mudança de condição de outorga |
| ANM | gov.br/anm/.../dados-abertos | arquivos | **CFEM** (arrecadação), Cadastro Mineiro (nv) | normativos no gov.br; ANMlegis (nv) | processos e CFEM × norma nova |
| ANATEL | gov.br/anatel/pt-br/dados/dados-abertos | arquivos (API nv) | estações licenciadas, multas constituídas, obrigações de fazer | DOU + portal | multas e obrigações por prestadora |
| ANVISA | dados.anvisa.gov.br | CSV | registros válidos (mensal), restrições, filas de análise, SNGPC | **planilha com todos os atos normativos desde 1999** + Biblioteca de Temas | registro vencendo, fila, nova RDC do tema |
| ANS | gov.br/ans/.../dados-abertos-1 | arquivos | IGR (reclamações), NIP, reajustes, garantia de atendimento | DOU (página de normas nv) | ranking de reclamações e risco de suspensão |
| ANPD | sem portal próprio | não | processos de fiscalização e sancionadores, deliberações do CD (PDF) | gov.br/anpd + DOU | sanções por setor e normas da LGPD em revisão |

## Contratos e editais (PNCP e anteriores)
- **PNCP** (pncp.gov.br/api/consulta): REST/JSON pública, sem login. Cobre contratações e editais, contratos, atas e alienações.
  - **Começa em ago/2021**, só na Lei 14.133. **Não há dados desde 2013.**
  - Obriga também os municípios, mas a adesão é desigual.
  - Não tem busca em texto livre (nv).
- **Antes de 2021:**
  - federal: Compras.gov.br / SIASG (dadosabertos.compras.gov.br, com API; série desde ~2013, nv);
  - municípios e estados: sem API nacional. A fonte são diários oficiais, portais de transparência e TCEs (Audesp no TCE-SP, LicitaCon no TCE-RS).
- **Vale para nós?** Sim:
  - concessões municipais depois de 2021 (ideia Circle de terminais);
  - contratos das agências;
  - alerta de edital novo no setor do cliente.

## Recomendação (ordem)
1. **Normas pelo DOU** para as 12, reaproveitando o `baixar_dou_mac.py` com filtro por órgão. Entrega o bloco «normas do mês» para todos os clientes.
2. **ANTTlegis (aviso diário), Atos do dia da ANEEL e planilha de atos da ANVISA:** normas com metadado melhor que o DOU.
3. **Exposição do cliente:**
   - multas da ANTT, ANATEL e ANEEL;
   - reclamações da ANS;
   - filas e registros da ANVISA;
   - CFEM da ANM.
4. **PNCP:** só com caso de uso concreto (terminais/Circle).

**Para executar, precisamos liberar estes hosts na rede:**
- dados.antt.gov.br e anttlegis.antt.gov.br;
- dadosabertos.aneel.gov.br;
- dados.anvisa.gov.br;
- dadosabertos.ans.gov.br;
- pncp.gov.br;
- dadosabertos.compras.gov.br;
- dadosabertos.artesp.sp.gov.br.

A alternativa é rodar a coleta no Mac.
