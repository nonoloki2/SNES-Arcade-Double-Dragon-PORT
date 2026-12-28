#include <snes/sprite.h>
#include "sprites.h"

#define MAX_SPRITES 128
#define MAX_LINES 239
#define MAX_PER_LINE 32
#define MAX_TILES_PER_LINE 34
#define SCREEN_WIDTH 256

static const unsigned char small_sizes[] = {8, 8, 8, 16, 16, 32};
static const unsigned char large_sizes[] = {16, 32, 64, 32, 64, 64};
static unsigned char sprite_counts[MAX_LINES];
static unsigned char tile_counts[MAX_LINES];
static unsigned char sizes[2];
static unsigned char lines;
static unsigned char used;
static unsigned char previous;

unsigned char sprites_init(unsigned char mode, unsigned char visible_lines)
{
    unsigned char index = mode >> 5;

    if ((mode & 31) || index >= sizeof small_sizes ||
        (visible_lines != 224 && visible_lines != 239))
        return 0;
    sizes[OBJ_SMALL] = small_sizes[index];
    sizes[OBJ_LARGE] = large_sizes[index];
    lines = visible_lines;
    previous = MAX_SPRITES;
    sprites_begin();
    return 1;
}

void sprites_begin(void)
{
    unsigned char line;

    /* PVSnesLib não tem string.h: zera à mão. */
    used = 0;
    for (line = 0; line < lines; line++) {
        sprite_counts[line] = 0;
        tile_counts[line] = 0;
    }
}

unsigned char sprites_submit(const struct FrameSprite *sprite)
{
    short start, end, line, x;
    unsigned short slot;
    unsigned char tile_width, size, tiles = 0;

    if (!lines || used == MAX_SPRITES || sprite->large > OBJ_LARGE ||
        sprite->priority > 3 || sprite->palette > 7 || sprite->tile > 511)
        return 0;
    size = sizes[sprite->large];
    if (sprite->x <= -size || sprite->x >= SCREEN_WIDTH ||
        sprite->y <= -size || sprite->y >= lines)
        return 0;

    for (tile_width = 0; tile_width < size; tile_width += 8) {
        x = sprite->x + tile_width;
        if (x > -8 && x < SCREEN_WIDTH)
            ++tiles;
    }

    /* A posição Y em OAM dá a volta ao passar de 255 para 0. */
    start = sprite->y;
    end = start + size;
    for (line = start; line < end; ++line) {
        unsigned char wrapped = (unsigned char)line;
        if (wrapped < lines &&
            (sprite_counts[wrapped] == MAX_PER_LINE ||
             tile_counts[wrapped] + tiles > MAX_TILES_PER_LINE))
            return 0;
    }
    for (line = start; line < end; ++line) {
        unsigned char wrapped = (unsigned char)line;
        if (wrapped < lines) {
            ++sprite_counts[wrapped];
            tile_counts[wrapped] += tiles;
        }
    }

    slot = (unsigned short)used * 4;
    oamSet(slot, (unsigned short)sprite->x, (unsigned char)sprite->y,
           sprite->priority, sprite->flip_x != 0, sprite->flip_y != 0,
           sprite->tile, sprite->palette);
    oamSetEx(slot, sprite->large, OBJ_SHOW);
    ++used;
    return 1;
}

void sprites_end(void)
{
    unsigned char i;

    for (i = used; i < previous; ++i) {
        unsigned short slot = (unsigned short)i * 4;
        /* X = -128 mantém qualquer tamanho fora da tela. */
        oamSetXY(slot, 0x180, 0);
    }
    previous = used;
}
