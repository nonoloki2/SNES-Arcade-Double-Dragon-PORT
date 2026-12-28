# Plano de trabalho e divisão de responsabilidades

Quem coordena: **Claude**. Ele faz o trabalho mais importante, distribui o restante e revisa tudo o que
chega. Os demais só trabalham no que está na coluna deles.

| Quem | Papel |
|---|---|
| **Claude** | Análise do arcade, paletas e áudio (MAME), arquitetura, formatos de dados, revisão dos pull requests, integração, build final e teste em emulador |
| **Codex** | Código bem delimitado em C e Python, com testes (pastas `tools/` e `snes/src/`) |
| **Sexta-Feira (IA local)** | Trabalho de bancada na VM: conversões em lote, builds, organização de arquivos |

## Fase 1 — Pipeline de assets
- Claude: instalar o MAME na VM; extrair paletas por fase; gravar o áudio (YM2151 e ADPCM) por comando de som; definir os formatos intermediários.
- Codex: `tools/msu1/wav2msu1.py` (WAV -> `.pcm` MSU-1, com testes).
- Sexta-Feira: converter os gráficos extraídos com `gfx4snes`, gerar atlas de sprites e tiles, rodar o conversor de áudio nos arquivos gravados e conferir tamanhos.

## Fase 2 — Núcleo do motor (arte provisória, sem material do jogo)
- Codex: driver MSU-1 (`msu1.c`), gerenciador de sprites (limites do OAM: 128 no total e 32 por linha), rolagem de fundo, leitura de controles de 2 jogadores, formato de carregamento de fases.
- Claude: arquitetura do motor, interfaces entre módulos, revisão.
- Sexta-Feira: Makefile de build na VM e script que compila e informa o tamanho da ROM.

## Fase 3 — Fatia da Missão 1
- Claude: lógica fiel ao arcade (movimentos, golpes, dano, IA dos inimigos, posições e ondas), extraída do código do jogo original.
- Codex: implementar, a partir da especificação do Claude, as peças bem definidas (máquina de estados do jogador, colisões, HUD).
- Sexta-Feira: aplicar paletas e montar os arquivos de dados da fase.

## Fase 4 — Áudio MSU-1 integrado
- Claude: mapear cada evento do jogo para a faixa certa e fechar a integração.
- Codex: fila de faixas, loops, volume e efeitos.
- Sexta-Feira: gerar o conjunto final de `.pcm`.

## Fase 5 — Demais missões e dois jogadores
Mesma divisão da fase 3.

## Como trabalhar
- Uma branch por tarefa (`codex/<tarefa>`), um pull request por tarefa, nada direto na `main`.
- O Claude revisa e junta. Quem tiver dúvida sobre o arcade pergunta, sem inventar.
- Nunca commitar material do jogo original (veja `.gitignore` e `AGENTS.md`).
