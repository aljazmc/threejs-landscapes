import os

import numpy

RATE = 44100

# The rail gun's shot, 0.65 s: the crack of the slug leaving the rails with
# its beam and a heavy electric zap diving low through a resonant filter,
# ringing off the ship's walls, then the capacitors' whine climbing as they
# charge again for the next shot.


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


# --- rail ------------------------------------------------------------------

def rail():
    crack = bandpass(noise(0.04, seed=31), 1500, 9000) * fade(0.04, 90)
    duration = 0.3
    pitch = sweep(1400, 70, duration, curve=0.5)
    tone = mix(saw(pitch, duration), 0.6 * square(pitch * 0.5, duration, duty=0.4))
    zap = resonant(tone, pitch * 2.5, q=8.0) * envelope(duration, attack=0.001, decay=0.27, release=0.03)
    thump = sine(sweep(120, 40, 0.25, curve=0.6), 0.25) * fade(0.25, 14)
    shot = echo(mix(0.6 * crack, drive(zap, 2.0), 0.8 * thump), 0.06, feedback=0.3, repeats=3)
    charge = 0.35
    whine = sine(sweep(300, 2400, charge, curve=1.6), charge) * envelope(charge, attack=0.25, decay=0.08,
        release=0.02)
    return normalize(mix(shot, delayed(0.18 * whine, 0.3)), 0.85)


# --- output ----------------------------------------------------------------

def load_project(target):
    """Build the project and return what it made, its samples, with its
    output path (without extension), named after the project's folder, inside
    the package-level target directory; export.py calls it."""
    result = rail()
    project_dir = os.path.dirname(os.path.abspath(__file__))
    # the package holds assets-scripts/fluidsynth/scripts/<project>/
    target_dir = os.path.abspath(os.path.join(project_dir, *[os.pardir] * 4, target))
    os.makedirs(target_dir, exist_ok=True)

    return result, os.path.join(target_dir, os.path.basename(project_dir))
