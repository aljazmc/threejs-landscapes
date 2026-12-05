"""Every Sheet has a cell size, rows of cells that are functions posing the
scene or None, and at least one cell to render.

Needs Blender on the PATH; skipped without it.
Run: python3 -m unittest discover tests/py -p test_sheets_have_cells_to_render.py
"""
import unittest

import blender


@unittest.skipIf(blender.skip_reason(), blender.skip_reason())
class SheetsHaveCellsToRenderTest(unittest.TestCase):

    def test_sheets_have_cells_to_render(self):
        sheets = {p: r for p, r in blender.probed().items() if r.get("kind") == "Sheet"}
        self.assertTrue(sheets)
        for project, sheet in sheets.items():
            with self.subTest(project=project):
                self.assertGreater(sheet["width"], 0)
                self.assertGreater(sheet["height"], 0)
                self.assertTrue(sheet["rows"] and all(sheet["rows"]))
                self.assertTrue(all(all(row) for row in sheet["rows"]), "a cell is neither a function nor None")
                self.assertGreater(sheet["cells"], 0)
