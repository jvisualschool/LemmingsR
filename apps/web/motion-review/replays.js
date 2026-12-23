// Each interval is a real Fun level with the repository's winning inputs,
// except for the entrance (no input) and the explicitly recorded nuke.
const clips = [
    ['입구 열림 → 낙하 → 착지 → 걷기', 1, 31, 83, 0, ''],
    ['벽에 닿아 방향 전환', 1, 111, 139, 2],
    ['길 막기 → 뒤따르던 레밍스 방향 전환', 3, 209, 246, 1],
    ['걷기 → 턱 넘기 → 걷기', 1, 185, 210, 1],
    ['등반 → 기어오르기 → 걷기', 4, 440, 485, 0],
    ['등반 실패 → 뒤로 낙하', 4, 202, 236, 2],
    ['낙하 → 우산 펴기 → 착지', 2, 180, 237, 0],
    ['긴 낙하 → 바닥 충격', 16, 797, 845, 10],
    ['계단 놓기 → 마지막 블록 → 어깨 으쓱', 7, 582, 800, 3],
    ['기술 배정 → 땅 파기', 1, 54, 105, 0],
    ['기술 배정 → 수평 굴착', 5, 158, 218, 0],
    ['기술 배정 → 대각 굴착', 4, 76, 134, 0],
    ['폭발 초읽기 → 웅크리기 → 폭발 잔해', 6, 155, 278, 0],
    ['전체 폭발 지시 → 연쇄 폭발', 1, 116, 255, 0, '120 0 Nuke'],
    ['물에 닿기 → 물속으로 가라앉기', 24, 477, 526, 1],
    ['불에 닿기 → 소멸', 9, 195, 249, 1],
    ['함정 발동 → 포획', 17, 251, 303, 7],
    ['지형 밖으로 낙하', 12, 311, 350, 2],
    ['문 진입 → 계단 내려가기 → 구조', 1, 480, 510, 0],
];
const panel = document.querySelector('#replays');
const select = panel.querySelector('select'), button = panel.querySelector('button');
const slider = panel.querySelector('input'), output = panel.querySelector('output');
const ctx = panel.querySelector('canvas').getContext('2d');
const stage = document.createElement('canvas');
stage.width = 1920; stage.height = 1080;
const stageCtx = stage.getContext('2d');
for (const [i, [name, level]] of clips.entries()) select.add(new Option('Fun '+String(level).padStart(2,'0')+' / '+name,i));
const base = new URL('./runtime/', import.meta.url);
const fetcher = (name, options) => fetch(new URL(name, base), options);
let engine, game, renderer, commands, tick, cursor, clip, timer, generation = 0;
let queue = Promise.resolve();

async function initialize() {
    const [wasm, {loadBundled}, {ProgressiveHdLoader}, {HdCanvas}] = await Promise.all([
        import('./runtime/pkg/lemmings_web.js'), import('./runtime/bundled.js'),
        import('./runtime/progressive-hd.js'), import('./runtime/hd.js')
    ]);
    await wasm.default();
    const [bank, inputs] = await Promise.all([loadBundled(wasm.WebAssets, fetcher, true),
        fetcher('inputs.json').then(r => { if (!r.ok) throw Error(r.status); return r.json(); })]);
    return {bank, inputs, WebGame:wasm.WebGame, HdCanvas, loader:new ProgressiveHdLoader({fetcher, cacheStorage:null})};
}

function stop() {
    clearInterval(timer); timer = null; button.textContent = '재생';
}
function seek(target) {
    if (target < tick) { game.restart_level(); renderer.invalidate(); tick = cursor = 0; }
    const advance = n => { while (n > tick) { const end = Math.min(n,tick+1000); game.step(end-tick); tick = end; } };
    while (cursor < commands.length && commands[cursor].t < target) {
        const cmd = commands[cursor++]; advance(cmd.t); game.command(cmd.op, cmd.arg);
    }
    advance(target);
    const actor = JSON.parse(game.state()).session.actors.find(a => a.id === clip[4]);
    const x = actor?.x ?? 728, y = actor?.y ?? 53;
    let camera = JSON.parse(game.view_state()).camera;
    for (let n=0; n<100 && Math.abs(x-160-camera)>16; n++) {
        game.key(x-160 > camera ? 'ArrowRight' : 'ArrowLeft', false);
        const next = JSON.parse(game.view_state()).camera;
        if (next === camera) break;
        camera = next;
    }
    renderer.draw(stageCtx);
    const clamp = (v,min,max) => Math.min(max,Math.max(min,v));
    ctx.drawImage(stage,clamp((x-camera)*6-216,0,1488),clamp(y*6-122,0,766),432,194,0,0,720,324);
    slider.value = tick; output.textContent = (tick-clip[2]+1)+' / '+(clip[3]-clip[2]+1);
    panel.dataset.action = actor?.removed || actor?.action || 'Entrance';
}
function load() {
    const token = ++generation, selected = +select.value;
    stop(); button.disabled = slider.disabled = true; panel.dataset.state = 'loading'; output.textContent = '불러오는 중';
    queue = queue.then(async () => {
        if (token !== generation) return;
        engine ||= await initialize();
        if (token !== generation) return;
        game?.free(); game = new engine.WebGame('builder','reference');
        clip = clips[selected];
        game.load_original_rank(engine.bank,'fun',clip[1]);
        await engine.loader.load(game);
        if (token !== generation) return;
        renderer = new engine.HdCanvas(game);
        const text = clip[5] ?? engine.inputs['fun-'+String(clip[1]).padStart(2,'0')];
        if (text == null) throw Error('레벨 입력 기록이 없습니다');
        commands = text.trim().split(/\n/).filter(Boolean).map(line => {
            const [t,,op,arg] = line.trim().split(/\s+/); return {t:+t,op,arg:+(arg||0)};
        });
        tick = cursor = 0; slider.min = clip[2]; slider.max = clip[3]; seek(clip[2]);
        button.disabled = slider.disabled = false; panel.dataset.state = 'ready';
    }).catch(err => {
        if (token === generation) { panel.dataset.state = 'error'; output.textContent = '장면 로드 실패: '+err; }
    });
}
select.addEventListener('change',load);
panel.addEventListener('toggle',() => {
    if (!panel.open) stop();
    else if (!game || panel.dataset.state === 'error') load();
});
button.addEventListener('click',() => {
    if (timer) return stop();
    if (tick >= clip[3]) seek(clip[2]);
    button.textContent = '일시정지';
    timer = setInterval(() => { seek(tick+1); if (tick>=clip[3]) stop(); },1000/17);
});
slider.addEventListener('input',() => { stop(); seek(+slider.value); });
if (location.hash === '#replays') panel.open = true;
