-- Diagnostico: quais enderecos a CPU de som le/escreve (ddragonj). Joga como o trace.lua ate o quadro pedido.
local m = manager.machine
local scr = m.screens[":screen"]
local sp = m.devices[":soundcpu"].spaces["program"]
local rd, wr = {}, {}
sp:install_read_tap(0x0000, 0xffff, "r", function(off, data, mask) rd[off] = (rd[off] or 0) + 1 end)
sp:install_write_tap(0x0000, 0xffff, "w", function(off, data, mask) wr[off] = (wr[off] or 0) + 1 end)
local function press(port, name, on) m.ioport.ports[port].fields[name]:set_value(on and 1 or 0) end
emu.register_frame_done(function()
  local f = scr:frame_number()
  press(":P2", "Coin 1", f >= 1300 and f < 1330)
  press(":P1", "1 Player Start", f >= 1450 and f < 1480)
end)
emu.register_stop(function()
  local function top(t, tag)
    local l = {}
    for a, c in pairs(t) do if a >= 0x1000 and a < 0x8000 then l[#l+1] = {a, c} end end
    table.sort(l, function(x, y) return x[2] > y[2] end)
    for i = 1, math.min(8, #l) do print(string.format("%s %04x x%d", tag, l[i][1], l[i][2])) end
  end
  top(rd, "LEITURA"); top(wr, "ESCRITA")
end)
