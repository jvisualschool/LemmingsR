"""Score the 16-bar waiting loop and render three cycles to preserve sample tails."""
import argparse
import json
from pathlib import Path
import runpy
import tempfile

BPM = 72
BARS = 16
SLUG = 'Lemmings_Pause_Shelter'
SKILL = Path.home() / '.agents/skills/게임음악/scripts'

# Bass, electric-piano voicing, and harp notes for each bar.
HARMONY = (
    (46, (53, 57, 60, 62), (65, 69, 72)), (45, (53, 57, 58, 62), (65, 70, 74)),
    (43, (53, 57, 58, 62), (62, 65, 69)), (39, (50, 53, 55, 58), (58, 62, 65)),
    (38, (53, 57, 60, 65), (65, 69, 72)), (43, (50, 53, 57, 58), (62, 65, 70)),
    (48, (51, 55, 58, 62), (63, 67, 74)), (41, (51, 55, 58, 60), (63, 67, 72)),
    (46, (53, 57, 60, 62), (65, 69, 72)), (43, (53, 57, 58, 65), (65, 69, 74)),
    (44, (51, 55, 58, 60), (60, 67, 70)), (39, (50, 53, 55, 58), (62, 65, 70)),
    (43, (53, 57, 58, 62), (62, 65, 69)), (48, (51, 55, 58, 62), (63, 67, 74)),
    (41, (51, 55, 58, 62), (63, 70, 74)), (41, (50, 53, 57, 60), (60, 65, 69)),
)
MELODY = {
    0: ((.75, 74, 1.40), (2.50, 72, 1.10)),
    1: ((.25, 69, 1.70), (2.75, 70, .92)),
    2: ((1, 74, 1.20), (2.50, 77, 1.30)),
    3: ((.50, 77, 1.35), (2.50, 74, 1.12)),
    4: ((1, 72, 2.40),), 5: ((1.50, 70, 1.10), (3.10, 69, .72)),
    6: ((.5, 67, 1.80), (2.75, 70, .94)), 7: ((1, 69, 2.25),),
    8: ((.75, 74, 1.30), (2.5, 77, 1.38)), 9: ((.5, 81, 1.48), (2.75, 77, 1.02)),
    10: ((.75, 75, 1.52), (2.75, 72, .94)), 11: ((1, 70, 2.20),),
    12: ((.25, 74, 1.67), (2.5, 72, 1.29)), 13: ((.75, 70, 1.45), (2.75, 67, 1.05)),
    14: ((1, 70, 2.45),), 15: ((.5, 69, 1.85), (3, 65, .75)),
}


def score(output):
    with tempfile.TemporaryDirectory() as scratch:
        module = Path(scratch) / 'scripts/compose_10_styles.py'
        module.parent.mkdir()
        module.write_bytes((SKILL / module.name).read_bytes())
        writer = runpy.run_path(str(module))
    tracks = [
        dict(name=name, ch=index, gm=program, vol=volume, pan=pan, reverb=verb,
             exs=None, dls_prog=program, dls_mix=1, is_drum=False)
        for index, (name, program, volume, pan, verb) in enumerate([
            ('Soft Rhodes',4,69,46,15), ('Concert harp',46,49,82,21),
            ('Soft vibes',11,48,64,23), ('Upright bass',32,64,64,8),
            ('Slow strings',49,40,72,16), ('English horn',69,38,48,18),
        ])
    ]

    def create(cycles):
        song = writer['SongBuilder'](1,SLUG,'동굴의 숨','A Quiet Shelter',BPM,BARS*cycles,'Bb','Bb','major',tracks)
        for i in range(BARS*cycles):
            bar = i % BARS
            beat = i * 4
            bass, piano, harp = HARMONY[bar]
            song.chord(0, beat, piano, 2.30 if bar%2 else 3.05, 58, strum=.018)
            if bar % 2:
                song.chord(0, beat+2.5, piano[1:], 1.29, 42, strum=.022)
            for j, at in enumerate((1.25,2.0,3.25) if bar%2 else (.5,1.75,3.0)):
                song.note(1,beat+at,harp[(j+bar)%3],.58,49-j*2)
            for at,pitch,length in MELODY[bar]:
                song.note(2,beat+at,pitch,length,61 if at<1 else 52)
            song.note(3,beat,bass,2.77,56)
            if bar in (1,3,5,7,11,13,15):
                song.note(3,beat+3.25,bass+7,.48,40)
            song.chord(4,beat+.15,[piano[0]+12,piano[2]+12],3.48,35,strum=.015)
            if bar in (3,7,11,15):
                song.note(5,beat+1.75,piano[1]+12,1.15,39)
        return song

    output.mkdir(parents=True,exist_ok=True)
    create(1).save_midi(output/'A Quiet Shelter.mid')
    song = create(3)
    spec = dict(idx=1,slug=SLUG,title_ko=song.title_ko,title_en=song.title_en,
                bpm=BPM,bars=song.bars,ppq=480,total_beats=song.total_beats,duration_sec=song.duration_sec,
                key_sig='Bb',song_key='Bb',song_gender='major',midi_path='A Quiet Shelter.mid',
                tracks=[dict(track,index=i,notes=song.events[i]) for i,track in enumerate(song.tracks_spec)])
    (output/'render_spec.json').write_text(json.dumps([spec],ensure_ascii=False))


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    score(parser.parse_args().output)
