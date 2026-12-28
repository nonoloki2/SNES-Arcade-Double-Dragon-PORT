# Projeto: Double Dragon (arcade) -> Super Nintendo com áudio MSU-1

Objetivo: reimplementação em C (PVSnesLib) do Double Dragon do arcade para SNES, ROM no tamanho
máximo e trilha/efeitos em arquivos `.pcm` do MSU-1.

## Regras
- Este repositório é PÚBLICO. Nunca coloque aqui ROMs, gráficos, paletas, áudio ou qualquer arquivo
  extraído do jogo (veja `.gitignore`). Só código, ferramentas e documentação nossa.
- Nunca altere nem apague `roms/` e `rip/` (ficam só na máquina, fora do Git).
- Trabalhe só nas pastas que a tarefa indicar; não mexa nas dos outros.
- Entregue código que compila; rode o build e mostre a saída.
- Commits pequenos, em português, uma tarefa por commit.
- Não invente dados do arcade: se faltar informação, pare e pergunte.

## Pastas
- `tools/msu1/`  conversor WAV -> `.pcm` MSU-1 (Python)
- `snes/src/`    código C do jogo (PVSnesLib)
- `snes/gfx/`    gráficos convertidos (gerados, fora do Git)
- `docs/`        notas técnicas (hardware do arcade, mapa de memória, decisões)

## MSU-1 (resumo)
Áudio fica em arquivos separados da ROM: `<rom>.msu` (dados) e `<rom>-<n>.pcm` (faixas: cabeçalho
`MSU1`, ponto de loop de 32 bits, PCM 16 bits estéreo 44,1 kHz). Registradores em `$2000-$2007`.
Funciona em FXPAK/SD2SNES, bsnes, Mesen2 e snes9x.
