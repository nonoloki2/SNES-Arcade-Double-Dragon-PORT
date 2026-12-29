#!/usr/bin/env bash
# Grava o audio de cada comando de som do ddragonj (arcade) em WAV, so na maquina local (nao vai para o Git).
# Uso: tools/mame/record_all.sh <pasta_roms> <pasta_saida> [primeiro] [ultimo] [segundos]
set -u
ROMS="$(cd "$1" && pwd)"; OUT="$2"; A="${3:-0}"; B="${4:-63}"; SEG="${5:-45}"
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"
one() {
  c="$1"; f="$OUT/cmd_$(printf %02x "$c").wav"
  [ -s "$f" ] && exit 0
  SDL_AUDIODRIVER=dummy SDL_VIDEODRIVER=dummy DD_FREEZE=1 DD_CMD="$c" timeout 300 mame ddragonj -rompath "$ROMS" -video none \
    -sound sdl -wavwrite "$f.tmp" -nothrottle -seconds_to_run "$SEG" -autoboot_script "$HERE/play_cmd.lua" >/dev/null 2>&1
  [ -s "$f.tmp" ] && mv "$f.tmp" "$f"
}
export -f one; export OUT HERE ROMS SEG
seq "$A" "$B" | xargs -P "${JOBS:-6}" -I{} bash -c 'one {}'
echo "gravados: $(ls "$OUT"/cmd_*.wav 2>/dev/null | wc -l)"
