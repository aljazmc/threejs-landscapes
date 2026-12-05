"""The committed src/res/<theme>-<name>.wav of every sound effect is,
byte for byte, what its script writes now: a script changed without
./project.sh audio fails here.

Run: python3 -m unittest discover tests/py -p test_committed_wavs_are_what_the_scripts_write.py
"""
import os
import tempfile
import unittest
from pathlib import Path

import projects


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class CommittedWavsAreWhatTheScriptsWriteTest(unittest.TestCase):

    def test_committed_wavs_are_what_the_scripts_write(self):
        sound = projects.module("sound")
        for project in projects.projects():
            result = projects.build(project)
            if projects.is_song(result):
                continue
            with self.subTest(project=project), tempfile.TemporaryDirectory() as tmp:
                path = os.path.join(tmp, project + ".wav")
                sound.write_wav(result, path)
                committed = projects.RES / (project + ".wav")
                self.assertTrue(committed.is_file(), f"{committed} is missing: ./project.sh audio")
                self.assertEqual(Path(path).read_bytes(), committed.read_bytes(),
                                 f"src/res/{project}.wav is out of date: ./project.sh audio")
