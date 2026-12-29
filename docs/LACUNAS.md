# Lacunas e achados (arcade → SNES)

## Ferramentas do MAME (`tools/mame/`, MAME 0.285, conjunto `ddragonj`, rodando no WSL)
- `ddragonj` verifica OK com o zip do FBNeo. Entradas: moeda em `:P2` "Coin 1" (só vale **depois** da tela de título, ~quadro 1300; o aviso inicial ignora) e `:P1` "1 Player Start".
- **Paleta:** RAM `0x1000-0x11ff` (byte baixo) + `0x1200-0x13ff` (byte alto), cor `xBGR444`. `trace.lua` despeja toda mudança; `pal2png.py` confere e converte para BGR555 do SNES. Só a paleta da Missão 1 foi vista; faltam as demais missões (precisa chegar lá no jogo ou forçar a fase por RAM).
- **Som:** veja a seção "Som: resolvido" abaixo (a primeira tentativa, com a CPU presa e sem `fe`, não achava música).

## Som: resolvido (28/12)
- O comando de som vai em `0x380e` (CPU principal) e a CPU de som o lê em `0x1000`. **Protocolo:** `0xFE` reinicia a CPU de som, depois vem o comando; `0xFF` é repouso. Comandos vistos no jogo real: `01` título, `02` moeda, `09` música da Missão 1, `80/81/82` golpes, `92` start, `94/95/97/99` vozes, `86/88/8d` outros efeitos.
- **Armadilha do Lua do MAME:** o handle de `install_*_tap` precisa ficar numa variável global; senão o coletor de lixo remove o tap em poucos segundos (foi isso que zerou os contadores). Os `probe_*.lua` antigos sofrem disso; `trace.lua`, `probe_latch.lua` e `play_cmd.lua` já estão corrigidos.
- **Gravação isolada de música** (`play_cmd.lua` com `DD_FREEZE=1`): `fe` no quadro 200, comando no 260 e laço na lógica do jogo no 300 (IRQs ativos), para a demonstração não interromper. Sem o congelamento a música corta no quadro ~739 (a demonstração manda `fe`).
- Varredura 0..255: **11 músicas** (`01 03 06 07 09 0a 0b 0d 0e 0f 10`) e **78 efeitos/vozes**.
- `make_tracks.py` acha o loop por comparação de espectro, reamostra 48 kHz mono para 44,1 kHz estéreo e gera os `.pcm`. **Provisório:** os loops precisam de conferência de ouvido; `06` e `0a` não acharam loop; `0f`/`10` (período ~8 s) parecem vinhetas curtas, não loops.

## Em aberto
- `TODO(arcade)`: paletas das Missões 2-4 (só a da Missão 1 foi extraída).
- Mapear qual comando é qual música por missão/evento (só `01` e `09` confirmados pelo jogo real; o resto pela varredura).

## Motor SNES (29/12): o que ainda é provisório
- `TODO(arcade)`: vida, dano, pontuação, tempo de golpe, velocidade, gravidade do pulo e comportamento da IA do Williams
  estão com valores de protótipo em `snes/game/src/main.c`.
- Só Billy e Williams foram minerados (índices em `tools/ddport/build_actors.py`); Abobo, Linda e Roper, armas e a
  luta do chefe da Missão 1 ainda não.
- Cenário da rua: só o trecho `sy=256` da Missão 1; o trecho `sy=0` (área seguinte) está incompleto na captura.
- Efeitos: 9 comandos (80 81 82 86 88 8d 92 99 02) trocados por amostras de 16 kHz; falta mapear comando → evento do jogo.
- Música: loops do MSU-1 ainda por conferir de ouvido (ver `docs/MSU1.md`).
