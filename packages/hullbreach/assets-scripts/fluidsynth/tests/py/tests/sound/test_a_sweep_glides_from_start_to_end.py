"""sweep() starts at its first frequency, ends at its second and moves only
one way, as long as the duration.

Run: python3 -m unittest discover tests/py -p test_a_sweep_glides_from_start_to_end.py
"""
import unittest

import projects

numpy = projects.numpy


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class ASweepGlidesFromStartToEndTest(unittest.TestCase):

    def test_a_sweep_glides_from_start_to_end(self):
        sound = projects.module("sound")
        for start, end, curve in ((1900, 260, 0.6), (100, 800, 1.0), (300, 600, 2.0)):
            with self.subTest(start=start, end=end, curve=curve):
                pitch = sound.sweep(start, end, 0.5, curve)
                self.assertEqual(len(pitch), int(0.5 * sound.RATE))
                self.assertAlmostEqual(pitch[0], start)
                self.assertAlmostEqual(pitch[-1], end)
                steps = numpy.diff(pitch)
                self.assertTrue(numpy.all(steps <= 0) if end < start else numpy.all(steps >= 0))
