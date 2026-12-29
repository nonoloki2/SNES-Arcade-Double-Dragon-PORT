-- Toca UM comando de som do ddragonj (variavel DD_CMD; latch em 0x380e) e congela o jogo,
-- para que so a CPU de som continue (nada de musica da demonstracao misturada).
-- Use junto com -wavwrite. O comando e escrito no quadro 200 (aviso inicial, ainda em silencio).
local m = manager.machine
local scr = m.screens[":screen"]
local cpu = m.devices[":maincpu"]
local mem = cpu.spaces["program"]
local cmd = tonumber(os.getenv("DD_CMD") or "1")
local done = false
emu.register_frame_done(function()
  if not done and scr:frame_number() >= 200 then
    done = true
    mem:write_u8(0x380e, cmd)
    -- laço infinito "BRA *" (20 FE) na RAM de trabalho; mascara IRQ/FIRQ (CC bits I=0x10, F=0x40)
    mem:write_u8(0x0f00, 0x20); mem:write_u8(0x0f01, 0xfe)
    cpu.state["PC"].value = 0x0f00
    cpu.state["CC"].value = cpu.state["CC"].value | 0x50
  end
end)
