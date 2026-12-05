"""The files the test_package_*.py tests read: the package's package.json,
and the root's package.json, tsconfig.json and playwright.config.ts. The
package is the one these tests are in, by its folder name, so they hold
for a copy of the starter unchanged. Needs only the standard library."""

import json
import sys
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[3]
ROOT = PACKAGE.parents[1]
NAME = PACKAGE.name


def read(path):
    return json.loads(path.read_text())


def package():
    return read(PACKAGE / "package.json")


def root():
    return read(ROOT / "package.json")


def tsconfig():
    return read(ROOT / "tsconfig.json")


if __name__ == "__main__":
    sys.exit("a helper for the tests, not a test")
