"""playwright.config.ts gives the package a port in PACKAGES, for the dev
server its end-to-end tests run against: step 3 of
packages/starter/README.md."""

import unittest

from package_files import NAME, ROOT


class E2eServerTest(unittest.TestCase):
    def test_e2e_server(self):
        config = (ROOT / "playwright.config.ts").read_text()
        packages = config[config.index("const PACKAGES = {"):]
        packages = packages[:packages.index("};")]
        self.assertRegex(packages, rf"\n\s+{NAME}: \d+,",
                         "the package has no port in playwright.config.ts")


if __name__ == "__main__":
    unittest.main()
