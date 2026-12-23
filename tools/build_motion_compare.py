"""Build the standalone all-motion before/after workbench (#259)."""
import json
import shutil
import subprocess
import hashlib
from pathlib import Path
from PIL import Image
from explorer_actions_assets import cave_pose
from capture_motion_game import record
from motion_review_game import build_replays

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'New캐릭터'
OUTPUT=ROOT/'assets/local/motion-review'
NAMES=['걷기','턱 넘기','땅 파기','등반','물에 빠짐','기어오르기','계단 쌓기','수평 굴착','대각 굴착','낙하','우산','낙하 충격','탈출','소멸','길 막기','어깨 으쓱','폭발 전 반응','폭발']

def build_scenery():
    """Use the same material and object cells as the HD game package."""
    folder=OUTPUT/'scenery'
    folder.mkdir(exist_ok=True)
    def export(manifest,key,name,size):
        frame=next(f for f in manifest['frames'] if f['key']==key)
        atlas=manifest['atlases'][frame['atlas']]
        with Image.open(ROOT/atlas['path']) as image:
            x,y,w,h=frame['rect']
            cell=image.convert('RGBA').crop((x,y,x+w,y+h))
            cell.putalpha(cell.getchannel('A').point(lambda a:0 if a<=atlas['alpha_cutoff'] else a))
            cell.thumbnail(size,Image.Resampling.LANCZOS)
            cell.save(folder/(name+'.png'))
    pack=json.loads((ROOT/'assets/manifests/remaster_pack.json').read_text())
    water=json.loads((ROOT/'assets/manifests/remaster_hazards.json').read_text())
    export(pack,{'material':0},'ground',(384,384))
    export(pack,{'object':[0,0,0]},'exit',(240,180))
    export(pack,{'object':[0,1,0]},'hatch',(180,120))
    for f in water['frames']:
        obj=f['key']['object']
        if obj[:2]==[0,5]:
            export(water,f['key'],f'water-{obj[2]}',(164,48))

def main():
    OUTPUT.mkdir(parents=True,exist_ok=True)
    for p in (ROOT/'apps/web/motion-review').iterdir():
        if p.is_file():shutil.copyfile(p,OUTPUT/p.name)
    build_scenery()
    catalog=json.loads((BASE/'py-json/all_actions.json').read_text())['actions']
    variants={r['kind']:r for r in json.loads((BASE/'py-json/motion_review.json').read_text())['variants']}
    original=json.loads(subprocess.check_output(['git','show','2de8e26:assets/manifests/remaster_pack.json'],cwd=ROOT))
    rows=[]
    for i,entry in enumerate(catalog):
        kind=entry['kind']
        before=BASE/'Preview/MotionReview/original'/kind
        before.mkdir(parents=True,exist_ok=True)
        original_frames=[]
        for n in range(entry['frame_count']):
            frame=next(f for f in original['frames'] if f['key'].get('actor')==[entry['slots'][0],n])
            atlas=original['atlases'][frame['atlas']]
            image_path=ROOT/atlas['path']
            assert hashlib.sha256(image_path.read_bytes()).hexdigest()==atlas['sha256']
            with Image.open(image_path) as image:
                x,y,w,h=frame['rect'];image=image.convert('RGBA').crop((x,y,x+w,y+h))
                alpha=image.getchannel('A').point(lambda v:0 if v<=atlas['alpha_cutoff'] else v)
                image.putalpha(alpha);image.save(before/f'{n:02d}.png')
            original_frames.append(dict(display=frame['display'],anchor=frame['anchor']))
        old=dict(geometry=original_frames,display=original_frames[0]['display'],anchor=original_frames[0]['anchor'])
        sides={}
        for side in ['before','after']:
            changed=side=='after' and kind in variants
            folder=(BASE/'Preview/MotionReview/after'/kind if changed else BASE/('Preview/Walk8' if kind=='Walking' else 'Preview/Actions/'+kind)) if side=='after' else before
            meta=variants[kind] if changed else (entry if side=='after' else old)
            dest=OUTPUT/'frames'/kind/side;dest.mkdir(parents=True,exist_ok=True)
            files=[]
            for n,p in enumerate(sorted(folder.glob('*.png'))):
                if kind == 'Exiting' and changed:
                    with Image.open(p) as image:
                        cave_pose(image, n, meta['anchor'][1]*2).save(dest/f'{n:02d}.png')
                else:
                    shutil.copyfile(p,dest/f'{n:02d}.png')
                files.append(f'frames/{kind}/{side}/{n:02d}.png')
            sides[side]=dict(files=files,display=meta['display'],anchor=meta['anchor'])
            if side=='before':sides[side]['geometry']=original_frames
        rows.append(dict(kind=kind,name=NAMES[i],loop=entry['loop'],changed=kind in variants,**sides))
    kind='Celebration';meta=variants[kind];dest=OUTPUT/'frames'/kind/'after';dest.mkdir(parents=True,exist_ok=True)
    files=[];sheet=Image.new('RGBA',(512,512))
    for n,p in enumerate(sorted((BASE/'Preview/MotionReview/after'/kind).glob('*.png'))):
        shutil.copyfile(p,dest/f'{n:02d}.png');files.append(f'frames/{kind}/after/{n:02d}.png')
        im=Image.open(p).convert('RGBA').resize((128,128),Image.Resampling.LANCZOS)
        sheet.paste(im,((n%4)*128,(n//4)*128))
    sheet.save(ROOT/'apps/web/www/celebration.png')
    rows.append(dict(kind=kind,name='축하 춤',loop=True,changed=True,before=None,after=dict(files=files,display=meta['display'],anchor=meta['anchor'])))
    build_replays(OUTPUT)
    record(OUTPUT, rows)
    for row in rows:
        bounds=[]
        for side in ['before','after']:
            meta=row[side]
            if not meta:continue
            for i,name in enumerate(meta['files']):
                with Image.open(OUTPUT/name) as image:
                    box=image.getbbox()
                    if not box:continue
                    geometry=meta.get('geometry',[meta]*len(meta['files']))[i]
                    sx=geometry['display'][0]/image.width;sy=geometry['display'][1]/image.height;ax,ay=geometry['anchor']
                    bounds.append([box[0]*sx-ax,box[1]*sy-ay,box[2]*sx-ax,box[3]*sy-ay])
        row['bounds']=[min(b[0] for b in bounds),min(b[1] for b in bounds),max(b[2] for b in bounds),max(b[3] for b in bounds)]
    digest = hashlib.sha256((ROOT/'assets/manifests/remaster_pack.json').read_bytes())
    for row in rows:
        for side in ('before','after','live'):
            for name in (row[side] or {}).get('files', []):
                digest.update((OUTPUT/name).read_bytes())
    revision = digest.hexdigest()[:12]
    data=dict(revision=revision,baseline='2de8e26',comparison='Original HD character versus user backpack character',fps=17,rows=rows)
    (OUTPUT/'motions.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    (BASE/'py-json/motion_comparison.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    music=ROOT/'music/mt32-original'
    if (music/'verification.json').is_file():
        bgm=OUTPUT/'bgm';bgm.mkdir(exist_ok=True)
        for p in (ROOT/'apps/web/bgm-review').iterdir():
            if p.is_file():shutil.copyfile(p,bgm/p.name)
        shutil.copytree(ROOT/'apps/web/bgm-review/polka', bgm/'polka', dirs_exist_ok=True)
        shutil.copyfile(ROOT/'music/logic/Polka 11/Polka 11.mp3', bgm/'polka/Polka 11.mp3')
        shutil.copytree(music/'mp3',bgm/'mp3',dirs_exist_ok=True)
        (bgm/'midi').mkdir(exist_ok=True)
        for p in (music/'midi').glob('[0-9][0-9].mid'):shutil.copyfile(p,bgm/'midi'/p.name)
        tracks=json.loads((music/'verification.json').read_text())['tracks']
        names={int(line.split('\t')[0]):line.split('\t')[1].strip() for line in (music/'patch-names.tsv').read_text().splitlines()}
        roles=['주선율','리듬 화음','베이스','아르페지오','대선율','스트링','벨','브라스','드럼']
        grooves={'march':'행진곡','swing':'스윙','ska':'스카','disco':'디스코','reel':'릴 댄스','electro':'일렉트로','latin':'라틴','waltz':'왈츠','funk':'펑크','fanfare':'팡파르'}
        grooves.update(clock='시계 왈츠',five='5박자 재즈',polka='폴카',lake='호수의 자장가',rocket='신스 록',island_reggae='섬 레게',island_calypso='칼립소',island_lullaby='항구의 자장가')
        for track in tracks:
            track['instruments']=[dict(role=roles[int(ch)-1],name=names[program] if int(ch)!=9 else 'MT-32 Rhythm Set') for ch,program in track['programs'].items()]
            if track['groove'].startswith('island_'):
                track['instruments'][3]['role']='응답 선율'
                track['instruments'][-1]['name']='봉고와 킥' if track['id']==3 else '봉고'
            track['rhythm']=grooves[track['groove']]
            track['key']=['C','C♯','D','E♭','E','F','F♯','G','A♭','A','B♭','B'][track['tonic_midi']%12]+(' 단조' if track['mode']=='minor' else ' 장조')
            track['midi_bytes']=(music/track['midi']).stat().st_size
        (bgm/'tracks.json').write_text(json.dumps(tracks,ensure_ascii=False,indent=2)+'\n')
    print('Motion review:',OUTPUT)

if __name__=='__main__':main()
