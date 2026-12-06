"""Measures of sound effects for the tests of tests/sounds: loudness over
time, where a sound peaks, its brightness and its pitch. Not a test itself:
the tests are in tests/."""
import sys

import projects

numpy = projects.numpy
RATE = 44100


def effect(project):
    """The samples of a sound effect project."""
    return projects.build(project)


def seconds(samples):
    return len(samples) / RATE


def loudness(samples, start, end):
    """The RMS level of the samples from start to end (s)."""
    part = samples[int(start * RATE):int(end * RATE)]
    return float(numpy.sqrt(numpy.mean(part ** 2))) if len(part) else 0.0


def envelope(samples, step=0.02):
    """The RMS level in windows of step seconds, from the start."""
    return [loudness(samples, t, t + step) for t in numpy.arange(0, seconds(samples), step)]


def peak_time(samples):
    """When the loudest sample sounds (s)."""
    return int(numpy.argmax(numpy.abs(samples))) / RATE


def brightness(samples):
    """The spectral centroid (Hz): where the sound's energy sits in pitch."""
    spectrum = numpy.abs(numpy.fft.rfft(samples))
    frequencies = numpy.fft.rfftfreq(len(samples), 1 / RATE)
    return float((spectrum * frequencies).sum() / spectrum.sum())


def low_share(samples, start, end, below):
    """The share of the energy from start to end (s) below a frequency."""
    part = samples[int(start * RATE):int(end * RATE)]
    spectrum = numpy.abs(numpy.fft.rfft(part)) ** 2
    frequencies = numpy.fft.rfftfreq(len(part), 1 / RATE)
    return float(spectrum[frequencies < below].sum() / spectrum.sum())


def pitch(samples, start, end):
    """The strongest frequency from start to end (s), finely resolved."""
    part = samples[int(start * RATE):int(end * RATE)]
    part = part * numpy.hanning(len(part))
    spectrum = numpy.abs(numpy.fft.rfft(part, 8 * len(part)))
    return float(numpy.fft.rfftfreq(8 * len(part), 1 / RATE)[numpy.argmax(spectrum)])


def level_at(samples, start, end, frequency):
    """How strong a frequency is from start to end (s), next to the
    strongest one: 1 for the strongest."""
    part = samples[int(start * RATE):int(end * RATE)]
    spectrum = numpy.abs(numpy.fft.rfft(part))
    frequencies = numpy.fft.rfftfreq(len(part), 1 / RATE)
    near = numpy.abs(frequencies - frequency) < 4
    return float(spectrum[near].max() / spectrum.max())


def crossings(samples, start, end):
    """How often the samples cross zero from start to end (s): rising with
    the pitch of a tone."""
    part = samples[int(start * RATE):int(end * RATE)]
    return int((numpy.diff(numpy.sign(part)) != 0).sum())


if __name__ == "__main__":
    sys.exit("a helper for the tests, not a test")
