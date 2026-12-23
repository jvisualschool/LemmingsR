"""Render the second guitar arrangement. Requires local Logic Blues Garage loops."""
import tempfile
import struct
from functools import cache
from pathlib import Path

import numpy as np

from arrange_forest_shuffle import LIBRARY, sampler_zones, take
from arrange_logic_polka import THEME_A, pitch
from render_polka_session import RATE, ffmpeg
from render_lemmings_bgm import ROOT, loudness

BPM = 110
BEAT = 60 / BPM
LOOPS = LIBRARY / "Apple Loops/z_Legacy"
BAND = LOOPS / "11 Blues Garage"
DRUM = LOOPS / "Jam Pack Rhythm Section/60s Shuffle Drumset 01.caf"
DEST = ROOT / "music/logic/Forest Shuffle/Forest Band.mp3"


def frame(beat):
    return round(beat * BEAT * RATE)


@cache
def performance(path):
    # AAC-in-CAF retains encoder priming. Apply the valid range from its packet table.
    data = path.read_bytes()
    pos = 8
    filters = []
    while pos + 12 <= len(data):
        kind, size = struct.unpack_from(">4sq", data, pos)
        if kind == b"pakt":
            _, valid, priming, _ = struct.unpack_from(">qqii", data, pos+12)
            filters.append(f"atrim=start_sample={priming}:end_sample={priming+valid}")
            break
        pos += 12+size
    if path == DRUM:
        filters.append(f"atempo={BPM/125}")
    options = ["-af", ",".join(filters)] if filters else []
    raw = ffmpeg("-i", path, *options, "-ac", 2, "-ar", RATE, "-f", "f32le", "-")
    return np.frombuffer(raw, "<f4").reshape(-1, 2)


def lay(track, offset, signal, gain):
    signal = signal.copy()
    edge = min(len(signal)//2, 220)
    signal[:edge] *= np.linspace(0, 1, edge)[:, None]
    signal[-edge:] *= np.linspace(1, 0, edge)[:, None]
    start = frame(offset)
    track[start:start+len(signal)] += gain * signal


def render():
    # The last two bars leave room for a tagged cadence and its amp decay.
    tracks = [np.zeros((frame(90), 2), np.float32) for _ in range(4)]
    lead, rhythm, bass, kit = tracks
    def phrase(track, instrument, version, dest, source, beats, gain):
        path = BAND / f"Southern Jam {instrument} {version:02}.caf"
        lay(track, dest, performance(path)[frame(source):frame(source+beats)], gain)

    for section in range(5):
        at = section * 16
        version = (1, 2, 1, 2, 1)[section]
        phrase(rhythm, "Rhythm Guitar", version, at, 0, 15 if section == 2 else 16, .74)
        phrase(bass, "Bass", version, at, 0, 15 if section == 2 else 16, .92)
        for half in (0, 8):
            count = 7 if section == 2 and half else 8
            lay(kit, at+half, performance(DRUM)[:frame(count)], .77)
        # Alternate a composed hook with recorded replies, leaving actual gaps.
        if section in (1, 3):
            phrase(lead, "Lead Guitar", 2 if section == 1 else 3, at+.01, 0, 7.8, .91)
        phrase(lead, "Lead Guitar", (1, 2, 3, 1, 3)[section], at+12, 12, 3.65, .89)

    zones = [z for z in sampler_zones("Vintage Strat") if z[3] in ("2 B_Main", "3 G_Main")]
    def pluck(beat, key, duration, scoop, level):
        root, wave = take(zones, key, 90)
        time = np.arange(frame(duration)) / RATE
        bend = -scoop*np.exp(-time/.085) + .12*np.sin(32*time)*np.clip((time-.24)*4, 0, 1)
        pos = np.maximum(0, np.cumsum(2**((key-root+bend)/12))-1)
        mono = np.interp(pos, np.arange(len(wave)), wave, right=0)
        mono *= np.minimum(1, (time[-1]-time)/.055)
        mono *= level / max(.01, np.max(abs(mono)))
        lay(lead, beat, np.column_stack((mono, mono*.85)), 1)
    for section in (0, 2, 4):
        for i, (off, length, bend) in enumerate(((.57,.35,.25),(1.03,1.22,0),
                    (3.45,.46,0),(4.06,1.64,.8),(7.58,.38,0),(8.14,1.9,1.4))):
            pluck(section*16+off, pitch(THEME_A[i])+2, length, bend, .65 if i in (1,3,5) else .41)
    phrase(rhythm, "Rhythm Guitar", 1, 80, 0, 4, .72)
    phrase(bass, "Bass", 1, 80, 0, 4, .85)
    lay(kit, 80, performance(DRUM)[:frame(4)], .73)
    for off, key, length in [(80.62,74,.38),(81.08,71,1.3),(83.55,69,.35),(84,67,3.6)]:
        pluck(off,key,length,.65,.67)
    for track, pan, echo in [(lead,.09,.12),(rhythm,-.23,.045),(bass,0,0),(kit,.04,.045)]:
        track *= [1-pan,1+pan]
        if echo:
            n = round(RATE*.125)
            track[n:] += track[:-n,::-1]*echo

    mix = sum(tracks)
    with tempfile.TemporaryDirectory() as work:
        wav = Path(work)/"mix.wav"
        ffmpeg("-f","f32le","-ar",RATE,"-ac",2,"-i","-","-c:a","pcm_f32le",wav,
               data=mix.astype("<f4").tobytes())
        levels = loudness(wav)
        gain = min(-16-float(levels["input_i"]), -1.5-float(levels["input_tp"]))
        ffmpeg("-i",wav,"-af",f"volume={gain}dB","-b:a","256k",DEST)
    print(loudness(DEST))


if __name__ == "__main__":
    render()
