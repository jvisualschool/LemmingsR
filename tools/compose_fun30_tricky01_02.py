"""Score the Fun finale and the two opening Tricky levels."""
from bisect import bisect_right

if __package__:
    from .compose_fun_bgm import main
else:
    from compose_fun_bgm import main


# Instrument, GM voice, mixer level, pan, reverberation and optional Logic sampler patch.
SONGS = [
    dict(stage="Fun 30", title="빗장 속 청동새", english="Bronze Bird in the Lock",
         slug="fun30_bronze_bird_organ", bpm=110, bars=44, meter=(4, 4), key="Gm",
         cuts=(0, 8, 16, 24, 28, 42), kit=0,
         tracks=[
             ("01 Organ", 16, 108, 60, 13, None),
             ("02 Clavinet", 7, 83, 78, 6, None),
             ("03 Warm EP", 4, 86, 43, 12, None),
             ("04 Finger Bass", 33, 101, 64, 2, "finger_bass"),
             ("05 Tenor Sax", 66, 95, 70, 14, None),
             ("06 Muted Gtr", 28, 76, 84, 7, None),
             ("07 Trombone", 57, 73, 48, 13, None),
             ("08 Cup Trumpet", 59, 75, 74, 13, None)]),
    dict(stage="Tricky 01", title="슬리퍼로 한 바퀴", english="One Lap in Slippers",
         slug="tricky01_slipper_lap", bpm=122, bars=48, meter=(4, 4), key="G",
         cuts=(0, 8, 16, 28, 32, 46), kit=0,
         tracks=[
             ("01 Palm Guitar", 27, 105, 47, 9, "strat_gtr"),
             ("02 Treble Guitar", 26, 88, 87, 10, None),
             ("03 Bubble Organ", 16, 84, 36, 12, None),
             ("04 Finger Bass", 33, 111, 64, 3, "finger_bass"),
             ("05 Alto Sax", 65, 96, 69, 14, None),
             ("06 Agogo", 113, 72, 83, 8, None),
             ("07 Clavinet", 7, 78, 29, 9, None),
             ("08 Horn Pair", 61, 79, 68, 14, None)]),
    dict(stage="Tricky 02", title="한 층 아래 달빛", english="Moonlight One Floor Down",
         slug="tricky02_moonlight", bpm=108, bars=44, meter=(4, 4), key="Eb",
         cuts=(0, 8, 16, 24, 28, 42), kit=40,
         tracks=[
             ("01 High Oohs", 53, 105, 57, 16, None),
             ("02 Alto Aahs", 52, 88, 78, 15, None),
             ("03 Low Oohs", 53, 91, 40, 14, None),
             ("04 Plucked Bass", 32, 109, 64, 4, None),
             ("05 Bari Sax", 67, 95, 68, 15, None),
             ("06 Tines", 4, 79, 81, 16, None),
             ("07 Jazz Guitar", 26, 82, 31, 10, None),
             ("08 Night Choir", 91, 74, 63, 22, None)]),
]


class Bar:
    """Schedule an instrument relative to the first beat of this bar."""
    def __init__(self, score, index):
        self.score = score
        self.start = 4 * index

    def note(self, track, beat, pitch, length, velocity):
        self.score.note(track, self.start + beat, pitch, length, velocity)

    def chord(self, track, beat, pitches, length, velocity):
        self.score.chord(track, self.start + beat, pitches, length, velocity)

    def line(self, track, phrase, velocity):
        for i, (beat, pitch, length) in enumerate(phrase):
            self.note(track, beat, pitch, length, velocity - (i % 3) * 3)


# The organ phrases span pairs of bars. Leave the ends open for the rhythm section.
ORGAN_THEME = (
    ((0, 67, .82), (1, 70, .40), (1.5, 72, .40), (2, 74, 1.74)),
    ((0, 72, .68), (.75, 70, .57), (1.5, 67, 1.69)),
    ((0, 67, .82), (1, 70, .40), (1.5, 72, .40), (2, 75, 1.60)),
    ((0, 74, .67), (.75, 72, .58), (1.5, 67, 1.76)),
    ((0, 70, .92), (1.5, 74, .40), (2, 77, 1.62)),
    ((0, 75, .77), (1, 72, .67), (2, 69, 1.60)),
    ((0, 70, .88), (1, 69, .38), (1.5, 67, 1.86)),
    ((0, 66, .86), (1.5, 69, .37), (2, 72, .59), (3, 69, .61)),
)
# Bass root and compact keyboard voicing, kept below the singing register.
ORGAN_CHANGES = (
    (43, (55, 58, 62, 65)), (43, (55, 58, 62, 65)),
    (36, (55, 58, 60, 63)), (36, (55, 58, 60, 63)),
    (39, (55, 58, 62, 65)), (38, (54, 57, 60, 63)),
    (43, (55, 58, 62, 65)), (38, (54, 57, 60, 64)),
)
SOLO_CHANGES = (
    (39, (55, 58, 62, 65)), (39, (55, 58, 62, 65)),
    (41, (53, 57, 60, 63)), (41, (53, 57, 60, 63)),
    (36, (55, 58, 60, 63)), (36, (55, 58, 60, 63)),
    (38, (54, 57, 60, 64)), (38, (54, 57, 60, 63)),
)
TENOR_THEME = (
    ((0, 67, 1.38), (1.5, 70, .55), (2.5, 74, 1.12)),
    ((0, 72, .66), (1, 70, .62), (2, 67, 1.46)),
    ((.5, 65, .72), (1.5, 69, .71), (2.5, 72, 1.30)),
    ((0, 75, 1.32), (1.5, 72, .52), (2.5, 69, 1.02)),
    ((0, 67, .81), (1, 70, .37), (1.5, 72, 1.73)),
    ((.5, 75, .81), (1.5, 74, .39), (2, 72, 1.37)),
    ((0, 69, 1.44), (1.75, 72, .62), (2.75, 74, .82)),
    ((0, 72, .86), (1, 69, .65), (2, 66, 1.21)),
)


def organ_groove(bar, section, i):
    pos = i % 8
    root, chord = (SOLO_CHANGES if section == 2 else ORGAN_CHANGES)[pos]
    if section == 5:
        # D7 answers the last chorus, then the opening three notes fall home to G.
        if i == 0:
            bar.line(0, ((0, 69, .86), (1, 72, .68), (2, 74, 1.42)), 102)
            bar.note(3, 0, 38, 1.46, 105)
            bar.chord(2, 2, (54, 57, 60), 1.22, 78)
            bar.note(8, 0, 36, .15, 102)
            bar.note(8, 3, 38, .13, 91)
        else:
            bar.line(0, ((0, 74, .49), (.66, 70, .54), (1.5, 67, 1.96)), 104)
            bar.chord(2, 1.5, (55, 58, 62, 67), 1.89, 83)
            bar.note(3, 0, 43, .90, 104)
            bar.note(3, 1.5, 43, 1.84, 102)
            bar.note(8, 0, 36, .14, 98)
            bar.note(8, 1.5, 37, .15, 89)
        return

    # Keep 2 and 4 audible even in the break. The extra kick is a light pickup.
    bar.note(8, 0, 36, .16, 108)
    bar.note(8, 2, 36, .16, 99)
    for beat in (1, 3):
        bar.note(8, beat, 37 if section == 3 else 38, .13, 96)
    for beat in (0, .52, 1, 1.52, 2, 2.52, 3, 3.52):
        bar.note(8, beat, 42, .09, 62 if beat % 1 else 75)
    if pos in (3, 7) and section != 3:
        bar.note(8, 3.75, 36, .10, 79)
    bar.note(3, 0, root, 1.16, 107)
    bar.note(3, 1.5, root + 7, .38, 90)
    bar.note(3, 2, root + (12 if pos % 2 == 0 else 7), .84, 99)
    if pos % 2:
        next_root = (SOLO_CHANGES if section == 2 else ORGAN_CHANGES)[(pos+1) % 8][0]
        bar.note(3, 3.5, next_root-1, .36, 86)

    if section == 3:
        bar.note(1, .75, chord[1], .30, 89)
        bar.note(1, 2.75, chord[2], .34, 84)
        if pos == 3:
            bar.line(0, ((2, 62, .63), (3, 65, .58)), 95)
        return

    bar.chord(2, .52, chord[1:], .55, 78)
    bar.chord(2, 2.52, chord[:3], .52 if pos % 2 else .89, 72)
    if section == 2:
        bar.line(4, TENOR_THEME[pos], 104)
        if pos % 2:
            bar.chord(0, 3.5, chord[1:3], .39, 80)
    else:
        bar.line(0, ORGAN_THEME[pos], 108)
    if section in (1, 4):
        bar.note(5, 1.52, chord[0], .15, 80)
        bar.note(5, 3.52, chord[1], .16, 77)
        if pos % 2:
            bar.note(1, 3.20, chord[2]+12, .22, 76)
    if section == 4 and pos in (1, 3, 6):
        # Two horns answer in the gap left by the long organ note.
        bar.note(6, 3.40, chord[0], .44, 84)
        bar.note(7, 3.40, chord[2], .44, 81)


# Guitar in G. The treble guitar plays dyads in the spaces of the picked hook.
PALM_CHORDS = [
    (43, (59, 62, 67)), (40, (59, 62, 64)), (36, (55, 60, 64)), (38, (57, 62, 66)),
    (43, (59, 62, 67)), (45, (57, 60, 64)), (38, (57, 60, 66)), (43, (55, 59, 62)),
]
PALM_BRIDGE = [
    (36, (55, 60, 64)), (38, (57, 62, 66)), (47, (59, 62, 66)), (40, (55, 59, 64)),
    (45, (57, 60, 64)), (36, (55, 60, 64)), (38, (57, 60, 66)), (38, (57, 62, 66)),
]
PALM_HOOK = [
    (71, 74, 76, 74), (71, 67, 69, 71), (72, 76, 79, 76), (74, 69, 71, 69),
    (67, 71, 74, 79), (76, 72, 69, 67), (69, 72, 74, 78), (79, 74, 71, 67),
]


def highlife(bar, section, i):
    root, chord = (PALM_BRIDGE if section == 2 else PALM_CHORDS)[i % 8]
    if section == 5:
        if i == 0:
            bar.line(0, [(0, 69, .35), (.75, 72, .24), (1.5, 74, .43), (2.75, 78, .7)], 108)
            bar.note(3, 0, 38, 1.18, 113)
        else:
            bar.line(0, [(0, 79, .43), (.75, 74, .24), (1.5, 67, 1.7)], 109)
            bar.chord(1, 1.5, (67, 71), .72, 94)
            bar.note(3, 0, 43, 2.40, 109)
        bar.note(8, 0, 36, .18, 109)
        return
    for at, jump, duration in ((0, 0, .66), (1.25, 7, .43), (2, 12, .61), (3.5, 7, .36)):
        bar.note(3, at, root+jump, duration, 111 if at == 0 else 101)
    for at, pitch, velocity in ((0, 36, 109), (1, 37, 87), (2.25, 36, 100), (3, 37, 93)):
        bar.note(8, at, pitch, .14, velocity)
    for at in (.5, 1.5, 2.5, 3.5):
        bar.note(8, at, 70, .10, 69)
    if i % 2 == 0 or section == 3:
        for at, pitch in ((0, 66), (1.5, 69), (2.75, 66)):
            bar.note(5, at, pitch, .19, 74)
    if section == 3:
        bar.note(6, .75, chord[1], .18, 93)
        bar.note(6, 2.75, chord[2], .24, 91)
        return
    for at in (.5, 1.75, 2.5, 3.75):
        bar.chord(1, at, chord[1:], .16, 91)
    if section == 2:
        bar.line(4, [(0, chord[2]+12, .98), (1.25, chord[1]+12, .38),
                     (2, chord[0]+12, .60), (3, chord[1]+12, .73)], 104)
        bar.note(0, 3.5, chord[0]+12, .22, 93)
    else:
        for at, pitch, duration in zip((0, .75, 1.5, 2.75), PALM_HOOK[i % 8], (.44, .32, .52, .71)):
            bar.note(0, at, pitch, duration, 109 if at == 0 else 102)
    if section in (1, 4):
        bar.chord(2, 1, chord, .28, 80)
        bar.chord(2, 3, chord, .29, 80)
        if i % 4 in (2, 3):
            bar.chord(7, 2.75, (chord[0]+12, chord[2]+12), .44, 88)
    if section == 4 and i % 2:
        bar.note(4, 3.25, chord[2]+12, .47, 92)


# Each row is a voiced chord with a moving soprano, independent alto and baritone.
MOON = [
    (39, 79, 74, 70, 63, 58), (36, 77, 75, 67, 60, 55),
    (44, 75, 72, 68, 63, 56), (46, 74, 70, 65, 62, 58),
    (43, 75, 74, 67, 62, 58), (36, 72, 70, 67, 63, 55),
    (41, 72, 68, 65, 60, 56), (46, 70, 68, 65, 62, 58),
]
MOON_BRIDGE = [
    (44, 80, 79, 72, 63, 56), (45, 78, 75, 72, 63, 57),
    (46, 77, 74, 70, 62, 58), (43, 75, 74, 67, 62, 58),
    (36, 75, 72, 67, 63, 55), (41, 77, 75, 68, 60, 56),
    (46, 77, 74, 70, 65, 58), (46, 74, 72, 68, 62, 58),
]


def moonlight(bar, section, i):
    triplet = 1 / 3
    root, top, turn, alto, tenor, low = (MOON_BRIDGE if section == 2 else MOON)[i % 8]
    if section == 5:
        pitches = (74, 68, 62) if i == 0 else (75, 67, 63)
        for voice, pitch in enumerate(pitches):
            bar.note(voice, voice*triplet, pitch, 2.7-voice*triplet, 100-voice*4)
        bar.note(3, 0, 46 if i == 0 else 39, 2.4, 108)
        bar.note(8, 0, 36, .2, 93)
        return
    bar.note(3, 0, root, 1.44, 112)
    bar.note(3, 2, root+7, .93, 101)
    if i % 2:
        bar.note(3, 3+2*triplet, root+12, .26, 90)
    for beat in (1, 3):
        bar.note(8, beat, 39, .105, 86)
    bar.note(8, 0, 36, .18, 96)
    if section == 3:
        bar.note(2, 0, low, .89, 103)
        bar.note(2, 1+2*triplet, tenor, .30, 97)
        bar.note(1, 2+triplet, alto, .88, 92)
        return
    bar.note(1, triplet, alto, 1.52, 93)
    bar.note(2, 2*triplet, low, 1.31, 96)
    bar.note(2, 2+2*triplet, tenor, .91, 89)
    if section == 2:
        bar.line(4, [(0, top-12, 1.44), (1+2*triplet, turn-12, .28),
                     (2, alto, .93), (3+triplet, tenor, .57)], 104)
        bar.note(0, 3, turn, .79, 83)
    else:
        bar.note(0, 0, top, 1.57 if i % 2 == 0 else 2.22, 108)
        bar.note(0, 2+2*triplet, turn, .98, 99)
    for beat in (1+2*triplet, 3+2*triplet):
        bar.chord(6, beat, (tenor, alto), .21, 79)
    if section in (1, 4):
        bar.line(5, [(2, tenor+12, .27), (2+triplet, alto+12, .27),
                     (2+2*triplet, turn, .59)], 78)
        if i % 2 == 0:
            bar.chord(7, 0, (tenor, alto), 3.40, 74)


ARRANGE = {"Fun 30": organ_groove, "Tricky 01": highlife, "Tricky 02": moonlight}


def build(song, idx, library, *, arrange=None):
    tracks = []
    for channel, (name, gm, vol, pan, room, patch) in enumerate(song["tracks"]):
        tracks.append(dict(name=name, ch=channel, gm=gm, vol=vol, pan=pan, reverb=room,
                           exs=library.EXS[patch] if patch else None, dls_prog=gm,
                           dls_mix=.37 if patch else 1., is_drum=False))
    tracks.append(dict(name="09 Rhythm", ch=9, gm=song["kit"], vol=105, pan=64, reverb=7,
                       exs=library.EXS["socal_kit"], dls_prog=song["kit"],
                       dls_mix=.65, is_drum=True))
    key = song["key"]
    score = library.SongBuilder(idx, song["slug"], song["title"], song["english"], song["bpm"],
                                song["bars"], key, key.removesuffix("m"),
                                "minor" if key.endswith("m") else "major", tracks)
    if arrange is None:
        arrange = ARRANGE[song["stage"]]
    for bar in range(song["bars"]):
        section = bisect_right(song["cuts"], bar) - 1
        arrange(Bar(score, bar), section, bar - song["cuts"][section])
    return score, song["cuts"], 4


if __name__ == "__main__":
    main(SONGS, build, __doc__)
