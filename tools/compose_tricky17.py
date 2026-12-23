"""Compose the original Tricky 17 90-second quiet storm ballad loop."""
from functools import partial

if __package__:
    from .compose_fun30_tricky01_02 import Bar, build, main
else:
    from compose_fun30_tricky01_02 import Bar, build, main


SONG = dict(
    stage="Tricky 17",
    title="무가당 레모네이드",
    english="Sugar-Free Lemonade",
    slug="tricky17_sugar_free_lemonade",
    bpm=80,
    bars=30,
    meter=(4, 4),
    key="Db",
    cuts=(0, 6, 12, 18, 22, 28),
    loop=True,
    fade_out=0,
    kit=40,
    tracks=[
        ("01 Soprano Sax", 64, 100, 54, 14, None),
        ("02 FM EP", 5, 100, 50, 6, None),
        ("03 Fretless Bass", 35, 104, 64, 3, None),
        ("04 Jazz Guitar", 26, 84, 78, 9, None),
        ("05 Mellow Aahs", 52, 74, 44, 17, None),
        ("06 Concert Harp", 46, 76, 86, 12, None),
        ("07 Vibraphone", 11, 74, 74, 10, "vibraphone"),
        ("08 Dream Pad", 88, 70, 60, 15, None),
    ],
)

# A six-bar Db soul cycle: every pass lands back on the tonic.
CHANGES = (
    (37, (56, 61, 65, 68)),
    (46, (58, 61, 65, 68)),
    (42, (54, 58, 61, 65)),
    (44, (56, 60, 63, 66)),
    (39, (51, 54, 58, 61)),
    (41, (53, 56, 60, 63)),
)
BRIDGE = (
    (42, (54, 58, 61, 65)),
    (39, (51, 54, 58, 61)),
    (41, (53, 56, 60, 63)),
    (46, (58, 61, 65, 68)),
    (42, (54, 58, 61, 65)),
    (44, (56, 60, 63, 66)),
)

# The soprano sax pours the melody long and unhurried.
SAX_HOOK = (
    ((0, 73, .90), (1.5, 75, .40), (2, 73, .60), (3, 72, 1.20)),
    ((0, 70, .80), (1, 72, .40), (1.5, 73, .90), (3, 68, 1.10)),
    ((0, 77, .80), (1, 75, .40), (1.5, 73, .60), (2.5, 70, .40), (3, 73, 1.10)),
    ((0, 75, .70), (1, 72, .36), (1.5, 68, .70), (2.5, 66, .36), (3, 63, 1.10)),
    ((0, 70, .80), (1.5, 73, .40), (2, 75, .80), (3, 77, 1.10)),
    ((0, 77, .60), (1, 75, .36), (1.5, 73, .80), (2.5, 72, .36), (3, 70, 1.10)),
)

# The bridge hands the song to a warm jazz guitar solo.
JAZZ_SOLO = (
    ((0, 66, .80), (1.5, 70, .40), (2, 73, .70), (3, 75, 1.10)),
    ((0, 73, .60), (1, 70, .36), (1.5, 68, .70), (2.5, 65, .36), (3, 63, 1.10)),
    ((0, 68, .70), (1.5, 72, .40), (2, 73, .70), (3, 77, 1.10)),
    ((0, 75, .60), (1, 73, .36), (1.5, 70, .80), (2.5, 68, .36), (3, 65, 1.10)),
    ((0, 65, .60), (1, 66, .36), (1.5, 70, .80), (2.5, 73, .36), (3, 77, 1.10)),
    ((0, 77, .50), (1, 75, .36), (1.5, 73, .50), (2.25, 70, .36), (3, 66, 1.20)),
)

BASS = (
    (0, 0, 1.20),
    (1.5, 7, .40),
    (2, 12, .80),
    (3, 7, .30),
    (3.5, 16, .30),
)
BRIDGE_BASS = (
    (0, 0, 1.60),
    (2, 7, 1.20),
    (3.5, 12, .30),
)


def pocket(bar: Bar, i: int, root: int, chord):
    # Brushes, fretless and the EP pulse coast through the break.
    bar.note(8, 0, 36, .16, 72)
    bar.note(8, 2.5, 36, .14, 64)
    bar.note(8, 3, 38, .22, 40)
    for beat in (0, 1, 2, 3):
        bar.note(8, beat, 42, .06, 34)
    bar.note(2, 0, root, 1.40, 92)
    bar.note(2, 2, root + 7, 1.00, 82)
    bar.chord(1, 0, chord[1:], 3.20, 70)
    bar.chord(3, 2.5, chord[1:3], .14, 46)
    bar.note(5, 1.25, chord[2] + 12, .40, 50)
    if i == 3:
        for step in range(3):
            bar.note(8, 3.25 + step * .25, 38, .12, 40 + step * 8)


def ending(bar: Bar, i: int):
    if i == 0:
        # A lush Db landing, then the sax falls into the turnaround.
        bar.note(0, 0, 73, 2.80, 104)
        bar.line(0, ((2.75, 72, .20), (3.0, 70, .20), (3.25, 68, .20),
                     (3.5, 66, .20), (3.75, 61, .20)), 88)
        bar.chord(1, 0, (56, 61, 65, 68), 2.80, 88)
        bar.note(2, 0, 37, 2.40, 98)
        bar.note(3, 0, 61, 2.40, 62)
        bar.chord(4, 0, (61, 65), 2.60, 68)
        for k, pitch in enumerate((77, 75, 73, 72, 70, 68)):
            bar.note(5, 2.75 + k * .2, pitch, .25, 64)
        bar.note(6, 0, 85, 2.60, 62)
        bar.chord(7, 0, (61, 65, 68), 2.80, 60)
        bar.note(8, 0, 36, .16, 76)
        bar.note(8, 1, 38, .22, 44)
        bar.note(8, 3, 38, .22, 40)
        return
    # Ab7sus turnaround: a rising resolution hands the loop back to Db.
    bar.line(0, ((0, 75, .60), (.75, 73, .40), (1.5, 70, .80), (2.5, 68, .50),
                 (3.25, 66, .30), (3.5, 68, .30), (3.75, 70, .30)), 96)
    bar.chord(1, 0, (56, 61, 63, 66), 1.60, 86)
    bar.chord(1, 2.5, (56, 61, 63, 66), 1.20, 78)
    bar.note(2, 0, 44, 1.60, 96)
    bar.note(2, 2, 44, 1.00, 90)
    bar.note(2, 3.5, 44, .30, 94)
    bar.line(3, ((0, 63, .40), (2.5, 60, .40), (3.5, 56, .50)), 62)
    bar.note(4, 0, 60, 1.60, 62)
    bar.note(4, 2, 61, 1.20, 58)
    for k, pitch in enumerate((66, 68, 70, 72)):
        bar.note(5, 3 + k * .25, pitch, .25, 62)
    bar.line(6, ((0, 75, .50), (2, 70, .50), (3.5, 73, .40)), 56)
    bar.chord(7, 0, (56, 60, 63), 1.80, 58)
    bar.note(8, 0, 36, .16, 74)
    bar.note(8, 2.5, 36, .14, 68)
    for beat in (1, 3):
        bar.note(8, beat, 38, .22, 42)
    for step in range(3):
        bar.note(8, 3.25 + step * .25, 38, .12, 46 + step * 8)


def quiet_storm(bar: Bar, section: int, i: int):
    pos = i % 8
    bridge = section == 2
    root, chord = (BRIDGE if bridge else CHANGES)[pos]

    if section == 5:
        ending(bar, i)
        return
    if section == 3:
        pocket(bar, i, root, chord)
        return

    # Brush heartbeat: two-step kick with soft swirls on 2 and 4.
    bar.note(8, 0, 36, .16, 78)
    bar.note(8, 2.5, 36, .14, 70)
    for beat in (1, 3):
        bar.note(8, beat, 38, .24, 46 if beat == 1 else 44)
    if section == 0:
        for k in range(8):
            bar.note(8, k * .5, 42, .06, 40 if k % 2 == 0 else 34)
    else:
        for beat in (0, 1, 2, 3):
            bar.note(8, beat, 51, .12, 44)
    if i == 0 and section in (1, 4):
        bar.note(8, 0, 49, .40, 56 if section == 1 else 68)
    if i == 5:
        for step in range(3):
            bar.note(8, 3.25 + step * .25, 38, .12, 42 + step * 8)

    # Fretless walks root, fifth, octave and a singing tenth.
    for at, jump, length in (BRIDGE_BASS if bridge else BASS):
        bar.note(2, at, root + jump, length, 96 if at == 0 else 84)

    # FM EP breathes twice a bar, with a syncopated push from A2 on.
    if bridge:
        for k, pitch in enumerate(chord[1:]):
            bar.note(1, k * .12, pitch, 3.20, 78)
    else:
        bar.chord(1, 0, chord[1:], 3.40, 84)
        bar.chord(1, 2.5, chord[1:], 1.20, 76)
        if section in (1, 4):
            bar.chord(1, 1.75, chord[1:3], .50, 72)

    # Jazz guitar comps softly and sings the bridge solo.
    if bridge:
        bar.line(3, JAZZ_SOLO[pos], 92)
    else:
        bar.chord(3, 1.5, chord[1:3], .16, 58)
        bar.chord(3, 3.25, chord[1:3], .16, 54)
        if section == 1:
            bar.chord(3, 2.75, chord[1:3], .14, 50)
        if section == 4:
            bar.note(3, 3.5, chord[1], .40, 60)

    # Aahs answer softly, then hold a bed under the final chorus.
    if section == 1 and pos % 2:
        bar.note(4, 3.5, chord[2], .90, 60)
    elif bridge and pos % 2 == 0:
        bar.note(4, 0, chord[2], 3.40, 64)
    elif section == 4:
        bar.chord(4, 0, chord[1:3], 3.50, 66)

    # Harp glisses open each pass and rain down at the cadence.
    if pos == 0 and section in (0, 1, 4):
        for k, pitch in enumerate(chord):
            bar.note(5, k * .2, pitch + 12, .30, 66)
    elif bridge and pos == 0:
        for k, pitch in enumerate(chord[1:]):
            bar.note(5, k * .25, pitch + 12, .40, 62)
    if section == 4 and pos == 5:
        for k, pitch in enumerate((chord[3], chord[2], chord[1], chord[0])):
            bar.note(5, 2.5 + k * .25, pitch + 12, .30, 60)

    # Vibraphone doubles the sax an octave up from the second pass.
    if section in (1, 4):
        bar.line(6, tuple((at, pitch + 12, length)
                          for at, pitch, length in SAX_HOOK[pos]),
                 64 if section == 4 else 56)

    # Dream pad lifts the bridge and the final chorus.
    if bridge and pos % 2 == 0:
        bar.chord(7, 0, chord[1:], 3.60, 58)
    elif section == 4:
        bar.chord(7, 0, chord[1:], 3.70, 62)

    # The soprano sax owns the melody everywhere but the bridge.
    if bridge:
        if pos == 5:
            bar.note(0, 3.5, 68, .60, 78)
    else:
        bar.line(0, SAX_HOOK[pos], 102 if section == 4 else 96)


if __name__ == "__main__":
    main([SONG], partial(build, arrange=quiet_storm), __doc__)
