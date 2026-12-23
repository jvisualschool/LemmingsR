const waterFrames = 8;
let scenery;

export function loadScenery() {
    if (!scenery) {
        const names = ['ground', 'exit', 'hatch', ...Array.from({length: waterFrames}, (_, i) => 'water-' + i)];
        scenery = Promise.all(names.map(async name => {
            const image = new Image();
            image.src = 'scenery/' + name + '.png';
            await image.decode();
            return [name, image];
        })).then(Object.fromEntries).catch(error => {
            scenery = undefined;
            throw error;
        });
    }
    return scenery;
}

export function paintGameScene(ctx, row, side, frame, textures, direction, showDoor) {
    const {width, height} = ctx.canvas;
    // Frame the playfield at a common character scale, leaving room for the explosion.
    const view = Math.min(width / 300, height / 180);
    ctx.save();
    ctx.scale(view, view);
    const w = width / view, h = height / view;
    if (direction < 0) {
        ctx.translate(w, 0);
        ctx.scale(-1, 1);
    }
    const kind = row.kind, count = row.after.images.length;
    const t = frame / Math.max(1, count - 1);
    const floor = Math.round(h * .76);
    const scale = kind === 'Explosion' ? Math.min(1,(h-floor-4)/row.bounds[3],(floor-4)/-row.bounds[1]) : 1;
    let x = w * .48, y = floor;
    const doorX = w * .70;
    // Fractions measured on the HD exit cell: inner jamb at x=155, sill at y=158.
    const exitHeight=116;
    const exitWidth=exitHeight*textures.exit.width/textures.exit.height;
    const exitLeft=doorX-exitWidth*.5;
    const exitTop=floor-exitHeight*158/180;
    const innerJamb=exitLeft+exitWidth*155/240;
    ctx.fillStyle = '#080b10';
    ctx.fillRect(0, 0, w, h);
    const rock = ctx.createPattern(textures.ground, 'repeat');
    rock.setTransform(new DOMMatrix().scale(.46));
    function terrain(points) {
        ctx.beginPath();
        for (const [i, [px, py]] of points.entries()) {
            if (i === 0) ctx.moveTo(px, py);
            else ctx.lineTo(px, py);
        }
        ctx.closePath();
        ctx.fillStyle = rock;
        ctx.fill();
    }
    function ground(profile) {
        terrain([...profile, [w,h], [0,h]]);
    }
    if (kind === 'Drowning') {
        terrain([[0,floor-16],[34,floor-16],[47,floor+20],[57,h],[0,h]]);
        terrain([[w-45,floor+5],[w-30,floor-18],[w,floor-18],[w,h],[w-66,h]]);
    } else if (kind === 'Digging') {
        x = w*.48;
        y = floor + 9*t;
        ground([[0,floor-14],[x-23,floor-14],[x-23,y],[x+24,y],[x+24,floor-14],[w,floor-14]]);
    } else if (kind === 'Mining') {
        x = w*.43+9*t;
        y = floor+6*t;
        ground([[0,floor-24],[x-42,floor-24],[x,y],[x+23,y],[x+42,y-21],[w,floor-25]]);
    } else if (kind === 'Bashing') {
        x = w*.47+8*t;
        ground([[0,floor],[x+28,floor],[x+28,floor-48],[w,floor-48]]);
    } else if (kind === 'Climbing' || kind === 'Hoisting') {
        const ledge = floor-50;
        x = w*.53;
        y = kind === 'Climbing' ? floor-10-30*t : ledge+21*(1-t);
        ground([[0,floor],[x+13,floor],[x+13,ledge],[w,ledge]]);
    } else if (kind === 'Jumping') {
        ground([[0,floor],[x+3,floor],[x+3,floor-8],[w,floor-8]]);
    } else if (kind === 'Building' || kind === 'Shrugging') {
        const backpackBuilder = kind === 'Building' && side === row.after;
        const stairStart = x - (backpackBuilder ? 43 : 39);
        const treadWidth = backpackBuilder ? 23 : 13;
        const bankEdge = backpackBuilder ? stairStart + 6 : w*.28;
        ground([[0,floor+11],[bankEdge,floor+11],[w*.48,floor+32],[w,floor+32]]);
        for (let i = 0; i < 6; i++) {
            ctx.fillStyle = i%2 ? '#bb7243' : '#ce8a55';
            ctx.fillRect(stairStart+i*6, floor+10-i*2, treadWidth, 3);
        }
        // The backpack sprite places its brick nine pixels ahead of its anchor.
        if (backpackBuilder) x -= 9;
    } else {
        ground([[0,floor-5],[w*.12,floor-6],[w*.20,floor],[w*.78,floor],[w*.88,floor-3],[w,floor]]);
        if (kind === 'Walking') x += (t-.5)*28;
        if (kind === 'Falling' || kind === 'Umbrella') {
            ctx.drawImage(textures.hatch,28,4,63,28);
            x = w*.46 + (kind==='Umbrella' ? 15*t : 0);
            y = floor-18+17*t;
        }
        if (kind === 'Exiting') {
            if (showDoor) ctx.drawImage(textures.exit,exitLeft,exitTop,exitWidth,exitHeight);
            x = doorX-43;
            // The original frames are in-place. The backpack walk includes its approach and descent.
            if (side===row.before) x += 76*t*t;
        } else if (kind === 'Celebration') {
            ctx.drawImage(textures.exit,doorX-28,floor-51,66,51);
        }
    }
    if (side) {
        const index = Math.min(side.images.length-1, Math.floor(frame*side.images.length/count));
        const geom = side.geometry?.[index] || side;
        ctx.save();
        if (kind==='Drowning') {
            ctx.beginPath();
            ctx.rect(0,0,w,floor);
            ctx.clip();
        }
        if (kind==='Exiting' && showDoor) {
            ctx.beginPath();
            ctx.rect(0,0,innerJamb,side === row.after ? floor : h);
            ctx.clip();
        }
        ctx.translate(x,y);
        if (direction<0 && side===row.after && kind==='Blocking') ctx.scale(-1,1);
        ctx.drawImage(side.images[index],-geom.anchor[0]*scale,-geom.anchor[1]*scale,
            geom.display[0]*scale,geom.display[1]*scale);
        ctx.restore();
    } else {
        ctx.restore();
        ctx.save();
        ctx.fillStyle='#d9e6f4';
        ctx.font='14px system-ui';
        ctx.textAlign='center';
        ctx.fillText('원본 없음',width/2,height/2);
    }
    if (kind === 'Drowning' && side) {
        // The foreground wave occludes the sprite’s flat, prerendered waterline.
        const water=textures['water-'+frame%waterFrames];
        const tileWidth=71;
        const tileHeight=tileWidth*water.height/water.width;
        const surface=floor-tileHeight*.55;
        ctx.save();
        ctx.beginPath();
        ctx.rect(30,surface,w-58,h-surface);
        ctx.clip();
        for (let px=30;px<w-28;px+=tileWidth-1) {
            ctx.drawImage(water,0,water.height-2,water.width,2,
                px,surface+tileHeight-1,tileWidth,h-surface-tileHeight+1);
            ctx.drawImage(water,px,surface,tileWidth,tileHeight);
        }
        ctx.restore();
    }
    ctx.restore();
}
