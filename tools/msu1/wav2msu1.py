"""Converte WAV PCM para faixas de áudio MSU-1."""

import argparse
import struct
import tempfile
import wave
from pathlib import Path


SAMPLE_RATE = 44_100
BLOCK_FRAMES = 8192


def convert_wav(source: Path, destination: Path, loop_frame: int = 0) -> None:
    """Grava áudio estéreo de 16 bits e um ponto de loop em quadros."""
    if source.resolve() == destination.resolve():
        raise ValueError("a entrada e a saída devem ser arquivos distintos")

    temporary_path = None
    try:
        with wave.open(str(source), "rb") as wav:
            channels = wav.getnchannels()
            if channels not in (1, 2):
                raise ValueError("a entrada deve ser mono ou estéreo")
            if wav.getframerate() != SAMPLE_RATE or wav.getsampwidth() != 2:
                raise ValueError("a entrada deve ser WAV PCM de 16 bits a 44.100 Hz")
            frames = wav.getnframes()
            if frames == 0:
                raise ValueError("o WAV não contém quadros de áudio")
            if not 0 <= loop_frame < frames or loop_frame > 0xFFFFFFFF:
                raise ValueError("o ponto de loop deve indicar um quadro válido do áudio")

            bytes_per_frame = 2 * channels
            with tempfile.NamedTemporaryFile(
                mode="wb", dir=destination.parent, delete=False
            ) as output:
                temporary_path = Path(output.name)
                output.write(struct.pack("<4sI", b"MSU1", loop_frame))
                remaining = frames
                while remaining:
                    count = min(remaining, BLOCK_FRAMES)
                    block = wav.readframes(count)
                    if len(block) != count * bytes_per_frame:
                        raise ValueError("o bloco de áudio do WAV está truncado")
                    if channels == 1:
                        stereo = bytearray(count * 4)
                        stereo[0::4] = stereo[2::4] = block[0::2]
                        stereo[1::4] = stereo[3::4] = block[1::2]
                        block = stereo
                    output.write(block)
                    remaining -= count
                if wav.readframes(1):
                    raise ValueError("o WAV termina com um quadro de áudio incompleto")

        temporary_path.replace(destination)
        temporary_path = None
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path, help="WAV PCM de 16 bits a 44.100 Hz")
    parser.add_argument("saida", type=Path, help="faixa de destino, por exemplo demo-1.pcm")
    parser.add_argument(
        "--loop-frame", type=int, default=0,
        help="índice do primeiro quadro do loop, a partir de zero (padrão: 0)",
    )
    args = parser.parse_args(argv)
    if args.saida.suffix.lower() != ".pcm":
        parser.error("a saída deve ter extensão .pcm")
    try:
        convert_wav(args.entrada, args.saida, args.loop_frame)
    except (OSError, ValueError, wave.Error, EOFError) as exc:
        parser.exit(1, f"wav2msu1: {exc or 'cabeçalho WAV incompleto'}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
