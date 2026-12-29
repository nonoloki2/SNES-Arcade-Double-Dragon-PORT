-- Despeja a RAM de trabalho 0x0000-0x0fff (CPU principal) em dois quadros (DD_F1, DD_F2) com o jogador andando para a direita.
local out = os.getenv("DD_OUT") or "out"
local m = manager.machine
local scr = m.screens[":screen"]
local mem = m.devices[":maincpu"].spaces["program"]
local f1, f2 = tonumber(os.getenv("DD_F1") or "2000"), tonumber(os.getenv("DD_F2") or "2040")
local function press(port, name, on) m.ioport.ports[port].fields[name]:set_value(on and 1 or 0) end
local function dump(nome)
  local t = {}
  for a = 0, 0xfff do t[#t + 1] = string.char(mem:read_u8(a)) end
  local fh = io.open(out .. "/" .. nome, "wb"); fh:write(table.concat(t)); fh:close()
end
emu.register_frame_done(function()
  local f = scr:frame_number()
  press(":P2", "Coin 1", f >= 1300 and f < 1330)
  press(":P1", "1 Player Start", f >= 1450 and f < 1480)
  if f > 1900 then press(":P1", "P1 Right", true) end
  if f == f1 then dump("r1.bin") end
  if f == f2 then dump("r2.bin"); m:exit() end
end)
