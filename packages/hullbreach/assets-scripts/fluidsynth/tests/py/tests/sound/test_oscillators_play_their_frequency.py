"""sine, square, saw and triangle play the frequency they are given: a
second of each crosses zero upwards that many times, from -1 to 1.

Run: python3 -m unittest discover tests/py -p test_oscillators_play_their_frequency.py
"""
import unittest

import projects

numpy = projects.numpy


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class OscillatorsPlayTheirFrequencyTest(unittest.TestCase):

    def test_oscillators_play_their_frequency(self):
        sound = projects.module("sound")
        for wave in ("sine", "square", "saw", "triangle"):
            with self.subTest(wave=wave):
                signal = getattr(sound, wave)(441.0, 1.0)
                self.assertEqual(len(signal), sound.RATE)
                rising = numpy.count_nonzero((signal[:-1] < 0) & (signal[1:] >= 0))
                self.assertLessEqual(abs(rising - 441), 1)
                self.assertGreaterEqual(signal.min(), -1.0)
                self.assertLessEqual(signal.max(), 1.0)
