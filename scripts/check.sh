#!/usr/bin/env bash
# Verificação completa do código do motor: testes no PC + compilação para o SNES (65816) + testes do conversor.
# Uso: scripts/check.sh   (de qualquer pasta). Sai com código 0 só se tudo passar.
set -u
cd "$(dirname "$0")/.."
export PVSNESLIB_HOME="${PVSNESLIB_HOME:-/opt/kits/pvsneslib}"
export PATH="$PVSNESLIB_HOME/devkitsnes/bin:$PATH"
inc="$PVSNESLIB_HOME/pvsneslib/include"
work="$(mktemp -d)"; trap 'rm -rf "$work"' EXIT
ok=0; total=0
step() { total=$((total+1)); local name="$1"; shift; if "$@" >"$work/out.txt" 2>&1; then ok=$((ok+1)); echo "OK     $name"; else echo "FALHOU $name"; sed 's/^/       /' "$work/out.txt" | head -15; fi; }

step "teste MSU-1 (PC)"    bash -c "cc -std=c99 -Wall -Wextra -Werror -DMSU1_TEST -Isnes/src snes/src/msu1.c snes/tests/test_msu1.c -o $work/t_msu1 && $work/t_msu1"
step "teste quadros (PC)"  bash -c "cc -std=c99 -Wall -Wextra -Werror -isystem $inc -Isnes/src snes/src/frame.c snes/src/sprites.c snes/tests/test_frame.c -o $work/t_frame && $work/t_frame"
step "conversor WAV (Python)" python3 tools/msu1/test_wav2msu1.py
for f in snes/src/*.c; do
  step "compila no SNES: $(basename "$f")" 816-tcc -I"$inc" -Isnes/src -c -o "$work/$(basename "$f" .c).asm" "$f"
done
echo "RESULTADO: $ok de $total verificações passaram"
[ "$ok" -eq "$total" ]
