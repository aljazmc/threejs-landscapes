"""remove_offset() takes a constant offset out of both channels, and of a
loop as well, without changing its length.

Run: python3 -m unittest discover tests/py -p test_remove_offset_centres_the_audio.py
"""
import unittest

import projects

numpy = projects.numpy


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class RemoveOffsetCentresTheAudioTest(unittest.TestCase):

    def test_remove_offset_centres_the_audio(self):
        song = projects.module("song")
        tone = 0.3 * numpy.sin(numpy.arange(20000) * 2 * numpy.pi * 440 / song.RATE)
        audio = numpy.column_stack((tone + 0.2, tone - 0.1)).astype(numpy.float32)
        for loop in (False, True):
            with self.subTest(loop=loop):
                out = song.remove_offset(audio, loop)
                self.assertEqual(out.shape, audio.shape)
                self.assertTrue(numpy.all(numpy.abs(out.mean(axis=0)) < 0.01))
