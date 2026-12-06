from sound import (
    bandpass,
    delayed,
    drive,
    echo,
    envelope,
    fade,
    mix,
    noise,
    normalize,
    resonant,
    saw,
    sine,
    square,
    sweep,
)

# The rail gun's shot, 0.65 s: the crack of the slug leaving the rails with
# its beam and a heavy electric zap diving low through a resonant filter,
# ringing off the ship's walls, then the capacitors' whine climbing as they
# charge again for the next shot.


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
