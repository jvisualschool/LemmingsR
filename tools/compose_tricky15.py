"""Compose the original Tricky 15 90-second highway rock loop."""
from functools import partial

if __package__:
    from .compose_fun30_tricky01_02 import Bar, build, main
else:
    from compose_fun30_tricky01_02 import Bar, build, main


SONG = dict(
    stage="Tricky 15",
    title="오존 하이웨이",
    english="Ozone Highway",
    slug="tricky15_ozone_highway",
    bpm=144,
    bars=54,
    meter=(4, 4),
    key="A",
    cuts=(0, 12, 24, 36, 40, 52),
    loop=True,
    fade_out=0,
    kit=16,
    tracks=[
        ("01 Skyline Lead", 30, 94, 52, 6, None),
        ("02 Power Chords", 29, 86, 78, 4, None),
        ("03 Rock Piano", 0, 106, 40, 8, "piano"),
        ("04 Rock Organ", 18, 68, 66, 9, None),
        ("05 Driving Bass", 33, 108, 64, 3, "finger_bass"),
        ("06 Gang Oohs", 53, 78, 50, 12, None),
        ("07 Clean Arpeggio", 27, 96, 86, 8, "strat_gtr"),
        ("08 Arena Aahs", 52, 76, 46, 14, None),
    ],
)

# Open-string stadium sway: A D A E with a flat-seventh bite on the turn.
CHANGES = (
    (45, (57, 61, 64, 69)),
    (38, (57, 62, 66, 69)),
    (45, (57, 61, 64, 69)),
    (40, (52, 56, 59, 64)),
    (38, (57, 62, 66, 69)),
    (45, (57, 61, 64, 69)),
    (40, (52, 56, 59, 65)),
    (40, (52, 56, 59, 65)),
)
BRIDGE = (
    (42, (54, 57, 61, 66)),
    (38, (57, 62, 66, 69)),
    (45, (57, 61, 64, 69)),
    (40, (52, 56, 59, 64)),
    (42, (54, 57, 61, 66)),
    (38, (57, 62, 66, 69)),
    (40, (52, 56, 59, 64)),
    (40, (52, 56, 59, 65)),
)

# The lead rides the wide A major skyline.
LEAD_HOOK = (
    ((0, 69, .26), (.5, 71, .22), (1, 73, .30), (1.75, 76, .50), (2.5, 74, .26), (3, 76, .90)),
    ((0, 78, .30), (1, 74, .26), (1.5, 71, .22), (2, 74, .40), (3, 78, .88)),
    ((0, 76, .30), (.75, 73, .22), (1, 69, .44), (2, 71, .22), (2.5, 73, .26), (3, 69, .88)),
    ((0, 68, .26), (.5, 71, .22), (1, 76, .46), (2, 80, .26), (2.5, 76, .24), (3, 71, .86)),
    ((0, 74, .26), (.5, 78, .24), (1, 81, .60), (2, 78, .24), (2.5, 74, .22), (3, 71, .86)),
    ((0, 81, .44), (1, 76, .24), (1.5, 74, .22), (2, 76, .44), (3, 78, .86)),
    ((0, 80, .28), (.5, 76, .22), (1, 74, .26), (1.5, 71, .22), (2, 69, .44), (3, 68, .86)),
    ((0, 71, .24), (.5, 73, .24), (1, 74, .26), (1.5, 76, .26), (2, 78, .34),
     (2.75, 74, .20), (3, 68, .90)),
)

# The bridge opens into a clean-strat guitar solo over the F#m D A E climb.
GUITAR_SOLO = (
    ((0, 66, .30), (.5, 69, .26), (1, 73, .44), (2, 71, .24), (2.5, 69, .22), (3, 66, .86)),
    ((0, 69, .26), (.5, 74, .26), (1, 78, .44), (2, 74, .24), (2.5, 71, .22), (3, 69, .86)),
    ((0, 73, .30), (1, 76, .50), (2, 81, .34), (2.5, 78, .24), (3, 76, .86)),
    ((0, 80, .30), (1, 76, .26), (1.5, 74, .24), (2, 71, .44), (3, 68, .86)),
    ((0, 78, .26), (.5, 76, .22), (1, 73, .26), (1.5, 71, .22), (2, 69, .50), (3, 66, .86)),
    ((0, 74, .24), (.5, 78, .24), (1, 81, .30), (2, 78, .26), (2.5, 74, .22), (3, 71, .86)),
    ((0, 76, .26), (.5, 78, .22), (1, 80, .26), (1.5, 81, .30), (2, 78, .24),
     (2.5, 76, .22), (3, 74, .84)),
    ((0, 74, .22), (.5, 76, .22), (1, 78, .22), (1.5, 80, .22), (2, 81, .40), (3, 80, .88)),
)

# Driving eighth notes with fifth and octave pickups.
BASS_STEPS = (
    (0, 0), (.5, 0), (1, 0), (1.5, 7), (2, 0), (2.5, 0), (3, 12), (3.5, 0),
)


def pocket(bar: Bar, i: int, root: int, chord):
    # Hooves, chugs and a piano pulse coast under the open sky.
    bar.note(8, 0, 36, .18, 96)
    bar.note(8, 2, 36, .18, 88)
    for beat in (1, 3):
        bar.note(8, beat, 37, .10, 60)
    for beat in (0, 1, 2, 3):
        bar.note(8, beat, 42, .08, 50)
    for at, jump in BASS_STEPS:
        bar.note(4, at, root + jump, .30, 96 if at % 1 == 0 else 86)
    if i == 3:
        bar.note(4, 3.5, 44, .28, 100)
    bar.chord(1, 0, (root + 12, root + 19), .22, 78)
    bar.chord(1, 2, (root + 12, root + 19), .22, 74)
    for beat in (0, 1, 2, 3):
        bar.note(2, beat, root + 24, .14, 66)
    bar.note(5, 1.25, chord[1] + 12, .30, 60)
    bar.note(5, 3.25, chord[2] + 12, .30, 58)
    bar.note(6, 1.5, chord[0], .12, 78)
    if i == 3:
        for step in range(4):
            bar.note(8, 3 + step * .25, 38, .12, 76 + step * 8)


def ending(bar: Bar, i: int):
    if i == 0:
        # Full-band A wall, then the arpeggio ladder down to the turnaround.
        bar.note(0, 0, 81, 2.40, 110)
        bar.line(0, ((2.5, 78, .18), (2.75, 76, .18), (3, 74, .18), (3.25, 71, .18),
                     (3.5, 69, .18), (3.75, 68, .18)), 102)
        bar.chord(1, 0, (57, 64, 69), 1.80, 96)
        bar.chord(2, 0, (57, 61, 64, 69), 1.80, 94)
        bar.chord(3, 0, (57, 61, 64), 2.20, 72)
        bar.note(4, 0, 45, 1.80, 108)
        bar.note(5, 0, 57, 1.50, 90)
        bar.line(6, ((2.5, 69, .16), (2.75, 71, .16), (3, 73, .16), (3.25, 74, .16),
                     (3.5, 76, .16), (3.75, 78, .16)), 80)
        bar.chord(7, 0, (61, 64, 69), 2.20, 84)
        bar.note(8, 0, 49, .70, 110)
        bar.note(8, 0, 36, .20, 112)
        bar.note(8, 1, 38, .16, 100)
        bar.note(8, 3, 38, .16, 96)
        for step in range(4):
            bar.note(8, 3 + step * .25, 38, .12, 82 + step * 8)
        return
    # E7 turnaround: the G# squeeze hands the loop back to A.
    bar.line(0, ((0, 76, .34), (.75, 74, .28), (1.5, 73, .26), (2.25, 71, .24),
                 (3, 71, .16), (3.25, 73, .16), (3.5, 74, .16), (3.75, 68, .16)), 104)
    for k in range(8):
        if k != 7:
            bar.chord(1, k * .5, (52, 59), .22, 94 if k % 2 == 0 else 80)
    bar.chord(2, 0, (52, 56, 59, 65), 1.40, 88)
    bar.chord(2, 2, (52, 56, 59, 65), 1.00, 80)
    bar.chord(3, 0, (52, 56, 59), 1.80, 70)
    bar.chord(3, 3.5, (56, 59), .14, 72)
    for at, jump in BASS_STEPS:
        bar.note(4, at, 40 + jump, .30, 108 if at % 1 == 0 else 96)
    bar.note(4, 3.5, 44, .28, 104)
    bar.note(5, 1.5, 52, .12, 86)
    bar.note(5, 3.5, 52, .12, 90)
    for k in range(8):
        bar.note(6, k * .5, (56, 59, 64, 65)[k % 4] + 12, .30, 72)
    bar.note(7, 0, 56, 1.40, 76)
    bar.note(8, 0, 36, .18, 108)
    bar.note(8, 1, 38, .16, 100)
    bar.note(8, 2, 36, .18, 104)
    bar.note(8, 3, 38, .16, 98)
    for step in range(4):
        bar.note(8, 3 + step * .25, 38, .12, 84 + step * 9)


def highway(bar: Bar, section: int, i: int):
    pos = i % 8
    bridge = section == 2
    root, chord = (BRIDGE if bridge else CHANGES)[pos]

    if section == 5:
        ending(bar, i)
        return
    if section == 3:
        pocket(bar, i, root, chord)
        return

    # Backbeat drive with a crash at every pass and fills on the way out.
    bar.note(8, 0, 36, .18, 108)
    bar.note(8, 2, 36, .18, 104)
    for beat in (1, 3):
        bar.note(8, beat, 38, .16, 98)
    for k in range(8):
        bar.note(8, k * .5, 42, .08, 64 if k % 2 == 0 else 56)
    if section in (1, 4) and pos % 2 == 1:
        bar.note(8, 3.5, 46, .12, 70)
    if section == 4:
        for beat in (.5, 1.5, 2.5, 3.5):
            bar.note(8, beat, 54, .10, 62)
    if i == 0 and section in (0, 1, 4):
        bar.note(8, 0, 49, .60, 84 if section == 0 else 104)
    if (section in (0, 1, 2) and i == 11) or (section == 4 and i == 11):
        for step in range(4):
            bar.note(8, 3 + step * .25, 38, .12, 80 + step * 8)

    # Power chugs on the root fifth, one breath before every turnaround.
    dyad = (root + 12, root + 19)
    for k in range(8):
        if pos == 7 and k == 7:
            continue
        bar.chord(1, k * .5, dyad, .22, 92 if k % 2 == 0 else 78)
    if pos == 0 and section in (1, 4):
        bar.chord(1, 0, (dyad[0], dyad[1], dyad[0] + 12), .16, 100)

    # Driving bass eighths; the last eighth slides up a leading tone.
    for at, jump in BASS_STEPS:
        pitch = root + jump
        if not bridge and pos == 7 and at == 3.5:
            pitch = root - 1
        bar.note(4, at, pitch, .30, 110 if at % 1 == 0 else 96)

    # Piano pounds the backbeat and rolls through the bridge.
    if bridge:
        bar.chord(2, 0, chord[1:], 3.55, 78)
        bar.chord(2, 2.5, chord[1:3], .20, 70)
    else:
        for beat in (0, 1, 2, 3):
            bar.chord(2, beat, chord[1:3], .20, 88)
        for offbeat in (.5, 1.5, 2.5, 3.5):
            bar.chord(2, offbeat, chord[2:4], .14, 74)
        if section == 4 and pos % 2 == 0:
            bar.note(2, 0, root + 24, .18, 96)

    # Rock organ pads the harmony and jabs the pushes.
    if bridge:
        bar.chord(3, 0, chord[1:], 3.60, 66)
        bar.chord(3, 1.5, chord[1:3], .16, 66)
        bar.chord(3, 3.5, chord[1:3], .16, 68)
    else:
        bar.chord(3, 0, chord[1:], 3.60, 62)
        if section in (1, 4):
            bar.chord(3, 3.25, chord[1:3], .14, 58 if section == 1 else 62)

    # Clean arpeggio shimmer: eighths on the way in, sixteenths at full tilt.
    if section in (1, 4):
        for k in range(16):
            bar.note(6, k * .25, chord[(k + pos) % 4] + 12, .16,
                     72 + (10 if k % 4 == 0 else k % 2 * 4))
    else:
        for k in range(8):
            bar.note(6, k * .5, chord[(k + pos) % 4] + 12, .30,
                     76 if k % 2 == 0 else 68)

    # Gang oohs shout the offbeats once the hook is full.
    if section == 1:
        bar.note(5, 1.5, chord[0], .12, 88)
        bar.note(5, 3.5, chord[0], .12, 86)
    elif section == 4:
        bar.note(5, 1.5, chord[0], .12, 90)
        bar.note(5, 3.5, chord[0], .12, 88)
        bar.note(5, 3.75, chord[0], .10, 92)
    elif section == 0 and pos % 2 == 1:
        bar.note(5, 3.5, chord[0], .12, 82)

    # Arena aahs lift the final chorus only.
    if section == 4:
        if pos % 2 == 0:
            bar.chord(7, 0, chord[1:3], 3.40, 74)
        else:
            bar.note(7, 2, chord[1], 1.20, 70)

    # The lead sings the hook, then takes the bridge solo.
    if bridge:
        bar.line(0, GUITAR_SOLO[pos], 106)
    else:
        bar.line(0, LEAD_HOOK[pos], 106 if section == 4 else 100)


if __name__ == "__main__":
    main([SONG], partial(build, arrange=highway), __doc__)
