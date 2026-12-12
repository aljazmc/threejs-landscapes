import os

import numpy

RATE = 44100

# A shot through an alien's head, 0.4 s: a crunch of bursting chitin, a wet
# pop, and the visor's bright two-note chirp confirming the hit.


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


def square(frequency, duration, duty=0.5):
    return numpy.where(phase(frequency, duration) % 1.0 < duty, 1.0, -1.0)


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


def highpass(signal, cutoff):
    return signal - lowpass(signal, cutoff)


def bandpass(signal, low, high):
    return lowpass(highpass(signal, low), high)


def crush(signal, levels=16, hold=4):
    """Bit and sample rate reduction, for a harsh digital edge."""
    held = numpy.repeat(signal[::hold], hold)[:len(signal)]
    return numpy.round(held * levels) / levels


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


# --- headshot --------------------------------------------------------------

def headshot():
    crunch = crush(bandpass(noise(0.08, seed=21), 800, 6000), 12, 3) * envelope(0.08, attack=0.001, decay=0.06,
        release=0.01)
    pop = sine(sweep(420, 90, 0.12), 0.12) * fade(0.12, 30)
    low = square(1320, 0.07) * envelope(0.07, attack=0.002, decay=0.05, release=0.01)
    high = square(1980, 0.12) * envelope(0.12, attack=0.002, decay=0.09, release=0.02)
    chirp = mix(low, delayed(high, 0.07))
    return normalize(mix(crunch, 0.8 * pop, delayed(0.3 * chirp, 0.05)), 0.85)


# --- output ----------------------------------------------------------------

def load_project(target):
    """Build the project and return what it made, its samples, with its
    output path (without extension), named after the project's folder, inside
    the package-level target directory; export.py calls it."""
    result = headshot()
    project_dir = os.path.dirname(os.path.abspath(__file__))
    # the package holds assets-scripts/fluidsynth/scripts/<project>/
    target_dir = os.path.abspath(os.path.join(project_dir, *[os.pardir] * 4, target))
    os.makedirs(target_dir, exist_ok=True)

    return result, os.path.join(target_dir, os.path.basename(project_dir))
