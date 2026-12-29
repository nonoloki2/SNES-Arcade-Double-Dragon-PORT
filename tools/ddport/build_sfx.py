"""Converte efeitos gravados do arcade (rip/audio/cmd_XX.wav) em um modulo Impulse Tracker (.it) so de amostras,
que o smconv (PVSnesLib/SNESMOD) transforma em soundbank para o SPC700. Saida fora do Git.
Uso: build_sfx.py <pasta_wavs> <saida.it> <taxa_hz> cmd1 cmd2 ...   (a ordem define o indice do efeito)
"""
import sys, struct, wave
import numpy as np

def carrega(path, taxa, maxdur=0.7):
    w = wave.open(path); fr = w.getframerate()
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64)
    if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    idx = np.where(abs(a) > 600)[0]
    i0 = max(0, idx[0] - int(0.005 * fr)); i1 = min(len(a), idx[-1] + int(0.02 * fr))
    a = a[i0:min(i1, i0 + int(maxdur * fr))]
    # reamostra por FFT para 'taxa'
    n = int(len(a) * taxa / fr)
    A = np.fft.rfft(a); B = np.zeros(n // 2 + 1, complex); m = min(len(A), len(B)); B[:m] = A[:m]
    b = np.fft.irfft(B, n) * (n / len(a))
    f = min(n, int(0.01 * taxa)); b[-f:] *= np.linspace(1, 0, f)     # fade-out curto: sem estalo
    pk = np.abs(b).max() or 1
    b = (b / pk * 30000).astype(np.int16)
    n16 = (len(b) + 15) // 16 * 16                                   # BRR trabalha em blocos de 16
    return np.concatenate([b, np.zeros(n16 - len(b), np.int16)])

def monta_it(amostras, taxa, saida, nome="Double Dragon SFX"):
    ns = len(amostras)
    pad = lambda s, n: s.encode("latin1")[:n].ljust(n, b"\0")
    hdr_len = 0xC0
    orders = bytes([0, 255])
    off_ins = hdr_len + len(orders)
    off_smp = off_ins + 4 * ns
    off_pat = off_smp + 4 * ns
    off_data = off_pat + 4
    ins_sz, smp_sz = 554, 80
    off_i0 = off_data
    off_s0 = off_i0 + ins_sz * ns
    off_p0 = off_s0 + smp_sz * ns
    pat = struct.pack("<HH4x", 64, 64) + bytes(64)
    off_d0 = off_p0 + len(pat)
    out = bytearray()
    out += b"IMPM" + pad(nome, 26) + struct.pack("<H", 0x0404)
    out += struct.pack("<HHHHHHHH", 2, ns, ns, 1, 0x0214, 0x0214, 0x0009, 0)
    out += struct.pack("<BBBBBBHI4x", 128, 48, 6, 125, 128, 0, 0, 0)
    out += bytes([32] * 64) + bytes([64] * 64)
    out += orders
    out += b"".join(struct.pack("<I", off_i0 + ins_sz * i) for i in range(ns))
    out += b"".join(struct.pack("<I", off_s0 + smp_sz * i) for i in range(ns))
    out += struct.pack("<I", off_p0)
    assert len(out) == off_data
    for i in range(ns):
        ins = bytearray(ins_sz)
        ins[0:4] = b"IMPI"; ins[0x11] = 0; ins[0x12] = 0; ins[0x13] = 0
        struct.pack_into("<H", ins, 0x14, 0x0400)
        ins[0x18] = 128; ins[0x19] = 128 | 32
        struct.pack_into("<H", ins, 0x1C, 0x0200)
        ins[0x20:0x3A] = pad("sfx%02d" % i, 26)
        for note in range(120):
            ins[0x40 + note * 2] = note; ins[0x40 + note * 2 + 1] = i + 1
        out += ins
    pos = off_d0
    for i, a in enumerate(amostras):
        s = bytearray(smp_sz)
        s[0:4] = b"IMPS"; s[0x11] = 64; s[0x12] = 1 | 2; s[0x13] = 64
        s[0x14:0x2E] = pad("sfx%02d" % i, 26); s[0x2E] = 1; s[0x2F] = 32 | 128
        struct.pack_into("<IIIIIII", s, 0x30, len(a), 0, 0, taxa, 0, 0, pos)
        out += s
        pos += len(a) * 2
    out += pat
    for a in amostras: out += a.astype("<i2").tobytes()
    open(saida, "wb").write(bytes(out))

if __name__ == "__main__":
    pasta, saida, taxa = sys.argv[1], sys.argv[2], int(sys.argv[3])
    am = [carrega("%s/cmd_%s.wav" % (pasta, c), taxa) for c in sys.argv[4:]]
    monta_it(am, taxa, saida)
    print("efeitos:", len(am), "amostras:", [len(a) for a in am], "bytes BRR ~", sum(len(a) // 16 * 9 for a in am))
