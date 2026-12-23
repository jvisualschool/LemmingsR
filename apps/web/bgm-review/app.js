const tracks = await (await fetch('tracks.json')).json();
const audio = document.querySelector('#audio');
const status = document.querySelector('#status');
let index = 0;
let continuous = false;
function duration(seconds){const rounded=Math.round(seconds);return `${Math.floor(rounded/60)}:${String(rounded%60).padStart(2,'0')}`;}
document.querySelector('#total').textContent=`${tracks.length}곡 / ${duration(tracks.reduce((sum,track)=>sum+track.duration_seconds,0))}`;
for (const [n,track] of tracks.entries()) {
    const card=document.createElement('article');card.className='track';card.dataset.index=n;
    const id=String(track.id).padStart(2,'0');
    card.innerHTML=`<button type="button" class="track-title">${id}. ${track.title}</button><div class="track-controls"><span class="time">${duration(track.duration_seconds)}</span><button type="button" class="track-play">재생</button></div>
        <div class="summary"><span>${track.bpm} BPM</span><span>${track.meter}박자</span><span>${track.rhythm}</span><span>${track.key}</span></div>
        <dl class="specs"><div><dt>MP3</dt><dd>${(track.bytes/1024/1024).toFixed(2)} MB</dd></div><div><dt>MIDI</dt><dd>${(track.midi_bytes/1024).toFixed(1)} KB</dd></div><div><dt>길이</dt><dd>${track.bars}마디</dd></div><div><dt>음량</dt><dd>${track.lufs.toFixed(1)} LUFS</dd></div></dl>
        <details open><summary>악기 ${track.instruments.length}파트와 음질</summary><dl class="instruments">${track.instruments.map(part=>`<div><dt>${part.role}</dt><dd>${part.name}</dd></div>`).join('')}</dl><p class="quality">44.1 kHz / 스테레오 / 192 kbps<br>최대 피크 ${track.true_peak.toFixed(1)} dBTP / ${track.note_count.toLocaleString()}개 노트</p></details>
        <span class="downloads"><a href="mp3/${id}.mp3" download>MP3 ↓</a><a href="midi/${id}.mid" download>MIDI ↓</a></span>`;
    const toggle = () => {
        continuous = false;
        if (index !== n) select(n, true);
        else if (audio.paused) play();
        else {
            audio.pause();
            updateButtons();
        }
    };
    card.querySelector('.track-title').onclick = toggle;
    card.querySelector('.track-play').onclick = toggle;
    document.querySelector('#tracks').append(card);
}

function updateButtons() {
    for (const card of document.querySelectorAll('.track')) {
        const n = Number(card.dataset.index);
        const selected = n === index;
        const action = selected && !audio.paused ? '일시정지' : '재생';
        card.classList.toggle('active', selected);
        const button = card.querySelector('.track-play');
        button.textContent = action;
        button.setAttribute('aria-label', tracks[n].title + ' ' + action);
    }
}

function play() {
    audio.play().catch(error => {
        if (error.name !== 'AbortError') status.textContent = '재생 버튼을 눌러주세요.';
    });
}

function select(n, start = false) {
    index = n;
    audio.src = tracks[n].mp3 + '?v=' + tracks[n].sha256.slice(0,12);
    document.querySelector('#now-title').textContent = `${n + 1}. ${tracks[n].title}`;
    status.textContent = '일시정지';
    updateButtons();
    if (start) play();
}

audio.volume = .7;
audio.addEventListener('play', updateButtons);
audio.addEventListener('playing', () => {
    status.textContent = continuous ? `전체 재생 ${index + 1} / ${tracks.length}` : '개별 재생 중';
});
audio.addEventListener('pause', () => {
    updateButtons();
    if (!audio.ended) status.textContent = '일시정지';
});
audio.addEventListener('error', () => {
    updateButtons();
    status.textContent = '음원을 불러오지 못했습니다.';
});
audio.addEventListener('ended', () => {
    if (continuous && index < tracks.length - 1) {
        select(index + 1, true);
    } else {
        status.textContent = continuous ? `${tracks.length}곡 재생 완료` : '곡 재생 완료';
        continuous = false;
        updateButtons();
    }
});
document.querySelector('#play-all').onclick = () => {
    continuous = true;
    select(0, true);
};
document.querySelector('#previous').onclick = () => select((index + tracks.length - 1) % tracks.length, true);
document.querySelector('#next').onclick = () => select((index + 1) % tracks.length, true);
select(0);
window.bgmReview = {tracks, select, get index() {return index;}};
