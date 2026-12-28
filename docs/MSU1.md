# Driver de áudio MSU-1

Inclua `msu1.h` e compile `snes/src/msu1.c` com o restante do programa. Chame
`msu1_init(255)` para detectar o periférico e iniciar com volume máximo. A fila
aceita oito pedidos além da faixa atual. Chame `msu1_update()` uma vez por quadro
para avançar o carregamento e receber eventos de abertura, fim de faixa, arquivo
indisponível e tempo excedido. O limite de carregamento é de 120 quadros.

`msu1_enqueue(numero, 0)` coloca uma reprodução única no fim da fila.
`msu1_enqueue(numero, 1)` repete a faixa a partir do ponto indicado no arquivo PCM.
O loop ocupa o leitor até que o chamador execute `msu1_stop()`, que também limpa
a fila. `msu1_play_effect(numero)` toca um efeito sobre um loop em andamento.
Ao terminar o efeito, a faixa em loop volta do começo. O MSU-1 oferece um único
fluxo de áudio. Efeitos simultâneos podem usar o SPC700.

Compile o driver com 816-tcc e execute o teste de registradores com um compilador C
do ambiente de desenvolvimento:

```sh
816-tcc -c -o msu1.asm snes/src/msu1.c
cc -std=c99 -Wall -Wextra -Werror -DMSU1_TEST -Isnes/src snes/src/msu1.c snes/tests/test_msu1.c -o test_msu1
./test_msu1
```

Os testes usam registradores simulados. O driver pressupõe que as chamadas vêm de
um único contexto, como o laço principal do programa.

[Mapa de registradores do SNES e do MSU-1](https://sneslab.net/wiki/List_of_SNES_hardware_registers)
