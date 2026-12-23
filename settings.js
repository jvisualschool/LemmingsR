import {readAudioSettings, saveAudioSettings} from './audio-settings.js';

const gameLink = document.querySelector('#return-to-game');
if (gameLink && window.parent === window) {
    const modeKey = 'lemmings-settings-presentation';
    const validMode = value => value === 'hd' || value === 'original';
    let mode = new URLSearchParams(location.search).get('presentation');
    try {
        if (validMode(mode)) sessionStorage.setItem(modeKey, mode);
        else mode = sessionStorage.getItem(modeKey);
    } catch { /* The mode from the incoming link still works without storage. */ }
    if (validMode(mode)) gameLink.href = `./?presentation=${mode}`;
    gameLink.hidden = false;
} else if (!gameLink) {
    const settings = readAudioSettings();
    const message = document.querySelector('#settings-error');
    for (const [key, value] of Object.entries(settings)) {
        const slider = document.getElementById(key);
        const label = document.getElementById(key + '-value');
        slider.value = value;
        label.value = value + '%';
        slider.addEventListener('input', () => {
            settings[key] = Number(slider.value);
            label.value = slider.value + '%';
            message.hidden = saveAudioSettings(settings);
            message.textContent = message.hidden ? '' : '브라우저에 설정을 저장하지 못했습니다.';
        });
    }
}
