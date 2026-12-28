#include <snes/background.h>
#include <snes/input.h>
#include "frame.h"

void frame_read_pads(struct FramePad pads[FRAME_PAD_COUNT])
{
    unsigned char i;
    unsigned short previous;
    unsigned short current;

    for (i = 0; i < FRAME_PAD_COUNT; ++i) {
        previous = pads[i].held;
        current = padsCurrent(i);
        pads[i].held = current;
        pads[i].pressed = current & ~previous;
        pads[i].released = previous & ~current;
    }
}

static unsigned short clamp_scroll(short position, unsigned short map_size,
                                   unsigned short view_size)
{
    unsigned short limit;

    if (position <= 0 || map_size <= view_size)
        return 0;
    limit = map_size - view_size;
    if ((unsigned short)position > limit)
        return limit;
    return (unsigned short)position;
}

void frame_scroll(unsigned char bg, short x, short y,
                  unsigned short width, unsigned short height,
                  unsigned short view_width, unsigned short view_height)
{
    if (bg < 4)
        bgSetScroll(bg, clamp_scroll(x, width, view_width),
                       clamp_scroll(y, height, view_height));
}
