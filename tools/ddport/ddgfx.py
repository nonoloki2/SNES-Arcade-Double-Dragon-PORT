"""Gráficos do Double Dragon (arcade) a partir das folhas de índices extraídas (rip/gfx/*.png) e das capturas do MAME.

Layout do MAME (ddragon.cpp):
  * fundo: tilemap 32x32 de blocos 16x16; 2 bytes por bloco (atributo, código baixo); código = baixo + (attr&7)<<8,
    paleta = (attr>>3)&7, flipx = attr&0x40, flipy = attr&0x80; ordem (col&15)+((row&15)<<4)+((col&16)<<4)+((row&16)<<5)
  * sprites: 5 bytes (y, attr, código baixo, cor/código alto, x); paletas a partir da cor 128; fundo a partir de 256
  * paleta: 512 cores xBGR444, byte baixo em 0x000.., alto em 0x200..
"""
import os
import numpy as np
from PIL import Image

RIP = os.environ.get("DD_RIP", os.path.join(os.path.dirname(__file__), "..", "..", "rip", "gfx"))


def _folha(nome, w, h, cols):
    im = np.array(Image.open(os.path.join(RIP, nome)))
    if im.ndim == 3:
        im = im[:, :, 0] // 17
    n = (im.shape[0] // h) * cols
    t = im.reshape(im.shape[0] // h, h, cols, w).transpose(0, 2, 1, 3).reshape(n, h, w)
    return t


_cache = {}


def tiles():
    if "t" not in _cache:
        _cache["t"] = _folha("tiles.png", 16, 16, 64)
    return _cache["t"]


def sprites():
    if "s" not in _cache:
        _cache["s"] = _folha("sprites.png", 16, 16, 64)
    return _cache["s"]


def chars():
    if "c" not in _cache:
        _cache["c"] = _folha("chars.png", 8, 8, 32)
    return _cache["c"]


def paleta_rgb(raw):
    """1024 bytes da RAM de paleta -> array (512,3) de 0..255 (xBGR444)."""
    raw = np.frombuffer(bytes(raw), dtype=np.uint8)
    lo, hi = raw[:512].astype(int), raw[512:1024].astype(int)
    r, g, b = lo & 15, lo >> 4, hi & 15
    return np.stack([r, g, b], axis=1) * 17


def indice_para_pos(i):
    col = (i & 15) | (((i >> 8) & 1) << 4)
    row = ((i >> 4) & 15) | (((i >> 9) & 1) << 4)
    return col, row


def bg_entradas(bg):
    """2048 bytes do tilemap -> lista (col,row,codigo,cor,flipx,flipy) de 1024 blocos."""
    out = []
    for i in range(1024):
        attr, b = int(bg[2 * i]), int(bg[2 * i + 1])
        col, row = indice_para_pos(i)
        out.append((col, row, b + ((attr & 7) << 8), (attr >> 3) & 7, bool(attr & 0x40), bool(attr & 0x80)))
    return out


def desenha_fundo(bg, pal, sx, sy, largura=256, altura=240):
    T = tiles()
    mapa = np.zeros((512, 512, 3), dtype=np.uint8)
    for col, row, code, cor, fx, fy in bg_entradas(bg):
        blk = T[code % len(T)]
        if fx:
            blk = blk[:, ::-1]
        if fy:
            blk = blk[::-1, :]
        mapa[row * 16:row * 16 + 16, col * 16:col * 16 + 16] = pal[256 + cor * 16 + blk.astype(int)]
    ys = (np.arange(altura) + sy) % 512
    xs = (np.arange(largura) + sx) % 512
    return mapa[np.ix_(ys, xs)]


def sprites_lista(spr):
    """1024 bytes -> lista de dicts dos sprites visiveis (decodificacao do MAME)."""
    out = []
    for i in range(0, 0x400 - 4, 5):
        y, attr, hi, lo, x = (int(v) for v in spr[i:i + 5])
        if not attr & 0x80:
            continue
        size = (attr >> 4) & 3
        sx = 240 - x + ((attr & 2) << 7)
        sy = 232 - y + ((attr & 1) << 8)
        out.append(dict(i=i // 5, x=sx & 0x1ff, y=sy & 0x1ff, size=size, fx=bool(attr & 8), fy=bool(attr & 4),
                        code=(lo + ((hi & 0x0f) << 8)), cor=(hi >> 4) & 7))
    return out


def desenha_sprite(img, s, pal):
    S = sprites()
    size = s["size"]
    code = s["code"] & ~size
    w16 = 2 if size & 2 else 1
    h16 = 2 if size & 1 else 1
    for ty in range(h16):
        for tx in range(w16):
            # ordem dos blocos: coluna primeiro (MAME: code+0,+1 na vertical, +2,+3 na segunda coluna)
            n = code + (tx * h16) + ty if True else 0
            blk = S[n % len(S)]
            if s["fx"]:
                blk = blk[:, ::-1]
            if s["fy"]:
                blk = blk[::-1, :]
            ox = (w16 - 1 - tx if s["fx"] else tx) * 16
            oy = (h16 - 1 - ty if s["fy"] else ty) * 16
            px, py = s["x"] + ox, s["y"] + oy
            for yy in range(16):
                for xx in range(16):
                    v = blk[yy, xx]
                    X, Y = (px + xx) & 0x1ff, (py + yy) & 0x1ff
                    if v and X < img.shape[1] and Y < img.shape[0]:
                        img[Y, X] = pal[128 + s["cor"] * 16 + int(v)]
    return img
