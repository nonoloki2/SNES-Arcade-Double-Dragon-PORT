# Lacunas e achados (arcade → SNES)

## Ferramentas do MAME (`tools/mame/`, MAME 0.285, conjunto `ddragonj`, rodando no WSL)
- `ddragonj` verifica OK com o zip do FBNeo. Entradas: moeda em `:P2` "Coin 1" (só vale **depois** da tela de título, ~quadro 1300; o aviso inicial ignora) e `:P1` "1 Player Start".
- **Paleta:** RAM `0x1000-0x11ff` (byte baixo) + `0x1200-0x13ff` (byte alto), cor `xBGR444`. `trace.lua` despeja toda mudança; `pal2png.py` confere e converte para BGR555 do SNES. Só a paleta da Missão 1 foi vista; faltam as demais missões (precisa chegar lá no jogo ou forçar a fase por RAM).
- **Som:** escrever em `0x380e` (CPU principal) com a CPU principal presa em laço (`play_cmd.lua`) isola cada comando. 256 comandos testados: **93 produzem som** (efeitos e vozes ADPCM; `analisa_audio.py` lista). Nenhuma música em laço apareceu por esse caminho.

## Em aberto
- `TODO(arcade)`: **a música do jogo não vem por `0x380e`**. O áudio real do jogo tem música contínua, mas os taps em `0x380e` e na leitura do latch (`0x1000` da CPU de som) não registram comandos durante o jogo. As ROMs mostram a rotina `0x380e ← 0xFF/0xFE` (reset) e a CPU HD63701 no caminho. Próximo passo: depurar com o depurador do MAME (watchpoint) ou ler o código da HD63701 (`21jm-0.ic55`) para achar como os comandos de música chegam.
- Alternativa provisória: gravar a música direto do jogo em execução (`gameplay_missao1_160s.wav`) e recortar as faixas.
- Taps do Lua deixam de contar após poucos segundos em execuções longas; por isso o rastreio por tap não é confiável.
