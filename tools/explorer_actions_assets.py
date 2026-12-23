"""Pack all character actions with exact two-source-pixels per HD pixel (#258)."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# The engine enters Splatting at ground contact. Source poses 0–2 are airborne.
SPLAT_SAMPLES = tuple(range(3, 16)) + (15, 15, 15)
SKILL_ICONS = {'climber':('Climbing',2), 'floater':('Umbrella',4), 'bomber':('OhNo',8),
    'blocker':('Blocking',4), 'builder':('Building',8), 'basher':('Bashing',5),
    'miner':('Mining',7), 'digger':('Digging',0)}
TOOLBAR_ART = {
    'floater': 'New캐릭터/Preview/Toolbar/Floater.png',
    'bomber': 'New캐릭터/Preview/Toolbar/Bomber.png',
    'miner': 'New캐릭터/Preview/Toolbar/Miner.png',
}


def cave_pose(image, sample, sill):
    """Project the inward walk toward a vanishing point above the doorway sill."""
    from PIL import Image
    if sample <= 5:
        return image
    depth = min((sample - 5) / 9, 1)
    scale = 1 - .20 * depth
    # 54 source pixels is waist height on the standing 118px actor.
    foot_y = sill - 54 * depth
    left, _, right, _ = image.getbbox()
    cx = (left + right) / 2
    pose = image.transform(image.size, Image.Transform.AFFINE,
        (1/scale, 0, cx*(1-1/scale), 0, 1/scale, sill-foot_y/scale),
        Image.Resampling.BICUBIC)
    light = 1 - .84 * depth
    opacity = {12:.79, 13:.48, 14:.12, 15:0}.get(sample, 1)
    lut = [round(v*light) for v in range(256)]
    r,g,b,a = pose.split()
    return Image.merge('RGBA', (r.point(lut), g.point(lut), b.point(lut),
                                a.point([round(v*opacity) for v in range(256)])))


def export_exit_steps(entry):
    """Fit the review walk to the eight rescue ticks, already at the exit trigger."""
    from PIL import Image
    base = ROOT/'New캐릭터'
    variants = json.loads((base/'py-json/motion_review.json').read_text())['variants']
    review = next(row for row in variants if row['kind'] == 'Exiting')
    sill = review['anchor'][1] * 2
    for tick, sample in enumerate((0, 3, 5, 7, 9, 11, 13, 14)):
        with Image.open(base/f'Preview/MotionReview/after/Exiting/{sample:02d}.png') as image:
            actor = cave_pose(image, sample, sill)
            left, _, right, _ = actor.getbbox()
            # The trigger is inside the door. Keep the actor near that center as it turns.
            approach = (-8, -4, 0, 0, 0, 0, 0, 0)[tick]
            x = 2 * (entry['anchor'][0] + approach) - (left + right) // 2
            y = 2 * entry['anchor'][1] - sill
            cell = Image.new('RGBA', entry['size'])
            cell.paste(actor, (x, y))
            cell.save(base/f'Preview/Actions/Exiting/{tick:02d}.png')


def main():
    from PIL import Image
    manifest_path = ROOT/'assets/manifests/remaster_pack.json'
    pack = json.loads(manifest_path.read_text())
    source = json.loads((ROOT/'assets/manifests/lemming_sprites.json').read_text())['animations']
    catalog = {r['kind']: r for r in json.loads((ROOT/'New캐릭터/py-json/all_actions.json').read_text())['actions']}
    variants = {r['kind']:r for r in json.loads((ROOT/'New캐릭터/py-json/motion_review.json').read_text())['variants']}
    def source_path(kind, index):
        folder = 'MotionReview/after' if kind in variants and kind != 'Exiting' else 'Actions'
        return ROOT/f'New캐릭터/Preview/{folder}/{kind}/{index:02d}.png'
    export_exit_steps(catalog['Exiting'])
    # Retain walk page 0 and every source referenced by non-character assets.
    retained = sorted({0} | {f['atlas'] for f in pack['frames'] if 'actor' not in f['key'] and f['key'].get('icon') not in SKILL_ICONS})
    mapping = {old: new for new, old in enumerate(retained)}
    atlases = [pack['atlases'][i] for i in retained]
    frames = []
    for frame in pack['frames']:
        if ('actor' not in frame['key'] and frame['key'].get('icon') not in SKILL_ICONS) or frame['key'].get('actor', [-1])[0] in (0, 2):
            frames.append(dict(frame, atlas=mapping[frame['atlas']]))
    records = []
    canvas = Image.new('RGBA', (2048, 2048))
    x = y = row_height = 0
    page_index = len(atlases)
    page_number = 0

    def save_page():
        path = ROOT/f'assets/remaster/issue-258-explorer-actions-{page_number:02d}.png'
        cropped = canvas.crop((0, 0, 2048, y+row_height))
        cropped.save(path)
        atlases.append(dict(path=path.relative_to(ROOT).as_posix(), bytes=path.stat().st_size,
            sha256=hashlib.sha256(path.read_bytes()).hexdigest(), width=cropped.width,
            height=cropped.height, alpha='sprite', alpha_cutoff=1))

    for animation in source:
        slot, kind = animation['slot'], animation['kind']
        entry = catalog[kind] if kind == 'Exiting' else variants.get(kind, catalog[kind])
        count = entry.get('frames', animation['frame_count'])
        for index in range(count):
            if kind == 'Walking':
                bound = next(f for f in frames if f['key'].get('actor') == [slot, index])
                with Image.open(ROOT/atlases[bound['atlas']]['path']) as old:
                    ax, ay, aw, ah = bound['rect']
                    pixels = old.crop((ax, ay, ax+aw, ay+ah)).tobytes()
                records.append(dict(key=[slot, index], kind=kind, rect=bound['rect'], anchor=bound['anchor'],
                    rgba_sha256=hashlib.sha256(pixels).hexdigest(), source=source_path(kind,index).relative_to(ROOT).as_posix()))
                continue
            sample = SPLAT_SAMPLES[index] if kind == 'Splatting' else index
            path = source_path(kind, sample)
            with Image.open(path) as image:
                image = image.convert('RGBA')
                if animation['direction']=='Left':
                    image = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                bounds = image.getbbox()
                if bounds is None:
                    raise ValueError(f'Empty frame: {kind}/{index}')
                if bounds[0]<2 or bounds[1]<2 or bounds[2]>image.width-2 or bounds[3]>image.height-2:
                    raise ValueError(f'Clipped frame: {kind}/{index}: {bounds}')
                crop = [max(0, (bounds[0]-2)//2*2), max(0, (bounds[1]-2)//2*2),
                    min(image.width, (bounds[2]+3)//2*2), min(image.height, (bounds[3]+3)//2*2)]
                cell = image.crop(crop)
            w, h = cell.size
            if x+w+2 > 2048:
                y += row_height+2
                x = row_height = 0
            if y+h+2 > 2048:
                save_page()
                page_number += 1
                page_index = len(atlases)
                canvas = Image.new('RGBA', (2048, 2048))
                x = y = row_height = 0
            canvas.paste(cell, (x, y))
            ax, ay = entry['anchor']
            if kind == 'Building':
                ax += 9
            if animation['direction'] == 'Left':
                ax = entry['display'][0] - ax
            anchor = [ax-crop[0]//2, ay-crop[1]//2]
            rect = [x, y, w, h]
            frames.append(dict(key={'actor':[slot, index]}, atlas=page_index,
                rect=rect, display=[w//2, h//2], anchor=anchor))
            records.append(dict(key=[slot, index], kind=kind, source=path.relative_to(ROOT).as_posix(),
                source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), mirror=animation['direction']=='Left',
                rect=rect, crop=crop, anchor=anchor, canvas_anchor=[ax,ay],
                rgba_sha256=hashlib.sha256(cell.tobytes()).hexdigest()))
            x += w+2
            row_height = max(row_height, h)
    save_page()
    icons = Image.new('RGBA', (512, 256))
    icon_atlas = len(atlases)
    for index, (name, (kind, phase)) in enumerate(SKILL_ICONS.items()):
        ix, iy = (index%4)*128, (index//4)*128
        if name in TOOLBAR_ART:
            with Image.open(ROOT/TOOLBAR_ART[name]) as icon:
                if icon.size != (128, 128) or icon.mode != 'RGBA':
                    raise ValueError(f'Invalid toolbar cell: {name}')
                icons.paste(icon, (ix, iy))
        else:
            with Image.open(source_path(kind,phase)) as image:
                icon = image.crop(image.getbbox())
                icon.thumbnail((112, 112), Image.Resampling.LANCZOS)
                icons.paste(icon, (ix+(128-icon.width)//2, iy+(128-icon.height)//2))
        frames.append(dict(key={'icon':name}, atlas=icon_atlas, rect=[ix, iy, 128, 128], display=[64,64], anchor=[32,32]))
    icon_path = ROOT/'assets/remaster/issue-258-explorer-icons.png'
    icons.save(icon_path)
    atlases.append(dict(path=icon_path.relative_to(ROOT).as_posix(), bytes=icon_path.stat().st_size,
        sha256=hashlib.sha256(icon_path.read_bytes()).hexdigest(), width=512, height=256, alpha='sprite', alpha_cutoff=1))
    # Preserve the original ordering so non-character records remain reviewable.
    by_key = {json.dumps(f['key'], sort_keys=True): f for f in frames}
    pack['frames'] = [by_key[json.dumps(f['key'], sort_keys=True)] for f in pack['frames']]
    existing = {tuple(f['key']['actor']) for f in pack['frames'] if 'actor' in f['key']}
    pack['frames'].extend(f for f in frames if 'actor' in f['key'] and tuple(f['key']['actor']) not in existing)
    pack['required'] = [f['key'] for f in pack['frames']]
    pack['atlases'] = atlases
    pack['character_override'] = dict(issue='https://github.com/edwardkim/ohmylemmings/issues/258',
        manifest='assets/manifests/explorer_actions.json', style='Blender low-poly triangle face colors',
        families=18, animations=28, frames=len(records))
    report = dict(issue=258, families=18, animations=28, frames=records,
        strike_frames={'Mining':[1, 2], 'Bashing':[2, 3, 4, 5, 18, 19, 20, 21]},
        skill_icons={name:dict(kind=kind, frame=phase) for name,(kind,phase) in SKILL_ICONS.items()},
        icon_policy='Transparent 128px cells derived from Blender poses, with separate artwork where the toolbar requires a different pose or prop',
        pixel_policy='Straight RGBA8, actor source samples unchanged, cropped on even pixel boundaries; fixed world foot anchors')
    for name, path in TOOLBAR_ART.items():
        report['skill_icons'][name]['source'] = path
    report_path = ROOT/'assets/manifests/explorer_actions.json'
    report_path.write_text(json.dumps(report, indent=2)+'\n')
    provenance_paths = (report_path.relative_to(ROOT).as_posix(), *TOOLBAR_ART.values())
    pack['provenance'] = [p for p in pack.get('provenance', []) if p['path'] not in provenance_paths]
    for name in provenance_paths:
        path = ROOT/name
        pack['provenance'].append(dict(path=name, bytes=path.stat().st_size,
            sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    manifest_path.write_text(json.dumps(pack, indent=2)+'\n')
    print(json.dumps(dict(status='PASS', frames=len(records), atlases=len(atlases), new_pages=page_number+1)))


if __name__ == '__main__':
    main()
