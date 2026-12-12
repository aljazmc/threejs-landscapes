import os

import numpy

RATE = 44100

# The grenade's explosion, 2.5 s: a sharp crack, a roar of noise whose
# muffling closes as it fades, a sub-bass boom dropping in pitch, and
# debris crackling and pattering down.


# --- synthesis -------------------------------------------------------------
# A sound is a mono numpy array of floats from -1 to 1 at RATE samples per
# second. Times are in seconds, frequencies in Hz; a frequency may be a number
# or an array of the sound's length (a sweep).

def time(duration):
    """The sample times of a sound duration seconds long."""
    return numpy.arange(int(duration * RATE)) / RATE


def phase(frequency, duration):
    """The running phase (in cycles) of a tone whose frequency may change."""
    frequency = numpy.broadcast_to(numpy.asarray(frequency, dtype=float), (int(duration * RATE),))
    return numpy.cumsum(frequency) / RATE


def sine(frequency, duration):
    return numpy.sin(2 * numpy.pi * phase(frequency, duration))


def noise(duration, seed=1):
    return numpy.random.default_rng(seed).uniform(-1.0, 1.0, int(duration * RATE))


def sweep(start, end, duration, curve=1.0):
    """A frequency gliding from start to end (exponentially, as the ear hears
    pitch); curve > 1 lingers near the start, < 1 hurries away from it."""
    t = numpy.linspace(0.0, 1.0, int(duration * RATE)) ** curve
    return start * (end / start) ** t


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


def fade(duration, rate):
    """Exponential decay: the level drops by e every 1/rate seconds."""
    return numpy.exp(-rate * time(duration))


def lowpass(signal, cutoff):
    """One-pole low-pass filter; cutoff may change over time (an array)."""
    cutoff = numpy.broadcast_to(numpy.asarray(cutoff, dtype=float), signal.shape)
    alpha = 1.0 - numpy.exp(-2.0 * numpy.pi * cutoff / RATE)
    out = numpy.empty_like(signal)
    level = 0.0
    for i, (sample, a) in enumerate(zip(signal, alpha, strict=False)):
        level += a * (sample - level)
        out[i] = level
    return out


def drive(signal, amount):
    """Soft clipping distortion, normalized so a full signal stays full."""
    return numpy.tanh(amount * signal) / numpy.tanh(amount)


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


# --- explosion -------------------------------------------------------------

def explosion():
    duration = 2.5
    cutoff = sweep(2500, 120, duration, curve=0.5)
    roar = lowpass(lowpass(noise(duration, seed=5), cutoff), cutoff) * fade(duration, 2.2)
    crack = noise(0.03, seed=6) * fade(0.03, 120)
    boom = sine(sweep(75, 28, 1.5, curve=0.7), 1.5) * envelope(1.5, attack=0.004, decay=1.4, release=0.1)
    rng = numpy.random.default_rng(7)
    debris = numpy.zeros(int(duration * RATE))
    for _ in range(70):
        at = int(2.2 * rng.uniform(0.02, 1.0) ** 1.6 * RATE)  # most of it early
        grain = noise(0.012, seed=int(rng.integers(1000))) * fade(0.012, 300) * rng.uniform(0.1, 0.5)
        debris[at:at + len(grain)] += grain[:len(debris) - at]
    return normalize(drive(mix(0.5 * crack, roar, 1.2 * boom, delayed(0.4 * debris, 0.05)), 1.5))


# --- output ----------------------------------------------------------------

def load_project(target):
    """Build the project and return what it made, its samples, with its
    output path (without extension), named after the project's folder, inside
    the package-level target directory; export.py calls it."""
    result = explosion()
    project_dir = os.path.dirname(os.path.abspath(__file__))
    # the package holds assets-scripts/fluidsynth/scripts/<project>/
    target_dir = os.path.abspath(os.path.join(project_dir, *[os.pardir] * 4, target))
    os.makedirs(target_dir, exist_ok=True)

    return result, os.path.join(target_dir, os.path.basename(project_dir))
