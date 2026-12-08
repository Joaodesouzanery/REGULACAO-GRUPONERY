# Evolução: Concessões que terminam até dez/2028

Pesquisa de 08/12/2026. Toda afirmação factual traz URL. Onde está escrito **«não confirmado»**, a informação não foi conferida na fonte primária e não pode entrar em documento de cliente sem nova checagem.

---

## 1. O produto e quem compra

**O que é:** um painel e um boletim que listam as concessões, arrendamentos e outorgas federais e da ARTESP que **terminam até 31/12/2028**. Para cada contrato, mostra o caminho que está em curso (prorrogação, prorrogação antecipada, extensão temporária, relicitação pela Lei 13.448/2017, otimização ou processo competitivo, nova licitação), o próximo marco (consulta pública, TCU, reunião de diretoria ou leilão) e **como a diretoria que vai decidir costuma votar**. Esse último ponto é o diferencial do Grupo Nery: votos por relator, divergências, vistas e o mandato de cada diretor na data provável da decisão.

**Para quem:**
- **Concessionárias e arrendatárias:** preparam o pleito, antecipam a posição de cada diretor e o calendário.
- **Investidores e fundos de infraestrutura:** veem quais ativos vão a leilão (pipeline de M&A e de novos leilões).
- **Bancos e debenturistas:** risco de *tail* do contrato, ou seja, a dívida que vence depois do fim da concessão.
- **Seguradoras:** seguro-garantia de execução contratual e das novas concessões.
- **Escritórios de advocacia:** prazos, precedentes e posição dos relatores.

---

## 2. Onde estão os dados, por agência

| Agência | Fonte principal | Aberto? | Como coletar |
|---|---|---|---|
| ANTT rodovias | Lista de concessões, com uma página por concessionária: https://www.gov.br/antt/pt-br/assuntos/rodovias/concessionarias/lista-de-concessoes ; reestruturação/otimização: https://www.gov.br/antt/pt-br/assuntos/rodovias/reestruturacao-de-contratos-de-concessao ; histórico: https://www.gov.br/antt/pt-br/assuntos/rodovias/concessionarias/historico | Sim. As páginas trazem prazo em anos e o início da cobrança, mas **não trazem a data de término**. | Já existem 50 páginas em `data/concessoes/mac/`. O fim sai de «início + prazo», que é uma estimativa, ou do contrato/aditivo em PDF. Baixar os PDFs no Mac com `curl`, sem senha. |
| ANTT ferrovias | https://www.gov.br/antt/pt-br/assuntos/ferrovias/concessoes-ferroviarias (contratos e aditivos por concessionária) | Sim (PDFs) | Já existem 5 contratos em `data/concessoes/contratos_f1.json`. |
| ANTT painéis | O painel «Índice de Aderência Regulatória 2023» aparece listado em Painéis Interativos, na página https://www.gov.br/antt/pt-br/a-antt/as-rodovias | Sim (Power BI) | Power BI não exporta sem clique. Fazer captura manual ou pedir a base via LAI. |
| Ministério dos Transportes | Carteira e roadshow: https://www.gov.br/transportes/pt-br/assuntos/concessoes/conteudos-rodovias-2026/RoadShowPTv402026.10.14Web.pdf ; fichas de otimização: https://www.gov.br/transportes/pt-br/assuntos/OTIMIZACOES_PT_4aED_17.10.20251.pdf | Sim (PDF) | Download direto. |
| ANTAQ | Arrendamentos/leilões: https://www.gov.br/antaq/pt-br/assuntos/projetos-de-concessao/arrendamentos ; pautas e atas da diretoria (ex.: https://www.gov.br/antaq/pt-br/acesso-a-informacao/institucional/reunioes-deliberativas/PautadaROD616_vs4.pdf) ; biblioteca Sophia (sophia.antaq.gov.br) | Parcial. **Não achamos lista consolidada de vencimentos.** | Acórdãos e pautas: download. A Sophia não resolve na nuvem e só abre no Mac. Para a lista de arrendamentos com data de fim, fazer **pedido LAI** (Fala.BR). |
| ANAC | Concessões: https://www.gov.br/anac/pt-br/assuntos/concessoes ; relicitação de Viracopos: https://www.gov.br/anac/en/topics/concessions/rebidding-of-viracopos-airport ; reuniões deliberativas com relatório e voto em PDF (ex.: https://www.gov.br/anac/pt-br/acesso-a-informacao/institucional/reunioes-da-diretoria/reunioes-deliberativas/2025/arquivos-12a-redir-del/1-relatorio-de-diretoria.pdf) | Sim | Download. Os votos em PDF alimentam o perfil do diretor. |
| ANEEL | Datas de fim de outorga de geração em planilha da CCEE: https://www.ccee.org.br/documents/80415/30248534/ANEXO%20VI%20%20-%20Datas%20de%20fim%20da%20outorga.pdf/688bf907-e623-8faf-77b5-23e614db682f ; SIGA/ANEEL (Sistema de Informações de Geração) ; Decreto 12.068/2024 (distribuição): https://www.planalto.gov.br/CCIVIL_03/_Ato2023-2026/2024/Decreto/D12068.htm | Sim | A planilha da CCEE e o SIGA saem por download. Para distribuição, usar a tabela do TCU: https://agenciainfra.com/blog/wp-content/uploads/2026/04/Instrucao-TCU-Enel-RJ-1.pdf |
| ANP | Termos aditivos de prorrogação; Rodada Zero: https://www.gov.br/anp/pt-br/acesso-a-informacao/acoes-e-programas/sei_5128733_relatorio_2_23set25.pdf ; parecer referencial PF-ANP 4/2025: https://www.gov.br/anp/pt-br/acesso-a-informacao/arquivos-procuradoria/parecer-referencial-4-2025-pfanppgfagu.pdf/@@download/file | Parcial | O painel dinâmico de E&P da ANP traz o vencimento por contrato. **Não conferimos o painel nesta pesquisa.** |
| ANATEL | O tema é a faixa de 850 MHz com vencimento em 2028 (ver seção 3). Decisões no SEI e no Conselho Diretor. | Parcial | Atas e votos do Conselho Diretor. Mosaico/STEL para autorizações (**não conferido**). |
| ARTESP | Dados abertos: https://dadosabertos.artesp.sp.gov.br ; decretos de lotes na ALESP (ex.: https://www.al.sp.gov.br/repositorio/legislacao/decreto/2025/decreto-69510-30.04.2025.html) | Sim | CKAN com API JSON sem senha (`/api/3/action/package_search`). |

**O que não é aberto:** o detalhe das negociações de autocomposição (TCU/SecexConsenso, AGU), documentos restritos no SEI, o pleito da concessionária antes de ir à pauta e os modelos econômico-financeiros. A saída é LAI, a pauta pública e a leitura do voto quando o assunto é votado.

**No Mac, sem senha:** `curl`/`wget` das páginas gov.br e dos PDFs de contratos e aditivos; API CKAN da ARTESP; planilha da CCEE; a biblioteca Sophia da ANTAQ. O YouTube das reuniões segue como hoje.

---

## 3. Tabela inicial: contratos com fim até dez/2028

| Agência | Contrato / ativo | Concessionária | Fim | Situação | Fonte |
|---|---|---|---|---|---|
| ANTT ferrovia | Malha Centro-Leste (7.856,8 km) | FCA (VLI) | 31/08/2028 (extensão do 8º TA) | Extensão de 24 meses; prorrogação antecipada em tramitação. O PDF publicado ainda diz «minuta»: conferir a versão assinada. | https://www.gov.br/antt/pt-br/assuntos/ferrovias/concessoes-ferroviarias/ferrovia-centro-atlantica-s-a/contrato-de-concessao-e-aditivos/termo-aditivo-no-08-ao-contrato-de-concessao.pdf |
| ANTT ferrovia | Malha Oeste (1.973 km) | Rumo Malha Oeste | ~jan/2027 (estimado: 5º TA dá até 180 dias) | Relicitação revogada; nova licitação no cronograma do MT | https://www.gov.br/antt/pt-br/assuntos/ferrovias/concessoes-ferroviarias/rumo-malha-oeste-s-a/contrato-de-concessao-e-aditivos/5o-termo-aditivo-ao-contrato-de-concessao-da-rumo-malha-oeste.pdf |
| ANTT ferrovia | Malha Sul | Rumo Malha Sul | ~mar/2027 | Sem prorrogação formalizada; nova licitação em preparação | https://www.gov.br/antt/pt-br/assuntos/ferrovias/concessoes-ferroviarias/rumo-malha-sul-s-a |
| ANTT ferrovia | Ferrovia Tereza Cristina | FTC | 24/01/2027 | Prorrogação pedida (**fonte oficial não confirmada**) | https://www.gov.br/antt/pt-br/assuntos/ferrovias/concessoes-ferroviarias/ferrovia-tereza-cristina-s-a |
| ANTT ferrovia | Malha Nordeste | Transnordestina Logística (FTL) | 30/12/2027 | Sem prorrogação localizada | https://www.gov.br/antt/pt-br/assuntos/ferrovias/concessoes-ferroviarias/ferrovia-transnordestina-logistica-s-a/contrato-de-concessao-e-aditivos |
| ANEEL distribuição | RGE Sul | RGE (CPFL) | 06/11/2027 | Renovação pelo Decreto 12.068/2024. Em 08/05/2026, 14 distribuidoras assinaram a renovação; **não conferimos quais delas estão nesta lista**. | Tabela do TCU: https://agenciainfra.com/blog/wp-content/uploads/2026/04/Instrucao-TCU-Enel-RJ-1.pdf ; https://braziljournal.com/governo-renova-concessoes-de-14-distribuidoras-de-energia-enel-fica-de-fora/ |
| ANEEL distribuição | CPFL Paulista | CPFL | 20/11/2027 | idem | idem |
| ANEEL distribuição | Energisa MS | Energisa | 04/12/2027 | idem | idem |
| ANEEL distribuição | Energisa MT | Energisa | 11/12/2027 | idem | idem |
| ANEEL distribuição | Energisa Sergipe | Energisa | 23/12/2027 | idem | idem |
| ANEEL distribuição | Cosern | Neoenergia | 31/12/2027 | idem | idem |
| ANEEL distribuição | Equatorial Pará (CC 182/1998) | Equatorial | 28/07/2028 | idem | idem |
| ANEEL distribuição | Enel SP e Enel CE | Enel | maio–jun/2028 | Única pendência do ciclo; ficou fora da assinatura de 08/05/2026 | https://braziljournal.com/governo-renova-concessoes-de-14-distribuidoras-de-energia-enel-fica-de-fora/ |
| ANEEL geração | UHE Mascarenhas | EDP | mar/2027 | ANEEL informou que o prazo será alterado por aditivo | https://brasilenergia.com.br/energia/hidrica/atual-concessao-da-uhe-mascarenhas-so-vigora-ate-marco-de-2027 |
| ANEEL geração | Elevatórias do Complexo Lajes (Santa Cecília, Vigário) | Light | até 01/07/2028 | Outorga prorrogada pela ANEEL | https://brasilenergia.com.br/energia/hidrica/aneel-prorroga-outorga-de-elevatorias-de-hidreletricas-da-light |
| ANEEL geração | PCH São Bernardo; PCH Tombos | (ver planilha) | 27/06/2027; 09/03/2028 | Lista da CCEE; conferir a planilha inteira | https://www.ccee.org.br/documents/80415/30248534/ANEXO%20VI%20%20-%20Datas%20de%20fim%20da%20outorga.pdf/688bf907-e623-8faf-77b5-23e614db682f |
| ANEEL geração | Panorama: 40 UHEs, 15,4 GW, vencendo até 2032 | várias | até 2032 | Consulta do MME; governo ainda não decidiu entre licitar e renovar | https://canalsolar.com.br/concessores-hidreletericas-criam-oportunidades-geradoras/ ; https://agenciainfra.com/blog/aneel-recomenda-renovar-concessoes-de-2-hidreletricas-sob-regime-de-cotas/ |
| ANATEL | Faixa de 850 MHz (Vivo e demais) | Vivo, Claro, TIM | nov/2028 | Teles pedem prorrogação; Anatel defende leilão; há ações judiciais | https://teletime.com.br/14/07/2021/anatel-prorroga-direitos-de-exploracao-da-vivo-em-850-mhz-ate-2028/ ; https://teletime.com.br/18/12/2025/teles-pedem-prorrogacao-do-850-mhz-ou-solucao-consensual-no-tcu/ ; https://teletime.com.br/04/08/2026/o-tamanho-do-problema-dos-850-mhz/ |
| ANAC | Viracopos (VCP) | Aeroportos Brasil Viracopos | contrato vigente; o prazo legal da relicitação venceu em 02/06/2025 | Autocomposição encerrada em 10/06/2026; acordo em análise na AGU | https://agenciainfra.com/blog/tcu-rejeita-recurso-da-anac-que-pedia-retomada-do-processo-de-relicitacao-de-viracopos/ ; https://agenciainfra.com/blog/anac-autoriza-nova-rodada-de-negociacoes-sobre-aeroporto-de-viracopos/ ; https://www.mercadoeeventos.com.br/?p=731155 |
| ANAC | Galeão (SBGL) | RIOgaleão | — | Venda assistida/processo competitivo com sessão marcada para 30/03/2026; **resultado não confirmado** | https://agenciainfra.com/blog/anac-aprova-consulta-por-45-dias-sobre-processo-competitivo-do-galeao/ |
| ANTAQ | Arrendamento 24/2002 (Aratu-BA) | (TCU) | — | Prorrogação com obras até 31/12/2027 (**data de fim não confirmada**) | https://portal.tcu.gov.br/data/files/05/53/62/05/0858D8103A4A64C8F18818A8/000.048-2023-2-AC%20-%20DESEST_Porto_Aratu-BA.pdf |
| ANTAQ | ATU 18 | arrendatária ATU 18 | **não confirmado** | Pedido de prorrogação com investimento (pauta ROD 616) | https://www.gov.br/antaq/pt-br/acesso-a-informacao/institucional/reunioes-deliberativas/PautadaROD616_vs4.pdf |
| ANP | 139 campos terrestres da Rodada Zero | Petrobras e outras | originais até 2025 | Prorrogados, com PDs aprovados em ago/2025 (~R$ 17 bi). Os não prorrogados seguem só para descomissionamento. | https://monitormercantil.com.br/r-17-bi-em-campos-terrestres-de-petroleo-e-gas/ ; https://www.gov.br/anp/pt-br/acesso-a-informacao/arquivos-procuradoria/parecer-referencial-4-2025-pfanppgfagu.pdf/@@download/file |
| ARTESP | Triângulo do Sol e Tebe | AB Triângulo do Sol; Tebe | **não confirmado** | Malhas vão para o novo Lote Noroeste (indica fim próximo) | https://www.al.sp.gov.br/repositorio/legislacao/decreto/2025/decreto-69927-01.10.2025.html (decreto do lote; **conferir o número**) |

**ANTT rodovias:** nenhuma das 50 páginas baixadas em `data/concessoes/mac/` tem data de término escrita. Pela conta «início da cobrança + prazo», nenhuma concessão federal ativa termina até 2028. As candidatas antigas são Nova Dutra, Concer, CRT e Concepa, todas já relicitadas ou encerradas, além da Ponte. As de 2008/2009 (Régis, Litoral Sul, Fluminense, Transbrasiliana, Planalto Sul) entraram em **otimização ou processo competitivo**, que é onde está o risco no curto prazo. Exemplo: Fernão Dias virou Motiva Minas SP, com edital de processo competitivo 04/2025 (https://www.gov.br/antt/pt-br/assuntos/rodovias/reestruturacao-de-contratos-de-concessao/Fernao-dias/processo%20competitivo/edital-e-anexos/termo-aditivo-ao-edital-de-processo-competitivo-no-4-2025); a Concebra tem processo competitivo 3/2026 (https://www.gov.br/antt/pt-br/assuntos/rodovias/reestruturacao-de-contratos-de-concessao/br-060-153-df-go-concebra/processo-competitivo/edital-e-anexos/termo-aditivo-ao-edital-de-processo-competitivo-no-3-2026).

**Fora da janela** (prorrogação já concedida, segundo `contratos_f1.json`): MRS (até 2056), Rumo Malha Paulista (2058), Vale EFC e EFVM.

---

## 4. Reestruturação de contratos e IAR

**Relicitação (Lei 13.448/2017):** a concessionária devolve o ativo de forma amigável, o governo faz nova licitação e indeniza os bens não amortizados. A lei tem prazo para publicar o edital. Foi esse prazo que fez cair a relicitação de Viracopos em 02/06/2025 (https://agenciainfra.com/blog/tcu-rejeita-recurso-da-anac-que-pedia-retomada-do-processo-de-relicitacao-de-viracopos/). O art. 32 da mesma lei também é a base das **extensões temporárias** das ferrovias, como os 8º TA da FCA e 5º TA da Malha Oeste.

**Otimização / readaptação (Portaria MT 848, de 25/08/2023):** vale para contratos rodoviários «estressados». Prevê padronização do contrato, antecipação das obras de capacidade em pelo menos 3 anos, transição fiscalizada pela ANTT, tarifa ligada à obra entregue e **processo competitivo** para trocar o controlador. Os 14 contratos que aderiram podem somar cerca de R$ 110 bi em investimento (https://www.gov.br/transportes/pt-br/acesso-a-informacao/air/Portarian8482023.pdf ; https://agenciagov.ebc.com.br/noticias/202308/governo-federal-publica-novas-regras-para-remodelagem-de-contratos-de-concessoes-rodoviarias ; fichas: https://www.gov.br/transportes/pt-br/assuntos/Fichas_OTIMIZACOES_Rodoviarias2aEDSITE.pdf). As soluções consensuais passam pelo TCU, como as da MSVia e da Régis Bittencourt (https://portal.tcu.gov.br/data/files/24/45/CF/97/347239102B9F7619F18818A8/033.777-2023-3-BZ%20-%20Solucao%20consensual_BR-163-MS_MSVia.pdf ; https://agenciainfra.com/blog/wp-content/uploads/2025/09/018.326-2024-2-WAR-Solucao-Consensual-Bittencourt.pdf). Nas ferrovias, as prorrogações seguem a Portaria MT 532/2024, citada no 8º TA da FCA.

**«Lei 14.368»: não confirmado.** Não achamos fonte que ligue esse número à reestruturação de concessões. Até onde sabemos, a Lei 14.368/2022 trata de aviação civil («Voo Simples»), mas nem isso conferimos. **Não usar esse número.** Para rodovias, a base certa é a Portaria MT 848/2023 mais a Lei 13.448/2017.

**IAR (Índice de Aderência Regulatória, ANTT):** a página de rodovias da ANTT lista o painel «Índice de Aderência Regulatória 2023» em Painéis Interativos (https://www.gov.br/antt/pt-br/a-antt/as-rodovias). **Não conseguimos abrir a metodologia nem as notas por concessão**, nem confirmar se existe edição de 2024 ou 2025. Uso proposto: guardar a nota por concessionária e por ano, porque um IAR baixo sugere mais risco de caducidade ou de exclusão da prorrogação. A próxima etapa é capturar o painel no Mac e pedir a base e a nota técnica via LAI.

**Os números pedidos:**
- **«31 contratos ativos em cerca de 15,8 mil km»: CONFIRMADO.** O Relatório de Gestão ANTT 2025 diz «31 contratos ativos, abrangendo aproximadamente 15.817,61 km» (https://www.gov.br/antt/pt-br/acesso-a-informacao/transparencia-e-prestacao-de-contas/prestacao-de-contas-anuais/2025/relatorio-de-gestao-antt-2025-27-04.pdf/@@download/file ; https://mundologistica.com.br/noticias/antt-amplia-concessoes-rodoviarias). O roadshow do Ministério conta outra coisa: 38 concessões e 18,41 mil km, incluindo os leilões até dez/2025 (https://www.gov.br/transportes/pt-br/assuntos/concessoes/conteudos-rodovias-2026/RoadShow6aEd_PT_2026.08.07site.pdf). Sempre citar qual das duas bases está sendo usada.
- **«10 leilões em 2025 somaram R$ 95 bilhões»: CONFIRMADO, com ressalva.** É o número da ANTT: 10 leilões, 8 contratos assinados, cerca de 3.926 km e R$ 95 bi de **investimento contratado**, não de lance (mesmo Relatório de Gestão). O Ministério dos Transportes conta **13 leilões, 6,2 mil km e R$ 135 bi** em 2025, porque inclui leilões fora do pipeline inicial (https://agenciainfra.com/blog/governo-faz-13-leiloes-de-rodovias-em-2025-com-investimento-de-r-135-bi/). Escrever «R$ 95 bi em investimentos contratados (ANTT)».

---

## 5. Pastas e arquivos propostos

```
data/concessoes/
  contratos.csv          # 1 linha/contrato: agencia,setor,contrato,concessionaria,grupo,cnpj,
                         # inicio,fim,fim_rotulo(oficial|estimado),caminho(prorrogacao|antecipada|
                         # extensao|relicitacao|otimizacao|nova_licitacao),proximo_marco,data_marco,
                         # processo_sei,relator,iar_ultimo,url_fonte,data_coleta,conferido(s/n)
  fontes.json            # URL por agência/página + hash do último download (detecta mudança)
  iar/antt_iar_<ano>.csv
  mac/                   # páginas e PDFs baixados no Mac (já existe)
  contratos_f1.json      # já existe (5 ferrovias), migrar para contratos.csv
pipeline/
  concessoes_coletar.py  # baixa fontes.json (rodar no Mac ou na nuvem, sem senha)
  concessoes_monitor.py  # semanal: diff de hash + busca do nome do contrato nas pautas/atas novas
documentos/concessoes/
  vencimentos_2028.md|pdf   # relatório (mais recentes/próximos primeiro)
```

**Cruzamento com o que já temos:**
- **Relator e votos:** `consulta.py busca "<concessionaria>"` e `tema` (prorrogação, relicitação, reequilíbrio) trazem como cada diretor votou em casos parecidos, com link no minuto.
- **Mandatos:** usar `data/mandatos.json` / `consulta.py prazos` para saber quem estará na diretoria na data do marco. Exemplo: FCA em ago/2028.
- **Radar:** `pipeline/radar.py` / `retiradas.py` acrescentam o alerta «contrato X entrou na pauta» e o histórico de retirada de pauta por relator.
- **Pautas:** a skill `agenda-pauta` faz o casamento pelo nome do contrato.

---

## 6. Preço de referência e concorrentes

- **Agência iNFRA:** boletins diários de transporte e energia, 15 dias grátis, preço só sob consulta (https://agenciainfra.com/blog/assine-nossos-servicos/). **Preço não confirmado.**
- **BNamericas:** inteligência de projetos na América Latina, preço não público (https://www.bnamericas.com/pt). **Não confirmado.**
- **Elytron:** **não encontramos** empresa de inteligência regulatória com esse nome. Os resultados foram uma biotech argentina e a Elytron Cybersecurity (https://tiinside.com.br/en/20/03/2026/elytron-cybersecurity-anuncia-diretora-de-investigacoes-estrategicas/). Confirmar com o usuário qual empresa ele tem em mente.
- **Outros concorrentes**, sem preço pesquisado: consultorias econômicas e de engenharia que montam os pleitos de prorrogação; os próprios escritórios; e veículos setoriais como Teletime (telecom), eixos e Brasil Energia (energia), Diário do Transporte (ARTESP).
- **Proposta (estimativa nossa, sem fonte de mercado):** painel e boletim mensal de vencimentos de R$ 3–6 mil/mês por cliente. Dossiê de um contrato específico (caminho, calendário, diretoria, precedentes) de R$ 15–40 mil, avulso. Validar com 3 a 5 conversas com prospects antes de publicar preço.

---

## 7. Riscos e cuidados

1. **Datas de término:** muitas são estimadas (início + prazo) ou vêm de minuta de aditivo. Rotular sempre se a data é oficial ou estimada, e conferir o extrato no DOU.
2. **Números em disputa:** 31 vs 38 contratos, R$ 95 vs 135 bi. Citar sempre a base usada.
3. **Desatualização rápida:** Galeão, Viracopos, Enel e 850 MHz mudam todo mês. Rodar o monitor semanal e pôr a data da coleta em cada linha.
4. **Sigilo:** autocomposição no TCU e documentos restritos do SEI. Usar só o que é público e não insinuar conhecimento de bastidor.
5. **Previsão de voto:** sempre rotulada como inferência, com o n e a taxa de concordância da conferência cega (CLAUDE.md, regra 6).
6. **Escopo:** ARTESP e ANEEL/ANP/ANATEL ainda não têm a base de votos tão madura quanto a ANTT. Dizer isso na cobertura.
7. **Conflito comercial:** não atender as duas pontas do mesmo contrato (concessionária e quem disputa a nova licitação) sem barreira e transparência.

---

## 8. Próximos passos e custo estimado

1. **Semana 1:** migrar `contratos_f1.json` para `contratos.csv`; acrescentar as 20+ linhas da seção 3; criar `fontes.json`. Custo: cerca de 1 dia de chat.
2. **Mac:** baixar os PDFs de contrato/aditivo das rodovias de 2008/09 e das ferrovias; abrir a Sophia/ANTAQ; capturar o painel IAR 2023. Custo: cerca de 1–2 h de máquina sem supervisão.
3. **LAI (Fala.BR):** (a) ANTAQ, lista de arrendamentos com data de fim; (b) ANTT, base e nota técnica do IAR 2023–2025; (c) ANAC, situação de Viracopos. Prazo legal de 20 dias mais 10.
4. **ANEEL:** puxar a planilha da CCEE completa e a tabela do TCU, e conferir quais das 14 renovações de 08/05/2026 estão na lista.
5. **Monitor semanal:** `concessoes_monitor.py` dentro da tarefa de sábado já existente. Custo: cerca de 1 dia de desenvolvimento.
6. **Piloto comercial:** um relatório «Vencimentos até 2028: ANTT ferrovias + ANEEL distribuição», onde a base já é mais sólida, para 3 prospects.

**Custo estimado total:** 4–6 dias de trabalho no chat mais horas de Mac. Não há custo de dados, porque tudo é público ou vem por LAI.
