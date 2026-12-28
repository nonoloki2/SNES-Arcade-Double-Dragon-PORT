#include <assert.h>
#include <stdio.h>
#include <snes/sprite.h>
#include "frame.h"
#include "sprites.h"

unsigned short pad_keys[5];
static unsigned short scroll_x, scroll_y;
static unsigned char scroll_bg;
static unsigned short submitted, hidden;

void bgSetScroll(unsigned char bg, unsigned short x, unsigned short y)
{
    scroll_bg = bg;
    scroll_x = x;
    scroll_y = y;
}

void oamSet(unsigned short slot, unsigned short x, unsigned short y,
            unsigned char priority, unsigned char flip_x, unsigned char flip_y,
            unsigned short tile, unsigned char palette)
{
    assert(slot == submitted * 4);
    assert(x == 0 || x == (unsigned short)-8);
    assert(y <= 255);
    assert(priority == 0 && flip_x == 0 && flip_y == 0 && tile == 0 && palette == 0);
    ++submitted;
}

void oamSetEx(unsigned short slot, unsigned char size, unsigned char visibility)
{
    assert(slot == (submitted - 1) * 4);
    assert(size <= OBJ_LARGE && visibility == OBJ_SHOW);
}

void oamSetXY(unsigned short slot, unsigned short x, unsigned short y)
{
    assert(slot == (submitted + hidden) * 4);
    assert(x == 0x180 && y == 0);
    ++hidden;
}

static void test_two_pads(void)
{
    struct FramePad pads[FRAME_PAD_COUNT] = {{0}};

    pad_keys[0] = 0x80;
    pad_keys[1] = 0x0100;
    frame_read_pads(pads);
    assert(pads[0].held == 0x80 && pads[0].pressed == 0x80 && !pads[0].released);
    assert(pads[1].held == 0x100 && pads[1].pressed == 0x100 && !pads[1].released);
    pad_keys[1] = 0;
    frame_read_pads(pads);
    assert(pads[0].held == 0x80 && !pads[0].pressed && !pads[0].released);
    assert(!pads[1].held && !pads[1].pressed && pads[1].released == 0x100);
}

static void test_scroll(void)
{
    frame_scroll(2, 100, 500, 512, 480, 256, 224);
    assert(scroll_bg == 2 && scroll_x == 100 && scroll_y == 256);
    frame_scroll(4, 55, 71, 512, 480, 256, 224);
    assert(scroll_bg == 2 && scroll_x == 100 && scroll_y == 256);
    frame_scroll(0, -1, 15, 512, 100, 256, 224);
    assert(scroll_bg == 0 && scroll_x == 0 && scroll_y == 0);
}

static void test_oam_limits(void)
{
    struct FrameSprite sprite = {0};
    unsigned short i;

    assert(sprites_init(OBJ_SIZE8_L16, 224));
    for (i = 0; i < 128; ++i) {
        sprite.y = (i / 32) * 8;
        assert(sprites_submit(&sprite));
        if (i % 32 == 31)
            assert(!sprites_submit(&sprite));
    }
    sprite.y = 32;
    assert(!sprites_submit(&sprite));
    sprites_end();
    assert(submitted == 128 && hidden == 0);
    submitted = 0;
    sprites_begin();
    assert(sprites_submit(&sprite));
    sprites_end();
    assert(submitted == 1 && hidden == 127);
}

static void test_tiles_wrap_and_clipping(void)
{
    struct FrameSprite sprite = {0};
    unsigned char i;

    submitted = 0;
    hidden = 0;
    assert(sprites_init(OBJ_SIZE8_L16, 224));
    sprite.large = OBJ_LARGE;
    sprite.y = -8;
    for (i = 0; i < 17; ++i)
        assert(sprites_submit(&sprite));
    sprite.y = 0;
    sprite.x = -8;
    assert(!sprites_submit(&sprite));
    sprite.y = 8;
    assert(sprites_submit(&sprite));
    sprite.x = -16;
    assert(!sprites_submit(&sprite));
    sprites_end();
    assert(submitted == 18 && hidden == 110);
}

int main(void)
{
    test_two_pads();
    test_scroll();
    test_oam_limits();
    test_tiles_wrap_and_clipping();
    puts("Quadros SNES: 4 testes aprovados");
    return 0;
}
