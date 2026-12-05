"""Song.render() stops with a message when fluidsynth is missing, before it
writes anything; with it, the tests never render.

Run: python3 -m unittest discover tests/py -p test_render_stops_without_fluidsynth.py
"""
import os
import tempfile
import unittest
from unittest import mock

import projects


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class RenderStopsWithoutFluidsynthTest(unittest.TestCase):

    def test_render_stops_without_fluidsynth(self):
        song = projects.module("song")
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(song.shutil, "which", return_value=None), \
                mock.patch.object(song.subprocess, "run") as run, \
                self.assertRaises(SystemExit) as stop:
            song.Song(120, 4).render(os.path.join(tmp, "song.ogg"))
        self.assertIn("fluidsynth is required", str(stop.exception.code))
        run.assert_not_called()
