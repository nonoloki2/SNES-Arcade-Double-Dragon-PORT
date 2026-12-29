# Lacunas e achados (arcade → SNES)

## Ferramentas do MAME (`tools/mame/`, MAME 0.285, conjunto `ddragonj`, rodando no WSL)
- `ddragonj` verifica OK com o zip do FBNeo. Entradas: moeda em `:P2` "Coin 1" (só vale **depois** da tela de título, ~quadro 1300; o aviso inicial ignora) e `:P1` "1 Player Start".
- **Paleta:** RAM `0x1000-0x11ff` (byte baixo) + `0x1200-0x13ff` (byte alto), cor `xBGR444`. `trace.lua` despeja toda mudança; `pal2png.py` confere e converte para BGR555 do SNES. Só a paleta da Missão 1 foi vista; faltam as demais missões (precisa chegar lá no jogo ou forçar a fase por RAM).
- **Som:** escrever em `0x380e` (CPU principal) com a CPU principal presa em laço (`play_cmd.lua`) isola cada comando. 256 comandos testados: **93 produzem som** (efeitos e vozes ADPCM; `analisa_audio.py` lista). Nenhuma música em laço apareceu por esse caminho.

## Som: resolvido (28/12)
- O comando de som vai em  (CPU principal) e a CPU de som o le em . **Protocolo:**  reinicia a CPU de som, depois vem o comando;  e repouso. Comandos vistos no jogo real:  titulo,  moeda,  musica da Missao 1,  golpes,  start,  vozes,  outros efeitos.
- **Armadilha do Lua do MAME:** o handle de  precisa ficar numa variavel global; senao o coletor de lixo remove o tap em poucos segundos (foi isso que zerou os contadores). Os  antigos sofrem disso; ,  e  ja estao corrigidos.
- **Gravacao isolada de musica** ( com ):  no quadro 200, comando no 260 e laco na logica do jogo no 300 (IRQs ativos) para a demonstracao nao interromper. Sem o congelamento a musica corta no quadro ~739 (a demonstracao manda ).
- Varredura 0..255: **11 musicas** () e **78 efeitos/vozes**.
-  acha o loop por comparacao de espectro, reamostra 48 kHz mono para 44,1 kHz estereo e gera os . **Provisorio:** loops das faixas ,, e as que nao acharam loop (,) precisam de conferencia de ouvido; / (periodo ~8 s) parecem vinhetas curtas, nao loops.

## Em aberto
- : paletas das Missoes 2-4 (so a da Missao 1 foi extraida).
- Mapear qual comando e qual musica por missao/evento (so  e  confirmados pelo jogo real; o resto pela varredura).
