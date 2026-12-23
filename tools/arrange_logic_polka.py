"""Arrange the project's Mushroom Forest Polka as an editable SMF Type 1 ensemble."""
from compose_lemmings_bgm import ROOT, SCORES, midi, new_bar

DESTINATION = ROOT / "music/logic/13 - Mushroom Forest Polka.mid"
TITLE, BPM, TONIC, _, GROOVE, *_, THEME_A, THEME_B, ROOTS = SCORES[12]
BARS = 40


def pitch(degree):
    octaves, step = divmod(degree, 7)
    return TONIC + octaves * 12 + (0, 2, 4, 5, 7, 9, 11)[step]


def arrange():
    # Channel, track name, zero-based General MIDI program, level, stereo pan.
    instruments = [
        (0, "Clarinet", 71, 103, 54),
        (1, "Flute", 73, 94, 79),
        (2, "Accordion", 21, 78, 43),
        (3, "Marimba", 12, 84, 86),
        (4, "Upright Bass", 32, 100, 64),
        (9, "Tambourine", 0, 81, 72),
    ]
    parts = {
        ch: dict(name=name, program=program, volume=volume, pan=pan, notes=[])
        for ch, name, program, volume, pan in instruments
    }

    for bar in range(BARS):
        start = bar * 2
        root = ROOTS[bar % len(ROOTS)]
        chord = [root, root + 2, root + 4]
        theme = THEME_B if 16 <= bar < 24 else THEME_A
        flute_leads = 16 <= bar < 24
        quiet = 24 <= bar < 28
        tutti = bar >= 32

        def play(channel, beat, duration, key, velocity):
            parts[channel]["notes"].append((start + beat, duration, key, velocity))

        # Read the same theme events used to write the original soundtrack.
        def take_theme(channel, when, duration, key, velocity):
            if channel == 1:
                play(1 if flute_leads else 0, when - start, duration, key,
                     velocity - (10 if quiet else 0))

        new_bar(GROOVE, bar, chord, theme,
                lambda degree, octave=0: pitch(degree) + 12 * octave, take_theme)

        # The other woodwind answers at phrase ends, leaving the first statement bare.
        if bar >= 8 and bar % 4 == 3 and bar < BARS - 1:
            reply = 0 if flute_leads else 1
            register = 0 if flute_leads else 7
            for beat, step in [(1.25, root + 2), (1.75, root + 4)]:
                play(reply, beat, .21, pitch(step + register), 72)
        elif tutti and bar % 4 in (0, 2):
            play(1, 0, .84, pitch(root + 9), 64)

        # Short offbeat chords stay in a compact register above the walking bass.
        for beat in ([1.5] if quiet else [.5, 1.5]):
            for step in chord:
                key = pitch(step) - (12 if pitch(step) >= 72 else 0)
                play(2, beat, .19 if tutti else .25, key, 72 if beat == .5 else 64)

        play(4, 0, .66 if quiet else .42, pitch(root) - 24, 92)
        if not quiet:
            play(4, 1, .37, pitch(root + 4) - 24, 80)

        # Marimba joins on the second phrase, with a rising pickup before each repeat.
        if bar >= 8 and not quiet and bar < BARS - 1:
            for beat, degree in [(0.75, root + 2), (1.25, root + 4)]:
                play(3, beat, .21, pitch(degree), 69)
            if bar % 4 == 3:
                play(3, 1.75, .19, pitch(root + 7), 76)
        if bar >= 4 and not quiet:
            play(9, 1, .12, 54, 77 if tutti else 65)
            if bar % 4 == 3 and bar < BARS - 1:
                play(9, 1.75, .09, 54, 53)
        if bar == BARS - 1:
            play(1, 1, .85, pitch(7), 71)
            play(3, 1, .70, pitch(4), 67)
    return parts


if __name__ == "__main__":
    DESTINATION.parent.mkdir(exist_ok=True, parents=True)
    midi(DESTINATION, arrange(), BPM, 2, BARS * 2)
