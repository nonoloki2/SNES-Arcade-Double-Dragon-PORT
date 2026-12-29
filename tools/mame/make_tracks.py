"""Transforma as gravacoes de musica do MAME (cmd_XX.wav, 48 kHz mono) em faixas MSU-1.

Para cada musica: tira o silencio inicial, acha o periodo do loop (autocorrelacao), acha onde a repeticao
comeca (introducao + corpo), corta em "introducao + um corpo", reamostra para 44,1 kHz estereo e chama
tools/msu1/wav2msu1.py. Saida: <saida>/trilha-<n>.pcm e um relatorio (loops.txt). Tudo fica fora do Git.

Uso: python3 make_tracks.py <pasta_wav> <pasta_saida> <cmd_hex>[:n] ...
  ex.: python3 make_tracks.py /root/dd/audio rip/msu1 01:1 09:2
"""
import array, subprocess, sys, wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WAV2MSU1 = HERE.parent / "msu1" / "wav2msu1.py"


def ler(path):
    with wave.open(str(path)) as w:
        taxa = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)
        if w.getnchannels() == 2:
            x = x.reshape(-1, 2).mean(axis=1)
    return x, taxa


def sem_silencio(x, taxa):
    janela = taxa // 20
    env = np.abs(x[: len(x) // janela * janela]).reshape(-1, janela).max(axis=1)
    ativo = np.nonzero(env > 200)[0]
    return x[ativo[0] * janela:] if len(ativo) else x


def caracteristicas(x, taxa, passo=0.1):
    """Espectro em bandas (log) a cada `passo` s: o que se repete na musica, mesmo sem fase exata."""
    n_jan, hop = 2048, int(taxa * passo)
    quadros = (len(x) - n_jan) // hop
    idx = np.arange(n_jan)[None, :] + hop * np.arange(quadros)[:, None]
    esp = np.abs(np.fft.rfft(x[idx] * np.hanning(n_jan), axis=1))
    bordas = np.unique(np.geomspace(4, esp.shape[1] - 1, 40).astype(int))
    bandas = np.stack([esp[:, a:b].mean(axis=1) for a, b in zip(bordas[:-1], bordas[1:])], axis=1)
    f = np.log1p(bandas)
    f -= f.mean(axis=1, keepdims=True)
    return f / (np.linalg.norm(f, axis=1, keepdims=True) + 1e-9)


def achar_loop(x, taxa):
    """Devolve (inicio_do_loop, periodo, qualidade) em amostras, ou None."""
    passo = 0.1
    f = caracteristicas(x, taxa, passo)
    n = len(f)
    lags = list(range(int(8 / passo), min(int(150 / passo), n - int(20 / passo))))
    if not lags:
        return None
    frac = {}
    for lag in lags:
        sim = (f[:n - lag] * f[lag:]).sum(axis=1)
        frac[lag] = float((sim > 0.9).mean())
    melhor = max(frac.values())
    if melhor < 0.35:
        return None
    lag = min(l for l in lags if frac[l] >= melhor - 0.02)        # o menor periodo, nao um multiplo
    sim = (f[:n - lag] * f[lag:]).sum(axis=1)
    ok = sim > 0.9
    # inicio da parte repetida: menor t tal que de t ate o fim quase tudo repete
    resto = np.cumsum(ok[::-1])[::-1] / np.arange(len(ok), 0, -1)
    bons = np.nonzero(resto >= 0.95)[0]
    if not len(bons):
        return None
    ini = int(bons[0])
    return int(ini * passo * taxa), int(lag * passo * taxa), float(sim[ini:].mean())


def reamostrar(x, de, para):
    """Reamostragem por FFT (sem scipy)."""
    n = len(x)
    m = int(round(n * para / de))
    f = np.fft.rfft(x)
    g = np.zeros(m // 2 + 1, dtype=complex)
    k = min(len(f), len(g))
    g[:k] = f[:k]
    return np.fft.irfft(g, m) * (m / n)


def main():
    pasta, saida = Path(sys.argv[1]), Path(sys.argv[2])
    saida.mkdir(parents=True, exist_ok=True)
    rel = []
    for item in sys.argv[3:]:
        cmd, _, num = item.partition(":")
        num = num or str(int(cmd, 16))
        x, taxa = ler(pasta / ("cmd_%s.wav" % cmd))
        x = sem_silencio(x, taxa)
        r = achar_loop(x, taxa)
        if r:
            ini, per, corr = r
            fim = ini + per
            linha = "cmd %s -> trilha-%s: intro %.2fs, loop %.2fs (correlacao %.3f)" % (cmd, num, ini / taxa, per / taxa, corr)
            loop_amostra = ini
        else:
            fim, loop_amostra = len(x), 0
            linha = "cmd %s -> trilha-%s: loop NAO encontrado, usando %.1fs inteiros" % (cmd, num, len(x) / taxa)
        y = reamostrar(x[:fim], taxa, 44100)
        y = np.clip(np.rint(y), -32768, 32767).astype("<i2")
        tmp = saida / ("tmp-%s.wav" % num)
        with wave.open(str(tmp), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100)
            w.writeframes(np.repeat(y, 2).tobytes())
        loop_frame = int(round(loop_amostra * 44100 / taxa))
        subprocess.run([sys.executable, str(WAV2MSU1), str(tmp), str(saida / ("trilha-%s.pcm" % num)),
                        "--loop-frame", str(loop_frame)], check=True)
        tmp.unlink()
        rel.append(linha); print(linha)
    (saida / "loops.txt").write_text("\n".join(rel) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
