import unittest
from PIL import Image

from tools.explorer_actions_assets import cave_pose


class ExitDepthTests(unittest.TestCase):
    def test_full_size_at_threshold_and_opaque_in_shadow(self):
        frame = Image.new('RGBA', (240, 300))
        frame.paste((200, 150, 100, 255), (30, 100, 130, 200))
        self.assertEqual(cave_pose(frame, 5, 200).tobytes(), frame.tobytes())
        for step in [6, 10, 14]:
            depth = (step-5)/9
            pose = cave_pose(frame, step, 200)
            peak = pose.getchannel('A').getextrema()[1]
            box = pose.getchannel('A').point(lambda a: 255 if a >= peak/2 else 0).getbbox()
            self.assertAlmostEqual(box[2]-box[0], 100*(1-.2*depth), delta=1)
            self.assertAlmostEqual(box[3], 200-54*depth, delta=1)
            self.assertEqual(pose.getpixel((80,box[3]-10))[0], round(200*(1-.84*depth)))
        self.assertIsNone(cave_pose(frame,15,200).getchannel('A').getbbox())
