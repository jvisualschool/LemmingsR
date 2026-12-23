import {readAudioSettings} from './audio-settings.js';

const $ = selector => document.querySelector(selector);
const audio = $('#audio');
const list = $('#tracks');
const search = $('#query');
const seek = $('#seek');
const volume = $('#volume');
const tracks = [];
let visible = [];
let rank = '전체';
let current;
let started = false;

function report(message) {
    $('#status').textContent = message;
    $('#status').hidden = !message;
}

function icon(button, name, label) {
    button.querySelector('use').setAttribute('href', './lucide.svg#' + name);
    if (label) button.setAttribute('aria-label', label);
}

function syncPlayer() {
    const playing = !audio.paused && !audio.ended;
    icon($('#toggle'), playing ? 'pause' : 'play', playing ? '음악 일시정지' : '재생');
    if (current) {
        icon(current.button, playing ? 'pause' : 'play');
        current.button.setAttribute('aria-pressed', String(playing));
    }
}

function select(track) {
    if (current === track) return;
    audio.pause();
    if (current) {
        current.button.removeAttribute('aria-current');
        current.button.setAttribute('aria-pressed', 'false');
        icon(current.button, 'play');
    }
    current = track;
    syncNavigation();
    current.button.setAttribute('aria-current', 'true');
    $('#stage').textContent = track.stage;
    $('#song').textContent = track.title;
    audio.src = './bgm/' + track.key + '.mp3';
    syncTime();
    syncPlayer();
}

async function play(track) {
    if (!track) return;
    started = true;
    select(track);
    report('');
    if (audio.error) audio.load();
    try {
        await audio.play();
    } catch (error) {
        if (track === current && error.name !== 'AbortError') report('곡을 재생하지 못했습니다.');
    }
}

function toggle(track) {
    if (track === current && !audio.paused) audio.pause();
    else play(track);
}

function syncNavigation() {
    const noOtherTracks = !visible.length || (visible.length === 1 && visible[0] === current);
    $('#previous').disabled = $('#next').disabled = noOtherTracks;
}

function advance(step, automatic = false) {
    if (!visible.length) return;
    const index = visible.indexOf(current);
    if (automatic && (index < 0 || index === visible.length - 1)) return;
    const next = index < 0 ? (step > 0 ? 0 : visible.length - 1)
        : (index + step + visible.length) % visible.length;
    play(visible[next]);
    current.button.scrollIntoView({block: 'nearest'});
}

function clock(seconds) {
    return Math.floor(seconds / 60) + ':' + String(Math.floor(seconds % 60)).padStart(2, '0');
}

function syncTime() {
    const duration = Number.isFinite(audio.duration) ? audio.duration : 0;
    seek.disabled = !duration;
    seek.max = duration;
    seek.value = audio.currentTime;
    $('#elapsed').textContent = clock(audio.currentTime);
    $('#duration').textContent = clock(duration);
    seek.setAttribute('aria-valuetext', clock(audio.currentTime) + ' / ' + clock(duration));
}

function syncVolume() {
    const silent = audio.muted || audio.volume === 0;
    icon($('#mute'), silent ? 'volume-x' : 'volume-2', silent ? '소리 켜기' : '음소거');
    volume.value = audio.muted ? 0 : Math.round(audio.volume * 100);
}

const settings = readAudioSettings();
audio.volume = settings.master * settings.music / 10000;
syncVolume();
volume.oninput = () => {
    audio.muted = false;
    audio.volume = volume.valueAsNumber / 100;
};
$('#mute').onclick = () => {
    if (!audio.volume) {
        audio.volume = 0.4;
        audio.muted = false;
    } else audio.muted = !audio.muted;
};
audio.onvolumechange = syncVolume;
seek.oninput = () => { audio.currentTime = seek.valueAsNumber; };
audio.ontimeupdate = audio.ondurationchange = syncTime;
audio.onplay = audio.onpause = syncPlayer;
audio.onended = () => { syncPlayer(); advance(1, true); };
audio.onerror = () => { syncPlayer(); report('곡을 재생하지 못했습니다.'); };
$('#previous').onclick = () => advance(-1);
$('#next').onclick = () => advance(1);
$('#toggle').onclick = () => toggle(current);
window.addEventListener('pagehide', () => audio.pause());

const normalize = value => value.normalize('NFC').toLowerCase().replace(/[\s-]+/g, '');

function filter() {
    const query = normalize(search.value);
    visible = tracks.filter(track => {
        const match = (rank === '전체' || rank === track.rank) && track.terms.includes(query);
        track.button.parentElement.hidden = !match;
        return match;
    });
    for (const button of $('#ranks').children) {
        button.setAttribute('aria-pressed', String(button.textContent === rank));
    }
    if (!started && visible.length) select(visible[0]);
    $('.deck').hidden = !started && !visible.length;
    $('#count').textContent = visible.length + '곡';
    syncNavigation();
    list.scrollTop = 0;
    report(visible.length ? '' : '검색 결과가 없습니다.');
}

function addTrack(key, group, stage, title, english = '') {
    const row = $('#row').content.cloneNode(true);
    const button = row.querySelector('button');
    row.querySelector('.stage').textContent = stage;
    row.querySelector('.title').textContent = title;
    row.querySelector('.english').textContent = english;
    const track = {key, rank: group, stage, title, button, terms: normalize([stage, title, english, key].join('|'))};
    button.dataset.key = key;
    button.onclick = () => toggle(track);
    tracks.push(track);
    list.append(row);
}

async function readIndex(url) {
    const response = await fetch(url, {cache: 'no-cache'});
    if (!response.ok) throw new Error('HTTP ' + response.status);
    return response.json();
}

try {
    const [songs, translations] = await Promise.all([
        readIndex('./bgm/stages.json'),
        readIndex('./stage-music-titles.json').catch(() => ({})),
    ]);
    for (const group of ['Fun', 'Tricky', 'Taxing', 'Mayhem']) {
        for (let i = 1; i <= 30; i++) {
            const number = String(i).padStart(2, '0');
            const key = group.toLowerCase() + '-' + number;
            const title = songs[key];
            if (!title) continue;
            const pair = translations[key];
            if (pair && (title === pair.ko || title === pair.en)) {
                addTrack(key, group, group + ' ' + number, pair.ko, pair.en);
            } else addTrack(key, group, group + ' ' + number, title);
        }
    }
    if (songs.pause) addTrack('pause', '일시정지', '일시정지', songs.pause, 'A Quiet Shelter');
    if (!tracks.length) throw new Error('Empty music index');
    for (const group of new Set(['전체', ...tracks.map(track => track.rank)])) {
        const button = document.createElement('button');
        button.textContent = group;
        button.onclick = () => {
            rank = group;
            search.value = '';
            filter();
        };
        $('#ranks').append(button);
    }
    search.oninput = filter;
    filter();
} catch {
    report('곡 목록을 불러오지 못했습니다.');
}
