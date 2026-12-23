// Browser time/Canvas adapter. All game updates and drawing stay in Rust.
export class FramePump {
    constructor(game, budget = 64, observer = null) {
        if (!Number.isInteger(budget) || budget < 1 || budget > 1000) {
            throw new Error('tick budget must be in 1..=1000');
        }
        if (observer !== null && typeof observer !== 'function') throw new Error('invalid tick observer');
        this.observer = observer;
        this.game = game;
        this.budget = budget;
        this.lastUs = null;
        this.pending = 0;
        this.speedPercent = 100;
        this.fraction = 0;
    }
    setSpeed(percent) {
        if (!Number.isInteger(percent) || percent < 50 || percent > 200 || percent % 10) {
            throw new Error('speed must be 50..200 in steps of 10');
        }
        this.speedPercent = percent;
    }
    suspend() {
        // Hidden-tab wall time is not admitted; already admitted tick debt survives.
        this.lastUs = null;
    }
    frame(timestamp) {
        if (!Number.isFinite(timestamp) || timestamp < 0 || timestamp > Number.MAX_SAFE_INTEGER / 1000) {
            throw new Error('invalid animation timestamp');
        }
        const now = Math.floor(timestamp * 1000);
        const elapsed = this.lastUs === null ? 0 : now - this.lastUs;
        if (elapsed < 0 || elapsed > 3600000000 || this.pending > Number.MAX_SAFE_INTEGER - 122400) {
            throw new Error('animation time or accumulated debt out of range');
        }
        const scaled = elapsed * this.speedPercent + this.fraction;
        let admitted = Math.floor(scaled / 100);
        this.fraction = scaled % 100;
        let due = 0;
        // Each WASM clock call admits at most one hour, even at 200%.
        do {
            const chunk = Math.min(admitted, 3600000000);
            due += this.game.due(chunk);
            admitted -= chunk;
        } while (admitted > 0);
        this.lastUs = now;
        this.pending += due;
        const requested = Math.min(this.pending, this.budget);
        let executed = 0;
        if (this.observer === null) executed = this.game.step(requested);
        else for (let i=0;i<requested;i++) {
            this.observer('before',this.game);
            const count=this.game.step(1);
            if (!count) break;
            executed+=count;
            this.observer('after',this.game);
        }
        this.pending = executed < requested ? 0 : this.pending - executed;
        return executed;
    }
}

export function present(context, rgb, width, height) {
    if (rgb.length !== width * height * 3) throw new Error('invalid RGB frame size');
    const image = context.createImageData(width, height);
    for (let src = 0, dest = 0; src < rgb.length; src += 3, dest += 4) {
        image.data[dest] = rgb[src];
        image.data[dest + 1] = rgb[src + 1];
        image.data[dest + 2] = rgb[src + 2];
        image.data[dest + 3] = 255;
    }
    context.putImageData(image, 0, 0);
}
