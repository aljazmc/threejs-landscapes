"""Every piece of music (a project returning a Song) has its committed
src/res/<theme>-<name>.ogg and the .mp3 for Safari, and no WAV; project.sh
tells music from effects by "Song(" in the script, so the script says it.

Run: python3 -m unittest discover tests/py -p test_music_has_its_ogg_and_mp3.py
"""
import unittest

import projects


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class MusicHasItsOggAndMp3Test(unittest.TestCase):

    def test_music_has_its_ogg_and_mp3(self):
        songs = [p for p in projects.projects() if projects.is_song(projects.build(p))]
        self.assertTrue(songs, "no music")
        for project in songs:
            with self.subTest(project=project):
                self.assertIn("Song(", projects.source(project).read_text())
                for extension in (".ogg", ".mp3"):
                    self.assertTrue((projects.RES / (project + extension)).is_file(),
                                    f"src/res/{project}{extension} is missing: ./project.sh audio")
                self.assertFalse((projects.RES / (project + ".wav")).exists())
