"""Leaf Study, walking variation. Nylon guitar in standard tuning, C major."""
if __package__:
    from .compose_fun_bgm import main
else:
    from compose_fun_bgm import main


SONG = dict(stage="Tricky 06", title="풀잎 위의 연습곡", english="Leaf Study - Morning Walk",
            slug="tricky06_leaf_walk", bpm=98, bars=40, meter=(4, 4))
TUNING = {1: 64, 2: 59, 3: 55, 4: 50, 5: 45, 6: 40}
STRING_TRACK = {1: 0, 2: 1, 3: 2, 6: 3, 5: 4, 4: 5}
PARTS = (
    ("01 Treble E", 91), ("02 Second String", 85), ("03 Third String", 72),
    ("04 Low E", 73), ("05 A String", 76), ("06 D String", 72),
    ("07 Song Reply", 86), ("08 Thumb Tune", 78), ("09 Thirds", 69),
)

# First and third beat bass notes followed by the two inner chord tones.
SHAPES = {
    "C":   ((5, 3), (6, 3), (4, 2), (3, 0)),
    "C/E": ((6, 0), (5, 3), (4, 2), (3, 0)),
    "F":   ((6, 1), (5, 3), (4, 3), (3, 2)),
    "G":   ((6, 3), (4, 0), (5, 2), (3, 0)),
    "G/B": ((5, 2), (4, 0), (3, 0), (2, 3)),
    "G7":  ((6, 3), (4, 0), (3, 0), (2, 0)),
    "D7":  ((4, 0), (5, 0), (3, 2), (2, 1)),
    "A7":  ((5, 0), (6, 0), (4, 2), (3, 0)),
}

# Each phrase specifies beat, string, fret and sounding length.
WALK = (
    ("C",   ((0,1,0,.60), (.75,1,3,.64), (1.70,1,5,.23), (2,1,3,1.08), (3.45,1,0,.43))),
    ("G/B", ((0,2,3,.91), (1.23,2,0,.32), (1.75,2,3,.53), (2.55,1,3,1.04))),
    ("F",   ((0,1,1,.61), (.75,1,5,.64), (1.70,1,3,.23), (2,1,1,.85), (3.15,2,3,.58))),
    ("C/E", ((0,1,0,.90), (1.25,1,3,.35), (1.75,1,0,.54), (2.55,2,1,1.04))),
    ("F",   ((0,2,1,.53), (.75,1,1,.68), (1.62,1,5,.43), (2.36,1,5,.70), (3.32,1,3,.47))),
    ("C",   ((0,1,3,.89), (1.20,1,0,.36), (1.76,2,3,.54), (2.53,2,1,1.10))),
    ("G7",  ((0,2,0,.58), (.75,2,3,.60), (1.62,1,1,.40), (2.35,1,3,.90), (3.50,1,1,.32))),
    ("C",   ((0,1,0,.76), (1.02,2,3,.40), (1.58,2,1,1.12), (3.27,3,0,.48))),
)
# The middle strain steps into G major and the second voice finishes each answer.
TURN = (
    ("G",   ((0,2,0,.55), (.72,2,3,.41), (1.32,1,3,1.13), (3.0,2,3,.72))),
    ("D7",  ((.05,1,2,.82), (1.25,1,0,.37), (1.77,2,3,.70), (2.83,3,2,.80))),
    ("G",   ((0,3,0,.57), (.75,2,0,.56), (1.52,2,3,.65), (2.53,1,3,1.02))),
    ("C",   ((0,1,0,.90), (1.27,1,3,.48), (2.0,1,0,.78), (3.17,2,1,.60))),
    ("G/B", ((0,2,3,.67), (.84,1,3,.55), (1.65,1,5,.40), (2.36,1,3,1.17))),
    ("A7",  ((.04,1,0,.68), (.90,2,2,.55), (1.78,1,0,.55), (2.56,1,3,1.02))),
    ("D7",  ((0,1,2,.87), (1.24,3,2,.36), (1.78,2,1,.57), (2.66,2,3,.84))),
    ("G7",  ((0,2,0,.73), (.99,2,3,.40), (1.62,1,1,.86), (3.15,2,3,.55))),
)
# In the four-bar interlude the thumb has the tune and the treble strings keep time.
THUMB = (
    ("C",  ((0,5,3,.73), (1.35,4,2,.37), (2,3,0,.80), (3.38,4,2,.36))),
    ("F",  ((0,4,3,.76), (1.35,3,2,.38), (2,4,3,.90), (3.40,4,0,.35))),
    ("D7", ((0,4,0,.82), (1.34,4,4,.40), (2,3,2,.80), (3.36,4,4,.39))),
    ("G7", ((0,6,3,.82), (1.36,5,2,.37), (2,4,0,.66), (2.89,3,0,.58))),
)
HARMONY = {(1,0):(2,1), (1,1):(2,3), (1,2):(2,3), (1,3):(2,5), (1,5):(2,6),
           (2,0):(3,0), (2,1):(3,2), (2,2):(3,2), (2,3):(3,4)}


def build(song, idx, library):
    tracks = [
        dict(name=name, ch=channel, gm=24, vol=volume, pan=64, reverb=13,
             exs=library.EXS["nylon_gtr"], dls_prog=24, dls_mix=.94, is_drum=False)
        for channel, (name, volume) in enumerate(PARTS)
    ]
    score = library.SongBuilder(idx, song["slug"], song["title"], song["english"],
                                song["bpm"], song["bars"], "C", "C", "major", tracks)
    events = {string: [] for string in TUNING}
    for measure in range(song["bars"]):
        def pluck(beat, position, duration, velocity, track=None):
            string, fret = position
            part = STRING_TRACK[string] if track is None else track
            events[string].append((4*measure+beat, part, TUNING[string]+fret, duration, velocity))

        if 24 <= measure < 28:
            chord, phrase = THUMB[measure-24]
            for beat, string, fret, length in phrase:
                pluck(beat, (string, fret), length, 77, 7)
            top = {"C": ((2,1),(1,0)), "F": ((2,1),(1,1)),
                   "D7": ((2,1),(1,2)), "G7": ((2,0),(1,1))}[chord]
            for beat in (1.03, 3.04):
                pluck(beat, top[0], .53, 58)
                pluck(beat+.025, top[1], .64, 63)
            continue
        if measure >= 38:
            if measure == 38:
                for beat, position, length in ((0,(6,3),.96), (.04,(2,3),.68), (.79,(1,1),.38),
                                               (1.38,(1,3),.52), (2,(4,0),.90), (2.56,(1,1),.42),
                                               (3.13,(2,0),.62)):
                    pluck(beat, position, length, 72)
            else:
                pluck(0, (5,3), 1.07, 70)
                pluck(.03, (1,0), .53, 78)
                pluck(.77, (2,3), .43, 70)
                for j, pos in enumerate(((5,3),(4,2),(3,0),(2,1))):
                    pluck(1.55+.026*j, pos, 1.99, 68+j)
            continue

        if 16 <= measure < 24:
            index = measure-16
            chord, phrase = TURN[index]
        else:
            index = (measure-28 if measure >= 28 else measure) % 8
            chord, phrase = WALK[index]
        root, fifth, lower, upper = SHAPES[chord]
        lift = (2, -1, 1, -2, 3, 0, 1, -2)[index]
        for beat, string, fret, length in phrase:
            answer = 8 <= measure < 24 and index % 2 == 1
            pluck(beat+.018, (string,fret), length, 80+lift, 6 if answer else None)
        pluck(0, root, 1.27, 71+lift)
        pluck(2, fifth, 1.05, 65+lift)

        def in_melody(beat, string):
            return any(s == string and at-.04 <= beat < at+.018+length
                       for at, s, _, length in phrase)

        for beat, pos in ((.50,lower), (1.06,upper), (2.53,lower), (3.06,upper)):
            if not in_melody(beat,pos[0]):
                pluck(beat, pos, .57 if beat % 2 > 1 else .69, 54+lift)
        if measure >= 28 and index in (0, 2, 4, 7):
            for j in (0, 2):
                beat, string, fret, length = phrase[j]
                other = HARMONY.get((string, fret))
                if other:
                    pluck(beat+.012, other, min(.76, length), 62+lift, 8)

    # Each physical string is monophonic, even when its phrase moves between stems.
    for notes in events.values():
        notes.sort()
        for i, (beat, part, pitch, duration, velocity) in enumerate(notes):
            next_beat = notes[i+1][0] if i+1 < len(notes) else score.total_beats
            length = min(duration, next_beat-beat-.025)
            if length > .045:
                score.note(part, beat, pitch, length, velocity, human=0)
    return score, (0, 8, 16, 24, 28, 38), 4


if __name__ == "__main__":
    main([SONG], build, __doc__)
