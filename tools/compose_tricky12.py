"""Compose the original Tricky 12 90-second klezmer loop."""
from functools import partial

if __package__:
    from .compose_fun30_tricky01_02 import Bar, build, main
else:
    from compose_fun30_tricky01_02 import Bar, build, main


SONG = dict(
    stage="Tricky 12",
    title="씁쓸한 클레즈머 잔치",
    english="Bittersweet Klezmer Feast",
    slug="tricky12_bitter_klezmer",
    bpm=128,
    bars=48,
    meter=(4, 4),
    key="Dm",
    cuts=(0, 10, 20, 30, 34, 46),
    loop=True,
    fade_out=0,
    kit=8,
    tracks=[
        ("01 Klez Clarinet", 71, 106, 54, 12, "clarinet_leg"),
        ("02 Cimbalom", 15, 90, 71, 9, None),
        ("03 Violin", 110, 90, 38, 13, None),
        ("04 Wedding Tuba", 58, 102, 64, 3, "tuba_leg"),
        ("05 Pizzicato", 45, 84, 76, 10, None),
        ("06 Trumpet Stabs", 56, 80, 30, 12, "trumpets_stac"),
        ("07 Piccolo", 72, 72, 85, 14, None),
        ("08 Bandoneon", 23, 82, 48, 11, None),
    ],
)

# D freygish (Ahava Rabbah) harmony: minor home, C# turns and an A7b9 spice.
CHANGES = (
    (38, (57, 62, 65, 69)),
    (38, (57, 62, 65, 69)),
    (43, (55, 58, 62, 67)),
    (43, (55, 58, 62, 67)),
    (45, (57, 61, 64, 69)),
    (45, (57, 61, 64, 69)),
    (38, (57, 62, 65, 69)),
    (45, (57, 61, 64, 70)),
)
BRIDGE = (
    (46, (58, 62, 65, 70)),
    (45, (57, 61, 64, 69)),
    (43, (55, 58, 62, 67)),
    (45, (57, 61, 64, 69)),
    (48, (60, 64, 67, 70)),
    (41, (57, 60, 65, 69)),
    (38, (57, 62, 65, 69)),
    (45, (57, 61, 64, 73)),
)

# The clarinet cries and laughs through D freygish: D Eb F# G A Bb C.
CLARINET_HOOK = (
    ((0, 74, .30), (.5, 74, .18), (.75, 72, .22), (1, 74, .52), (1.75, 72, .20),
     (2, 70, .30), (2.5, 69, .24), (2.75, 66, .20), (3, 67, .90)),
    ((0, 63, .34), (.5, 62, .90), (1.75, 65, .22), (2, 66, .46),
     (2.75, 67, .24), (3, 62, .94)),
    ((0, 67, .26), (.5, 70, .26), (1, 72, .30), (1.5, 74, .34), (2.25, 72, .22),
     (2.5, 70, .22), (2.75, 69, .20), (3, 70, .94)),
    ((0, 78, .28), (.5, 75, .28), (1, 74, .40), (1.75, 70, .26), (2, 69, .26),
     (2.5, 67, .22), (2.75, 66, .24), (3, 67, .90)),
    ((0, 69, .24), (.5, 73, .24), (1, 76, .30), (1.5, 73, .26), (2, 69, .22),
     (2.5, 68, .24), (3, 69, .90)),
    ((0, 76, .26), (.5, 73, .26), (1, 69, .36), (1.75, 73, .22), (2, 76, .24),
     (2.75, 74, .20), (3, 73, .92)),
    ((0, 74, .30), (.5, 72, .20), (1, 74, .52), (1.75, 70, .22), (2, 69, .26),
     (2.5, 66, .22), (2.75, 63, .20), (3, 62, .94)),
    ((0, 61, .22), (.5, 64, .22), (1, 66, .22), (1.5, 68, .22), (2, 69, .46),
     (2.75, 70, .22), (3, 61, .94)),
)

# The bridge hands the singing to the violin while the clarinet rests.
VIOLIN_SOLO = (
    ((0, 70, .90), (1.25, 72, .45), (2, 74, .60), (3, 72, .85)),
    ((0, 73, .44), (.5, 69, .40), (1.25, 68, .24), (1.5, 69, .50),
     (2.5, 73, .30), (3, 76, .85)),
    ((0, 74, .44), (.5, 72, .30), (1, 70, .44), (2, 67, .34), (2.5, 65, .24),
     (2.75, 63, .20), (3, 62, .86)),
    ((0, 62, .24), (.5, 66, .24), (1, 69, .24), (1.5, 73, .34), (2.25, 72, .22),
     (2.5, 71, .20), (2.75, 68, .20), (3, 69, .88)),
    ((0, 72, .40), (.75, 71, .20), (1, 72, .44), (2, 70, .30),
     (2.5, 67, .30), (3, 64, .86)),
    ((0, 69, .40), (.5, 72, .24), (1, 74, .44), (2, 77, .30), (2.5, 74, .24),
     (2.75, 72, .20), (3, 69, .84)),
    ((0, 70, .30), (.5, 69, .24), (1, 66, .34), (1.75, 63, .22), (2, 62, .44),
     (3, 57, .90)),
    ((0, 69, .24), (.5, 73, .24), (1, 76, .30), (1.75, 81, .44), (2.5, 78, .24),
     (3, 75, .30), (3.5, 74, .40)),
)

OOMPAH = (
    (0, 0, .74),
    (1, 7, .40),
    (2, 0, .74),
    (3, 7, .40),
)
BRIDGE_BASS = (
    (0, 0, 1.70),
    (2, 7, 1.70),
)


def pocket(bar: Bar, i: int, root: int, chord):
    # Drums, tuba and a pizzicato pulse hold the floor before the final chorus.
    bar.note(8, 0, 36, .16, 100)
    bar.note(8, 2, 36, .16, 92)
    for beat in (1, 3):
        bar.note(8, beat, 37, .12, 64)
    for beat in (.5, 1.5, 2.5, 3.5):
        bar.note(8, beat, 54, .12, 68)
    bar.note(3, 0, root, 1.30, 104)
    bar.note(3, 1.5, root + 7, .60, 92)
    bar.note(3, 2, root, 1.30, 102)
    if i == 1:
        bar.note(3, 3.5, root + 11, .40, 88)
    else:
        bar.note(3, 3.5, root + 12, .40, 84)
    for at in (.5, 1.5, 2.5, 3.5):
        bar.note(4, at, chord[0] + 12, .16, 74)
    bar.note(1, 1.25, chord[2] + 12, .12, 72)
    bar.note(1, 3.25, chord[1] + 12, .12, 70)
    if i == 3:
        step = 0
        at = 3
        while at < 4:
            bar.note(8, at, 38, .12, 76 + step * 6)
            at += .25
            step += 1


def ending(bar: Bar, i: int):
    if i == 0:
        # Full-band D minor stinger, then a freygish ladder up to the turnaround.
        bar.note(0, 0, 74, 2.40, 112)
        bar.note(3, 0, 38, 1.80, 108)
        bar.note(3, 2.5, 43, 1.20, 96)
        bar.chord(4, 0, (57, 62, 65), .60, 98)
        bar.chord(5, 0, (57, 62, 69), .55, 96)
        bar.chord(7, 0, (50, 57, 62), 2.20, 88)
        bar.chord(2, 0, (62, 65), .80, 84)
        bar.note(8, 0, 36, .18, 108)
        bar.note(8, 0, 49, .60, 110)
        bar.line(0, ((2.5, 67, .20), (2.75, 69, .20), (3, 70, .20),
                     (3.25, 72, .20), (3.5, 74, .18), (3.75, 75, .18)), 104)
        bar.line(6, ((2.5, 79, .20), (2.75, 81, .20), (3, 82, .20),
                     (3.25, 84, .20), (3.5, 86, .18), (3.75, 87, .18)), 72)
        for step in range(4):
            bar.note(8, 3 + step * .25, 38, .12, 84 + step * 6)
        return
    # A7 turnaround: a rising pickup hands the C# back to the opening D.
    bar.line(0, ((0, 76, .34), (.75, 73, .30), (1.5, 70, .28), (2.25, 68, .26),
                 (3, 66, .18), (3.25, 67, .18), (3.5, 69, .18), (3.75, 73, .18)), 106)
    bar.line(2, ((0, 64, .34), (.75, 61, .30), (1.5, 58, .28), (2.25, 56, .26),
                 (3, 54, .18), (3.25, 55, .18), (3.5, 57, .18), (3.75, 61, .18)), 84)
    bar.note(3, 0, 45, .80, 104)
    bar.note(3, 1.5, 45, .80, 100)
    bar.note(3, 3, 41, .30, 92)
    bar.note(3, 3.5, 37, .40, 104)
    bar.chord(4, .5, (57, 61, 64), .20, 90)
    bar.chord(4, 2.5, (57, 61, 64), .20, 88)
    bar.chord(5, 0, (61, 64, 69), .30, 94)
    bar.chord(7, 0, (57, 61, 64), 1.80, 82)
    bar.chord(7, 2, (57, 61, 64), 1.40, 78)
    for step in range(8):
        bar.note(1, 2 + step * .25, (69, 73, 76, 73)[step % 4], .14, 84 - step % 3 * 4)
    for step in range(8):
        bar.note(6, 3 + step * .125, 85 + step, .08, 66 + step * 2)
    bar.note(8, 0, 36, .16, 106)
    bar.note(8, 1, 38, .14, 92)
    bar.note(8, 2, 36, .16, 100)
    step = 0
    at = 3
    while at < 4:
        bar.note(8, at, 38, .12, 84 + step * 5)
        at += .25
        step += 1


def klezmer(bar: Bar, section: int, i: int):
    pos = i % 8
    bridge = section == 2
    root, chord = (BRIDGE if bridge else CHANGES)[pos]

    if section == 5:
        ending(bar, i)
        return
    if section == 3:
        pocket(bar, i, root, chord)
        return

    # Two-beat wedding pulse with tambourine offbeats; the bridge rides instead.
    bar.note(8, 0, 36, .16, 106)
    bar.note(8, 2, 36, .16, 98)
    for beat in (1, 3):
        bar.note(8, beat, 38, .14, 92 if section else 88)
    for beat in (.5, 1.5, 2.5, 3.5):
        bar.note(8, beat, 54, .12, 78 if section == 4 else 72)
    if bridge:
        for beat in (0, 1, 2, 3):
            bar.note(8, beat, 51, .10, 62)
    elif section == 4:
        for beat in (0, 1, 2, 3):
            bar.note(8, beat, 42, .08, 58)
    if i == 0 and section in (1, 4):
        bar.note(8, 0, 49, .50, 88 if section == 1 else 104)
    if (section in (0, 1, 2) and i == 9) or (section == 4 and i == 11):
        step = 0
        at = 2.5 if section in (1, 4) else 3
        while at < 4:
            bar.note(8, at, 38 if step % 3 != 2 else 45, .12, 80 + step * 4)
            at += .25
            step += 1

    # Oom-pah tuba; the A7b9 bar trades its last pah for a C# walk home.
    if bridge:
        for at, jump, length in BRIDGE_BASS:
            bar.note(3, at, root + jump, length, 106)
        if pos == 7:
            bar.note(3, 3.5, 37, .30, 98)
    else:
        for at, jump, length in OOMPAH:
            if pos == 7 and at == 3:
                continue
            pitch = root + (4 if pos == 7 and at == 1 else jump)
            bar.note(3, at, pitch, length, 112 if at == 0 else 100)
        if pos == 7:
            bar.note(3, 3.5, 37, .34, 102)

    # Pizzicato pahs answer the tubo, with pushes once the hook is full.
    for at in (1, 3):
        bar.chord(4, at, chord[1:3], .22, 88)
    if section in (1, 4):
        bar.chord(4, 1.75, (chord[1] + 12, chord[2] + 12), .16, 80)
        if pos % 2 == 1:
            bar.chord(4, 3.5, (chord[1], chord[3]), .18, 84)

    # Cimbalom hammer arpeggio: eighth notes on the way in, sixteenths at full tilt.
    for step in range(16) if section in (1, 4) else range(0, 16, 2):
        at = step * .25
        pitch = chord[(step + pos) % 4] + (24 if step % 8 == 7 else 12)
        bar.note(1, at, pitch, .14, 86 if step % 4 == 0 else 72 + step % 3 * 4)

    # Bandoneon cushions: half-bar chords, whole-bar pads under the violin solo.
    if bridge:
        bar.chord(7, 0, chord[1:], 3.55, 78)
    elif section != 0 or pos % 2 == 0:
        bar.chord(7, 0, chord[1:], 1.62, 80 if section == 4 else 74)
        bar.chord(7, 2, chord[1:], 1.62, 70)

    # Violin: open-string drone first, then fills, then the bridge solo.
    if bridge:
        bar.line(2, VIOLIN_SOLO[pos], 104)
    elif section == 0:
        if pos % 2 == 0:
            bar.note(2, 0, chord[2], 3.60, 68)
        else:
            bar.note(2, 2.5, chord[1], .40, 66)
    else:
        if pos % 2 == 1:
            bar.line(2, ((2.5, chord[1] + 12, .24), (2.75, chord[2] + 12, .22),
                         (3.25, chord[3], .40)), 84)
        else:
            bar.note(2, 0, chord[2] + 12, 1.40, 78)
            bar.note(2, 2, chord[1], 1.20, 74)
    if section == 4 and pos in (1, 3, 5, 7):
        bar.note(2, 3.5, chord[0] + 12, .30, 80)

    # Trumpet stabs join the second pass and stay for the climax.
    if section in (1, 4):
        bar.chord(5, 1.5, (chord[1], chord[2]), .18, 90 if section == 4 else 82)
        if pos % 2 == 1 or section == 4:
            bar.chord(5, 3.5, (chord[1], chord[3]), .20, 88)
        if i == 0:
            bar.chord(5, 0, (chord[1], chord[2], chord[3]), .30, 100)

    # Piccolo doubles the clarinet an octave up only in the final chorus.
    if section == 4:
        bar.line(6, tuple((at, pitch + 12, length)
                          for at, pitch, length in CLARINET_HOOK[pos]), 70)

    # The clarinet owns the freygish hook everywhere but the bridge.
    bar.line(0, CLARINET_HOOK[pos], 108 if section == 4 else 104)


if __name__ == "__main__":
    main([SONG], partial(build, arrange=klezmer), __doc__)
