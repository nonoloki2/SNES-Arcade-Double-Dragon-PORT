# Sprites, controles e rolagem no SNES

- O gerenciador de sprites recebe objetos em ordem de prioridade e reserva até 128 por quadro, 32 por linha e 34 blocos de oito pixels por linha. Usa os seis tamanhos quadrados expostos pelo PVSnesLib e os modos de 224 ou 239 linhas.
- A entrada mantém o estado dos dois controles em um vetor do chamador. A rolagem limita a câmera à área do mapa em pixels e usa `bgSetScroll` para atualizar a camada solicitada.

Inicialize `sprites_init` com o modo de tamanho já configurado na PPU. Em cada
quadro, execute `sprites_begin`, envie os objetos com `sprites_submit` e finalize
com `sprites_end` antes da transferência do OAM. As posições Y usam a volta de
256 linhas da PPU. Um candidato que estoura algum limite é descartado inteiro.

Zere um vetor de dois `FramePad` e execute `frame_read_pads` uma vez por quadro,
após a leitura automática dos controles em VBlank. Atualize o deslocamento da
camada com `frame_scroll` durante VBlank ou com a tela em branco. O chamador
configura o tilemap e carrega os tiles usados pela camada.

Para testar as rotinas sem console, compile os módulos com os cabeçalhos da
PVSnesLib e o teste que substitui as funções de entrada e saída:

```sh
cc -std=c99 -Wall -Wextra -Werror -isystem "$PVSNESLIB_HOME/pvsneslib/include" -Isnes/src snes/src/frame.c snes/src/sprites.c snes/tests/test_frame.c -o test_frame
./test_frame
```

[Limites e coordenadas dos sprites na PPU](https://snes.nesdev.org/wiki/Sprites)

## Verificação no compilador do SNES

O teste no PC não enxerga o que o 816-tcc não aceita (por exemplo `string.h`, que a PVSnesLib não tem).
Depois do teste, confirme que cada arquivo compila para o 65816:

```
for f in msu1 frame sprites; do 816-tcc -I"$PVSNESLIB_HOME/pvsneslib/include" -Isnes/src -c -o $f.asm snes/src/$f.c; done
```
