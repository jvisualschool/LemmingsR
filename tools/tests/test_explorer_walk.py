"""The new walk must preserve eight phases, alpha, mirroring and actor keys."""
import json
from pathlib import Path
import unittest

from tools.hd_assets import decode_png, read_pin

ROOT = Path(__file__).resolve().parents[2]


class ExplorerWalkTests(unittest.TestCase):
    def test_eight_transparent_frames_and_exact_direction_mirrors(self):
        manifest = json.loads((ROOT / 'assets/manifests/remaster_pack.json').read_text())
        atlas = manifest['atlases'][0]
        self.assertEqual(atlas['path'], 'assets/remaster/issue-257-explorer-walk.png')
        width, height, pixels = decode_png(read_pin(atlas, ROOT))
        self.assertEqual((width, height), (1024, 1024))
        hashes = set()
        for slot in (0, 2):
            rows = [f for f in manifest['frames'] if f['key'].get('actor', [-1])[0] == slot]
            self.assertEqual(sorted(r['key']['actor'][1] for r in rows), list(range(8)))
            for row in rows:
                index = row['key']['actor'][1]
                w, h, source = decode_png((ROOT / f'New캐릭터/Preview/MotionReview/after/Walking/{index:02d}.png').read_bytes())
                self.assertEqual((w, h), (256, 256))
                self.assertEqual(row['display'], [72, 72])
                self.assertEqual(row['anchor'], [36, 66])
                self.assertEqual(row['atlas'], 0)
                x, y, rw, rh = row['rect']
                self.assertEqual((rw, rh), (w, h))
                alpha = source[3::4]
                self.assertEqual(min(alpha), 0)
                self.assertEqual(max(alpha), 255)
                self.assertGreater(sum(a > 0 for a in alpha), 8000)
                # No clipped hair or boots along any edge.
                self.assertFalse(any(alpha[:w] + alpha[-w:] + alpha[::w] + alpha[w-1::w]))
                for sy in range(h):
                    expected = source[sy*w*4:(sy+1)*w*4]
                    if slot == 2:
                        expected = b''.join(expected[sx:sx+4] for sx in range((w-1)*4, -1, -4))
                    self.assertEqual(pixels[((y+sy)*width+x)*4:((y+sy)*width+x+w)*4], expected)
                hashes.add(bytes(source))
        self.assertEqual(len(hashes), 8)
