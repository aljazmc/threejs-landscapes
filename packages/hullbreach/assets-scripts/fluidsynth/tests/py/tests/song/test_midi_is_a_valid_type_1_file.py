"""Song.midi() writes a type 1 Standard MIDI File: a tempo track, then one
track per instrument, every one ending at the song's end (its tail
included), with the tempo the song was given.

Run: python3 -m unittest discover tests/py -p test_midi_is_a_valid_type_1_file.py
"""
import unittest

import midi_reader
import projects


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class MidiIsAValidType1FileTest(unittest.TestCase):

    def test_midi_is_a_valid_type_1_file(self):
        song = projects.module("song")
        music = song.Song(100, 8, tail=1.5)
        music.track(48).chord(0, song.chord("D3"), 4).chord(4, song.chord("A2", "major"), 4)
        music.track(0, drums=True).note(0, 36, 0.5).note(7.5, 38, 0.5)
        midi = midi_reader.read(music.midi())
        self.assertEqual((midi["format"], midi["division"], len(midi["tracks"])), (1, song.TICKS, 3))
        tempo = midi["tracks"][0][0][1]
        self.assertEqual(tempo[:3], b"\xff\x51\x03")
        self.assertEqual(int.from_bytes(tempo[3:], "big"), 600_000)
        end = round((8 + 1.5 * 100 / 60) * song.TICKS)
        for track in midi["tracks"]:
            self.assertEqual(track[-1][0], end)
        ons = [m for _, m in midi["tracks"][2] if m[0] >> 4 == 9]
        self.assertTrue(ons and all(m[0] & 0x0F == 9 for m in ons))
