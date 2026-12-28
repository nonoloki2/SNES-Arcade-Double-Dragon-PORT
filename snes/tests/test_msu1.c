#include <assert.h>
#include <stdio.h>
#include "msu1.h"

volatile unsigned char msu1_test_registers[8];

static void connect_device(void)
{
    const char signature[] = "S-MSU1";
    unsigned char i;

    msu1_test_registers[0] = 0;
    for (i = 0; i < 6; ++i)
        msu1_test_registers[i + 2] = signature[i];
    assert(msu1_init(200));
    assert(msu1_test_registers[6] == 200);
}

static void test_absent_device(void)
{
    assert(!msu1_init(200));
    assert(!msu1_enqueue(1, 0));
    assert(!msu1_play_effect(1));
    msu1_set_volume(100);
    msu1_stop();
    assert(msu1_test_registers[6] == 0);
    assert(msu1_update() == MSU1_NO_EVENT);
}

static void test_fifo_and_missing_track(void)
{
    unsigned short i;

    connect_device();
    for (i = 0; i < 8; ++i)
        assert(msu1_enqueue(0x1200 + i, 0));
    assert(!msu1_enqueue(0x1300, 0));
    for (i = 0; i < 9; ++i) {
        assert(msu1_update() == MSU1_NO_EVENT);
        assert(msu1_test_registers[4] == i);
        assert(msu1_test_registers[5] == 0x12);
        if (i == 0) {
            assert(msu1_enqueue(0x1208, 0));
            msu1_test_registers[0] = 0x08;
            assert(msu1_update() == MSU1_TRACK_MISSING);
            msu1_test_registers[0] = 0;
        } else {
            assert(msu1_update() == MSU1_TRACK_STARTED);
            assert(msu1_test_registers[7] == 1);
            msu1_test_registers[0] = 0x10;
            assert(msu1_update() == MSU1_NO_EVENT);
            msu1_test_registers[0] = 0;
            assert(msu1_update() == MSU1_TRACK_ENDED);
        }
    }
}

static void test_loop_and_effect(void)
{
    connect_device();
    assert(msu1_enqueue(3, 1));
    assert(msu1_enqueue(5, 0));
    assert(msu1_update() == MSU1_NO_EVENT);
    msu1_test_registers[0] = 0x40;
    assert(msu1_update() == MSU1_NO_EVENT);
    assert(msu1_test_registers[7] == 0);
    msu1_test_registers[0] = 0;
    assert(msu1_update() == MSU1_TRACK_STARTED);
    assert(msu1_test_registers[7] == 3);
    assert(msu1_play_effect(4));
    assert(!msu1_play_effect(6));
    assert(msu1_test_registers[4] == 4);
    assert(msu1_update() == MSU1_TRACK_STARTED);
    assert(msu1_test_registers[7] == 1);
    assert(msu1_update() == MSU1_TRACK_ENDED);
    assert(msu1_test_registers[4] == 3);
    assert(msu1_update() == MSU1_TRACK_STARTED);
    assert(msu1_test_registers[7] == 3);
    msu1_set_volume(0);
    assert(msu1_test_registers[6] == 0);
    msu1_stop();
    assert(msu1_test_registers[7] == 0);
    assert(msu1_update() == MSU1_NO_EVENT);
    assert(msu1_test_registers[4] == 3);
}

static void test_effect_timeout(void)
{
    unsigned char frames;

    connect_device();
    assert(msu1_enqueue(1, 1));
    assert(msu1_update() == MSU1_NO_EVENT);
    assert(msu1_update() == MSU1_TRACK_STARTED);
    assert(msu1_play_effect(2));
    msu1_test_registers[0] = 0x40;
    for (frames = 0; frames < 119; ++frames)
        assert(msu1_update() == MSU1_NO_EVENT);
    assert(msu1_update() == MSU1_LOAD_TIMEOUT);
    assert(msu1_update() == MSU1_NO_EVENT);
    assert(msu1_test_registers[4] == 2);
    msu1_test_registers[0] = 0;
    assert(msu1_update() == MSU1_NO_EVENT);
    assert(msu1_test_registers[4] == 1);
    assert(msu1_update() == MSU1_TRACK_STARTED);
    assert(msu1_test_registers[7] == 3);
}

int main(void)
{
    test_absent_device();
    test_fifo_and_missing_track();
    test_loop_and_effect();
    test_effect_timeout();
    puts("MSU-1: 4 testes aprovados");
    return 0;
}
