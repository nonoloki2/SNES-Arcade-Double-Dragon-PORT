"""Folha de contato das animacoes do Billy gravadas por tools/mame/moves.lua. Uso: moves_sheet.py <pasta> <saida.png>"""
import sys, glob
import numpy as np
from PIL import Image, ImageDraw
import ddgfx, poses

pasta, saida = sys.argv[1], sys.argv[2]
raw = open(pasta + "/moves.bin", "rb").read()
REC = 4 + 1024
n = len(raw) // REC
acoes = [(int(l.split()[0]), l.split()[1]) for l in open(pasta + "/moves.txt")]
def acao(f):
    a = "?"
    for fr, nome in acoes:
        if f >= fr: a = nome
    return a
S = ddgfx.sprites()
pal = ddgfx.paleta_rgb(open(sorted(glob.glob("/root/dd/cap2/pal_*.bin"))[0], "rb").read())
seqs = {}
for i in range(n):
    f = int.from_bytes(raw[i*REC:i*REC+4], "little")
    ss = [s for s in ddgfx.sprites_lista(raw[i*REC+4:(i+1)*REC]) if s["cor"] == 0]
    bl = []
    for s in ss: bl += poses.blocos(s)
    bl = [b for b in bl if b[0] < 300 and b[1] < 300]
    if not bl: continue
    x0 = min(b[0] for b in bl); y0 = min(b[1] for b in bl)
    sig = tuple(sorted((b[0]-x0, b[1]-y0, b[2], b[3], b[4]) for b in bl))
    a = acao(f)
    lst = seqs.setdefault(a, [])
    if not lst or lst[-1][0] != sig: lst.append((sig, f, 1))
    else: lst[-1] = (sig, lst[-1][1], lst[-1][2] + 1)
cel = 64
maxn = max(len(v) for v in seqs.values())
img = Image.new("RGB", (min(maxn, 22) * cel + 130, len(seqs) * cel * ((maxn + 21) // 22 if False else 1)), (40, 40, 60))
dr = ImageDraw.Draw(img)
for r, (a, lst) in enumerate(seqs.items()):
    dr.text((2, r * cel + 4), "%s (%d)" % (a, len(lst)), fill=(255, 255, 0))
    for c, (sig, f, dur) in enumerate(lst[:22]):
        tile = np.zeros((cel, cel, 3), np.uint8)
        for (dx, dy, code, fx, fy) in sig:
            blk = S[code % len(S)]
            if fx: blk = blk[:, ::-1]
            if fy: blk = blk[::-1, :]
            for yy in range(16):
                for xx in range(16):
                    v = blk[yy, xx]
                    if v and dx+xx < cel and dy+yy < cel: tile[dy+yy, dx+xx] = pal[128 + int(v)]
        img.paste(Image.fromarray(tile), (130 + c * cel, r * cel))
img.save(saida)
print({a: len(v) for a, v in seqs.items()})
