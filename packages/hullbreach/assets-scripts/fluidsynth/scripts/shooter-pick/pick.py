from sound import (
    bandpass,
    delayed,
    envelope,
    fade,
    mix,
    noise,
    normalize,
    ring,
    sine,
    sweep,
)

# A commando chosen, 0.2 s: the gun racked, a firm low clack of its slide
# and the bright ring of the metal, with the console's rising confirming
# blip.


def pick():
    clack = sine(sweep(220, 70, 0.1, curve=0.6), 0.1) * fade(0.1, 35)
    slide = bandpass(noise(0.04, seed=41), 600, 5000) * envelope(0.04, attack=0.001, decay=0.03, release=0.009)
    metal = ring([(1480, 1.0, 45), (2210, 0.6, 55), (3330, 0.35, 70)], 0.16)
    blip = sine(sweep(990, 1980, 0.06), 0.06) * envelope(0.06, attack=0.002, decay=0.05, release=0.008)
    return normalize(mix(clack, 0.5 * slide, delayed(0.4 * metal, 0.02), delayed(0.3 * blip, 0.12)), 0.85)
