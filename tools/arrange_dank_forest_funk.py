"""Render the second game cue using the installed Mark Lettieri and 8-Bit Legends packs."""
import struct
from functools import cache

import numpy as np

from compose_dank_forest import BPM as CHIP_BPM, OUTPUT as ORIGINAL, PACK, arrange, read_loop
from render_polka_session import RATE, ffmpeg

BPM = 104
GUITARS = PACK.parent / "Mark Lettieri"
OUTPUT = ORIGINAL.with_name("dank-forest-funk.mp3")


def frame(beat):
    return round(beat * 60 / BPM * RATE)


def stretch(pcm, source_bpm, beats):
    # Extend both edges so the time stretcher has continuous audio to analyze.
    loop = np.tile(pcm, (3, 1))
    raw = ffmpeg("-f", "f32le", "-ar", RATE, "-ac", 2, "-i", "-",
                 "-af", f"rubberband=tempo={BPM/source_bpm}:transients=crisp:channels=together",
                 "-f", "f32le", "-", data=loop.astype("<f4").tobytes())
    result = np.frombuffer(raw, "<f4").reshape(-1, 2)
    return result[frame(beats):frame(beats)+frame(beats)]


@cache
def guitar(role, take):
    path = GUITARS / f"Funk Steady {role} {take:02}.caf"
    data = path.read_bytes()
    offset = 8
    while offset + 12 <= len(data):
        kind, size = struct.unpack_from(">4sq", data, offset)
        if kind == b"pakt":
            _, valid, priming, _ = struct.unpack_from(">qqii", data, offset+12)
            break
        offset += size+12
    else:
        raise ValueError(f"Missing CAF packet table in {path}")
    beats = 8 if role == "Rhythm" else 4
    if valid != RATE * beats // 2:
        raise ValueError(f"Unexpected 120 BPM performance length in {path}")
    raw = ffmpeg("-i",path,"-af",f"atrim=start_sample={priming}:end_sample={priming+valid},highpass=f=115",
                 "-ar",RATE,"-ac",2,"-f","f32le","-")
    audio = stretch(np.frombuffer(raw,"<f4").reshape(-1,2),120,beats)
    return audio / np.sqrt(np.mean(audio**2))


def render():
    # Preserve the composed chip response but move it behind the guitar in the breaks.
    chip = stretch(arrange(), CHIP_BPM, 96)
    groove = stretch(.92*read_loop("Bass") + .85*read_loop("Beat"), CHIP_BPM, 16)
    groove = np.tile(groove, (7, 1))[:len(chip)]
    focus = np.interp(np.arange(len(chip)), [frame(b) for b in
                      (0,14,16,21,23,31,32,46,48,61,64,77,80,92,95,96)],
                      (.72,.72,.30,.30,.8,.8,.29,.29,.12,.12,.82,.82,.45,.45,.72,.72))
    bed = groove + (chip-groove)*focus[:,None]
    mix = bed * (.105 / np.sqrt(np.mean(bed**2)))

    def add(source, start, offset, beats, level, balance):
        clip = source[frame(offset):frame(offset+beats)].copy()
        n = min(len(clip),len(mix)-frame(start))
        clip = clip[:n]
        edge = min(200,n//2)
        clip[:edge] *= np.linspace(0,1,edge)[:,None]
        clip[-edge:] *= np.linspace(1,0,edge)[:,None]
        mix[frame(start):frame(start)+n] += clip * level * np.array([1-balance,1+balance])

    rhythm = (1, 2, 1, 3, 2, 1)
    for section, take in enumerate(rhythm):
        start = section * 16
        chops = guitar("Rhythm", take)
        add(chops,start,0,8,.104,-.23)
        add(chops,start+8,0,6 if section in (2,5) else 8,.095,-.23)
        # Leave the theme exposed before bringing the answering guitar to the front.
        if section in (1,2,3,5):
            add(guitar("Lead",1+section%3),start+4,0,3.75,.14,.16)
        add(guitar("Lead",(1,2,3,2,1,3)[section]),start+12,0,
            3.5 if section==5 else 4,.145,.13)
        if section == 3:
            add(guitar("Lead",2),start+8,1,2,.12,.13)
    ramp = np.linspace(0,1,90)[:,None]
    mix[:90] *= ramp
    mix[-90:] *= ramp[::-1]
    ffmpeg("-f","f32le","-ar",RATE,"-ac",2,"-i","-",
           "-af","loudnorm=I=-17:TP=-1.8:LRA=9","-ar",RATE,"-c:a","libmp3lame","-b:a","256k",
           "-metadata","title=이끼숲의 발자국 (펑크 기타 믹스)",OUTPUT,data=mix.astype("<f4").tobytes())


if __name__ == "__main__":
    render()
