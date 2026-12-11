# Evolução da camada «Antecipar»: 6 passos

Desenho de dezembro de 2026. É um documento interno do Grupo Nery: o produto lê votos e falas públicas das diretorias e, a partir deles, antecipa desfechos.
Base consultada em 08/12/2026: `data/antaq/regulacao.db` (151 reuniões, até 01/12/2026) e `data/regulacao.db` (ANTT, 285 reuniões, até 03/12/2026).

> **Correção de premissa.** Alber Vasconcelos, Lima Filho, Florambel, Caio Farias e o preço-teto são da **ANTAQ**, não da ANTT. Os mandatos dessas pessoas estão em `data/antaq/mandatos.json`. O `data/mandatos.json` é da ANTT e não traz nenhum desses nomes. Por isso todos os exemplos abaixo usam a ANTAQ.

---

## Passo 1: três camadas com rótulo (fato, padrão, cenário)

Cada frase de um documento «Antecipar» leva um destes três rótulos visíveis:

| Camada | O que é | Fonte | Rótulo no documento |
|---|---|---|---|
| **Fato** | Algo que aconteceu: voto, resultado, vista, ato do DOU | `.analise.json`, DOU, ata | «FATO» + link no minuto |
| **Padrão** | Uma regularidade contada na base, por exemplo «acompanha o relator em 97% (n=346)» | `previsao.py`, `mapa_tema.py`, `consulta.py perfil/tema` | «PADRÃO (n, período)» |
| **Cenário** | Um desfecho futuro com faixa de probabilidade | árvore do passo 4 | «LEITURA/ESTIMATIVA: inferência estatística; não substitui publicação oficial nem orientação jurídica» |

Regras:
- Um cenário nunca aparece sem o fato e o padrão que o sustentam.
- Um padrão nunca aparece sem o n.
- A skill `previsao-voto` já exige o rótulo «inferência». Esta proposta o generaliza para as três camadas.

## Passo 2: matriz diretor × tema × posição × evidência, com estabilidade

**Grão:** uma linha por diretor e por tema (ou microtema/regex), com:
- `n` de votos;
- distribuição de posições: relata, acompanha, diverge/vencido, vista;
- **consistência**: a maior proporção entre as posições, com intervalo de Wilson;
- **segue área técnica**: ainda não existe; é um campo novo, descrito abaixo;
- evidência: os 2 ou 3 trechos mais recentes, com link `&t=`.

**Estabilidade:**
- *alta*: n ≥ 15, consistência ≥ 90% e nenhuma mudança nos últimos 12 meses;
- *média*: n entre 5 e 14;
- *baixa*: n < 5 ou mudança recente. Com estabilidade baixa, o documento mostra só a faixa geral.

### Exemplo real (ANTAQ): itens relatados por Lima Filho com «reequil» no assunto ou resumo

São 17 itens. Abaixo, os votos dos demais diretores (relator excluído):

| Diretor | Acompanha | Vista | Diverge | n | Leitura de estabilidade |
|---|---|---|---|---|---|
| Caio Farias | 15 | 1 | 0 | 16 | alta |
| Alber Vasconcelos | 15 | 1 | 0 | 16 | alta |
| Flávia Takafashi (saiu) | 12 | 0 | 0 | 12 | média (histórico) |
| Eduardo Nery (saiu) | 8 | 0 | 0 | 8 | média (histórico) |
| Frederico Dias (DG) | 7 | 0 | 0 | 7 | média |
| Cristina Castro (substituta, saiu) | 2 | 0 | 0 | 2 | baixa |
| Alexandre Florambel (substituto) | 1 | 0 | 0 | 1 | baixa: sem base própria |

Nenhum diretor divergiu nesses itens. O único atrito registrado foi a vista de Alber no caso Gate 16 (contrato de arrendamento 42/2021, Paranaguá):
- **RD 607, 23/04/2026, item 10:** Alber pede vista. Vídeo: https://www.youtube.com/watch?v=GITJiP3wrvE&t=11016
- **RD 611, 11/06/2026, item 11:** aprovado por unanimidade, depois que o relator retirou do dispositivo o ponto que motivou a vista. Vídeo: https://www.youtube.com/watch?v=yXi-ows2JqA&t=7316

Padrão geral de acompanhar o relator nos três temas de arrendamento, sancionador e recursos, últimos 3 anos (`previsao.py antaq "arrendamento"`):

| Diretor | Acompanha o relator | n |
|---|---|---|
| Lima Filho | 97% | 346 |
| Alber Vasconcelos | 96% | 431 |
| Caio Farias | 99% | 422 |
| Frederico Dias | 100% | 188 |
| Florambel | 99% | 26 |

Ressalvas:
- A seleção foi feita por regex no assunto e no resumo, sem conferência de falso positivo.
- A legenda do YouTube é automática, e o minuto de quem só acompanha é aproximado.
- Conferência cega da base: votos por diretor com cerca de 94–95% de concordância. A taxa mede consistência, não verdade.

**Campo novo `segue_area_tecnica`** no `.analise.json`, por voto e por item:
- valores: `sim` | `nao` | `parcial` | `nao_dito`;
- campo auxiliar `area_tecnica` (SRG, SFC, SOG, procuradoria...);
- `trecho_area_tecnica`: trecho da fala em que o diretor menciona o parecer.

Hoje não existe nenhum campo assim no prompt de análise. O sinal é forte: a diretoria costuma divergir quando o parecer técnico e o relator discordam.

## Passo 3: calendário de mandatos como variável central

A composição da diretoria muda a matriz. Por isso todo cenário com horizonte além do próximo fim de mandato precisa dizer **quem estará na cadeira**.

Conferência em `data/antaq/mandatos.json` (campo `fim_legal`) e `data/mandatos_agencias.json`:

| Diretor | Datas esperadas | Base | Bate? |
|---|---|---|---|
| Alber Vasconcelos | 13/12/2026 | 2026-12-13, confirmado «sim» | **Bate.** Faltam 5 dias em 08/12/2026 |
| Lima Filho | 18/02/2027 | 2027-02-18, confirmado «sim» | **Bate** |
| Alexandre Florambel (substituto) | 18/02/2027 | 2027-02-18, confirmado «parcial», início 18/08/2026 | **Bate**, mas sem confirmação plena no DOU |
| Caio Farias | 13/12/2027 | 2027-12-13, confirmado «sim» | **Bate** |
| Frederico Dias (DG) | até 2030 | 2030-02-18, confirmado «parcial» | **Bate** (18/02/2030), com posse ainda parcial na base |

**Exemplo: preço-teto do contrato de arrendamento 2/2021 (ATU12).**
- Na **RD 605 (24/03/2026)** a diretoria suspendeu o preço-teto da magnesita por 2 anos, com acompanhamento. O placar foi 4×1, vencida a relatora Flávia Takafashi.
  - Alber foi o revisor divergente vencedor: https://www.youtube.com/watch?v=rHdt55Pm_Bo&t=6263
  - Seguiram Lima Filho, Caio Farias e Frederico Dias.
- Os Acórdãos 138 e 163/2026 também suspenderam o preço-teto para fertilizantes e concentrado de cobre. O recurso contra eles foi desprovido na RD 616 (21/08/2026), e os embargos foram rejeitados na RD 619 (24/09/2026).
- **O tema volta por volta de março de 2028.** Nessa data, dos 4 votos que formaram a maioria, **3 já terão saído**:
  - Alber em 12/2026;
  - Lima Filho em 02/2027;
  - Caio Farias em 12/2027.
  - Resta só o DG Frederico Dias.
- Logo, o padrão de 2026 **não se transfere** para 2028. O cenário daquela data precisa ser recalculado com os nomes que forem sabatinados.

**A construir:**
- `calendario_mandatos(ag, data_alvo)`: diz quem estará em exercício em cada data, usando `fim_legal`, vacâncias e substitutos (`cadeiras.json`).
- Um alerta «composição muda antes do desfecho», gravado em cada cenário.

## Passo 4: árvore de desfechos por processo, com faixas

Os ramos são: entra em pauta → (aprova | aprova com ajuste | vista | retirada | diligência | nega). Depois, se houver recurso ou embargos, a árvore repete.

- **Probabilidades são faixas, não pontos.** Usar a taxa histórica do tipo de item × relator, com intervalo de Wilson ou Beta(prior 97%, peso 10, como já faz o `previsao.py`), arredondada a faixas fixas: <10%, 10–30%, 30–50%, 50–70%, 70–90%, >90%.
- **Com n < 5**, usar a faixa do tipo de item na agência e avisar.
- **Insumos que já existem:**
  - `retiradas.py`: taxa de retirada por relator;
  - `prazos.py`: prazo esperado × real;
  - `similares.py` / `consulta.py precedentes`: casos parecidos;
  - `mapa_tema.py`: posições.

**Modelo do bloco de cenário:**

```
GATILHO        : evento datado que abre a decisão
CENÁRIO A/B/C  : desfechos mutuamente exclusivos
FAIXA          : A x–y% | B x–y% | C x–y%   (somam ~100%)
EVIDÊNCIA      : fatos e padrões com n e links no minuto
IMPACTO        : o que muda para o cliente em cada cenário
AÇÃO           : o que fazer antes do gatilho (só via canais públicos/formais)
O QUE INVALIDA : sinais que derrubam a leitura
```

**Exemplo preenchido**: LEITURA/ESTIMATIVA. É inferência estatística, não previsão oficial.

- **Gatilho:** fim dos 2 anos de suspensão do preço-teto da magnesita (RD 605, 24/03/2026). A volta à pauta é esperada por volta de março de 2028, com estudo concorrencial novo da SRG.
- **A. Mantém a suspensão ou a torna definitiva (45–65%):**
  - a maioria de 2026 foi de 4×1 e o precedente está consolidado (recurso desprovido na RD 616, embargos rejeitados na RD 619);
  - a taxa de acompanhar o relator é de 96–100%, então quem relatar tende a puxar o resultado.
- **B. Restabelece o preço-teto, total ou parcialmente (20–40%):**
  - a relatora vencida de 2026 defendia a manutenção;
  - em 2028 três dos quatro votos da maioria já terão saído, e a direção depende de quem for nomeado.
- **C. Diligência ou adiamento (10–25%):** o caso já foi convertido em diligência uma vez (RD 600, 15/12/2025) e teve vista na RD 603.
- **Evidência:** RD 600, 603, 605, 616 e 619 (ANTAQ), com links no minuto em `consulta.py trecho`. O n é de **1 processo**: daí faixas largas.
- **Impacto:** os usuários do terminal pagam preço livre (cenário A) ou com teto (cenário B), o que afeta o custo logístico de fertilizantes e minérios.
- **Ação:**
  - acompanhar a pauta e a consulta pública;
  - preparar memorial e sustentação oral;
  - monitorar as sabatinas das três cadeiras.
- **O que invalida esta leitura:**
  - nomeação de diretores com histórico pró-regulação tarifária;
  - um acórdão do TCU sobre preço-teto em arrendamentos;
  - um estudo da SRG concluindo que falta concorrência;
  - uma liminar judicial.

## Passo 5: gatilhos monitorados (data → efeito)

| Gatilho | Fonte pública | Data/sinal | Efeito na árvore | Onde já existe |
|---|---|---|---|---|
| Fim de mandato / vacância | DOU, Senado, `mandatos.json` | `fim_legal` (Alber 13/12/2026) | recalcula a matriz com a composição nova | `radar.py` (sinal 2, 180 dias) |
| Indicação / sabatina | Senado | mensagem presidencial | cenário condicionado ao nome | `senado_indicacoes.py` |
| Acórdão do TCU | pesquisa de jurisprudência do TCU | data da sessão | pode forçar revisão (ex.: Acórdão 148/2024 no contrato 24/2002) | falta coletor |
| Liminar judicial | consulta processual pública | decisão | suspende ou inverte o cenário | falta |
| Consulta pública | site da agência | abertura e fim | antecede norma; a janela é de manifestação | `consultas.json` (radar, sinal 4) |
| Retorno de vista | pauta publicada | prazo regimental | ramo «vista» vira «decide» | `pautas.py`, `retiradas.py` |
| Pauta publicada | gov.br | cerca de 5 dias antes | ativa o alerta pré-pauta | `alerta_pauta.py` |

**A construir:**
- `data/<ag>/gatilhos.json`, com os campos `{processo, tipo, data_prevista, fonte_url, efeito, cenario_id, status}`;
- um verificador semanal dentro do Radar.

## Passo 6: backtest e calibração

**O que `previsao.py` já faz:**
- prior de 97% de acompanhar o relator, com peso 10 (Laplace/Beta);
- treino com itens até 2024 e teste em 2025–26;
- regra «unânime se P > 0,5».

**Acerto atual** (ANTAQ, temas de arrendamento): **300/312 = 96%**. Atenção: a taxa de base de unanimidade também fica perto disso. Um modelo ingênuo que diga «sempre unânime» acerta quase o mesmo. O número mostra que **não erramos**; não mostra que agregamos informação.

**Como evoluir:**
1. **Brier score** (Brier, 1950) sobre as probabilidades, não sobre o acerto binário, comparado com o Brier da taxa de base. Publicar o *skill score* = 1 − Brier_modelo/Brier_base.
2. **Curva de calibração (reliability diagram):** dos cenários marcados como 70–90%, quantos aconteceram? Publicar por faixa e com o n de cada faixa.
3. **Livro de previsões** (`data/previsoes/registro.jsonl`):
   - cada cenário fica gravado com data, faixa e evidência **antes** do desfecho e não é editável;
   - depois do desfecho, recebe `resultado` e `acertou`.
   - É a prática dos torneios de previsão (Tetlock & Gardner, *Superforecasting*; Good Judgment Project): atualizar em passos pequenos e registrar tudo.
4. **Alvos difíceis:** prever *divergência*, *vista* e *retirada*, onde a taxa de base é baixa e há valor real. Também vale testar modelos de ponto ideal e de concordância entre pares, como os usados para colegiados (Martin & Quinn, 2002, Supremo dos EUA; Katz, Bommarito & Blackman, 2017; no Brasil, estudos sobre o STF).
5. **Publicação:** página trimestral de «placar de calibração» por agência, com n, Brier, skill e curva. Entra no bloco de cobertura e nos demos com números agregados, sem processo de cliente.

## Cuidados

- **Só fonte pública:** vídeos, atas, pautas, DOU, Senado, TCU, tribunais.
- Nada de informação privilegiada, contato informal com diretor ou assessor, nem documento sigiloso. Os itens sigilosos ficam fora.
- As ações sugeridas no bloco de cenário são **apenas por canais formais**: memorial, sustentação oral, contribuição em consulta pública, pedido de audiência registrado na agenda pública.
- Previsão sobre processo de cliente é **confidencial** e passa pelo agente `auditor-previsao`. Não entra em material de divulgação.
- Sem rótulos pessoais: só contagens e argumentos.

## Reaproveitamento, construção, custo e prazo

**Reaproveita:**
- `previsao.py`: taxa com prior, colegiado atual, backtest;
- `mapa_tema.py`: matriz por regex, trecho, link;
- `consulta.py`: `perfil`, `tema`, `microtema`, `precedentes`, `relator`, `tramitacao`, `mandatos`, `ficha`;
- `radar.py`: agenda, retiradas, sucessão em 180 dias, prazos, consultas;
- `retiradas.py`, `prazos.py`, `similares.py`, `alerta_pauta.py`;
- `mandatos.json` e `cadeiras.json`.

**Falta construir:**

| Item | Arquivo | Esforço |
|---|---|---|
| Rótulo das três camadas nos geradores | `design.py` + geradores | 1 dia |
| Matriz com estabilidade (Wilson, mudança em 12 meses) | `pipeline/matriz_votos.py` | 2–3 dias |
| Campos `segue_area_tecnica`, `area_tecnica`, `trecho_area_tecnica` | `prompt_analise.txt`, `validar.py`, `05_indexar.py` (coluna em `votos`/`itens`) | 1 dia + reanálise gradual (custo de tokens nos lotes) |
| Composição em data futura | `pipeline/calendario_mandatos.py` | 1–2 dias |
| Árvore e bloco de cenário | `pipeline/cenarios.py` → `data/<ag>/cenarios/*.json` | 3–4 dias |
| Gatilhos (TCU, liminar) | `data/<ag>/gatilhos.json`, `pipeline/gatilhos.py`, no Radar | 3–5 dias |
| Livro de previsões, Brier e calibração | `data/previsoes/registro.jsonl`, `pipeline/calibracao.py` | 2–3 dias |

**Prazo total:** de 3 a 4 semanas de trabalho de uma pessoa com o chat.
- A **primeira entrega útil** (passos 1, 2 e 3) sai em cerca de 1 semana.
- A **calibração** só fica estatisticamente útil depois de 6 a 12 meses de registro, porque precisa de dezenas de cenários resolvidos.
- **Custo extra:** os tokens da reanálise para `segue_area_tecnica`. A recomendação é começar só pelas reuniões novas e pelos temas dos clientes.

## Referências de método
- Brier, G. W. (1950). *Verification of forecasts expressed in terms of probability*. Monthly Weather Review.
- Tetlock, P. & Gardner, D. (2015). *Superforecasting*; Good Judgment Project.
- Martin, A. & Quinn, K. (2002). *Dynamic Ideal Point Estimation via MCMC for the U.S. Supreme Court*. Political Analysis.
- Katz, D. M., Bommarito, M. & Blackman, J. (2017). *A general approach for predicting the behavior of the Supreme Court of the United States*. PLOS ONE.
- Árvores de decisão e cenários: Schoemaker (1995), *Scenario Planning*, Sloan Management Review.
