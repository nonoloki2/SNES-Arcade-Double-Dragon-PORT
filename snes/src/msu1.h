#ifndef SNES_MSU1_H
#define SNES_MSU1_H

enum Msu1Event {
    MSU1_NO_EVENT,
    MSU1_TRACK_STARTED,
    MSU1_TRACK_ENDED,
    MSU1_TRACK_MISSING,
    MSU1_LOAD_TIMEOUT
};

/* Inicializa o leitor e retorna 1 se o MSU-1 estiver presente. */
unsigned char msu1_init(unsigned char volume);
void msu1_set_volume(unsigned char volume);

/* Enfileira uma faixa. Retorna 0 quando não há espaço ou hardware. */
unsigned char msu1_enqueue(unsigned short track, unsigned char loop);

/* Toca um efeito sobre uma faixa em loop, que voltará do começo.
 * Retorna 0 se já houver um efeito ou se o leitor não estiver em loop.
 */
unsigned char msu1_play_effect(unsigned short track);

/* Para a reprodução e limpa a fila. */
void msu1_stop(void);

/* Chame uma vez por quadro, sempre no mesmo contexto. */
enum Msu1Event msu1_update(void);

#endif
