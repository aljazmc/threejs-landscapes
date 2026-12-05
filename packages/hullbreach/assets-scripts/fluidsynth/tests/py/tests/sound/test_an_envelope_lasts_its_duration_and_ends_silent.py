"""envelope() is as long as its duration whether its parts are shorter or
longer, rises from silence, peaks at 1 and, given room, ends in silence.

Run: python3 -m unittest discover tests/py -p test_an_envelope_lasts_its_duration_and_ends_silent.py
"""
import unittest

import projects

numpy = projects.numpy


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class AnEnvelopeLastsItsDurationAndEndsSilentTest(unittest.TestCase):

    def test_an_envelope_lasts_its_duration_and_ends_silent(self):
        sound = projects.module("sound")
        long = sound.envelope(1.0, attack=0.01, decay=0.1, sustain=0.5, release=0.1, hold=0.2)
        self.assertEqual(len(long), sound.RATE)
        self.assertEqual(long[0], 0.0)
        self.assertAlmostEqual(long.max(), 1.0, places=2)
        self.assertEqual(long[-1], 0.0)
        cut = sound.envelope(0.05, attack=0.01, decay=0.2, sustain=0.5)
        self.assertEqual(len(cut), int(0.05 * sound.RATE))
        self.assertTrue(numpy.all((cut >= 0) & (cut <= 1)))
