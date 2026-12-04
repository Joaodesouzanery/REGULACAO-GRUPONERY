# Rotina de sábado de manhã (Mac → GitHub → chat)

O agendamento roda sozinho todo **sábado às 08:00**, se o Mac estiver ligado. Para instalar ou atualizar o agendamento, uma vez:
```bash
cd ~/REGULACAO-GRUPONERY && git pull && bash pipeline/instalar_agendamento_mac.sh
```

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

## 4. Primeiro sábado do mês: Diário Oficial e mandatos (12 agências)
```bash
cd ~/REGULACAO-GRUPONERY && git pull --no-edit && python3 pipeline/baixar_dou_mac.py --todas --dias 35 && git add data && git commit -m "DOU mandatos $(date +%d/%m)" && git pull --no-edit && git push
```
(`--todas` cobre as 12 agências de uma vez; `--dias 35` cobre o mês com folga; o log em `data/fontes_dou/log_execucao.jsonl` diz o que foi baixado e o que ficou sem edição. Ver `docs/BAIXAR_DOU_NO_MAC.md`.)
Depois, no chat: **«mandei o DOU»**. Eu aplico os atos (`ato_dou`) nos `mandatos.json`, regero `documentos/agencias/diretorias_hoje.md` com os fins de mandato e as vagas, e atualizo o sinal de sucessão do Radar.

## O que cada passo destrava

| Passo | Destrava |
|---|---|
| 1 | Radar semanal, alerta pré-pauta e fato urgente. Pauta e calendário da ANTT e consultas públicas só abrem no Mac. |
| 2 | Análise da ANP, ANA e ANAC, depois da lista histórica de diretores. |
| 3 | Reuniões recentes da ANEEL no dossiê da Axia. |
| 4 | Mandatos conferidos no DOU e o sinal 2 do Radar (sucessão). |
