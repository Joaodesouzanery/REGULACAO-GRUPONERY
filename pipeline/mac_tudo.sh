#!/bin/bash
# COMANDO ÚNICO DO MAC: traz tudo o que falta das agências e envia ao GitHub. Bloco pronto: MAC/COLAR_NO_TERMINAL.md, bloco ÚNICO.
# Etapas: 1 Diário Oficial (única que pede e-mail e senha, logo no começo) · 2 vídeos e legendas · 3 atas · 4 atos dos mandatos · 5 transcrição do áudio sem legenda.
# Uma etapa que falha não derruba as outras. Pode interromper (Ctrl+C) e colar de novo: só faz o que falta.
# Uso: caffeinate -i bash pipeline/mac_tudo.sh [--teste] [--horas N] [--sem-dou]      (--horas: limite da etapa 5; padrão 10)
main() {
cd "$(dirname "$0")/.." || exit 1
TESTE=0; HORAS=10; DOU=1; ATE=
while [ $# -gt 0 ]; do case "$1" in --teste) TESTE=1;; --sem-dou) DOU=0;; --horas) shift; HORAS="$1";; *) echo "opção desconhecida: $1"; exit 1;; esac; shift; done
case "$HORAS" in ''|*[!0-9]*) echo "--horas precisa de um número inteiro"; exit 1;; esac
BR="$(git branch --show-current)"; [ -z "$BR" ] && { echo "PARE: sem branch definido (merge pendente?). Cole o bloco 0."; exit 1; }
[ $TESTE = 1 ] || git config http.version HTTP/1.1
INI_COMMIT="$(git rev-parse HEAD)"; RES=()
if [ $TESTE = 0 ]; then
  TRAVA="$(git rev-parse --git-dir)/mac_tudo.pid"
  if [ -f "$TRAVA" ] && kill -0 "$(cat "$TRAVA")" 2>/dev/null; then echo "PARE: já há outra janela rodando este comando (feche uma com Ctrl+C)."; exit 1; fi
  echo $$ > "$TRAVA"; trap 'rm -f "$TRAVA"' EXIT
fi
enviar() { # $1 = mensagem
  [ $TESTE = 1 ] && return 0
  git add data documentos/agencias COBERTURA.md sem_transcricao.md 2>/dev/null; git commit -qm "$1" 2>/dev/null
  for i in 1 2 3 4 5; do
    git fetch -q origin "$BR" && git merge -q --autostash -X theirs --no-edit "origin/$BR" && git push -q origin "$BR" && { echo "  -> enviado ao GitHub"; return 0; }
    git merge --abort 2>/dev/null; echo "  rede falhou, nova tentativa em $((i*10)) s"; sleep $((i*10))
  done
  echo "  !! não subiu agora; fica no Mac e vai na próxima etapa"; return 1; }
etapa() { # $1 = nome, resto = comando
  local nome="$1"; shift; echo; echo "########## $nome — $(date '+%d/%m %H:%M') ##########"
  if [ $TESTE = 1 ]; then echo "(teste) $*"; RES+=("$nome: teste"); return 0; fi
  if "$@"; then RES+=("$nome: ok"); else RES+=("$nome: FALHOU ou incompleta (as outras seguiram)"); fi
  enviar "Mac: $nome"; }
[ $DOU = 1 ] && etapa "1 Diário Oficial" python3 pipeline/baixar_dou_mac.py --todas --dias 14
if [ $TESTE = 1 ]; then etapa "2 Vídeos e legendas" bash pipeline/coletar_todas.sh --rapido; else etapa "2 Vídeos e legendas" bash pipeline/coletar_todas.sh --rapido; fi
if [ $TESTE = 0 ] && [ "$(git diff --name-only --diff-filter=A "$INI_COMMIT" HEAD -- data | grep -c '/transcricoes/')" = 0 ]; then RES+=("   atenção: 0 textos novos na etapa 2 (bloqueio ou nada novo). Para os bloqueados: python3 pipeline/colar_transcricao.py"); fi
etapa "3 Atas oficiais" python3 pipeline/atas_mac.py
etapa "4 Atos dos mandatos" python3 pipeline/mandatos_mac.py
echo; echo "########## 5 Transcrição do áudio sem legenda (limite de $HORAS h) ##########"
FILA="$(python3 pipeline/fila_whisper.py)"; python3 pipeline/fila_whisper.py --resumo
ATE=$(( $(date +%s) + HORAS*3600 )); FEITOS=0; FALHAS=0; RESTA=0
while read -r ag id; do
  [ -z "$id" ] && continue
  if [ $TESTE = 1 ]; then echo "(teste) whisper $ag $id"; continue; fi
  if [ "$(date +%s)" -ge "$ATE" ]; then RESTA=$((RESTA+1)); continue; fi
  if [ "$ag" = antt ]; then bash pipeline/whisper_mac.sh "$id" </dev/null; else bash pipeline/whisper_mac.sh --agencia "$ag" "$id" </dev/null; fi
  if python3 pipeline/fila_whisper.py --falta "$ag" "$id"; then FALHAS=$((FALHAS+1)); else FEITOS=$((FEITOS+1)); fi
done <<< "$FILA"
RES+=("5 Transcrição: $FEITOS prontas, $FALHAS falharam, $RESTA ficaram para a próxima vez")
enviar "Mac: transcrições de áudio"
echo; echo "================ RESUMO ================"; printf '%s\n' "${RES[@]}"
if [ $TESTE = 0 ]; then
  echo "Textos novos: $(git diff --name-only --diff-filter=A "$INI_COMMIT" HEAD -- data | grep -c '/transcricoes/')"
  git fetch -q origin "$BR"; N="$(git rev-list --count "origin/$BR..HEAD")"
  [ "$N" = 0 ] && echo "GitHub: tudo enviado." || echo "ATENÇÃO: $N envio(s) ficaram só no Mac. Cole este mesmo comando de novo."
fi
echo "Agora escreva no chat: mandei"
}
main "$@"; exit
