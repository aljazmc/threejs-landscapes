"""The player and every alien start on a floor cell no prop blocks, and the
aliens are numbered 1, 2, 3... in order.

Run: python3 -m unittest discover tests/py -p test_player_and_aliens_start_on_free_floor.py
"""
import unittest

import map_file

shipmap = map_file.shipmap


class PlayerAndAliensStartOnFreeFloorTest(unittest.TestCase):

    def test_player_and_aliens_start_on_free_floor(self):
        level = map_file.level()
        blocked = map_file.blocked(level)
        self.assertIsNotNone(level["player"])
        self.assertIn(level["player"][2], (0, 90, 180, 270))
        starts = [("player", *level["player"][:2])] + [(f"alien {n}", x, y) for n, x, y in level["aliens"]]
        for who, x, y in starts:
            with self.subTest(who=who):
                self.assertIn(map_file.cell(level, x, y), shipmap.FLOORS)
                self.assertNotIn((int(x), int(y)), blocked)
        self.assertEqual([n for n, _, _ in level["aliens"]], list(range(1, len(level["aliens"]) + 1)))
