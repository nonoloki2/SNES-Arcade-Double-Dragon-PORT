/* Double Dragon SNES - teste do cenario da rua (rolagem com fluxo de tiles). */
#include <snes.h>
#include "street_data.h"

extern char street_fixed, street_pal, street_objpal, street_streamidx, street_map;

#define LINHAS    30
#define VR_BG1CH  0x2000   /* 1024 slots de char 4bpp (palavras) */
#define VR_BG1MAP 0x6800   /* 64x32 */

static u8 *const banks[STREET_NBANKS] = { STREET_BANK_TABLE };
static u16 camx;
static u16 carregado;      /* proxima coluna a carregar */

static void carrega_coluna(u16 i)
{
    u8 *p;
    u16 n, k, slot, cnt, bc, addr;
    u16 *idx;

    idx = (u16 *)&street_streamidx + (u16)(i << 1);
    p = banks[idx[0]] + idx[1];
    n = *(u16 *)p; p += 2;
    for (k = 0; k < n; k++) {
        slot = *(u16 *)p; cnt = *(u16 *)(p + 2); p += 4;
        dmaCopyVram(p, VR_BG1CH + (slot << 4), cnt << 5);
        p += (cnt << 5);
    }
    bc = i & 63;
    addr = VR_BG1MAP + (bc & 31) + ((bc & 32) ? 0x400 : 0);
    dmaCopyVram7((u8 *)&street_map + (u16)(i * (LINHAS * 2)), addr, LINHAS * 2, 0x81, 0x1801);
}

int main(void)
{
    u16 pad, alvo;
    u8 cnt;

    setBrightness(0);
    setMode(BG_MODE1, 0);
    bgSetGfxPtr(0, VR_BG1CH);
    bgSetMapPtr(0, VR_BG1MAP, SC_64x32);
    bgSetDisable(1);
    bgSetDisable(2);
    dmaCopyCGram((u8 *)&street_pal, 0, 256);
    dmaCopyCGram((u8 *)&street_objpal, 128, 256);
    dmaCopyVram((u8 *)&street_fixed, VR_BG1CH, STREET_FIXED << 5);

    for (carregado = 0; carregado < 64; carregado++) carrega_coluna(carregado);
    camx = 0;
    bgSetScroll(0, 0, 8);
    bgSetEnable(0);
    setScreenOn();

    while (1) {
        pad = padsCurrent(0);
        if ((pad & KEY_RIGHT) && camx < (STREET_NCOL * 8 - 256)) camx += 2;
        WaitForVBlank();
        /* tudo que mexe na VRAM acontece aqui, logo depois do VBlank comecar */
        bgSetScroll(0, camx & 511, 8);
        alvo = (camx >> 3) + 48;
        if (alvo > STREET_NCOL) alvo = STREET_NCOL;
        cnt = 0;
        while (carregado < alvo && cnt < 2) { carrega_coluna(carregado); carregado++; cnt++; }
    }
    return 0;
}
