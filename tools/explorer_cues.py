"""Generate original arcade confirmations and the bass layer for the supplied blast."""
import math
import random
import wave
from pathlib import Path

RATE = 48000
DEST = Path(__file__).resolve().parents[1]/'crates/lemmings-game/sfx'


def tone(t, freq, duration):
    envelope = min(1, t/.004, (duration-t)/.018)
    phase = math.tau*freq*t
    return envelope*(.55*math.sin(phase)+.09*math.sin(3*phase))


def build():
    rng = random.Random(299)
    noise = 0
    for name, duration in [('bomb_beep', .115), ('skill_beep', .09), ('blast_body', .68)]:
        raw = bytearray()
        for i in range(round(RATE*duration)):
            t = i/RATE
            if name == 'blast_body':
                noise = .88*noise + .12*rng.uniform(-1, 1)
                phase = math.tau*(48*t + 5.3*(1-math.exp(-22*t)))
                v = min(1,t/.003)*(.74*math.exp(-7*t)*math.sin(phase)
                    + .23*math.exp(-12*t)*math.sin(2*phase) + noise*1.1*math.exp(-6*t))
                v *= .85*min(1,(duration-t)/.03)
            else:
                v = tone(t, 1300 if name == 'bomb_beep' else 1920, duration)
            raw.extend(round(v*(2**23-1)).to_bytes(3, 'little', signed=True))
        with wave.open(str(DEST/f'sfx_{name}_01.wav'), 'wb') as wav:
            wav.setparams((1, 3, RATE, 0, 'NONE', 'not compressed'))
            wav.writeframes(raw)


if __name__ == '__main__':
    build()
