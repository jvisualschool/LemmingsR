const ranks = ['Fun', 'Tricky', 'Taxing', 'Mayhem'];
const rankNav = document.querySelector('#music-ranks');
const tracks = document.querySelector('#music-tracks');
const template = document.querySelector('#music-track');
const preview = document.querySelector('#music-preview');
const player = document.querySelector('#stage-audio');
const current = document.querySelector('#music-current');
const currentStage = document.querySelector('#music-current-stage');
const loadStatus = document.querySelector('#music-load-status');
const playStatus = document.querySelector('#music-play-status');
let selected = null;
let playAttempt = 0;

function setPlaybackStatus(message) {
    playStatus.textContent = message;
    playStatus.hidden = !message;
}

function syncPlaybackButton() {
    selected?.setAttribute('aria-pressed', String(!player.paused && !player.ended));
}

function showTitle(container, {ko, en}) {
    container.querySelector('[lang="ko"]').textContent = ko ?? '';
    container.querySelector('.music-title-en').textContent = en ?? '';
}

async function previewTrack(button, key, stageLabel, title, name) {
    const attempt = ++playAttempt;
    setPlaybackStatus('');
    if (selected !== button) {
        player.pause();
        selected?.setAttribute('aria-pressed', 'false');
        selected?.classList.remove('is-selected');
        selected = button;
        selected.classList.add('is-selected');
        currentStage.textContent = stageLabel + ' — ';
        showTitle(current, title);
        player.src = `./bgm/${key}.mp3`;
        preview.hidden = false;
    } else if (!player.paused && !player.ended) {
        player.pause();
        return;
    } else if (player.error) {
        player.load();
    }
    try {
        await player.play();
    } catch (error) {
        if (attempt === playAttempt && error.name !== 'AbortError') {
            setPlaybackStatus(`${name}을(를) 재생하지 못했습니다.`);
        }
    }
}

for (const event of ['play', 'pause', 'ended', 'error']) {
    player.addEventListener(event, syncPlaybackButton);
}
window.addEventListener('pagehide', () => player.pause());

function appendRank(rank, titles, translations) {
    const rankKey = rank.toLowerCase();
    const list = document.createElement('ol');
    for (let level = 1; level <= 30; level++) {
        const stage = String(level).padStart(2, '0');
        const key = `${rankKey}-${stage}`;
        const installedTitle = titles[key];
        if (typeof installedTitle !== 'string' || !installedTitle.trim()) continue;

        const pair = translations[key];
        const title = pair?.ko === installedTitle || pair?.en === installedTitle
            ? pair : {[/[가-힣]/.test(installedTitle) ? 'ko' : 'en']: installedTitle};
        const stageLabel = `${rank} ${stage}`;
        const name = `${stageLabel} — ${[title.ko, title.en].filter(Boolean).join(' / ')}`;
        const row = template.content.cloneNode(true);
        const button = row.querySelector('button');
        row.querySelector('.music-stage').textContent = stage;
        showTitle(row.querySelector('.music-title'), title);
        button.setAttribute('aria-label', name);
        button.addEventListener('click', () => previewTrack(button, key, stageLabel, title, name));
        list.append(row);
    }

    const count = list.children.length;
    if (!count) return 0;

    const section = document.createElement('section');
    section.className = 'music-group';
    section.id = `music-${rankKey}`;
    const heading = document.createElement('h3');
    heading.id = `${section.id}-heading`;
    heading.textContent = rank;
    const groupCount = document.createElement('span');
    groupCount.textContent = `${count}곡`;
    heading.append(groupCount);
    section.setAttribute('aria-labelledby', heading.id);
    section.append(heading, list);
    tracks.append(section);

    const link = document.createElement('a');
    link.href = `#${section.id}`;
    link.textContent = rank;
    rankNav.append(link);
    return count;
}

async function readMusicIndex(url) {
    const response = await fetch(url, { cache: 'no-cache' });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const index = await response.json();
    if (!index || typeof index !== 'object' || Array.isArray(index)) {
        throw new Error('Invalid stage music index');
    }
    return index;
}

try {
    const [titles, translations] = await Promise.all([
        readMusicIndex('./bgm/stages.json'),
        readMusicIndex('./stage-music-titles.json').catch(() => ({})),
    ]);
    const total = ranks.reduce((count, rank) => count + appendRank(rank, titles, translations), 0);
    if (total) {
        document.querySelector('#music-count').textContent = `${total}곡`;
        rankNav.hidden = false;
        loadStatus.hidden = true;
        const anchor = document.getElementById(location.hash.slice(1));
        if (anchor && tracks.contains(anchor)) anchor.scrollIntoView();
    } else {
        loadStatus.textContent = '재생할 스테이지 음악이 없습니다.';
    }
} catch {
    loadStatus.textContent = '스테이지 음악 목록을 불러오지 못했습니다.';
}
