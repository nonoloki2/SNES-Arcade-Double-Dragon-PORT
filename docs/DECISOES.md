# Decisões de implementação

- O conversor usa a biblioteca padrão do Python 3.9+ e aceita WAV PCM de 16 bits a 44,1 kHz em mono ou estéreo. A preparação da taxa de amostragem fica a cargo da exportação do WAV.

## Conversor MSU-1

```powershell
python tools/msu1/wav2msu1.py entrada.wav demo-1.pcm --loop-frame 44100
python -m unittest discover -s tools/msu1 -v
```

O ponto do loop é um índice de quadro a partir de zero. Em estéreo, um quadro contém
as amostras esquerda e direita. O exemplo começa a repetir a partir de um segundo e
requer um WAV com duração superior a um segundo. O padrão é o primeiro quadro.
O comando substitui uma faixa existente após validar e gravar a nova faixa inteira.

Cada faixa tem oito bytes de cabeçalho e quatro bytes por quadro. Ao lado de
`demo.sfc`, coloque `demo.msu` e uma faixa `demo-N.pcm` por número usado pelo driver.
