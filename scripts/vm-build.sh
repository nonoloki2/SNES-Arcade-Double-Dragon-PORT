#!/usr/bin/env bash
# Compila o jogo na VM (PVSnesLib x86_64) e traz a ROM para build/ddragon.sfc.
# Os graficos gerados (snes/gfx/*) vem da maquina local; nada disso vai para o Git.
set -eu
cd "$(dirname "$0")/.."
VM="${DD_VM:-sexta@192.168.68.245}"; KEY="${DD_KEY:-$HOME/.ssh/sexta_builder}"
SSH="ssh -i $KEY -o BatchMode=yes"
mkdir -p build snes/game/gfx
mkdir -p snes/game/res; cp -f snes/gfx/street/sfx.it snes/game/res/ 2>/dev/null; cp -f snes/gfx/street/* snes/game/gfx/ 2>/dev/null || true; cp -f snes/game/gfx/*.h snes/game/src/ 2>/dev/null || true
cp -f snes/gfx/game/*.bin snes/game/gfx/ 2>/dev/null || true
tar czf - -C snes game | $SSH "$VM" 'rm -rf ~/work/ddbuild && mkdir -p ~/work/ddbuild && tar xzf - -C ~/work/ddbuild'
$SSH "$VM" 'source /opt/kits/env.sh 2>/dev/null; export PVSNESLIB_HOME=${PVSNESLIB_HOME:-/opt/kits/pvsneslib}; cd ~/work/ddbuild/game && make 2>&1 | tail -25'
scp -q -i "$KEY" "$VM":work/ddbuild/game/ddragon.sfc build/ddragon.sfc
ls -la build/ddragon.sfc
