import init, { WebGame, WebAudio, WebAssets } from './pkg/lemmings_web.js';
import { FramePump } from './host.js';
import { AudioHost } from './audio.js';
import { GameInput, readFiles } from './controls.js';
import { loadBundled } from './bundled.js';
import { HdCanvas } from './hd.js';
import { HdLoader } from './hd-loader.js?v=2';
import { ProgressiveHdLoader } from './progressive-hd.js';
import { DownloadProgress, readDownload } from './download.js';
import { FrameFeedback } from './frame-feedback.js';
import { WebRenderer } from './renderer.js';
import { StagePicker } from './stage-picker.js';
import { ResultPanel } from './result-panel.js';
import { setIcon } from './icon-controls.js';
import { AUDIO_SETTINGS_KEY, readAudioSettings, saveAudioSettings, readSoundMuted, saveSoundMuted } from './audio-settings.js';

const canvas = document.querySelector('#game');
let renderer;
const resultPanel = new ResultPanel(canvas.parentElement, name => attempt(() => action(name)));
function rendererChanged() {
    if (!renderer) return;
    if (game) { feedback.reset(); needsDraw = true; queueMicrotask(() => draw()); }
}
const status = document.querySelector('#status');
const scene = document.querySelector('#scene');
const returnToGame = document.querySelector('#return-to-game');
const pauseNotice = document.querySelector('#pause-notice');
const proceed = document.querySelector('#continue');
const files = document.querySelector('#files');
const level = document.querySelector('#level');
const difficulty = document.querySelector('#difficulty');
const errorText = document.querySelector('#error');
const presentation=document.querySelector('#presentation');
const settingsLink = document.querySelector('#settings');
const settingsDialog = document.querySelector('#settings-dialog');
const settingsFrame = document.querySelector('#settings-frame');
const splash = document.querySelector('#splash');
const splashStart = document.querySelector('#splash-start');
const splashLabel = document.querySelector('#splash-label');
const stageButton = document.querySelector('#stage-picker');
const stageNumberLabel = document.querySelector('#stage-number');
const stageDialog = document.querySelector('#stage-dialog');
const gameObscured = () => document.hidden || settingsDialog.open || splash.open || stageDialog.open;
const stageTitle = document.querySelector('#stage-title');
const fullscreen=document.querySelector('#fullscreen');
const downloadUI=new DownloadProgress(document.querySelector('#download'));
const progress = document.querySelector('#download-progress');
const progressObserver = new MutationObserver(() => {
    if (!splashStart.disabled || !progress.hasAttribute('value')) return;
    const label = document.querySelector('label[for="download-progress"]').textContent;
    splashLabel.textContent = label + ' ' + Math.floor(progress.position * 100) + '%';
});
progressObserver.observe(progress, {attributes:true, attributeFilter:['value','max']});
const streamed=Boolean(document.querySelector('meta[name="game-hd-stream"]'));
let retryDownload=()=>location.reload();
let hd;const hdLoader=streamed?new ProgressiveHdLoader({onProgress:event=>downloadUI.update(event,()=>retryDownload())}):new HdLoader();
let hdScope=null,hdPlan=null;let hdPending=false;let hdMode=false;let backgroundTimer=null;
function currentPlan(){return streamed?game.hd_download_plan(false):null;}
function queueNext(){
    clearTimeout(backgroundTimer);hdLoader.cancelBackground?.();
    const connection=navigator.connection;
    if(!streamed||!hdMode||loading||gameObscured()||connection?.saveData||['slow-2g','2g'].includes(connection?.effectiveType))return;
    backgroundTimer=setTimeout(()=>{backgroundTimer=null;void hdLoader.prefetch(game);},250);
}
function screenSize(){canvas.classList.toggle('hd',hdMode);canvas.width=hdMode?1920:320;canvas.height=hdMode?1080:200;canvas.style.setProperty('--aspect',String(canvas.width/canvas.height));renderer?.resize(canvas.width,canvas.height);renderer?.surface.style.setProperty('--aspect',String(canvas.width/canvas.height));}
let audio;
let audioHeld=false;
let game;
let pump;
let speedPercent = 100;
let speedPointer = false;
let input;
let request = null;
let loading = true;
let exited = false;
let observer = null;
let presentations = 0;
let needsDraw = false;
const feedback=new FrameFeedback(document,()=>({
    version:document.querySelector('meta[name="game-version"]')?.content||'development',platform:'Web',
    level:game?.original()?`${game.difficulty()} ${game.level()}`:`practice ${scene.value}`,
    presentation:hdMode?'HD':'original',viewport:`${canvas.clientWidth}x${canvas.clientHeight} CSS px @${devicePixelRatio}`,
    runtime:`${navigator.userAgent}; renderer=${renderer?.kind}; ${renderer?.reason || ''}`,
}));
function notify(type, detail = {}) { if (observer) observer(type, game, detail); }
const tickObserver = phase => notify(phase);
function newPump() {
    const next = new FramePump(game,64,observer ? tickObserver : null);
    next.setSpeed(speedPercent);
    return next;
}
function changeSpeed(delta) {
    speedPercent = Math.max(50, Math.min(200, speedPercent + delta));
    pump.setSpeed(speedPercent);
    pump.suspend();
    canvas.dataset.speed = String(speedPercent);
    needsDraw = true;
    return 'none';
}
// Optional developer observation. It has no UI and sends no data anywhere.
export function observe(listener) {
    if (listener !== null && typeof listener !== 'function') throw new Error('invalid observer');
    observer=listener;
    if (pump) pump.observer=listener ? tickObserver : null;
    if (listener && game) notify('attach');
    return () => { if (observer===listener) {observer=null;if(pump)pump.observer=null;} };
}
function invoke(op,args,fn) { needsDraw=true;notify('input',{op,args});return fn(); }
const inputGame={
    key:(code, repeat)=>{
        if (code === 'KeyR' && !repeat) return 'restart-level';
        if (code === 'ArrowUp' || code === 'ArrowDown') return changeSpeed(code === 'ArrowUp' ? 10 : -10);
        return invoke('Key',[code,Number(repeat)],()=>game.key(code, repeat));
    },
    pointer:(...args)=>{
        const [kind,x,y,button] = args;
        const speedArea = hdMode ? y>=1016 && y<1075 && x>=400 && x<560 : y>=176 && y<200 && x>=0 && x<32;
        if (speedPointer) { if (kind === 'up' && button === 0) speedPointer=false; return 'none'; }
        if (speedArea) {
            if (kind === 'down' && button === 0) { speedPointer=true; return changeSpeed(x < (hdMode?480:16) ? -10 : 10); }
            if (kind === 'move') return 'none';
        }
        return invoke(hdMode?'HdPointer':'Pointer',args,()=>hdMode?game.hd_pointer(...args):game.pointer(...args));
    },
    release_input:()=>{speedPointer=false;return invoke('Release',[],()=>game.release_input());},
};
for (let n = 1; n <= 30; n++) level.add(new Option(String(n).padStart(2,'0'), n));

function stop() {
    if (request !== null) cancelAnimationFrame(request);
    request = null;
}
function recover(error) {
    errorText.textContent = `불러오기 실패: ${String(error)} 현재 게임에서 계속할 수 있습니다.`;
}
function fail(error) {
    progressObserver.disconnect();
    if (splash.open) splash.close();
    feedback.setActive(false);
    stop();
    audio?.mute();
    console.error(error);
    pauseNotice.hidden = true;
    status.textContent = '시작 실패';
    errorText.textContent = '게임을 준비하지 못했습니다. 연결 상태와 게임 파일을 확인하고 다시 시도해주세요.';
    for (const control of document.querySelectorAll('button,select,input')) if(control.id!=='download-retry')control.disabled = true;
    if(!input)downloadUI.update({...downloadUI.event,phase:'foreground',status:'error'},()=>location.reload());
}
function draw() {
    presentations++;
    needsDraw=false;
    game.set_presentation_speed(speedPercent);
    canvas.dataset.speed = String(speedPercent);
    if(!hdPending)renderer.draw(game,hdMode,hd);
    const state = JSON.parse(game.state());
    const finished = state.completion && state.completion.phase !== 'Playing';
    const paused = game.paused();
    pauseNotice.hidden = !paused || loading || exited || Boolean(finished);
    canvas.parentElement.hidden = exited;
    const stageNumber = game.original() ? `${game.difficulty()} ${String(game.level()).padStart(2, '0')}` : '';
    const levelTitle = JSON.parse(game.asset_info()).title || scene.selectedOptions[0]?.textContent || '';
    if (stageTitle.textContent !== levelTitle) {
        stageTitle.textContent = levelTitle;
        stageTitle.title = levelTitle;
    }
    resultPanel.update(state, {exited, loading, canContinue:game.can_continue(), level:levelTitle || stageNumber.toUpperCase()});
    feedback.setActive(!loading&&!gameObscured()&&!finished&&!paused&&!exited);
    if(!hdPending)feedback.present();
    audioHeld=loading||exited;
    audio?.service();
    audio?.hold(gameObscured()||audioHeld);
    returnToGame.hidden = !exited;
    returnToGame.disabled = loading;
    presentation.disabled = loading;
    const pressed = String(hdMode);
    if (presentation.getAttribute('aria-pressed') !== pressed) {
        presentation.setAttribute('aria-pressed', pressed);
        presentation.title = hdMode ? '원본으로 전환' : 'HD로 전환';
        settingsLink.href = hdMode ? './settings.html?presentation=hd&v=2' : './settings.html?presentation=original&v=2';
    }
    fullscreen.disabled=loading;
    scene.disabled = files.disabled = loading;
    level.disabled = difficulty.disabled = stageButton.disabled = loading;
    if (!stageButton.hidden && stageNumberLabel.textContent !== stageNumber) stageNumberLabel.textContent = stageNumber;
    proceed.hidden = true;
    proceed.disabled = loading || !game.can_continue();
    setIcon(proceed, 'step-forward', '다음 레벨');
    const statusText = loading ? '파일을 읽는 중…' : exited ? '게임 중단' : finished ? (state.completion.phase === 'Won' ? '구출 완료' : '다시 도전') : paused ? '일시 정지' : '';
    if (status.textContent !== statusText) status.textContent = statusText;
    if(!hdPending)notify('present',{canvas:renderer.surface});
    if (finished || exited) stop();
    return !finished && !exited;
}
function schedule() {
    if (request === null && !gameObscured() && !exited) request = requestAnimationFrame(frame);
}
function frame(timestamp) {
    request = null;
    try {
        if (gameObscured() || loading) { pump.suspend(); return; }
        if(feedback.enabled)feedback.frame(performance.now());
        const ticks = pump.frame(timestamp);
        // Inputs and replacements already draw synchronously. Between admitted
        // ticks the pixels and UI are unchanged; still service real-time audio.
        if (ticks || needsDraw) { if (draw()) schedule(); }
        else { audio?.service(); schedule(); }
    } catch (error) { fail(error); }
}
function replaced(reason) {
    feedback.reset();
    clearTimeout(backgroundTimer);hdLoader.cancelBackground?.();
    hd?.invalidate();
    renderer.invalidate();
    notify('reset',{reason});
    input.release();
    exited = false;
    errorText.textContent = '';
    if (game.original()) { difficulty.value = game.difficulty(); level.value = game.level(); scene.value = ''; }
    pump = newPump();
    stop();
    if(hdMode && (hdScope!==game.hd_scope()||hdPlan!==currentPlan()))void prepareLevelHd();
    else {draw();schedule();queueNext();}
}
async function prepareLevelHd(){
    loading=true;hdPending=true;stop();draw();retryDownload=()=>void prepareLevelHd();
    try{await hdLoader.load(game);hd=new HdCanvas(game);hdScope=game.hd_scope();hdPlan=currentPlan();errorText.textContent='';}
    catch(error){
        if(streamed){errorText.textContent='레벨 리소스를 준비하지 못했습니다. 다시 시도하면 이 레벨에서 계속합니다.';draw();return;}
        hdMode=false;screenSize();recover(error);
    }
    hdPending=false;loading=false;pump.suspend();draw();schedule();queueNext();
}
function action(name) {
    if(name==='restart-level'){game.restart_level();replaced('restart');return;}
    if (name === 'exit') { exited = true; input.release(); pump.suspend(); stop(); }
    else if ((name === 'restart' || name === 'continue') && game.transition(name)) replaced(name);
}
function attempt(fn) {
    const before = presentations;
    try { fn(); if (presentations === before) draw(); } catch (error) { recover(error); draw(); }
}
pauseNotice.addEventListener('click', () => {
    if (pauseNotice.hidden || gameObscured()) return;
    attempt(() => invoke('Resume', [0], () => game.command('Resume', 0)));
    if (pauseNotice.hidden) canvas.focus({preventScroll:true});
});
returnToGame.addEventListener('click', () => {
    if (!exited) return;
    attempt(() => { exited = false; pump.suspend(); schedule(); });
    if (resultPanel.root.hidden) canvas.focus({preventScroll:true});
});
proceed.addEventListener('click', () => attempt(() => action('continue')));
scene.addEventListener('change', () => attempt(() => { game.reset(scene.value, 'reference'); replaced('synthetic'); }));
function selectStage() {
    if (loading || !game.original()) return;
    attempt(() => {
        game.start_level_rank(difficulty.value, Number(level.value));
        replaced('level');
    });
}
function enableStagePicker(files) {
    const preview = new WebGame('builder', 'reference');
    preview.load_original(files, 1);
    const picker = new StagePicker(stageDialog, preview);
    for (const choice of document.querySelectorAll('.level-choice')) choice.hidden = true;
    stageButton.hidden = false;
    stageButton.addEventListener('click', () => {
        picker.open(game.difficulty(), game.level());
        syncGameActivity();
    });
    stageDialog.addEventListener('close', () => {
        if (picker.selection) {
            difficulty.value = picker.selection.rank;
            level.value = String(picker.selection.number);
            selectStage();
            canvas.focus({preventScroll: true});
        }
        syncGameActivity();
    });
}
difficulty.addEventListener('change', selectStage);
level.addEventListener('change', selectStage);
files.addEventListener('change', async () => {
    if (!files.files.length || loading) return;
    loading = true;
    input.release();
    draw();
    let bank;
    try {
        bank = await readFiles(Array.from(files.files));
        game.load_original_rank(bank, difficulty.value, Number(level.value));
        replaced('load');
    } catch (error) { recover(error); }
    finally { bank?.free(); if(!hdPending)loading = false; files.value = ''; draw(); }
});
function syncGameActivity() {
    if (!input) return;
    feedback.setActive(false);
    input.release(); pump.suspend(); stop();
    audio?.hold(gameObscured()||audioHeld);
    if (gameObscured()) {
        clearTimeout(backgroundTimer);
        hdLoader.cancelBackground?.();
    } else {
        queueNext();
        if (draw()) schedule();
    }
}
document.addEventListener('visibilitychange', syncGameActivity);
splash.addEventListener('cancel', event => {
    event.preventDefault();
    if (!splashStart.disabled) splashStart.click();
});

settingsLink.addEventListener('click', event => {
    if (!input || event.button !== 0 || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    settingsFrame.src = settingsLink.href;
    settingsDialog.showModal();
    syncGameActivity();
});
settingsDialog.addEventListener('close', () => {
    settingsFrame.removeAttribute('src');
    syncGameActivity();
});
window.addEventListener('message', event => {
    if (settingsDialog.open && event.origin === window.origin && event.source === settingsFrame.contentWindow
        && event.data === 'close-lemmings-settings') settingsDialog.close();
});

async function switchPresentation(requested) {
    if (!game || loading || requested === hdMode) return;
    const restoreFocus = document.activeElement === presentation;
    input.release();loading=true;draw();
    clearTimeout(backgroundTimer);hdLoader.cancelBackground?.();
    retryDownload=()=>void switchPresentation(true);
    try {
        if(requested&&(!hd||hdScope!==game.hd_scope()||hdPlan!==currentPlan())){
            await hdLoader.load(game);hd=new HdCanvas(game);hdScope=game.hd_scope();hdPlan=currentPlan();
        }
        hdMode=requested;renderer.invalidate();screenSize();feedback.reset();errorText.textContent='';
    } catch(error){recover(error);}
    finally {
        loading=false;pump.suspend();draw();schedule();queueNext();
        if (restoreFocus && document.activeElement === document.body) presentation.focus({preventScroll:true});
    }
}
const titleArt = [...document.querySelectorAll('[data-title-art]')];
let titleStyle = 0;
document.querySelector('#title-style').addEventListener('click', () => {
    titleArt[titleStyle].hidden = true;
    titleStyle = (titleStyle + 1) % titleArt.length;
    titleArt[titleStyle].hidden = false;
});
presentation.addEventListener('click', () => void switchPresentation(!hdMode));
const gameShell = document.querySelector('#game-shell');
function alignFullscreenHeader() {
    if (document.fullscreenElement !== gameShell) return;
    const width = canvas.getBoundingClientRect().width;
    if (width > 0) gameShell.style.setProperty('--fullscreen-canvas-width', `${width}px`);
}
new ResizeObserver(alignFullscreenHeader).observe(canvas);
fullscreen.addEventListener('click',()=>{
    const change = document.fullscreenElement ? document.exitFullscreen() : gameShell.requestFullscreen();
    change.catch(recover);
});
document.addEventListener('fullscreenchange',()=>{
    feedback.reset();
    const expanded = document.fullscreenElement === gameShell;
    if (expanded) alignFullscreenHeader();
    else gameShell.style.removeProperty('--fullscreen-canvas-width');
    setIcon(fullscreen, expanded ? 'minimize' : 'maximize', expanded ? '전체화면 닫기' : '전체화면');
});
try {
    renderer = await WebRenderer.create(canvas, {
        preference:new URLSearchParams(location.search).get('renderer') || 'auto',
        onChange:rendererChanged,
    });
    rendererChanged();
    downloadUI.update({phase:'foreground',label:'게임 엔진 준비',status:'loading',loaded:0,total:null});
    const wasmResponse=await fetch('./pkg/lemmings_web_bg.wasm', {cache:'no-store'});
    const length=wasmResponse.headers.get('content-encoding')?null:Number(wasmResponse.headers.get('content-length'))||null;
    const wasm=await readDownload(wasmResponse,16*1024*1024,loaded=>downloadUI.update({phase:'foreground',label:'게임 엔진 준비',status:'loading',loaded,total:length}));
    await init({module_or_path:wasm});
    game = new WebGame(scene.value, 'reference');
    game.use_web_hud();
    const bundled = await loadBundled(WebAssets, fetch, Boolean(document.querySelector('meta[name="game-data"]')),event=>downloadUI.update(event));
    if (bundled) {
        try {
            game.load_original_rank(bundled, 'fun', 1);
            enableStagePicker(bundled);
        } finally { bundled.free(); }
        difficulty.value = 'fun'; level.value = '1'; scene.value = '';
    } else {
        files.parentElement.hidden = false;
        scene.hidden = false;
        scene.labels[0].hidden = false;
    }
    pump = newPump();
    const requestedPresentation = new URLSearchParams(location.search).get('presentation');
    const defaultHd = document.querySelector('meta[name="game-presentation"][content="hd"]');
    if (requestedPresentation !== 'original' && (requestedPresentation === 'hd' || defaultHd
        || (bundled && (await fetch('./hd-assets/catalog.hdi', { method: 'HEAD' })).ok))) {
        await hdLoader.load(game);
        hd=new HdCanvas(game);hdScope=game.hd_scope();hdPlan=currentPlan();hdMode=true;
        screenSize();
    }
    const sound=document.querySelector('#sound'),audioStatus=document.querySelector('#audio-status');
    const audioSupported=typeof globalThis.AudioContext==='function';
    let awaitingSound = audioSupported && !readSoundMuted();
    audio=new AudioHost(()=>game,WebAudio,({state,muted,error})=>{
        sound.disabled=!audioSupported||state==='starting';
        if (state === 'on') awaitingSound = false;
        setIcon(sound, muted ? 'volume-x' : 'volume-2', muted ? '소리 켜기' : '음소거');
        let message='';
        if(!audioSupported)message='이 브라우저에서는 소리를 사용할 수 없습니다.';
        else if(state==='error')message=error.includes('ADLIB.DAT')
            ?'ADLIB.DAT 파일을 함께 선택한 후 소리를 켜주세요.'
            :'소리를 재생하지 못했습니다. 소리 켜기로 다시 시도해주세요.';
        audioStatus.textContent=message;
        audioStatus.hidden=!message;
    },()=>!audioHeld&&!gameObscured());
    const musicStatus=document.querySelector('#music-status'),musicRetry=document.querySelector('#music-retry');
    const soundtrack=audio.soundtrack;
    soundtrack.changed=()=>{
        const {state,name,error}=soundtrack;
        const message=state==='error'?(error||'음원을 불러오지 못했습니다.')
            :state==='blocked'?'음악 재생 버튼을 눌러주세요.':'';
        musicStatus.textContent=message;
        musicStatus.hidden=!message;
        musicRetry.hidden=!message||!name;
    };
    audio.setMusicMode('logic');
    fetch('./bgm/stages.json')
        .then(response => response.ok ? response.json() : null)
        .then(tracks => { if (tracks) audio.setLogicMusic(tracks); })
        .catch(() => {});
    musicRetry.addEventListener('click',()=>{
        if(audio.muted)void audio.activate();
        soundtrack.retry();
    });
    let volumes = readAudioSettings();
    const applyVolumes = () => {
        audio.setVolume(volumes.master);
        audio.setMix(volumes.music, volumes.effects);
    };
    applyVolumes();
    window.addEventListener('storage', event => {
        if (event.key === AUDIO_SETTINGS_KEY || event.key === null) {
            volumes = readAudioSettings();
            applyVolumes();
        }
    });
    const toggleSound = () => {
        if (!audioSupported || audio.starting) return;
        awaitingSound = false;
        const muted = !audio.muted;
        saveSoundMuted(muted);
        if (muted) audio.mute();
        else void audio.activate();
    };
    sound.addEventListener('click', toggleSound);
    const startOnInteraction = event => {
        if (!event.isTrusted || event.isComposing || event.repeat || event.ctrlKey ||
            event.metaKey || event.altKey || loading || gameObscured() ||
            sound.contains(event.target) || (event.code === 'KeyS' && event.target === canvas)) return;
        if (awaitingSound && audio.muted && !audio.starting) void audio.activate();
        else if (!audio.muted) {
            if (soundtrack.state === 'blocked') soundtrack.retry();
            if (audio.pauseTrack.state === 'blocked') audio.pauseTrack.retry();
        }
    };
    document.addEventListener('click', startOnInteraction, true);
    document.addEventListener('keydown', startOnInteraction, true);
    canvas.addEventListener('keydown',event=>{
        if(event.isComposing||event.ctrlKey||event.altKey||event.metaKey||!['KeyS','PageUp','PageDown'].includes(event.code))return;
        event.preventDefault();if(event.repeat)return;
        if(event.code==='KeyS') {
            toggleSound();
        } else {
            volumes.master = Math.max(0,Math.min(100,volumes.master+(event.code==='PageUp'?10:-10)));
            applyVolumes();
            saveAudioSettings(volumes);
        }
    });
    window.addEventListener('pagehide',()=>void audio.dispose());
    window.addEventListener('pagehide',()=>{clearTimeout(backgroundTimer);hdLoader.cancel?.();});
    window.addEventListener('pagehide',event=>{if(!event.persisted)renderer.dispose();});
    loading=false;
    input = new GameInput(canvas, () => inputGame, action, draw, recover, () => !loading && !exited && !gameObscured());
    draw(); schedule();queueNext();
    // Keep the first game tick and audio activation inside the start gesture.
    function enterGame() {
        splash.close();
        syncGameActivity();
        if (awaitingSound && audio.muted && !audio.starting) void audio.activate();
        canvas.focus({preventScroll:true});
    }
    progressObserver.disconnect();
    splashLabel.textContent = '게임 시작';
    splashStart.disabled = false;
    splashStart.focus({preventScroll:true});
    splashStart.addEventListener('click', enterGame);
    document.querySelector('#splash-open').addEventListener('click', () => {
        splashLabel.textContent = '게임으로 돌아가기';
        splash.showModal();
        syncGameActivity();
    });
} catch (error) { fail(error); }
