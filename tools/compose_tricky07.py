"""Compose the original Tricky 07 roots reggae instrumental."""

if __package__:
    from .compose_fun30_tricky01_02 import build, main
else:
    from compose_fun30_tricky01_02 import build, main


SONG = dict(stage="Tricky 07", title="이 길은 내가 알지", english="I Know This Way",
            slug="tricky07_know_this_way", bpm=80, bars=32, meter=(4, 4), key="F",
            cuts=(0, 8, 12, 18, 22, 30), kit=0,
            tracks=[
                ("01 Harmonica", 22, 57, 60, 9, None),
                ("02 Warm Upstroke", 26, 55, 51, 5, None),
                ("03 Bubble Organ", 16, 104, 80, 7, None),
                ("04 Round Bass", 33, 80, 64, 1, "finger_bass"),
                ("05 Thumb Gtr", 26, 74, 60, 10, None),
                ("06 Piano", 0, 91, 72, 6, "piano"),
                ("07 Trombone", 57, 78, 48, 10, None),
                ("08 Tenor Sax", 66, 82, 73, 11, None)])

# Bass roots and chord voicings. The organ plays an octave lower.
F = (41, (65, 69, 72))
BB = (34, (65, 70, 74))
C = (36, (64, 67, 72))
C7 = (36, (64, 67, 70))
DM = (38, (65, 69, 74))
GM = (43, (62, 67, 70))
VERSE = (F, F, BB, C, F, DM, GM, C7)
BRIDGE = (BB, F, GM, DM, BB, C7)

# The reed takes a breath after each call. Its three-note pickup returns in the coda.
THEME = (
    ((0, 69, .50), (.78, 72, .31), (1.50, 67, 1.02), (3.02, 69, .46)),
    ((.28, 65, .95), (1.76, 67, .29), (2.23, 69, .89)),
    ((0, 70, .48), (.78, 74, .31), (1.50, 69, .88), (2.76, 67, .33), (3.23, 65, .52)),
    ((.55, 64, .56), (1.52, 67, 1.20)),
    ((0, 69, .50), (.78, 72, .31), (1.50, 77, 1.21), (3.02, 76, .44)),
    ((.27, 74, .93), (1.76, 72, .32), (2.25, 69, .89)),
    ((.02, 70, .82), (1.24, 69, .31), (1.76, 67, 1.20)),
    ((.52, 64, .42), (1.27, 67, .34), (2.03, 70, .79), (3.53, 67, .30)),
)
GUITAR_SOLO = (
    ((.26, 62, .46), (.99, 65, .30), (1.49, 70, .83), (2.74, 69, .33), (3.25, 65, .56)),
    ((.02, 64, .23), (.28, 65, 1.02), (1.78, 69, .41), (2.56, 67, .85)),
    ((.51, 67, .43), (1.26, 70, .36), (1.77, 74, 1.15)),
    ((.26, 72, .39), (.78, 69, .45), (1.53, 65, .79), (2.75, 64, .25), (3.01, 62, .62)),
    ((.06, 65, .45), (.81, 70, .35), (1.52, 77, .83), (2.77, 74, .35), (3.27, 70, .45)),
    ((.51, 67, .68), (1.53, 64, .60), (2.51, 60, .98)),
)
# Beat, semitone offset, gate. The last figure approaches the next root from below.
BASS = (
    ((0, 0, .93), (1.51, 7, .37), (2.24, 9, .52), (3.03, 7, .49)),
    ((.03, 0, 1.23), (1.76, 12, .39), (2.51, 7, .67)),
    ((0, 0, .91), (1.52, 12, .32), (2.03, 7, .81), (3.51, 12, .33)),
    ((.03, 0, 1.06), (1.52, 7, .52), (2.51, 12, .47)),
)


def upstroke(bar, beat, voices, velocity):
    # Drop the inner voice an octave and release the two strings separately.
    bar.note(1, beat, voices[1] - 12, .20, velocity)
    bar.note(1, beat + .025, voices[0], .26, velocity - 8)


def pocket(bar, chord, next_root, pos, sparse=False):
    root, voices = chord
    for beat, jump, gate in BASS[pos % 4]:
        if sparse and beat > 2.1:
            continue
        if chord in (DM, GM) and jump == 9:
            jump = 10
        bar.note(3, beat, root + jump, gate, 107 if beat < .1 else 95)
    if pos % 2 and not sparse:
        bar.note(3, 3.52, next_root - 1, .32, 88)

    # One drop: kick and cross-stick meet on beat three. Leave beat one to the bass.
    bar.note(8, 2.010, 36, .16, 97)
    bar.note(8, 2.032, 37, .12, 116)
    for beat in range(4):
        bar.note(8, beat + .018, 42, .10, 94 if beat % 2 == 0 else 86)
        if sparse:
            continue
        bar.note(8, beat + .526, 42, .08, 78 if beat % 2 == 0 else 85)
        upstroke(bar, beat + .515, voices, 70 if beat % 2 == 0 else 80)
    if sparse:
        return

    # Split-register organ "bubble", with the middle of each beat left for the guitar.
    for beat in (0, 2):
        bar.note(2, beat + .27, voices[0] - 12, .17, 79)
        bar.chord(2, beat + .77, (voices[1] - 12, voices[2] - 12), .17, 76)
    if pos % 4 == 3:
        bar.note(8, 3.25, 69, .11, 77)
        bar.note(8, 3.76, 69, .08, 68)


def arrange(bar, section, i):
    if section == 5:
        chords = (C7, F)
        pocket(bar, chords[i], F[0], i, sparse=True)
        if i == 0:
            bar.line(0, ((.50, 67, .37), (1.26, 70, .32), (2.03, 72, 1.15)), 98)
            upstroke(bar, 1.52, C7[1], 75)
        else:
            bar.line(0, ((0, 69, .51), (.78, 72, .33), (1.51, 65, 1.49)), 98)
            bar.chord(5, 1.52, (53, 60, 65, 69), 1.48, 76)
            upstroke(bar, 1.52, F[1], 72)
        return

    pos = i + 4 if section == 1 else i
    chords = BRIDGE if section == 2 else VERSE
    chord = chords[pos]
    next_root = chords[(pos + 1) % len(chords)][0]
    if section == 1 and i == 3:
        next_root = BRIDGE[0][0]
    if section == 2 and i == 5:
        next_root = F[0]
    pocket(bar, chord, next_root, pos, sparse=section == 3)

    if section == 3:
        # A four-bar dub break: decreasing replies move across the stereo field.
        if i in (0, 2):
            for track, beat, velocity in ((0, .52, 95), (7, 1.27, 65), (2, 2.02, 53)):
                bar.note(track, beat, chord[1][1], .38, velocity)
        upstroke(bar, 3.52, chord[1], 67)
        if i == 3:
            bar.line(8, ((3.05, 45, .10), (3.52, 47, .10), (3.77, 50, .10)), 82)
        return

    if section == 2:
        bar.line(4, GUITAR_SOLO[i], 102)
    else:
        bar.line(0, THEME[pos], 99)

    if section in (1, 2, 4):
        bar.chord(5, 1.53, chord[1][:2], .16, 77)
        if pos % 2 == 0:
            bar.chord(5, 3.53, chord[1][1:], .19, 73)
    if section in (1, 4) and pos in (1, 3, 5):
        # The two horns answer in the rest after the reed releases its note.
        for beat, gate in ((3.25, .20), (3.56, .28)):
            bar.note(6, beat, chord[1][0] - 12, gate, 88)
            bar.note(7, beat + .015, chord[1][1], gate, 90)


def build_score(song, idx, library):
    score, cuts, beats = build(song, idx, library, arrange=arrange)
    # The sampler layers carry the body; the GM layers give the rhythm section
    # a clear pick, finger and stick attack even on a small mono speaker.
    for track, layer in ((3, .82), (5, .62), (8, .94)):
        score.tracks_spec[track]["dls_mix"] = layer
    return score, cuts, beats


if __name__ == "__main__":
    main([SONG], build_score, __doc__)
