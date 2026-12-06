#!/bin/bash
# Fundos 16:9 (2880x1620) do motor fc-v4-16x9, a partir dos MESMOS cenarios 3D dos Shorts (04/12/2026).
# uso: rodar_16x9.sh <pasta_temp> [cenarios...]   (sem cenarios = todos de fundos/)
# 1 processo Blender por angulo, em sequencia (2+ em paralelo estoura a memoria na nuvem).
# Saida: fundos/<nome>/<nome>_<angulo>_<hora>_16x9.jpg + calibracao_16x9.json (+ closes, se o cenario tiver).
# PLACA_ESC=0.25 para teste rapido (NAO copia para fundos/). CLOSES=1 tambem gera os closes (~11 min por cenario na nuvem).
T=$1; shift; D=$(dirname "$(readlink -f "$0")"); R=$(dirname "$D"); mkdir -p "$T"
CENS=${@:-$(ls "$R/fundos")}
export PLACA_FORMATO=16x9
for c in $CENS; do
  L=$(grep -l "\"$c\": (" "$D"/cenarios_lote*.py | head -1); [ -z "$L" ] && { echo "SEM LOTE $c"; continue; }
  ANGS=$(python3 -c "import json;d=json.load(open('$R/fundos/$c/calibracao.json'));print(' '.join(k for k,v in d.items() if isinstance(v,list) and v and isinstance(v[0],dict) and not k.startswith('close')))")
  for a in $ANGS; do python3 "$L" "$T" "$c" "$a" 2>&1 | grep -E "TEMPO|Trace|Error" | grep -v "Shadow\|EGL"; done
  if [ "${CLOSES:-0}" = "1" ] && ls "$R/fundos/$c/${c}_close_"* >/dev/null 2>&1 && grep -q "\"$c\"" "$D/closes_3d.py"; then
    python3 "$D/closes_3d.py" "$T" "$c" 2>&1 | grep -E "TEMPO|Trace|Error" | grep -v "Shadow\|EGL"
  fi
  [ "${PLACA_ESC:-1}" != "1" ] && continue
  python3 - "$T/$c" "$R/fundos/$c" <<'P'
import sys, os, json, glob
from PIL import Image
o, d = sys.argv[1:3]
for f in glob.glob(f"{o}/*_16x9.png"):
    Image.open(f).convert("RGB").save(f"{d}/{os.path.basename(f)[:-4]}.jpg", quality=90, optimize=True)
cal = json.load(open(f"{o}/calibracao_16x9.json"))
if os.path.exists(f"{o}/closes_16x9.json"): cal.update(json.load(open(f"{o}/closes_16x9.json")))
json.dump(cal, open(f"{d}/calibracao_16x9.json", "w"), indent=1, ensure_ascii=False)
print("COPIADO", d, len(glob.glob(f"{o}/*_16x9.png")), "imagens")
P
done
echo FIM
