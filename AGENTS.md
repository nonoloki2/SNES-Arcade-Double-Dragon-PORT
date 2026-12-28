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
- Dados do arcade (tabelas, valores exatos): nunca invente. Se faltarem, registre a lacuna em `docs/LACUNAS.md`, use um valor provisório marcado com `TODO(arcade)` e CONTINUE com o resto da tarefa.

## Pastas
- `tools/msu1/`  conversor WAV -> `.pcm` MSU-1 (Python)
- `snes/src/`    código C do jogo (PVSnesLib)
- `snes/gfx/`    gráficos convertidos (gerados, fora do Git)
- `docs/`        notas técnicas (hardware do arcade, mapa de memória, decisões)

## MSU-1 (resumo)
Áudio fica em arquivos separados da ROM: `<rom>.msu` (dados) e `<rom>-<n>.pcm` (faixas: cabeçalho
`MSU1`, ponto de loop de 32 bits, PCM 16 bits estéreo 44,1 kHz). Registradores em `$2000-$2007`.
Funciona em FXPAK/SD2SNES, bsnes, Mesen2 e snes9x.

## Autonomia (muito importante)
- Execute a tarefa até o fim, sem parar para pedir confirmação, anunciar o plano ou perguntar "posso continuar?". As ações dentro do repositório já estão autorizadas.
- Decisões pequenas de implementação são suas: escolha a melhor opção, registre em `docs/DECISOES.md` (uma linha) e siga em frente.
- Só pare em dois casos: (1) a tarefa está concluída e verificada; (2) algo realmente impossível de resolver sozinho (por exemplo, falta de acesso ou ferramenta). Nesse caso explique o bloqueio em uma frase e diga o que já foi feito.
- Se um comando falhar, diagnostique e tente outro caminho antes de desistir.
- Ao concluir, abra o pull request e escreva um resumo curto: o que foi feito, como testar, o que ficou pendente.
