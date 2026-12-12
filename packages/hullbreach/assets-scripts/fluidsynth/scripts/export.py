"""Writes the sound of a project into src/res: python3 export.py <project>
[ogg] [wav].

A project makes either samples (a numpy array of floats from -1 to 1 at RATE)
or a Song, which FluidSynth plays and which becomes
src/res/<theme>-<name>.ogg (project.sh adds the music's .mp3 for Safari,
which decodes no Ogg Vorbis). Samples are written in the formats named after
the project (by project.sh: wav), WAV when none are named.
"""

import ctypes
import ctypes.util
import os
import runpy
import sys
import wave

import numpy

RATE = 44100


def project_script():
    """The script of the project passed as the first argument, which builds
    it: scripts/<theme>-<name>/<name>.py."""
    if len(sys.argv) < 2:
        sys.exit("usage: python3 assets-scripts/fluidsynth/scripts/export.py <project> [ogg] [wav]")
    project = sys.argv[1]
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), project,
                          project.rsplit("-", 1)[-1] + ".py")
    if not os.path.isfile(script):
        sys.exit(f"project not found: {os.path.dirname(script)}")
    return script


def write_wav(signal, filepath):
    """16-bit mono PCM WAV."""
    data = (numpy.clip(signal, -1.0, 1.0) * 32767).astype("<i2")
    with wave.open(filepath, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(data.tobytes())


def write_ogg(audio, filepath, quality=0.6):
    """Float samples (mono) or frames (stereo) as OGG Vorbis, with libsndfile
    through ctypes."""
    name = ctypes.util.find_library("sndfile")
    if name is None:
        raise SystemExit("libsndfile is required to write OGG files")
    lib = ctypes.CDLL(name)

    class Info(ctypes.Structure):
        _fields_ = [("frames", ctypes.c_int64), ("samplerate", ctypes.c_int), ("channels", ctypes.c_int),
                    ("format", ctypes.c_int), ("sections", ctypes.c_int), ("seekable", ctypes.c_int)]

    lib.sf_open.restype = ctypes.c_void_p
    lib.sf_open.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.POINTER(Info)]
    lib.sf_command.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_int]
    lib.sf_writef_float.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int64]
    lib.sf_writef_float.restype = ctypes.c_int64
    lib.sf_close.argtypes = [ctypes.c_void_p]
    sf_write, ogg_vorbis, vbr_quality = 0x20, 0x200000 | 0x0060, 0x1300

    info = Info(0, RATE, 1 if audio.ndim == 1 else audio.shape[1], ogg_vorbis, 0, 0)
    handle = lib.sf_open(filepath.encode(), sf_write, ctypes.byref(info))
    if not handle:
        raise SystemExit(f"cannot write {filepath}")
    level = ctypes.c_double(quality)
    lib.sf_command(handle, vbr_quality, ctypes.byref(level), ctypes.sizeof(level))
    # in blocks: libsndfile's Vorbis encoder crashes on very long single writes
    for start in range(0, len(audio), 4096):
        block = numpy.ascontiguousarray(audio[start:start + 4096], dtype=numpy.float32)
        lib.sf_writef_float(handle, block.ctypes.data, len(block))
    lib.sf_close(handle)


result, output = runpy.run_path(project_script())["load_project"]("src/res")
formats = sys.argv[2:] or ["wav"]

# a Song: every project has its own copy of the class
if hasattr(result, "render"):
    write_ogg(result.render(), output + ".ogg")
else:
    if "ogg" in formats:
        write_ogg(result, output + ".ogg")
    if "wav" in formats:
        write_wav(result, output + ".wav")
