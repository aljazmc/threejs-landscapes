"""scripts/font.py, which needs Pillow: the tests that import it skip
themselves with skip_reason(). glyph() draws test letters in a cell."""
import importlib
import sys
from pathlib import Path

try:
    import PIL
except ImportError:
    PIL = None

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
font = None
if PIL is not None:
    sys.path.insert(0, str(SCRIPTS))
    font = importlib.import_module("font")

WHITE = (255, 255, 255, 255)


def glyph(*boxes):
    """A cell of font.CELL pixels with white boxes (x0, y0, x1, y1), inclusive."""
    from PIL import Image
    cell = Image.new("RGBA", (font.CELL, font.CELL))
    for x0, y0, x1, y1 in boxes:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                cell.putpixel((x, y), WHITE)
    return cell


def inked(cell):
    """The set of (x, y) pixels with ink."""
    alpha = cell.getchannel("A")
    return {(x, y) for y in range(cell.height) for x in range(cell.width) if alpha.getpixel((x, y))}


def skip_reason():
    return None if PIL is not None else "needs Pillow"


if __name__ == "__main__":
    sys.exit("a helper for the tests, not a test")
