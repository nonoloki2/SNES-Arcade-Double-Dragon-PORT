-- Captura quadro a quadro do ddragonj em jogo automatico, para reconstruir o cenario e as animacoes.
-- Saida (DD_OUT): frames.bin (registros fixos), pal_<n>_f<quadro>.bin (RAM de paleta quando muda), screen_<n>.png (opcional).
-- Registro (little endian): u32 quadro | u16 scrollx | u16 scrolly | u8 banco | 2048 B tilemap fundo (0x3000)
--                           | 1024 B sprites (0x2800) | 2048 B chars/HUD (0x1800)  => 5129 bytes
-- ATENCAO: handles de tap em variaveis globais (o coletor de lixo do Lua os remove).
local out = os.getenv("DD_OUT") or "out"
local m = manager.machine
local scr = m.screens[":screen"]
local mem = m.devices[":maincpu"].spaces["program"]
local ini = tonumber(os.getenv("DD_START") or "1900")
local lo, bank = 0, 0
local sylo = 0
TAP_SCR = mem:install_write_tap(0x3808, 0x380a, "scr", function(off, data, mask)
  if off == 0x3808 then bank = data & 0xff elseif off == 0x3809 then lo = data & 0xff else sylo = data & 0xff end
end)
local fh = io.open(out .. "/frames.bin", "wb")
local palultima, npal = "", 0

local function bloco(a, n)
  local t = {}
  for i = 0, n - 1 do t[#t + 1] = string.char(mem:read_u8(a + i)) end
  return table.concat(t)
end
local function press(port, name, on) m.ioport.ports[port].fields[name]:set_value(on and 1 or 0) end

emu.register_frame_done(function()
  local f = scr:frame_number()
  local k = (f < 1300) and f or 1300 + ((f - 1300) % 3600)       -- repete moeda/start se morrer
  press(":P2", "Coin 1", k >= 1300 and k < 1330)
  press(":P1", "1 Player Start", k >= 1450 and k < 1480)
  if k > 1900 then
    -- bot: acha o Billy (paleta 0) e o inimigo mais proximo pelos sprites; aproxima, vira e soca
    local bx, by, bn, ex, ey, ed = 0, 0, 0, nil, nil, 1e9
    local ents = {}
    for i = 0, 0x400 - 5, 5 do
      local y, attr, hi = mem:read_u8(0x2800 + i), mem:read_u8(0x2801 + i), mem:read_u8(0x2802 + i)
      local x = mem:read_u8(0x2804 + i)
      if attr & 0x80 then
        local sx = (240 - x + ((attr & 2) << 7)) & 0x1ff
        local sy = (232 - y + ((attr & 1) << 8)) & 0x1ff
        if sy < 200 and sx < 256 then ents[#ents + 1] = { sx, sy, (hi >> 4) & 7 } end
      end
    end
    for _, e in ipairs(ents) do if e[3] == 0 then bx = bx + e[1]; by = by + e[2]; bn = bn + 1 end end
    local r, l, u, d, b1, b2 = false, false, false, false, false, false
    if bn > 0 then
      bx, by = bx / bn, by / bn
      for _, e in ipairs(ents) do
        if e[3] ~= 0 then
          local dist = math.abs(e[1] - bx) + 2 * math.abs(e[2] - by)
          if dist < ed then ed, ex, ey = dist, e[1], e[2] end
        end
      end
    end
    if ex then
      local dx, dy = ex - bx, ey - by
      if math.abs(dy) > 10 then u = dy < 0; d = dy > 0 end
      if math.abs(dx) > 30 then r = dx > 0; l = dx < 0
      else
        if (f % 20) < 2 then r = dx > 0; l = dx < 0 end          -- vira para o inimigo
        b1 = (f % 12) < 3
        b2 = (f % 61) < 3
      end
    else
      r = true; b1 = (f % 40) < 2
    end
    press(":P1", "P1 Right", r); press(":P1", "P1 Left", l)
    press(":P1", "P1 Up", u); press(":P1", "P1 Down", d)
    press(":P1", "P1 Button 1", b1); press(":P1", "P1 Button 2", b2)
  end
  if f % 10 == 0 then
    local p = bloco(0x1000, 0x400)
    if p ~= palultima and p:find("[^%z]") then
      palultima = p; npal = npal + 1
      local pf = io.open(string.format("%s/pal_%03d_f%d.bin", out, npal, f), "wb"); pf:write(p); pf:close()
    end
  end
  if f >= ini and f % 2 == 0 then
    local sx = lo | ((bank & 1) << 8)
    local sy = sylo | (((bank >> 1) & 1) << 8)
    fh:write(string.pack("<I4I2I2I1", f, sx, sy, bank))
    fh:write(bloco(0x3000, 0x800)); fh:write(bloco(0x2800, 0x400)); fh:write(bloco(0x1800, 0x800))
  end
end)
emu.register_stop(function() fh:close() end)
