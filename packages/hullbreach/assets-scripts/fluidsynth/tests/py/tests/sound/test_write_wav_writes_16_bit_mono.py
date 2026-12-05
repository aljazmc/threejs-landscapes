"""write_wav() writes 16-bit mono PCM at RATE, clipping what lies beyond
-1 and 1 instead of wrapping it around.

Run: python3 -m unittest discover tests/py -p test_write_wav_writes_16_bit_mono.py
"""
import os
import tempfile
import unittest
import wave

import projects

numpy = projects.numpy


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class WriteWavWrites16BitMonoTest(unittest.TestCase):

    def test_write_wav_writes_16_bit_mono(self):
        sound = projects.module("sound")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "out.wav")
            sound.write_wav(numpy.array([0.0, 0.5, -0.5, 2.0, -2.0]), path)
            with wave.open(path) as file:
                self.assertEqual((file.getnchannels(), file.getsampwidth(), file.getframerate()),
                                 (1, 2, sound.RATE))
                samples = numpy.frombuffer(file.readframes(file.getnframes()), "<i2").tolist()
        self.assertEqual(samples, [0, 16383, -16383, 32767, -32767])
