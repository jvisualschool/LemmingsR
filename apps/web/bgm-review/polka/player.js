const play = document.querySelector('#play');
const position = document.querySelector('#position');
const time = document.querySelector('#time');
const choices = [document.querySelector('#original'), document.querySelector('#ensemble')];
const status = document.querySelector('#status');
const offsets = [0.04, 0]; // The original recording has a 40 ms lead-in before the first beat.
let context, loading, buffers, startTime, frame;
let gains = [], sources = [], active = 0, cursor = 0;

function display(seconds) {
    position.value = seconds;
    time.value = '0:' + String(Math.floor(seconds)).padStart(2, '0');
}
function stop() {
    cancelAnimationFrame(frame);
    if (sources.length) cursor = Math.min(+position.max, context.currentTime - startTime);
    for (const node of sources) { node.stop(); node.disconnect(); }
    for (const node of gains) node.disconnect();
    sources = []; gains = [];
    play.textContent = '재생';
}
function tick() {
    const elapsed = context.currentTime - startTime;
    if (elapsed >= +position.max) { stop(); cursor = 0; display(0); return; }
    display(Math.max(0,elapsed));
    frame = requestAnimationFrame(tick);
}
function start() {
    if (cursor >= +position.max - 0.005) cursor = 0;
    const when = context.currentTime + 0.02;
    startTime = when - cursor;
    sources = buffers.map((buffer,i) => {
        const gain = context.createGain(), source = context.createBufferSource();
        gain.gain.value = Number(i === active);
        source.buffer = buffer;
        source.connect(gain).connect(context.destination);
        gains.push(gain);
        source.start(when, cursor + offsets[i]);
        return source;
    });
    play.textContent = '일시정지';
    tick();
}
function seek(value) {
    const playing = sources.length > 0;
    if (playing) stop();
    cursor = value; display(value);
    if (playing) start();
}
choices.forEach((button,i) => button.onclick = () => {
    active = i;
    choices.forEach((b,n) => b.setAttribute('aria-pressed', String(n === i)));
    gains.forEach((gain,n) => gain.gain.setTargetAtTime(Number(n === i),context.currentTime,.004));
});
position.oninput = () => seek(+position.value);
document.querySelector('#chorus').onclick = () => seek(32 * 2 * 60 / 126);
play.onclick = async () => {
    if (sources.length) { stop(); return; }
    play.disabled = true;
    try {
        context ??= new AudioContext();
        await context.resume();
        if (!buffers) {
            status.textContent = '음원 준비 중';
            loading ??= Promise.all(['../mp3/13.mp3','Polka 11.mp3'].map(async url => {
                const response = await fetch(url);
                if (!response.ok) throw Error();
                return context.decodeAudioData(await response.arrayBuffer());
            }));
            buffers = await loading;
            position.max = Math.min(...buffers.map((b,i) => b.duration - offsets[i]));
        }
        status.textContent = ''; start();
    } catch { loading = null; status.textContent = '음원을 불러오지 못했습니다. 재생을 눌러 다시 시도하세요.'; }
    finally { play.disabled = false; }
};
