import {loadScenery, paintGameScene} from './game-scene.js';

const loadImage = async url => {
    const image = new Image();
    image.src = url;
    await image.decode();
    return image;
};

export class Scene {
    constructor(canvas, catalog) {
        this.canvas = canvas;
        this.context = canvas.getContext('2d');
        this.catalog = catalog;
        this.cache = new Map();
        this.reduced = matchMedia('(prefers-reduced-motion: reduce)');
        this.token = 0;
    }

    frames(spec) {
        if (!this.cache.has(spec.url)) {
            const loaded = loadImage(spec.url).then(sheet => spec.rects.map(([x,y,w,h]) => {
                const cell = document.createElement('canvas');
                cell.width = w;
                cell.height = h;
                cell.getContext('2d').drawImage(sheet,x,y,w,h,0,0,w,h);
                return cell;
            })).catch(error => {
                this.cache.delete(spec.url);
                throw error;
            });
            this.cache.set(spec.url, loaded);
        }
        return this.cache.get(spec.url);
    }

    stop() {
        cancelAnimationFrame(this.request);
    }

    async select(effect) {
        this.stop();
        const token = ++this.token;
        this.current = null;
        const loadMotion = async kind => {
            const spec = this.catalog.motions[kind];
            const images = await this.frames(spec);
            return {kind, bounds:spec.bounds, after:{images, geometry:spec.geometry}};
        };
        const object = this.catalog.objects[effect.overlay];
        const overlayIcon = ['skill','assigned','denied'].includes(effect.overlay) ? 'digger'
            : effect.overlay === 'nuke' ? 'nuke' : null;
        const [textures, row, falling, objectImages, icon] = await Promise.all([
            loadScenery(),
            loadMotion(effect.motion),
            effect.impact_at ? loadMotion('Falling') : null,
            object ? this.frames(object) : null,
            overlayIcon ? loadImage('scenery/'+overlayIcon+'.png') : null,
        ]);
        if (token !== this.token) return;
        this.current = {effect, textures, row, falling, objectImages, icon};
        const poster = effect.overlay === 'hatch' || falling ? 0 : Math.floor(row.after.images.length * .30);
        this.paint(poster, 0, falling ?? row);
    }

    paint(frame, progress, row = this.current.row) {
        const {effect, textures, objectImages, icon} = this.current;
        const context = this.context;
        const object = objectImages?.[Math.min(objectImages.length-1, Math.floor(progress*objectImages.length))];
        const sceneTextures = effect.overlay === 'hatch' ? {...textures, hatch:object} : textures;
        paintGameScene(context, row, row.after, frame, sceneTextures, 1, true);

        const {width, height} = this.canvas;
        const view = height / 180;
        context.save();
        context.scale(view, view);
        const w = width/view;
        if (effect.overlay.startsWith('trap-')) {
            const size = Math.min(76 / object.height, 100 / object.width);
            context.drawImage(object, w*.62, 134-object.height*size, object.width*size, object.height*size);
        } else if (icon) {
            context.fillStyle = '#272727';
            context.strokeStyle = effect.overlay === 'denied' ? '#d87562' : '#d69255';
            context.lineWidth = 1.3;
            context.beginPath();
            context.roundRect(w*.66,87,40,37,4);
            context.fill();
            context.stroke();
            context.drawImage(icon,w*.66+4,89,32,32);
            if (effect.overlay === 'assigned' || effect.overlay === 'denied') {
                context.fillStyle = effect.overlay === 'assigned' ? '#ffe0b7' : '#ff9c8e';
                context.font = 'bold 15px system-ui';
                context.fillText(effect.overlay === 'assigned' ? '✓' : '×',w*.66+30,94);
            }
        } else if (effect.overlay === 'count') {
            context.font = 'bold 17px system-ui';
            context.fillStyle = '#ffc585';
            context.textAlign = 'center';
            context.fillText(String(Math.max(1,3-Math.floor(progress*3))),w*.48,57);
        } else if (effect.overlay === 'steel') {
            context.fillStyle = '#536671';
            context.fillRect(w*.58, 87, 39, 50);
            context.strokeStyle = '#809ba9';
            context.strokeRect(w*.58+2,89,35,46);
        } else if (effect.overlay === 'fire') {
            context.fillStyle = '#b5502b';
            context.fillRect(w*.37,133,w*.27,4);
        }
        context.restore();
        this.canvas.dataset.frame = String(frame);
    }

    play(audio) {
        this.stop();
        if (!this.current) return;
        const {effect, row, falling} = this.current;
        const frames = row.after.images.length;
        const duration = Math.max(500, frames / 18 * 1000);
        if (this.reduced.matches) {
            this.paint(Math.floor(frames*.45), .45);
            return;
        }
        const start = performance.now();
        const tick = now => {
            let elapsed = Math.max(0, now-start) / duration;
            let active = row;
            if (falling) {
                const time = audio.currentTime;
                if (time < effect.impact_at) {
                    active = falling;
                    elapsed = time / effect.impact_at;
                } else {
                    elapsed = (time-effect.impact_at) * 1000 / duration;
                }
            }
            const progress = Math.min(1, elapsed);
            const count = active.after.images.length;
            this.paint(Math.min(count-1, Math.floor(progress*count)), progress, active);
            if (falling ? !audio.paused && !audio.ended : progress < 1) {
                this.request = requestAnimationFrame(tick);
            }
        };
        this.request = requestAnimationFrame(tick);
    }
}
