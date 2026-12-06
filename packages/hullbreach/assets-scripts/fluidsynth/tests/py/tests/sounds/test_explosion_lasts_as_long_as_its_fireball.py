"""The explosion is heard as long as it is seen: it bursts at once, its
loudest in its first 0.1 s, as the fireball starts, and it stays above a
tenth of that until the fireball has burnt out (EXPLOSION_TIME of
src/game/fx.ts, 1.3 s), its rumble fading after.

Run: python3 -m unittest discover tests/py -p test_explosion_lasts_as_long_as_its_fireball.py
"""
import re
import unittest

import projects
import sounds

FX = projects.PACKAGE / "src" / "game" / "fx.ts"


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class ExplosionLastsAsLongAsItsFireballTest(unittest.TestCase):

    def test_explosion_lasts_as_long_as_its_fireball(self):
        burns = float(re.search(r"^const EXPLOSION_TIME = ([\d.]+);$", FX.read_text(), re.M).group(1))
        samples = sounds.effect("shooter-explosion")
        self.assertLess(sounds.peak_time(samples), 0.1)
        loudest = max(sounds.envelope(samples, 0.05))
        burning = sounds.envelope(samples, 0.05)[:int(burns / 0.05)]
        self.assertGreater(min(burning), 0.1 * loudest)
        self.assertGreater(sounds.seconds(samples), burns)
