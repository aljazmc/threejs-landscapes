import os

import numpy

RATE = 44100

# An alien's death screech, 1.3 s: a shrill saw cry with a fast tremble,
# falling and choking off, roughened by a little distortion and breathy noise.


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


def saw(frequency, duration):
    return 2.0 * (phase(frequency, duration) % 1.0) - 1.0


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


def highpass(signal, cutoff):
    return signal - lowpass(signal, cutoff)


def resonant(signal, cutoff, q=4.0):
    """Two-pole resonant low-pass (a state variable filter), for the whine
    of sweeping filters; cutoff may change over time."""
    cutoff = numpy.broadcast_to(numpy.asarray(cutoff, dtype=float), signal.shape)
    f = 2.0 * numpy.sin(numpy.pi * numpy.minimum(cutoff, RATE / 6) / RATE)
    damping = 1.0 / q
    low = band = 0.0
    out = numpy.empty_like(signal)
    for i, (sample, fi) in enumerate(zip(signal, f, strict=False)):
        low += fi * band
        high = sample - low - damping * band
        band += fi * high
        out[i] = low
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


def normalize(signal, peak=0.9):
    """Scaled to the peak level, with a short fade out so it ends cleanly."""
    signal = signal - numpy.mean(signal)
    top = numpy.max(numpy.abs(signal))
    if top > 0:
        signal = signal * (peak / top)
    tail = min(len(signal), int(0.005 * RATE))
    signal[len(signal) - tail:] *= numpy.linspace(1.0, 0.0, tail)
    return signal


# --- screech ---------------------------------------------------------------

def screech():
    duration = 1.3
    pitch = sweep(950, 140, duration, curve=1.6) * (1 + 0.05 * numpy.sin(2 * numpy.pi * 17 * time(duration)))
    cry = mix(saw(pitch, duration), 0.6 * saw(pitch * 1.49, duration))
    voice = resonant(cry, pitch * 4, q=3.0)
    breath = highpass(noise(duration, seed=31), 2000) * 0.3
    shape = envelope(duration, attack=0.02, decay=0.3, sustain=0.6, hold=0.6, release=0.35)
    return normalize(drive(mix(voice, breath) * shape, 1.8), 0.8)


# --- output ----------------------------------------------------------------

def load_project(target):
    """Build the project and return what it made, its samples, with its
    output path (without extension), named after the project's folder, inside
    the package-level target directory; export.py calls it."""
    result = screech()
    project_dir = os.path.dirname(os.path.abspath(__file__))
    # the package holds assets-scripts/fluidsynth/scripts/<project>/
    target_dir = os.path.abspath(os.path.join(project_dir, *[os.pardir] * 4, target))
    os.makedirs(target_dir, exist_ok=True)

    return result, os.path.join(target_dir, os.path.basename(project_dir))
