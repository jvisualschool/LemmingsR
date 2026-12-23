"""Author the four Fun-stage scores and Logic renderer inputs."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import struct
import tempfile

# Track rows contain an instrument label, GM program, mixer volume, pan and reverb.
SONGS = [
    dict(stage=20, slug='fun20_shortwave_alarm', title='단파 경보', english='Shortwave Alarm',
         bpm=132, bars=52, meter=(4, 4), key='E', mode='minor', kit=24,
         tracks=[('01 Calliope', 82, 107, 56, 8), ('02 Glass Pulse', 98, 82, 89, 15),
                 ('03 FM Chops', 5, 98, 42, 12), ('04 Square Sub', 38, 117, 64, 0),
                 ('05 Alto Sax', 65, 95, 75, 15), ('06 Clav Sparks', 7, 81, 34, 10),
                 ('07 Tape Pluck', 84, 88, 84, 11), ('08 Radio Pad', 95, 77, 53, 20)],
         a=[(40,[55,59,62,66]),(43,[55,59,62,66]),(36,[55,59,62,64]),(35,[54,57,63,69])],
         b=[(45,[55,60,64,71]),(48,[55,59,64,67]),(42,[54,57,60,64]),(35,[57,59,63,66])],
         hook=[[(0,76,.29),(.75,79,.4),(1.5,78,.22),(2.25,83,.39),(3.25,76,.33)],
               [(0,74,.40),(1.0,78,.26),(1.75,79,.30),(2.5,83,.64),(3.5,81,.25)],
               [(0,76,.32),(.75,79,.29),(1.5,83,.5),(2.75,86,.33),(3.5,83,.24)],
               [(0,81,.24),(.5,78,.32),(1.5,75,.35),(2.25,78,.35),(3.25,75,.50)]],
         bass=[(0,0,.54),(.75,12,.45),(1.5,0,.32),(2.75,7,.42),(3.5,0,.34)],
         chords=[.75,1.75,2.75,3.5], kicks=[0,1.75,2.5], snares=[1,3], hats=[.52,1.24,2.04,2.76,3.52], aux=56),
    dict(stage=22, slug='fun22_seven_steps', title='일곱 걸음의 야수', english='Seven Steps of the Beast',
         bpm=123, bars=56, meter=(7, 8), key='D', mode='minor', kit=48,
         tracks=[('01 Balkan Reed', 71, 111, 52, 12), ('02 Dulcimer', 15, 90, 85, 13),
                 ('03 Reed Bellows', 21, 92, 40, 15), ('04 Upright Bass', 32, 112, 64, 3),
                 ('05 Fiddle', 110, 99, 75, 15), ('06 Timpani', 47, 84, 57, 14),
                 ('07 Lute Pluck', 105, 82, 28, 12), ('08 Low Strings', 49, 78, 67, 18)],
         a=[(38,[57,62,65,69]),(39,[55,58,63,67]),(43,[55,58,62,67]),(45,[55,61,64,69])],
         b=[(46,[58,62,65,69]),(43,[55,58,62,65]),(39,[55,58,63,67]),(45,[57,61,64,67])],
         hook=[[(0,74,.42),(.5,77,.39),(1,76,.24),(1.5,74,.32),(2,69,.42),(2.5,72,.25),(3,74,.4)],
               [(0,75,.44),(.5,79,.24),(1,77,.43),(1.5,75,.39),(2,70,.44),(2.5,67,.78)],
               [(0,79,.67),(1,77,.35),(1.5,74,.34),(2,77,.27),(2.5,82,.35),(3,79,.36)],
               [(0,76,.43),(.5,73,.35),(1,69,.42),(1.5,73,.21),(2,76,.34),(2.5,73,.78)]],
         bass=[(0,0,.66),(1,7,.64),(2,0,.33),(2.5,12,.75)],
         chords=[0,1,2,2.5], kicks=[0,2,2.5], snares=[1,2.5], hats=[.5,1.5,2,3], aux=75),
    dict(stage=23, slug='fun23_lost_love_letter', title='잊어버린 러브레터', english='Lost Love Letter',
         bpm=106, bars=42, meter=(4, 4), key='F', mode='major', kit=8,
         tracks=[('01 Muted Horn', 59, 104, 54, 19), ('02 Celesta', 8, 79, 83, 16),
                 ('03 Warm EP', 4, 100, 42, 14), ('04 Picked Bass', 34, 113, 64, 3),
                 ('05 Tenor Sax', 66, 96, 79, 18), ('06 Soul Bells', 9, 76, 32, 21),
                 ('07 Clean Guitar', 27, 82, 89, 10), ('08 Velvet Strgs', 48, 95, 61, 21)],
         a=[(41,[57,60,64,67]),(38,[57,60,64,65]),(43,[58,62,65,69]),(36,[58,62,64,69])],
         b=[(46,[57,60,62,65]),(45,[55,60,64,69]),(38,[57,60,64,65]),(43,[55,59,62,65])],
         hook=[[(0,69,.70),(1.25,72,.55),(2.0,76,.76),(3.2,74,.63)],
               [(0,72,.65),(.9,69,.35),(1.5,65,.84),(2.72,69,.47),(3.4,72,.44)],
               [(0,70,.95),(1.22,74,.42),(2.0,77,.78),(3.25,76,.51)],
               [(0,74,.60),(.83,72,.45),(1.5,69,.67),(2.62,70,.48),(3.5,67,.39)]],
         bass=[(0,0,.83),(1.25,7,.53),(2,12,.56),(2.75,7,.66),(3.55,0,.29)],
         chords=[0,1.65,2.48,3.45], kicks=[0,1.55,2.38], snares=[1,3], hats=[.54,1.54,2.54,3.54], aux=54),
    dict(stage=26, slug='fun26_flickering_lamp', title='가로등이 깜빡일 때', english='When Streetlights Blink',
         bpm=108, bars=44, meter=(4, 4), key='C', mode='minor', kit=25,
         tracks=[('01 Cello Theme', 42, 105, 55, 18), ('02 Tubular Bell', 14, 75, 87, 24),
                 ('03 Dub Organ', 20, 94, 40, 14), ('04 Dub Bass', 39, 117, 64, 2),
                 ('05 Low Clarinet', 71, 99, 78, 17), ('06 Wood Click', 115, 82, 32, 14),
                 ('07 Muted Pluck', 28, 86, 85, 15), ('08 Dark Strings', 50, 84, 51, 22)],
         a=[(36,[55,60,62,63]),(44,[55,60,63,67]),(41,[53,56,60,65]),(43,[56,59,62,65])],
         b=[(39,[55,58,62,67]),(46,[57,58,62,65]),(41,[56,60,63,67]),(43,[55,59,62,65])],
         hook=[[(0,60,.70),(.8,67,.44),(1.5,63,.28),(2.5,62,.80),(3.65,60,.25)],
               [(0,60,.79),(1.42,63,.47),(2.5,68,.55),(3.26,67,.42)],
               [(0,65,.60),(1,60,.42),(1.65,63,.30),(2.62,68,.54),(3.46,65,.38)],
               [(0,67,.43),(.7,65,.45),(1.55,62,.62),(2.50,59,1.08)]],
         bass=[(0,0,1.05),(1.48,12,.32),(2,7,.45),(3.04,0,.68)],
         chords=[.5,1.5,2.5,3.5], kicks=[0,1.65,2.88], snares=[2], hats=[.5,1.52,2.5,3.58], aux=77),
]

SECTIONS = ('A1 Immediate Groove', 'A2 Full Hook', 'B Bridge Solo', 'C Pocket Break',
            'A3 Climax Chorus', 'Clean Stinger Ending')


def build(song, idx, library):
    beats = song['meter'][0] * 4 / song['meter'][1]
    total = int(song['bars'] * beats)
    tracks = [dict(name=name, ch=i, gm=gm, vol=vol, pan=pan, reverb=reverb,
                   exs=library.EXS['finger_bass'] if i == 3 and song['stage'] == 23 else None,
                   dls_prog=gm, dls_mix=.42 if i == 3 and song['stage'] == 23 else 1.0,
                   is_drum=False)
              for i, (name, gm, vol, pan, reverb) in enumerate(song['tracks'])]
    tracks.append(dict(name='09 Rhythm', ch=9, gm=0, vol=112, pan=64, reverb=8,
                       exs=library.EXS['socal_kit'], dls_prog=song['kit'],
                       dls_mix=.72, is_drum=True))
    key = song['key'] + ('m' if song['mode'] == 'minor' else '')
    sb = library.SongBuilder(idx, song['slug'], song['title'], song['english'], song['bpm'],
                             total // 4, key, song['key'], song['mode'], tracks)
    assert sb.total_beats == total
    cuts = [0, *(round((song['bars'] - 2) * portion) for portion in (.22,.45,.68,.78)),
            song['bars'] - 2]
    for bar in range(song['bars']):
        at = bar * beats
        section = max(i for i, boundary in enumerate(cuts) if boundary <= bar)
        position = bar % 4
        root, chord = (song['b'] if section == 2 else song['a'])[position]
        next_root = (song['b'] if section == 2 else song['a'])[(bar + 1) % 4][0]

        def note(track, when, pitch, length, velocity):
            sb.note(track, at + when, pitch, min(length, beats - when - .025), velocity)
        def harmony(track, when, pitches, length, velocity):
            sb.chord(track, at + when, pitches, min(length, beats - when - .04), velocity)

        if bar == song['bars'] - 1:
            root, chord = song['a'][0]
            for when, length, volume in ((0,.32,112), (1.25,beats-1.51,106)):
                note(3,when,root,length,volume)
                harmony(2,when,chord,length,volume-12)
                harmony(7,when,chord,length,volume-18)
                note(0,when,song['hook'][0][0][1],length,volume)
                note(8,when,36,.2,volume)
                note(8,when,49,.48,volume-12)
            continue

        for when in song['kicks']:
            note(8,when,36,.19,114 if when == 0 else 102)
        for when in song['snares']:
            note(8,when,38,.18,105)
            if section in (1,4) and song['stage'] == 20:
                note(8,when+.012,39,.14,86)
        for i, when in enumerate(song['hats']):
            note(8,when,42,.14,67 + 8*(i%2))
        if position == 3 or section in (3,4,5):
            note(8,beats-.27,song['aux'],.18,89)
            if section in (4,5):
                note(8,beats-.62,45,.16,84)
        if section in (1,4) and bar == cuts[section]:
            note(8,0,49,.59,95)

        for i, (when, jump, length) in enumerate(song['bass']):
            pitch = root+jump
            if i == len(song['bass']) - 1 and position == 3 and bar % 8 == 7:
                pitch = next_root-1
            note(3,when,pitch,length,113 - (i%2)*9)
        for i, when in enumerate(song['chords']):
            if section == 3 and i%2:
                continue
            harmony(2,when,chord[:3],.63 if song['stage'] == 23 else .27,87 if i == 0 else 77)
            if section in (1,2,4) and i%2:
                note(6,when,chord[(i+1)%4]+12,.19,78)
        if section in (1,2,4):
            harmony(7,0,chord,beats-.34,73+(6 if section==4 else 0))
        if section != 3:
            accents = (0,.75,1.5,2.5) if song['stage'] == 20 else (0,1,2.5)
            for i, when in enumerate(accents):
                if song['stage'] == 26 and (bar%2 or i==1):
                    continue
                note(1,when,chord[(i+position)%4]+12,.42 if song['stage']==26 else .22,82-i*3)

        if section == 2:
            # The solo answers the hook over a new chord sequence.
            lead = 4 if bar%8 < 6 else 0
            for i, when in enumerate((0,.76,1.25,1.75,2.42,3.05)):
                pitch = chord[(2+i*(1 if position%2==0 else -1))%4]+12
                note(lead,when,pitch,.44 if i in (0,4) else .25,101 if i%2==0 else 94)
            note(5,beats-.43,chord[-1]+12,.23,77)
        elif section == 3:
            note(5,0,root if song['stage']==22 else chord[1]+12,.28,83)
            note(5,beats-.76,chord[2],.29,76)
            if position == 3:
                note(4,beats-.68,chord[-1]+12,.55,94)
        else:
            for i, (when, pitch, length) in enumerate(song['hook'][position]):
                if section==5 and i==len(song['hook'][position])-1:
                    pitch = song['hook'][0][0][1]+2
                note(0,when,pitch,length,109-(i%3)*5+(4 if section==4 else 0))
                if section == 4 and i in (0,2):
                    note(4,when,pitch-12,min(.43,length),92)
            if section in (1,4):
                note(4,beats-.79,chord[-1]+12,.52,91)
                note(5,beats-.43,root if song['stage']==22 else chord[0]+12,.24,80)
    return sb, cuts, beats


def write_midi(score, path, cuts, beats, meter, library):
    score.save_midi(path)
    original = path.read_bytes()
    first_track_end = 22 + int.from_bytes(original[18:22], 'big')
    tempo = round(60_000_000 / score.bpm).to_bytes(3, 'big')
    signature = bytes([0,255,88,4,meter[0],meter[1].bit_length()-1,24,8])
    conductor = bytearray(signature + b'\x00\xff\x51\x03' + tempo)
    previous = 0
    for bar, title in zip(cuts, SECTIONS):
        tick = round(bar * beats * library.PPQ)
        label = title.encode('ascii')
        conductor.extend(library.vlq(tick-previous) + b'\xff\x06' + library.vlq(len(label)) + label)
        previous = tick
    conductor.extend(library.vlq(score.total_beats*library.PPQ-previous) + b'\xff\x2f\x00')
    path.write_bytes(original[:14] + library.make_chunk(b'MTrk', bytes(conductor)) + original[first_track_end:])


def main(songs=SONGS, arrange=build, description=__doc__):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('output', type=Path)
    parser.add_argument('--skill', type=Path, default=Path.home()/'.agents/skills/게임음악')
    args = parser.parse_args()
    output = args.output.resolve()
    (output/'MIDI').mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        script = Path(temporary)/'scripts'/'compose_10_styles.py'
        script.parent.mkdir()
        shutil.copyfile(args.skill/'scripts/compose_10_styles.py', script)
        module_spec = importlib.util.spec_from_file_location('score_library', script)
        library = importlib.util.module_from_spec(module_spec)
        module_spec.loader.exec_module(library)
        rows = []
        for idx, song in enumerate(songs, 1):
            score, cuts, beats = arrange(song, idx, library)
            path = output/'MIDI'/f'{score.slug}.mid'
            write_midi(score, path, cuts, beats, song['meter'], library)
            score_fields = ('idx','slug','title_ko','title_en','bpm','bars','total_beats',
                            'duration_sec','key_sig','song_key','song_gender')
            row = {field:getattr(score,field) for field in score_fields}
            row.update(stage=song['stage'], meter=song['meter'], bars=song['bars'],
                       ppq=library.PPQ, midi_path=str(path),
                       tracks=[dict(track,index=i,notes=score.events[i])
                               for i,track in enumerate(score.tracks_spec)])
            assert all(row['tracks'][i]['notes'] for i in range(9))
            rows.append(row)
            print(f'{score.slug}: {score.duration_sec:.3f}s, {score.bpm} BPM, {sum(map(len,score.events))} notes')
        (output/'render_spec.json').write_text(json.dumps(rows,ensure_ascii=False)+'\n')


if __name__ == '__main__':
    main()
