"""Render the explorer's short voiced /ak/ from a glottal pulse and vowel formants."""
import math
import random
import wave
from pathlib import Path

RATE = 48000
OUTPUT = Path(__file__).resolve().parents[1] / 'crates/lemmings-game/sfx/sfx_fall_yelp_01.wav'


def render():
    noise = random.Random(298)
    samples = []
    phase = 0.0
    tau = math.tau
    for n in range(round(0.29 * RATE)):
        t = n / RATE
        # Pitch shoots up at impact, then breaks off against a closed /k/.
        pitch = 315 + 220 * (1 - math.exp(-t / .013)) * math.exp(-t / .17) - 250 * t
        phase += pitch / RATE
        vowel = 0.0
        for h in range(1, 24):
            hz = pitch * h
            resonances = sum(g / (1 + ((hz-f)/bw)**2) for f, bw, g in
                             [(910, 140, 1.1), (1510, 170, .8), (3150, 240, .38)])
            vowel += (0.055 + resonances) * math.sin(tau*h*phase) / h**.72
        attack = min(1, t/.009)
        closure = max(0, min(1, (.235-t)/.024))
        rasp = noise.uniform(-1, 1)
        voice = attack * closure * (vowel * (1 + .09*rasp) + .045*rasp)
        burst = .12 * rasp * math.exp(-max(0, t-.26)/.005) if t >= .26 else 0
        samples.append((voice + burst) * max(0,min(1,(.29-t)/.009)))
    scale = (2**23-1)*.86 / max(map(abs,samples))
    with wave.open(str(OUTPUT), 'wb') as wav:
        wav.setparams((1, 3, RATE, 0, 'NONE', 'not compressed'))
        wav.writeframes(b''.join(round(v*scale).to_bytes(3, 'little', signed=True) for v in samples))


if __name__ == '__main__':
    render()
