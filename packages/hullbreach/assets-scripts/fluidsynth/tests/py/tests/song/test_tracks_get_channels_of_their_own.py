"""Every track of a Song plays on a channel of its own, skipping channel 9,
which only drums use.

Run: python3 -m unittest discover tests/py -p test_tracks_get_channels_of_their_own.py
"""
import unittest

import projects


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class TracksGetChannelsOfTheirOwnTest(unittest.TestCase):

    def test_tracks_get_channels_of_their_own(self):
        song = projects.module("song").Song(120, 4)
        tracks = [song.track(48) for _ in range(10)] + [song.track(0, drums=True)]
        self.assertEqual([t.channel for t in tracks], [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 9])
