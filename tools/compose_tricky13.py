"""Compose the original Tricky 13 90-second rumba flamenco loop."""
from functools import partial

if __package__:
    from .compose_fun30_tricky01_02 import Bar, build, main
else:
    from compose_fun30_tricky01_02 import Bar, build, main


SONG = dict(
    stage="Tricky 13",
    title="레몬밭 룸바",
    english="Lemon Grove Rumba",
    slug="tricky13_lemon_grove_rumba",
    bpm=120,
    bars=45,
    meter=(4, 4),
    key="Em",
    cuts=(0, 10, 20, 30, 34, 43),
    loop=True,
    fade_out=0,
    kit=0,
    tracks=[
        ("01 Falseta Guitar", 24, 106, 54, 10, "nylon_gtr"),
        ("02 Rasgueado Comp", 26, 88, 78, 7, None),
        ("03 Finger Bass", 33, 103, 64, 3, "finger_bass"),
        ("04 Gipsy Trumpet", 56, 80, 30, 12, "trumpets_stac"),
        ("05 Aahs Chorus", 52, 76, 48, 16, None),
        ("06 Aranjuez Harp", 46, 74, 84, 12, None),
        ("07 Timbal Marks", 117, 84, 66, 8, None),
        ("08 Golpe Guitar", 24, 82, 68, 6, "nylon_gtr"),
    ],
)

# The Andalusian descent Am G F E, with a flat-nine bite on the final E.
CHANGES = (
    (45, (57, 60, 64, 69)),
    (43, (55, 59, 62, 67)),
    (41, (53, 57, 60, 65)),
    (40, (52, 56, 59, 64)),
    (45, (57, 60, 64, 69)),
    (43, (55, 59, 62, 67)),
    (41, (53, 57, 60, 65)),
    (40, (52, 56, 59, 65)),
)
BRIDGE = (
    (48, (55, 60, 64, 67)),
    (43, (55, 59, 62, 67)),
    (45, (57, 60, 64, 69)),
    (40, (52, 56, 59, 64)),
    (41, (53, 57, 60, 65)),
    (43, (55, 59, 62, 67)),
    (45, (57, 60, 64, 69)),
    (40, (52, 56, 59, 65)),
)

# Falsetas sing the A natural minor line with the F and G# turns.
FALSETA = (
    ((0, 69, .28), (.5, 72, .24), (1, 76, .44), (1.75, 74, .22), (2, 72, .26),
     (2.5, 71, .22), (2.75, 69, .20), (3, 71, .90)),
    ((0, 74, .26), (.5, 71, .24), (1, 67, .40), (1.75, 69, .22), (2, 71, .26), (3, 74, .88)),
    ((0, 77, .30), (.75, 76, .22), (1, 74, .42), (2, 72, .30), (2.5, 71, .24), (3, 69, .86)),
    ((0, 68, .26), (.5, 71, .24), (1, 76, .50), (2, 74, .26), (2.5, 72, .22),
     (2.75, 71, .20), (3, 68, .88)),
    ((0, 69, .26), (.25, 71, .20), (.5, 72, .20), (.75, 74, .22), (1, 76, .60),
     (2, 77, .26), (2.5, 76, .22), (3, 72, .88)),
    ((0, 79, .30), (1, 76, .24), (1.5, 74, .26), (2, 71, .44), (3, 67, .86)),
    ((0, 65, .24), (.5, 69, .22), (1, 72, .30), (1.75, 74, .24), (2, 77, .50), (3, 76, .86)),
    ((0, 76, .24), (.5, 74, .22), (1, 72, .26), (1.5, 71, .22), (2, 69, .44), (3, 68, .86)),
)

# The bridge hands the song to the trumpet while the guitars roll.
TRUMPET_SOLO = (
    ((0, 72, .50), (.75, 76, .30), (1.5, 79, .60), (2.5, 76, .30), (3, 72, .84)),
    ((0, 74, .40), (1, 71, .26), (1.5, 67, .40), (2.5, 71, .26), (3, 74, .84)),
    ((0, 76, .44), (1, 74, .24), (1.5, 72, .28), (2, 69, .44), (3, 72, .84)),
    ((0, 68, .26), (.5, 71, .26), (1, 76, .55), (2, 80, .30), (2.5, 76, .26), (3, 71, .84)),
    ((0, 77, .40), (1, 74, .26), (1.5, 72, .28), (2, 69, .50), (3, 65, .84)),
    ((0, 67, .26), (.5, 71, .26), (1, 74, .30), (1.75, 76, .24), (2, 79, .50), (3, 74, .84)),
    ((0, 72, .30), (.5, 76, .26), (1, 81, .55), (2, 79, .26), (2.5, 76, .24), (3, 72, .84)),
    ((0, 71, .24), (.5, 72, .24), (1, 74, .24), (1.5, 76, .24), (2, 77, .48), (3, 68, .86)),
)

BASS_PATTERN = (
    (0, 0, .72),
    (1.5, 7, .30),
    (2, 12, .55),
    (3, 7, .30),
)
BRIDGE_BASS = (
    (0, 0, 1.70),
    (2, 7, 1.70),
)


def pocket(bar: Bar, i: int, root: int, chord):
    # Palmas, cajon and the two guitars hold a fiesta circle before the climax.
    bar.note(8, 0, 36, .16, 88)
    bar.note(8, 2, 36, .16, 82)
    for beat in (1, 3):
        bar.note(8, beat, 39, .12, 88)
    for beat in (.5, 1.5, 2.5, 3.5):
        bar.note(8, beat, 70, .08, 44)
    bar.note(8, 3.25, 63, .12, 56)
    bar.note(2, 0, root, 1.55, 100)
    bar.note(2, 2, root + 12, 1.35, 92)
    if i == 3:
        bar.note(2, 3.5, 44, .28, 96)
    bar.chord(1, 0, chord[1:], .26, 82)
    bar.chord(1, 2.5, chord[1:], .20, 74)
    bar.note(7, 1.25, root + 12, .10, 68)
    bar.note(7, 3.75, chord[0] + 12, .10, 70)
    bar.note(5, 1.25, chord[1] + 12, .30, 64)
    bar.note(5, 3.25, chord[2] + 12, .30, 62)
    if i == 3:
        for step in range(5):
            bar.note(8, 3 + step * .2, 39, .10, 70 + step * 8)


def ending(bar: Bar, i: int):
    if i == 0:
        # Full-band A minor stinger, then a harp ladder down to the turnaround.
        bar.note(0, 0, 81, 2.40, 112)
        bar.line(0, ((2.5, 79, .20), (2.75, 77, .20), (3, 76, .20), (3.25, 74, .20),
                     (3.5, 72, .18), (3.75, 71, .18)), 100)
        bar.chord(1, 0, (57, 60, 64, 69), 1.80, 96)
        bar.chord(1, 2.5, (57, 60, 64, 69), .40, 90)
        bar.note(2, 0, 45, 1.80, 108)
        bar.note(2, 2.5, 45, 1.20, 98)
        bar.chord(3, 0, (69, 72, 76), .50, 98)
        bar.chord(4, 0, (69, 72), 2.20, 82)
        for k, pitch in enumerate((69, 71, 72, 74, 76, 77, 79, 81)):
            bar.note(5, 2.5 + k * .16, pitch, .25, 84 - k % 3 * 4)
        bar.note(6, 3, 67, .18, 84)
        bar.note(6, 3.25, 71, .18, 90)
        bar.note(6, 3.5, 76, .22, 96)
        bar.note(7, 1.25, 57, .10, 74)
        bar.note(7, 3.75, 69, .10, 78)
        bar.note(8, 0, 36, .18, 112)
        bar.note(8, 0, 49, .70, 110)
        for step in range(5):
            bar.note(8, 3 + step * .2, 39, .10, 72 + step * 8)
        return
    # E7b9 turnaround: the G# squeeze hands the loop back to A.
    bar.line(0, ((0, 77, .40), (.75, 76, .30), (1.5, 74, .28), (2.25, 72, .26),
                 (3, 71, .18), (3.25, 72, .18), (3.5, 74, .18), (3.75, 68, .18)), 104)
    bar.chord(1, 0, (52, 56, 59, 65), 1.40, 92)
    bar.chord(1, 2, (52, 56, 59, 65), 1.20, 86)
    bar.note(2, 0, 40, .80, 106)
    bar.note(2, 1.5, 40, .80, 100)
    bar.note(2, 3, 44, .26, 96)
    bar.note(2, 3.5, 46, .26, 102)
    bar.chord(3, 0, (56, 59, 64), .30, 92)
    bar.note(3, 3.5, 68, .30, 96)
    bar.note(4, 0, 65, 1.40, 76)
    bar.note(4, 2, 64, 1.20, 72)
    for k in range(8):
        bar.note(5, k * .5, (56, 59, 64, 65)[k % 4] + 12, .30, 70)
    bar.note(6, 3, 64, .16, 80)
    bar.note(6, 3.25, 68, .16, 86)
    bar.note(6, 3.5, 71, .18, 92)
    bar.note(7, 1.25, 52, .10, 72)
    bar.note(7, 3.75, 64, .10, 76)
    bar.note(8, 0, 36, .16, 106)
    bar.note(8, 2, 36, .16, 100)
    for beat in (1, 3):
        bar.note(8, beat, 39, .12, 94)
    for beat in (.5, 1.5, 2.5, 3.5):
        bar.note(8, beat, 70, .08, 46)
    for step in range(5):
        bar.note(8, 3 + step * .2, 39, .10, 72 + step * 8)


def rumba(bar: Bar, section: int, i: int):
    pos = i % 8
    bridge = section == 2
    root, chord = (BRIDGE if bridge else CHANGES)[pos]

    if section == 5:
        ending(bar, i)
        return
    if section == 3:
        pocket(bar, i, root, chord)
        return

    # Cajon thump on 1 and 3, palmas on 2 and 4, congas and maracas between.
    bar.note(8, 0, 36, .16, 104)
    bar.note(8, 2, 36, .16, 96)
    for beat in (1, 3):
        bar.note(8, beat, 39, .12, 96)
    if section != 2:
        for beat in (.75, 2.75):
            bar.note(8, beat, 39, .10, 54)
        bar.note(8, 1.5, 63, .12, 62)
        bar.note(8, 3.25, 63, .12, 58)
    else:
        bar.note(8, 2, 37, .10, 56)
    for beat in (0, .5, 1, 1.5, 2, 2.5, 3, 3.5):
        bar.note(8, beat, 70, .08, 48 if beat % 1 else 54)
    if pos % 2 and section != 2:
        bar.note(8, 1.75, 37, .10, 60)
    if i == 0 and section in (1, 4):
        bar.note(8, 0, 49, .50, 88 if section == 1 else 104)
    if (section in (0, 1, 2) and i == 9) or (section == 4 and i == 8):
        for step in range(5):
            bar.note(8, 3 + step * .2, 39, .10, 70 + step * 8)

    # Rumba bass with the chromatic walk into A on the last cadence bar.
    if bridge:
        for at, jump, length in BRIDGE_BASS:
            bar.note(2, at, root + jump, length, 104)
        if pos == 7:
            bar.note(2, 3.5, 47, .24, 94)
    else:
        for at, jump, length in BASS_PATTERN:
            if pos == 7 and at == 3:
                continue
            bar.note(2, at, root + jump, length, 108 if at == 0 else 98)
        if pos == 7:
            bar.note(2, 3, 44, .26, 96)
            bar.note(2, 3.5, 46, .26, 102)

    # Rasgueado strums; triplet flurries close each cadence, rolls cushion the bridge.
    if bridge:
        for k in range(4):
            bar.note(1, k * .09, chord[k], 2.60, 70)
        bar.chord(1, 2.5, chord[1:], .30, 76)
    else:
        strum = 82 if section == 3 else (92 if section != 0 else 88)
        for at, length, vel in ((0, .30, strum), (1, .18, strum - 14),
                                (1.75, .18, strum - 8), (2.5, .22, strum - 4)):
            bar.chord(1, at, chord[1:], length, vel)
        if pos in (3, 7):
            for k, at in enumerate((3, 3.167, 3.333)):
                bar.chord(1, at, chord[1:], .12, 86 + k * 4)
        else:
            bar.chord(1, 3.25, chord[1:], .18, strum - 12)

    # Golpe chucks tick the offbeats; the final chorus doubles the pushes.
    bar.note(7, 1.25, root + 12, .10, 72 if section != 2 else 66)
    bar.note(7, 3.75, chord[0] + 12, .10, 74)
    if section == 4:
        bar.note(7, 2.75, root + 12, .10, 76)

    # Harp arpeggios sparkle in the second pass and the final chorus.
    if section in (1, 4):
        for k in range(8):
            bar.note(5, k * .5, chord[(k + pos) % 4] + 12, .30, 76 if k % 2 == 0 else 68)

    # Timbal marks turn every cadence corner.
    if section in (1, 2, 4):
        if pos in (3, 7):
            bar.note(6, 3, root + 19, .16, 72)
            bar.note(6, 3.25, root + 21, .16, 78)
            bar.note(6, 3.5, root + 24, .18, 84)
        elif pos % 2 == 1:
            bar.note(6, 3.5, root + 24, .16, 76)
    elif section == 0 and pos % 2 == 1:
        bar.note(6, 3.5, root + 24, .14, 68)

    # Aahs breathe under the second pass, wail in the bridge, answer the finale.
    if section == 1:
        if pos % 2 == 0:
            bar.note(4, 0, chord[2], 3.40, 66)
        else:
            bar.note(4, 2.5, chord[1] + 12, .50, 68)
    elif bridge:
        if pos % 2 == 0:
            bar.note(4, 0, chord[2], 3.40, 70)
        else:
            bar.note(4, 1.5, chord[1], .80, 66)
            bar.note(4, 2.5, chord[2] + 12, .90, 68)
    elif section == 4:
        bar.note(4, 2.75, chord[1] + 12, .22, 72)
        bar.note(4, 3.25, chord[2], .30, 74)

    # Trumpet answers the second pass, sings the bridge, stabs the finale.
    if section == 1:
        if pos % 2 == 1:
            bar.line(3, ((2.5, chord[2] + 12, .24), (3, chord[3], .30)), 80)
    elif bridge:
        bar.line(3, TRUMPET_SOLO[pos], 100)
    elif section == 4:
        if i == 0:
            bar.chord(3, 0, chord[1:], .30, 100)
        bar.chord(3, 1.5, chord[1:3], .16, 86)
        bar.chord(3, 3.5, chord[1:3], .16, 88)

    # The falseta guitar owns the melody everywhere but the bridge.
    if not bridge:
        bar.line(0, FALSETA[pos], 106 if section == 4 else 102)


if __name__ == "__main__":
    main([SONG], partial(build, arrange=rumba), __doc__)
