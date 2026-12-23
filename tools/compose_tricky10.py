"""Compose the original Tricky 10 90-second samba-reggae loop."""
from functools import partial

if __package__:
    from .compose_fun30_tricky01_02 import Bar, build, main
else:
    from compose_fun30_tricky01_02 import Bar, build, main


SONG = dict(
    stage="Tricky 10",
    title="인파 속 " + "수르" + "두",
    english="Surdo in the Crowd",
    slug="tricky10_surdo_crowd",
    bpm=120,
    bars=45,
    meter=(4, 4),
    key="Dm",
    cuts=(0, 9, 19, 29, 33, 43),
    loop=True,
    fade_out=0,
    kit=0,
    tracks=[
        ("01 Agogo Bells", 113, 105, 53, 10, None),
        ("02 Kalimba Pulse", 108, 82, 84, 13, None),
        ("03 Samba Guitar", 28, 86, 39, 8, None),
        ("04 Surdo Bass", 35, 114, 64, 2, None),
        ("05 Apito Solo", 78, 101, 73, 15, None),
        ("06 Timbal", 117, 92, 30, 8, None),
        ("07 Cuica Synth", 118, 83, 88, 10, None),
        ("08 Bloco Brass", 61, 82, 57, 13, None),
    ],
)

# D Dorian bass movement with compact upper voicings.
CHANGES = (
    (38, (57, 62, 65, 69)),
    (38, (57, 62, 65, 69)),
    (36, (55, 60, 64, 67)),
    (34, (53, 58, 62, 65)),
    (41, (57, 60, 64, 65)),
    (36, (55, 60, 64, 67)),
    (43, (55, 58, 62, 67)),
    (33, (52, 57, 61, 64)),
)
BRIDGE = (
    (41, (57, 60, 64, 69)),
    (34, (53, 58, 62, 65)),
    (43, (55, 58, 62, 67)),
    (36, (55, 60, 64, 67)),
    (38, (57, 62, 65, 69)),
    (36, (55, 60, 64, 67)),
    (34, (53, 58, 62, 65)),
    (45, (57, 61, 64, 69)),
)

# Bell phrases leave holes for guitar and the answering samba whistle.
AGOGO_HOOK = (
    ((0, 74, .22), (.5, 81, .18), (1.25, 77, .22), (1.75, 81, .18),
     (2.5, 79, .25), (3.25, 77, .36)),
    ((.25, 74, .20), (.75, 77, .18), (1.5, 81, .30), (2.25, 79, .19),
     (2.75, 77, .20), (3.5, 74, .31)),
    ((0, 76, .22), (.5, 79, .18), (1.25, 83, .28), (2, 79, .20),
     (2.75, 76, .19), (3.25, 74, .38)),
    ((.25, 77, .21), (1, 81, .18), (1.5, 79, .28), (2.5, 77, .21),
     (3.25, 74, .42)),
    ((0, 76, .24), (.75, 81, .20), (1.25, 84, .26), (2.25, 81, .18),
     (2.75, 79, .22), (3.5, 76, .30)),
    ((.25, 79, .19), (.75, 76, .20), (1.5, 72, .31), (2.5, 76, .19),
     (3.25, 79, .38)),
    ((0, 74, .22), (.5, 79, .18), (1.25, 82, .25), (2, 79, .20),
     (2.5, 74, .22), (3.25, 70, .40)),
    ((.25, 73, .20), (.75, 76, .18), (1.5, 81, .28), (2.25, 78, .18),
     (3, 76, .24), (3.5, 73, .31)),
)

APITO_SOLO = (
    ((0, 81, .43), (.75, 86, .22), (1.25, 84, .39), (2, 81, .24),
     (2.5, 79, .44), (3.25, 77, .46)),
    ((.25, 77, .39), (1, 81, .24), (1.5, 86, .48), (2.5, 84, .22),
     (3, 81, .65)),
    ((0, 82, .41), (.75, 86, .21), (1.25, 89, .43), (2.25, 86, .22),
     (2.75, 82, .24), (3.5, 79, .32)),
    ((.25, 79, .39), (1, 83, .23), (1.5, 88, .44), (2.5, 86, .20),
     (3, 83, .70)),
    ((0, 81, .43), (.75, 84, .21), (1.25, 88, .39), (2, 86, .24),
     (2.5, 84, .40), (3.25, 81, .48)),
    ((.25, 79, .39), (1, 76, .22), (1.5, 72, .48), (2.5, 76, .22),
     (3, 79, .67)),
    ((0, 82, .40), (.75, 79, .21), (1.25, 74, .43), (2.25, 77, .20),
     (2.75, 82, .24), (3.5, 86, .31)),
    ((.25, 85, .37), (1, 81, .22), (1.5, 78, .43), (2.5, 76, .20),
     (3, 73, .69)),
)

BASS_PATTERN = (
    (0, 0, .56),
    (.75, 7, .29),
    (1.5, 12, .40),
    (2.25, 0, .46),
    (3, 7, .23),
    (3.5, 12, .32),
)


def samba_reggae(bar: Bar, section: int, i: int):
    pos = i % 8
    changes = BRIDGE if section == 2 else CHANGES
    root, chord = changes[pos]

    if section == 5 and i == 0:
        # One collective fill leads into an A7 turnaround rather than a final cadence.
        for step in range(8):
            at = step * .5
            bar.note(8, at, 36 if step % 2 == 0 else 38, .14, 92 + step * 3)
            bar.note(3, at, root + (12 if step % 2 else 0), .35, 103 + step)
            bar.note(0, at, 74 + (step % 4) * 2, .20, 96 + step)
            bar.note(5, at, 57 + (7 - step), .25, 89 + step)
        for at, pitch in ((.5, 69), (1.5, 72), (2.5, 76), (3.5, 81)):
            bar.note(1, at, pitch, .28, 93)
        bar.chord(2, 1.5, chord, .30, 83)
        bar.chord(2, 3.5, chord, .28, 91)
        return
    if section == 5:
        root, chord = 33, (52, 57, 61, 64)

    # Surdo-sized kicks, caixa backbeats and bright 16th-note shaker motion.
    for at in (0, 2):
        bar.note(8, at, 36, .19, 113 if at == 0 else 105)
    for at in (1, 3):
        bar.note(8, at, 38 if section != 3 else 37, .13, 102)
    for step in range(16):
        at = step * .25
        if section == 3 and step % 2:
            continue
        bar.note(8, at, 42, .08, 72 if step % 4 == 0 else 55 + (step % 2) * 7)
    for at in (.5, 1.5, 2.5, 3.5):
        bar.note(8, at, 54, .11, 65 if section != 4 else 78)
    if section in (1, 4) and i == 0:
        bar.note(8, 0, 49, .65, 101)
    if pos in (3, 7) and section not in (3, 5):
        for step, pitch in enumerate((45, 47, 48, 50)):
            bar.note(8, 3 + step * .25, pitch, .12, 81 + step * 5)

    if section == 3:
        # Sparse hand percussion leaves room before the final chorus.
        bar.note(3, 0, root, 1.34, 110)
        bar.note(3, 2.5, root + 7, .58, 96)
        for at, pitch in ((.75, chord[1] + 12), (1.75, chord[2] + 12),
                          (3.25, chord[0] + 12)):
            bar.note(1, at, pitch, .28, 84)
        bar.chord(2, 1.5, chord[1:], .26, 76)
        for at, pitch in ((1.5, root + 24), (3.5, root + 31)):
            bar.note(5, at, pitch, .24, 85)
        if i == 3:
            bar.line(0, ((3, 74, .18), (3.5, 81, .28)), 102)
        return

    for index, (at, jump, length) in enumerate(BASS_PATTERN):
        pitch = root + jump
        if pos == 7 and at == 3.5 and section != 5:
            pitch = changes[0][0] - 1
        bar.note(3, at, pitch, length, 113 if index == 0 else 100)

    # Syncopated kalimba and guitar interlock instead of sustaining a pad.
    for index, at in enumerate((.25, .75, 1.5, 2, 2.75, 3.5)):
        pitch = chord[(index + pos) % 4] + 12
        bar.note(1, at, pitch, .25 if index % 2 else .34, 82 - (index % 3) * 3)
    for at in (.5, 1.25, 2.5, 3.25):
        bar.chord(2, at, chord[1:], .18, 86 if at in (1.25, 3.25) else 79)

    # Timbal answers each bass phrase with a rising three-drum figure.
    for index, at in enumerate((.75, 1.75, 2.75, 3.5)):
        bar.note(5, at, root + 24 + (index % 3) * 3, .22, 91 + (index % 2) * 7)

    if section == 2:
        bar.line(4, APITO_SOLO[pos], 108)
        if pos % 2:
            bar.line(0, ((2.75, chord[1] + 12, .20),
                         (3.5, chord[2] + 12, .26)), 88)
    else:
        bar.line(0, AGOGO_HOOK[pos], 105 + (4 if section == 4 else 0))
        if section in (1, 4) and pos % 2:
            bar.line(4, ((2.75, chord[2] + 12, .22),
                         (3.25, chord[3] + 12, .45)), 84)

    if section in (1, 2, 4, 5):
        for at in (1.75, 3.75):
            bar.chord(7, at, chord[1:], .19, 83 if section != 4 else 92)
        if pos % 2 == 0 or section == 5:
            bar.line(6, ((1.25, 69, .16), (1.5, 74, .23),
                         (3.25, 72, .17), (3.5, 77, .28)), 80)
    elif pos in (3, 7):
        bar.note(6, 3.5, 74, .24, 77)

    if section == 5:
        # C-sharp and a final caixa pickup point directly back to the opening D.
        bar.note(4, 3.5, 73, .30, 92)
        bar.note(8, 3.75, 38, .12, 108)
        bar.note(5, 3.75, 69, .15, 95)


if __name__ == "__main__":
    main([SONG], partial(build, arrange=samba_reggae), __doc__)
