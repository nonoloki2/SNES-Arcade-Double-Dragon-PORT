-- Double Dragon (ddragonj) no MAME: joga sozinho e registra
-- ATENCAO: o handle do tap fica em variavel global (senao o coletor de lixo remove o tap e ele para de contar).
--   * toda mudanca da RAM de paleta (0x1000-0x13ff da CPU principal) -> out/pal_<n>_f<quadro>.bin
--   * todo comando de som escrito em o latch (leitura da CPU de som em 0x1000) -> out/sound_cmds.csv (quadro,comando)
-- Uso: mame ddragonj -rompath roms -video none -sound none -nothrottle -seconds_to_run N \
--        -autoboot_script trace.lua   (a pasta de saida vem da variavel de ambiente DD_OUT)
local out = os.getenv("DD_OUT") or "out"
local m = manager.machine
local cpu = m.devices[":maincpu"]
local mem = cpu.spaces["program"]
local scr = m.screens[":screen"]
local function field(port, name) return m.ioport.ports[port].fields[name] end

local csv = io.open(out .. "/sound_cmds.csv", "w")
csv:write("frame,cmd\n")
local smem = m.devices[":soundcpu"].spaces["program"]
TAP_SOM = smem:install_read_tap(0x1000, 0x1000, "snd", function(off, data, mask)
  local v = data & 0xff
  if v ~= 0xff then csv:write(string.format("%d,%d\n", scr:frame_number(), v)); csv:flush() end
end)

local last, n = "", 0
local function dump_palette()
  local t = {}
  for a = 0x1000, 0x13ff do t[#t+1] = string.char(mem:read_u8(a)) end
  local s = table.concat(t)
  if s ~= last and s:find("[^%z]") then
    last = s; n = n + 1
    local f = io.open(string.format("%s/pal_%03d_f%d.bin", out, n, scr:frame_number()), "wb")
    f:write(s); f:close()
  end
end

local function press(port, name, on) field(port, name):set_value(on and 1 or 0) end

emu.register_frame_done(function()
  local f = scr:frame_number()
  if f % 10 == 0 then dump_palette() end
  -- moeda e start (so depois do aviso inicial); repete a cada 3600 quadros, caso morra
  local k = (f < 1300) and f or 1300 + ((f - 1300) % 3600)
  press(":P2", "Coin 1", k >= 1300 and k < 1330)
  press(":P1", "1 Player Start", k >= 1450 and k < 1480)
  -- jogo automatico: anda para a direita, soca e pula/chuta
  if k > 1900 then
    press(":P1", "P1 Right", (f // 90) % 5 ~= 4)
    press(":P1", "P1 Up",    (f // 50) % 7 == 0)
    press(":P1", "P1 Down",  (f // 50) % 7 == 3)
    press(":P1", "P1 Button 1", f % 14 < 3)
    press(":P1", "P1 Button 2", f % 53 < 3)
  end
end)
