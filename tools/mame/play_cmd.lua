-- Toca UM comando de som do ddragonj (variavel DD_CMD; latch em 0x380e), com o jogo rodando.
-- Todo comando que o proprio jogo tentar enviar e trocado por 0xFF (repouso); so passam os nossos.
-- Sequencia: 0xFE (reinicio da CPU de som, como o jogo faz antes da musica) no quadro 200, o comando no 260.
-- Use junto com -wavwrite. ATENCAO: o handle do tap fica em variavel global (senao o coletor de lixo o remove).
local m = manager.machine
local scr = m.screens[":screen"]
local mem = m.devices[":maincpu"].spaces["program"]
local cmd = tonumber(os.getenv("DD_CMD") or "1")
local ours = false
TAP_BLOQUEIO = mem:install_write_tap(0x380e, 0x380e, "bloqueio", function(off, data, mask)
  if ours then return data end
  return 0xff
end)
local fe, sent = false, false
emu.register_frame_done(function()
  local f = scr:frame_number()
  if not fe and f >= 200 then fe = true; ours = true; mem:write_u8(0x380e, 0xfe); ours = false end
  if not sent and f >= 260 then sent = true; ours = true; mem:write_u8(0x380e, cmd); ours = false end
end)

-- Congelamento opcional (DD_FREEZE=1): prende a logica do jogo num laco no quadro 300 (IRQs continuam ativos),
-- para a demonstracao nao chegar ao quadro 739 e interromper a musica.
if os.getenv("DD_FREEZE") == "1" then
  local cpu = m.devices[":maincpu"]
  local frozen = false
  emu.register_frame_done(function()
    if not frozen and scr:frame_number() >= 300 then
      frozen = true
      mem:write_u8(0x0f00, 0x20); mem:write_u8(0x0f01, 0xfe)   -- BRA *
      cpu.state["PC"].value = 0x0f00
    end
  end)
end
