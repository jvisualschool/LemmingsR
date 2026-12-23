"""Original MT-32 game scores, with authored themes and editable MIDI (#262).

No external MIDI, song recordings or sampled loops are read by this composer.
MIDI channels 2..9 use the actual MT-32 patch map, channel 10 is percussion.
"""
import hashlib
import json
import math
import struct
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'music/mt32-original'
PPQ=480
# title, BPM, tonic, mode, groove, lead, accompaniment, arp, bass, counter,
# two independently authored thematic phrases, diatonic chord roots
SCORES=[
 ('배낭 소풍 행진곡',136,60,'major','march',88,0,51,64,72,[0,2,4,3,2,6,4,1,2,4,7,6,4,3,1,0],[7,5,4,2,3,6,5,3,4,7,9,8,6,4,2,1],[0,3,1,4,0,5,3,4]),
 ('삽질 스윙',144,67,'major','swing',82,7,97,64,90,[2,4,1,0,5,4,2,6,7,4,3,1,2,6,5,4],[4,6,8,7,5,3,4,2,6,9,7,5,4,2,1,0],[0,5,1,4,2,5,1,4]),
 ('우산 타고 하늘 산책',146,62,'major','ska',72,59,104,66,88,[4,2,5,7,6,4,1,3,2,5,4,0,1,4,6,7],[9,7,6,4,8,6,5,3,7,5,4,2,6,4,1,0],[0,4,5,3,0,1,3,4]),
 ('수정 동굴 디스코',138,64,'major','disco',97,3,22,28,48,[0,4,3,6,2,5,7,4,8,7,5,2,3,6,4,1],[7,9,8,6,4,5,3,7,6,8,9,11,7,5,2,0],[0,2,5,3,1,4,0,4]),
 ('다리 놓는 친구들',152,65,'major','reel',52,15,16,64,74,[0,1,4,2,5,3,6,4,2,0,3,1,4,6,5,2],[7,4,6,3,5,2,4,1,2,5,8,6,7,9,5,4],[0,3,0,4,5,3,1,4]),
 ('용수철 부츠',156,69,'major','electro',47,24,99,29,44,[0,0,3,4,6,2,5,4,1,1,4,6,7,5,2,3],[7,6,4,8,9,5,7,6,4,3,5,2,6,4,1,0],[0,5,3,4,0,2,3,4]),
 ('복셀 바위 축제',142,58,'major','latin',104,0,59,66,88,[4,0,2,5,3,6,4,7,5,2,4,1,3,0,2,4],[7,4,8,6,5,9,7,4,6,3,5,2,4,1,2,0],[0,1,4,0,5,1,3,4]),
 ('언덕 위 회전목마',180,62,'major','waltz',15,51,101,64,72,[0,4,2,5,3,1,4,7,5,8,6,4,2,5,3,0],[7,9,6,8,5,7,4,6,3,5,2,4,1,3,2,0],[0,2,3,0,5,1,4,0]),
 ('달빛 지름길',132,64,'minor','funk',19,3,98,68,78,[0,3,2,5,4,1,6,4,2,5,3,0,4,7,6,2],[7,4,8,6,3,5,9,7,6,4,2,5,3,1,4,0],[0,3,5,4,0,2,1,4]),
 ('출구 앞 승리 퍼레이드',154,62,'major','fanfare',95,0,101,66,88,[0,4,7,6,4,2,5,3,1,4,6,8,7,5,3,2],[7,9,11,8,6,4,7,5,3,6,8,9,7,4,2,0],[0,3,4,0,5,3,1,4]),
 ('태엽 시계탑의 종',112,67,'major','clock',22,51,16,56,84,[0,4,7,6,2,1,4,3,1,5,3,2,6,4,2,0],[9,5,8,4,7,3,6,2,4,1,5,3,2,4,1,0],[0,5,2,4,1,3,4,0]),
 ('광차는 다섯 박자',148,62,'minor','five',78,3,19,68,90,[0,2,3,1,0,4,2,-1,3,6,5,2,1,4,3,0],[7,4,2,5,8,7,3,2,5,4,1,3,6,2,1,0],[0,3,5,4,0,6,1,4]),
 ('버섯 숲의 폴카',126,65,'major','polka',15,59,51,94,82,[4,2,0,2,3,5,4,1,0,3,2,6,5,4,2,0],[7,6,4,2,8,5,3,1,5,2,4,1,3,5,2,0],[0,4,0,3,1,4,3,0]),
 ('별빛 지하 호수',88,69,'minor','lake',77,57,38,70,54,[4,5,7,3,2,4,1,0,2,3,6,5,2,1,0,-1],[7,9,8,6,4,5,3,2,5,6,3,4,2,1,2,0],[0,5,3,6,2,5,4,0]),
 ('로켓 장화 질주',166,60,'major','rocket',44,61,47,29,89,[0,2,5,4,7,3,6,2,4,1,5,3,8,7,4,0],[7,4,9,6,11,8,5,2,6,3,7,4,5,2,1,0],[0,2,3,4,5,1,4,0]),
]

def vlq(value):
    data=[value&127];value>>=7
    while value:data.insert(0,(value&127)|128);value>>=7
    return bytes(data)

def track(events,end):
    result=bytearray();previous=0
    for time,priority,message in sorted(events,key=lambda e:(e[0],e[1])):
        tick=max(previous,round(time*PPQ));result.extend(vlq(tick-previous));result.extend(message);previous=tick
    result.extend(vlq(max(previous,round(end*PPQ))-previous)+b'\xff\x2f\x00')
    return b'MTrk'+struct.pack('>I',len(result))+result

def midi(path,parts,bpm,meter,end,channels=None):
    tempo=round(60_000_000/bpm)
    chunks=[track([(0,0,b'\xff\x51\x03'+tempo.to_bytes(3,'big')),(0,0,bytes([255,88,4,meter,2,24,8]))],end)]
    for ch,part in parts.items():
        if channels is not None and ch not in channels:continue
        name=part['name'].encode();events=[(0,0,b'\xff\x03'+vlq(len(name))+name)]
        for controller,value in [(7,part['volume']),(10,part['pan']),(91,35)]:events.append((0,0,bytes([176+ch,controller,value])))
        if ch!=9:events.append((0,0,bytes([192+ch,part['program']])))
        for start,duration,pitch,velocity in part['notes']:
            events.extend([(start,2,bytes([144+ch,pitch,velocity])),(start+duration,1,bytes([128+ch,pitch,0]))])
        chunks.append(track(events,end))
    path.write_bytes(b'MThd'+struct.pack('>IHHH',6,1,len(chunks),PPQ)+b''.join(chunks))

# Each arrangement uses the existing song's scale, chord roots and two themes.
ISLAND_SCORES = {
    3: ('island_reggae', 94, [72, 59, 70, 104]),
    7: ('island_calypso', 128, [104, 60, 66, 76]),
    9: ('island_lullaby', 80, [82, 104, 56, 73]),
}


def island_bar(groove, bar, meter, chord, theme, pitch, note):
    start = bar * meter
    root, third, fifth = chord
    if groove == 'island_reggae':
        melody = [(0, .85), (1.5, .36), (2, 1.25)] if bar%2==0 else [(.5,.7),(1.75,.4),(2.5,1.1)]
        chops = [.5, 1.5, 2.5, 3.5]
        bass = [(0,root,.85),(1.75,fifth,.44),(2.5,root,.9)]
        drums = [(1,61,85),(1.75,60,64),(2,36,98),(3.5,60,83)]
    elif groove == 'island_calypso':
        melody = [(0,.3),(.75,.35),(1.5,.35),(2.25,.52),(3.25,.34)]
        chops = [.75, 2.25, 3.5]
        bass = [(0,root,.56),(1.5,fifth,.46),(2.75,third,.34),(3.5,fifth,.34)]
        drums = [(0,61,95),(.5,60,65),(1.5,61,89),(2.25,60,82),(2.75,61,63),(3.5,60,88)]
    else:
        melody = [(0,1.35),(1.75,.45),(2.5,.4)] if bar%2==0 else [(0,.65),(1,1.65)]
        chops = [0, 1.5, 2.5]
        bass = [(0,root,1.65),(2,fifth,.75)]
        drums = [(.75,61,55),(2.5,60,65)] if bar%2 else [(0,61,66),(1.5,60,53)]
    for j,(offset,length) in enumerate(melody):
        degree=theme[(bar%4*4+j)%len(theme)]
        if bar==39:
            degree=[fifth,third,root,root,root][j]
        note(1,start+offset,length,pitch(degree),94-6*(j%2))
    for j,offset in enumerate(chops):
        if groove=='island_lullaby':
            note(2,start+offset,.48,pitch(chord[j]),68)
        else:
            for degree in chord[1:]:
                note(2,start+offset,.16,pitch(degree),74)
    for offset,degree,length in bass:
        note(3,start+offset,length,pitch(degree,-2),92)
    if bar%4==3 or 16<=bar<24:
        for j,offset in enumerate([.5,1.5,2.25]):
            note(4,start+offset,.32,pitch(chord[(bar+j)%3],1),77)
    for offset,drum,velocity in drums:
        note(9,start+offset,.095,drum,velocity)
    if bar%8==7:
        for j in range(3):
            note(9,start+meter-.75+j*.25,.08,60+j%2,68+8*j)


# Per-groove melody onsets, chord stabs, bass and percussion (quarter-note beats).
NEW_GROOVES = {
 'clock': (3, [0,.5,1.5,2.25], [1,2], [0,1.5], [(0,36),(.5,37),(1.5,37),(2.5,42)]),
 'five': (5, [0,.75,1.5,2.5,3,4.25], [.5,2,3.5], [0,1.5,3,4], [(0,36),(1,42),(2,38),(3,36),(4,38)]),
 'polka': (2, [0,.5,1,1.75], [.5,1.5], [0,1], [(0,36),(.5,42),(1,38),(1.5,42)]),
 'lake': (3, [0,1.5,2.5], [0], [0,2], [(0,36),(2,51)]),
 'rocket': (4, [0,.25,1,1.75,2.5,3.25], [.75,2.25,3.5], [0,.75,2,2.75], [(0,36),(.5,42),(1,38),(1.75,36),(2.5,46),(3,38),(3.5,42)]),
}


def new_bar(groove,bar,chord,theme,pitch,note):
    meter, lead, chops, bass, drums = NEW_GROOVES[groove]
    start = bar*meter
    for i, beat in enumerate(lead):
        if bar%4==3 and i==len(lead)-1: continue
        degree = theme[(bar*3+i)%len(theme)] if bar<39 else (4,2,0,0,0,0)[i]
        end = lead[i+1] if i+1<len(lead) else meter
        note(1,start+beat,(end-beat)*(.92 if groove=='lake' else .71),pitch(degree),93-i%3*5)
    for beat in chops:
        for d in chord[1:]: note(2,start+beat,.96 if groove=='lake' else .21,pitch(d),67)
    for i,beat in enumerate(bass):
        note(3,start+beat,.8 if groove=='lake' else .43,pitch(chord[(i*2)%3],-2),89)
    for i in range(meter):
        if bar%4 in (1,2) or groove in ('lake','clock'):
            note(4,start+i+.25,.28,pitch(chord[(bar+i)%3],1),60)
    if bar%4>=2:
        note(5,start,meter*.58,pitch(theme[(bar+5)%len(theme)]),75)
    if 16<=bar<24 or bar>=32:
        note(6,start,meter*.8,pitch(chord[0]),54)
    if bar%8==0: note(7,start,.45,pitch(chord[2],1),67)
    if bar%8==7: note(8,start+meter-1,.51,pitch(chord[2]),70)
    for beat,key in drums: note(9,start+beat,.11,key,65 if key in (42,51) else 89)


def score_parts(spec,index):
    title,bpm,tonic,mode,groove,lead,comp,arp,bass,counter,a,b,progression=spec
    island=ISLAND_SCORES.get(index)
    if island:
        groove,bpm,_=island
    meter=3 if groove in ('waltz','island_lullaby') else 4
    if groove in NEW_GROOVES: meter=NEW_GROOVES[groove][0]
    scale=[0,2,3,5,7,8,11] if mode=='minor' else [0,2,4,5,7,9,11]
    def pitch(degree,octave=0):
        octaves,n=divmod(degree,7);return tonic+scale[n]+12*(octaves+octave)
    patches={1:lead,2:comp,3:bass,4:arp,5:counter,6:48,7:101,8:95,9:0}
    roles=['Theme','Rhythm chords','Bass','Arpeggio','Countermelody','Strings','Bells','Brass accents','Drums']
    volumes=[105,78,105,70,82,60,62,74,110];pans=[61,38,64,90,78,48,104,68,64]
    parts={ch:dict(name=roles[ch-1],program=patches[ch],volume=volumes[ch-1],pan=pans[ch-1],notes=[]) for ch in range(1,10)}
    if island:
        patches=dict(zip((1,2,3,4),island[2]))
        patches[9]=0
        parts={ch:parts[ch] for ch in patches}
        for ch,program in patches.items():
            parts[ch]['program']=program
        parts[4]['name']='Answering phrases'
    def note(ch,start,duration,n,velocity=85):
        assert 0<=n<=127
        parts[ch]['notes'].append([round(start+.12,5),round(duration,5),n,max(1,min(127,int(velocity)))])
    bars=40
    for bar in range(bars):
        start=bar*meter;degree=progression[bar%8];chord=[degree,degree+2,degree+4]
        bridge=24<=bar<28;final=bar>=36;theme=b if 16<=bar<24 else a
        if groove in NEW_GROOVES:
            new_bar(groove,bar,chord,theme,pitch,note)
            continue
        if island:
            island_bar(groove,bar,meter,chord,theme,pitch,note)
            continue
        if groove=='swing':positions=[0,2/3,1,5/3,2,8/3,3,11/3]
        elif groove in ('funk','electro'):positions=[0,.25,.75,1.5,2,2.25,2.75,3.5]
        elif groove in ('latin','ska'):positions=[0,.5,1.5,2,2.5,3.5]
        else:positions=[i*.5 for i in range(meter*2)]
        for j,offset in enumerate(positions):
            if bridge and j%2:continue
            if j==len(positions)-1 and bar%4 in (1,3):continue
            d=theme[(bar%4*5+j)%len(theme)]
            if bar%8>=4:d+=2 if j%3==0 else 0
            if final:d=[4,2,1,0][min(3,bar-36)]+(7 if j<2 and bar<39 else 0)
            if offset in (0,2):d=min([c+o*7 for c in chord for o in [-1,0,1]],key=lambda c:abs(c-d))
            length=(positions[j+1]-offset if j+1<len(positions) else meter-offset)*.82
            note(1,start+offset,length,pitch(d,1 if lead in [72,74,97,104,101] else 0),98+(8 if offset%1==0 else -3))
        # Voiced offbeat chords, with a lighter breakdown before the last chorus.
        chord_hits=[1,2] if meter==3 else [.5,1.5,2.5,3.5] if groove in ('ska','latin','funk') else [0,1.5,3]
        if bridge:chord_hits=[0]
        for offset in chord_hits:
            for d in chord:note(2,start+offset,.22 if groove in ('ska','funk') else .45,pitch(d),65+bar%3*3)
        bass_positions=[0,1,2] if meter==3 else [0,.75,1.5,2,2.75,3.5]
        for j,offset in enumerate(bass_positions):
            d=[degree,degree+4,degree+7,degree,degree+2,degree+4][j]
            note(3,start+offset,.37 if groove!='swing' else .55,pitch(d,-2),97 if j in (0,3) else 83)
        if not bridge:
            for j in range(meter*2):
                d=chord[[0,1,2,1,0,2,1,2][j]]
                note(4,start+j*.5+.015,.19,pitch(d,1),58+(j%3)*4)
        if bar%4 in (2,3) or 16<=bar<24:
            for j,offset in enumerate([.5,1.5,2.5] if meter==3 else [0,1.5,2.5,3.25]):
                note(5,start+offset,.4,pitch(chord[(j+bar)%3],0),69 if not bridge else 87)
        if bar%8>=4 and not bridge:
            for d in [chord[0],chord[2]]:note(6,start,meter*.78,pitch(d),52)
        if bar%4==0:
            note(7,start,.6,pitch(degree+7,1),68)
        if bar in [0,8,16,28,32,36,39]:
            for d in chord:note(8,start,.35,pitch(d),82)
        # Drum grooves are written notes, not sampled loops.
        for j in range(meter*2):
            offset=j*.5
            if groove=='swing' and j%2:offset+=1/6
            note(9,start+offset,.08,42 if j%4!=3 else 46,70 if j%2==0 else 50)
        kick=[0,2] if meter==4 else [0]
        if groove in ('electro','disco'):kick=list(range(meter))
        elif groove in ('latin','funk'):kick=[0,1.5,2.75]
        for offset in kick:note(9,start+offset,.12,36,108)
        for offset in ([1,3] if meter==4 else [2]):note(9,start+offset,.1,38,100 if not bridge else 72)
        if groove in ('latin','ska'):
            for offset in [.75,1.75,2.75]:note(9,start+offset,.09,56,63)
        if bar%8==7:
            for j in range(4):note(9,start+meter-1+j*.25,.12,[38,45,48,41][j],82+j*6)
        if bar in (0,8,16,28,36):note(9,start,.4,49,93)
    return parts, bpm, meter, bars, groove


def compose(spec,index):
    title, tonic, mode = spec[0], spec[2], spec[3]
    a, b = spec[10:12]
    parts,bpm,meter,bars,groove=score_parts(spec,index)
    patches={ch:part['program'] for ch,part in parts.items()}
    island=index in ISLAND_SCORES
    end=bars*meter+.12
    filename=f'{index:02d}'
    (OUT/'midi').mkdir(parents=True,exist_ok=True)
    midi(OUT/'midi'/f'{filename}.mid',parts,bpm,meter,end)
    stems={'music':[1,2,4,5,6,7,8],'bass':[3],'drums':[9]}
    for name,channels in stems.items():midi(OUT/'midi'/f'{filename}-{name}.mid',parts,bpm,meter,end,channels)
    return dict(id=index,title=title,bpm=bpm,meter=f'{meter}/4',mode=mode,tonic_midi=tonic,groove=groove,bars=bars,seconds=round(end*60/bpm,3),midi=f'midi/{filename}.mid',mp3=f'mp3/{filename}.mp3',programs=patches,theme_a=a,theme_b=b,note_count=sum(len(p['notes']) for p in parts.values()),midi_sha256=hashlib.sha256((OUT/'midi'/f'{filename}.mid').read_bytes()).hexdigest())

def main():
    scores=[compose(spec,index) for index,spec in enumerate(SCORES,1)]
    assert len({s['midi_sha256'] for s in scores})==len(SCORES)
    (OUT/'scores.json').write_text(json.dumps(scores,ensure_ascii=False,indent=2)+'\n')
    print('Composed',len(scores),'original scores,',sum(s['note_count'] for s in scores),'notes')

if __name__=='__main__':main()
