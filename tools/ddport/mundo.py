"""Reconstrói o cenário (mundo) a partir de frames.bin juntando as colunas de blocos visíveis a cada quadro.
Cada trecho (vertical sy) e tratado separadamente. Saída: dict {(trecho, coluna_mundo): 32 blocos (attr, cod)}.
"""
import numpy as np
import ddgfx, frames


def montar(q, sx, sy, bg):
    wx = frames.mundo_x(sx)
    # trecho = valor de scrolly (arredondado) — cada fase do jogo usa um deslocamento vertical diferente
    mundo = {}
    ordem = []
    votos = {}
    for i in range(len(q)):
        trecho = int(sy[i])
        base = int(wx[i]) // 16
        for k in range(3, 13):                    # so o miolo da tela: nas bordas o tilemap ainda tem dados velhos
            wc = base + k                      # coluna do mundo (em blocos de 16px)
            mc = wc & 31                       # coluna dentro do tilemap de 32
            col = []
            for r in range(32):
                idx = (mc & 15) + ((r & 15) << 4) + ((mc & 16) << 4) + ((r & 16) << 5)
                col.append((int(bg[i, 2 * idx]), int(bg[i, 2 * idx + 1])))
            chave = (trecho, wc)
            v = votos.setdefault(chave, {})
            t = tuple(col)
            if t in v:
                v[t][0] += 1
            else:
                v[t] = [1, int(q[i])]
    for chave, v in votos.items():
        melhor = max(v.items(), key=lambda kv: kv[1][0])      # conteudo mais frequente da coluna
        mundo[chave] = (melhor[1][1], list(melhor[0]))
    return mundo


def panorama(mundo, trecho, pal, y0=0, linhas=15):
    """pal: array (512,3) ou funcao quadro -> array."""
    cols = sorted(c for (t, c) in mundo if t == trecho)
    if not cols:
        return None
    c0, c1 = cols[0], cols[-1]
    T = ddgfx.tiles()
    img = np.zeros((linhas * 16, (c1 - c0 + 1) * 16, 3), dtype=np.uint8)
    for (t, c), (qf, col) in mundo.items():
        pal_c = pal(qf) if callable(pal) else pal
        if t != trecho:
            continue
        for r in range(linhas):
            attr, b = col[(y0 // 16 + r) % 32]
            code = b + ((attr & 7) << 8)
            blk = T[code % len(T)]
            if attr & 0x40:
                blk = blk[:, ::-1]
            if attr & 0x80:
                blk = blk[::-1, :]
            img[r * 16:r * 16 + 16, (c - c0) * 16:(c - c0) * 16 + 16] = pal_c[256 + ((attr >> 3) & 7) * 16 + blk.astype(int)]
    return img
