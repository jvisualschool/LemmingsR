"""Compose the original Tricky 14 90-second spaghetti western loop."""
from functools import partial

if __package__:
    from .compose_fun30_tricky01_02 import Bar, build, main
else:
    from compose_fun30_tricky01_02 import Bar, build, main


SONG = dict(
    stage="Tricky 14",
    title="황야의 대치",
    english="Badlands Standoff",
    slug="tricky14_badlands_standoff",
    bpm=112,
    bars=42,
    meter=(4, 4),
    key="Cm",
    cuts=(0, 9, 18, 27, 31, 40),
    loop=True,
    fade_out=0,
    kit=16,
    tracks=[
        ("01 Lone Whistle", 78, 104, 56, 14, None),
        ("02 Tremolo Twang", 28, 90, 40, 8, "strat_gtr"),
        ("03 Mariachi Brass", 56, 84, 30, 12, "trumpets_stac"),
        ("04 Timpani Tread", 47, 100, 64, 4, None),
        ("05 Gallop Bass", 33, 102, 64, 3, "finger_bass"),
        ("06 Ooh Grunts", 53, 82, 46, 15, None),
        ("07 Mission Bells", 14, 78, 76, 16, None),
        ("08 Harmonica Wind", 22, 88, 82, 12, None),
    ],
)

# A grim C minor sway: the flat ninth keeps every cadence clenched.
CHANGES = (
    (36, (55, 60, 63, 67)),
    (36, (55, 60, 63, 67)),
    (44, (56, 60, 63, 68)),
    (43, (55, 59, 62, 65)),
    (36, (55, 60, 63, 67)),
    (41, (53, 56, 60, 65)),
    (36, (55, 60, 63, 67)),
    (43, (55, 59, 62, 68)),
)
BRIDGE = (
    (44, (56, 60, 63, 68)),
    (36, (55, 60, 63, 67)),
    (41, (53, 56, 60, 65)),
    (43, (55, 59, 62, 65)),
    (44, (56, 60, 63, 68)),
    (39, (55, 58, 63, 67)),
    (36, (55, 60, 63, 67)),
    (43, (55, 59, 62, 68)),
)

# The whistle cries high and lonesome over the badlands.
WHISTLE_HOOK = (
    ((0, 79, .90), (1.5, 75, .30), (2, 77, .60), (3, 75, .90)),
    ((0, 72, .44), (.5, 74, .30), (1, 75, .80), (2.5, 72, .30), (3, 70, .90)),
    ((0, 75, .40), (.5, 80, .40), (1.5, 79, .60), (2.5, 75, .30), (3, 72, .88)),
    ((0, 74, .40), (.5, 71, .30), (1, 67, .70), (2, 71, .30), (2.5, 74, .30), (3, 71, .86)),
    ((0, 79, .30), (.5, 77, .24), (1, 75, .50), (2, 77, .30), (2.5, 79, .30), (3, 84, .86)),
    ((0, 80, .44), (1, 77, .30), (1.5, 75, .60), (2.5, 72, .30), (3, 70, .88)),
    ((0, 72, .30), (.5, 75, .30), (1, 79, .60), (2, 77, .30), (2.5, 75, .26), (3, 74, .88)),
    ((0, 74, .28), (.5, 77, .26), (1, 80, .44), (2, 77, .30), (2.5, 74, .26), (3, 71, .88)),
)

# The bridge hands the theme to the drifting harmonica.
HARMONICA_SOLO = (
    ((0, 75, .60), (1, 72, .30), (1.5, 70, .50), (2.5, 72, .30), (3, 75, .85)),
    ((0, 72, .40), (.5, 75, .30), (1, 79, .60), (2, 75, .30), (2.5, 72, .26), (3, 67, .86)),
    ((0, 77, .44), (1, 75, .30), (1.5, 72, .60), (2.5, 70, .30), (3, 72, .86)),
    ((0, 71, .30), (.5, 74, .30), (1, 79, .60), (2, 74, .30), (3, 71, .86)),
    ((0, 80, .50), (1, 79, .30), (1.5, 75, .60), (2.5, 72, .30), (3, 75, .85)),
    ((0, 75, .40), (.5, 77, .30), (1, 80, .60), (2, 77, .30), (2.5, 75, .26), (3, 70, .86)),
    ((0, 72, .34), (.5, 74, .26), (1, 75, .34), (1.5, 77, .34), (2, 79, .70), (3, 77, .80)),
    ((0, 77, .30), (.5, 75, .26), (1, 74, .30), (1.5, 72, .30), (2, 71, .50), (3, 74, .80)),
)

BASS_PATTERN = (
    (0, 0, 1.20),
    (2, 7, .80),
    (3.5, 12, .30),
)
BRIDGE_BASS = (
    (0, 0, 1.70),
    (2, 7, 1.70),
)


def pocket(bar: Bar, i: int, root: int, chord):
    # Timpani, hooves and low grunts circle the standoff before the shootout.
    bar.note(8, 0, 36, .18, 100)
    bar.note(8, 2, 36, .18, 92)
    for beat in (1, 3):
        bar.note(8, beat, 37, .10, 66)
    bar.note(3, 0, root, .90, 96)
    bar.note(3, 2, root, .55, 86)
    bar.note(5, 0, root, 1.50, 100)
    bar.note(5, 2, root + 7, 1.00, 90)
    bar.note(1, 1.25, root, .12, 66)
    bar.note(1, 3.25, root, .12, 64)
    bar.note(5, 1.25, chord[0] - 12, .30, 68)
    if i == 3:
        for step in range(4):
            bar.note(8, 3 + step * .25, 38, .12, 76 + step * 8)
        for step in range(4):
            bar.note(3, 3 + step * .25, root, .14, 84 + step * 6)


def ending(bar: Bar, i: int):
    if i == 0:
        # Gunshot C minor stinger, then the whistle falls to the turnaround.
        bar.note(0, 0, 84, 2.20, 112)
        bar.line(0, ((2.5, 79, .18), (2.75, 77, .18), (3, 75, .18), (3.25, 74, .18),
                     (3.5, 72, .18), (3.75, 71, .18)), 100)
        bar.chord(1, 0, (55, 60, 63), 1.80, 90)
        bar.note(1, 2.5, 36, .20, 82)
        bar.chord(2, 0, (60, 63, 67), .40, 98)
        bar.note(3, 0, 36, 1.60, 108)
        for step in range(4):
            bar.note(3, 3 + step * .25, 36, .14, 78 + step * 8)
        bar.note(5, 0, 36, 1.80, 106)
        bar.note(5, 2.5, 36, 1.20, 96)
        bar.chord(4, 0, (48, 55), 2.20, 84)
        bar.note(6, 0, 63, 2.40, 92)
        bar.note(7, 2.75, 75, .30, 84)
        bar.note(7, 3.25, 72, .30, 86)
        bar.note(8, 0, 49, .70, 110)
        bar.note(8, 0, 36, .20, 112)
        bar.note(8, 1, 38, .18, 100)
        bar.note(8, 2, 36, .18, 104)
        bar.note(8, 3, 38, .16, 96)
        for step in range(4):
            bar.note(8, 3 + step * .25, 45, .12, 82 + step * 6)
        return
    # G7 turnaround: the leading B hands the loop back to C.
    bar.line(0, ((0, 77, .40), (.75, 75, .30), (1.5, 74, .28), (2.25, 72, .26),
                 (3, 71, .18), (3.25, 72, .18), (3.5, 83, .16), (3.75, 83, .16)), 112)
    for k in range(8):
        bar.note(1, k * .5, (55, 59, 62, 65)[k % 4], .40, 84 if k % 2 == 0 else 76)
    for step in range(4):
        bar.note(1, 3 + step * .25, (55, 59, 62, 65)[step], .16, 92 + step * 4)
    bar.chord(2, 0, (59, 62, 65), .26, 92)
    bar.chord(2, 1.75, (59, 62, 65), .16, 88)
    bar.chord(2, 2.75, (59, 62, 65), .16, 90)
    bar.note(2, 3.5, 71, .28, 94)
    bar.note(3, 0, 43, .70, 104)
    bar.note(3, 1.5, 43, .60, 96)
    bar.note(3, 2.5, 50, .40, 98)
    for step in range(8):
        bar.note(3, 3 + step * .125, 43, .12, 88 + step * 4)
    bar.note(5, 0, 43, .80, 106)
    bar.note(5, 1.5, 43, .80, 100)
    bar.note(5, 2, 43, .60, 98)
    bar.note(5, 3, 44, .26, 96)
    bar.note(5, 3.5, 47, .28, 104)
    bar.note(4, 0, 55, 1.40, 78)
    bar.note(4, 2, 54, 1.20, 74)
    bar.note(4, 3, 56, .35, 80)
    bar.note(4, 3.25, 59, .30, 84)
    bar.note(6, 3, 62, .40, 84)
    bar.note(6, 3.5, 59, .80, 78)
    bar.line(7, ((0, 71, .30), (1.5, 67, .24), (2.5, 74, .40)), 86)
    bar.note(8, 0, 36, .18, 106)
    bar.note(8, .5, 36, .14, 92)
    bar.note(8, 1, 38, .16, 96)
    bar.note(8, 2, 36, .18, 104)
    bar.note(8, 2.5, 36, .14, 90)
    bar.note(8, 3, 38, .16, 94)
    for step in range(4):
        bar.note(8, 3 + step * .25, 38 if step % 2 else 45, .12, 90 + step * 9)


def standoff(bar: Bar, section: int, i: int):
    pos = i % 8
    bridge = section == 2
    root, chord = (BRIDGE if bridge else CHANGES)[pos]

    if section == 5:
        ending(bar, i)
        return
    if section == 3:
        pocket(bar, i, root, chord)
        return

    # Cavalry hooves: double-kick gallop with cracked snares; the bridge rides.
    bar.note(8, 0, 36, .18, 106)
    bar.note(8, .5, 36, .14, 92)
    bar.note(8, 1, 38, .16, 96)
    bar.note(8, 2, 36, .18, 104)
    bar.note(8, 2.5, 36, .14, 90)
    bar.note(8, 3, 38, .16, 94)
    if bridge:
        for beat in (0, 1, 2, 3):
            bar.note(8, beat, 51, .10, 62)
    elif pos % 2 == 1:
        bar.note(8, 1.75, 37, .10, 58)
        bar.note(8, 3.75, 37, .10, 56)
    if i == 0 and section in (1, 4):
        bar.note(8, 0, 49, .60, 88 if section == 1 else 106)
    if (section in (0, 1, 2) and i == 8) or (section == 4 and i == 8):
        for step in range(4):
            bar.note(8, 3 + step * .25, 38 if step % 2 else 45, .12, 80 + step * 7)

    # Timpani tread marks every step of the duel; rolls close each cadence.
    if pos in (3, 7):
        bar.note(3, 0, root, .60, 102)
        bar.note(3, 1.5, root, .28, 90)
        for step in range(4):
            bar.note(3, 3 + step * .25, root, .14, 72 + step * 9)
    else:
        bar.note(3, 0, root, .60, 102)
        bar.note(3, 1.5, root, .28, 90)
        bar.note(3, 2.5, root + 7, .40, 94)
        bar.note(3, 3.5, root, .20, 86)

    # The bass walks low and spare, one leading tone before home.
    if bridge:
        for at, jump, length in BRIDGE_BASS:
            bar.note(5, at, root + jump, length, 102)
    else:
        for at, jump, length in BASS_PATTERN:
            bar.note(5, at, root + jump, length, 108 if at == 0 else 96)
        if pos == 7:
            bar.note(5, 3, 44, .26, 96)
            bar.note(5, 3.5, 47, .28, 102)

    # Tremolo twang shimmers on eighths, quarters under the harmonica.
    if bridge:
        for k in range(4):
            bar.note(1, k, chord[k % 4], .85, 68)
    else:
        for k in range(8):
            bar.note(1, k * .5, chord[k % 4], .40, 82 if k % 2 == 0 else 74)
        if section == 4:
            bar.note(1, 3.25, root, .18, 78)

    # Ooh grunts answer like hired guns breathing dust.
    if section == 0:
        if pos % 2:
            bar.note(4, 1.25, chord[0], .26, 70)
    elif section == 1:
        bar.note(4, 1.25, chord[0], .28, 74)
        bar.note(4, 1.75, chord[0] - 12, .24, 70)
    elif bridge:
        if pos % 2 == 0:
            bar.note(4, 0, chord[0] - 12, 3.40, 68)
    elif section == 4:
        bar.note(4, 1.25, chord[0], .24, 76)
        bar.note(4, 2.25, chord[1], .22, 78)
        bar.note(4, 3.25, chord[2], .30, 80)

    # Mission bells toll at the passes and cadences.
    if section == 1:
        if i == 0:
            bar.note(6, 0, 63, 2.20, 88)
            bar.note(6, 2.5, 63, 1.40, 76)
        elif pos in (3, 7):
            bar.note(6, 3.5, chord[3] + 12, .70, 72)
    elif section == 4:
        if i == 0:
            bar.note(6, 0, 63, 2.40, 92)
            bar.note(6, 2.5, 60, 1.40, 78)
        elif pos in (3, 7):
            bar.note(6, 3.5, chord[3] + 12, .70, 76)
    elif bridge and pos % 4 == 0:
        bar.note(6, 0, chord[2], 2.50, 74)

    # Mariachi brass jabs the second pass and the final chorus.
    if section == 1:
        bar.chord(2, 1.75, chord[1:3], .16, 86)
        bar.chord(2, 3.5, chord[1:3], .16, 84)
        if pos in (3, 7):
            bar.line(2, ((3, chord[2] + 12, .18), (3.25, chord[3], .24)), 90)
    elif section == 4:
        if i == 0:
            bar.chord(2, 0, chord[1:], .28, 98)
        for at in (1.75, 2.75, 3.5):
            bar.chord(2, at, chord[1:3], .16, 88)

    # The harmonica drifts alone in the bridge, echoes in the finale.
    if bridge:
        bar.line(7, HARMONICA_SOLO[pos], 100)
    elif section == 4 and pos % 2 == 1:
        bar.line(7, ((2.5, chord[2], .22), (3, chord[3], .28)), 80)

    # The whistle owns the theme everywhere but the bridge.
    if not bridge:
        bar.line(0, WHISTLE_HOOK[pos], 106 if section == 4 else 102)


if __name__ == "__main__":
    main([SONG], partial(build, arrange=standoff), __doc__)
