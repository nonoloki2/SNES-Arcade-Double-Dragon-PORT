"""Classifica as gravacoes cmd_XX.wav: silencio, efeito curto ou musica (longa/em loop).
O som comeca no quadro 200 (~3,3 s). Uso: python3 analisa_audio.py <pasta_wav>
"""
import array, glob, os, sys, wave

TAXA_JANELA = 0.05  # s


def energia(path):
    w = wave.open(path)
    taxa, ch = w.getframerate(), w.getnchannels()
    a = array.array("h", w.readframes(w.getnframes()))
    passo = int(taxa * ch * TAXA_JANELA)
    return [max((abs(x) for x in a[i:i + passo]), default=0) for i in range(0, len(a), passo)]


def main():
    pasta = sys.argv[1]
    base = None
    for f in sorted(glob.glob(os.path.join(pasta, "cmd_*.wav"))):
        e = energia(f)
        ini = int(3.0 / TAXA_JANELA)            # antes do comando: so o ruido de fundo
        ruido = max(e[:ini]) if e[:ini] else 0
        lim = ruido * 2 + 300
        ativos = [i for i in range(ini, len(e)) if e[i] > lim]
        if not ativos:
            tipo, dur, pico = "vazio", 0.0, 0
        else:
            dur = (ativos[-1] - ativos[0]) * TAXA_JANELA
            pico = max(e[ativos[0]:ativos[-1] + 1])
            tipo = "MUSICA/loop" if ativos[-1] >= len(e) - 4 else "efeito"
        print("%s  %-12s inicio=%.2fs dur=%.1fs pico=%d" % (
            os.path.basename(f)[4:6], tipo, (ativos[0] * TAXA_JANELA - 3.3) if ativos else 0, dur, pico))


if __name__ == "__main__":
    main()
