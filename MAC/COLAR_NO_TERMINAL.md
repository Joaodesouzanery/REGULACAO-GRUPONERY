# Comandos para colar no Terminal do Mac

Cole **um bloco por vez** (cada bloco é uma linha só). Nenhum comando leva senha. Funciona em zsh e bash.

## 1) Coleta rápida das 12 agências (últimos 60 vídeos de cada canal, só o que falta)
```bash
cd ~/REGULACAO-GRUPONERY && git pull --no-edit && caffeinate -i bash pipeline/coletar_todas.sh --rapido ; git add data && git commit -m "Coleta rápida das agências" ; git pull --no-edit && git push
```

## 2) DOU completo (INLABS): mede a retenção e baixa os últimos 35 dias das 12 agências
```bash
cd ~/REGULACAO-GRUPONERY && git pull --no-edit && python3 pipeline/baixar_dou_mac.py --teste && python3 pipeline/baixar_dou_mac.py --todas --dias 35 ; git add data && git commit -m "DOU: atos novos e log" ; git pull --no-edit && git push
```
**Onde digitar a senha:** o próprio script pergunta no Terminal. Vai aparecer `E-mail da INLABS:` (digite e Enter) e `Senha (não aparece enquanto digita; Enter ao terminar):` (digite e Enter; o cursor não anda, é normal). Ela só fica na memória durante a execução e é reaproveitada nas duas etapas do bloco. **Não digite a senha no prompt do Terminal fora dessas perguntas** (foi isso que causou o erro `not an identifier` no zsh).

## 3) (opcional) O que ficou sem legenda, para o Whisper
```bash
cd ~/REGULACAO-GRUPONERY && python3 pipeline/cobertura.py | head -80
```

Depois de rodar 1 e 2, avise no chat: **«mandei»**. A nuvem faz o pull, reindexa, confere a completude e começa a analisar o que falta.

Mais detalhes: `docs/BAIXAR_DOU_NO_MAC.md`, `docs/MAC_COMANDOS.md`, `docs/SABADO.md`.
