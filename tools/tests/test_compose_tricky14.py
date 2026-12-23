import unittest
from pathlib import Path

from tools.compose_tricky14 import BASS_PATTERN, SONG, WHISTLE_HOOK


class Tricky14CompositionTests(unittest.TestCase):
    def test_form_fits_the_game_music_duration_and_section_contract(self):
        self.assertEqual(SONG["stage"], "Tricky 14")
        self.assertEqual(SONG["title"], "황야의 대치")
        self.assertEqual(SONG["bpm"], 112)
        self.assertEqual(SONG["bars"], 42)
        self.assertTrue(SONG["loop"])
        self.assertEqual(SONG["fade_out"], 0)
        self.assertEqual(len(SONG["cuts"]), 6)
        self.assertEqual(SONG["cuts"][0], 0)
        self.assertEqual(SONG["cuts"][-1], SONG["bars"] - 2)
        self.assertEqual(SONG["cuts"], tuple(sorted(SONG["cuts"])))
        duration = SONG["bars"] * 4 * 60 / SONG["bpm"]
        self.assertEqual(duration, 90)

    def test_first_bar_has_immediate_lead_and_bass_attacks(self):
        self.assertEqual(WHISTLE_HOOK[0][0][0], 0)
        self.assertEqual(BASS_PATTERN[0][0], 0)
        self.assertTrue(all(0 <= note[0] < 4 for phrase in WHISTLE_HOOK for note in phrase))

    def test_palette_has_eight_melodic_roles_and_a_safe_drum_bank(self):
        self.assertEqual(len(SONG["tracks"]), 8)
        programs = {track[1] for track in SONG["tracks"]}
        self.assertTrue({78, 47, 14, 22}.issubset(programs))
        self.assertIn(SONG["kit"], {0, 8, 16, 24, 25, 40, 48})
        self.assertEqual(len({track[0] for track in SONG["tracks"]}), 8)
        patches = {track[5] for track in SONG["tracks"]}
        self.assertEqual(patches, {"strat_gtr", "finger_bass", "trumpets_stac", None})

    def test_delivery_links_match_the_mp3(self):
        root = Path(__file__).resolve().parents[2]
        filename = f"Tricky-14-{SONG['title']}.mp3"
        self.assertTrue((root / "music" / filename).is_file())
        for relative in ("레밍스_전체_120개_스테이지_BGM.md", "music/스테이지별 BGM 배정표.md",
                         "mydocs/reports/issue-345_tricky14_standoff.md"):
            self.assertIn(filename, (root / relative).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
