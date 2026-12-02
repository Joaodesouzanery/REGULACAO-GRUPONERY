#!/usr/bin/env bash
# Pacote DEMO (Ouro) para uma entidade — skill pacote-demo. Saída em clientes/_prospeccao/<slug>/demo_pacote/ (fora do git).
# Uso: bash pipeline/pacote_demo.sh <slug> <ag> <AAAA-MM> [iris|circle|nery]
# Pré-requisito: clientes/_prospeccao/<slug>/demo_pacote/empresa.json (nome, aliases, agencias, logo, temas_consultoria, "demo": true)
#                e radar.json (config do radar: nome, marca, agencias, temas, empresas, emails: []).
set -euo pipefail
SLUG=$1; AG=$2; MES=$3; MARCA=${4:-iris}
P=clientes/_prospeccao/$SLUG/demo_pacote
[ -f "$P/empresa.json" ] || { echo "falta $P/empresa.json"; exit 1; }
LOGO=$(python3 -c "import json;print(json.load(open('$P/empresa.json')).get('logo',''))")
export MARCA_PARCEIRO=$MARCA
FC=$(python3 -c "import json;print(json.load(open('$P/empresa.json')).get('foto_capa',''))"); [ -n "$FC" ] && export FOTO_CAPA=$FC  # capa da entidade (kit do setor se vazio)
if [ "$MARCA" != "circle" ]; then
  export LOGO_PARCEIRO_B=docs/marca/$MARCA/logo_${MARCA}_branco.png LOGO_PARCEIRO_P=docs/marca/$MARCA/logo_${MARCA}_azul.png
fi
python3 pipeline/relatorio_diretoria.py "$AG" "$P"
# Doc1 = diretoria + raio-X com capa única e numeração contínua (2 passadas: conta, depois numera)
N1=$(python3 -c "from pypdf import PdfReader;print(len(PdfReader('$P/diretoria_$AG.pdf').pages))")
SEM_CAPA=1 PAG_INICIO=$N1 python3 pipeline/monitoramento.py "$P" raio_x
N2=$(python3 -c "from pypdf import PdfReader;print(len(PdfReader('$P/raio_x_processos.pdf').pages))")
PAG_TOTAL=$((N1+N2)) python3 pipeline/relatorio_diretoria.py "$AG" "$P"
SEM_CAPA=1 PAG_INICIO=$N1 PAG_TOTAL=$((N1+N2)) python3 pipeline/monitoramento.py "$P" raio_x
python3 pipeline/monitoramento.py "$P" agenda
python3 pipeline/temas_mes.py "$AG" "$MES" "$P" --marca "$MARCA" ${LOGO:+--logo "$LOGO"} --empresa "$P/empresa.json"
python3 pipeline/radar.py "$P/radar.json" --saida "$P" >/dev/null
python3 pipeline/boletim.py "$AG" "$MES" "$P"
python3 pipeline/alerta_pauta.py "$P" --agencia "$AG" || echo "alerta: sem pauta; ver modelo"
python3 - "$P" "$AG" "$MES" <<'PY'
import sys, glob, os
from pypdf import PdfWriter
P, AG, MES = sys.argv[1:]
R = sorted(glob.glob(f"{P}/radar_*.pdf"))[-1]
docs = {"Doc1_diretoria_e_raio_x.pdf": [f"{P}/diretoria_{AG}.pdf", f"{P}/raio_x_processos.pdf"],
        "Doc2_temas_do_mes.pdf": sorted(glob.glob(f"{P}/temas_mes_{AG}_*.pdf"), key=os.path.getmtime)[-1:], "Doc3_agenda_comparativa.pdf": [f"{P}/agenda_comparativa.pdf"],
        "Doc4_radar_e_calendario.pdf": [R], "Boletim_mensal.pdf": [f"{P}/boletim_{AG}_{MES}.pdf"],
        "Alerta_pre_pauta.pdf": sorted(glob.glob(f"{P}/alerta_{AG}_*.pdf"))[-1:]}
os.makedirs(f"{P}/entrega", exist_ok=True)
for nome, fs in docs.items():
    w = PdfWriter()
    for f in fs:
        if os.path.exists(f): w.append(f)
    if len(w.pages): w.write(f"{P}/entrega/{nome}")
PY
python3 pipeline/selo_demo.py "$P"/entrega/*.pdf
# Bloqueio: testes automáticos (docs/erros_documentos.md). Falha = não envia.
python3 pipeline/checar_documento.py --demo "$P"/entrega/*.pdf "$P"/*.html || { echo "checar_documento FALHOU: corrigir antes de enviar"; exit 1; }
