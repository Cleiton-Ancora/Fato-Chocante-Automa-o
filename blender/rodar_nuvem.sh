#!/bin/bash
# uso: rodar_nuvem.sh <pasta> <cenarios...>  (1 processo por angulo: evita estouro de memoria)
# LOTE=cenarios_lote2.py rodar_nuvem.sh ...  (padrao: cenarios_lote1.py)
P=$1; shift; D=$(dirname "$(readlink -f "$0")"); L=${LOTE:-cenarios_lote1.py}
for c in "$@"; do for a in frente direita esquerda; do
  python3 "$D/$L" $P $c $a 2>&1 | grep -E "Saved|TEMPO|OK|Trace|Error" | grep -v "Shadow\|EGL"
done; done
echo FIM
