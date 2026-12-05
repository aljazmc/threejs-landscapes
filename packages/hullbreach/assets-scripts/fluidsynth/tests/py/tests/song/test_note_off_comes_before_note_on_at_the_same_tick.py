"""Track.events() sets up the instrument first and, where one note ends as
the next starts, ends it before the next begins; a note lasts a tick at
least.

Run: python3 -m unittest discover tests/py -p test_note_off_comes_before_note_on_at_the_same_tick.py
"""
import unittest

import projects


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class NoteOffComesBeforeNoteOnAtTheSameTickTest(unittest.TestCase):

    def test_note_off_comes_before_note_on_at_the_same_tick(self):
        song = projects.module("song")
        track = song.Song(120, 4).track(33, volume=90)
        track.note(1, "C4", 1).note(0, "C4", 1).note(3, "E4", 0)
        events = track.events()
        self.assertEqual(events[0][2], bytes([0xC0, 33]))
        setup = [e for e in events if e[2][0] >> 4 in (0xB, 0xC)]
        self.assertTrue(all(tick == 0 for tick, _, _ in setup))
        notes = [(tick, message[0] >> 4) for tick, _, message in events if message[0] >> 4 in (8, 9)]
        at_one_beat = [kind for tick, kind in notes if tick == song.TICKS]
        self.assertEqual(at_one_beat, [8, 9])
        last_on = next(t for t, k in notes if k == 9 and t == 3 * song.TICKS)
        last_off = next(t for t, k in notes if k == 8 and t > last_on)
        self.assertEqual(last_off - last_on, 1)
