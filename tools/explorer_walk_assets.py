"""Pack eight rendered walk PNGs and replace only HD walk slots 0 and 2 (#257).

Requires Pillow for generation only; runtime/checks use the existing PNG decoder.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    from PIL import Image
    source = ROOT / 'New캐릭터/Preview/MotionReview/after/Walking'
    atlas = Image.new('RGBA', (1024, 1024))
    for index in range(8):
        with Image.open(source / f'{index:02d}.png') as image:
            if image.mode != 'RGBA' or image.size != (256, 256):
                raise ValueError('Expected 256px RGBA walk frames')
            atlas.paste(image, ((index % 4)*256, (index // 4)*256))
            atlas.paste(image.transpose(Image.Transpose.FLIP_LEFT_RIGHT),
                        ((index % 4)*256, (2 + index // 4)*256))
    path = ROOT / 'assets/remaster/issue-257-explorer-walk.png'
    atlas.save(path)
    manifest_path = ROOT / 'assets/manifests/remaster_pack.json'
    manifest = json.loads(manifest_path.read_text())
    manifest['atlases'][0] = dict(path=path.relative_to(ROOT).as_posix(),
        bytes=path.stat().st_size, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        width=1024, height=1024, alpha='sprite', alpha_cutoff=1)
    count = 0
    for frame in manifest['frames']:
        key = frame['key'].get('actor', [-1, -1])
        slot, index = key
        if slot in (0, 2):
            frame.update(atlas=0, rect=[(index % 4)*256, ((index // 4) + slot)*256, 256, 256],
                         display=[72, 72], anchor=[36, 66])
            count += 1
    if count != 16:
        raise ValueError('Expected exactly sixteen existing walk keys')
    manifest['walk_override'] = dict(issue='https://github.com/edwardkim/ohmylemmings/issues/257',
        source='New캐릭터/blend/Lemmings_Motion_Review.blend', action='Review_Picnic_Walk',
        source_frames=list(range(1, 33, 4)), right_slot=0, left_slot=2,
        left_policy='Exact horizontal mirror', style='Blender low-poly triangle face colors')
    manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
