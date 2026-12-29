-- Diagnostico: escritas da CPU secundaria (HD63701) fora da RAM interna, enquanto o jogo roda.
-- Imprime endereco, quantidade e valores distintos. Entradas como em trace.lua (moeda em 1300, start em 1450).
local m = manager.machine
local scr = m.screens[":screen"]
local sub = m.devices[":sub"].spaces["program"]
local seen = {}
sub:install_write_tap(0x0000, 0xffff, "w", function(off, data, mask)
  local s = seen[off]; if not s then s = { n = 0, v = {} }; seen[off] = s end
  s.n = s.n + 1; s.v[data & 0xff] = true
end)
local function press(port, name, on) m.ioport.ports[port].fields[name]:set_value(on and 1 or 0) end
emu.register_frame_done(function()
  local f = scr:frame_number()
  press(":P2", "Coin 1", f >= 1300 and f < 1330)
  press(":P1", "1 Player Start", f >= 1450 and f < 1480)
end)
emu.register_stop(function()
  for a, s in pairs(seen) do
    local l = {}
    for d in pairs(s.v) do l[#l + 1] = d end
    table.sort(l)
    if #l < 40 and (a < 0x80 or a >= 0x1000) then print(string.format("SUB %04x n=%d valores=%s", a, s.n, table.concat(l, ","))) end
  end
end)
