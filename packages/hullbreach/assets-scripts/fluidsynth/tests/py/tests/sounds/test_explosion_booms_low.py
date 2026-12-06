"""The grenade's explosion booms low: in its first half second nine tenths
of its energy is below 200 Hz, where a launch, a laser shot or a rail
shot has far less.

Run: python3 -m unittest discover tests/py -p test_explosion_booms_low.py
"""
import unittest

import projects
import sounds


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class ExplosionBoomsLowTest(unittest.TestCase):

    def test_explosion_booms_low(self):
        boom = sounds.low_share(sounds.effect("shooter-explosion"), 0, 0.5, 200)
        self.assertGreater(boom, 0.9)
        for shot in ("shooter-laser", "shooter-rail", "shooter-launch"):
            samples = sounds.effect(shot)
            with self.subTest(shot=shot):
                self.assertLess(sounds.low_share(samples, 0, sounds.seconds(samples), 200), boom)
