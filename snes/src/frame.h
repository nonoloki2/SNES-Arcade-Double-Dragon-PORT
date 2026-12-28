#ifndef SNES_FRAME_H
#define SNES_FRAME_H

#define FRAME_PAD_COUNT 2

struct FramePad {
    unsigned short held;
    unsigned short pressed;
    unsigned short released;
};

/* O chamador conserva o vetor, inicialmente zerado, entre quadros. */
void frame_read_pads(struct FramePad pads[FRAME_PAD_COUNT]);

/* Camada BG de 0 a 3. As dimensões e coordenadas são medidas em pixels. */
void frame_scroll(unsigned char bg, short x, short y,
                  unsigned short width, unsigned short height,
                  unsigned short view_width, unsigned short view_height);

#endif
