"""Walking from the player's start over floor cells no prop blocks reaches
every alien and every doorway, so no room is cut off. (A few single cells
are shut in by props, which is harmless.)

Run: python3 -m unittest discover tests/py -p test_every_alien_and_doorway_is_reachable.py
"""
import unittest

import map_file

shipmap = map_file.shipmap


class EveryAlienAndDoorwayIsReachableTest(unittest.TestCase):

    def test_every_alien_and_doorway_is_reachable(self):
        level = map_file.level()
        blocked = map_file.blocked(level)
        free = {(x, y) for y, row in enumerate(level["grid"]) for x, char in enumerate(row)
                if char in shipmap.FLOORS and (x, y) not in blocked}
        start = (int(level["player"][0]), int(level["player"][1]))
        reached, todo = {start}, [start]
        while todo:
            x, y = todo.pop()
            for step in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if step in free and step not in reached:
                    reached.add(step)
                    todo.append(step)
        for n, x, y in level["aliens"]:
            with self.subTest(alien=n):
                self.assertIn((int(x), int(y)), reached)
        doors = {(x, y) for y, row in enumerate(level["grid"]) for x, char in enumerate(row)
                 if char == map_file.DOOR}
        self.assertTrue(doors)
        self.assertEqual(sorted(doors - reached), [])
