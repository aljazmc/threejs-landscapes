"""key() reads MIDI keys from names: C4 is middle C (60), sharps and flats
move a semitone, octaves twelve, and numbers pass through.

Run: python3 -m unittest discover tests/py -p test_key_names.py
"""
import unittest

import projects


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class KeyNamesTest(unittest.TestCase):

    def test_key_names(self):
        key = projects.module("song").key
        for name, expected in (("C4", 60), ("A4", 69), ("F#3", 54), ("Bb2", 46), ("c-1", 0),
                               ("G9", 127), ("C##4", 62), ("E#4", 65), (38, 38)):
            with self.subTest(name=name):
                self.assertEqual(key(name), expected)
