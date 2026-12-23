"""Author three short shovel impacts in packed earth, with no external samples."""
import math
import random
import wave
from pathlib import Path

RATE = 48000
DEST = Path(__file__).resolve().parents[1] / 'crates/lemmings-game/sfx'


def stroke(variant, duration, weight):
    rng = random.Random(3050 + variant)
    mix = [0.] * round(RATE * duration)

    def contact(at, freq, decay, strength, roughness):
        # Damped soil resonances excited by a blunt onset and irregular friction.
        start = round(at * RATE)
        low = grain = 0.
        for j in range(min(len(mix)-start, round(7*decay*RATE))):
            t = j/RATE
            noise = rng.uniform(-1, 1)
            low += .028*(noise-low)
            grain += .21*(noise-grain)
            phase = math.tau*freq*t
            attack = min(1., t/.0018)
            body = (.53*math.sin(phase) + .27*math.sin(phase*1.63) +
                    .17*math.sin(phase*2.82)) * math.exp(-1.7*t/decay)
            grit = (4*low + roughness*(grain-low)) * math.exp(-t/decay)
            mix[start+j] += strength*attack*(body+grit)

    # A single close, heavy bite. The higher, short wooden knock carries on small speakers.
    contact(0, weight, .055, 1., 1.35)
    contact(.007, weight*2.9, .025, .43, .67)
    for _ in range(11):
        contact(rng.uniform(.016,.077), rng.uniform(150,390), rng.uniform(.006,.016),
                rng.uniform(.10,.24), 1.6)
    # Broken clods tumble in uneven clusters, then settle; no continuous blade hiss.
    for at in (.088, .144, .211):
        base = at*rng.uniform(.89,1.09)
        for _ in range(rng.randint(4,7)):
            contact(base+rng.uniform(0,.029), rng.uniform(120,510),
                    rng.uniform(.005,.019), rng.uniform(.15,.32)*(1-at*2.4), 1.9)
    gain = .84 / max(map(abs, mix))
    return b''.join(round(s*gain*min(1,(len(mix)-1-i)/(RATE*.009))*(2**23-1))
                    .to_bytes(3,'little',signed=True) for i,s in enumerate(mix))


if __name__ == '__main__':
    for n,(seconds,weight) in enumerate(((.315,104),(.334,91),(.308,116)),1):
        with wave.open(str(DEST/f'sfx_dig_soil_{n:02}.wav'),'wb') as wav:
            wav.setparams((1,3,RATE,0,'NONE','not compressed'))
            wav.writeframes(stroke(n,seconds,weight))
