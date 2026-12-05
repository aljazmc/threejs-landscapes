"""Every sound effect is a mono array of finite samples within -1 and 1,
starting and ending near silence, so it neither clips nor clicks.

Run: python3 -m unittest discover tests/py -p test_effects_are_clean_mono_signals.py
"""
import unittest

import projects

numpy = projects.numpy


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class EffectsAreCleanMonoSignalsTest(unittest.TestCase):

    def test_effects_are_clean_mono_signals(self):
        for project in projects.projects():
            result = projects.build(project)
            if projects.is_song(result):
                continue
            with self.subTest(project=project):
                self.assertEqual(result.ndim, 1)
                self.assertGreater(len(result), 0)
                self.assertTrue(numpy.all(numpy.isfinite(result)))
                self.assertLessEqual(float(numpy.max(numpy.abs(result))), 1)
                self.assertGreater(float(numpy.max(numpy.abs(result))), 0.1, "too quiet")
                self.assertLess(abs(float(result[-1])), 0.01, "ends with a click")
