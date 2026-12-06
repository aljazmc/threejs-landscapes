"""Choosing a commando sounds firm and short: under 0.3 s, loudest in its
first 20 ms, as the game starts at once, and nine tenths of its energy in
its first 0.15 s.

Run: python3 -m unittest discover tests/py -p test_pick_is_firm_and_short.py
"""
import unittest

import projects
import sounds

numpy = projects.numpy


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class PickIsFirmAndShortTest(unittest.TestCase):

    def test_pick_is_firm_and_short(self):
        samples = sounds.effect("shooter-pick")
        self.assertLess(sounds.seconds(samples), 0.3)
        self.assertLess(sounds.peak_time(samples), 0.02)
        energy = numpy.cumsum(samples ** 2)
        self.assertGreater(energy[int(0.15 * sounds.RATE)] / energy[-1], 0.9)
