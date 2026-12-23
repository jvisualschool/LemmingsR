// Hand-picked horizontal focal points in level pixels, in stage number order.
// Both the HD export and the fallback renderer use the same 240 x 160 window.
const centers = {
    fun: [
         784,  583,  603,  748, 1000,  785, 1068,  353,  718,  758,
         690,  793,  950,  923, 1318,  930,  805,  768,  338,  798,
         708,  705,  120,  818,  965, 1055,  673,  658,  536,  633,
    ],
    tricky: [
        1053,  390,  680,  690,  893,  628,  533,  650,  975,  735,
         855,  840,  320,  518,  730,  673,  650,  760,  575,  783,
         815, 1353,  668,  974,  820,  745,  870,  805,  705,  580,
    ],
    taxing: [
         703,  290,  713,  815,  758,  940,  730,  573, 1000,  955,
         340,  803,  875, 1198,  478,  993,  226,  785,  785,  313,
         830,  858,  845,  570, 1340,  795,  198, 1025,  900, 1013,
    ],
    mayhem: [
        1058,  638,  788,  930,  860,  363,  558,  777,  562,  793,
         998,  803,  693,  937,  820,  615,  911,  700,  733,  794,
         715,  948,  399,  720,  818,  631,  838,  555,  675,  803,
    ],
};

export function frameStage(game, rank, number) {
    game.start_level_rank(rank, number);
    const {width} = JSON.parse(game.asset_info());
    const left = Math.max(0, Math.min(width - 240, centers[rank][number - 1] - 120));
    // Camera movement is quantized to 16 pixels. Crop inside its 320px view.
    game.key('Home', false);
    for (let x = 16; x <= left; x += 16) game.key('ArrowRight', false);
    return left - JSON.parse(game.view_state()).camera;
}

// Local builds can use the original renderer. This game shares immutable level
// files with the player, but never changes the running game's camera or clock.
function originalSheet(game, rank) {
    const sheet = document.createElement('canvas');
    sheet.width = 6 * 240;
    sheet.height = 5 * 160;
    const ctx = sheet.getContext('2d', {alpha: false});
    const tile = ctx.createImageData(240, 160);
    for (let i = 0; i < 30; i++) {
        const offset = frameStage(game, rank, i + 1);
        const rgb = game.frame();
        for (let y = 0, dest = 0; y < 160; y++) {
            let src = (y * 320 + offset) * 3;
            for (let x = 0; x < 240; x++) {
                tile.data[dest++] = rgb[src++];
                tile.data[dest++] = rgb[src++];
                tile.data[dest++] = rgb[src++];
                tile.data[dest++] = 255;
            }
        }
        ctx.putImageData(tile, (i % 6) * 240, Math.floor(i / 6) * 160);
    }
    return sheet;
}

export class StagePicker {
    constructor(dialog, previewGame) {
        this.dialog = dialog;
        this.previewGame = previewGame;
        this.grid = dialog.querySelector('.stage-grid');
        this.tabs = [...dialog.querySelectorAll('[data-rank]')];
        this.hd = document.querySelector('meta[name="game-stage-maps"]')?.content;
        this.cards = Array.from({length: 30}, (_, i) => {
            const button = document.createElement('button');
            const label = document.createElement('span');
            label.textContent = String(i + 1).padStart(2, '0');
            const image = document.createElement('canvas');
            image.width = 480;
            image.height = 320;
            image.setAttribute('aria-hidden', 'true');
            button.type = 'button';
            button.append(image, label);
            button.onclick = () => {
                this.selection = {rank: this.rank, number: i + 1};
                dialog.close();
            };
            this.grid.append(button);
            return button;
        });
        for (const tab of this.tabs) tab.onclick = () => this.showRank(tab.dataset.rank);
        this.grid.addEventListener('keydown', event => {
            const step = {ArrowLeft: -1, ArrowRight: 1, ArrowUp: -6, ArrowDown: 6}[event.key];
            if (!step) return;
            event.preventDefault();
            this.cards[this.cards.indexOf(event.target) + step]?.focus();
        });
        dialog.addEventListener('click', event => {
            if (event.target !== dialog) return;
            const box = dialog.getBoundingClientRect();
            if (event.clientX < box.left || event.clientX > box.right ||
                event.clientY < box.top || event.clientY > box.bottom) dialog.close();
        });
    }

    open(rank, number) {
        this.selection = null;
        this.playing = {rank, number};
        this.dialog.showModal();
        this.showRank(rank);
        this.tabs.find(tab => tab.dataset.rank === rank).focus({preventScroll: true});
    }

    async showRank(rank) {
        this.rank = rank;
        for (const tab of this.tabs) tab.setAttribute('aria-pressed', String(tab.dataset.rank === rank));
        this.grid.setAttribute('aria-label', this.tabs.find(tab => tab.dataset.rank === rank).textContent);
        this.cards.forEach((card, i) => {
            if (rank === this.playing.rank && i + 1 === this.playing.number) card.setAttribute('aria-current', 'true');
            else card.removeAttribute('aria-current');
        });
        if (rank === this.rendered) return;
        this.rendered = null;
        this.grid.setAttribute('aria-busy', 'true');
        let sheet;
        if (this.hd) {
            const image = new Image();
            image.src = this.hd + rank + '.webp';
            try {
                await image.decode();
                if (image.width === 2880 && image.height === 1600) sheet = image;
            } catch { /* Fall back to the installed game data. */ }
            if (rank !== this.rank || !this.dialog.open) return;
        }
        sheet ??= originalSheet(this.previewGame, rank);
        const w = sheet.width / 6, h = sheet.height / 5;
        this.cards.forEach((card, i) => {
            const ctx = card.querySelector('canvas').getContext('2d', {alpha: false});
            ctx.drawImage(sheet, (i % 6) * w, Math.floor(i / 6) * h, w, h, 0, 0, 480, 320);
        });
        this.rendered = rank;
        this.grid.setAttribute('aria-busy', 'false');
    }
}
