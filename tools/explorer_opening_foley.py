"""Render the opening-stage shovel, exit cheer, door, fatal-fall and umbrella effects."""
import argparse
from pathlib import Path
import subprocess
import wave

import numpy as np

RATE = 48000


def time(seconds):
    return np.arange(round(seconds * RATE)) / RATE


def textured_noise(rng, seconds, low, high):
    t = time(seconds)
    freqs = np.fft.rfftfreq(t.size, 1 / RATE)
    response = (1 + (low / np.maximum(freqs, 1)) ** 6) ** -.5
    response *= (1 + (freqs / high) ** 8) ** -.5
    texture = np.fft.irfft(np.fft.rfft(rng.normal(size=t.size)) * response, n=t.size)
    return texture / np.sqrt(np.mean(texture ** 2))


def shovel():
    rng = np.random.default_rng(601)
    mix = np.zeros_like(time(.32))

    def earth(at, seconds, low, high, attack, decay, volume):
        start = round(at * RATE)
        t = time(seconds)
        envelope = np.minimum(1, t / attack) * np.exp(-t / decay)
        sound = textured_noise(rng, seconds, low, high) * envelope * volume
        mix[start:start + len(sound)] += sound

    # Short low-mid compression and a broad scrape share the first contact.
    earth(.001, .17, 92, 345, .010, .043, .55)
    earth(.007, .16, 285, 1550, .021, .075, .58)
    earth(.031, .20, 510, 2320, .027, .060, .34)
    earth(.064, .18, 140, 540, .018, .050, .28)

    for at, weight in ((.08, .22), (.123, .16), (.157, .14), (.191, .11), (.23, .07), (.268, .034)):
        seconds = min(.32-at, rng.uniform(.020, .037))
        earth(at, seconds, 175, rng.uniform(760, 1840), .0035, .013, weight)
    return mix


def cheer():
    rng = np.random.default_rng(615)
    mix = np.zeros_like(time(.48))

    def syllable(at, seconds, melody, formants, attack, release, volume):
        t = time(seconds)
        progress = t / seconds
        f0 = np.interp(progress, (0, .25, .63, 1), melody)
        f0 *= 1 + .007 * np.sin(2 * np.pi * 6.5 * t)
        phase = 2 * np.pi * np.cumsum(f0) / RATE
        vocal = np.zeros_like(t)
        for harmonic in range(1, 17):
            hz = harmonic * f0
            spectrum = np.zeros_like(t)
            for first, last, width, strength in formants:
                center = first + (last-first) * np.minimum(progress/.28, 1)
                spectrum += strength * np.exp(-.5 * ((hz - center) / width) ** 2)
            vocal += spectrum * np.sin(harmonic * phase + .12 * harmonic) / harmonic ** .66
        edge = np.minimum(1, t/attack) * np.minimum(1, (seconds-t)/release)
        start = round(at * RATE)
        mix[start:start+t.size] += (vocal + .067 * textured_noise(rng, seconds, 650, 2300)) * edge * volume

    # Korean 야 is a very short palatal glide into an open vowel.
    syllable(.006, .178, (302, 386, 440, 385),
             ((340, 820, 220, 1.0), (2310, 1420, 335, 1.06), (2910, 2730, 440, .46)),
             .014, .035, .76)
    # A brief breath releases into the rounded 호 vowel.
    aspiration = time(.049)
    start = round(.173 * RATE)
    mix[start:start + aspiration.size] += textured_noise(rng, .049, 520, 2350) * (
        np.sin(np.pi * aspiration / .049) ** 1.35
    ) * .16
    syllable(.205, .244, (373, 473, 416, 302),
             ((493, 458, 180, .91), (1160, 990, 255, 1.04), (2680, 2520, 450, .23)),
             .012, .072, 1.0)
    for delay, gain in ((.013, .04), (.026, .025)):
        frames = round(delay * RATE)
        mix[frames:] += mix[:-frames] * gain
    return mix


def decode_mp3(filename):
    source = Path(__file__).resolve().parents[1] / 'assets/sfx-logic/sources' / filename
    pcm = subprocess.check_output([
        'ffmpeg', '-v', 'error', '-i', str(source), '-ac', '1',
        '-ar', str(RATE), '-f', 'f32le', '-',
    ])
    return np.frombuffer(pcm, dtype='<f4')


def fatal_fall():
    audio = decode_mp3('scream_fall_thud_sfx.mp3')
    voice_end = round(2.46 * RATE)  # Quiet boundary just before the impact.
    voice_length = voice_end * 2 // 3
    pcm = subprocess.check_output([
        'ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(RATE), '-ac', '1', '-i', '-',
        '-af', 'rubberband=tempo=1.5:pitch=1.25:formant=shifted:pitchq=quality',
        '-f', 'f32le', '-',
    ], input=audio[:voice_end].tobytes())
    voice = np.frombuffer(pcm, dtype='<f4')[:voice_length]
    voice = np.pad(voice, (0, voice_length - len(voice)))
    impact = audio[voice_end:]
    # Keep the original impact peak as the reference for the combined clip.
    voice *= min(1, .94 * np.max(np.abs(impact)) / np.max(np.abs(voice)))
    return np.concatenate((voice, impact)).astype(np.float64)


def umbrella_thrust(opening_level):
    rng = np.random.default_rng(649 if opening_level else 647)
    duration = 1.2
    t = time(duration)

    # Combustion rises quickly, holds pressure, and backs off toward touchdown.
    pressure = np.interp(t, (0, .018, .060, .23, .68, .86, 1.02, duration),
                        (0, .32, 1, .91, .81, .60, .26, 0))
    low = textured_noise(rng, duration, 46, 195)
    body = textured_noise(rng, duration, 126, 620)
    jet = textured_noise(rng, duration, 490, 2550)
    hiss = textured_noise(rng, duration, 1740, 5100)
    flutter = 1 + .17 * np.sin(2 * np.pi * (23*t - 3*t*t))
    flutter += .085 * np.sin(2 * np.pi * (49*t + 2*t*t) + .8)
    wash = np.exp(-.5 * ((t - .67) / .20) ** 2)

    # A low valve hit and a brighter puff mark the instant the jet engages.
    ignition_edge = np.minimum(1, t/.009) * np.exp(-t/.053)
    ignition_pitch = 55 + 58 * np.exp(-t/.037)
    ignition_phase = 2 * np.pi * np.cumsum(ignition_pitch) / RATE
    ignition = ignition_edge * (.46 * np.sin(ignition_phase) + .24 * jet + .34 * low)
    rumble = .31 if opening_level else .27
    flow = pressure * ((rumble * low + .32 * body) * flutter + .25 * jet + .064 * hiss)
    return np.tanh(1.1 * (ignition + flow + .16 * pressure * wash * body))


def save(path, audio, peak_dbfs, fade_seconds=.012):
    audio = audio.copy()
    fade = round(fade_seconds * RATE)
    if fade:
        audio[-fade:] *= np.linspace(1, 0, fade)
    audio *= 10 ** (peak_dbfs / 20) / np.max(np.abs(audio))
    pcm = np.rint(audio * 8388607).astype('<i4').view(np.uint8).reshape(-1, 4)
    with wave.open(str(path), 'wb') as wav:
        wav.setparams((1, 3, RATE, len(audio), 'NONE', 'not compressed'))
        wav.writeframes(pcm[:, :3].tobytes())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--shared-sfx', type=Path)
    args = parser.parse_args()
    output = args.output
    output.mkdir(parents=True, exist_ok=True)
    save(output / 'sfx_dig_soil_logic_01.wav', shovel(), -6.6)
    save(output / 'sfx_exit_cheer_logic_01.wav', cheer(), -8.5)
    save(output / 'sfx_fatal_fall_logic_01.wav', fatal_fall(), -2.0, fade_seconds=0)
    hatch = decode_mp3('audio-1795528093358.mp3').astype(np.float64)
    save(output / 'sfx_hatch_open_logic_01.wav', hatch, -6.5, fade_seconds=0)
    save(output / 'sfx_umbrella_thrust_logic_01.wav', umbrella_thrust(True), -3.2)
    if args.shared_sfx:
        args.shared_sfx.mkdir(parents=True, exist_ok=True)
        save(args.shared_sfx / 'sfx_umbrella_thrust_01.wav', umbrella_thrust(False), -3.4)


if __name__ == '__main__':
    main()
