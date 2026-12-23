"""Arrange the shipped island-reggae score for twelve players and export an embedded AAF."""
import tempfile
import zipfile
from functools import cache
from pathlib import Path

import aaf2
import numpy as np

from arrange_forest_shuffle import bass_bank, sampler_zones, take
from compose_lemmings_bgm import ROOT, SCORES, midi, score_parts
from render_lemmings_bgm import loudness
from render_polka_session import RATE, SAMPLES, ffmpeg, pitch_bank, sample

TITLE = 'Umbrella Sky Walk'
DEST = ROOT/'music/logic'/TITLE
SOURCE, BPM, METER, BARS, _ = score_parts(SCORES[2], 3)
BEAT = 60/BPM
FRAMES = round(BARS*METER*BEAT*RATE)
# MIDI instrument, pan (0..1), relative peak, release in seconds
VOICES = [
    ('Island Flute (플루트)', 73, .44, .23, .09),
    ('Steel Pan (스틸팬)', 114, .61, .22, .24),
    ('Skank Guitar (일렉트릭 기타)', 27, .22, .20, .06),
    ('Finger Bass (핑거 베이스)', 33, .50, .32, .12),
    ('Marimba (마림바)', 12, .69, .15, .17),
    ('Grand Piano (피아노)', 0, .37, .16, .18),
    ('French Horns (프렌치 호른)', 60, .59, .16, .15),
    ('Clarinet (클라리넷)', 71, .29, .15, .09),
    ('Nylon Guitar (나일론 기타)', 24, .76, .13, .11),
    ('Island Kit (드럼)', 0, .48, .30, .22),
    ('Vibraphone (비브라폰)', 11, .71, .12, .30),
    ('Tonewheel Organ (오르간)', 16, .31, .16, .07),
]


def arrangement():
    parts = {ch: dict(name=name, program=gm, pan=round(pan*127), volume=100, notes=[])
             for ch,(name,gm,pan,_,_) in enumerate(VOICES)}
    def note(ch, beat, length, key, vel):
        parts[ch]['notes'].append((round(beat,5), length, key, vel))

    # Copy actual melody, offbeats, bass syncopation and answering phrases.
    for source, target in ((1,0), (2,2), (3,3), (4,4)):
        for beat, length, key, vel in SOURCE[source]['notes']:
            beat = round(beat-.12,5)
            lead = 1 if source == 1 and 16 <= beat//4 < 24 else target
            note(lead,beat,length,key,vel+5)
    for bar in range(BARS):
        root = SCORES[2][-1][bar%8]
        def pitch(step):
            octaves, pos = divmod(root+step,7)
            return 62+12*octaves+(0,2,4,5,7,9,11)[pos]
        def hit(ch, off, length, step, vel, octave=0):
            note(ch,4*bar+off,length,pitch(step)+12*octave,vel)
        # A short opening chord complements the parts already playing beat one.
        if bar == 0:
            for ch, step in ((2,2),(5,0),(8,4),(11,2)):
                hit(ch,0,.25,step,86)
        for off in (.5, 1.5, 2.5, 3.5):
            for step in (2,4):
                hit(11,off,.23,step,76,-1)
            hit(8,off-.01,.17,4 if off<2 else 2,80)
        for off in (1,3):
            for step in (0,2,4):
                hit(5,off,.32,step,77,-1 if step==0 else 0)
        # One wind sustains a cushion while the other answers the pan or flute.
        hit(6,0,1.35,0 if bar%2==0 else 2,86,-1)
        hit(7,0,.44,2,81,-1)
        hit(7,2.75,.60,4 if bar%2 else 6,82,-1)
        partner = 0 if 16 <= bar < 24 else 1
        for off, step in ((0,4),(1.75,2),(3.25,6)) if bar%2==0 else ((.75,0),(3.5,4)):
            hit(partner,off,.39,step,85,1 if partner==0 else 0)
        for off, step in ((0,0),(2.75,4)) if bar%2==0 else ((1.25,2),(3.75,4)):
            hit(4,off,.22,step,82)
        hit(10,0 if bar%2==0 else 1.5,.65,4 if bar%2==0 else 2,77,1)
        for off in range(4):
            note(9,4*bar+off,.20,42,81)
            note(9,4*bar+off+.5,.12,42,64)
        for off,key,vel in ((0,36,103),(1,37,92),(2,36,115),(2,38,102),(3.5,37,84)):
            note(9,4*bar+off,.34,key,vel)
        if bar%8==0:
            note(9,4*bar,.95,49,86)
        if bar%8==7:
            for off,key in ((3.25,48),(3.75,45)):
                note(9,4*bar+off,.20,key,90)
    return parts


@cache
def tuned(key, pan_drum):
    t = np.arange(2*RATE)/RATE
    phase = 2*np.pi*440*2**((key-69)/12)*t
    if pan_drum:
        return sum(level*np.sin(mult*phase)*np.exp(-t/decay)
                   for mult,level,decay in ((1,1,.57),(2.007,.64,.29),(2.99,.34,.19),(4.12,.18,.075)))
    return (np.sin(phase)+.48*np.sin(2*phase)+.24*np.sin(3*phase)+.12*np.sin(4*phase))*(1+.05*np.sin(2*np.pi*4.6*t))


def stems(parts):
    banks = {0:pitch_bank(SAMPLES/'Flute Solo/Flute_LV_na_sus_mf'),
             3:{k:[v] for k,v in bass_bank().items()},
             6:pitch_bank(SAMPLES/'French Horns/French Horns_nA_sus_mf'),
             7:pitch_bank(SAMPLES/'Clarinet Solo/Clarinet_stac_mp1')}
    zones = {2:[z for z in sampler_zones('Vintage Strat') if z[3]=='GB_Main'],
             4:sampler_zones('African Marimba'),
             5:[z for z in sampler_zones('Steinway Piano 2') if z[3].startswith('2.')],
             8:[z for z in sampler_zones('Classical Acoustic Guitar') if z[3]=='NYLON GUITAR'],
             9:[z for z in sampler_zones('SoCal Kit') if ':HH:' not in z[3] or ':o1:' in z[3]],
             10:sampler_zones('Vibraphone')}
    for ch, part in parts.items():
        track = np.zeros(FRAMES, np.float32)
        _,_,pan,level,release = VOICES[ch]
        for beat, duration, key, velocity in part['notes']:
            if ch in banks:
                root = min(banks[ch],key=lambda k:abs(k-key))
                clip = sample(banks[ch][root][0])
            elif ch in zones:
                root,clip = take(zones[ch],key,velocity)
            else:
                root,clip = key,tuned(key,ch==1)
            ratio = 2**((key-root)/12)
            start = round(beat*BEAT*RATE)
            hold = duration*BEAT
            n = min(FRAMES-start,round((hold+release)*RATE),int((len(clip)-1)/ratio))
            t = np.arange(n)/RATE
            idx = np.arange(n)*ratio
            segment = clip[:int(idx[-1])+2]
            sound = np.interp(idx,np.arange(len(segment)),segment)
            envelope = np.minimum(1,t/.002)*np.exp(-5*np.maximum(0,t-hold)/release)
            track[start:start+n] += sound*envelope*(velocity/100)**1.6
        peak = abs(track)
        track *= level/np.quantile(peak[peak>.025*peak.max()],.99)
        stereo = np.column_stack((track*np.cos(pan*np.pi/2),track*np.sin(pan*np.pi/2)))
        for delay,gain in ((.019,.08),(.049,.05)):
            n = round(delay*RATE)
            stereo[n:] += gain*stereo[:-n,::-1]
        stereo[-256:] *= np.linspace(1,0,256)[:,None]
        yield ch,stereo


def render():
    DEST.mkdir(parents=True,exist_ok=True)
    parts = arrangement()
    midi(DEST/(TITLE+'.mid'),parts,BPM,METER,BARS*METER)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        mix = np.zeros((FRAMES,2),np.float32)
        for ch,stem in stems(parts):
            np.save(folder/f'{ch}.npy',stem)
            mix += stem
        def wav(path, data, rate):
            ffmpeg('-f','f32le','-ar',RATE,'-ac',2,'-i','-','-ar',rate,'-c:a','pcm_s16le',path,
                   data=data.astype('<f4').tobytes())
        # Measure the unclipped floating-point sum before scaling the stems.
        ffmpeg('-f','f32le','-ar',RATE,'-ac',2,'-i','-','-c:a','pcm_f32le',folder/'mix.wav',data=mix.tobytes())
        levels = loudness(folder/'mix.wav')
        gain = 10**(min(-18-float(levels['input_i']),-1.8-float(levels['input_tp']))/20)
        aaf = folder/(TITLE+'.aaf')
        with aaf2.open(str(aaf),'w') as session:
            comp = session.create.CompositionMob(TITLE+' - 94 BPM')
            comp.usage = 'Usage_TopLevel'
            session.content.mobs.append(comp)
            for ch,part in parts.items():
                path = folder/f'{ch}.wav'
                wav(path,np.load(folder/f'{ch}.npy')*gain,48000)
                master = session.create.MasterMob(part['name'])
                session.content.mobs.append(master)
                source = master.import_audio_essence(str(path),48000)
                slot = comp.create_timeline_slot(48000)
                slot.name = part['name']
                slot.segment = session.create.Sequence('sound')
                slot.segment.components.append(master.create_source_clip(source.slot_id))
        with zipfile.ZipFile(DEST/(TITLE+' AAF.zip'),'w',zipfile.ZIP_DEFLATED) as archive:
            archive.write(aaf,aaf.name)


if __name__ == '__main__':
    render()
