"""The level as the game reads it, from the lines of layout() in
scripts/shipmap.py (what exportmap.py writes to src/res/<theme>-map.txt):
the grid of cells, the props and the marks."""
import importlib
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
shipmap = importlib.import_module("shipmap")

WALLS = "#W"
DOOR = "d"


def parse(lines):
    """{"grid": [rows], "props": [(model, x, y, angle, box or None)],
    "player": (x, y, angle), "aliens": [(n, x, y)]}"""
    grid = lines[:shipmap.HEIGHT]
    props, player, aliens = [], None, []
    for line in lines[shipmap.HEIGHT:]:
        words = line.split()
        if words[0] == "player":
            player = tuple(float(v) for v in words[1:])
        elif words[0] == "alien":
            aliens.append((int(words[1]), float(words[2]), float(words[3])))
        else:
            box = None if words[4] == "-" else tuple(int(v) for v in words[4].split(","))
            props.append((words[0], float(words[1]), float(words[2]), float(words[3]), box))
    return {"grid": grid, "props": props, "player": player, "aliens": aliens}


def level():
    return parse(shipmap.layout())


def blocked(level):
    """The cells the props fill."""
    cells = set()
    for *_, box in level["props"]:
        if box:
            x0, y0, x1, y1 = box
            cells |= {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
    return cells


def cell(level, x, y):
    """The cell character at (x, y): the one a point in it stands on."""
    return level["grid"][int(y)][int(x)]
