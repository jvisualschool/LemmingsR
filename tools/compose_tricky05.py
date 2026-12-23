"""Compose the original Tricky 05 electro-funk cue."""
from functools import partial

if __package__:
    from .compose_fun30_tricky01_02 import build, main
else:
    from compose_fun30_tricky01_02 import build, main


SONG = dict(stage="Tricky 05", title="192번, 지금이야", english="192, You're Up",
            slug="tricky05_youre_up", bpm=120, bars=48, meter=(4, 4), key="Em",
            cuts=(0, 8, 16, 24, 28, 46), kit=24,
            tracks=[
                ("01 Brass Hit", 62, 93, 56, 7, None),
                ("02 Short Clav", 7, 84, 38, 6, None),
                ("03 Tine Keys", 5, 78, 74, 12, None),
                ("04 Elastic Bass", 39, 109, 63, 1, None),
                ("05 Square", 80, 88, 62, 12, None),
                ("06 Mute Gtr", 28, 79, 85, 6, None),
                ("07 Vox Stab", 54, 78, 49, 10, None),
                ("08 Soft Synth", 89, 70, 69, 17, None)])

# The first two bars stay on E so the rhythmic shape is audible before the chord change.
GROOVE = (
    (40, (55, 59, 62, 66)), (40, (55, 59, 62, 66)),
    (45, (55, 59, 61, 64)), (40, (55, 59, 62, 66)),
    (43, (54, 57, 59, 62)), (45, (55, 59, 61, 64)),
    (42, (57, 60, 64, 66)), (35, (57, 59, 63, 66)),
)
SOLO = (
    (48, (55, 59, 62, 64)), (43, (54, 57, 59, 62)),
    (45, (55, 60, 64, 67)), (40, (55, 59, 62, 66)),
    (48, (55, 59, 62, 64)), (45, (55, 59, 61, 64)),
    (42, (57, 60, 64, 66)), (35, (57, 59, 63, 66)),
)
# (beat, semitone above bass root, sounding length); silence is part of each figure.
BASS = (
    ((0, 0, .55), (.75, 12, .22), (1.5, 7, .32), (2.25, 0, .48), (3.25, 10, .22), (3.5, 12, .31)),
    ((0, 0, .68), (1, 7, .23), (1.75, 12, .29), (2.5, 0, .43), (3.5, 7, .26)),
    ((0, 0, .55), (.75, 12, .19), (1.5, 7, .38), (2.25, 0, .37), (3, 7, .54)),
    ((0, 0, .68), (1.25, 10, .20), (1.75, 12, .29), (2.5, 7, .39), (3.5, 0, .30)),
)
CALLS = (
    ((0, 71, .33), (.75, 74, .20), (1.25, 76, .58)),
    ((1.75, 74, .30), (2.25, 71, .71)),
    ((0, 73, .37), (.75, 76, .20), (1.25, 78, .57)),
    ((1.75, 74, .30), (2.25, 71, .70)),
    ((0, 71, .38), (.75, 74, .20), (1.25, 78, .66)),
    ((1.5, 76, .42), (2.25, 73, .66)),
    ((0, 72, .40), (1, 69, .32), (1.75, 66, .58)),
    ((.75, 71, .30), (1.5, 69, .48), (2.5, 66, .73)),
)
SQUARE_SOLO = (
    ((0, 67, 1.12), (1.5, 71, .34), (2, 74, 1.18)),
    ((.5, 71, .64), (1.5, 69, .37), (2.25, 66, .91)),
    ((0, 69, .63), (.75, 72, .38), (1.5, 76, 1.27)),
    ((.5, 74, .62), (1.5, 71, .52), (2.5, 67, .87)),
    ((0, 76, .87), (1, 74, .34), (1.75, 71, 1.28)),
    ((.5, 73, .61), (1.25, 76, .42), (2, 79, 1.24)),
    ((0, 78, .54), (.75, 76, .38), (1.5, 72, .44), (2.25, 69, .90)),
    ((.5, 71, .64), (1.5, 69, .44), (2.5, 66, .84)),
)


def arrange(bar, section, i):
    pos = i % 8
    chords = SOLO if section == 2 else GROOVE
    root, voices = chords[pos]
    if section == 5:
        if i == 0:
            bar.line(3, ((0, 35, .54), (.75, 47, .22), (1.5, 42, .32), (2.25, 47, .56)), 109)
            bar.line(0, ((0, 71, .32), (.75, 69, .24), (1.5, 66, .56)), 100)
            bar.note(8, 0, 36, .13, 110)
            bar.note(8, 1, 38, .12, 96)
            bar.note(8, 3, 38, .12, 100)
        else:
            bar.line(3, ((0, 40, .52), (.75, 52, .22), (1.5, 40, 1.62)), 110)
            bar.chord(0, 1.5, (67, 71, 76), .92, 94)
            bar.chord(2, 1.5, (55, 59, 64), 1.68, 78)
            bar.note(8, 0, 36, .14, 109)
            bar.note(8, 1.5, 36, .15, 106)
        return
    if section == 3:
        # Let the last bar breathe before the whole band hits the downbeat again.
        bar.note(3, 0, root, .48, 110)
        bar.note(1, .75, voices[1], .22, 91)
        bar.note(8, 1, 37, .13, 96)
        if i < 3:
            bar.note(3, 2.25, root+12, .45, 96)
            bar.note(8, 3, 39, .13, 89)
            bar.note(5, 3.5, voices[1], .13, 74)
        return

    bar.note(8, 0, 36, .15, 113)
    second_kick = 2 if pos % 2 else 2.25
    bar.note(8, second_kick, 36, .14, 103)
    if pos % 4 == 3:
        bar.note(8, 3.5, 36, .12, 86)
    for beat in (1, 3):
        bar.note(8, beat, 38, .14, 103)
        bar.note(8, beat+.012, 39, .12, 83)
    for beat in (.5, 1.5, 2.5, 3.5):
        bar.note(8, beat, 46 if pos % 4 == 2 and beat == 3.5 else 42, .12, 78)
    if pos % 2:
        bar.note(8, 2.75, 42, .08, 57)
    for beat, jump, length in BASS[pos % 4]:
        pitch = root + jump
        if pos == 7 and beat == 3.5:
            pitch = chords[0][0] - 1
        bar.note(3, beat, pitch, length, 111 if beat == 0 else 99)

    if section == 2:
        bar.line(4, SQUARE_SOLO[pos], 99)
        bar.chord(2, .08, voices[1:], 1.36, 79)
        if pos % 2:
            bar.note(0, 3.25, voices[1]+12, .25, 82)
    else:
        bar.line(0, CALLS[pos], 102)
        if pos % 2:
            bar.chord(2, .5, voices[1:], .44, 78)
        bar.note(1, 2.75 if pos % 2 == 0 else .75, voices[0], .21, 88)
        if section in (1, 4):
            bar.note(1, 3.5, voices[2], .19, 82)
            bar.note(5, 1.75, voices[0]+12, .14, 76)
    if section in (1, 2, 4) and pos % 2 == 0:
        bar.chord(7, .04, voices[:3], 2.72, 68)
    if section == 4:
        if pos in (1, 3, 5):
            bar.note(6, 3.25, voices[2]+12, .38, 87)
        if i >= 8 and pos % 2 == 0:
            bar.line(4, ((2.5, voices[1]+12, .42), (3.25, voices[2]+12, .42)), 84)


if __name__ == "__main__":
    main([SONG], partial(build, arrange=arrange), __doc__)
