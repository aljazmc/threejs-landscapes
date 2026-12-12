import os

import numpy

RATE = 44100

# A level cleared, 1.4 s: the ship's consoles chiming a climbing major
# arpeggio, C, E, G and the C above, each note a bright square over a soft
# triangle, landing on the whole chord, which rings out through a short echo.

NOTES = [523.25, 659.25, 783.99, 1046.5]
STEP = 0.1


# --- synthesis -------------------------------------------------------------
# A sound is a mono numpy array of floats from -1 to 1 at RATE samples per
# second. Times are in seconds, frequencies in Hz; a frequency may be a number
# or an array of the sound's length (a sweep).

def phase(frequency, duration):
    """The running phase (in cycles) of a tone whose frequency may change."""
    frequency = numpy.broadcast_to(numpy.asarray(frequency, dtype=float), (int(duration * RATE),))
    return numpy.cumsum(frequency) / RATE


def square(frequency, duration, duty=0.5):
    return numpy.where(phase(frequency, duration) % 1.0 < duty, 1.0, -1.0)


def saw(frequency, duration):
    return 2.0 * (phase(frequency, duration) % 1.0) - 1.0


def triangle(frequency, duration):
    return 2.0 * numpy.abs(saw(frequency, duration)) - 1.0


def envelope(duration, attack=0.005, decay=0.1, sustain=0.0, release=0.05, hold=0.0):
    """Attack, decay to the sustain level, hold, then release to silence,
    stretched or cut to duration."""
    parts = [numpy.linspace(0.0, 1.0, max(1, int(attack * RATE)), endpoint=False),
             numpy.linspace(1.0, sustain, max(1, int(decay * RATE)), endpoint=False),
             numpy.full(int(hold * RATE), sustain),
             numpy.linspace(sustain, 0.0, max(1, int(release * RATE)))]
    shape = numpy.concatenate(parts)
    length = int(duration * RATE)
    if len(shape) < length:
        shape = numpy.concatenate([shape, numpy.zeros(length - len(shape))])
    return shape[:length]


def echo(signal, delay, feedback=0.4, repeats=4):
    """Repeats of the sound, each delay seconds later and quieter, with room
    for them at the end."""
    step = int(delay * RATE)
    out = numpy.concatenate([signal, numpy.zeros(step * repeats)])
    for k in range(1, repeats + 1):
        out[k * step:k * step + len(signal)] += signal * feedback ** k
    return out


def mix(*sounds):
    """Sounds played together, padded to the longest."""
    length = max(len(s) for s in sounds)
    out = numpy.zeros(length)
    for s in sounds:
        out[:len(s)] += s
    return out


def delayed(signal, seconds):
    return numpy.concatenate([numpy.zeros(int(seconds * RATE)), signal])


def normalize(signal, peak=0.9):
    """Scaled to the peak level, with a short fade out so it ends cleanly."""
    signal = signal - numpy.mean(signal)
    top = numpy.max(numpy.abs(signal))
    if top > 0:
        signal = signal * (peak / top)
    tail = min(len(signal), int(0.005 * RATE))
    signal[len(signal) - tail:] *= numpy.linspace(1.0, 0.0, tail)
    return signal


# --- levelup ---------------------------------------------------------------

def tone(frequency, duration, decay):
    # a quarter duty square wave sits 0.5 below zero: centred, it adds no offset
    voice = mix(0.5 * (square(frequency, duration, duty=0.25) + 0.5), triangle(frequency, duration))
    return voice * envelope(duration, attack=0.004, decay=decay, sustain=0.25, release=duration - decay - 0.004)


def levelup():
    climb = mix(*(delayed(tone(f, 0.16, 0.08), STEP * i) for i, f in enumerate(NOTES)))
    chord = mix(*(tone(f, 0.75, 0.2) for f in NOTES)) * 0.6
    return normalize(echo(mix(climb, delayed(chord, STEP * len(NOTES))), 0.09, feedback=0.25, repeats=3), 0.8)


# --- output ----------------------------------------------------------------

def load_project(target):
    """Build the project and return what it made, its samples, with its
    output path (without extension), named after the project's folder, inside
    the package-level target directory; export.py calls it."""
    result = levelup()
    project_dir = os.path.dirname(os.path.abspath(__file__))
    # the package holds assets-scripts/fluidsynth/scripts/<project>/
    target_dir = os.path.abspath(os.path.join(project_dir, *[os.pardir] * 4, target))
    os.makedirs(target_dir, exist_ok=True)

    return result, os.path.join(target_dir, os.path.basename(project_dir))
