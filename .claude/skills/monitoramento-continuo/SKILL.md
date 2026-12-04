---
name: monitoramento-continuo
description: Produto de Monitoramento Contínuo (Radar de Previsibilidade) por cliente — config em data/radar/<slug>.json, Radar semanal com pipeline/radar.py, alertas no mesmo dia, e-mails automáticos para joaodsouzanery@gmail.com e neryadministrativo@gmail.com pelas tarefas agendadas. Use ao ativar cliente novo, quando a tarefa agendada disparar, ou quando pedirem «radar», «monitoramento», «alerta».
---
# Monitoramento contínuo (Radar)
## Ativar um cliente (1 dia)
1. Perguntar a marca (skill marca-relatorio).
2. Criar `data/radar/<slug>.json` (só dado público): nome, marca, agências, regex de temas e de empresas por agência, nºs de processo públicos, e-mails internos. Processos sigilosos ou estratégia do cliente ficam em `clientes/` (fora do git), nunca aqui.
3. Rodar `python3 pipeline/radar.py <slug>` e conferir (auditor-respostas + conferente-final).

## Rotina automática
- **Mac (seg e qui 09:00, `instalar_agendamento_mac.sh`)**: `monitorar.sh` = `pautas_mac.py` (calendário, pautas e consultas em bruto) + `coletar_todas.sh` (vídeos novos) → GitHub.
- **Nuvem, sexta (tarefa agendada «Radar semanal»)**:
  1. `git pull`; extrair dos brutos novos (`data/<ag>/brutos/<data>/`) o `calendario.json`, `pautas/<n>.json` e `consultas.json` (ler PDFs/HTML; só dado oficial, com fonte).
  2. Analisar só reuniões novas (`.md` sem `.analise.json`) com analista-reuniao em **Sonnet**; validar; indexar.
  3. Para cada `data/radar/*.json`: `python3 pipeline/radar.py <slug>`; conferir; mandar e-mail (conector Gmail) para os dois endereços com o resumo `.md` no corpo e o PDF descrito/anexado.
  4. Commit e push (o PDF fica em `clientes/`, fora do git).
- **Nuvem, dias úteis 18h (tarefa «Alerta diário»)**: `git pull`; extrair brutos novos; `python3 pipeline/radar.py <slug> --novidades` (código 3 = sem novidade → não manda nada); se houver alerta, e-mail curto com os alertas.
## Sucessão de diretoria (bloco 2 do Radar) e Diretoria (bloco 4 do Panorama): fonte e cadência
| Cadência | Fonte principal | Conferência | Quem roda |
|---|---|---|---|
| Semanal (sexta, antes do `radar.py`) | `python3 pipeline/senado_indicacoes.py --atualizar` → `data/sabatinas.json` (lido pelo `radar.py`) | DOU dos últimos 7–14 dias, `baixar_dou_mac.py --dias 14` (Mac, manual, **sem automação ainda**) | Senado: nuvem. DOU: usuário no Mac |
| Dia 1 (checagem mensal) | DOU do mês anterior (`DO2` + `DO2E`) | gov.br da agência + Senado | skill `checagem-mensal` |
Sem ato lido: `ato_dou` null, `ato_status` `nao_localizado`, `fonte_alternativa`, `verificar`; o documento escreve «ato a confirmar», nunca um ato ou data inventados. O Radar e o boletim repetem a situação da diretoria com a **data da última conferência** (`dou_conferido`; para a sabatina, a data do último `--atualizar`). Hoje esse selo ainda não é impresso por `radar.py` nem por `boletim.py` (pendência em `docs/CONTINUAR.md`). Fontes bloqueadas da nuvem: in.gov.br, INLABS, Planalto, DOE-SP, ARTESP, ALESP.

## Limites
- O alerta diário usa pauta, calendário, mandatos e a base atual; a leitura do vídeo novo entra na sexta.
- Só fatos com fonte; nunca hipótese de motivo para retirada (skill previsibilidade-regulatoria).
- O envio ao cliente final passa pelo usuário.

## Conferência semanal rápida (só o que é novo)
Com os canais já baixados por inteiro (ANTT, ANM, ANTAQ, ANEEL; ANP/ANA/ANAC em seguida), a rodada semanal é curta:
1. Mac: `coletar_todas.sh` no modo rápido (padrão) só lista o topo do canal e baixa vídeos novos; `--total` só no dia 1.
2. Nuvem: `git pull` → fila = transcrições **de diretoria** sem `.analise.json` **e cuja data ainda não está na base** (vídeo «Item N» de reunião já analisada inteira é duplicata: não analisar). Ex.: 29/11/2026, 339 novos da ANEEL → só 15 entraram.
3. Agência sem vídeo novo é pulada (sem reindexar, sem conferência). Conferência cega só sobre o lote novo.
4. Eventos novos passam antes pela `triagem-eventos`.
