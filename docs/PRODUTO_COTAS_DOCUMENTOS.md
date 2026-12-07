# Produtos de cada cota IRIS, fluxo e cronograma (07/12/2026)

Fonte dos produtos por semana: `pipeline/proposta_pacotes_docx.py` (SEMANAS e DOCS). **Cotas (decisão do usuário, 06/12): sem Apoiador.** Bronze 5 processos e 3 agências · Prata 10 e 6 · Ouro 15 e 8 (+ estaduais, dentro das 8, ex.: ARTESP) · Platinum 25 e 10 (+ estaduais).
Preços e composição de custo **não são reafirmados aqui**: o gerador do docx ainda carrega valores antigos; só valem os que o usuário confirmar. Onde a distribuição por cota não foi dita pelo usuário, está marcado **a confirmar**.

## 1. Matriz documento × cota
| Documento | Gerador | Estado | Bronze | Prata | Ouro | Platinum |
|---|---|---|---|---|---|---|
| Diretoria e mandatos (5 cadeiras) | `relatorio_diretoria.py` | pronto | 1×/mês | 1×/mês | 1×/mês | 1×/mês |
| Raio-X dos processos (1 página por processo) | `monitoramento.py raio_x` | pronto | 5 processos | 10 | 15 | 25 |
| Temas mais votados do mês | `temas_mes.py` | pronto | sim | sim | sim | sim |
| Agenda e inteligência comparativa | `agenda_comparativa.py` | pronto | sim | sim | sim | sim |
| Decisões do tema | `pacote_votos.py` / tema | a portar (design.py) | sim | sim | a confirmar | a confirmar |
| Calendário | `radar.py` / calendário | pronto | sim | sim | sim | sim |
| Radar de Previsibilidade (4 sinais) | `radar.py` | **a portar** (1 → 7 páginas) | add-on | semanal | semanal | semanal |
| Alerta pré-pauta | `alerta_pauta.py` | a portar (Diretor-Geral primeiro) | não | quando ocorre | quando ocorre | quando ocorre |
| Agências estaduais (DOE, pautas, atas; sem voto por diretor) | a criar | a criar | não | não | sim | sim |
| Boletim mensal (5 perguntas) | `boletim.py` | pronto | add-on | add-on | sim | sim |
| Monitoramento em 8 blocos | `monitor_8blocos.py` | a portar | não | não | não | sim (semana 1) |
| Fato urgente (1 página) | skill fato-urgente | pronto (manual) | add-on | add-on | add-on | quando ocorre |
| Mapeamento inicial de processo | `monitoramento.py` | pronto | add-on | add-on | add-on | add-on |
| Dossiê de entidade (avulso) | `dossie_entidade.py` | pronto | avulso | avulso | avulso | avulso |
| Demonstrativo de Inteligência Regulatória (abordagem, fora das cotas) | `demonstrativo.py` (`/demo`) | **pronto** | — | — | — | — |

## 2. Fluxograma mensal
```mermaid
flowchart LR
  A[Adesão e lista de processos] --> B[Sábado: coleta no Mac<br/>vídeos + DOU]
  B --> C[Nuvem: indexa e analisa<br/>reuniões novas]
  C --> D[Documentos da semana<br/>geradores]
  D --> E[Conferência: 3 conferentes<br/>+ auditor + final]
  E --> F[Entrega ao cliente]
  F --> G[Alerta no dia da pauta<br/>e fato urgente]
  G --> H[Dia 1: checagem de mandatos<br/>e boletim]
  H --> B
```

## 3. Cronograma de um cliente de cada cota (documentos por semana)

**Bronze**
- Semana 1: Diretoria e mandatos + Raio-X dos processos
- Semana 2: Temas mais votados + atualização dos Raio-X
- Semana 3: Agenda e inteligência comparativa
- Semana 4: Decisões do tema + Calendário + Raio-X

**Prata**
- Semana 1: Radar + Diretoria e mandatos + Raio-X
- Semana 2: Radar + Temas mais votados + Raio-X
- Semana 3: Radar + Agenda e inteligência comparativa
- Semana 4: Radar + Decisões do tema + Calendário

**Ouro**
- Semana 1: Radar + Diretoria e mandatos + Raio-X
- Semana 2: Radar + Temas mais votados + Agenda e inteligência comparativa
- Semana 3: Radar + Raio-X
- Semana 4: Radar + Calendário + Agências estaduais
- Mensal: Boletim mensal (5 perguntas)

**Platinum**
- Semana 1: Radar + Diretoria e mandatos + Monitoramento em 8 blocos
- Semana 2: Radar + Temas mais votados + Agenda e inteligência comparativa
- Semana 3: Radar + Raio-X
- Semana 4: Radar + Calendário + Agências estaduais
- Mensal: Boletim mensal (5 perguntas)

## 4. Cenários de 2 e de 4 clientes (documentos entregues por semana)
Conta cada item «+» das semanas acima como um documento; o boletim entra no mês.
| Cenário | Sem. 1 | Sem. 2 | Sem. 3 | Sem. 4 | Boletim no mês | Total no mês |
|---|---:|---:|---:|---:|---:|---:|
| 2 clientes: Bronze + Ouro | 5 | 5 | 3 | 6 | 1 | 20 |
| 4 clientes: Bronze + Prata + Ouro + Platinum | 11 | 11 | 7 | 12 | 2 | 43 |

**Leitura:** o gargalo é a conferência (cada documento passa por 3 conferentes, auditor de falas e conferente final) e o sábado do Mac (coleta + DOU). Com 4 clientes a semana 1 e a 2 concentram o pico; sugestão: conferir em lote por agência (ANEEL, ANP, ANTAQ…) e não por cliente, já que as agências repetem entre clientes. Tokens por documento: medir no próximo pacote conferido (o último pacote da Axia deu ~1 M de tokens de conferência para 7 PDFs, a confirmar). Preço e margem só depois que o usuário confirmar a tabela.

## 5. O que falta construir para o catálogo ficar completo
Radar em 7 páginas · Alerta pré-pauta (Diretor-Geral primeiro) · Decisões do tema e Monitoramento em 8 blocos em `design.py` · Agências estaduais (ARTESP: só 7 mandatos, sem coleta) · migrar o rótulo antigo «favorável/desfavorável» (`relatorio_nery.py`, `demo_empresa.py`, `monitoramento.py` modo agenda).
