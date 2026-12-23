"""Compose the milonga, liquid drum and bass, and second line scores for Fun 27–29."""
if __package__:
    from .compose_fun_bgm import main
else:
    from compose_fun_bgm import main


# GM program, level, pan, room send and optional Logic Sampler patch.
SONGS = [
    dict(stage=27, title='모퉁이의 구둣발', english='Footsteps Around the Corner',
         slug='fun27_corner_footsteps', bpm=112, bars=44, meter=(4, 4),
         key='Am', tonic='A', mode='minor', cuts=(0, 8, 16, 28, 32, 42), kit=40,
         tracks=[
             ('01 Harmonica', 22, 99, 56, 13, None),
             ('02 Pizzicato', 45, 89, 88, 10, None),
             ('03 Nylon Guitar', 24, 96, 42, 9, 'nylon_gtr'),
             ('04 Upright Bass', 32, 112, 64, 3, None),
             ('05 Viola', 41, 97, 76, 14, None),
             ('06 Woodblock', 115, 74, 35, 6, None),
             ('07 Felt Piano', 0, 84, 83, 10, None),
             ('08 Reed Organ', 20, 72, 60, 12, None)],
         harmony=[(45, (57, 60, 64, 71)), (38, (57, 62, 65, 69)),
                  (40, (56, 59, 62, 65)), (45, (57, 60, 64, 69))],
         bridge=[(41, (57, 60, 64, 65)), (43, (55, 59, 62, 65)),
                 (36, (55, 60, 64, 67)), (40, (56, 59, 62, 65))]),
    dict(stage=28, title='종이날개 활공', english='Paper Wings Aloft',
         slug='fun28_paper_wings', bpm=148, bars=60, meter=(4, 4),
         key='D', tonic='D', mode='major', cuts=(0, 12, 28, 40, 44, 58), kit=24,
         tracks=[
             ('01 Air Flute', 73, 103, 58, 24, 'flute_leg'),
             ('02 Ripple Harp', 46, 92, 84, 20, None),
             ('03 Cloud Keys', 89, 86, 43, 22, None),
             ('04 Liquid Sub', 38, 108, 64, 0, None),
             ('05 Fretless', 35, 97, 69, 13, None),
             ('06 Kalimba', 108, 80, 31, 18, None),
             ('07 Dream Guitar', 27, 82, 90, 22, None),
             ('08 Bowed Halo', 49, 76, 53, 24, None)],
         harmony=[(38, (54, 57, 61, 64)), (43, (54, 57, 59, 62)),
                  (47, (54, 57, 61, 62)), (45, (55, 59, 62, 64))],
         bridge=[(40, (55, 59, 62, 66)), (43, (54, 57, 59, 62)),
                 (38, (54, 57, 61, 64)), (45, (55, 57, 61, 64))]),
    dict(stage=29, title='뒤에도 줄 섰어요', english='More Round the Block',
         slug='fun29_round_the_block', bpm=120, bars=48, meter=(4, 4),
         key='Bb', tonic='Bb', mode='major', cuts=(0, 8, 20, 32, 36, 46), kit=8,
         tracks=[
             ('01 Cornet', 56, 99, 53, 12, 'trumpets_stac'),
             ('02 Banjo', 105, 85, 33, 9, None),
             ('03 Tailgate Bone', 57, 96, 78, 12, None),
             ('04 Tuba Bass', 58, 114, 64, 5, 'tuba_leg'),
             ('05 Clarinet', 71, 101, 77, 12, None),
             ('06 Cowbell', 113, 72, 87, 7, None),
             ('07 Barrel Piano', 3, 87, 38, 9, None),
             ('08 Tenor Sax', 66, 83, 62, 14, None)],
         harmony=[(34, (53, 58, 62, 67)), (39, (55, 58, 63, 67)),
                  (36, (55, 58, 60, 63)), (41, (53, 57, 60, 63))],
         bridge=[(39, (55, 58, 62, 63)), (40, (55, 58, 61, 64)),
                 (41, (53, 58, 62, 65)), (41, (53, 57, 60, 63))]),
]

# Written as (quarter-note offset, MIDI pitch, duration in quarter notes).
MILONGA = [
    [(0, 69, .66), (.75, 72, .21), (1.5, 71, .42), (2.5, 69, .30), (3, 64, .72)],
    [(0, 65, .93), (1.5, 69, .43), (2.25, 74, .66), (3.5, 72, .33)],
    [(0, 71, .59), (.75, 68, .61), (1.5, 65, .37), (2.75, 64, .82)],
    [(0, 69, 1.36), (1.75, 67, .19), (2, 64, .64), (3.5, 68, .32)],
]
WINGS = [
    [(0, 74, 2.30), (2.5, 76, .44), (3, 78, .94)],
    [(0, 81, 1.72), (2, 78, .82), (3.5, 74, .42)],
    [(0, 73, 1.32), (1.5, 74, .82), (2.5, 78, 1.36)],
    [(0, 76, 2.80), (3.25, 71, .21), (3.5, 73, .44)],
]
PARADE = [
    [(0, 70, .42), (.66, 74, .24), (1, 77, .55), (1.66, 75, .22), (2, 74, .82)],
    [(.66, 70, .21), (1, 72, .46), (1.66, 74, .24), (2, 75, .93), (3.33, 77, .41)],
    [(0, 79, .45), (.66, 75, .25), (1, 72, .72), (2.66, 70, .24), (3, 72, .50)],
    [(.66, 69, .23), (1, 72, .42), (1.66, 75, .25), (2, 77, .79), (3.66, 69, .23)],
]


def milonga(note, chord, melody, root, voices, pos, section):
    for at, pitch, length in [(0, root, .88), (1.5, root + 7, .34),
                              (2, root + 12, .37), (3, root + 7, .64)]:
        note(3, at, pitch, length, 104)
    for at in (0, .75, 1.5, 2.75, 3.5):
        chord(2, at, voices[:3], .30 if at == 0 else .19, 86)
    for at in (0, 1.5, 3):
        note(8, at, 36 if at == 0 else 37, .12, 95 if at == 0 else 72)
    for at in (.5, 2.5):
        note(8, at, 70, .12, 63)
    if section == 3:
        note(5, .75, 70, .12, 75)
        note(5, 2.75, 76, .12, 68)
        melody(1, [(0, voices[1], .26), (1.5, voices[2], .25), (3, voices[0], .26)], 94)
        return
    if section == 2:
        melody(4, [(0, voices[1] + 12, 1.14), (1.5, voices[2] + 12, .52),
                   (2.25, voices[3] + 12, .54), (3, voices[2] + 12, .78)], 100)
        note(0, 3.50, voices[0] + 12, .31, 82)
    else:
        melody(0, MILONGA[pos], 104)
    for at, index in ((.75, 1), (2.5, 2), (3.5, 0)):
        note(1, at, voices[index], .19, 88)
    if section in (1, 4):
        chord(7, .04, voices[1:], 2.38, 68)
        melody(6, [(2.75, voices[1] + 12, .22), (3.25, voices[2] + 12, .29)], 84)
        if pos % 2:
            note(4, 1.5, voices[0] + 12, 1.08, 85)


def liquid_breaks(note, chord, melody, root, voices, pos, section):
    # Fast drums under a half-time melody. Harp replies in the gaps in the flute.
    for at in ((0, 2.50) if pos % 2 == 0 else (0, 1.75, 2.50)):
        note(8, at, 36, .14, 116 if at == 0 else 104)
    for at in (1, 3):
        note(8, at, 38, .13, 111)
    if section != 3:
        for at in (.75, 2.25) if pos % 2 == 0 else (1.50, 3.75):
            note(8, at, 38, .09, 57)
        for step in range(8):
            note(8, step / 2, 42, .085, 68 if step % 2 else 77)
    note(3, 0, root, 1.64 if pos % 2 else 2.19, 111)
    note(3, 2.5, root + (7 if pos % 2 else 12), .83, 99)
    chord(2, .02, voices, 3.68, 78)
    if section == 3:
        melody(5, [(0, voices[1]+12, .54), (1.5, voices[0]+12, .52),
                   (3, voices[2]+12, .46)], 88)
        return
    for at, idx in ((.5, 0), (1.5, 1), (1.75, 2), (2.25, 3), (3.5, 1)):
        note(1, at, voices[idx]+12, .35, 84)
    if section == 2:
        melody(4, [(.02, voices[0], .85), (1, voices[1], .42),
                   (1.75, voices[3], .63), (2.5, voices[2], 1.12)], 106)
        note(0, 3, voices[1]+12, .88, 88)
    else:
        melody(0, WINGS[pos], 106)
    if section in (1, 4):
        chord(7, .08, voices[1:], 3.70, 72)
        note(6, 1.5, voices[1]+12, .58, 83)
        note(6, 3.25, voices[2]+12, .53, 73)
        if section == 4 and pos % 2 == 0:
            note(5, 2.75, voices[3]+12, .47, 76)


def second_line(note, chord, melody, root, voices, pos, section):
    for at, interval, length in ((0, 0, .62), (1.66, 7, .25), (2, 12, .52), (3.33, 7, .43)):
        note(3, at, root+interval, length, 116 if at == 0 else 105)
    for at in (0, 2, 3.66) if pos == 3 else (0, 2):
        note(8, at, 36, .14, 112 if at == 0 else 94)
    for at, vel in ((.66, 65), (1, 108), (1.66, 77), (2.66, 85), (3, 104)):
        note(8, at, 38, .11, vel)
    if pos % 2:
        for at in (3.42, 3.56, 3.72):
            note(8, at, 38, .07, 75)
    if section == 3:
        note(6, .66, voices[2], .24, 87)
        note(5, 1.66, 72, .13, 69)
        note(5, 3, 67, .13, 78)
        return
    for at in (1, 2.66, 3):
        chord(1, at, voices[:3], .18, 83)
    if section == 2:
        melody(4, [(0, voices[3]+12, .49), (.66, voices[2]+12, .23),
                   (1, voices[1]+12, .60), (2, voices[0]+12, .86),
                   (3.33, voices[2]+12, .43)], 100)
        note(0, 2.66, voices[0]+12, .27, 90)
    else:
        melody(0 if pos % 2 == 0 else 2, PARADE[pos], 103, transpose=-12 if pos % 2 else 0)
    if section in (1, 4):
        chord(6, 1, voices, .29, 83)
        chord(6, 3, voices, .26, 80)
        for at in (2.66, 3.33):
            note(7, at, voices[1], .26, 89)
        if section == 4 and pos % 2 == 0:
            note(4, 3.33, voices[3]+12, .41, 96)


ARRANGEMENTS = {27: milonga, 28: liquid_breaks, 29: second_line}


def build(song, idx, library):
    tracks = []
    for channel, (name, program, volume, pan, reverb, patch) in enumerate(song['tracks']):
        tracks.append(dict(name=name, ch=channel, gm=program, vol=volume, pan=pan,
                           reverb=reverb, exs=library.EXS[patch] if patch else None,
                           dls_prog=program, dls_mix=.35 if patch else 1., is_drum=False))
    tracks.append(dict(name='09 Rhythm', ch=9, gm=song['kit'], vol=108, pan=64, reverb=8,
                       exs=library.EXS['socal_kit'], dls_prog=song['kit'], dls_mix=.65,
                       is_drum=True))
    score = library.SongBuilder(idx, song['slug'], song['title'], song['english'],
                                song['bpm'], song['bars'], song['key'], song['tonic'],
                                song['mode'], tracks)
    cuts = song['cuts']
    for bar in range(song['bars']):
        start = bar * 4
        section = max(i for i, cut in enumerate(cuts) if cut <= bar)
        pos = (bar - cuts[section]) % 4

        def note(track, when, pitch, length, velocity):
            score.note(track, start+when, pitch, length, velocity)

        def chord(track, when, pitches, length, velocity):
            score.chord(track, start+when, pitches, length, velocity)

        def melody(track, pattern, velocity, transpose=0):
            for i, (when, pitch, length) in enumerate(pattern):
                note(track, when, pitch+transpose, length, velocity-(i%3)*4)

        if section == 5:
            # A one-bar turnaround followed by the tonic, leaving a short breath for restart.
            final = bar == song['bars'] - 1
            root, voices = song['harmony'][0 if final else -1]
            for beat in ((0, 1.5) if final else (0, 1.5, 2.5, 3.5)):
                length = 1.92 if final and beat else .33
                note(3, beat, root, length, 109)
                note(0, beat, voices[0]+12 if not final else song['harmony'][0][0]+24, length, 100)
                chord(2 if song['stage'] != 29 else 6, beat, voices, length, 88)
                note(8, beat, 36 if final else 38, .14, 90)
            continue
        root, voices = (song['bridge'] if section == 2 else song['harmony'])[pos]
        ARRANGEMENTS[song['stage']](note, chord, melody, root, voices, pos, section)
    return score, cuts, 4


if __name__ == '__main__':
    main(SONGS, build, __doc__)
