"""Build an eleven-part score, aligned audio stems and a loudness-matched master."""
import struct
import tempfile
import zipfile
from pathlib import Path

import numpy as np

from arrange_logic_polka import BARS, BPM, ROOTS, arrange, pitch
from compose_lemmings_bgm import midi
from render_polka_session import FOLDER, LENGTH, RATE, ffmpeg, kit, loudness, synth, wav

OUTPUT = FOLDER.parent / "Polka 11"
# MIDI channel, GM patch, MT-32 patch, stereo pan, relative mix level
VOICES = {
    "08 Pizzicato Strings": (5, 45, 51, 35, .092),
    "09 Bassoon": (6, 70, 86, 78, .12),
    "10 French Horn": (7, 60, 92, 45, .115),
    "11 Glockenspiel": (8, 9, 101, 86, .074),
}


def added_score():
    voices = {name: dict(name=name[3:], program=gm, pan=pan, volume=93, notes=[])
              for name, (_, gm, _, pan, _) in VOICES.items()}
    strings, bassoon, horn, bells = voices.values()
    for bar in range(BARS):
        root = ROOTS[bar % len(ROOTS)]

        def note(part, beat, length, degree, velocity):
            part["notes"].append((2 * bar + beat, length, pitch(degree), velocity))

        if 2 <= bar < 24 or 28 <= bar < 39:
            beats = (.5, 1.25, 1.75) if bar % 4 == 2 else (.5, 1.5)
            for index, beat in enumerate(beats):
                note(strings, beat, .18, root + (2, 4, 0)[index] - 7, 69 + 5 * index)
        if 16 <= bar < 24 or 28 <= bar < 36:
            if bar % 2 == 0:
                note(bassoon, .5, .62, root - 5, 80)
                note(bassoon, 1.5, .4, root - 3, 73)
            else:
                note(bassoon, 0, .76, root - 7, 78)
                if bar % 4 == 3:
                    note(bassoon, 1.25, .28, root - 6, 66)
                    note(bassoon, 1.65, .28, ROOTS[(bar+1) % 8] - 7, 72)
        if bar in (15, 23, 31):
            note(horn, 1.5, .45, root - 3, 72)
        if 32 <= bar < 40:
            note(horn, 0, 1.35 if bar % 2 == 0 else .72, root - 5, 84)
            if bar % 2 and bar < 39:
                note(horn, 1.25, .6, root - 3, 77)
        if bar in (7, 15, 23, 31, 35):
            note(bells, 1, .32, root + 9, 77)
            note(bells, 1.5, .38, root + 11, 67)
        if bar == 39:
            note(bells, 1, .85, 7, 82)
            note(strings, 1, .32, 0, 77)
    return voices


def render():
    OUTPUT.mkdir(exist_ok=True)
    original_path = FOLDER.parents[1] / "mt32-original/mp3/13.mp3"
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        with zipfile.ZipFile(FOLDER / "Logic Stems.zip") as base:
            paths = [Path(base.extract(name, tmp)) for name in sorted(base.namelist())]
        tracks = []
        for path in paths:
            raw = ffmpeg("-i",path,"-f","f32le","-")
            tracks.append((path.stem, np.frombuffer(raw, "<f4").reshape(LENGTH, 2)))
        parts = list(arrange().items()) + [(9, dict(kit(), program=0))]
        for name, part in added_score().items():
            channel, _, patch, _, level = VOICES[name]
            parts.append((channel, part))
            audio = synth(tmp, name, channel, part, patch)
            active = np.abs(audio)
            threshold = active.max() * .015
            audio *= level / np.quantile(active[active > threshold], .99)
            tracks.append((name, audio))
        # Preserve distinct SMF tracks for both percussionists on GM channel 10.
        chunks = []
        single = tmp / "part.mid"
        for channel, part in parts:
            midi(single, {channel:part}, BPM, 2, BARS * 2)
            data = single.read_bytes()
            split = 22 + int.from_bytes(data[18:22], "big")
            conductor = data[14:split]
            chunks.append(data[split:])
        score = OUTPUT / "Mushroom Forest Polka 11.mid"
        score.write_bytes(data[:10] + struct.pack(">H",len(chunks)+1) + data[12:14]
                          + conductor + b"".join(chunks))
        mix = sum(audio for _, audio in tracks)
        master = tmp / "master.wav"
        wav(master, mix)
        original = loudness(original_path)
        level = loudness(master)
        gain = 10 ** (min(float(original["input_i"]) - float(level["input_i"]),
                          -1.4 - float(level["input_tp"])) / 20)
        with zipfile.ZipFile(OUTPUT / "Logic 11 Stems.zip","w",zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for name, audio in tracks:
                path = tmp / (name + ".wav")
                wav(path, audio * gain)
                z.write(path, "Stems/" + path.name)
            z.write(score, score.name)
        wav(master, mix * gain)
        ffmpeg("-i",master,"-c:a","libmp3lame","-b:a","256k",OUTPUT/"Polka 11.mp3")

        # Four bars of the final ensemble, original then arrangement at the same downbeat.
        beat = 60 / BPM
        clips = []
        for path, lead_in in ((original_path, .04), (OUTPUT/"Polka 11.mp3", 0)):
            raw = ffmpeg("-i",path,"-ss",32*2*beat + lead_in,"-t",8*beat,
                         "-af","afade=t=in:d=0.008,afade=t=out:st=3.75:d=0.059",
                         "-ar",RATE,"-ac",2,"-f","f32le","-")
            clips.append(np.frombuffer(raw, "<f4").reshape(-1,2))
        excerpt = np.vstack((clips[0], np.zeros((RATE//4,2)), clips[1]))
        wav(tmp/"excerpt.wav", excerpt)
        ffmpeg("-i",tmp/"excerpt.wav","-c:a","libmp3lame","-b:a","224k",OUTPUT/"A-B.mp3")


if __name__ == "__main__":
    render()
