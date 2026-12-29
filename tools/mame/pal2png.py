"""Converte despejos de paleta do ddragon (1024 bytes de RAM 0x1000-0x13ff) em imagem de conferencia
e em paleta SNES (BGR555 little-endian, 512 cores = 1024 bytes).

Layout (MAME ddragon.cpp): bytes baixos em 0x1000-0x11ff, altos em 0x1200-0x13ff; cada cor e xBGR444.
Uso: python3 pal2png.py entrada.bin saida.png [saida.snes.pal]
"""
import sys
from PIL import Image


def decode(raw):
    cores = []
    for i in range(512):
        lo, hi = raw[i], raw[0x200 + i]
        r, g, b = lo & 15, lo >> 4, hi & 15
        cores.append((r, g, b))
    return cores


def para_snes(cores):
    out = bytearray()
    for r, g, b in cores:
        v = (b << 1 | b >> 3) << 10 | (g << 1 | g >> 3) << 5 | (r << 1 | r >> 3)
        out += v.to_bytes(2, "little")
    return bytes(out)


def main():
    raw = open(sys.argv[1], "rb").read()
    assert len(raw) == 1024, "esperava 1024 bytes"
    cores = decode(raw)
    img = Image.new("RGB", (16 * 12, 32 * 12))
    for i, (r, g, b) in enumerate(cores):
        x, y = (i % 16) * 12, (i // 16) * 12
        img.paste((r * 17, g * 17, b * 17), (x, y, x + 12, y + 12))
    img.save(sys.argv[2])
    if len(sys.argv) > 3:
        open(sys.argv[3], "wb").write(para_snes(cores))


if __name__ == "__main__":
    main()
