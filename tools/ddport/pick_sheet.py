import pickle, glob, sys
sys.argv=["x"]
exec(open("walk_poses.py").read().split("andando, todas = Counter(), Counter()")[0].split("cap = ")[0])
import numpy as np
from PIL import Image, ImageDraw
import ddgfx
andando, todas = pickle.load(open("/root/dd/poses.pkl","rb"))
S = ddgfx.sprites(); pal = ddgfx.paleta_rgb(open(sorted(glob.glob("/root/dd/cap2/pal_*.bin"))[0], "rb").read())
lst = [s for s in todas.most_common(90)]
cel, cols = 64, 15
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
img.save("/mnt/c/Users/jose_/AppData/Local/Temp/todas.png")
