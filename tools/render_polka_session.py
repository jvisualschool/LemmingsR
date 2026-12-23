"""Print the polka using local Apple woodwinds/bass and MT-32 reeds, mallets and kit."""
import functools
import math
import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from arrange_logic_polka import BARS, BPM, arrange
from compose_lemmings_bgm import ROOT, midi
from render_lemmings_bgm import MUNT, ROM, loudness

RATE = 44100
FOLDER = ROOT / "music/logic/Polka Ensemble"
SAMPLES = Path("/Library/Application Support/GarageBand/Instrument Library/Sampler/Sampler Files")
BEAT = 60 / BPM
LENGTH = round((BARS * 2 * BEAT + 1.25) * RATE)


def ffmpeg(*args, data=None):
    return subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", *map(str, args)],
                          input=data, stdout=subprocess.PIPE, check=True).stdout


@functools.cache
def sample(path):
    raw = ffmpeg("-i", path, "-ar", RATE, "-ac", 1, "-f", "f32le", "-")
    wave = np.frombuffer(raw, dtype="<f4")
    attack = np.flatnonzero(abs(wave) > .003 * np.max(abs(wave)))[0]
    return wave[max(0, attack - 140):]


def pitch_bank(folder, bass=False):
    bank = {}
    for path in sorted(folder.iterdir()):
        match = re.search(r"([A-G])(#?)(\d)(?:X\d+|\.wav)$", path.name)
        if not match or bass and "LONS1" not in path.name:
            continue
        letter, sharp, octave = match.groups()
        key = (int(octave) + 1) * 12 + "C D EF G A B".index(letter) + bool(sharp)
        bank.setdefault(key, []).append(path)
    if not bank:
        raise ValueError(f"No playable pitches in {folder}")
    return bank


def acoustic(part, bank, position, rng, bass=False):
    result = np.zeros(LENGTH)
    for beat, duration, note, velocity in part["notes"]:
        root = min(bank, key=lambda value: abs(value - note))
        wave = sample(rng.choice(bank[root]))
        step = 2 ** ((note - root) / 12)
        held = duration * BEAT * (1.10 if bass else 1.18)
        tail = .16 if bass else .09
        times = np.arange(min(int((held + tail) * RATE), int((len(wave) - 1) / step)))
        signal = np.interp(times * step, np.arange(len(wave)), wave)
        envelope = np.exp(-4.6 * np.maximum(0, times / RATE - held) / tail)
        signal *= envelope * (velocity / 100) ** 1.6
        start = max(0, round((beat * BEAT + rng.uniform(-.004, .004)) * RATE))
        result[start:start + len(times)] += signal
    angle = math.pi * position / 2
    return np.column_stack((result * math.cos(angle), result * math.sin(angle)))


def synth(temp, name, channel, part, program):
    source, target = temp / (name + ".mid"), temp / (name + ".wav")
    midi(source, {channel:dict(part, program=program)}, BPM, 2, BARS * 2)
    subprocess.run([MUNT, "-m", ROM, "-i", "mt32_1_07", "-p", str(RATE), "-a", "2",
                    "-r", "1", "--output-sample-format=1", "-o", target, source],
                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=True)
    samples = np.frombuffer(ffmpeg("-i", target, "-ac", 2, "-ar", RATE, "-f", "f32le", "-"),
                            dtype="<f4").reshape(-1, 2)
    out = np.zeros((LENGTH, 2))
    count = min(len(out), len(samples))
    out[:count] = samples[:count]
    return out


def kit():
    notes = []
    for bar in range(BARS):
        for beat, key, velocity in ((0,36,91),(1,38,82),(.5,42,50),(1.5,42,59)):
            if 24 <= bar < 28 and key != 42:
                continue
            notes.append((2 * bar + beat, .09, key, velocity))
        if bar in (7, 15, 31, 38):
            for off, key, velocity in ((1.25,38,56),(1.5,45,65),(1.75,48,74)):
                notes.append((2 * bar + off, .10, key, velocity))
        if bar in (8, 16, 28, 32, 39):
            notes.append((2 * bar, .25, 49, 83))
    return dict(name="Polka Kit", pan=64, volume=108, notes=notes)


def wav(path, audio):
    ffmpeg("-f","f32le","-ar",RATE,"-ac",2,"-i","-","-c:a","pcm_s24le",path,
           data=audio.astype("<f4").tobytes())


def main():
    parts = arrange()
    rng = np.random.default_rng(310)
    FOLDER.mkdir(parents=True, exist_ok=True)
    stems = FOLDER / "Stems"
    stems.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        temp = Path(work)
        clar = pitch_bank(SAMPLES / "Clarinet Solo/Clarinet_stac_mp1")
        flute = pitch_bank(SAMPLES / "Flute Solo/Flute_stac_mp1")
        bass = pitch_bank(SAMPLES / "Upright Jazz Bass", bass=True)
        tracks = [
            ("01 Clarinet", acoustic(parts[0],clar,.40,rng), .24),
            ("02 Flute", acoustic(parts[1],flute,.64,rng), .22),
            ("03 Accordion", synth(temp,"Accordion",2,parts[2],15), .135),
            ("04 Marimba", synth(temp,"Marimba",3,parts[3],104), .17),
            ("05 Upright Bass", acoustic(parts[4],bass,.5,rng,True), .24),
            ("06 Tambourine", synth(temp,"Tambourine",9,parts[9],0), .075),
            ("07 Polka Kit", synth(temp,"Kit",9,kit(),0), .27),
        ]
        mix = np.zeros((LENGTH,2))
        for name, audio, target in tracks:
            peak = np.max(abs(audio))
            if peak < 1e-5:
                raise ValueError(f"Silent track: {name}")
            audio *= target / np.quantile(abs(audio[abs(audio) > .01*peak]), .992)
            # Short, asymmetric room reflections preserve the woodwinds' attacks.
            for delay, gain in ((.022,.085),(.039,.060),(.067,.035),(.103,.021)):
                n = round(delay*RATE)
                audio[n:] += audio[:-n,::-1] * gain
            mix += audio
        wav(temp / "mix.wav", mix)
        level = loudness(temp / "mix.wav")
        gain = 10 ** (min(-18-float(level["input_i"]), -1.5-float(level["input_tp"]))/20)
        for name, audio, _ in tracks:
            wav(stems / (name+".wav"), audio * gain)
        wav(temp / "master.wav", mix * gain)
        ffmpeg("-i",temp/"master.wav","-c:a","libmp3lame","-b:a","256k",
               FOLDER / "Mushroom Forest Polka.mp3")
        print(loudness(FOLDER / "Mushroom Forest Polka.mp3"))


if __name__ == "__main__":
    main()
