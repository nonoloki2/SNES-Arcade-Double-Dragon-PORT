# Motor SNES: como o jogo é montado e testado

Fluxo (tudo que vem do arcade fica **fora do Git**: `rip/`, `snes/gfx/`, `snes/game/gfx/`, `snes/game/res/`, `build/`):

1. **Captura** (`tools/mame/capture.lua`): o MAME joga a Missão 1 com um bot e grava, a cada 2 quadros, o mapa do fundo,
   os sprites, os caracteres do HUD, a rolagem e as paletas (`frames.bin`, `pal_*.bin`). Leitor: `tools/ddport/frames.py`.
2. **Cenário** (`tools/ddport/build_street.py`): monta a rua inteira (blocos 16x16 → chars 8x8 com espelhamento
   deduplicado), aloca a VRAM com um *anel* (256 chars fixos + 768 em anel, até 24 chars novos por coluna de 8 px) e gera
   o fluxo por coluna, o mapa e as paletas BGR555. A rolagem só avança para a direita, como no arcade.
3. **Atores** (`tools/ddport/poses.py`, `enemy_poses.py`, `build_actors.py`): minera as poses (conjuntos de blocos
   16x16) das capturas, escolhe as animações por índice das folhas de contato e gera a grade OBJ (128 blocos = 16 KB,
   estática na VRAM) e as tabelas de poses em C. Esquerda/direita vêm do espelhamento da pose.
4. **Efeitos** (`tools/ddport/build_sfx.py`): trecho ativo dos `cmd_XX.wav` → 16 kHz → módulo `.it` → `smconv`
   (SNESMOD) → soundbank para o SPC700.
5. **Música**: MSU-1 (`rip/msu1/trilha-N.pcm`, faixa da Missão 1 = 5) ao lado da ROM como `ddragon-N.pcm` + `ddragon.msu`.
6. **Compilar** (`scripts/vm-build.sh`): envia `snes/game` para a VM com o PVSnesLib (x86_64) e traz `build/ddragon.sfc`.
7. **Testar sem tela** (`scripts/snes-shot.sh`): roda a ROM no Mesen2 headless com entradas programadas e salva PNGs.
   Ex.: `scripts/snes-shot.sh build/ddragon.sfc /tmp/s "0: 20:r @100 @300"` (letras: u d l r a b x y s t).

Controles do protótipo: direcional anda, **Y** soco, **B** chute, **A** pulo.

## O que é provisório
Números de jogo (velocidade, dano, vida, alcance, gravidade do pulo) estão marcados `TODO(arcade)` no código e em
`docs/LACUNAS.md`; as animações de inimigos fora do Williams e as demais fases ainda não foram minerados.
