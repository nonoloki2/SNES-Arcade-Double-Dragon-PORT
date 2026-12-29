"""Minera poses (conjuntos de blocos 16x16 de sprite) das capturas e gera uma folha de contato.

Uso: python3 poses.py <captura> <saida.png> [cor]
Uma pose = lista de blocos (dx, dy, bloco, flipx, flipy) relativos ao canto do conjunto; o bloco 16x16 vem do codigo
do sprite (tamanho 16x32/32x16/32x32 e expandido em blocos). cor 0 = Billy.
"""
import sys
from collections import Counter

import numpy as np
from PIL import Image

import ddgfx
import frames


def blocos(s):
    """Expande um sprite do arcade em blocos 16x16: (x, y, codigo16, fx, fy) em coordenadas de tela."""
    size = s["size"]
    code = s["code"] & ~size
    w16 = 2 if size & 2 else 1
    h16 = 2 if size & 1 else 1
    out = []
    for ty in range(h16):
        for tx in range(w16):
            n = code + tx * h16 + ty
            ox = (w16 - 1 - tx if s["fx"] else tx) * 16
            oy = (h16 - 1 - ty if s["fy"] else ty) * 16
            out.append(((s["x"] + ox) & 0x1ff, (s["y"] + oy) & 0x1ff, n, s["fx"], s["fy"]))
    return out


def poses_da_captura(path, cor=0, passo=1):
    q, sx, sy, bk, bg, spr, fg = frames.ler(path)
    cont = Counter()
    exemplo = {}
    for i in range(0, len(q), passo):
        ss = [s for s in ddgfx.sprites_lista(spr[i]) if s["cor"] == cor]
        bl = []
        for s in ss:
            bl += blocos(s)
        if not bl:
            continue
        # elimina sprites fora da tela e ancora no canto superior esquerdo do conjunto
        bl = [b for b in bl if b[0] < 300 and b[1] < 300]
        if not bl:
            continue
        x0 = min(b[0] for b in bl); y0 = min(b[1] for b in bl)
        sig = tuple(sorted((b[0] - x0, b[1] - y0, b[2], b[3], b[4]) for b in bl))
        cont[sig] += 1
        exemplo.setdefault(sig, i)
    return cont, exemplo


if __name__ == "__main__":
    cap, saida = sys.argv[1], sys.argv[2]
    cor = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    cont, ex = poses_da_captura(cap + "/frames.bin", cor, 2)
    print("poses distintas:", len(cont), " total quadros:", sum(cont.values()))
    uniq = set(b[2] for sig in cont for b in sig)
    print("codigos de bloco 16x16 distintos:", len(uniq))
    mais = cont.most_common(120)
    print("cobertura das 120 mais comuns:", sum(c for _, c in mais) / sum(cont.values()))
    S = ddgfx.sprites()
    import glob, os
    pal = ddgfx.paleta_rgb(open(sorted(glob.glob(cap + "/pal_*.bin"))[0], "rb").read())
    cel = 64
    cols = 15
    img = Image.new("RGB", (cols * cel, ((len(mais) + cols - 1) // cols) * cel), (40, 40, 60))
    for n, (sig, c) in enumerate(mais):
        tile = np.zeros((cel, cel, 3), np.uint8)
        for (dx, dy, code, fx, fy) in sig:
            blk = S[code % len(S)]
            if fx: blk = blk[:, ::-1]
            if fy: blk = blk[::-1, :]
            for yy in range(16):
                for xx in range(16):
                    v = blk[yy, xx]
                    X, Y = dx + xx, dy + yy
                    if v and X < cel and Y < cel:
                        tile[Y, X] = pal[128 + cor * 16 + int(v)]
        img.paste(Image.fromarray(tile), ((n % cols) * cel, (n // cols) * cel))
    img.save(saida)
