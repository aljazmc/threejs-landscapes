"""normalize() removes the offset, scales the loudest sample to the peak
and fades the end out, so a sound never stops with a click.

Run: python3 -m unittest discover tests/py -p test_normalize_reaches_the_peak_and_ends_quietly.py
"""
import unittest

import projects

numpy = projects.numpy


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class NormalizeReachesThePeakAndEndsQuietlyTest(unittest.TestCase):

    def test_normalize_reaches_the_peak_and_ends_quietly(self):
        sound = projects.module("sound")
        signal = 0.2 + 0.1 * sound.sine(440, 0.5)
        out = sound.normalize(signal.copy(), 0.8)
        self.assertAlmostEqual(float(numpy.max(numpy.abs(out))), 0.8, places=3)
        self.assertLess(abs(float(numpy.mean(out))), 0.01)
        self.assertEqual(out[-1], 0.0)
        silence = sound.normalize(numpy.zeros(1000))
        self.assertFalse(numpy.any(silence))
