"""Record the third comparison column using actual WebGame ticks and HdCanvas pixels.

The web runtime and licensed terrain snapshots stay under ignored assets/local.
Requires Playwright and a local Chromium browser.
"""
import base64
import contextlib
from functools import partial
from http.server import SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright
from serve_explorer import GameServer

# Action, Fun level, actor id, first tick, last tick (inclusive).
SCENES = [
    ('Walking', 1, 1, 112, 119), ('Jumping', 1, 1, 194, 204),
    ('Digging', 1, 0, 66, 81), ('Climbing', 4, 0, 400, 407),
    ('Drowning', 24, 1, 496, 511), ('Hoisting', 4, 0, 463, 470),
    ('Building', 7, 3, 593, 608), ('Bashing', 5, 0, 173, 204),
    ('Mining', 4, 0, 83, 106), ('Falling', 2, 0, 188, 191),
    ('Umbrella', 2, 0, 194, 209), ('Splatting', 16, 10, 819, 834),
    ('Exiting', 1, 0, 493, 500), ('Vaporizing', 9, 1, 215, 228),
    ('Blocking', 3, 0, 207, 222), ('Shrugging', 7, 3, 780, 787),
    ('OhNo', 6, 0, 238, 253), ('Explosion', 6, 0, 254, 273),
    ('Celebration', 1, 0, 665, 680),
]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def record(output, rows):
    rows_by_kind = {row['kind']: row for row in rows}
    assert set(rows_by_kind) == {s[0] for s in SCENES}
    with GameServer(('127.0.0.1', 0), partial(QuietHandler, directory=output)) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        chrome = Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
        with contextlib.ExitStack() as stack:
            stack.callback(server.shutdown)
            browser = pw.chromium.launch(executable_path=str(chrome) if chrome.is_file() else None)
            stack.callback(browser.close)
            page = browser.new_page()
            page.goto(f'http://127.0.0.1:{server.server_port}/runtime/inputs.json')
            page.evaluate("""async () => {
                const m=await import('/runtime/pkg/lemmings_web.js'); await m.default();
                const {loadBundled}=await import('/runtime/bundled.js');
                const {HdCanvas}=await import('/runtime/hd.js');
                const {ProgressiveHdLoader}=await import('/runtime/progressive-hd.js');
                const {ResultPanel}=await import('/runtime/result-panel.js');
                const fetcher=(path,options)=>fetch(new URL(path,location.href),options);
                const bank=await loadBundled(m.WebAssets,fetcher,true);
                const inputs=await (await fetcher('inputs.json')).json();
                const loader=new ProgressiveHdLoader({fetcher,cacheStorage:null});
                window.record=async ([kind,level,id,start,end])=>{
                    const g=new m.WebGame('builder','reference');
                    try {
                        g.load_original_rank(bank,'fun',level); await loader.load(g);
                        const renderer=new HdCanvas(g), stage=document.createElement('canvas'), out=document.createElement('canvas');
                        stage.width=1920;stage.height=1080;out.width=360;out.height=216;
                        const ctx=out.getContext('2d'), scene=stage.getContext('2d');
                        const events=inputs['fun-'+String(level).padStart(2,'0')].trim().split(/\\n/).filter(Boolean).map(l=>l.split(/\\s+/));
                        let tick=0,i=0, panel, targetX, targetY;
                        const frames=[], actions=new Set(), drawn=new Set();
                        for(let t=start;t<=end;t++) {
                            while(i<events.length && +events[i][0]<t){
                                const [step,,op,arg]=events[i++];g.step(+step-tick);tick=+step;g.command(op,+(arg||0));
                            }
                            g.step(t-tick);tick=t;
                            const state=JSON.parse(g.state()), actor=state.session.actors.find(a=>a.id===id);
                            if(!actor)throw Error(kind+': missing actor');actions.add(actor.action);
                            targetX=actor.x;targetY=actor.y;
                            let cam=JSON.parse(g.view_state()).camera;
                            for(let j=0;j<100 && Math.abs(targetX-160-cam)>16;j++){
                                g.key(targetX-160>cam?'ArrowRight':'ArrowLeft',false);
                                const next=JSON.parse(g.view_state()).camera;if(next===cam)break;cam=next;
                            }
                            renderer.draw(scene);
                            const info=JSON.parse(g.hd_info());
                            if(info.missing_actor_frames.length)throw Error(kind+': missing HD frame');
                            for(const [slot,frame] of info.hd_actor_frames)drawn.add(slot+'/'+frame);
                            const span=kind==='Explosion'?630:252;
                            const sy=Math.max(0,Math.min(960-span*.6,targetY*6-span*.4));
                            const sx=Math.max(0,Math.min(1920-span,(targetX-cam)*6-span/2));
                            ctx.drawImage(stage,sx,sy,span,span*.6,0,0,360,216);
                            if(kind==='Celebration'){
                                if(state.completion.phase!=='Won')throw Error('victory state missing');
                                if(!panel){panel=new ResultPanel(document.createElement('div'),()=>{});await panel.image.decode();}
                                panel.paint(t-start);ctx.fillStyle='#172438';ctx.fillRect(0,0,360,216);
                                ctx.drawImage(panel.canvas,86,13,188,188);
                            }
                            frames.push(out.toDataURL('image/webp',.95).split(',')[1]);
                        }
                        return {frames,actions:[...actions],drawn:[...drawn]};
                    } finally {g.free()}
                }
            }""")
            for kind, level, actor, start, end in SCENES:
                result = page.evaluate('args => window.record(args)', [kind, level, actor, start, end])
                action = {'Explosion':'Exploding','Umbrella':'Floating'}.get(kind, kind)
                if kind != 'Celebration' and action not in result['actions']:
                    raise ValueError(f"{kind}: actor was {result['actions']}")
                if kind == 'Explosion' and not all(f'27/{i}' in result['drawn'] for i in range(20)):
                    raise ValueError('Incomplete explosion playback: '+str(result['drawn']))
                folder = Path('frames') / kind / 'live'
                (output/folder).mkdir(parents=True, exist_ok=True)
                files = []
                for i, data in enumerate(result['frames']):
                    file = folder / f'{i:02d}.webp'
                    (output/file).write_bytes(base64.b64decode(data))
                    files.append(file.as_posix())
                rows_by_kind[kind]['live'] = dict(files=files, level=level, actor=actor, first=start, last=end)
