-- Diagnostico de rolagem: joga sozinho e imprime a cada 300 quadros os registradores de rolagem e a vida/posicao.
-- Tira capturas (video soft) a cada 1500 quadros para conferir onde o jogo esta.
local m = manager.machine
local scr = m.screens[":screen"]
local mem = m.devices[":maincpu"].spaces["program"]
local function press(port, name, on) m.ioport.ports[port].fields[name]:set_value(on and 1 or 0) end
local lastbank = -1
TAP_BANK = mem:install_write_tap(0x3808, 0x380a, "scroll", function(off, data, mask)
  if off == 0x3808 then lastbank = data & 0xff end
end)
emu.register_frame_done(function()
  local f = scr:frame_number()
  press(":P2", "Coin 1", f >= 1300 and f < 1330)
  press(":P1", "1 Player Start", f >= 1450 and f < 1480)
  if f > 1900 then
    press(":P1", "P1 Right", (f // 90) % 5 ~= 4)
    press(":P1", "P1 Up", (f // 50) % 7 == 0)
    press(":P1", "P1 Down", (f // 50) % 7 == 3)
    press(":P1", "P1 Button 1", f % 14 < 3)
    press(":P1", "P1 Button 2", f % 53 < 3)
  end
  if f % 300 == 0 then
    print(string.format("SC f=%d bank=%02x sx_lo=%02x sy_lo=%02x", f, lastbank & 0xff, mem:read_u8(0x3809), mem:read_u8(0x380a)))
  end
  if f % 1500 == 0 and f > 1500 then m.video:snapshot() end
end)
