"""HUD do SNES a partir dos caracteres do arcade (fonte 8x8, rosto, barra de vida) em uma unica paleta de 16 cores.
Uso: build_hud.py <captura> <saida_dir>   -> hud_chars.bin, hud_pal.bin, hud_data.h (fora do Git)
Codigos do arcade (descobertos pela captura): digito pequeno = 16+d; letra = 33+(L-'A'); TIME grande = 99..102;
digito grande = 112+d; barra cheia/vazia = 97/96 (cor 6); rosto 731/732 (cor 2) nas linhas 29/30.
"""
import sys, os, glob, struct
import numpy as np
import ddgfx
from build_street import planar4, bgr555

cap, saida = sys.argv[1], sys.argv[2]
C = ddgfx.chars()
pal = ddgfx.paleta_rgb(open(sorted(glob.glob(cap + "/pal_*.bin"))[5], "rb").read())
import frames
q, sx, sy, bk, bg, spr, fg = frames.ler(cap + "/frames.bin")
f = fg[3000]
def cel(r, c):
    a = int(f[(r * 32 + c) * 2]); return int(f[(r * 32 + c) * 2 + 1]) + ((a & 7) << 8), a >> 5
# lista de (codigo, cor) -> indice local
lista = [(0, 0)]
def idx(code, col):
    if (code, col) not in lista: lista.append((code, col))
    return lista.index((code, col))
nomes = {}
nomes["BRANCO"] = 0
for d in range(10): nomes["D%d" % d] = idx(16 + d, 0)
for L in range(26): nomes["L_%s" % chr(65 + L)] = idx(33 + L, 0)
for d in range(10): nomes["G%d" % d] = idx(112 + d, 0)
for k in range(4): nomes["TIME%d" % k] = idx(99 + k, 0); nomes["TIMEB%d" % k] = idx(108 + k, 0)
for d in range(10): nomes["GB%d" % d] = idx(122 + d, 0)
nomes["BARRA1"] = idx(97, 6); nomes["BARRA0"] = idx(96, 6)
# rosto (2x2) e numero de vidas, como aparecem na linha 29/30
rosto = [cel(29, 2), cel(29, 3), cel(30, 2), cel(30, 3)]
for k, (cd, cl) in enumerate(rosto): nomes["ROSTO%d" % k] = idx(cd, cl)
nomes["VIDAS"] = idx(*cel(29, 4))
# paleta unica: cores distintas usadas
def cor(code, col, v): return tuple(int(x) for x in pal[col * 16 + v])
cores = {}
for (cd, cl) in lista:
    for v in set(C[cd % len(C)].ravel().tolist()):
        if v: cores.setdefault(cor(cd, cl, v), 0); cores[cor(cd, cl, v)] += 1
ordem = sorted(cores, key=lambda c: -cores[c])
print("cores do HUD:", len(ordem))
paleta = [(0, 0, 0)] + ordem[:15]           # indice 0 = transparente
def mais_perto(c):
    return min(range(1, len(paleta)), key=lambda i: sum((a - b) ** 2 for a, b in zip(paleta[i], c)))
chars = []
for (cd, cl) in lista:
    blk = C[cd % len(C)]
    novo = np.zeros((8, 8), np.uint8)
    for y in range(8):
        for x in range(8):
            v = blk[y, x]
            if v and cor(cd, cl, int(v)) != (0, 0, 0): novo[y, x] = mais_perto(cor(cd, cl, int(v)))
    chars.append(planar4(novo))
os.makedirs(saida, exist_ok=True)
open(os.path.join(saida, "hud_chars.bin"), "wb").write(b"".join(chars))
pal16 = paleta + [(0, 0, 0)] * (16 - len(paleta))
open(os.path.join(saida, "hud_pal.bin"), "wb").write(b"".join(struct.pack("<H", bgr555(c)) for c in pal16))
with open(os.path.join(saida, "hud_data.h"), "w") as h:
    h.write("/* gerado por tools/ddport/build_hud.py (nao commitar) */\n#define HUD_NCHARS %d\n" % len(lista))
    for n, i in nomes.items(): h.write("#define H_%s %d\n" % (n, i))
print("chars:", len(lista))
