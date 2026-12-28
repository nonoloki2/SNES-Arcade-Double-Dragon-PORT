# SNES Arcade Double Dragon PORT

Port (reimplementação) do **Double Dragon** do arcade (Technos, 1987) para o **Super Nintendo**,
com a ROM no tamanho máximo do cartucho e áudio fiel ao arcade via **MSU-1**.

> Este repositório contém apenas código e documentação. Não distribuímos ROMs, gráficos nem áudio
> do jogo original: é preciso ter a sua própria cópia legal do jogo para gerar os assets.

## Estado
- Extração dos gráficos do arcade (caracteres, sprites, tiles): validada.
- Em andamento: paletas e áudio (via MAME), conversor MSU-1, motor do jogo (Missão 1).

## Como funciona
O processador do arcade (HD6309) não pode ser emulado no SNES em tempo real. Por isso o jogo é
reescrito em C com a [PVSnesLib](https://github.com/alekmaul/pvsneslib), usando assets extraídos do
arcade, e a trilha vai em arquivos `.pcm` do MSU-1 ao lado da ROM.

Veja `AGENTS.md` para a divisão de pastas e as regras do projeto.
