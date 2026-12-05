"""chord() stacks the intervals of its kind on the root.

Run: python3 -m unittest discover tests/py -p test_chords_stack_their_intervals.py
"""
import unittest

import projects


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class ChordsStackTheirIntervalsTest(unittest.TestCase):

    def test_chords_stack_their_intervals(self):
        chord = projects.module("song").chord
        self.assertEqual(chord("C4"), [60, 63, 67])
        self.assertEqual(chord("C4", "major"), [60, 64, 67])
        self.assertEqual(chord("A3", "minor7"), [57, 60, 64, 67])
        self.assertEqual(chord(36, "power"), [36, 43, 48])
        with self.assertRaises(KeyError):
            chord("C4", "augmented")
