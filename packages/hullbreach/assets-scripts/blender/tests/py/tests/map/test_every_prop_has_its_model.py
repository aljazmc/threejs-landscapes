"""Every prop of the level is a model the game can load: a project
<theme>-<model> exported as GLB.

Run: python3 -m unittest discover tests/py -p test_every_prop_has_its_model.py
"""
import unittest

import map_file
import projects


class EveryPropHasItsModelTest(unittest.TestCase):

    def test_every_prop_has_its_model(self):
        models = {model for model, *_ in map_file.level()["props"]}
        self.assertTrue(models)
        for model in sorted(models):
            with self.subTest(model=model):
                project = f"{projects.THEME}-{model}"
                self.assertIn(project, projects.projects())
                self.assertEqual(projects.export(project), "glb")
