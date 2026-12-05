"""The root depends on the package and has its scripts, b:, bp:, ct:, s:,
sp: and w:<folder>: step 3 of packages/starter/README.md."""

import unittest

from package_files import NAME, root


class RootScriptsTest(unittest.TestCase):
    def test_root_scripts(self):
        found = root()
        self.assertEqual(found["dependencies"][f"@aljazmc/{NAME}"], "workspace:*")
        for script in ("b", "bp", "ct", "s", "sp", "w"):
            with self.subTest(script=script):
                self.assertIn(NAME, found["scripts"][f"{script}:{NAME}"])


if __name__ == "__main__":
    unittest.main()
