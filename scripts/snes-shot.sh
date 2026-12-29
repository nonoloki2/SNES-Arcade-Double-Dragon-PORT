#!/usr/bin/env bash
# Roda uma ROM no Mesen2 sem janela (WSL), com entradas programadas, e salva capturas PNG.
# Uso: scripts/snes-shot.sh <rom.sfc> <pasta_saida> <plano>
#   plano: "quadro:botoes ..." ; botoes = letras (u d l r a b x y s=start t=select) mantidas a partir desse quadro
#          até o proximo item; "@quadro" tira captura nesse quadro. Ex.:  "0:r @100 200: @300"
# Precisa do Mesen2 em /root/mesen (ver docs/EMULADOR.md). Saida: <pasta>/f<quadro>.png
set -eu
ROM="$(readlink -f "$1")"; OUT="$(readlink -f "$2" 2>/dev/null || (mkdir -p "$2" && readlink -f "$2"))"; PLANO="$3"
mkdir -p "$OUT"
LUA="$(mktemp /tmp/ddshot.XXXXXX.lua)"
python3 - "$PLANO" "$OUT" > "$LUA" <<'PY'
import sys
plano, out = sys.argv[1].split(), sys.argv[2]
ent, shots = [], []
for item in plano:
    if item.startswith("@"):
        shots.append(int(item[1:]))
    else:
        f, _, b = item.partition(":"); ent.append((int(f), b))
ent.sort()
print("local ent = {" + ",".join("{%d,\"%s\"}" % e for e in ent) + "}")
print("local shots = {" + ",".join(str(s) for s in sorted(shots)) + "}")
print("local out = %r" % out)
print('''
local mapa = {u="up", d="down", l="left", r="right", a="a", b="b", x="x", y="y", s="start", t="select"}
local f, ultimo, ns = 0, 0, 1
emu.addEventCallback(function()
  local cur = ""
  for _, e in ipairs(ent) do if e[1] <= f then cur = e[2] end end
  local t = {}
  for c in cur:gmatch(".") do if mapa[c] then t[mapa[c]] = true end end
  emu.setInput(t, 0, 0)
end, emu.eventType.inputPolled)
emu.addEventCallback(function()
  f = f + 1
  if shots[ns] and f >= shots[ns] then
    local png = emu.takeScreenshot()
    local fh = io.open(string.format("%s/f%d.png", out, shots[ns]), "wb"); fh:write(png); fh:close()
    ns = ns + 1
    if ns > #shots then emu.stop(0) end
  end
end, emu.eventType.endFrame)
''')
PY
export DOTNET_ROLL_FORWARD=LatestMajor
(cd /root/mesen && timeout 300 ./Mesen --testrunner "$ROM" "$LUA" > /dev/null 2>&1) || true
rm -f "$LUA"; ls "$OUT" | head -20
