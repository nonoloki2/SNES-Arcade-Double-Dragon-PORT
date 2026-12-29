/* Double Dragon SNES - cenario da rua + Billy jogavel (versao de montagem; valores marcados TODO(arcade) sao provisorios). */
#include <snes.h>
#include "street_data.h"
#include "actors_data.h"

extern char street_fixed, street_pal, street_objpal, street_streamidx, street_map, actors_obj;

#define LINHAS    30
#define VR_BG1CH  0x2000   /* 1024 slots de char 4bpp (palavras) */
#define VR_BG1MAP 0x6800   /* 64x32 */
#define BGY       8        /* a tela do SNES (224) mostra as linhas 8..232 das 240 do arcade */

static u8 *const banks[STREET_NBANKS] = { STREET_BANK_TABLE };
static u16 camx;
static u16 carregado;

/* ---- Billy ---- */
enum { E_PARADO, E_ANDAR, E_SOCO, E_CHUTE, E_PULO, E_DANO };
typedef struct {
    s16 x, y;          /* mundo: x em pixels, y = linha dos pes (tela do arcade) */
    s16 z, vz;         /* altura do pulo */
    u8 dir;            /* 0 direita, 1 esquerda */
    u8 est, quadro, tempo;
} Ator;
static Ator billy;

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

static u8 anim_de(u8 est, u8 dir)
{
    static const u8 base[6] = { A_PARADO_D, A_ANDAR_D, A_SOCO_D, A_CHUTE_D, A_PULO_D, A_DANO_D };
    return base[est] + dir;
}

static u8 slot_oam;     /* proxima entrada do OAM (x4) */

static void desenha(Ator *a, u8 pal)
{
    u8 an = anim_de(a->est, a->dir);
    u8 pose = anim_first[an] + (a->quadro % anim_count[an]);
    const PieceS *p = &actor_pieces[actor_pose_off[pose]];
    s16 sx = a->x - camx;
    s16 sy = a->y - 64 - a->z - BGY;
    while (p->attr != 0xFF) {
        s16 px = sx + p->dx, py = sy + p->dy;
        if (px > -16 && px < 256 && slot_oam < 124 * 4) {
            oamSet(slot_oam, px, py, 3, (p->attr >> 6) & 1, (p->attr >> 7) & 1,
                   p->tile | ((u16)(p->attr & 1) << 8), pal);
            oamSetEx(slot_oam, OBJ_SMALL, OBJ_SHOW);
            slot_oam += 4;
        }
        p++;
    }
}

static void atualiza_billy(u16 pad)
{
    Ator *b = &billy;
    b->tempo++;
    if (b->est == E_SOCO || b->est == E_CHUTE) {
        if (b->tempo > 14) { b->est = E_PARADO; b->tempo = 0; }
        return;
    }
    if (b->est == E_PULO) {
        b->z += b->vz; b->vz--;                 /* TODO(arcade): gravidade e altura reais */
        if (pad & KEY_RIGHT) { b->x += 2; b->dir = 0; }
        if (pad & KEY_LEFT)  { b->x -= 2; b->dir = 1; }
        if (b->z <= 0) { b->z = 0; b->est = E_PARADO; b->tempo = 0; }
        return;
    }
    if (pad & KEY_Y) { b->est = E_SOCO; b->tempo = 0; b->quadro = 0; return; }
    if (pad & KEY_B) { b->est = E_CHUTE; b->tempo = 0; return; }
    if (pad & KEY_A) { b->est = E_PULO; b->z = 0; b->vz = 7; b->tempo = 0; return; }
    {
        u8 mov = 0;
        if (pad & KEY_RIGHT) { b->x += 1; b->dir = 0; mov = 1; }
        if (pad & KEY_LEFT)  { b->x -= 1; b->dir = 1; mov = 1; }
        if (pad & KEY_UP)    { if (b->y > 160) b->y -= 1; mov = 1; }
        if (pad & KEY_DOWN)  { if (b->y < 222) b->y += 1; mov = 1; }
        if (mov) { b->est = E_ANDAR; if ((b->tempo & 7) == 0) b->quadro++; }
        else { b->est = E_PARADO; b->quadro = 0; }
    }
}

int main(void)
{
    u16 pad, alvo, k;
    u8 cnt;

    setBrightness(0);
    setMode(BG_MODE1, 0);
    bgSetGfxPtr(0, VR_BG1CH);
    bgSetMapPtr(0, VR_BG1MAP, SC_64x32);
    bgSetDisable(1);
    bgSetDisable(2);
    dmaCopyCGram((u8 *)&street_pal, 0, 256);
    dmaCopyVram((u8 *)&street_fixed, VR_BG1CH, STREET_FIXED << 5);

    oamInitGfxSet((u8 *)&actors_obj, 16384, (u8 *)&street_objpal, 256, 0, 0x0000, OBJ_SIZE16_L32);
    dmaCopyCGram((u8 *)&street_objpal, 128, 256);

    for (carregado = 0; carregado < 64; carregado++) carrega_coluna(carregado);
    camx = 0;
    billy.x = 60; billy.y = 200; billy.z = 0; billy.dir = 0; billy.est = E_PARADO;
    bgSetScroll(0, 0, BGY);
    bgSetEnable(0);
    setScreenOn();

    while (1) {
        pad = padsCurrent(0);
        atualiza_billy(pad);
        /* a camera segue o Billy quando ele passa do meio da tela (so para a direita, como no arcade) */
        if (billy.x - (s16)camx > 120 && camx < (STREET_NCOL * 8 - 256)) camx = billy.x - 120;
        if (billy.x < (s16)camx + 8) billy.x = camx + 8;
        slot_oam = 0;
        oamClear(0, 0);
        desenha(&billy, 0);
        for (k = slot_oam; k < 128 * 4; k += 4) oamSetVisible(k, OBJ_HIDE);
        WaitForVBlank();
        bgSetScroll(0, camx & 511, BGY);
        alvo = (camx >> 3) + 48;
        if (alvo > STREET_NCOL) alvo = STREET_NCOL;
        cnt = 0;
        while (carregado < alvo && cnt < 2) { carrega_coluna(carregado); carregado++; cnt++; }
    }
    return 0;
}
