"""noise() is the same for the same seed and differs for another, so a
script always writes the same file.

Run: python3 -m unittest discover tests/py -p test_random_sounds_come_from_the_seed.py
"""
import unittest

import projects

numpy = projects.numpy


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class RandomSoundsComeFromTheSeedTest(unittest.TestCase):

    def test_random_sounds_come_from_the_seed(self):
        sound = projects.helpers
        self.assertTrue(numpy.array_equal(sound.noise(0.05, 3), sound.noise(0.05, 3)))
        self.assertFalse(numpy.array_equal(sound.noise(0.05, 3), sound.noise(0.05, 4)))
