# Rotina de sábado de manhã (Mac → GitHub → chat)

> **Comandos atuais para colar: `MAC/COLAR_NO_TERMINAL.md`** (a senha do DOU é pedida pelo próprio script; não use `read`/`export`).

O agendamento roda sozinho todo **sábado às 08:00**, se o Mac estiver ligado. Para instalar ou atualizar o agendamento, uma vez:
```bash
cd ~/REGULACAO-GRUPONERY && git pull && bash pipeline/instalar_agendamento_mac.sh
```

## Semana de trabalho (18/12/2026)
**Sábado** coleta no Mac (`monitorar.sh`: pautas, consultas e vídeos novos das 12 agências) e, no chat, «rodei o sábado» → análise das reuniões novas, `quadro_agencias.py`, `pendencias.py`. **Domingo** produção dos documentos da semana de cada cliente. **Segunda** conferência leve (`auditar_falas`, auditor, conferente final) e envio dos documentos da semana 1. **Terça a sexta** entregas por cliente e alertas pré-pauta no dia. Quem recebe o quê em cada semana: `docs/PLANOS_E_DOCUMENTOS.md` (gerado por `pipeline/tabela_planos.py`). O `coletar_todas.sh` cobre ANTT, ANM, ANTAQ, ANEEL, ANP, ANA, ANAC, ANATEL, ANVISA, ANS, ANPD e ANCINE.

## 1. Toda semana: só o que é novo (agências já completas)
```bash
cd ~/REGULACAO-GRUPONERY && git pull && caffeinate -i bash pipeline/monitorar.sh
```
O `monitorar.sh` faz três coisas e envia tudo ao GitHub:
- baixa pautas, calendários e consultas públicas;
- lista só os vídeos recentes de cada canal (ANTT, ANM, ANTAQ, ANEEL, ANP, ANA e ANAC);
- baixa as legendas novas.

Depois, no chat, escreva **«rodei o sábado»**. Eu analiso só os vídeos novos de diretoria. Clipe de reunião já analisada é ignorado, e agência sem vídeo novo é pulada. Em seguida rodo o Radar de cada cliente e aviso se houver fato urgente.

## 2. Uma vez: agências novas, tudo de 2018 para cá
```bash
cd ~/REGULACAO-GRUPONERY && git pull && caffeinate -i bash pipeline/coletar_tudo_e_enviar.sh anp @ANPgovbr --total --desde 2018
```
```bash
caffeinate -i bash pipeline/coletar_tudo_e_enviar.sh ana @anagovbr --total --desde 2018
```
```bash
caffeinate -i bash pipeline/coletar_tudo_e_enviar.sh anac @OficialANAC --total --desde 2018
```
Hoje já estão quase completas. Vídeos de diretoria de 2018 em diante:

| Agência | Vídeos | Com texto |
|---|---|---|
| ANP | 245 | 239 |
| ANA | 166 | 160 |
| ANAC | 203 | 191 |

A rodada acima pega o que falta. Os que ficarem sem legenda vão para o Whisper.

ANATEL, ANVISA, ANS, ANPD e ANCINE entram assim que você mandar o @ do canal de cada uma no YouTube.

## 3. Whisper (vídeos sem legenda)
```bash
cd ~/REGULACAO-GRUPONERY && git pull && caffeinate -i bash pipeline/whisper_mac.sh aneel 0Vnh3I6Avcc RAkv2BTFm1k BZXASlI3HQ8
```

## 4. Dia 1 (ou primeiro sábado do mês): Diário Oficial e mandatos (12 agências)
```bash
cd ~/REGULACAO-GRUPONERY && git pull --no-edit && python3 pipeline/baixar_dou_mac.py --todas --dias 35 && git add data && git commit -m "DOU mandatos $(date +%d/%m)" && git pull --no-edit && git push
```
(`--todas` cobre as 12 agências de uma vez; `--dias 35` cobre o mês com folga; o log em `data/fontes_dou/log_execucao.jsonl` diz o que foi baixado e o que ficou sem edição. Ver `docs/BAIXAR_DOU_NO_MAC.md`.)
Depois, no chat: **«mandei o DOU»**. Eu aplico os atos (`ato_dou`) nos `mandatos.json`, regero `documentos/agencias/diretorias_hoje.md` com os fins de mandato e as vagas, e atualizo o sinal de sucessão do Radar.

É o DOU **do mês anterior** (`DO2` + `DO2E`): fonte principal da checagem do dia 1. Rode no dia 1; se o Mac não estiver à mão, no primeiro sábado. Até o DOU chegar, a checagem do dia 1 segue com Senado e gov.br e deixa «ato a confirmar» onde falta ato (docs/checagem_mensal.md). As credenciais da INLABS ficam só nas variáveis de ambiente do Terminal (`docs/BAIXAR_DOU_NO_MAC.md`).

## 4b. Toda semana (opcional, manual): conferência do DOU de 14 dias
```bash
cd ~/REGULACAO-GRUPONERY && git pull --no-edit && python3 pipeline/baixar_dou_mac.py --todas --dias 14 && git add data && git commit -m "DOU semanal $(date +%d/%m)" && git pull --no-edit && git push
```
Não está no `monitorar.sh` nem no agendamento: **sem automação por enquanto**. É só conferência: a fonte principal da semana é o Senado, que a nuvem lê sozinha (`python3 pipeline/senado_indicacoes.py --atualizar` → `data/sabatinas.json`, alimenta o bloco «Sucessão» do Radar e o bloco «Diretoria» do Panorama). A janela de 14 dias se sobrepõe de uma semana para a outra; se a retenção da INLABS for curta (ainda não medida: `python3 pipeline/baixar_dou_mac.py --teste`), esta rodada semanal evita buraco. No chat, depois: **«mandei o DOU»**.

**Sem ato no DOU:** o mandato fica com `ato_dou` null, `ato_status` `nao_localizado`, `fonte_alternativa` e `verificar`; o documento do cliente escreve «ato a confirmar». Nunca se inventa data, ato ou número.

## O que cada passo destrava

| Passo | Destrava |
|---|---|
| 1 | Radar semanal, alerta pré-pauta e fato urgente. Pauta e calendário da ANTT e consultas públicas só abrem no Mac. |
| 2 | Análise da ANP, ANA e ANAC, depois da lista histórica de diretores. |
| 3 | Reuniões recentes da ANEEL no dossiê da Axia. |
| 4 | Mandatos conferidos no DOU (mês anterior) e o sinal 2 do Radar (sucessão); fecha vacâncias, substitutos e `cadeiras.json`. |
| 4b | Conferência semanal do DOU (14 dias) sobre o que o Senado já mostrou; data da última conferência nos documentos. |
