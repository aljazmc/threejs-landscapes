"""The shots of the three weapons, and the menu's blip and the commando's
pick, are told apart by ear: each pair differs by a quarter in length or
in brightness (the spectral centroid), or in weight, its share of energy
below 200 Hz differing by a third.

Run: python3 -m unittest discover tests/py -p test_weapon_sounds_are_told_apart.py
"""
import itertools
import unittest

import projects
import sounds

GROUPS = [["shooter-laser", "shooter-rail", "shooter-launch"], ["shooter-click", "shooter-pick"]]


def apart(a, b):
    return max(a, b) / min(a, b) >= 1.25


def weight(samples):
    return sounds.low_share(samples, 0, sounds.seconds(samples), 200)


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class WeaponSoundsAreToldApartTest(unittest.TestCase):

    def test_weapon_sounds_are_told_apart(self):
        for group in GROUPS:
            measured = {p: sounds.effect(p) for p in group}
            for a, b in itertools.combinations(group, 2):
                with self.subTest(a=a, b=b):
                    length = apart(sounds.seconds(measured[a]), sounds.seconds(measured[b]))
                    bright = apart(sounds.brightness(measured[a]), sounds.brightness(measured[b]))
                    heavy = abs(weight(measured[a]) - weight(measured[b])) >= 1 / 3
                    self.assertTrue(length or bright or heavy)
