"""The rail gun's shot cracks at once, with its beam, which the game shows
for 0.14 s: loudest in its first 10 ms. Then, through its reload, its
capacitors whine back up: the pitch climbing from 0.35 s to 0.6 s.

Run: python3 -m unittest discover tests/py -p test_rail_cracks_with_its_beam_then_recharges.py
"""
import unittest

import projects
import sounds


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class RailCracksWithItsBeamThenRechargesTest(unittest.TestCase):

    def test_rail_cracks_with_its_beam_then_recharges(self):
        samples = sounds.effect("shooter-rail")
        self.assertLess(sounds.peak_time(samples), 0.01)
        self.assertGreater(sounds.loudness(samples, 0, 0.14), 4 * sounds.loudness(samples, 0.3, 0.6))
        climb = [sounds.crossings(samples, t, t + 0.05) for t in (0.35, 0.45, 0.55)]
        self.assertEqual(climb, sorted(climb))
        self.assertGreater(climb[-1], 2 * climb[0])
