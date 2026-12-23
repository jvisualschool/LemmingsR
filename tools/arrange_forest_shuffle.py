"""Render the polka themes as a small shuffle band using local Logic sample banks.

Requires NumPy, pyaaf2, FFmpeg, the Vintage Strat and SoCal Kit Logic content,
and the GarageBand Fingerstyle Electric Bass. Only the performed music is exported.
"""
import math
import struct
import tempfile
from functools import cache
from pathlib import Path

import aaf2
import numpy as np

from arrange_logic_polka import ROOTS, THEME_A, THEME_B, pitch
from compose_lemmings_bgm import ROOT, midi
from render_lemmings_bgm import loudness
from render_polka_session import RATE, SAMPLES, ffmpeg, sample

LIBRARY = Path.home() / "Music/Logic Pro Library.bundle"
DEST = ROOT / "music/logic/Forest Shuffle"
BPM = 108
BEAT = 60 / BPM
BARS = 25
FRAMES = round((4 * BARS * BEAT + .8) * RATE)
TRACKS = {
    0: ("Lead Guitar (리드 기타)", 27, .46, .29),
    1: ("Rhythm Guitar (리듬 기타)", 27, .23, .145),
    2: ("Finger Bass (핑거 베이스)", 33, .50, .31),
    3: ("Tonewheel Organ (톤휠 오르간)", 16, .73, .095),
    9: ("SoCal Drums (드럼)", 0, .52, .34),
}


def score():
    parts = {ch: dict(name=name, program=program, pan=round(pan*127),
                      volume=100, notes=[]) for ch, (name, program, pan, _) in TRACKS.items()}
    for bar in range(BARS):
        root = ROOTS[bar % 8] if bar < 24 else 0
        bass = pitch(root) - 24
        chord = [pitch(root + step) for step in (0, 2, 4)]
        chord = sorted(key - 12 if key > 71 else key for key in chord)

        def play(ch, offset, length, key, vel):
            parts[ch]["notes"].append((4*bar + offset, length, key, vel))

        if bar == 24:
            play(0, 0, 2.8, pitch(0), 99)
            play(2, 0, 2.6, bass, 92)
            for i, key in enumerate(chord):
                play(1, .014*i, 2.2, key-12, 78)
                play(3, 0, 2.7, key, 68)
            for key in (36, 49):
                play(9, 0, 2.8, key, 86)
            continue

        theme = THEME_B if 12 <= bar < 16 else THEME_A
        phrase = [pitch(theme[(bar % 4 * 4 + i) % len(theme)]) for i in range(4)]
        patterns = (
            [(0, .92), (1.64, .29), (2, .42), (2.65, .87)],
            [(.64, .27), (1, 1.30), (2.66, .26), (3, .73)],
            [(0, 1.44), (1.66, .27), (2, .6), (3.64, .27)],
            [(0, .43), (.65, .27), (1, 1.65)],
        )
        for i, (off, length) in enumerate(patterns[bar % 4]):
            play(0, off, length, phrase[i], (101, 80, 88, 93)[i])
        if 16 <= bar < 24 and bar % 2:
            # A higher answer in the space after the third statement.
            for off, step in [(2.80, 4), (3.33, 5), (3.67, 7)]:
                if bar % 4 == 3:
                    play(0, off, .24, pitch(root + step), 83)

        play(2, 0, 1.27 if bar % 2 else .84, bass, 97)
        play(2, 2, .67, bass + (7 if bar % 2 else 12), 85)
        if bar % 2 or bar >= 4:
            play(2, 3.02, .43, bass + (5 if bar % 2 else 7), 78)
            play(2, 3.66, .27, pitch(ROOTS[(bar+1) % 8])-25, 73)
        if bar < 4:
            continue

        for off in ([.65, 2.67] if bar < 12 else [.65, 1.68, 2.66, 3.68]):
            for i, key in enumerate(chord[1:]):
                play(1, off + i*.017, .22 if off < 3 else .14, key-12, 72+i*6)
        for i, key in enumerate(chord):
            play(3, .04 + i*.015, 2.65 if bar % 2 else 3.45, key, 70)
        if bar % 4 == 3:
            play(3, 3.12, .49, chord[-1]+2, 66)

        for off, key, vel in [(0, 36, 96), (1.025, 38, 91), (2, 36, 85), (3.025, 38, 98)]:
            play(9, off, .64, key, vel)
        for beat in range(4):
            cymbal = 51 if 16 <= bar < 23 else 42
            play(9, beat+.012, .48, cymbal, 74 if beat % 2 else 85)
            if beat % 2 == 0 or bar >= 8:
                play(9, beat+.666, .21, cymbal, 54)
        if bar in (7, 11, 15, 23):
            for off, key, vel in [(2.66, 38, 52), (3.36, 47, 78), (3.69, 43, 88)]:
                play(9, off, .60, key, vel)
        if bar in (4, 12, 16):
            play(9, .008, 2.5, 49, 80)
    return parts


def sampler_zones(instrument):
    """Read the sample ranges and group names from the installed EXS instrument."""
    data = next((LIBRARY / "Plug-In Settings/Sampler").rglob(instrument+".exs")).read_bytes()
    groups, samples, zones = [], [], []
    pos = 0
    while pos < len(data):
        signature, size = struct.unpack_from("<II", data, pos)
        name = data[pos+20:pos+84].split(b"\0")[0].decode(errors="replace").strip()
        body = data[pos+84:pos+84+size]
        pos += 84 + size
        kind = signature >> 24
        if kind == 0x42:
            groups.append(name)
        elif kind == 0x43:
            samples.append(name)
        elif kind == 0x41:
            start, end = struct.unpack_from("<II", body, 12)
            group, file_id = struct.unpack_from("<II", body, 88)
            zones.append((body[1], body[9], body[10], group, file_id, start, end))
    return [(key, low, high, groups[g], samples[f], a, b)
            for key, low, high, g, f, a, b in zones]


@cache
def bank_audio(name):
    path = next((LIBRARY / "Samples").rglob(name))
    raw = ffmpeg("-i",path,"-ar",RATE,"-ac",1,"-f","f32le","-")
    return np.frombuffer(raw, dtype="<f4")


def take(zones, key, velocity):
    def distance(zone):
        root, low, high = zone[:3]
        return (abs(root-key), max(low-velocity, velocity-high, 0))
    root, _, _, _, name, start, end = min(zones, key=distance)
    return root, bank_audio(name)[start:end]


def bass_bank():
    folder = SAMPLES / "Fingerstyle Electric Bass"
    notes = {}
    for p in folder.glob("IBFILA1*X05.aif"):
        note, octave = p.stem[7:9]
        notes[(int(octave)+1)*12+"C D EF G A B".index(note)] = p
    return notes


def played_samples(parts):
    guitar = sampler_zones("Vintage Strat")
    leads = [z for z in guitar if z[3] in ("1 E_Main", "2 B_Main", "3 G_Main")]
    rhythm = [z for z in guitar if z[3] == "GB_Main"]
    kit = [z for z in sampler_zones("SoCal Kit") if ":HH:" not in z[3] or ":o1:" in z[3]]
    bass = bass_bank()
    rng = np.random.default_rng(315)
    for ch, events in parts.items():
        track = np.zeros(FRAMES, dtype=np.float32)
        for index, (beat, beats, key, vel) in enumerate(events["notes"]):
            held = beats * BEAT
            tail = .10 if ch != 3 else .19
            time = np.arange(round((held + tail)*RATE)) / RATE
            if ch == 3:
                frequency = 440*2**((key-69)/12)
                phase = 2*np.pi*frequency*time
                rotor = 1+.105*np.sin(2*np.pi*1.35*(beat*BEAT + time))
                signal = (.69*np.sin(phase) + .28*np.sin(2*phase) +
                          .16*np.sin(3*phase) + .08*np.sin(4*phase))*rotor
                signal *= 1-np.exp(-time/.040)
            else:
                if ch == 2:
                    root = min(bass, key=lambda p: abs(p-key))
                    wave = sample(bass[root])
                else:
                    zones = {0:leads, 1:rhythm, 9:kit}[ch]
                    root, wave = take(zones, key, vel)
                semitones = np.full(len(time), float(key-root))
                if ch == 0:
                    if index % 4 == 0:
                        semitones -= 1.45*np.exp(-time/.038)
                    if beats > .7:
                        semitones += .15*np.sin(time*2*np.pi*5.1)*np.clip((time-.2)*3,0,1)
                position = np.cumsum(2**(semitones/12))-1
                signal = np.interp(position, np.arange(len(wave)), wave, right=0)
                # Keep the string attack forward with mild amplifier saturation.
                if ch in (0, 1):
                    signal = np.tanh(signal*3.5)
            signal *= np.exp(-5*np.maximum(time-held, 0)/tail) * (vel/100)**1.5
            signal *= np.minimum(1, time/.0015)
            start = max(0, round((beat*BEAT+rng.uniform(-.004,.004))*RATE))
            size = min(len(signal), len(track)-start)
            track[start:start+size] += signal[:size]
        _, _, pan, level = TRACKS[ch]
        active = np.abs(track)
        scale = np.quantile(active[active > .02*active.max()], .985)
        stereo = np.column_stack((track*math.cos(pan*math.pi/2), track*math.sin(pan*math.pi/2)))
        stereo *= level/scale
        if ch in (0, 1, 3, 9):
            for delay, gain in ((.032,.105), (.064,.06), (.148,.10 if ch == 0 else .022)):
                n = round(RATE*delay)
                stereo[n:] += gain * stereo[:-n,::-1]
        yield ch, stereo


def render():
    DEST.mkdir(parents=True, exist_ok=True)
    parts = score()
    midi(DEST / "Forest Shuffle.mid", parts, BPM, 4, BARS*4)
    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory)
        mix = np.zeros((FRAMES, 2), dtype=np.float32)
        for ch, audio in played_samples(parts):
            np.save(folder/f"{ch}.npy", audio)
            mix += audio
        def export(path, audio, *options):
            ffmpeg("-f","f32le","-ar",RATE,"-ac",2,"-i","-",*options,path,
                   data=audio.astype("<f4").tobytes())
        export(folder/"mix.wav", mix, "-c:a","pcm_f32le")
        levels = loudness(folder/"mix.wav")
        gain = 10**(min(-16-float(levels["input_i"]), -1.5-float(levels["input_tp"]))/20)
        export(DEST/"Forest Shuffle.mp3", mix*gain, "-c:a","libmp3lame","-b:a","256k")
        with aaf2.open(str(DEST/"Forest Shuffle.aaf"), "w") as session:
            comp = session.create.CompositionMob("Forest Shuffle - 108 BPM")
            comp.usage = "Usage_TopLevel"
            session.content.mobs.append(comp)
            for ch, (name, _, _, _) in TRACKS.items():
                path = folder/f"{ch}.wav"
                export(path, np.load(folder/f"{ch}.npy")*gain, "-ar",48000,"-c:a","pcm_s16le")
                master = session.create.MasterMob(name)
                session.content.mobs.append(master)
                source = master.import_audio_essence(str(path), 48000)
                slot = comp.create_timeline_slot(48000)
                slot.name = name
                slot.segment = session.create.Sequence("sound")
                slot.segment.components.append(master.create_source_clip(source.slot_id))


if __name__ == "__main__":
    render()
