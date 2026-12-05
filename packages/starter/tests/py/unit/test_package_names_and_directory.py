"""The package is named @aljazmc/<folder>, says where it lives (step 1 of
packages/starter/README.md for a new package) and checks its types with
the root's ct:<folder> (step 2)."""

import unittest

from package_files import NAME, package


class NamesAndDirectoryTest(unittest.TestCase):
    def test_names_and_directory(self):
        found = package()
        self.assertEqual(found["name"], f"@aljazmc/{NAME}")
        self.assertEqual(found["repository"]["directory"], f"packages/{NAME}")
        self.assertEqual(found["scripts"]["checktypes"], f"yarn ct:{NAME}")


if __name__ == "__main__":
    unittest.main()
