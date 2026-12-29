"""Leitor dos registros de tools/mame/capture.lua (frames.bin)."""
import struct
import numpy as np

REC = 4 + 2 + 2 + 1 + 2048 + 1024 + 2048


def ler(path):
    raw = np.fromfile(path, dtype=np.uint8)
    n = len(raw) // REC
    raw = raw[: n * REC].reshape(n, REC)
    quadro = raw[:, 0:4].copy().view("<u4").ravel()
    sx = raw[:, 4:6].copy().view("<u2").ravel()
    sy = raw[:, 6:8].copy().view("<u2").ravel()
    banco = raw[:, 8]
    bg = raw[:, 9:9 + 2048]
    spr = raw[:, 9 + 2048:9 + 2048 + 1024]
    fg = raw[:, 9 + 2048 + 1024:]
    return quadro, sx, sy, banco, bg, spr, fg


def mundo_x(sx):
    """Desenrola a rolagem horizontal de 9 bits (volta a cada 512) em posicao acumulada."""
    d = np.diff(sx.astype(np.int32))
    d = (d + 256) % 512 - 256
    return np.concatenate([[int(sx[0])], int(sx[0]) + np.cumsum(d)])
