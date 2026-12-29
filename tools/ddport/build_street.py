"""Gera os dados SNES do cenario da rua (Missao 1) a partir da captura do MAME.

Entrada : <captura>/frames.bin e pal_*.bin   (tools/mame/capture.lua)
Saida   : <saida>/ (tudo fora do Git)
  street_chars_a.bin / street_chars_b.bin   chars 8x8 4bpp SNES (planar), 1024 por arquivo (um banco LoROM cada)
  street_map.bin      por coluna de 8 px: LINHAS u16 (slot | pal<<10 | flips) — mapa do BG1
  street_up.bin       fluxo de uploads: por coluna [u8 n][n * (u16 slot, u16 char)], com indice em street_upidx.bin (u16 offsets)
  street_pal.bin      8 paletas x 16 cores BGR555 (BG)
  street_info.txt     resumo

A rolagem so vai para a direita (como no arcade): a VRAM tem 1024 slots de char; a janela viva e de 64 colunas de 8 px.
"""
import glob
import os
import struct
import sys
from collections import Counter

import numpy as np

import ddgfx, frames, mundo

VIVA = 50            # colunas que podem estar visiveis ou ja carregadas a frente (camera + 48 de antecedencia)
JANELA = 64          # colunas de 8 px que ficam vivas no mapa do BG1 (64x32 chars)
SLOTS = 1024
LINHAS = 30          # linhas de 8 px do mapa (a tela mostra 28)
LINHA0 = 16          # primeira linha de bloco 16x16 visivel (y0=256 do arcade)


def planar4(ch):
    """8x8 de indices 0..15 -> 32 bytes no formato de 4bpp do SNES (planos 0/1 intercalados, depois 2/3)."""
    out = bytearray()
    for plano_par in (0, 2):
        for y in range(8):
            b0 = b1 = 0
            for x in range(8):
                v = int(ch[y, x])
                b0 = (b0 << 1) | ((v >> plano_par) & 1)
                b1 = (b1 << 1) | ((v >> (plano_par + 1)) & 1)
            out += bytes([b0, b1])
    return bytes(out)


def bgr555(rgb):
    r, g, b = (int(v) // 17 for v in rgb)
    return ((b << 1 | b >> 3) << 10) | ((g << 1 | g >> 3) << 5) | (r << 1 | r >> 3)


def paleta_estavel(pasta, q, sy):
    """A paleta que ficou mais tempo ativa durante o trecho da rua."""
    arqs = sorted(glob.glob(os.path.join(pasta, "pal_*.bin")), key=lambda p: int(p.split("_f")[1][:-4]))
    ini = [int(p.split("_f")[1][:-4]) for p in arqs]
    tempo = Counter()
    for i in range(0, len(q), 20):
        if sy[i] != 256:
            continue
        j = max(0, int(np.searchsorted(ini, q[i], side="right")) - 1)
        tempo[j] += 1
    j = tempo.most_common(1)[0][0]
    return open(arqs[j], "rb").read()


def canon_e_flips(ch):
    """Retorna (chave canonica, flipx, flipy) tais que aplicar os flips ao canonico reproduz `ch`."""
    cands = [(ch, 0, 0), (ch[:, ::-1], 1, 0), (ch[::-1, :], 0, 1), (ch[::-1, ::-1], 1, 1)]
    melhor = min(cands, key=lambda c: c[0].tobytes())
    return melhor[0].tobytes(), melhor[1], melhor[2]


def main():
    cap, saida = sys.argv[1], sys.argv[2]
    os.makedirs(saida, exist_ok=True)
    q, sx, sy, bk, bg, spr, fg = frames.ler(os.path.join(cap, "frames.bin"))
    m = mundo.montar(q, sx, sy, bg)
    T = ddgfx.tiles()
    cols16 = sorted(c for (t, c) in m if t == 256)
    c0 = cols16[0]
    # colunas de 8 px: cada coluna de bloco gera 2
    entradas = []       # por coluna de 8 px: lista de (canon_bytes, pal, fx, fy) por linha
    canons = {}         # canon_bytes -> id
    for c in range(c0, cols16[-1] + 1):
        blkcol = m[(256, c)][1]
        for ox in (0, 8):
            linhas = []
            for r in range(LINHA0, LINHA0 + 15):
                attr, b = blkcol[r % 32]
                blk = T[(b + ((attr & 7) << 8)) % len(T)]
                if attr & 0x40:
                    blk = blk[:, ::-1]
                if attr & 0x80:
                    blk = blk[::-1, :]
                pal = (attr >> 3) & 7
                for oy in (0, 8):
                    ch = np.ascontiguousarray(blk[oy:oy + 8, ox:ox + 8])
                    key, fx, fy = canon_e_flips(ch)
                    if key not in canons:
                        canons[key] = len(canons)
                    linhas.append((canons[key], pal, fx, fy))
            entradas.append(linhas)
    ncols = len(entradas)

    # --- alocacao de slots: conjunto fixo (chars mais usados) + anel para o resto, uploads contiguos por coluna
    freq = Counter(cid for col in entradas for (cid, _, _, _) in col)
    melhor, melhor_total = None, 10**9
    for K, SAFE in [(k, sf) for k in (32, 64, 96, 128, 200, 256, 320) for sf in (200, 300, 400, 500, 600)]:
        R = SLOTS - K
        fixos = [cid for cid, _ in freq.most_common(K)]
        fixset = set(fixos)
        slot_de = {cid: n for n, cid in enumerate(fixos)}
        conteudo = {n: cid for n, cid in enumerate(fixos)}
        refs = Counter()
        alloc_total, alloc_at = 0, {}
        ptr = 0
        conflitos = 0
        segs = [[] for _ in range(ncols)]        # por coluna: lista de (slot_inicial, [cids])
        mapa = []
        for i in range(ncols):
            if i - VIVA >= 0:
                for (cid, _, _, _) in entradas[i - VIVA]:
                    refs[cid] -= 1
            novos = []
            for (cid, _, _, _) in entradas[i]:
                ok = cid in slot_de and conteudo.get(slot_de[cid]) == cid and (cid in fixset or alloc_total - alloc_at.get(cid, 0) < R - SAFE)
                if not ok and cid not in novos:
                    novos.append(cid)
            atual = None
            for cid in novos:
                s_ = K + ptr
                ptr = (ptr + 1) % R
                velho = conteudo.get(s_)
                if velho is not None and velho not in fixset and refs[velho] > 0 and slot_de.get(velho) == s_:
                    conflitos += 1
                if atual is not None and atual[0] + len(atual[1]) == s_:
                    atual[1].append(cid)
                else:
                    atual = (s_, [cid]); segs[i].append(atual)
                slot_de[cid] = s_; conteudo[s_] = cid
                alloc_total += 1; alloc_at[cid] = alloc_total
            colmap = []
            for (cid, pal, fx, fy) in entradas[i]:
                refs[cid] += 1
                colmap.append(slot_de[cid] | (pal << 10) | (fx << 14) | (fy << 15))
            mapa.append(colmap)
        if melhor is None or conflitos < melhor[0]:
            melhor = (conflitos, K, fixos, segs, mapa)
        total_up = sum(len(c) for sg in segs for _, c in sg)
        if conflitos == 0 and (melhor is None or melhor[0] > 0 or total_up < melhor_total):
            melhor, melhor_total = (conflitos, K, fixos, segs, mapa), total_up
    conflitos, K, fixos, segs, mapa = melhor
    if conflitos:
        raise SystemExit("conflitos de VRAM: %d (K=%d)" % (conflitos, K))
    print("K fixo =", K, "conflitos =", conflitos)

    # --- arquivos
    por_id = sorted(canons.items(), key=lambda kv: kv[1])
    chars = [planar4(np.frombuffer(key, dtype=np.uint8).reshape(8, 8)) for key, _ in por_id]
    bancos, atual = [], bytearray()
    idx = []                                   # por coluna: (banco, offset)

    def guarda(bloco):
        nonlocal atual
        if len(atual) + len(bloco) > 30000:
            bancos.append(bytes(atual)); atual = bytearray()
        off = len(atual); atual += bloco
        return len(bancos), off
    for i in range(ncols):
        corpo = bytearray(struct.pack("<H", len(segs[i])))
        for (s_, cids) in segs[i]:
            corpo += struct.pack("<HH", s_, len(cids))
            for cid in cids:
                corpo += chars[cid]
        idx.append(guarda(bytes(corpo)))
    bancos.append(bytes(atual))
    for n, bt in enumerate(bancos):
        open(os.path.join(saida, "street_stream_%d.bin" % n), "wb").write(bt)
    open(os.path.join(saida, "street_fixed.bin"), "wb").write(b"".join(chars[cid] for cid in fixos))
    open(os.path.join(saida, "street_map.bin"), "wb").write(
        b"".join(struct.pack("<%dH" % len(c), *c) for c in mapa))
    open(os.path.join(saida, "street_streamidx.bin"), "wb").write(
        b"".join(struct.pack("<HH", b_, o_) for b_, o_ in idx))
    with open(os.path.join(saida, "street_data.h"), "w") as h:
        h.write("/* gerado por tools/ddport/build_street.py */\n")
        h.write("#define STREET_NCOL %d\n#define STREET_FIXED %d\n#define STREET_NBANKS %d\n" % (ncols, K, len(bancos)))
        for n in range(len(bancos)):
            h.write("extern char street_stream_%d;\n" % n)
        h.write("#define STREET_BANK_TABLE ")
        h.write(", ".join("&street_stream_%d" % n for n in range(len(bancos))) + "\n")
    with open(os.path.join(saida, "street_streams.asm"), "w") as h:
        for n in range(len(bancos)):
            h.write('.section ".rodata_s%d" superfree\nstreet_stream_%d:\n.incbin "gfx/street_stream_%d.bin"\n.ends\n\n' % (n, n, n))
    raw = paleta_estavel(cap, q, sy)
    rgb = ddgfx.paleta_rgb(raw)
    pal = b"".join(struct.pack("<H", bgr555(rgb[256 + p * 16 + k])) for p in range(8) for k in range(16))
    open(os.path.join(saida, "street_pal.bin"), "wb").write(pal)
    open(os.path.join(saida, "street_objpal.bin"), "wb").write(
        b"".join(struct.pack("<H", bgr555(rgb[128 + p * 16 + k])) for p in range(8) for k in range(16)))
    maxup = max(sum(len(c) for _, c in sg) for sg in segs[1:]) if ncols > 1 else 0
    info = "colunas8=%d chars_unicos=%d fixos=%d max_chars_novos_por_coluna=%d bancos_fluxo=%d mapa=%dB" % (
        ncols, len(canons), K, maxup, len(bancos), sum(len(c) for c in mapa) * 2)
    open(os.path.join(saida, "street_info.txt"), "w").write(info + "\n")
    print(info)


if __name__ == "__main__":
    main()
