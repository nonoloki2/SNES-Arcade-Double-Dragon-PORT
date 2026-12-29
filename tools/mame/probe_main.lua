-- Diagnostico: escritas da CPU principal em 0x3800-0x38ff durante o jogo (valores distintos por endereco).
local m = manager.machine
local scr = m.screens[":screen"]
local mem = m.devices[":maincpu"].spaces["program"]
local seen = {}
mem:install_write_tap(0x3800, 0x38ff, "w", function(off, data, mask)
  seen[off] = seen[off] or {}
  seen[off][data & 0xff] = (seen[off][data & 0xff] or 0) + 1
end)
local function press(port, name, on) m.ioport.ports[port].fields[name]:set_value(on and 1 or 0) end
emu.register_frame_done(function()
  local f = scr:frame_number()
  press(":P2", "Coin 1", f >= 1300 and f < 1330)
  press(":P1", "1 Player Start", f >= 1450 and f < 1480)
  if f > 600 then
    press(":P1", "P1 Right", (f // 90) % 5 ~= 4)
    press(":P1", "P1 Button 1", f % 14 < 3)
  end
end)
emu.register_stop(function()
  for a, v in pairs(seen) do
    local l = {}
    for d, c in pairs(v) do l[#l+1] = d end
    table.sort(l)
    print(string.format("ESC %04x valores=%d: %s", a, #l, table.concat(l, ",", 1, math.min(#l, 16))))
  end
end)
