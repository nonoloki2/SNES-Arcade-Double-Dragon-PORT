-- Roteiro de movimentos do Billy no inicio da Missao 1 (sem inimigos), todos os quadros.
-- Saida (DD_OUT): moves.bin = registros <I4 quadro><I2 scrollx> + 1024 B sprites; moves.txt = "quadro acao".
local out = os.getenv("DD_OUT") or "out"
local m = manager.machine
local scr = m.screens[":screen"]
local mem = m.devices[":maincpu"].spaces["program"]
local fh = io.open(out .. "/moves.bin", "wb")
local lg = io.open(out .. "/moves.txt", "w")
local function press(port, name, on) m.ioport.ports[port].fields[name]:set_value(on and 1 or 0) end
local T0 = tonumber(os.getenv("DD_T0") or "2200")
-- {acao, duracao, direita, esquerda, cima, baixo, b1, b2}
local roteiro = {
  {"parado", 90}, {"direita", 90, "r"}, {"parado", 40}, {"esquerda", 90, "l"}, {"parado", 40},
  {"cima", 60, "u"}, {"baixo", 60, "d"}, {"parado", 40},
  {"soco", 12, "1"}, {"parado", 40}, {"soco_sequencia", 80, "1p"}, {"parado", 60},
  {"chute", 20, "2"}, {"parado", 60},
  {"pulo", 60, "12"}, {"parado", 60},
  {"pulo_direita", 70, "12r"}, {"parado", 60},
  {"pulo_chute", 70, "12_2"}, {"parado", 60},
  {"corre_soco", 60, "r1"}, {"parado", 40},
  {"chute_giratorio", 50, "2r"}, {"parado", 60},
}
local linha = {}
local acc = 0
for _, r in ipairs(roteiro) do linha[#linha + 1] = {acc, acc + r[2], r[1], r[3] or ""}; acc = acc + r[2] end
local fim = acc
local ult = ""
emu.register_frame_done(function()
  local f = scr:frame_number()
  local k = (f < 1300) and f or 1300 + ((f - 1300) % 3600)
  press(":P2", "Coin 1", k >= 1300 and k < 1330)
  press(":P1", "1 Player Start", k >= 1450 and k < 1480)
  if f >= T0 then
    local t = f - T0
    local r, l, u, d, b1, b2 = false, false, false, false, false, false
    local nome = "fim"
    for _, s in ipairs(linha) do
      if t >= s[1] and t < s[2] then
        nome = s[3]
        local ks, local_t = s[4], t - s[1]
        r = ks:find("r") ~= nil; l = ks:find("l") ~= nil; u = ks:find("u") ~= nil; d = ks:find("d") ~= nil
        if ks:find("1") then b1 = true end
        if ks:find("2") then b2 = true end
        if ks == "1p" then b1 = (local_t % 16) < 4 end   -- toques repetidos
        if ks == "12_2" then b1 = local_t < 3; b2 = local_t < 3 or (local_t > 22 and local_t < 26) end
      end
    end
    if nome ~= ult then lg:write(string.format("%d %s\n", f, nome)); ult = nome end
    press(":P1", "P1 Right", r); press(":P1", "P1 Left", l); press(":P1", "P1 Up", u); press(":P1", "P1 Down", d)
    press(":P1", "P1 Button 1", b1); press(":P1", "P1 Button 2", b2)
    local t2 = {}
    for i = 0, 0x3ff do t2[#t2 + 1] = string.char(mem:read_u8(0x2800 + i)) end
    fh:write(string.pack("<I4", f)); fh:write(table.concat(t2))
    if t > fim + 20 then fh:close(); lg:close(); manager.machine:exit() end
  end
end)
