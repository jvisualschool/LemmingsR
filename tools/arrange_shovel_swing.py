"""Arrange MT-32 cue 02 for a twelve-piece oom-pah band using installed Apple samples."""
import tempfile
import zipfile
from functools import cache
from pathlib import Path

import aaf2
import numpy as np

from arrange_forest_shuffle import sampler_zones, take
from compose_lemmings_bgm import ROOT, SCORES, midi, score_parts
from render_lemmings_bgm import loudness
from render_polka_session import RATE, SAMPLES, ffmpeg, pitch_bank, sample

DEST = ROOT / "music/logic/Shovel Swing"
SPEC = SCORES[1]
BPM = SPEC[1]
BEAT = 60 / BPM
BARS = 40
FRAMES = round(BARS * 4 * BEAT * RATE)
TRACKS = {
    0: ("Alto Sax (알토 색소폰)", 65, .39, .24),
    1: ("French Horns (프렌치 호른 섹션)", 60, .58, .25),
    2: ("Grand Piano (그랜드 피아노)", 0, .34, .17),
    3: ("Upright Bass (콘트라베이스)", 32, .50, .29),
    4: ("Rhythm Guitar (리듬 기타)", 24, .22, .165),
    5: ("Trombone (트롬본)", 57, .65, .205),
    6: ("Clarinet (클라리넷)", 71, .27, .17),
    7: ("Flute (플루트)", 73, .78, .135),
    8: ("Vibraphone (비브라폰)", 11, .70, .155),
    9: ("Swing Kit (스윙 드럼)", 0, .50, .35),
    10: ("Tuba (튜바)", 58, .46, .32),
    11: ("Musette Accordion (뮤제트 아코디언)", 21, .65, .27),
}


def arrangement():
    source, _, _, _, _ = score_parts(SPEC, 2)
    parts = {ch:dict(name=name, program=program, pan=round(pan*127), volume=100, notes=[])
             for ch, (name, program, pan, _) in TRACKS.items()}
    def degree(step):
        return 67 + 12*(step//7) + (0,2,4,5,7,9,11)[step%7]

    for when, length, key, velocity in source[1]["notes"]:
        beat = round(when - .12, 5)
        bar = int(beat//4)
        lead = 1 if 16 <= bar < 24 or bar >= 32 else 0
        if lead == 1:
            length *= 1.14
            key -= 12
        parts[lead]["notes"].append((beat, length, key, min(123, velocity+7)))

    for bar in range(BARS):
        root = SPEC[-1][bar%8]
        next_root = SPEC[-1][(bar+1)%8]
        finale = bar >= 28
        def play(ch, offset, length, key, velocity):
            parts[ch]["notes"].append((4*bar+offset,length,key,velocity))

        bass = 36 + (degree(root)-36)%12
        fifth = bass + 7 if bass < 42 else bass - 5
        chord = sorted(55 + (degree(root+i)-55)%12 for i in (0,2,4))
        # Make space after each bass attack for the following chord punch.
        for off, key in ((0, bass), (2, fifth)):
            play(10, off, .70, key, 114 if off == 0 else 107)
            play(3, off, .78, key, 111)
            play(9, off, .55, 36, 117 if off == 0 else 111)
        if bar%2:
            play(3, 3.67, .26, 36+(degree(next_root)-1-36)%12, 88)

        # A short tutti at the opening, then emphatic offbeats every bar.
        punches = (0, 1, 3) if bar%8 == 0 else (1, 3)
        for off in punches:
            for i, key in enumerate(chord):
                play(4, off+.013*i, .23, key, 94+i*3)
                play(2, off, .35, key+12, 83+i*3)
                play(11, off, .48 if off == 3 else .38, key, 106-i*3)
            play(5, off, .38, 48+(degree(root+2)-48)%12, 101 if finale else 94)
        # Whoever is not carrying the melody answers it with the brass section.
        answer = 0 if 16 <= bar < 24 or bar >= 32 else 1
        for off, step in ((0,4),(1.67,2),(3,4)) if bar%2 == 0 else ((1,2),(2.67,4),(3.67,6)):
            key = degree(root+step) - (12 if answer == 1 else 0)
            play(answer, off, .40 if off else .50, key, 97)
        # Reeds weave around the tune. Mallets mark the answering phrase.
        for off, step in ((0,2),(2.67,4),(3.67,6)) if bar%2 == 0 else ((.67,4),(2,2),(3.67,1)):
            play(6, off, .46, degree(root+step)-12, 91)
        for off, step in ((0,4),(2.67,2)) if bar%2 == 0 else ((1.67,2),(3.67,4)):
            play(7, off, .35, degree(root+step)+12, 79)
        for off, step in ((0,0),(1.67,4)) if bar%2 == 0 else ((.67,2),(3,4)):
            play(8, off, .46, degree(root+step), 85)
        if finale or 24 <= bar < 28:
            play(8, 2.67, .37, degree(root+6), 89)
            play(11, 3.67, .23, chord[-1]+12, 91)
        for off in range(4):
            play(9, off, .27, 42, 87 if off%2 else 78)
            if off%2:
                play(9, off, .43, 38, 114 if off == 3 else 110)
                play(9, off+2/3, .18, 42, 64)
        if bar%8 == 0:
            play(9, 0, 1.8, 49, 106)
        if bar%4 == 3:
            for off, key in ((2.67,38), (3.33,48), (3.67,45)):
                play(9, off, .25, key, 94 if bar%8 == 3 else 105)
    return parts


@cache
def musette(key):
    """Three free-reed ranks, slightly detuned, with a short bellows attack."""
    t = np.arange(RATE, dtype=float)/RATE
    f = 440*2**((key-69)/12)
    signal = np.zeros_like(t)
    for cents, level in ((-8,.55),(0,1),(9,.62)):
        phase = 2*np.pi*f*2**(cents/1200)*t
        for h, weight in enumerate((1,.52,.20,.24,.16,.085,.11,.045),1):
            signal += level*weight*np.sin(h*phase+.19*h)
    return signal*(1-np.exp(-t/.009))*(.93+.07*np.cos(2*np.pi*4.8*t))


def render_parts(parts):
    banks = {
        0:{k+12:v for k,v in pitch_bank(SAMPLES/"Alto Sax").items()},
        1:pitch_bank(SAMPLES/"French Horns/French Horns_nA_sus_mf"),
        3:pitch_bank(SAMPLES/"Upright Jazz Bass", bass=True),
        10:pitch_bank(SAMPLES/"Tuba Solo/Tuba_stac_ff1"),
        5:pitch_bank(SAMPLES/"Trombones/Trombones_stac_ff1"),
        6:pitch_bank(SAMPLES/"Clarinet Solo/Clarinet-L_pA_sus_mf"),
        7:pitch_bank(SAMPLES/"Flute Solo/Flute_stac_mp1"),
    }
    zones = {
        2:[z for z in sampler_zones("Steinway Piano 2") if z[3].startswith("2.")],
        4:[z for z in sampler_zones("Classical Acoustic Guitar") if z[3] == "NYLON GUITAR"],
        8:sampler_zones("Vibraphone"),
        9:[z for z in sampler_zones("SoCal Kit") if ":HH:" not in z[3] or ":o1:" in z[3]],
    }
    rng = np.random.default_rng(321)
    for ch, part in parts.items():
        track = np.zeros(FRAMES, np.float32)
        for beat, length, key, vel in part["notes"]:
            if ch == 11:
                root, clip = key, musette(key)
            elif ch in zones:
                root, clip = take(zones[ch],key,vel)
            else:
                bank = banks[ch]
                root = min(bank,key=lambda k:abs(k-key))
                clip = sample(rng.choice(bank[root]))
            held = length*BEAT
            tail = {0:.055,1:.16,2:.26,3:.115,4:.075,5:.075,6:.09,7:.085,8:.42,9:.19,10:.09,11:.065}[ch]
            step = 2**((key-root)/12)
            n = min(round((held+tail)*RATE), int((len(clip)-1)/step))
            idx = np.arange(n)*step
            # Work on just this note's window, even when the recorded note is long.
            segment = clip[:int(idx[-1])+2]
            signal = np.interp(idx,np.arange(len(segment)),segment)
            t = np.arange(n)/RATE
            signal *= np.minimum(1,t/.002)*np.exp(-5*np.maximum(0,t-held)/tail)*(vel/100)**1.6
            start = max(0,round((beat*BEAT+rng.uniform(-.003,.004))*RATE))
            count = min(n,FRAMES-start)
            track[start:start+count] += signal[:count]
        _,_,pan,target = TRACKS[ch]
        active = abs(track)
        track *= target/np.quantile(active[active>.025*active.max()],.99)
        stereo = np.column_stack((track*np.cos(pan*np.pi/2),track*np.sin(pan*np.pi/2)))
        for delay, gain in ((.018,.10),(.041,.07),(.073,.04)):
            n = round(delay*RATE)
            stereo[n:] += stereo[:-n,::-1]*gain
        stereo[-200:] *= np.linspace(1,0,200)[:,None]
        yield ch, stereo


def render():
    DEST.mkdir(exist_ok=True, parents=True)
    parts = arrangement()
    midi(DEST/"Shovel Swing 12.mid",parts,BPM,4,BARS*4)
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        mix = np.zeros((FRAMES,2),np.float32)
        def write(path, data, *options):
            ffmpeg("-f","f32le","-ar",RATE,"-ac",2,"-i","-",*options,path,
                   data=data.astype("<f4").tobytes())
        for ch, stem in render_parts(parts):
            mix += stem
            np.save(folder/f"{ch}.npy",stem)
        write(folder/"master.wav",mix,"-c:a","pcm_f32le")
        level = loudness(folder/"master.wav")
        gain = 10**(min(-18-float(level["input_i"]),-1.8-float(level["input_tp"]))/20)
        write(DEST/"Shovel Swing 12.mp3",mix*gain,"-b:a","256k","-metadata","title=삽질 스윙 (12채널 뿡짝)")
        aaf = folder/"Shovel Swing 12 Horns.aaf"
        with aaf2.open(str(aaf),"w") as session:
            comp = session.create.CompositionMob("Shovel Swing 12 Horns - 144 BPM")
            comp.usage = "Usage_TopLevel"
            session.content.mobs.append(comp)
            for ch, (name, _, _, _) in TRACKS.items():
                path = folder/f"{ch}.wav"
                write(path,np.load(folder/f"{ch}.npy")*gain,"-ar",48000,"-c:a","pcm_s16le")
                master = session.create.MasterMob(name)
                session.content.mobs.append(master)
                source = master.import_audio_essence(str(path),48000)
                slot = comp.create_timeline_slot(48000)
                slot.name = name
                slot.segment = session.create.Sequence("sound")
                slot.segment.components.append(master.create_source_clip(source.slot_id))
        with zipfile.ZipFile(DEST/"Shovel Swing 12 AAF.zip","w",zipfile.ZIP_DEFLATED) as archive:
            archive.write(aaf,aaf.name)


if __name__ == "__main__":
    render()
