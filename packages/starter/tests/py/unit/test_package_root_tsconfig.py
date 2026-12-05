"""The root tsconfig.json has a path to the package and references it:
step 3 of packages/starter/README.md."""

import unittest

from package_files import NAME, tsconfig


class RootTsconfigTest(unittest.TestCase):
    def test_root_tsconfig(self):
        found = tsconfig()
        self.assertEqual(found["compilerOptions"]["paths"][f"@aljazmc/{NAME}"],
                         [f"./packages/{NAME}"])
        self.assertIn({"path": f"./packages/{NAME}"}, found["references"])


if __name__ == "__main__":
    unittest.main()
