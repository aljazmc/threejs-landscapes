"""echo() lengthens a sound by its repeats, each quieter by the feedback;
mix() pads its sounds to the longest; delayed() starts a sound later.

Run: python3 -m unittest discover tests/py -p test_echo_and_mix_make_room_for_every_part.py
"""
import unittest

import projects

numpy = projects.numpy


@unittest.skipIf(projects.skip_reason(), projects.skip_reason())
class EchoAndMixMakeRoomForEveryPartTest(unittest.TestCase):

    def test_echo_and_mix_make_room_for_every_part(self):
        sound = projects.module("sound")
        click = numpy.zeros(10)
        click[0] = 1.0
        echoed = sound.echo(click, 0.01, feedback=0.5, repeats=3)
        step = int(0.01 * sound.RATE)
        self.assertEqual(len(echoed), 10 + 3 * step)
        self.assertEqual([echoed[k * step] for k in range(4)], [1.0, 0.5, 0.25, 0.125])
        mixed = sound.mix(numpy.ones(5), numpy.ones(8))
        self.assertEqual(mixed.tolist(), [2.0] * 5 + [1.0] * 3)
        later = sound.delayed(numpy.ones(3), 2 / sound.RATE)
        self.assertEqual(later.tolist(), [0.0, 0.0, 1.0, 1.0, 1.0])
