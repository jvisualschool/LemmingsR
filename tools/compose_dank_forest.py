"""Arrange three installed 8-Bit Legends loops into the game's second cue."""
import struct
from pathlib import Path

import numpy as np

from render_polka_session import RATE, ffmpeg
from render_lemmings_bgm import ROOT

PACK = Path.home() / "Music/Logic Pro Library.bundle/Apple Loops/8-Bit Legends"
OUTPUT = ROOT / "music/logic/Dank Forest/dank-forest.mp3"
BPM = 92


def frame(beat):
    return round(beat * 60 / BPM * RATE)


def read_loop(role):
    path = PACK / f"Dank Forest {role} 01.caf"
    data = path.read_bytes()
    pos = 8
    while pos + 12 <= len(data):
        kind, size = struct.unpack_from(">4sq", data, pos)
        if kind == b"pakt":
            _, valid, priming, _ = struct.unpack_from(">qqii", data, pos + 12)
            break
        pos += 12 + size
    else:
        raise ValueError(f"Missing packet table in {path}")
    if valid != frame(16):
        raise ValueError(f"Unexpected four-bar length in {path}")
    raw = ffmpeg("-i", path, "-af", f"atrim=start_sample={priming}:end_sample={priming+valid}",
                 "-ac", 2, "-ar", RATE, "-f", "f32le", "-")
    return np.frombuffer(raw, "<f4").reshape(valid, 2)


def arrange():
    drums, bass, lead = (read_loop(role) for role in ("Beat", "Bass", "Lead"))
    mix = np.zeros((frame(96), 2), np.float32)

    def phrase(audio, dest, source, beats, gain):
        start, end = frame(dest), frame(dest + beats)
        n = end - start
        clip = audio[frame(source):frame(source) + n].copy()
        # Adjacent spans of 92 BPM can differ by a single rounded sample.
        ramp = min(64, len(clip)//2)
        clip[:ramp] *= np.linspace(0, 1, ramp)[:, None]
        clip[-ramp:] *= np.linspace(1, 0, ramp)[:, None]
        mix[start:start+len(clip)] += clip * gain

    # Cut one D from the lead itself. Its own waveform voices the new answer.
    tone = lead[frame(.10):frame(.32)]
    def answer(dest, notes):
        for off, semitones, beats, level in notes:
            n = frame(beats)
            pos = np.arange(n) * 2**(semitones/12)
            # Keep short notes inside the source and taper the release.
            pos = pos[pos < len(tone)-1]
            signal = np.column_stack([np.interp(pos, np.arange(len(tone)), c) for c in tone.T])
            envelope = np.minimum(1, np.arange(len(pos))/110) * np.exp(-np.arange(len(pos))/(RATE*.12))
            release = min(len(pos), 540)
            envelope[-release:] *= np.linspace(1, 0, release)
            signal *= envelope[:, None] * level
            start = frame(dest+off)
            mix[start:start+len(pos)] += signal

    call = [(0,-12,.26,.95),(.75,-5,.23,.81),(1.5,-2,.20,.77),
            (2,-5,.32,.96),(3,-9,.23,.83),(3.5,-12,.27,.96)]
    reply = [(0,-7,.32,.91),(.5,-5,.20,.74),(1.25,-2,.20,.83),
             (2,0,.19,.97),(2.75,-5,.20,.78),(3.5,-12,.29,.92)]
    for section in range(6):
        start = section*16
        # Full theme, two answering phrases, bass break, high return, turnaround.
        phrase(bass, start, 0, 16, (.83,.85,.86,.92,.85,.86)[section])
        phrase(drums, start, 0, 14 if section in (2, 5) else 16,
               .70 if section == 3 else .91)
        if section in (2, 5):
            for i, src in enumerate((14, 14.5, 15, 15.25)):
                phrase(drums, start+14+i*.5, src, .34, .75+i*.055)
        if section in (0, 4):
            phrase(lead, start, 0, 16, .92)
            answer(start+6, call[:3])
        elif section == 3:
            answer(start+4, call)
            answer(start+12, reply)
        else:
            phrase(lead, start, 8 if section == 2 else 0, 4, .88)
            answer(start+4, call if section == 1 else reply)
            phrase(lead, start+8, 0 if section == 2 else 8, 4, .87)
            answer(start+12, reply if section == 1 else call)
    return mix


if __name__ == "__main__":
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    pcm = arrange()
    ffmpeg("-f","f32le","-ar",RATE,"-ac",2,"-i","-",
           "-af","loudnorm=I=-17:TP=-1.8:LRA=9","-ar",RATE,
           "-c:a","libmp3lame","-b:a","256k","-metadata","title=이끼숲의 발자국",
           OUTPUT, data=pcm.tobytes())
