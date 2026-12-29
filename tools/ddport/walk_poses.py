import sys, glob, pickle
import numpy as np
from collections import Counter
from PIL import Image, ImageDraw
import ddgfx, frames, poses
cap = "/root/dd/cap2"
q, sx, sy, bk, bg, spr, fg = frames.ler(cap + "/frames.bin")
mx = frames.mundo_x(sx)
S = ddgfx.sprites()
pal = ddgfx.paleta_rgb(open(sorted(glob.glob(cap + "/pal_*.bin"))[0], "rb").read())
def sig_de(i):
    ss = [s for s in ddgfx.sprites_lista(spr[i]) if s["cor"] == 0]
    bl = []
    for s in ss: bl += poses.blocos(s)
    bl = [b for b in bl if b[0] < 300 and b[1] < 300]
    if not bl: return None, 0
    x0 = min(b[0] for b in bl); y0 = min(b[1] for b in bl)
    return tuple(sorted((b[0]-x0, b[1]-y0, b[2], b[3], b[4]) for b in bl)), len(ss)
andando, todas = Counter(), Counter()
for i in range(1, len(q)-1):
    if int(q[i+1]) - int(q[i]) != 2: continue
    sg, n = sig_de(i)
    if sg is None: continue
    outros = [s for s in ddgfx.sprites_lista(spr[i]) if s["cor"] != 0 and s["x"] < 256 and s["y"] < 240]
    if mx[i+1] - mx[i] >= 1 and not outros: andando[sg] += 1
    todas[sg] += 1
pickle.dump((andando, todas), open("/root/dd/poses.pkl", "wb"))
print(len(andando), len(todas))
def folha(lst, nome):
    cel, cols = 64, 14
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
                    if v and dx+xx < cel and dy+yy < cel: tile[dy+yy, dx+xx] = pal[128 + int(v)]
        img.paste(Image.fromarray(tile), ((n%cols)*cel, (n//cols)*cel)); dr.text(((n%cols)*cel+1, (n//cols)*cel+1), str(n), fill=(255,255,0))
    img.save(nome)
folha(andando.most_common(28), "/mnt/c/Users/jose_/AppData/Local/Temp/andando.png")
