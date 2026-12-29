-- Tira capturas de tela do ddragonj nos quadros pedidos (variavel DD_FRAMES="1400,1700,2200").
-- Insere moeda e aperta start depois da tela de titulo (o aviso inicial ignora a moeda).
local m = manager.machine
local scr = m.screens[":screen"]
local want = {}
for f in (os.getenv("DD_FRAMES") or "1400,1700,2200,3000"):gmatch("%d+") do want[#want+1] = tonumber(f) end
table.sort(want)
local nextsnap = 1
local function press(port, name, on) m.ioport.ports[port].fields[name]:set_value(on and 1 or 0) end
emu.register_frame_done(function()
  local f = scr:frame_number()
  press(":P2", "Coin 1", f >= 1300 and f < 1330)
  press(":P1", "1 Player Start", f >= 1450 and f < 1480)
  if want[nextsnap] and f >= want[nextsnap] then
    m.video:snapshot(); nextsnap = nextsnap + 1
  end
end)
