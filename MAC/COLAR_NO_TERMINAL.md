# Comandos para colar no Terminal do Mac

Cole **um bloco por vez** (cada bloco é uma linha só, sem senha). Funciona em zsh e bash. Ordem: **0 → 1 → 2 → escreva «mandei» no chat.**

## TEXTOS) Vídeos bloqueados: copiar pelo navegador, sem espera
Feche antes a janela que está «Dormindo 3h» (Ctrl+C). O script abre cada vídeo; no YouTube clique em **«...mais» → «Mostrar transcrição»**, selecione o texto do painel do começo ao fim, **Cmd+C**, volte ao Terminal e aperte Enter.
```bash
cd ~/REGULACAO-GRUPONERY ; git merge --abort 2>/dev/null ; git add -A ; git commit -qm "Mac: salva coleta local" ; git pull --no-edit -X theirs ; python3 pipeline/colar_transcricao.py
```

## ÚNICO) Traz tudo o que falta, de todas as agências (22/12/2026)
Cole só este bloco. A senha da INLABS é pedida **uma vez, logo no começo**; depois pode deixar o Mac ligado e na tomada. Se parar no meio, cole de novo: ele continua do que falta. A transcrição de áudio para depois de 10 h; o resto fica para a próxima vez.
```bash
cd ~/REGULACAO-GRUPONERY ; git config http.version HTTP/1.1 ; git merge --abort 2>/dev/null ; git add -A ; git commit -qm "Mac: salva coleta local" ; for i in 1 2 3 4 5; do git fetch origin claude/antt-directors-speeches-analysis-93r9hi && break; sleep 10; done ; git merge -X theirs --no-edit origin/claude/antt-directors-speeches-analysis-93r9hi && caffeinate -i bash pipeline/mac_tudo.sh
```
No fim aparece um RESUMO. Escreva «mandei» no chat. Os blocos abaixo só servem para rodar uma parte isolada.

## FOTOS) Retratos oficiais em alta (depois que o bloco ÚNICO terminar; 1 minuto)
```bash
cd ~/REGULACAO-GRUPONERY ; git pull --no-edit ; python3 pipeline/fotos_mac.py ; git add data ; git commit -m "Mac: fotos oficiais" ; git pull --no-edit ; git push
```

## 0) Destrava o Mac (cole uma vez; também se aparecer «PUSH FALHOU» ou «rejected»)
Guarda o que está só no seu Mac, funde com o GitHub (em conflito de dados vale o GitHub) e empurra. Traz de volta os scripts novos.
```bash
cd ~/REGULACAO-GRUPONERY && (git merge --abort 2>/dev/null; git rebase --abort 2>/dev/null; true) && git add -A && (git commit -qm "Mac: salva coleta local" || true) && git fetch origin && git merge -X theirs --no-edit origin/claude/antt-directors-speeches-analysis-93r9hi && git push origin HEAD && git log --oneline -1
```
Deve terminar mostrando uma linha de commit. Se der erro, mande o texto vermelho no chat.

## 1) Coleta rápida das 12 agências (últimos 60 vídeos de cada canal, só o que falta)
```bash
cd ~/REGULACAO-GRUPONERY && caffeinate -i bash pipeline/coletar_todas.sh --rapido
```
Cada lote sobe sozinho ao GitHub (`-> enviado ao GitHub`). Se aparecer `PUSH FALHOU`, ao final cole o bloco 0 de novo.

## 2) DOU completo (INLABS): mede a retenção e baixa os últimos 35 dias das 12 agências
```bash
cd ~/REGULACAO-GRUPONERY && git config http.version HTTP/1.1 && caffeinate -i python3 pipeline/baixar_dou_mac.py --todas --dias 35 --com-periodos --periodos-desde 2026-01-01 --com-teste
```

Quando terminar, envie:

```bash
cd ~/REGULACAO-GRUPONERY && git add data && git commit -qm "DOU: atos novos" ; for i in 1 2 3 4; do git pull --no-rebase --no-edit && git push origin HEAD && break; sleep 10; done
```
**Onde digitar a senha:** só quando o próprio script perguntar. Vai aparecer `E-mail da INLABS:` (digite e Enter) e `Senha (não aparece enquanto digita; Enter ao terminar):` (digite e Enter; o cursor não anda, é normal). São 3 tentativas; a senha só fica na memória e é pedida uma única vez. **Nunca digite a senha fora dessas perguntas**: no zsh vira comando e dá `not an identifier`. Se o login falhar 3 vezes, confira e-mail e senha entrando em https://inlabs.in.gov.br.

## 3) (opcional) O que ficou sem legenda, para o Whisper
```bash
cd ~/REGULACAO-GRUPONERY && python3 pipeline/cobertura.py | head -80
```

Depois de rodar 0, 1 e 2, avise no chat: **«mandei»**. A nuvem faz o pull, reindexa, confere a completude e analisa o que falta (primeiro as reuniões de 17/11/2026 em diante).

Mais detalhes: `docs/BAIXAR_DOU_NO_MAC.md`, `docs/MAC_COMANDOS.md`, `docs/SABADO.md`.

## 4) Links do DOU: achar o link certo e conferir (provas dos mandatos)
Os links «pesquisa.in.gov.br/imprensa/…» (visualizador antigo) dão «página não encontrada». O comando abaixo primeiro **resolve** o link novo de cada ato citado (in.gov.br/web/dou/-/…, pela busca oficial) e depois confere nome e data na página. Leva ~15 a 25 min.
Abre cada link de `documentos/agencias/provas_mandatos.csv` e confere nome e data na página. Só leitura de páginas públicas, sem senha.
```bash
cd ~/REGULACAO-GRUPONERY && git add -A && git commit -qm "Mac: salva local" ; git fetch origin && git merge -X theirs --no-edit origin/claude/antt-directors-speeches-analysis-93r9hi && python3 pipeline/dou_resolver_mac.py && python3 pipeline/provas_mandatos.py && python3 pipeline/dou_links_mac.py && git add data/fontes_dou documentos/agencias && git commit -qm "DOU: conferência dos links dos mandatos" ; git fetch origin && git merge -X theirs --no-edit origin/claude/antt-directors-speeches-analysis-93r9hi && git push origin HEAD
```

## 5) Concessões (páginas oficiais da ANTT e ANTAQ; sem senha)
```bash
cd ~/REGULACAO-GRUPONERY && git add -A && git commit -qm "Mac: salva local" ; git fetch origin && git merge -X theirs --no-edit origin/claude/antt-directors-speeches-analysis-93r9hi && test -f pipeline/concessoes_mac.py && python3 pipeline/concessoes_mac.py && git add data/concessoes && git commit -qm "Concessões: páginas oficiais do Mac" ; git push origin HEAD
```

## 6) Mandatos: confere no DOU TODOS os que faltam, de uma vez (sem senha; ~126 pessoas, ~5 min)
```bash
cd ~/REGULACAO-GRUPONERY && git add -A && git commit -qm "Mac: salva local" ; git fetch origin && git merge -X theirs --no-edit origin/claude/antt-directors-speeches-analysis-93r9hi && caffeinate -i python3 pipeline/mandatos_mac.py && git add data/fontes_dou documentos/agencias && git commit -qm "Mandatos: atos do DOU conferidos no Mac" ; git push origin HEAD
```

## 7) NORMAS das agências (DOU Seção 1, INLABS): resoluções, deliberações, portarias normativas e consultas públicas
Mede quanto tempo a INLABS guarda e baixa as normas de toda a janela disponível (de 2018 em diante, se a retenção permitir). Pede e-mail e senha da INLABS no Terminal.
```bash
cd ~/REGULACAO-GRUPONERY ; git pull --no-rebase --no-edit ; caffeinate -i python3 pipeline/baixar_dou_mac.py --normas --todas --com-teste --de 2018-01-01 && git add data/normas && git commit -m "Normas DOU" && git pull --no-edit && git push
```
Depois, toda semana (janela curta):
```bash
cd ~/REGULACAO-GRUPONERY ; git pull --no-rebase --no-edit ; python3 pipeline/baixar_dou_mac.py --normas --todas --dias 14 && git add data/normas && git commit -m "Normas DOU (semana)" && git pull --no-edit && git push
```

## 8) Whisper das 4 reuniões de 2026 sem legenda
```bash
cd ~/REGULACAO-GRUPONERY ; git pull --no-rebase --no-edit ; caffeinate -i bash pipeline/whisper_mac.sh 6A8-zT0Sipw && caffeinate -i bash pipeline/whisper_mac.sh --agencia aneel vgBMssq2VXk BZXASlI3HQ8 && caffeinate -i bash pipeline/whisper_mac.sh --agencia anp s8KIUTdq0o8
```

## 9. Atas e pautas de 2026 que a nuvem não abre (ANTT, ANEEL, ANAC, ANATEL, ANA, ANS, ANTAQ)
Só leitura pública, sem senha. Leva alguns minutos (pausa entre pedidos para não ser bloqueado).
```bash
cd ~/REGULACAO-GRUPONERY ; git pull --no-rebase --no-edit ; python3 pipeline/atas_mac.py && git add data/atas_mac && git commit -m "Atas 2026: Mac" && git push
```
