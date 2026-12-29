import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

from wav2msu1 import BLOCK_FRAMES, convert_wav


class ConvertWavTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.source = root / "entrada.wav"
        self.destination = root / "demo-1.pcm"

    def write_wav(self, data=b"\0" * 8, *, channels=2, width=2, rate=44100):
        with wave.open(str(self.source), "wb") as wav:
            wav.setparams((channels, width, rate, 0, "NONE", "not compressed"))
            wav.writeframes(data)

    def test_stereo_preserves_pcm_and_writes_loop_frame(self):
        samples = struct.pack("<hhhh", -32768, 55, 123, 32767)
        self.write_wav(samples)
        convert_wav(self.source, self.destination, 1)
        self.assertEqual(self.destination.read_bytes(), b"MSU1\x01\0\0\0" + samples)

    def test_mono_duplicates_each_sample_across_multiple_blocks(self):
        count = BLOCK_FRAMES + 1
        sample = struct.pack("<h", -1234)
        self.write_wav(sample * count, channels=1)
        convert_wav(self.source, self.destination)
        self.assertEqual(self.destination.read_bytes(), b"MSU1\0\0\0\0" + sample * 2 * count)

    def test_rejects_invalid_loop(self):
        self.write_wav()
        for loop in (-1, 2, 2**32):
            with self.subTest(loop=loop), self.assertRaisesRegex(ValueError, "loop"):
                convert_wav(self.source, self.destination, loop)
        self.assertFalse(self.destination.exists())

    def test_rejects_incompatible_format_or_empty_audio(self):
        for options, message in (({"rate": 48000}, "44.100"), ({"width": 1}, "16 bits"),
                                 ({"channels": 3}, "mono"), ({"data": b""}, "quadros")):
            with self.subTest(options=options), self.assertRaisesRegex(ValueError, message):
                self.write_wav(**options)
                convert_wav(self.source, self.destination)

    def test_rejects_partial_frame(self):
        self.write_wav(b"\0" * 5)
        with self.assertRaisesRegex(ValueError, "incompleto"):
            convert_wav(self.source, self.destination)
        self.assertFalse(self.destination.exists())

    def test_truncated_wav_keeps_old_output_and_cleans_temp_file(self):
        self.write_wav()
        self.source.write_bytes(self.source.read_bytes()[:-1])
        self.destination.write_bytes(b"anterior")
        with self.assertRaisesRegex(ValueError, "truncado"):
            convert_wav(self.source, self.destination)
        self.assertEqual(self.destination.read_bytes(), b"anterior")
        self.assertCountEqual(self.source.parent.iterdir(), (self.source, self.destination))

    def test_rejects_same_input_and_output(self):
        self.write_wav()
        original = self.source.read_bytes()
        with self.assertRaisesRegex(ValueError, "distintos"):
            convert_wav(self.source, self.source)
        self.assertEqual(self.source.read_bytes(), original)

    def test_cli(self):
        self.write_wav()
        command = [sys.executable, str(Path(__file__).with_name("wav2msu1.py")),
                   str(self.source), str(self.destination), "--loop-frame", "1"]
        subprocess.run(command, check=True, capture_output=True)
        self.assertEqual(self.destination.read_bytes()[:8], b"MSU1\x01\0\0\0")
        self.source.write_bytes(b"RIFF")
        failed = subprocess.run(command, check=False, capture_output=True)
        self.assertEqual(failed.returncode, 1)
        self.assertNotIn(b"Traceback", failed.stderr)


if __name__ == "__main__":
    unittest.main()
