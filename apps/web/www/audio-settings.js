export const AUDIO_SETTINGS_KEY = 'rusty-lemmings-volume';
const defaults = {master:40, music:100, effects:100};

export function readAudioSettings() {
    let stored;
    try { stored = JSON.parse(localStorage.getItem(AUDIO_SETTINGS_KEY)); }
    catch { stored = null; }
    return Object.fromEntries(Object.entries(defaults).map(([key, fallback]) => {
        const value = stored?.[key];
        return [key, Number.isInteger(value) && value >= 0 && value <= 100 ? value : fallback];
    }));
}

export function saveAudioSettings(settings) {
    try {
        localStorage.setItem(AUDIO_SETTINGS_KEY, JSON.stringify(settings));
        return true;
    } catch {
        return false;
    }
}

const SOUND_MUTED_KEY = 'rusty-lemmings-sound-muted';

export function readSoundMuted() {
    try { return localStorage.getItem(SOUND_MUTED_KEY) === 'true'; }
    catch { return false; }
}

export function saveSoundMuted(muted) {
    try { localStorage.setItem(SOUND_MUTED_KEY, String(muted)); }
    catch { /* The current tab can still honor the mute button. */ }
}
