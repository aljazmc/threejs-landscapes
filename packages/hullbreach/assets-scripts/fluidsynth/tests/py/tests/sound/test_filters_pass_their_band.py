"""lowpass() lets a low tone through and quiets a high one, highpass() the
other way round, and resonant() stays finite with a sweeping cutoff.

Run: python3 -m unittest discover tests/py -p test_filters_pass_their_band.py
"""
import unittest

import projects

numpy = projects.numpy


def level(signal):
    """RMS level after the filter has settled."""
    return float(numpy.sqrt(numpy.mean(signal[len(signal) // 4:] ** 2)))


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class FiltersPassTheirBandTest(unittest.TestCase):

    def test_filters_pass_their_band(self):
        sound = projects.module("sound")
        low, high = sound.sine(100, 0.2), sound.sine(8000, 0.2)
        self.assertGreater(level(sound.lowpass(low, 1000)), 0.6)
        self.assertLess(level(sound.lowpass(high, 1000)), 0.15)
        self.assertGreater(level(sound.highpass(high, 1000)), 0.6)
        self.assertLess(level(sound.highpass(low, 1000)), 0.15)
        swept = sound.resonant(sound.saw(220, 0.2), sound.sweep(5000, 200, 0.2), q=6.0)
        self.assertTrue(numpy.all(numpy.isfinite(swept)))
