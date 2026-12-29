"""Exporta os atores (poses do Billy e inimigos) para a SNES: grade de blocos 16x16 do OBJ + tabela de poses (C).

Uso: build_actors.py <poses.pkl> <saida_dir>
Os indices das poses vem de folhas de contato (poses mais frequentes da captura); ver ACOES abaixo.
Saida: actors_obj.bin (16 KB, 512 chars 4bpp na ordem de VRAM do OBJ), actors_data.h (tabelas), tudo fora do Git.
"""
import pickle, sys, os, struct
import numpy as np
import ddgfx
from build_street import planar4

# indices em todas.most_common() (fx=0 -> olhando para a direita)
BILLY = dict(parado=[1], andar=[7, 11, 13, 1], soco=[16, 27], chute=[2], pulo=[5], dano=[19], caido=[10])
# Williams (cor 2); indices de enemy_poses.py <cor 2>
WILLIAMS = dict(parado=[0], andar=[1, 2, 3, 4], soco=[67, 68], dano=[18], caido=[14])


def espelha(sig):
    w = max(b[0] for b in sig) + 16
    return tuple(sorted((w - 16 - b[0], b[1], b[2], not b[3], b[4]) for b in sig))


def main():
    pk, saida = sys.argv[1], sys.argv[2]
    os.makedirs(saida, exist_ok=True)
    andando, todas = pickle.load(open(pk, "rb"))
    rank = [s for s, _ in todas.most_common(120)]
    S = ddgfx.sprites()
    blocos = {}          # codigo -> indice
    def bid(code):
        if code not in blocos:
            blocos[code] = len(blocos)
        return blocos[code]
    anims, nomes = [], []
    en2 = [s_ for s_, _ in pickle.load(open("/root/dd/en2.pkl", "rb")).most_common(80)]
    def facing_right(sig):
        return sum(1 for b in sig if b[3]) * 2 < len(sig)
    todos = [("billy", n, i, rank) for n, i in BILLY.items()] + [("williams", n, i, en2) for n, i in WILLIAMS.items()]
    for ator, nome, idxs, tab in todos:
        nome = ator + "_" + nome
        for d in (0, 1):      # 0 direita, 1 esquerda
            frames_ = []
            for i in idxs:
                sig = tab[i]
                if facing_right(sig) != (d == 0):
                    sig = espelha(sig)
                frames_.append([(dx, dy, bid(code), int(fx), int(fy)) for (dx, dy, code, fx, fy) in sig])
            anims.append(frames_); nomes.append("%s_%s" % (nome, "d" if d == 0 else "e"))
    # sombra: elipse 32x8 em dois blocos 16x16 (indice de cor 1; a paleta 7 do OBJ e preta e usa matematica de cores)
    sombra = []
    for metade in range(2):
        blk = np.zeros((16, 16), np.uint8)
        for y in range(16):
            for x in range(16):
                X = x + metade * 16 - 16
                if ((X + 0.5) / 15.5) ** 2 + ((y - 7.5) / 3.6) ** 2 <= 1.0:
                    blk[y, x] = 1
        sombra.append(blk)
    nb = len(blocos)
    if nb + 2 > 128:
        raise SystemExit("blocos demais: %d" % len(blocos))
    # imagem de 512 chars em VRAM: tabela t (bloco>>6), tile = ((b&63)>>3)*32 + (b&7)*2 ; 4 chars: n, n+1, n+16, n+17
    mem = bytearray(512 * 32)
    for code, b in blocos.items():
        blk = S[code % len(S)]
        t = (b >> 6) * 256 + (((b & 63) >> 3) * 32 + (b & 7) * 2)
        for q, (cy, cx) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
            n = t + cx + cy * 16
            mem[n * 32:(n + 1) * 32] = planar4(blk[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8])
    for k, blk in enumerate(sombra):
        b = nb + k
        t = (b >> 6) * 256 + (((b & 63) >> 3) * 32 + (b & 7) * 2)
        for (cy, cx) in ((0, 0), (0, 1), (1, 0), (1, 1)):
            n = t + cx + cy * 16
            mem[n * 32:(n + 1) * 32] = planar4(blk[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8])
    open(os.path.join(saida, "actors_obj.bin"), "wb").write(bytes(mem))
    with open(os.path.join(saida, "actors_data.h"), "w") as h:
        h.write("/* gerado por tools/ddport/build_actors.py (dados derivados do arcade: nao commitar) */\n")
        h.write("typedef struct { s8 dx, dy; u8 tile; u8 attr; } PieceS;\n")
        pecas = []
        for k in range(2):
            b = nb + k
            h.write("#define SOMBRA%d_TILE %d\n#define SOMBRA%d_NAME %d\n" % (k, ((b & 63) >> 3) * 32 + (b & 7) * 2, k, b >> 6))
        offs = []
        for fr in anims:
            for pose in fr:
                offs.append(len(pecas))
                for (dx, dy, b, fx, fy) in pose:
                    tile = ((b & 63) >> 3) * 32 + (b & 7) * 2
                    attr = (b >> 6) | (fx << 6) | (fy << 7)        # bit0 = tabela de nomes, bit6/7 = flips (aplicados no codigo)
                    pecas.append((dx, dy, tile, attr))
                pecas.append((127, 127, 0, 0xFF))              # fim
        h.write("const PieceS actor_pieces[%d] = {\n" % len(pecas))
        h.write(",\n".join("{%d,%d,%d,%d}" % p for p in pecas) + "};\n")
        h.write("const u16 actor_pose_off[%d] = {%s};\n" % (len(offs), ",".join(map(str, offs))))
        k = 0
        h.write("/* animacoes: indice do primeiro pose e quantidade */\n")
        h.write("#define ANIM(n) (n)\n")
        starts = []
        for fr in anims:
            starts.append((k, len(fr))); k += len(fr)
        h.write("const u8 anim_first[%d] = {%s};\nconst u8 anim_count[%d] = {%s};\n" % (
            len(starts), ",".join(str(a) for a, _ in starts), len(starts), ",".join(str(b) for _, b in starts)))
        for i, n in enumerate(nomes):
            h.write("#define A_%s %d\n" % (n.upper(), i))
        # alturas (para colocar a sombra/pes): altura do conjunto parado
    print("blocos:", len(blocos), "pecas:", len(pecas), "poses:", len(offs))


if __name__ == "__main__":
    main()
