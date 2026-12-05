"""noise() and pluck() are the same for the same seed and differ for
another, so a script always writes the same file.

Run: python3 -m unittest discover tests/py -p test_random_sounds_come_from_the_seed.py
"""
import unittest

import projects

numpy = projects.numpy


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class RandomSoundsComeFromTheSeedTest(unittest.TestCase):

    def test_random_sounds_come_from_the_seed(self):
        sound = projects.module("sound")
        for make in (lambda seed: sound.noise(0.05, seed), lambda seed: sound.pluck(220, 0.05, seed=seed)):
            self.assertTrue(numpy.array_equal(make(3), make(3)))
            self.assertFalse(numpy.array_equal(make(3), make(4)))
