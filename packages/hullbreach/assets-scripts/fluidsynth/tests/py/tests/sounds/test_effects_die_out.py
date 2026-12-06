"""Every sound effect dies out: its last twentieth is at most a tenth as
loud as its loudest moment, so none stops while still sounding, and the
fanfare's echoes and the explosion's rumble fade into silence.

Run: python3 -m unittest discover tests/py -p test_effects_die_out.py
"""
import unittest

import projects
import sounds


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class EffectsDieOutTest(unittest.TestCase):

    def test_effects_die_out(self):
        for project in projects.projects():
            samples = projects.build(project)
            if projects.is_song(samples):
                continue
            with self.subTest(project=project):
                length = sounds.seconds(samples)
                end = sounds.loudness(samples, length * 0.95, length)
                self.assertLess(end, 0.1 * max(sounds.envelope(samples)))
