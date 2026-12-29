-- Despeja regioes da RAM da CPU principal num quadro (DD_FRAME) para estudo do layout: out/ram_<endereco>.bin
local out = os.getenv("DD_OUT") or "out"
local m = manager.machine
local scr = m.screens[":screen"]
local mem = m.devices[":maincpu"].spaces["program"]
local alvo = tonumber(os.getenv("DD_FRAME") or "2000")
local function press(port, name, on) m.ioport.ports[port].fields[name]:set_value(on and 1 or 0) end
local feito = false
emu.register_frame_done(function()
  local f = scr:frame_number()
  press(":P2", "Coin 1", f >= 1300 and f < 1330)
  press(":P1", "1 Player Start", f >= 1450 and f < 1480)
  if f > 1900 then press(":P1", "P1 Right", true) end
  if f >= alvo and not feito then
    feito = true
    for _, r in ipairs({ { 0x1000, 0x1400 }, { 0x1800, 0x2000 }, { 0x2000, 0x3000 }, { 0x3000, 0x3800 } }) do
      local t = {}
      for a = r[1], r[2] - 1 do t[#t + 1] = string.char(mem:read_u8(a)) end
      local fh = io.open(string.format("%s/ram_%04x.bin", out, r[1]), "wb"); fh:write(table.concat(t)); fh:close()
    end
    m:exit()
  end
end)
