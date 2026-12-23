import hashlib
import json
from pathlib import Path
import unittest

from tools.hd_assets import decode_png, read_pin, actor_coverage

ROOT = Path(__file__).resolve().parents[2]


class ExplorerActionTests(unittest.TestCase):
    def test_exit_walk_recedes_to_waist_height_before_rescue(self):
        from PIL import Image
        frames = []
        for tick in range(8):
            with Image.open(ROOT/f'New캐릭터/Preview/Actions/Exiting/{tick:02d}.png') as im:
                alpha = im.getchannel('A')
                peak = alpha.getextrema()[1]
                frames.append((alpha.point(lambda a: 255 if a >= peak/2 else 0).getbbox(), peak))
        first, last = frames[0][0], frames[-1][0]
        start_height = first[3] - first[1]
        self.assertAlmostEqual((first[3]-last[3])/start_height, .46, delta=.05)
        self.assertAlmostEqual((last[3]-last[1])/start_height, .80, delta=.035)
        self.assertLess(frames[-1][1], 40)
        self.assertTrue(all(a[0][3] > b[0][3] for a,b in zip(frames[2:], frames[3:])))

    def test_eight_skill_icons_use_the_same_character(self):
        pack=json.loads((ROOT/'assets/manifests/remaster_pack.json').read_text())
        names={'climber','floater','bomber','blocker','builder','basher','miner','digger'}
        for name in names:
            row=next(f for f in pack['frames'] if f['key'].get('icon')==name)
            self.assertEqual(pack['atlases'][row['atlas']]['path'], 'assets/remaster/issue-258-explorer-icons.png')
            self.assertEqual(row['display'], [64,64])
            self.assertEqual(row['anchor'], [32,32])

    def test_complete_character_replaces_all_actor_slots_with_shared_style(self):
        pack = json.loads((ROOT/'assets/manifests/remaster_pack.json').read_text())
        art = json.loads((ROOT/'assets/manifests/explorer_actions.json').read_text())
        self.assertEqual(art['families'], 18)
        self.assertEqual(len(art['frames']), 394)
        self.assertEqual(actor_coverage(pack['frames'])['missing'], [])
        pages, sources = {}, {}
        for row in art['frames']:
            key = row['key']
            bound = next(f for f in pack['frames'] if f['key'].get('actor') == key)
            self.assertEqual(bound['rect'], row['rect'])
            self.assertEqual(bound['anchor'], row['anchor'])
            atlas = pack['atlases'][bound['atlas']]
            self.assertIn('explorer-', atlas['path'])
            if atlas['path'] not in pages:
                pages[atlas['path']] = decode_png(read_pin(atlas, ROOT))
            w, h, rgba = pages[atlas['path']]
            x, y, rw, rh = bound['rect']
            pixels = b''.join(rgba[((y+j)*w+x)*4:((y+j)*w+x+rw)*4] for j in range(rh))
            self.assertEqual(hashlib.sha256(pixels).hexdigest(), row['rgba_sha256'])
            self.assertGreater(max(pixels[3::4]), 1 if key[0] == 21 and key[1] >= 6 else 200)
            self.assertEqual(min(pixels[3::4]), 0)
            alpha = pixels[3::4]
            self.assertFalse(any(alpha[:rw]+alpha[-rw:]+alpha[::rw]+alpha[rw-1::rw]))
            if key[0] not in (0, 2):
                self.assertEqual(bound['display'], [rw//2, rh//2])
                self.assertEqual([bound['anchor'][i]+row['crop'][i]//2 for i in (0, 1)], row['canvas_anchor'])
                if row['source'] not in sources:
                    raw=(ROOT/row['source']).read_bytes()
                    self.assertEqual(hashlib.sha256(raw).hexdigest(), row['source_sha256'])
                    sources[row['source']]=decode_png(raw)
                sw, sh, source=sources[row['source']]
                cx, cy, ex, ey=row['crop']
                expected=[]
                for sy in range(cy,ey):
                    line=source[sy*sw*4:(sy+1)*sw*4]
                    if row['mirror']:
                        line=b''.join(line[i:i+4] for i in range((sw-1)*4,-1,-4))
                    expected.append(line[cx*4:ex*4])
                self.assertEqual(pixels,b''.join(expected))
        self.assertEqual(art['strike_frames']['Mining'], [1, 2])
        self.assertEqual(art['strike_frames']['Bashing'], [2, 3, 4, 5, 18, 19, 20, 21])

    def test_climb_cycle_keeps_the_torso_on_the_wall_axis(self):
        art = json.loads((ROOT/'assets/manifests/explorer_actions.json').read_text())
        frames = {tuple(row['key']): row for row in art['frames']}
        for slot in (5, 6):
            positions = []
            for phase in range(8):
                row = frames[slot, phase]
                width, _, rgba = decode_png((ROOT/row['source']).read_bytes())
                xs = []
                for pixel, (r, g, b, a) in enumerate(zip(rgba[::4], rgba[1::4], rgba[2::4], rgba[3::4])):
                    # The blue shirt tracks the torso independently of the limbs.
                    if a > 192 and b > 50 and b > 1.35 * max(r, g):
                        x = pixel % width
                        xs.append(width - 1 - x if row['mirror'] else x)
                positions.append(sum(xs) / (2 * len(xs)) - row['canvas_anchor'][0])
            self.assertLessEqual(max(positions) - min(positions), 1, positions)

    def test_hoist_keeps_moving_onto_the_ledge_in_both_directions(self):
        art = json.loads((ROOT/'assets/manifests/explorer_actions.json').read_text())
        for slot, sign in ((8,1),(9,-1)):
            centers = []
            for n in (5,6,7):
                row = next(f for f in art['frames'] if f['key']==[slot,n])
                width, _, rgba = decode_png((ROOT/row['source']).read_bytes())
                xs = [i%width for i, a in enumerate(rgba[3::4]) if a>192]
                center = sum(xs)/len(xs)
                if row['mirror']:
                    center = width-1-center
                centers.append(center-2*row['canvas_anchor'][0])
            self.assertTrue(all(sign*(b-a)>1 for a,b in zip(centers, centers[1:])), centers)
