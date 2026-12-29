-- Diagnostico: comandos de som que o jogo REAL envia (leitura do latch pela CPU de som, 0x1000), jogando como o trace.lua.
-- ATENCAO: o handle do tap precisa ficar numa variavel global, senao o coletor de lixo do Lua remove o tap.
local m = manager.machine
local scr = m.screens[":screen"]
local sp = m.devices[":soundcpu"].spaces["program"]
local n = 0
TAP_LATCH = sp:install_read_tap(0x1000, 0x1000, "latch", function(off, data, mask)
  n = n + 1; if n <= 400 then print(string.format("LATCH f=%d valor=%02x", scr:frame_number(), data & 0xff)) end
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
