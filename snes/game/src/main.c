/* Double Dragon SNES - cenario da rua + Billy jogavel (versao de montagem; valores marcados TODO(arcade) sao provisorios). */
#include <snes.h>
#include "street_data.h"
#include "actors_data.h"
#include "hud_data.h"
#include "res/soundbank.h"
extern char SOUNDBANK__0, SOUNDBANK__1;
enum { SFX_SOCO1, SFX_SOCO2, SFX_SOCO3, SFX_QUEDA, SFX_DANO, SFX_8D, SFX_INICIO, SFX_99, SFX_MOEDA };
static void sfx(u8 n) { spcEffect(8, n, 15 * 16 + 8); }

extern char hud_chars, hud_pal;
extern char street_fixed, street_pal, street_objpal, street_streamidx, street_map, actors_obj;

#define LINHAS    30
#define VR_BG1CH  0x2000   /* 1024 slots de char 4bpp (palavras) */
#define VR_BG1MAP 0x6800   /* 64x32 */
/* MSU-1: musica em PCM de 44,1 kHz estereo vinda do cartucho (faixa N = <rom>-N.pcm) */
#define MSU_STATUS  (*(vuint8 *)0x2000)
#define MSU_TRACK_L (*(vuint8 *)0x2004)
#define MSU_TRACK_H (*(vuint8 *)0x2005)
#define MSU_VOLUME  (*(vuint8 *)0x2006)
#define MSU_CONTROL (*(vuint8 *)0x2007)
#define VR_HUDMAP 0x6000   /* BG2: 32x32 */
#define VR_HUDCH  0x7000
#define BGY       8        /* a tela do SNES (224) mostra as linhas 8..232 das 240 do arcade */

static u8 *const banks[STREET_NBANKS] = { STREET_BANK_TABLE };
static u16 camx;
static u16 carregado;

/* ---- Billy ---- */
enum { E_PARADO, E_ANDAR, E_SOCO, E_CHUTE, E_PULO, E_DANO, E_CAIDO };
typedef struct {
    s16 x, y;          /* mundo: x em pixels, y = linha dos pes (tela do arcade) */
    s16 z, vz;         /* altura do pulo */
    u8 dir;            /* 0 direita, 1 esquerda */
    u8 est, quadro, tempo;
    u8 tipo, pal, hp, golpe;   /* tipo 0 Billy, 1 Williams */
} Ator;
static Ator billy;
#define NINI 3
static Ator ini[NINI];

/* ---- HUD (BG2) com a fonte do arcade ---- */
static u16 hud[32 * 32];
static u8 hud_sujo;
static u16 pontos, tempo, quadros_tempo;
static u8 vidas = 1;
#define HUDCEL(ch) ((ch) | (6 << 10) | (1 << 13))
static void hput(u8 m, u8 c, u8 ch) { hud[m * 32 + c] = HUDCEL(ch); }
static void hnum(u8 m, u8 c, u16 v, u8 n, u8 base)   /* n digitos, zeros a esquerda viram vazio */
{
    u8 i; u8 ligado = 0;
    for (i = 0; i < n; i++) {
        u16 d = 1, k; u8 dig;
        for (k = 1; k < n - i; k++) d *= 10;
        dig = (v / d) % 10;
        if (dig || ligado || i == n - 1) { hput(m, c + i, base + dig); ligado = 1; }
        else hput(m, c + i, H_BRANCO);
    }
}
static void hud_texto(u8 m, u8 c, const char *t)
{
    while (*t) { if (*t >= 'A' && *t <= 'Z') hput(m, c, H_L_A + (*t - 'A')); else if (*t >= '0' && *t <= '9') hput(m, c, H_D0 + (*t - '0')); c++; t++; }
}
static void hud_monta(u8 hp)
{
    u8 i;
    hud_texto(2, 2, "1P");
    hnum(2, 5, pontos, 6, H_D0);
    hud_texto(2, 12, "HI");
    hud_texto(2, 15, "20000");
    hput(4, 13, H_TIME0); hput(4, 14, H_TIME1); hput(4, 15, H_TIME2); hput(4, 16, H_TIME3);
    hnum(4, 17, tempo, 2, H_G0); hnum(5, 17, tempo, 2, H_GB0);
    hput(5, 13, H_TIMEB0); hput(5, 14, H_TIMEB1); hput(5, 15, H_TIMEB2); hput(5, 16, H_TIMEB3);
    hput(26, 2, H_ROSTO0); hput(26, 3, H_ROSTO1); hput(27, 2, H_ROSTO2); hput(27, 3, H_ROSTO3);
    hput(26, 4, H_VIDAS);
    for (i = 0; i < 5; i++) hput(26, 5 + i, ((hp + 1) >> 1) > i ? H_BARRA1 : H_BARRA0);
    hud_texto(26, 12, "CREDIT");
    hud_sujo = 3;
}

static void msu_toca(u8 faixa, u8 repete)
{
    if ((MSU_STATUS & 7) != 1) return;                 /* sem MSU-1: segue em silencio */
    MSU_TRACK_L = faixa; MSU_TRACK_H = 0;
    while (MSU_STATUS & 0x40) { }                      /* espera o servico carregar a faixa */
    if (MSU_STATUS & 0x08) return;                     /* faixa inexistente */
    MSU_VOLUME = 0xFF;
    MSU_CONTROL = repete ? 3 : 1;
}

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

static u8 anim_de(u8 tipo, u8 est, u8 dir)
{
    static const u8 base[2][7] = {
        { A_BILLY_PARADO_D, A_BILLY_ANDAR_D, A_BILLY_SOCO_D, A_BILLY_CHUTE_D, A_BILLY_PULO_D, A_BILLY_DANO_D, A_BILLY_CAIDO_D },
        { A_WILLIAMS_PARADO_D, A_WILLIAMS_ANDAR_D, A_WILLIAMS_SOCO_D, A_WILLIAMS_SOCO_D, A_WILLIAMS_PARADO_D, A_WILLIAMS_DANO_D, A_WILLIAMS_CAIDO_D } };
    return base[tipo][est] + dir;
}

static u8 slot_oam;     /* proxima entrada do OAM (x4) */

static void desenha(Ator *a, u8 pal)
{
    u8 an = anim_de(a->tipo, a->est, a->dir);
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

/* sombra: elipse preta com matematica de cores (media com o fundo = fundo escurecido) */
static void sombra(Ator *a)
{
    s16 sx = a->x - camx - 2, sy = a->y - 8 - BGY;
    if (sx > -32 && sx < 256 && slot_oam < 126 * 4) {
        oamSet(slot_oam, sx, sy, 3, 0, 0, SOMBRA0_TILE | ((u16)SOMBRA0_NAME << 8), 7);
        oamSetEx(slot_oam, OBJ_SMALL, OBJ_SHOW); slot_oam += 4;
        oamSet(slot_oam, sx + 16, sy, 3, 0, 0, SOMBRA1_TILE | ((u16)SOMBRA1_NAME << 8), 7);
        oamSetEx(slot_oam, OBJ_SMALL, OBJ_SHOW); slot_oam += 4;
    }
}

static void atualiza_billy(u16 pad)
{
    Ator *b = &billy;
    b->tempo++;
    if (b->est == E_DANO) { if (b->tempo > 16) { b->est = E_PARADO; b->tempo = 0; } return; }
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

static s16 absw(s16 v) { return v < 0 ? -v : v; }

/* alcance do golpe do Billy: acerta quem esta na frente, perto na profundidade */
static void golpes_billy(void)
{
    u8 i;
    Ator *b = &billy;
    if ((b->est != E_SOCO && b->est != E_CHUTE) || b->tempo != 5) return;
    for (i = 0; i < NINI; i++) {
        Ator *e = &ini[i];
        s16 dx = e->x - b->x;
        if (e->est == E_CAIDO || e->hp == 0) continue;
        if (absw(e->y - b->y) > 12) continue;
        if ((b->dir == 0 && dx > 0 && dx < 46) || (b->dir == 1 && dx < 0 && dx > -46)) {
            e->hp = (e->hp > 1) ? e->hp - 1 : 0;     /* TODO(arcade): dano e vida reais */
            sfx(e->hp ? (e->golpe & 1 ? SFX_SOCO1 : SFX_SOCO2) : SFX_QUEDA);
            pontos += e->hp ? 100 : 1000;      /* TODO(arcade): pontuacao real */
            e->est = e->hp ? E_DANO : E_CAIDO; e->tempo = 0;
            e->x += (b->dir == 0) ? 6 : -6;
        }
    }
}

static void atualiza_ini(Ator *e)
{
    s16 dx = billy.x - e->x, dy = billy.y - e->y;
    e->tempo++;
    if (e->est == E_CAIDO) {
        if (e->tempo > 70) {                         /* some e volta mais adiante */
            e->hp = 3; e->est = E_ANDAR; e->tempo = 0;
            e->x = camx + 256 + (e->golpe & 3) * 24; e->golpe++;
        }
        return;
    }
    if (e->est == E_DANO) { if (e->tempo > 14) { e->est = E_ANDAR; e->tempo = 0; } return; }
    if (e->est == E_SOCO) {
        if (e->tempo == 8 && absw(dx) < 40 && absw(dy) < 14 && billy.est != E_DANO) {
            billy.est = E_DANO; billy.tempo = 0; billy.x += (dx > 0) ? 5 : -5; sfx(SFX_DANO);
            if (billy.hp > 1) billy.hp--; else { billy.hp = 10; if (vidas > 1) vidas--; }   /* TODO(arcade): vida real */
        }
        if (e->tempo > 22) { e->est = E_ANDAR; e->tempo = 0; }
        return;
    }
    e->dir = dx < 0;
    if (absw(dx) < 30 && absw(dy) < 8 && billy.est != E_DANO && (e->tempo & 31) == 0) { e->est = E_SOCO; e->tempo = 0; return; }
    e->est = E_ANDAR;
    if (absw(dx) > 26) e->x += (dx > 0) ? 1 : -1;
    if (dy > 2) e->y++; else if (dy < -2) e->y--;
    if ((e->tempo & 7) == 0) e->quadro++;
}

int main(void)
{
    u16 pad, alvo, k, pts_ant = 0;
    u8 hp_ant = 0;
    u8 cnt;

    spcBoot();
    spcSetBank(&SOUNDBANK__1);
    spcSetBank(&SOUNDBANK__0);
    spcStop();
    for (k = 0; k < 9; k++) spcLoadEffect(k);
    setBrightness(0);
    setMode(BG_MODE1, 0);
    bgSetGfxPtr(0, VR_BG1CH);
    bgSetMapPtr(0, VR_BG1MAP, SC_64x32);
    bgSetGfxPtr(1, VR_HUDCH);
    bgSetMapPtr(1, VR_HUDMAP, SC_32x32);
    bgSetDisable(2);
    dmaCopyCGram((u8 *)&street_pal, 0, 256);
    dmaCopyCGram((u8 *)&hud_pal, 96, 32);
    dmaCopyVram((u8 *)&hud_chars, VR_HUDCH, HUD_NCHARS << 5);
    dmaCopyVram((u8 *)&street_fixed, VR_BG1CH, STREET_FIXED << 5);

    oamInitGfxSet((u8 *)&actors_obj, 16384, (u8 *)&street_objpal, 256, 0, 0x0000, OBJ_SIZE16_L32);
    dmaCopyCGram((u8 *)&street_objpal, 128, 256);

    for (carregado = 0; carregado < 64; carregado++) carrega_coluna(carregado);
    camx = 0;
    billy.x = 60; billy.y = 200; billy.z = 0; billy.dir = 0; billy.est = E_PARADO; billy.tipo = 0;
    for (k = 0; k < NINI; k++) {
        ini[k].tipo = 1; ini[k].hp = 3; ini[k].est = E_ANDAR; ini[k].dir = 1; ini[k].golpe = k;
        ini[k].x = 330 + k * 90; ini[k].y = 176 + k * 18;
    }
    bgSetScroll(0, 0, BGY);
    bgSetEnable(0);
    bgSetEnable(1);
    bgSetScroll(1, 0, BGY);
    tempo = 70; quadros_tempo = 0; billy.hp = 10;
    hud_monta(billy.hp);
    dmaCopyVram((u8 *)hud, VR_HUDMAP, 2048); hud_sujo = 0;
    /* matematica de cores: OBJ das paletas 4-7 faz media com o BG1 (sub-tela) */
    REG_CGADD = 241; *(vuint8 *)0x2122 = 0; *(vuint8 *)0x2122 = 0;     /* cor 1 da paleta 7 do OBJ = preto */
    *(vuint8 *)0x2130 = 0x02; *(vuint8 *)0x2131 = 0x50; *(vuint8 *)0x212D = 0x01; REG_TM = 0x13;
    setScreenOn();
    sfx(SFX_INICIO);
    msu_toca(5, 1);                                      /* trilha da Missao 1 */

    while (1) {
        pad = padsCurrent(0);
        atualiza_billy(pad);
        /* a camera segue o Billy quando ele passa do meio da tela (so para a direita, como no arcade) */
        if (billy.x - (s16)camx > 120 && camx < (STREET_NCOL * 8 - 256)) camx = billy.x - 120;
        if (billy.x < (s16)camx + 8) billy.x = camx + 8;
        slot_oam = 0;
        oamClear(0, 0);
        for (k = 0; k < NINI; k++) { atualiza_ini(&ini[k]); }
        golpes_billy();
        quadros_tempo++;
        if (quadros_tempo >= 60) { quadros_tempo = 0; if (tempo) tempo--; hud_sujo = 2; }
        if (hp_ant != billy.hp || pts_ant != pontos) hud_sujo = 2;
        if (hud_sujo == 2) { hud_monta(billy.hp); hud_sujo = 3; hp_ant = billy.hp; pts_ant = pontos; }
        {
            /* do mais proximo da camera (y maior) ao mais distante: o indice menor do OAM fica na frente */
            Ator *ord[NINI + 1];
            u8 a, b, n = 0;
            ord[n++] = &billy;
            for (k = 0; k < NINI; k++) ord[n++] = &ini[k];
            for (a = 1; a < n; a++) { Ator *t = ord[a]; b = a; while (b > 0 && ord[b - 1]->y < t->y) { ord[b] = ord[b - 1]; b--; } ord[b] = t; }
            for (a = 0; a < n; a++) desenha(ord[a], ord[a]->tipo ? 2 : 0);
            for (a = 0; a < n; a++) if (ord[a]->est != E_CAIDO || ord[a]->tempo < 60) sombra(ord[a]);
        }
        for (k = slot_oam; k < 128 * 4; k += 4) oamSetVisible(k, OBJ_HIDE);
        WaitForVBlank();
        bgSetScroll(0, camx & 511, BGY);
        if (hud_sujo == 3) { dmaCopyVram((u8 *)hud, VR_HUDMAP, 2048); hud_sujo = 0; }
        alvo = (camx >> 3) + 48;
        if (alvo > STREET_NCOL) alvo = STREET_NCOL;
        cnt = 0;
        while (carregado < alvo && cnt < 2) { carrega_coluna(carregado); carregado++; cnt++; }
    }
    return 0;
}
