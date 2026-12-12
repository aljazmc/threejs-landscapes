"""Writes the level's layout for the game, src/res/<theme>-map.txt, from
layout() of <module>.py beside this script: one line per row of cells, then
the props and the start positions."""

import os
import runpy
import sys

if len(sys.argv) != 3:
    sys.exit("usage: python3 exportmap.py <module> <theme>")
module, theme = sys.argv[1:]
scripts_dir = os.path.dirname(os.path.abspath(__file__))
script = os.path.join(scripts_dir, module + ".py")
if not os.path.isfile(script):
    sys.exit(f"layout not found: {script}")
layout = runpy.run_path(script)["layout"]
# the package holds assets-scripts/blender/scripts/
res_dir = os.path.abspath(os.path.join(scripts_dir, *[os.pardir] * 3, "src", "res"))
os.makedirs(res_dir, exist_ok=True)
with open(os.path.join(res_dir, f"{theme}-map.txt"), "w") as file:
    file.write("\n".join(layout()) + "\n")
