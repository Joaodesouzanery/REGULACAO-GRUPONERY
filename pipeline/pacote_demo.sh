#!/usr/bin/env bash
# Pacote «cliente completo» (Ouro) para uma entidade — skill pacote-demo e docs/PACOTE_CLIENTE_SPEC.md.
# Saída em clientes/_prospeccao/<slug>/demo_pacote/entrega/DEMO_<EMPRESA>_<NN>_<Titulo>.pdf (fora do git).
# Uso: bash pipeline/pacote_demo.sh <slug> <ag> <AAAA-MM> [iris|circle|nery] [--cliente]
#   --cliente: sem selo «DEMONSTRAÇÃO» nas páginas (os ARQUIVOS continuam com o prefixo DEMO_<EMPRESA>_ e a capa diz «exemplo com dados públicos»).
# Pré-requisito: clientes/_prospeccao/<slug>/demo_pacote/empresa.json (nome, aliases, agencias, logo, regex_*, "demo": true) e radar.json.
set -euo pipefail
SLUG=$1; AG=$2; MES=$3; shift 3
MARCA=iris; CLIENTE=0
for a in "$@"; do case "$a" in --cliente) CLIENTE=1;; iris|circle|nery) MARCA=$a;; esac; done
P=clientes/_prospeccao/$SLUG/demo_pacote
[ -f "$P/empresa.json" ] || { echo "falta $P/empresa.json"; exit 1; }
EMPRESA=$(python3 -c "print('$SLUG'.upper().replace('-','_'))")
if [ "$CLIENTE" = 1 ]; then  # tira «(DEMONSTRAÇÃO)» do nome e o marcador demo (idempotente)
python3 - "$P" <<'PY'
import json, sys, re
P = sys.argv[1]
for f in ("empresa.json", "radar.json"):
    j = json.load(open(f"{P}/{f}")); j["nome"] = re.sub(r"\s*\(DEMONSTRA[CÇ][AÃ]O\)", "", j["nome"]).strip(); j["demo"] = False if "demo" in j else j.get("demo")
    if j.get("demo") is None: j.pop("demo", None)
    json.dump(j, open(f"{P}/{f}", "w"), ensure_ascii=False, indent=1)
PY
fi
LOGO=$(python3 -c "import json;print(json.load(open('$P/empresa.json')).get('logo',''))")
export MARCA_PARCEIRO=$MARCA
FC=$(python3 -c "import json;print(json.load(open('$P/empresa.json')).get('foto_capa',''))"); [ -n "$FC" ] && export FOTO_CAPA=$FC  # capa da entidade (kit do setor se vazio)
if [ "$MARCA" != "circle" ]; then
  export LOGO_PARCEIRO_B=docs/marca/$MARCA/logo_${MARCA}_branco.png LOGO_PARCEIRO_P=docs/marca/$MARCA/logo_${MARCA}_azul.png
fi
rm -rf "$P/entrega"; mkdir -p "$P/entrega"
python3 pipeline/relatorio_diretoria.py "$AG" "$P"                                   # 1A diretoria e mandatos (autônomo)
python3 pipeline/monitoramento.py "$P" raio_x                                        # 1B raio-X (autônomo, com capa)
python3 pipeline/temas_mes.py "$AG" "$MES" "$P" --marca "$MARCA" ${LOGO:+--logo "$LOGO"} --empresa "$P/empresa.json"   # 2
python3 pipeline/agenda_comparativa.py "$P"                                          # 3 agenda e comparativa
python3 pipeline/radar.py "$P/radar.json" --saida "$P" >/dev/null                    # 4 radar e calendário
python3 pipeline/boletim.py "$AG" "$MES" "$P"                                        # boletim
python3 pipeline/alerta_pauta.py "$P" --agencia "$AG" || echo "alerta: sem pauta publicada; ver o texto do alerta"
python3 - "$P" "$AG" "$MES" "$EMPRESA" <<'PY'
import sys, glob, os
from pypdf import PdfWriter
P, AG, MES, EMP = sys.argv[1:]
ult = lambda pat: sorted(glob.glob(f"{P}/{pat}"), key=os.path.getmtime)[-1:]
docs = {f"DEMO_{EMP}_01A_Diretoria_e_mandatos.pdf": [f"{P}/diretoria_{AG}.pdf"],
        f"DEMO_{EMP}_01B_Raio-X_dos_processos.pdf": [f"{P}/raio_x_processos.pdf"],
        f"DEMO_{EMP}_02_Temas_do_mes.pdf": ult(f"temas_mes_{AG}_*.pdf"),
        f"DEMO_{EMP}_03_Agenda_e_comparativa.pdf": [f"{P}/agenda_comparativa.pdf"],
        f"DEMO_{EMP}_04_Radar_e_calendario.pdf": ult("radar_*.pdf"),
        f"DEMO_{EMP}_05_Boletim_mensal.pdf": [f"{P}/boletim_{AG}_{MES}.pdf"],
        f"DEMO_{EMP}_06_Alerta_pre_pauta.pdf": ult(f"alerta_{AG}_*.pdf")}
os.makedirs(f"{P}/entrega", exist_ok=True)
for nome, fs in docs.items():
    w = PdfWriter()
    for f in fs:
        if os.path.exists(f): w.append(f)
    if len(w.pages): w.write(f"{P}/entrega/{nome}")
    else: print("FALTOU:", nome)
PY
[ "$CLIENTE" = 1 ] || python3 pipeline/selo_demo.py "$P"/entrega/*.pdf
# Bloqueios automáticos (docs/erros_documentos.md): falha = não envia.
DEMOFLAG=""; [ "$CLIENTE" = 1 ] || DEMOFLAG="--demo"
FALHOU=0
python3 pipeline/checar_documento.py $DEMOFLAG --paginas 6-7 "$P"/entrega/DEMO_${EMPRESA}_0[1-5]*.pdf || FALHOU=1
python3 pipeline/checar_documento.py $DEMOFLAG --paginas 1-2 "$P"/entrega/DEMO_${EMPRESA}_06*.pdf || FALHOU=1
python3 pipeline/checar_documento.py "$P"/*.html || FALHOU=1
for h in "$P"/*.html; do python3 pipeline/auditar_falas.py "$h" --ag "$AG" 2>&1 | tail -1; done
[ "$FALHOU" = 0 ] || { echo "checar_documento FALHOU: corrigir antes de enviar"; exit 1; }
ls -1 "$P"/entrega
