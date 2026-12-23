"""Render new scores with local Munt ROMs and mix music, bass and drum stems."""
import concurrent.futures
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MUSIC=ROOT/'music/mt32-original'
WORK=ROOT/'assets/local/issue-262-audio'
ROM=ROOT/'assets/local/dev-tools/mt32-roms'
MUNT=ROOT/'assets/local/dev-tools/munt-build/mt32emu_smf2wav/mt32emu-smf2wav'

def run(args):
    return subprocess.run([str(x) for x in args],capture_output=True,text=True,check=True)

def loudness(path):
    result=run(['ffmpeg','-hide_banner','-nostdin','-i',path,'-af','loudnorm=I=-18:TP=-1.5:LRA=10:print_format=json','-f','null','-'])
    return json.JSONDecoder().raw_decode(result.stderr[result.stderr.rfind('{'):])[0]

def render(score):
    number=f"{score['id']:02d}";stems=[]
    for stem in ['music','bass','drums']:
        source=MUSIC/'midi'/f'{number}-{stem}.mid'
        digest=hashlib.sha256(source.read_bytes()).hexdigest()
        wav=WORK/f'{number}-{stem}-{digest[:16]}.wav'
        log=wav.with_suffix('.log')
        if not wav.exists() or not log.exists():
            with tempfile.TemporaryDirectory(dir=WORK) as folder:
                output=Path(folder)/'render.wav'
                result=run([MUNT,'-m',ROM,'-i','mt32_1_07','-p','48000','-a','2','-r','1','--output-sample-format=1','--src-quality=3','-o',output,source])
                text=result.stdout+result.stderr
                assert 'Using ROMs for machine mt32_1_07.' in text
                assert not re.search(r'failed|error|invalid|overrun',text,re.I),text
                output.replace(wav)
                log.write_text(text)
        stems.append(wav)
    mixed=WORK/f'{number}-mix.wav';duration=score['seconds']+2.4
    filt=(f'[0:a]highpass=f=85,volume=1[m];[1:a]equalizer=f=110:t=q:w=0.8:g=3,volume=1.15[b];'
          f'[2:a]acompressor=threshold=0.2:ratio=2.5:attack=5:release=100,volume=1.45[d];'
          f'[m][b][d]amix=inputs=3:normalize=0,atrim=end={duration},afade=t=out:st={duration-1.8}:d=1.8[out]')
    run(['ffmpeg','-y','-hide_banner','-nostdin','-v','error','-i',stems[0],'-i',stems[1],'-i',stems[2],'-filter_complex',filt,'-map','[out]','-c:a','pcm_f32le',mixed])
    measured=loudness(mixed)
    filt=(f"loudnorm=I=-18:TP=-1.5:LRA=10:linear=true:measured_I={measured['input_i']}:"
          f"measured_TP={measured['input_tp']}:measured_LRA={measured['input_lra']}:measured_thresh={measured['input_thresh']}:offset={measured['target_offset']}")
    dest=MUSIC/score['mp3'];dest.parent.mkdir(parents=True,exist_ok=True)
    run(['ffmpeg','-y','-hide_banner','-nostdin','-v','error','-i',mixed,'-af',filt,'-ar','44100','-ac','2','-c:a','libmp3lame','-b:a','192k',
         '-metadata',f"title={score['title']}",'-metadata','artist=Oh My Lemmings Original Music','-metadata','album=Backpack Adventures',
         '-metadata',f"track={score['id']}",'-metadata','comment=New MIDI composition, Munt MT-32 v1.07, no borrowed songs or audio loops',dest])
    info=json.loads(run(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,channels,sample_rate','-of','json',dest]).stdout)
    run(['ffmpeg','-nostdin','-v','error','-xerror','-i',dest,'-f','null','-'])
    level=loudness(dest);assert -20<float(level['input_i'])<-16 and float(level['input_tp'])<-.3
    assert info['streams'][0]['sample_rate']=='44100' and info['streams'][0]['channels']==2
    silence=run(['ffmpeg','-hide_banner','-nostdin','-i',dest,'-af','silencedetect=n=-55dB:d=1','-f','null','-']).stderr
    starts=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',silence)]
    assert all(t>score['seconds'] for t in starts),starts
    result={**score,'duration_seconds':float(info['format']['duration']),'bytes':dest.stat().st_size,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'lufs':float(level['input_i']),'true_peak':float(level['input_tp']),'decode':'PASS','silence_check':'PASS'}
    print(json.dumps({k:result[k] for k in ['id','title','duration_seconds','lufs','true_peak']},ensure_ascii=False),flush=True)
    return result

def main():
    WORK.mkdir(parents=True,exist_ok=True)
    scores=json.loads((MUSIC/'scores.json').read_text())
    previous=MUSIC/'verification.json'
    known={t['id']:t for t in json.loads(previous.read_text())['tracks']} if previous.exists() else {}
    def current(score):
        item=known.get(score['id'])
        audio=MUSIC/score['mp3']
        if (item and item['midi_sha256']==score['midi_sha256'] and audio.exists()
                and hashlib.sha256(audio.read_bytes()).hexdigest()==item['sha256']):
            return item
        return render(score)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:tracks=list(pool.map(current,scores))
    version=run([MUNT,'--help']).stdout.splitlines()[:5]
    report=dict(renderer=version,rom_machine='mt32_1_07',stems=['music','bass','drums'],tracks=tracks)
    (MUSIC/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(f'All {len(tracks)} tracks passed.')

if __name__=='__main__':main()
