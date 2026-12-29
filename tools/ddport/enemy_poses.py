"""Poses de inimigos: agrupa blocos de uma mesma cor por proximidade (componentes conexos). Uso: enemy_poses.py <cor> <saida.png> <pkl>"""
import sys, glob, pickle
import numpy as np
from collections import Counter
from PIL import Image, ImageDraw
import ddgfx, frames, poses
cor = int(sys.argv[1]); cap = "/root/dd/cap2"
q, sx, sy, bk, bg, spr, fg = frames.ler(cap + "/frames.bin")
def grupos(bl):
    n = len(bl); pai = list(range(n))
    def f(a):
        while pai[a] != a: pai[a] = pai[pai[a]]; a = pai[a]
        return a
    for i in range(n):
        for j in range(i+1, n):
            if abs(bl[i][0]-bl[j][0]) <= 16 and abs(bl[i][1]-bl[j][1]) <= 16: pai[f(i)] = f(j)
    g = {}
    for i in range(n): g.setdefault(f(i), []).append(bl[i])
    return list(g.values())
cont = Counter()
for i in range(0, len(q), 2):
    ss = [s for s in ddgfx.sprites_lista(spr[i]) if s["cor"] == cor]
    bl = []
    for s in ss: bl += poses.blocos(s)
    bl = [b for b in bl if b[0] < 280 and b[1] < 280]
    for g in grupos(bl):
        if len(g) < 5: continue
        x0 = min(b[0] for b in g); y0 = min(b[1] for b in g)
        cont[tuple(sorted((b[0]-x0, b[1]-y0, b[2], b[3], b[4]) for b in g))] += 1
pickle.dump(cont, open(sys.argv[3], "wb"))
print(len(cont), sum(cont.values()))
S = ddgfx.sprites()
pal = ddgfx.paleta_rgb(open(sorted(glob.glob(cap + "/pal_*.bin"))[0], "rb").read())
lst = cont.most_common(75); cel, cols = 64, 15
img = Image.new("RGB", (cols*cel, ((len(lst)+cols-1)//cols)*cel), (40,40,60)); dr = ImageDraw.Draw(img)
for n, (sig, c) in enumerate(lst):
    tile = np.zeros((cel, cel, 3), np.uint8)
    for (dx, dy, code, fx, fy) in sig:
        blk = S[code % len(S)]
        if fx: blk = blk[:, ::-1]
        if fy: blk = blk[::-1, :]
        for yy in range(16):
            for xx in range(16):
                v = blk[yy, xx]
                if v and dx+xx < cel and dy+yy < cel: tile[dy+yy, dx+xx] = pal[128 + cor*16 + int(v)]
    img.paste(Image.fromarray(tile), ((n%cols)*cel, (n//cols)*cel)); dr.text(((n%cols)*cel+1, (n//cols)*cel+1), str(n), fill=(255,255,0))
img.resize((cols*cel*2, ((len(lst)+cols-1)//cols)*cel*2), Image.NEAREST).save(sys.argv[2])
