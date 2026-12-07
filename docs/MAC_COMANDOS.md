# Comandos do Mac (copiar e colar, um bloco por vez)

> **Comandos atuais para colar: `MAC/COLAR_NO_TERMINAL.md`** (a senha do DOU é pedida pelo próprio script; não use `read`/`export`).

Abra o Terminal e entre na pasta do projeto:
```bash
cd ~/REGULACAO-GRUPONERY
```
Garanta o branch certo e o código mais novo:
```bash
git checkout claude/antt-directors-speeches-analysis-93r9hi && git pull --no-rebase -X theirs --no-edit
```
Se o pull reclamar de «unmerged files» ou «merge»:
```bash
git merge --abort; git rebase --abort; git fetch origin && git merge -X theirs origin/claude/antt-directors-speeches-analysis-93r9hi -m sincroniza
```

## Whisper (vídeos sem legenda) — deixe o Mac ligado
Não precisa de ffmpeg (o áudio vem em m4a e o Whisper decodifica sozinho). Rode **depois** que a coleta terminar (as duas mexem no git). Se aparecer «ffmpeg não encontrado», faltou o `git pull`.
ANTT (as 4 reuniões de diretoria sem texto):
```bash
caffeinate -i bash pipeline/whisper_mac.sh
```
ANM (vídeos sem legenda da ANM):
```bash
caffeinate -i bash pipeline/whisper_mac.sh --agencia anm
```
Cada vídeo transcrito é enviado sozinho ao GitHub. Se aparecer «PUSH FALHOU», rode:
```bash
git push
```

## Coleta de vídeos novos (legendas)
```bash
caffeinate -i bash pipeline/coletar_tudo_e_enviar.sh
```
```bash
caffeinate -i bash pipeline/coletar_tudo_e_enviar.sh anm PLoP8nQ7f1EABonZ_nYkKU9xsGx6L6PjY8
```
```bash
caffeinate -i bash pipeline/coletar_tudo_e_enviar.sh antaq @ANTAQ_oficial
```

## Conferir se subiu
```bash
git status && git log -3 --oneline && git push
```
Se `git log` mostrar commits seus que não estão no GitHub, o `git push` envia.

## DOU (posses) — uma vez, com cadastro gratuito em https://inlabs.in.gov.br
```bash
export INLABS_EMAIL='seu@email'; read -rs INLABS_SENHA; export INLABS_SENHA
```
```bash
git pull --no-edit && python3 pipeline/baixar_dou_mac.py --todas && git add data && git commit -m "DOU: atos novos e log" && git pull --no-edit && git push
```
O script varre por agência (todas, últimos 14 dias, DO2 e DO2E) e grava um log; como ler o log, o teste de retenção (`--teste`) e as opções: `docs/BAIXAR_DOU_NO_MAC.md`.
