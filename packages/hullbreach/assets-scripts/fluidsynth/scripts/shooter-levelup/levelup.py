from sound import delayed, echo, envelope, mix, normalize, square, triangle

# A level cleared, 1.4 s: the ship's consoles chiming a climbing major
# arpeggio, C, E, G and the C above, each note a bright square over a soft
# triangle, landing on the whole chord, which rings out through a short echo.

NOTES = [523.25, 659.25, 783.99, 1046.5]
STEP = 0.1


def tone(frequency, duration, decay):
    # a quarter duty square wave sits 0.5 below zero: centred, it adds no offset
    voice = mix(0.5 * (square(frequency, duration, duty=0.25) + 0.5), triangle(frequency, duration))
    return voice * envelope(duration, attack=0.004, decay=decay, sustain=0.25, release=duration - decay - 0.004)


def levelup():
    climb = mix(*(delayed(tone(f, 0.16, 0.08), STEP * i) for i, f in enumerate(NOTES)))
    chord = mix(*(tone(f, 0.75, 0.2) for f in NOTES)) * 0.6
    return normalize(echo(mix(climb, delayed(chord, STEP * len(NOTES))), 0.09, feedback=0.25, repeats=3), 0.8)
