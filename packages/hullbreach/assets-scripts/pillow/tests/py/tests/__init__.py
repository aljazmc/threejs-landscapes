"""The Python tests of the Pillow script, one test a file. unittest
discover finds them here, as a package, and puts tests/py first on
sys.path, so they import the helpers there: font_file, load_font. The
tests of the committed font need only Python; those of font.py need
Pillow and skip without it.

Run all: python3 -m unittest discover tests/py
Run one: python3 -m unittest discover tests/py -p test_flipped_turns_a_circumflex_into_a_caron.py
(from assets-scripts/pillow; pytests.py at the root runs them all)
"""
