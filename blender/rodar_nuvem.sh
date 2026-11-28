#!/bin/bash
# uso: rodar.sh <pasta> <cenarios...>  (1 processo por angulo: evita estouro de memoria)
P=$1; shift
for c in "$@"; do for a in frente direita esquerda; do
  python3 /home/claude/fato-chocante-automa-o/blender/cenarios_lote1.py $P $c $a 2>&1 | grep -E "Saved|TEMPO|OK|Trace|Error" | grep -v "Shadow\|EGL"
done; done
echo FIM
