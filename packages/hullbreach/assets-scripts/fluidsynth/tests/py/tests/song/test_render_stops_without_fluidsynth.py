"""Song.render() stops with a message when fluidsynth is missing, before it
runs anything; with it, the tests never render.

Run: python3 -m unittest discover tests/py -p test_render_stops_without_fluidsynth.py
"""
import shutil
import subprocess
import unittest
from unittest import mock

import projects


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class RenderStopsWithoutFluidsynthTest(unittest.TestCase):

    def test_render_stops_without_fluidsynth(self):
        song = projects.helpers
        with mock.patch.object(shutil, "which", return_value=None), \
                mock.patch.object(subprocess, "run") as run, \
                self.assertRaises(SystemExit) as stop:
            song.Song(120, 4).render()
        self.assertIn("fluidsynth is required", str(stop.exception.code))
        run.assert_not_called()
