import os

import numpy

RATE = 44100

# The laser gun's shot, 0.3 s: a bright saw and square zap diving from a
# high whine to a low buzz through a resonant filter that follows it, with a
# short metallic echo from the ship's walls.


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


def normalize(signal, peak=0.9):
    """Scaled to the peak level, with a short fade out so it ends cleanly."""
    signal = signal - numpy.mean(signal)
    top = numpy.max(numpy.abs(signal))
    if top > 0:
        signal = signal * (peak / top)
    tail = min(len(signal), int(0.005 * RATE))
    signal[len(signal) - tail:] *= numpy.linspace(1.0, 0.0, tail)
    return signal


# --- laser -----------------------------------------------------------------

def laser():
    duration = 0.22
    pitch = sweep(1900, 260, duration, curve=0.6)
    tone = mix(saw(pitch, duration), 0.5 * square(pitch * 1.01, duration, duty=0.3))
    zap = resonant(tone, pitch * 3.0, q=6.0) * envelope(duration, attack=0.002, decay=0.2, release=0.02)
    return normalize(echo(zap, 0.045, feedback=0.3, repeats=3), 0.8)


# --- output ----------------------------------------------------------------

def load_project(target):
    """Build the project and return what it made, its samples, with its
    output path (without extension), named after the project's folder, inside
    the package-level target directory; export.py calls it."""
    result = laser()
    project_dir = os.path.dirname(os.path.abspath(__file__))
    # the package holds assets-scripts/fluidsynth/scripts/<project>/
    target_dir = os.path.abspath(os.path.join(project_dir, *[os.pardir] * 4, target))
    os.makedirs(target_dir, exist_ok=True)

    return result, os.path.join(target_dir, os.path.basename(project_dir))
