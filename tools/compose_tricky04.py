"""Write the original Tricky 04 dance-pop score, with its second hook at 0:50."""
from functools import partial

if __package__:
    from .compose_fun30_tricky01_02 import build, main
else:
    from compose_fun30_tricky01_02 import build, main


SONG = dict(stage="Tricky 04", title="미리 접어 둔 지도", english="A Map in My Pocket",
            slug="tricky04_folded_map", bpm=133, bars=54, meter=(4, 4), key="D",
            cuts=(0, 8, 16, 24, 28, 52), kit=24,
            tracks=[
                ("01 Ribbon Lead", 81, 95, 58, 12, None),
                ("02 Glass Keys", 5, 84, 82, 14, None),
                ("03 Dance Piano", 0, 94, 44, 10, "piano"),
                ("04 Rubber Bass", 38, 108, 64, 3, None),
                ("05 Air Voice", 53, 90, 70, 17, None),
                ("06 Mute Gtr", 28, 74, 37, 7, None),
                ("07 Synth Brass", 62, 78, 78, 10, None),
                ("08 Wide Strings", 49, 83, 51, 19, None)])

# Bass and close voicings have separate paths through the progression.
CHANGES = (
    (38, (54, 57, 61, 64)), (37, (52, 57, 59, 64)),
    (35, (54, 57, 59, 62)), (43, (55, 59, 62, 64)),
    (40, (55, 59, 62, 66)), (42, (54, 57, 62, 64)),
    (43, (55, 59, 62, 66)), (45, (55, 57, 61, 64)),
)
BRIDGE = (
    (35, (54, 57, 59, 62)), (42, (54, 57, 61, 64)),
    (43, (55, 59, 62, 66)), (38, (54, 57, 61, 64)),
    (40, (55, 59, 62, 66)), (47, (54, 57, 59, 62)),
    (43, (55, 59, 62, 64)), (45, (55, 57, 61, 64)),
)

# A three-note call gives way to an answer held across the third beat.
HOOK = (
    ((0, 69, .59), (.75, 74, .38), (1.25, 73, .60), (2, 69, 1.72)),
    ((.5, 71, .39), (1, 73, .66), (1.75, 76, 1.34), (3.5, 73, .35)),
    ((0, 74, .61), (.75, 78, .37), (1.25, 76, .58), (2, 74, 1.43)),
    ((.5, 71, .38), (1, 69, .68), (2, 67, 1.44)),
    ((0, 71, .82), (1, 74, .36), (1.5, 78, 1.38), (3, 76, .63)),
    ((0, 74, .64), (.75, 73, .42), (1.5, 69, 1.70)),
    ((0, 67, .53), (.75, 71, .39), (1.25, 74, .61), (2, 78, 1.43)),
    ((.5, 76, .58), (1.25, 73, .53), (2, 71, .43), (2.75, 69, .93)),
)
VOICE = (
    ((0, 66, 1.15), (1.5, 69, .43), (2, 71, 1.52)),
    ((.5, 69, 1.09), (2, 66, 1.59)),
    ((0, 67, .95), (1.25, 71, .55), (2, 74, 1.63)),
    ((.5, 73, .75), (1.5, 69, 1.62)),
    ((0, 67, .68), (.75, 71, .38), (1.5, 74, 1.72)),
    ((0, 73, .75), (1.25, 71, .60), (2, 66, 1.5)),
    ((0, 67, 1.21), (1.5, 69, .44), (2, 71, 1.43)),
    ((0, 73, 1.32), (1.5, 76, .71), (2.5, 73, .91)),
)


def arrange(bar, section, i):
    pos = i % 8
    if section == 5:
        chord = (55, 57, 61, 64) if i == 0 else (54, 57, 62, 66)
        phrase = ((0, 76, .71), (1, 73, .59), (2, 69, 1.33)) if i == 0 else (
            (0, 69, .53), (.75, 73, .39), (1.5, 74, 1.66))
        bar.line(0, phrase, 103)
        bar.chord(2, 0 if i == 0 else 1.5, chord, 1.82, 85)
        bar.note(3, 0, 45 if i == 0 else 38, 1.46, 108)
        bar.note(8, 0, 36, .16, 106)
        bar.note(8, 1.5 if i else 3, 39, .12, 89)
        if i:
            bar.note(3, 1.5, 50, 1.63, 94)
        return

    root, chord = (BRIDGE if section == 2 else CHANGES)[pos]
    if section == 3:
        # Thin the texture for four bars; the last half-bar is just the pickup.
        bar.chord(7, 0, chord[1:], 1.48 if i == 3 else 3.40, 81)
        for at in (0, 1):
            bar.note(8, at, 36 if at == 0 else 37, .15, 96)
        bar.note(3, 0, root, .78, 102)
        bar.line(1, ((.5, chord[1]+12, .33), (1.5, chord[2]+12, .32)), 91)
        if i == 3:
            bar.line(0, ((3, 66, .37), (3.5, 69, .38)), 97)
        return

    for beat in range(4):
        bar.note(8, beat, 36, .14, 110 if beat % 2 == 0 else 99)
        bar.note(8, beat+.5, 42, .10, 77 if beat % 2 else 72)
    for beat in (1, 3):
        bar.note(8, beat, 38, .14, 101)
        if section in (1, 4):
            bar.note(8, beat+.012, 39, .13, 79)
    if pos == 7:
        bar.note(8, 3.75, 45, .12, 74)
    bar.note(3, 0, root, .39, 110)
    for at, jump, length in ((.5, 12, .39), (1.5, 7, .38), (2, 0, .42), (2.5, 12, .40), (3.5, 7, .35)):
        bar.note(3, at, root+jump, length, 98 if jump == 12 else 90)
    for at, length in ((0, .58), (1.5, .33), (2.75, .59)):
        bar.chord(2, at, chord[:3], length, 84)
    if section == 2:
        bar.line(4, VOICE[pos], 106)
        if pos % 2:
            bar.line(1, ((2.75, chord[2]+12, .32), (3.5, chord[1]+12, .37)), 90)
    else:
        bar.line(0, HOOK[pos], 105)
        if pos % 2 == 0:
            bar.note(1, 3.5, chord[2]+12, .37, 88)
    if section in (1, 4):
        bar.chord(7, .03, chord[1:], 3.56, 75)
        for at in (1.25, 3.25):
            bar.note(5, at, chord[0]+12, .14, 78)
    if section == 4:
        # Three passes of the hook: harmony, piano response, then an answering brass duo.
        if i < 8 or i >= 16:
            bar.note(4, 0 if pos % 2 == 0 else 2, chord[1]+12, 1.32, 84)
        if 8 <= i < 16 and pos % 2:
            bar.line(1, ((2.75, chord[0]+12, .28), (3.25, chord[1]+12, .24),
                         (3.5, chord[2]+12, .37)), 94)
        if i % 8 in (3, 7) or (i >= 16 and pos % 2):
            bar.chord(6, 3.28, (chord[0]+12, chord[2]+12), .46, 85)


if __name__ == "__main__":
    main([SONG], partial(build, arrange=arrange), __doc__)
