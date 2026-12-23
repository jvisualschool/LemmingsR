"""Build the standalone sound-effect audition page from the game's audio and HD art."""
import argparse
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import wave

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'assets/local/issue-258-web-game/sfx-review'
APP = ROOT / 'apps/web/sfx-review'
WEB_BANK = ROOT / 'assets/sfx-elevenlabs'
ACTIONS = {
    'Walking': 0, 'Jumping': 1, 'Digging': 4, 'Climbing': 5, 'Drowning': 7,
    'Building': 10, 'Bashing': 12, 'Mining': 14, 'Falling': 16, 'Umbrella': 18,
    'Splatting': 20, 'Exiting': 21, 'Vaporizing': 22, 'Blocking': 23,
    'Shrugging': 24, 'OhNo': 26, 'Explosion': 27,
}
SCENES = {
    'ui_select': ('Walking', '선택', 'skill'),
    'hatch_open': ('Falling', '입구 개방', 'hatch'),
    'start_call': ('Falling', '레밍 등장', 'hatch'),
    'skill_assign': ('Digging', '기술 배정', 'assigned'),
    'skill_beep': ('Digging', '기술 배정 확인', 'assigned'),
    'skill_denied': ('Shrugging', '기술 배정 거절', 'denied'),
    'boot_step': ('Walking', '장화 발 디딤'),
    'climb_grip': ('Climbing', '벽 등반'),
    'ledge_land': ('Jumping', '안전한 착지'),
    'umbrella_open': ('Umbrella', '우산 펼침'),
    'umbrella_thrust': ('Umbrella', '우산 역추진'),
    'dig_soil': ('Digging', '삽질'),
    'bash_hit': ('Bashing', '수평 굴착'),
    'mine_hit': ('Mining', '대각선 굴착'),
    'steel_hit': ('Bashing', '강철 타격', 'steel'),
    'brick_place': ('Building', '계단 놓기'),
    'builder_warn': ('Shrugging', '빌더의 마지막 계단'),
    'stop_sign': ('Blocking', '정지 표지판'),
    'nuke_arm': ('OhNo', '전체 폭발 명령', 'nuke'),
    'bomb_tick': ('Walking', '폭발 초읽기', 'count'),
    'bomb_beep': ('Walking', '폭발 직전 3초', 'count'),
    'bomb_react': ('OhNo', '폭발 직전 반응'),
    'blast': ('Explosion', '폭발'),
    'blast_body': ('Explosion', '폭발 저음 충격'),
    'blast_debris': ('Explosion', '흩어지는 잔해'),
    'fall_yelp': ('Falling', '긴 낙하'),
    'fall_splat': ('Splatting', '치명적 추락'),
    'water_splash': ('Drowning', '입수'),
    'underwater_bubble': ('Drowning', '물속 기포'),
    'vaporize': ('Vaporizing', '불에 닿아 소멸', 'fire'),
    'exit_cheer': ('Exiting', '레밍 구조'),
    'exit_stairs': ('Exiting', '출구 안 계단'),
    'result_win': ('Celebration', '스테이지 클리어', 'clear'),
    'result_loss': ('Shrugging', '스테이지 실패', 'loss'),
    'victory_dance': ('Celebration', '승리 춤'),
}
SCENES.update({f'trap_{number}': ('Splatting', label, f'trap-{number}')
               for number, label in [('06', '전기 방전'), ('07', '낙석 충격'),
                                     ('09', '도르래 작동'), ('14', '10톤 추 낙하'),
                                     ('15', '금속 턱 닫힘')]})


def read_json(path):
    return json.loads(path.read_text())


def copy_audio(output):
    document = (ROOT / '게임_효과음_전체_목록.md').read_text()
    audio_dir = output / 'audio'
    audio_dir.mkdir(exist_ok=True)

    def take(filename, label, prefix=''):
        source = ROOT / filename
        with wave.open(str(source), 'rb') as wav:
            if (wav.getnchannels(), wav.getframerate(), wav.getsampwidth()) != (1, 48000, 3):
                raise ValueError(f'Invalid effect audio format: {filename}')
            duration = wav.getnframes() / wav.getframerate()
        name = prefix + source.name
        shutil.copyfile(source, audio_dir / name)
        return {'label': label, 'url': f'audio/{name}', 'duration': duration}

    def web_takes(key):
        files = sorted(WEB_BANK.glob(f'sfx_{key}_[0-9][0-9].wav'))
        return [take(filename, f'현재 웹 {index:02d}', 'web-')
                for index, filename in enumerate(files, 1)]

    def assignment_mix():
        def pcm(key):
            with wave.open(str(WEB_BANK / f'sfx_{key}_01.wav'), 'rb') as wav:
                data = wav.readframes(wav.getnframes())
            return (int.from_bytes(data[i + 1:i + 3], 'little', signed=True)
                    for i in range(0, len(data), 3))

        # Match SkillAssign and SkillBeep gains in SampleMixer.
        mixed = bytearray()
        for main, bell in zip(pcm('skill_assign'), pcm('skill_beep'), strict=True):
            sample = int(main * 57 / 100) + int(bell * 65 / 100)
            mixed.extend((sample * 256).to_bytes(3, 'little', signed=True))
        name = 'web-sfx_skill_assign_mix.wav'
        with wave.open(str(audio_dir / name), 'wb') as wav:
            wav.setparams((1, 3, 48000, 0, 'NONE', 'not compressed'))
            wav.writeframes(mixed)
        return {'label': '현재 웹 게임 믹스', 'url': f'audio/{name}', 'duration': len(mixed) / (3 * 48000)}

    group = ''
    effects = []
    for line in document.splitlines():
        heading = re.fullmatch(r'## (.+)', line)
        if heading:
            group = heading[1]
        row = re.fullmatch(r'\| ([^|]+) \| ([^|]+) \| `([a-z_0-9]+)` \| ([^|]+) \| [^|]+ \|', line)
        if not row:
            continue
        title, timing, key, links = row.groups()
        sources = re.findall(r'\[(\d{2})\]\((crates/lemmings-game/sfx/[^)]+\.wav)\)', links)
        if not sources:
            continue
        revised = f'assets/sfx-logic/fun-01-03/sfx_{key}_logic_01.wav'
        has_revision = (ROOT / revised).is_file()
        current = web_takes(key)
        if key == 'water_splash':
            title = '입수 물보라와 짧은 비명'
            timing = '레밍이 물에 닿을 때 물보라와 짧은 비명이 들립니다.'
        variants = current + [take(filename, f'기본 {number}') for number, filename in sources]
        if has_revision:
            variants.insert(len(current), take(revised, '이전 Logic'))
        if key == 'skill_assign':
            timing = '기술이 적용되어 체크 표시가 뜨는 순간, 짧은 뾰로롱 소리가 납니다.'
            variants.insert(0, assignment_mix())
        elif key == 'skill_beep':
            title = '기술 배정 확인음과 벨 배음'
            timing = '현재 웹에서는 성공음의 마지막 음에 벨 배음을 더합니다.'
        motion, scene, *overlay = SCENES[key]
        if key.startswith('trap_'):
            title = f'함정 {key[-2:]} {scene}'
        effects.append(dict(id=key, label=title, timing=timing, group=group,
                            motion=motion, scene=scene, overlay=next(iter(overlay), ''),
                            revised=bool(current), variants=variants))
    assert {row['id'] for row in effects} == SCENES.keys()
    fall_impact = next(i for i, row in enumerate(effects) if row['id'] == 'fall_splat')
    effects.insert(fall_impact + 1, dict(id='fatal_fall', label='치명적 낙하 (으아~쿵)',
                        timing='낙하 중 비명이 들리고 땅에 닿는 순간 충격음이 납니다.', group='사망과 함정',
                        motion='Splatting', scene='긴 낙하와 착지 충격', overlay='',
                        revised=True, impact_at=1.65, variants=web_takes('fatal_fall') + [
                            take('assets/sfx-logic/fun-01-03/sfx_fatal_fall_logic_01.wav', '이전 Logic'),
                        ]))
    assert sum(row['revised'] for row in effects) == 39
    assert sum(take['url'].startswith('audio/web-') for row in effects for take in row['variants']) == 47  # 46 source WAVs and one audition mix
    return effects


@lru_cache
def atlas_image(filename):
    with Image.open(ROOT / filename) as image:
        return image.convert('RGBA')


def cell(manifest, frame):
    atlas = manifest['atlases'][frame['atlas']]
    x, y, w, h = frame['rect']
    image = atlas_image(atlas['path']).crop((x, y, x + w, y + h))
    image.putalpha(image.getchannel('A').point(lambda alpha: 0 if alpha <= atlas['alpha_cutoff'] else alpha))
    return image


def strip(output, filename, images, limit):
    for image in images:
        image.thumbnail(limit, Image.Resampling.LANCZOS)
    width = max(image.width for image in images)
    height = max(image.height for image in images)
    columns = min(6, len(images))
    sheet = Image.new('RGBA', (width * columns, height * ((len(images) + columns - 1) // columns)))
    rectangles = []
    for i, image in enumerate(images):
        x, y = width * (i % columns), height * (i // columns)
        sheet.paste(image, (x, y))
        rectangles.append([x, y, image.width, image.height])
    sheet.save(output / filename, format='WEBP', lossless=True, method=4)
    return dict(url=filename, rects=rectangles)


def draw_assets(output):
    manifests = ROOT / 'assets/manifests'
    pack = read_json(manifests / 'remaster_pack.json')
    hazards = read_json(manifests / 'remaster_hazards.json')
    trap_pack = read_json(manifests / 'remaster_traps.json')
    (output / 'scenery').mkdir(exist_ok=True)
    (output / 'motion').mkdir(exist_ok=True)

    def scenery(manifest, key, name, size):
        frame = next(f for f in manifest['frames'] if f['key'] == key)
        image = cell(manifest, frame)
        image.thumbnail(size, Image.Resampling.LANCZOS)
        image.save(output / 'scenery' / f'{name}.png')

    scenery(pack, {'material': 0}, 'ground', (320, 320))
    scenery(pack, {'object': [0, 0, 0]}, 'exit', (240, 180))
    scenery(pack, {'object': [0, 1, 0]}, 'hatch', (180, 120))
    for i in range(8):
        scenery(hazards, {'object': [0, 5, i]}, f'water-{i}', (164, 48))
    for name in ('digger', 'nuke'):
        scenery(pack, {'icon': name}, name, (100, 100))

    motions = {}
    for action, slot in ACTIONS.items():
        frames = sorted((f for f in pack['frames'] if f['key'].get('actor', [-1])[0] == slot),
                        key=lambda f: f['key']['actor'][1])
        images = [cell(pack, f) for f in frames]
        meta = strip(output, f'motion/{action}.webp', images, (390, 340))
        meta['geometry'] = [{k: frame[k] for k in ('display', 'anchor')} for frame in frames]
        coordinates = []
        for image, frame in zip(images, frames):
            bbox = image.getbbox()
            if bbox:
                ax, ay = frame['anchor']
                sx = frame['display'][0] / image.width
                sy = frame['display'][1] / image.height
                coordinates.append([bbox[0]*sx-ax, bbox[1]*sy-ay, bbox[2]*sx-ax, bbox[3]*sy-ay])
        meta['bounds'] = [min(b[0] for b in coordinates), min(b[1] for b in coordinates),
                          max(b[2] for b in coordinates), max(b[3] for b in coordinates)]
        motions[action] = meta

    with Image.open(ROOT / 'apps/web/www/celebration.png') as sheet:
        images = []
        for n in range(16):
            x, y = 128 * (n % 4), 128 * (n // 4)
            images.append(sheet.crop((x, y, x+128, y+128)).convert('RGBA'))
        motions['Celebration'] = strip(output, 'motion/Celebration.webp', images, (128, 128))
        motions['Celebration']['geometry'] = [dict(display=[84, 84], anchor=[42, 72])] * 16

    objects = {}
    hatch = sorted((f for f in pack['frames'] if f['key'].get('object', [])[:2] == [0, 1]),
                   key=lambda f: f['key']['object'][2])
    objects['hatch'] = strip(output, 'motion/hatch.webp', [cell(pack, f) for f in hatch], (180, 120))
    original_traps = read_json(manifests / 'hd_traps.json')['source_objects']
    for number in (6, 7, 9, 14, 15):
        record = next(row for row in original_traps if row['sound'] == number)
        tile = [record['set'], record['id']]
        frames = sorted((f for f in trap_pack['frames'] if f['key']['object'][:2] == tile),
                        key=lambda f: f['key']['object'][2])
        assert frames, tile
        name = f'trap-{number:02d}'
        spec = strip(output, f'motion/{name}.webp', [cell(trap_pack, f) for f in frames], (180, 180))
        revision = sha256((output / spec['url']).read_bytes()).hexdigest()[:12]
        spec['url'] += f'?v={revision}'
        objects[name] = spec
    atlas_image.cache_clear()
    return motions, objects


def build(output=OUTPUT):
    output.mkdir(parents=True, exist_ok=True)
    for name in ('index.html', 'style.css', 'app.js', 'scene.js'):
        shutil.copyfile(APP / name, output / name)
    shutil.copyfile(ROOT / 'apps/web/motion-review/game-scene.js', output / 'game-scene.js')
    effects = copy_audio(output)
    motions, objects = draw_assets(output)
    catalog = dict(effects=effects, motions=motions, objects=objects)
    (output / 'effects.json').write_text(json.dumps(catalog, ensure_ascii=False) + '\n')
    print(f'{len(effects)} effects, {sum(len(row["variants"]) for row in effects)} WAVs at {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=OUTPUT)
    build(parser.parse_args().output)
