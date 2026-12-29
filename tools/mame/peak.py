"""Mostra duracao e pico de um WAV (diagnostico). Uso: python3 peak.py arquivo.wav [inicio_s]"""
import array, sys, wave
w = wave.open(sys.argv[1]); ini = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
w.setpos(int(ini * w.getframerate()))
a = array.array("h", w.readframes(w.getnframes()))
print("%s: %.1fs pico=%d" % (sys.argv[1], w.getnframes() / w.getframerate(), max((abs(x) for x in a), default=0)))
