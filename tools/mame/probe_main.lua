-- Diagnostico: escritas da CPU principal em 0x380b-0x380f (quadro, endereco, valor), jogando como o trace.lua.
local m = manager.machine
local scr = m.screens[":screen"]
local mem = m.devices[":maincpu"].spaces["program"]
local rows = {}
mem:install_write_tap(0x380b, 0x380f, "w", function(off, data, mask)
  rows[#rows + 1] = string.format("%d %04x %d", scr:frame_number(), off, data & 0xff)
end)
local function press(port, name, on) m.ioport.ports[port].fields[name]:set_value(on and 1 or 0) end
emu.register_frame_done(function()
  local f = scr:frame_number()
  press(":P2", "Coin 1", f >= 1300 and f < 1330)
  press(":P1", "1 Player Start", f >= 1450 and f < 1480)
  if f > 1900 then
    press(":P1", "P1 Right", (f // 90) % 5 ~= 4)
    press(":P1", "P1 Button 1", f % 14 < 3)
  end
end)
emu.register_stop(function()
  -- so as mudancas de valor por endereco, para nao inundar
  local last, n = {}, 0
  for _, r in ipairs(rows) do
    local f, a, v = r:match("(%d+) (%x+) (%d+)")
    if last[a] ~= v then print("ESC " .. r); last[a] = v; n = n + 1; if n > 60 then break end end
  end
end)
