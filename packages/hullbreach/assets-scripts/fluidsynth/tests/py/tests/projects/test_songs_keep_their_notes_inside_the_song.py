"""Every Song of the music has tracks, and every note starts within the
song, lasts, and plays a valid key at a valid velocity; a loop's notes may
ring past its end, which render() folds back onto the start.

Run: python3 -m unittest discover tests/py -p test_songs_keep_their_notes_inside_the_song.py
"""
import unittest

import midi_reader
import projects


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class SongsKeepTheirNotesInsideTheSongTest(unittest.TestCase):

    def test_songs_keep_their_notes_inside_the_song(self):
        for project in projects.projects():
            song = projects.build(project)
            if not projects.is_song(song):
                continue
            with self.subTest(project=project):
                self.assertTrue(song.tracks)
                self.assertGreater(song.tempo, 0)
                for track in song.tracks:
                    self.assertTrue(track.notes, f"track on channel {track.channel} has no notes")
                    for beat, key, length, velocity in track.notes:
                        self.assertTrue(0 <= beat < song.length, f"note at beat {beat}")
                        self.assertGreater(length, 0)
                        self.assertTrue(0 <= key <= 127 and 1 <= velocity <= 127)
                midi_reader.read(song.midi())
