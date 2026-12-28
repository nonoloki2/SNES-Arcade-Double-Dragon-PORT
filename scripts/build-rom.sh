#!/usr/bin/env bash
# Gera uma ROM de teste com o código do motor (snes/src) ligado ao programa-modelo da PVSnesLib e mostra o tamanho.
# Tudo é montado em build/rom-teste (fora do Git). Uso: scripts/build-rom.sh
set -eu
root="$(cd "$(dirname "$0")/.." && pwd)"
export PVSNESLIB_HOME="${PVSNESLIB_HOME:-/opt/kits/pvsneslib}"
export PATH="$PVSNESLIB_HOME/devkitsnes/bin:$PVSNESLIB_HOME/devkitsnes/tools:$PATH"
proj="$root/build/rom-teste"
rm -rf "$proj" && mkdir -p "$proj/src"
model="$PVSNESLIB_HOME/snes-examples/hello_world"
cp "$model/Makefile" "$proj/"
cp "$model/src/hello_world.c" "$proj/src/main.c"
sed -i 's/ROMNAME := hello_world/ROMNAME := rom-teste/; s/ROMTITLE := LIBSNES HELLO WORLD/ROMTITLE := DD ROM TESTE/' "$proj/Makefile"
for f in "$root"/snes/src/*.c "$root"/snes/src/*.h; do cp "$f" "$proj/src/"; done
cd "$proj"
make 2>&1 | tail -6
rom="$proj/rom-teste.sfc"
[ -f "$rom" ] || { echo "FALHOU: a ROM não foi gerada"; exit 1; }
size=$(stat -c %s "$rom")
echo "ROM: $rom  tamanho: $size bytes"
[ "$size" -ge 131072 ] || { echo "FALHOU: ROM menor que 128 KB"; exit 1; }
echo "OK"
