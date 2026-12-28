#ifndef SNES_FRAME_SPRITES_H
#define SNES_FRAME_SPRITES_H

struct FrameSprite {
    short x;
    short y;
    unsigned short tile;
    unsigned char large;
    unsigned char palette;
    unsigned char priority;
    unsigned char flip_x;
    unsigned char flip_y;
};

/* Use o mesmo modo OBJ_SIZE* já configurado na PPU e 224 ou 239 linhas. */
unsigned char sprites_init(unsigned char mode, unsigned char visible_lines);
void sprites_begin(void);
/* Envie primeiro os sprites de maior prioridade na seleção do quadro. */
unsigned char sprites_submit(const struct FrameSprite *sprite);
/* Limpa os slots não usados antes da transferência do OAM em VBlank. */
void sprites_end(void);

#endif
