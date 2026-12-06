"""After its climb the fanfare lands on the whole chord: from 0.45 s its
four notes ring together, each at least a third as strong as the
strongest, and nothing between them is.

Run: python3 -m unittest discover tests/py -p test_levelup_lands_on_its_chord.py
"""
import unittest

import projects
import sounds

CHORD = [523.25, 659.25, 783.99, 1046.5]
BETWEEN = [600.0, 720.0, 900.0]


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class LevelupLandsOnItsChordTest(unittest.TestCase):

    def test_levelup_lands_on_its_chord(self):
        samples = sounds.effect("shooter-levelup")
        for note in CHORD:
            with self.subTest(note=note):
                self.assertGreater(sounds.level_at(samples, 0.45, 1.1, note), 1 / 3)
        for other in BETWEEN:
            with self.subTest(other=other):
                self.assertLess(sounds.level_at(samples, 0.45, 1.1, other), 0.05)
