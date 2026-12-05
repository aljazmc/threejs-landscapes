"""The package keeps its tests apart, each kind in its folder:
tests/ts/unit/*.test.ts, tests/ts/e2e/*.e2e.ts and tests/py/unit/test_*.py,
none loose in tests/: step 7 of packages/starter/README.md."""

import unittest

from package_files import PACKAGE


class TestsLayoutTest(unittest.TestCase):
    def test_tests_layout(self):
        tests = PACKAGE / "tests"
        for loose in ("*.test.ts", "ts/*.test.ts", "py/test_*.py"):
            with self.subTest(loose=loose):
                self.assertEqual(sorted(tests.glob(loose)), [],
                                 "unit tests go in tests/ts/unit and "
                                 "tests/py/unit")
        self.assertTrue(list((tests / "ts" / "unit").glob("*.test.ts")))
        self.assertTrue(list((tests / "ts" / "e2e").glob("*.e2e.ts")))
        self.assertTrue(list((tests / "py" / "unit").glob("test_*.py")))


if __name__ == "__main__":
    unittest.main()
