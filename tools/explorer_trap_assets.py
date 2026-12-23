"""Compose the shipped Explorer poses into HD trap artwork at the existing phases."""
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
TRAPS = {
    (0, 6): ('jaw', range(1, 13)),
    (0, 8): ('rock', range(1, 8)),
    (0, 10): ('weight', (1, 2, 3, 6, 7, 8, 9, 10)),
    (2, 8): ('marble-press', range(1, 6)),
    (3, 8): ('hoist', range(1, 22)),
    (4, 7): ('needle', range(1, 13)),
    (4, 9): ('lightning', range(1, 7)),
    (4, 10): ('beam', range(1, 11)),
}


def manifest(path):
    return json.loads(path.read_text())


@lru_cache(maxsize=16)
def atlas(path):
    with Image.open(path) as image:
        return image.convert('RGBA')


def cell(sheet, rect):
    x, y, w, h = rect
    return sheet.crop((x, y, x+w, y+h))


def spread(mask, radius=1):
    image = Image.fromarray(mask.astype(np.uint8)*255)
    return np.asarray(image.filter(ImageFilter.MaxFilter(radius*2+1))) > 0


def limits(mask):
    y, x = mask.nonzero()
    return (int(x.min()), int(y.min()), int(x.max())+1, int(y.max())+1)


def balance(mask):
    y, x = mask.nonzero()
    return float(x.mean()), float(y.mean())


def sprite(pack, actors, key, frame, height, angle=0):
    record = actors[key]
    image = cell(atlas(ROOT/pack['atlases'][record['atlas']]['path']), record['rect'])
    image = image.crop(image.getbbox())
    # Match size in displayed pixels, even for wide or tall legacy trap cells.
    _, _, sw, sh = frame['rect']
    dw, dh = frame['display']
    pose = image.resize((round(height * image.width / image.height), height), Image.Resampling.LANCZOS)
    if angle:
        pose = pose.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
    return pose.resize((max(1, round(pose.width * sw / dw)), max(1, round(pose.height * sh / dh))),
                       Image.Resampling.LANCZOS)


def register_fixture(image, source, target):
    """Reproject clean machinery through the published display/anchor coordinates."""
    sx, sy = [source['rect'][2+i] / source['display'][i] for i in range(2)]
    tx, ty = [target['display'][i] / target['rect'][2+i] for i in range(2)]
    dx, dy = [source['anchor'][i] - target['anchor'][i] for i in range(2)]
    return image.transform(tuple(target['rect'][2:]), Image.Transform.AFFINE,
                           (tx*sx, 0, dx*sx, 0, ty*sy, dy*sy),
                           resample=Image.Resampling.BICUBIC)


def on_fixture(mask, floor):
    """Keep only jaw pixels connected to the hinge and its lower structure."""
    image = Image.fromarray(mask.astype(np.uint8)*255).copy()
    margin = image.width // 4
    for y in range(image.height):
        columns = range(image.width) if y >= floor else (*range(margin), *range(image.width-margin,image.width))
        for x in columns:
            if image.getpixel((x, y)) == 255:
                ImageDraw.floodfill(image, (x, y), 128)
    return np.asarray(image) == 128


def cable(size, start, end):
    rgba = Image.new('RGBA',size)
    sx, sy = start
    ex, ey = end
    points = []
    for index in range(13):
        t = index / 12
        points.append((round(sx+(ex-sx)*t*t),round(sy+(ey-sy)*t)))
    draw = ImageDraw.Draw(rgba)
    draw.line(points, fill='#362219', width=5, joint='curve')
    draw.line(points, fill='#a45824', width=3, joint='curve')
    for x, y in points[::2]:
        draw.point((x-1,y), fill='#edaa62')
    return rgba


def compose_trap(source, frame, name, phase, pack, actors, clean):
    rgba = np.array(source)
    r, g, b, a = np.moveaxis(rgba.astype(np.int16), 2, 0)
    h, w = a.shape
    y, x = np.ogrid[:h, :w]
    active = a > 126
    hair = active & (g > 48) & (g > 1.13*r) & (g > 1.30*b)
    shirt = active & (b > 48) & (b > 1.30*r) & (b > 1.23*g)
    rock = (r > 53) & (r > 1.29*g) & (g > 1.13*b)
    metal = (r > 42) & (abs(r-g) < 30) & (abs(g-b) < 34)
    dust = (r > 137) & (g > 110) & (b > 88) & (abs(r-g) < 35)
    arcs = (r > 215) & (g < .64*r) & (b < .62*r)
    key, height, angle = (26, 3), 61, 0
    fixture = None
    foreground = None
    # Each handler preserves the foreground fixture over the replacement pose.
    if name == 'rock':
        if phase < 6:
            left, top, right, _ = limits(hair)
            center = (left+right)/2+5
            remove = (y >= top-3) & ~((y < top+8) & spread(rock))
            key = (0, phase) if phase < 4 else (26, 4 + 2*(phase-4))
            height, bottom = 98, h-2
        else:
            left, _, right, _ = limits(shirt)
            center = (left+right)/2
            remove = np.ones(a.shape, dtype=bool)
            fixture = clean
            key, height, bottom = (20, 1), 14 if phase == 6 else 10, h-3
    elif name == 'jaw':
        left, top, right, _ = limits(hair & (y < 91))
        center = (left+right)/2+2
        # Teeth have muted ivory tones and are connected to the steel fixture.
        teeth = (r > 81) & (r-g < 41) & (g-b < 48) & (g > 58)
        column = (x > left-29) & (x < right+31)
        hardware = active & ((~column) | (y >= h-25) | ((metal | teeth) & (y >= top+35)))
        upper_teeth = {4:78, 5:84, 6:85, 7:76, 8:49, 9:34}.get(phase,0)
        hardware &= y >= upper_teeth
        remove = ~spread(on_fixture(hardware,h-22))
        bottom = min(h-8, top+round(62*h/frame['display'][1]))
        if phase <= 3:
            height = 73
            bottom = h - (22 if phase == 1 else 33)
        if phase >= 8:
            key = (26, 12)
    elif name == 'weight':
        bottom = h-38
        center = w*.49
        region = (abs(x-center) < 51) & (y < bottom+4)
        if phase <= 3:
            left, top, right, _ = limits(hair & (y > h*.60))
            center = (left+right)/2+4
            remove = region & (y >= top-2)
            key, height = (0, phase+1), 47
        elif phase < 8:
            remove = region & (y >= bottom-13) & spread(hair | (shirt & (y < bottom-1)), 2)
            key = None
        else:
            left, top, right, _ = limits(hair)
            center = (left+right)/2+5
            remove = region & (y >= top-2) & ~spread(dust)
            key, height = (20, 1 + (phase-8)), 16
    elif name == 'marble-press':
        left, top, right, _ = limits(hair)
        center, bottom = (left+right)/2+5, h-36
        marble = (b >= .94*g) & (r > 90) & (r > 1.08*g)
        remove = (abs(x-center) < 70) & (y >= top-2) & (y < bottom+3)
        remove &= ~spread((marble & (y < top+12)) | (dust & (abs(x-center) > 37) & (phase == 5)))
        key, height = ((0, phase), 78) if phase < 4 else ((26, 9), 65 if phase == 4 else 45)
    elif name == 'hoist':
        hair &= y > h*.20
        left, top, right, base = limits(hair)
        head_x, head_y = balance(hair)
        torso = shirt & (x < w-19) & (y > top-37) & (y < base+35)
        torso_x, torso_y = balance(torso)
        center = (head_x+torso_x)/2
        middle = (head_y+torso_y)/2
        angle = math.degrees(math.atan2(torso_x-head_x, torso_y-head_y))
        if phase in (1,2,19,20,21):
            angle = 0
        clean_array = np.array(clean)
        cr,cg,cb,ca = np.moveaxis(clean_array.astype(np.int16),2,0)
        spool = (y < h*.25) & (ca > 126) & (cr > 170) & (cg > 85) & (cb < 80)
        origin_x,_ = balance(spool)
        clean_array[(y >= h*.23) & (y < h*.84) & (x < w-16)] = 0
        fixture = Image.fromarray(clean_array)
        remove = np.ones(a.shape, dtype=bool)
        if phase == 21:
            remove &= ~((y > h*.68) & (x < w-20) & metal & (r>90))
        endpoint = (torso_x, torso_y-3) if phase > 2 else (center-1, top+11)
        foreground = cable(source.size, (origin_x, round(h*.23)), endpoint)
        key, height, bottom = ((0, phase), 97, h-15) if phase < 3 else ((1, 6), 90, middle)
    elif name == 'needle':
        center = w*.53
        fixture = clean
        remove = np.ones(a.shape, dtype=bool)
        if phase >= 7:
            remove &= ~spread(arcs)
        key = (0, phase % 8) if phase < 7 else ((26, 6) if phase < 10 else (22, 6+phase-10))
        height, bottom = 84, h-6
    elif name == 'lightning':
        center = w*.53
        fixture = clean
        remove = ~((y >= 160) & (y <= 438) & spread(arcs))
        key = (26, 5) if phase < 4 else (22, 5+2*(phase-4))
        height, bottom = (49 if phase < 4 else 48), 367
    elif name == 'beam':
        center, bottom = w*.53, h-53
        energy = (g > 165) & (g > 1.18*r) & (g > 1.12*b) & (y > bottom-(25 if phase > 2 else 10))
        remove = (y < bottom) & ~spread(energy)
        key = (26, 0) if phase == 1 else (22, (0, 0, 1, 3, 5, 6, 8, 9, 10, 11, 13)[phase])
        height = 55
    else:
        raise ValueError(name)

    rgba[remove] = 0
    result = Image.new('RGBA', source.size)
    if key is not None:
        pose = sprite(pack, actors, key, frame, height, angle)
        pose.thumbnail((w-2, h-2), Image.Resampling.LANCZOS)
        left = max(1, min(w-pose.width-1, round(center-pose.width/2)))
        target_y = bottom-pose.height/2 if name == 'hoist' and phase > 2 else bottom-pose.height
        top = max(1, min(h-pose.height-1, round(target_y)))
        result.alpha_composite(pose, (left,top))
    if fixture is not None:
        result.alpha_composite(fixture)
    result.alpha_composite(Image.fromarray(rgba))
    if foreground is not None:
        result.alpha_composite(foreground)
    # The HD pack requires a one-pixel gutter around each atlas cell.
    mask = result.getchannel('A')
    edge = ImageDraw.Draw(mask)
    edge.rectangle((0, 0, w-1, h-1), outline=0)
    result.putalpha(mask)
    return result


def pin(path):
    data=path.read_bytes()
    return dict(path=path.relative_to(ROOT).as_posix(), bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def main():
    pack_file=ROOT/'assets/manifests/remaster_pack.json'
    trap_file=ROOT/'assets/manifests/remaster_traps.json'
    pack, traps = manifest(pack_file), manifest(trap_file)
    actors={tuple(f['key']['actor']): f for f in pack['frames'] if 'actor' in f['key']}
    staged = {}
    references = {'rock':8, 'hoist':0, 'needle':0, 'lightning':0}
    trap_frames = {tuple(frame['key']['object']):frame for frame in traps['frames']}
    for frame in traps['frames']:
        theme, object_id, phase = frame['key']['object']
        entry = TRAPS.get((theme, object_id))
        if entry is None or phase not in entry[1]:
            continue
        name = entry[0]
        index = frame['atlas']
        if index not in staged:
            original=ROOT/f'assets/remaster/issue-178-{name}-v1.png'
            staged[index]=(name, atlas(original).copy())
        sheet = staged[index][1]
        source = cell(sheet,frame['rect'])
        clean = None
        if name in references:
            reference = trap_frames[theme, object_id, references[name]]
            clean = register_fixture(cell(sheet,reference['rect']),reference,frame)
        result=compose_trap(source,frame,name,phase,pack,actors,clean)
        sheet.paste(result,tuple(frame['rect'][:2]))

    for index,(name,sheet) in staged.items():
        output=ROOT/f'assets/remaster/explorer-trap-{name}.png'
        sheet.save(output)
        traps['atlases'][index].update(pin(output))
    legacy = [pin(ROOT/f'assets/remaster/issue-178-{name}-v1.png') for name,_ in staged.values()]
    legacy_paths = {row['path'] for row in legacy}
    traps['provenance'] = [row for row in traps['provenance'] if row['path'] not in legacy_paths] + legacy
    trap_file.write_text(json.dumps(traps,indent=2)+'\n')
    for extension in pack['catalog_extensions']:
        if extension['path']=='assets/manifests/remaster_traps.json':
            extension.update(pin(trap_file))
    pack_file.write_text(json.dumps(pack,indent=2)+'\n')
    print(f'Composed {sum(len(phases) for _,phases in TRAPS.values())} phases in {len(staged)} trap atlases.')


if __name__=='__main__':
    main()
