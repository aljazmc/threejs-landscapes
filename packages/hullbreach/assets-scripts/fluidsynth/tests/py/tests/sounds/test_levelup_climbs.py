"""The level's fanfare climbs: its first four notes, a tenth of a second
each, are C, E, G and the C above, each higher than the one before.

Run: python3 -m unittest discover tests/py -p test_levelup_climbs.py
"""
import unittest

import projects
import sounds

NOTES = [523.25, 659.25, 783.99, 1046.5]


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class LevelupClimbsTest(unittest.TestCase):

    def test_levelup_climbs(self):
        samples = sounds.effect("shooter-levelup")
        heard = [sounds.pitch(samples, 0.1 * i + 0.005, 0.1 * i + 0.095) for i in range(4)]
        for note, pitch in zip(NOTES, heard, strict=True):
            self.assertAlmostEqual(pitch, note, delta=note * 0.02)
        self.assertEqual(heard, sorted(heard))
