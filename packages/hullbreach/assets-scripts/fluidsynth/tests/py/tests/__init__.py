"""The Python tests of the FluidSynth scripts, one test a file. unittest
discover finds them here, as a package, and puts tests/py first on
sys.path, so they import the helpers there: load_common, projects,
midi_reader. Tests that build sounds need numpy and skip without it; none
plays a Song, so fluidsynth is never run.

Run all: python3 -m unittest discover tests/py
Run one: python3 -m unittest discover tests/py -p test_key_names.py
(from assets-scripts/fluidsynth; pytests.py at the root runs them all)
"""
