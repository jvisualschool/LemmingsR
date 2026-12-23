// Completion UI has its own clock: simulation stops when a level ends.
export class ResultPanel {
    constructor(screen, onAction) {
        this.root = document.createElement('section');
        this.root.className = 'result-panel';
        this.root.hidden = true;
        this.root.setAttribute('role', 'dialog');
        this.root.setAttribute('aria-modal', 'true');
        this.root.setAttribute('aria-labelledby', 'result-title');
        this.root.innerHTML = `<div class="result-content">
            <div class="result-grid">
                <div class="result-hero"><img class="result-portrait" src="./result-retry.webp" alt="" hidden><canvas width="256" height="256" aria-label="즐겁게 춤추는 레밍스"></canvas><h2 id="result-title"></h2><p class="result-level"></p></div>
                <div class="result-stat"><span>구출률</span><span class="result-stat-icon" data-icon="rescued-rate" aria-hidden="true"></span><strong data-stat="saved"></strong></div>
                <div class="result-stat"><span>목표</span><span class="result-stat-icon" data-icon="target" aria-hidden="true"></span><strong data-stat="target"></strong></div>
                <div class="result-stat"><span>구출한 레밍스</span><span class="result-stat-icon" data-icon="rescued-count" aria-hidden="true"></span><strong data-stat="rescued"></strong></div>
                <div class="result-stat"><span>남은 시간</span><span class="result-stat-icon" data-icon="time" aria-hidden="true"></span><strong data-stat="time"></strong></div>
            </div>
            <div class="result-actions"><button class="icon-control game-image-control" type="button" data-action="continue" data-icon="step-forward" aria-label="다음 레벨" data-tooltip="다음 레벨" data-icon="step-forward"></button><button class="icon-control game-image-control" type="button" data-action="restart-level" data-icon="rotate-ccw" aria-label="다시 시작" data-tooltip="다시 시작" data-icon="rotate-ccw"></button><button class="icon-control game-image-control" type="button" data-action="exit" data-icon="log-out" aria-label="나가기" data-tooltip="나가기" data-icon="log-out"></button></div>
        </div>`;
        screen.append(this.root);
        this.portrait = this.root.querySelector('.result-portrait');
        this.canvas = this.root.querySelector('canvas');
        this.context = this.canvas.getContext('2d');
        this.image = new Image();
        this.image.src = new URL('./celebration.png', import.meta.url);
        this.image.onload = () => this.paint(0);
        this.reduced = matchMedia('(prefers-reduced-motion: reduce)');
        this.request = null;
        this.won = false;
        this.root.addEventListener('click', event => {
            const button = event.target.closest('button[data-action]');
            if (button && !button.disabled) onAction(button.dataset.action);
        });
        this.root.addEventListener('keydown', event => {
            if (event.ctrlKey || event.altKey || event.metaKey || event.isComposing) return;
            const action = {Escape:'exit', KeyR:'restart-level'}[event.code];
            if (action) { event.preventDefault(); event.stopPropagation(); if (!event.repeat) onAction(action); }
            if (event.code === 'Tab') {
                const buttons = [...this.root.querySelectorAll('button:not(:disabled):not([hidden])')];
                const index = buttons.indexOf(document.activeElement);
                if (event.shiftKey && index <= 0 || !event.shiftKey && index === buttons.length - 1) {
                    event.preventDefault(); buttons[event.shiftKey ? buttons.length - 1 : 0].focus();
                }
            }
        });
        document.addEventListener('visibilitychange', () => this.animate());
        this.reduced.addEventListener('change', () => this.animate());
    }
    update(state, {exited, loading, canContinue, level}) {
        const completion = state.completion;
        const show = !exited && !loading && completion && completion.phase !== 'Playing';
        const opening = this.root.hidden && show;
        this.root.hidden = !show;
        this.root.parentElement.classList.toggle('result-open', Boolean(show));
        this.won = completion?.phase === 'Won';
        if (show) {
            this.root.querySelector('h2').textContent = this.won ? 'Level complete!' : '다시 도전!';
            this.root.querySelector('.result-level').textContent = level;
            const seconds = state.session.seconds_remaining;
            const values = {saved:`${completion.rescued_percent}%`, target:`${completion.target_percent}%`, rescued:`${completion.rescued} / ${completion.original_total}`, time:`${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`};
            for (const [key, value] of Object.entries(values)) this.root.querySelector(`[data-stat="${key}"]`).textContent = value;
            const next = this.root.querySelector('[data-action="continue"]');
            next.hidden = !this.won || !canContinue;
            this.root.querySelector('[data-action="exit"]').hidden = this.won;
            this.canvas.hidden = !this.won;
            this.portrait.hidden = this.won;
            if (opening) { this.start = performance.now(); (next.hidden ? this.root.querySelector('[data-action="restart-level"]') : next).focus({preventScroll:true}); }
        }
        this.animate();
    }
    paint(frame) {
        if (!this.image.complete || !this.image.naturalWidth) return;
        this.context.clearRect(0, 0, 256, 256);
        this.context.drawImage(this.image, frame % 4 * 128, Math.floor(frame / 4) * 128, 128, 128, 0, 0, 256, 256);
        this.canvas.dataset.frame = String(frame);
    }
    animate() {
        if (this.request !== null) cancelAnimationFrame(this.request);
        this.request = null;
        if (this.root.hidden || !this.won || document.hidden) return;
        if (this.reduced.matches) { this.paint(0); return; }
        const tick = now => {
            this.paint(Math.floor((now - this.start) * 12 / 1000) % 16);
            this.request = requestAnimationFrame(tick);
        };
        this.request = requestAnimationFrame(tick);
    }
}
