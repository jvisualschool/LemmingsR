import {Scene} from './scene.js';
import {setIcon} from '../icon-controls.js';

const element = id => document.getElementById(id);
const rows = element('rows'), search = element('search');
const audio = element('clip'), play = element('play'), variant = element('variant');
const title = element('effect-title'), timing = element('timing'), caption = element('scene-name');
const duration = element('duration'), error = element('error'), canvas = element('scene');
let catalog, scene, current, selection = 0, playback = 0;

function toggleLabel(playing) {
    setIcon(play, playing ? 'square' : 'play', playing ? '정지' : '재생');
}

function stop() {
    playback++;
    audio.pause();
    if (audio.readyState > 0) audio.currentTime = 0;
    scene?.stop();
    toggleLabel(false);
}

function selectVariant() {
    stop();
    const recording = current.variants[variant.selectedIndex];
    audio.src = recording.url;
    duration.value = recording.duration.toFixed(2) + '초';
    error.textContent = '';
}

function selectEffect(effect) {
    current = effect;
    const token = ++selection;
    for (const button of rows.querySelectorAll('button')) {
        button.setAttribute('aria-pressed', String(button.dataset.id === effect.id));
    }
    title.textContent = effect.label;
    timing.textContent = effect.timing;
    caption.textContent = effect.scene;
    canvas.setAttribute('aria-label', effect.scene);
    variant.replaceChildren(...effect.variants.map(record => new Option(record.label,record.url)));
    variant.disabled = false;
    play.disabled = true;
    selectVariant();
    scene.select(effect).catch(() => {
        if (selection === token) error.textContent = '관련 장면을 불러오지 못했습니다.';
    }).finally(() => {
        if (selection === token) play.disabled = false;
    });
}

function renderList() {
    const query = search.value.trim().toLocaleLowerCase();
    const filtered = catalog.effects.filter(effect => (effect.label+' '+effect.timing).toLocaleLowerCase().includes(query));
    const fragment = document.createDocumentFragment();
    let group = '';
    for (const effect of filtered) {
        if (group !== effect.group) {
            group = effect.group;
            const heading = document.createElement('h3');
            heading.className = 'group-title';
            heading.textContent = group;
            fragment.append(heading);
        }
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'row';
        button.dataset.id = effect.id;
        button.dataset.tooltip = effect.label;
        button.innerHTML = '<span></span><svg aria-hidden="true"><use href="../lucide.svg#chevron-right"></use></svg>';
        button.firstElementChild.textContent = effect.label;
        button.title = effect.label;
        button.setAttribute('aria-pressed',String(current?.id===effect.id));
        button.addEventListener('click',() => selectEffect(effect));
        fragment.append(button);
    }
    if (!filtered.length) {
        const empty = document.createElement('p');
        empty.className = 'group-title';
        empty.textContent = '검색 결과 없음';
        fragment.append(empty);
    }
    rows.replaceChildren(fragment);
    if (filtered.length && !filtered.includes(current)) selectEffect(filtered[0]);
}

play.addEventListener('click', () => {
    if (!audio.paused) return stop();
    const token = ++playback;
    error.textContent = '';
    audio.currentTime = 0;
    audio.play().then(() => {
        if (token !== playback) return;
        toggleLabel(true);
        scene.play(audio);
    }).catch(() => {
        if (token === playback) error.textContent = '효과음을 재생하지 못했습니다.';
    });
});
audio.addEventListener('ended', () => toggleLabel(false));
variant.addEventListener('change', selectVariant);
search.addEventListener('input', renderList);
window.addEventListener('pagehide', stop);

try {
    const response = await fetch('./effects.json');
    if (!response.ok) throw Error(response.status);
    catalog = await response.json();
    scene = new Scene(canvas,catalog);
    search.disabled = false;
    renderList();
} catch {
    error.textContent = '효과음 목록을 불러오지 못했습니다.';
} finally {
    element('workspace').removeAttribute('aria-busy');
}
