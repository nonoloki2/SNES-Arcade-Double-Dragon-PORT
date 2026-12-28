#include "msu1.h"

#ifdef MSU1_TEST
extern volatile unsigned char msu1_test_registers[8];
#define MSU1_REG(offset) msu1_test_registers[offset]
#else
#define MSU1_REG(offset) (*(volatile unsigned char *)(0x2000 + (offset)))
#endif

#define MSU1_STATUS MSU1_REG(0)
#define MSU1_TRACK_LOW MSU1_REG(4)
#define MSU1_TRACK_HIGH MSU1_REG(5)
#define MSU1_VOLUME MSU1_REG(6)
#define MSU1_CONTROL MSU1_REG(7)

#define STATUS_AUDIO_BUSY 0x40
#define STATUS_PLAYING 0x10
#define STATUS_AUDIO_ERROR 0x08
#define CONTROL_PLAY 0x01
#define CONTROL_REPEAT 0x02
#define QUEUE_CAPACITY 8
#define LOAD_TIMEOUT_FRAMES 120

enum PlaybackState {
    IDLE,
    LOADING,
    PLAYING
};

struct Track {
    unsigned short number;
    unsigned char loop;
};

static struct Track queue[QUEUE_CAPACITY];
static struct Track current;
static struct Track background;
static unsigned char first;
static unsigned char count;
static unsigned char present;
static unsigned char effect_active;
static unsigned char load_frames;
static enum PlaybackState state;

static void select_track(unsigned short number, unsigned char loop)
{
    current.number = number;
    current.loop = loop;
    load_frames = 0;
    MSU1_TRACK_LOW = (unsigned char)number;
    MSU1_TRACK_HIGH = (unsigned char)(number >> 8);
    state = LOADING;
}

static void finish_track(void)
{
    state = IDLE;
    if (effect_active) {
        effect_active = 0;
        select_track(background.number, background.loop);
    }
}

unsigned char msu1_init(unsigned char volume)
{
    present = MSU1_REG(2) == 'S' && MSU1_REG(3) == '-' &&
              MSU1_REG(4) == 'M' && MSU1_REG(5) == 'S' &&
              MSU1_REG(6) == 'U' && MSU1_REG(7) == '1';
    msu1_stop();
    msu1_set_volume(volume);
    return present;
}

void msu1_set_volume(unsigned char volume)
{
    if (present)
        MSU1_VOLUME = volume;
}

unsigned char msu1_enqueue(unsigned short track, unsigned char loop)
{
    unsigned char slot;

    if (!present || count == QUEUE_CAPACITY)
        return 0;
    slot = (first + count) % QUEUE_CAPACITY;
    queue[slot].number = track;
    queue[slot].loop = loop;
    ++count;
    return 1;
}

unsigned char msu1_play_effect(unsigned short track)
{
    if (!present || effect_active || state != PLAYING || !current.loop)
        return 0;
    background.number = current.number;
    background.loop = current.loop;
    effect_active = 1;
    select_track(track, 0);
    return 1;
}

void msu1_stop(void)
{
    if (present)
        MSU1_CONTROL = 0;
    first = 0;
    count = 0;
    effect_active = 0;
    state = IDLE;
}

enum Msu1Event msu1_update(void)
{
    unsigned char status;

    if (!present)
        return MSU1_NO_EVENT;

    status = MSU1_STATUS;
    if (state == IDLE) {
        if (status & STATUS_AUDIO_BUSY)
            return MSU1_NO_EVENT;
        if (effect_active) {
            finish_track();
        } else if (count) {
            select_track(queue[first].number, queue[first].loop);
            first = (first + 1) % QUEUE_CAPACITY;
            --count;
        }
        return MSU1_NO_EVENT;
    }

    if (state == LOADING) {
        if (status & STATUS_AUDIO_BUSY) {
            if (++load_frames < LOAD_TIMEOUT_FRAMES)
                return MSU1_NO_EVENT;
            /* O próximo pedido aguarda o fim da leitura no hardware. */
            state = IDLE;
            return MSU1_LOAD_TIMEOUT;
        }
        if (status & STATUS_AUDIO_ERROR) {
            finish_track();
            return MSU1_TRACK_MISSING;
        }
        MSU1_CONTROL = CONTROL_PLAY | (current.loop ? CONTROL_REPEAT : 0);
        state = PLAYING;
        return MSU1_TRACK_STARTED;
    }

    if (status & STATUS_PLAYING)
        return MSU1_NO_EVENT;
    finish_track();
    return MSU1_TRACK_ENDED;
}
