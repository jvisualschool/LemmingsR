import {loadScenery, paintGameScene} from './game-scene.js';
const $ = selector => document.querySelector(selector);
const data = await (await fetch('motions.json', {cache:'no-store'})).json();
let playing = false;
let scenery;
let last = performance.now(), speed = 1, direction = 1;
const rows = [];
async function images(side) {
    if (!side) return null;
    const loaded = await Promise.all(side.files.map(src => new Promise((resolve, reject) => {
        const image = new Image(); image.onload = () => resolve(image); image.onerror = () => reject(Error(src)); image.src = src + '?v=' + data.revision;
    })));
    return {...side, images:loaded};
}
const doorX = 207;
function portal(ctx, front) {
    const x = doorX;
    ctx.fillStyle = front ? '#405b7c' : '#080f1a';
    if (!front) {ctx.fillRect(x,40,58,125);ctx.fillStyle='#7eabd8';ctx.fillRect(x-6,34,70,6);ctx.fillRect(x-6,40,6,125);}
    else {ctx.fillRect(x+52,40,6,125);ctx.fillRect(x-6,163,70,4);}
}
function paint(row, side, canvas, frame) {
    const ctx = canvas.getContext('2d'), width = canvas.width, height = canvas.height;
    ctx.clearRect(0,0,width,height);
    if ($('#in-game').checked && scenery) {
        paintGameScene(ctx,row,side,frame,scenery,direction,$('#door').checked);
        return;
    }
    ctx.save();
    if(direction<0 && !(side === row.after && row.kind === 'Blocking')){ctx.translate(width,0);ctx.scale(-1,1);}
    // One world scale for every character, including sinking and large props.
    let scale = 2;
    let originX = width/2;
    let floor = row.kind==='Umbrella' ? 150 : row.kind==='Explosion' ? 390 : row.kind==='Splatting' ? 205 : row.kind==='Vaporizing' ? 185 : 165;
    if (['Digging','Mining'].includes(row.kind)) originX = 95;
    const door = row.kind==='Exiting' && $('#door').checked;
    if (row.kind==='Exiting') {originX=doorX-86+(side===row.after ? 29 : 0);floor=165;}
    ctx.fillStyle='#7890ad';ctx.globalAlpha=.25;ctx.fillRect(12,floor,width-24,1);ctx.globalAlpha=1;
    if(row.kind==='Jumping' && side===row.after){
        ctx.fillStyle='#334961';
        ctx.fillRect(originX+6,floor-16,width/2-18,16);
    }
    if(door)portal(ctx,false);
    if(side){
        const sample = Math.floor(frame * side.images.length / row.after.images.length);
        const index=Math.min(sample,side.images.length-1), image=side.images[index], geometry=side.geometry?.[index]||side;
        ctx.save();
        if (door) {
            ctx.beginPath();
            if (side === row.after) ctx.rect(0, 0, doorX + 52, floor);
            else ctx.rect(0, 0, doorX, height);
            ctx.clip();
        }
        ctx.drawImage(image,originX-geometry.anchor[0]*scale,floor-geometry.anchor[1]*scale,geometry.display[0]*scale,geometry.display[1]*scale);
        ctx.restore();
    } else {ctx.fillStyle='#a6bad4';ctx.font='14px system-ui';ctx.textAlign='center';ctx.fillText('원본 없음',width/2,height/2);}
    if(door)portal(ctx,true);ctx.restore();
}
function draw(row) {
    const count=row.after.images.length, cycle=row.loop?count:count+12;
    const frame=Math.min(count-1,Math.floor(row.time*data.fps)%cycle);
    if(frame===row.drawn&&!row.dirty)return;
    row.drawn=frame;row.dirty=false;
    paint(row,row.before,row.canvases[0],frame);paint(row,row.after,row.canvases[1],frame);
    const live = row.live.images[Math.min(row.live.images.length-1,Math.floor(frame*row.live.images.length/count))];
    const canvas = row.canvases[2], ctx = canvas.getContext('2d');
    const scale = Math.min(canvas.width/live.width, canvas.height/live.height);
    const w = live.width*scale, h = live.height*scale;
    ctx.fillStyle='#101927';ctx.fillRect(0,0,canvas.width,canvas.height);
    ctx.drawImage(live,(canvas.width-w)/2,(canvas.height-h)/2,w,h);
    row.slider.value=frame;row.label.value=`${frame+1} / ${count}`;
}
try {
    for(const spec of data.rows){
        const tr=document.createElement('article');tr.className='motion-card';tr.dataset.kind=spec.kind;tr.id=spec.kind;
        const height=({Explosion:570,Splatting:230,Vaporizing:225,Bashing:210,Mining:200})[spec.kind]||180;
        const width=spec.kind==='Explosion'?570:300;
        tr.innerHTML=`<div class="motion-heading"><h2>${spec.name}</h2><div class="row-controls"><button type="button">재생</button><input type="range" min="0" max="${spec.after.files.length-1}" value="0" aria-label="${spec.name} 프레임"><output></output></div></div><div class="comparison">${['원본 HD','내가 만든 동작','실제 게임 적용본 / Fun '+String(spec.live.level).padStart(2,'0')].map(label=>`<figure><figcaption>${label}</figcaption><canvas width="${width}" height="${height}" aria-label="${spec.name} ${label}"></canvas></figure>`).join('')}</div>`;
        $('#motions').append(tr);
        const [before,after,live]=await Promise.all([spec.before,spec.after,spec.live].map(images));
        const row={...spec,before,after,live,tr,time:0,paused:true,visible:true,dirty:true,canvases:tr.querySelectorAll('canvas'),slider:tr.querySelector('input'),label:tr.querySelector('output')};rows.push(row);
        tr.querySelector('button').onclick=event=>{row.paused=!row.paused;event.target.textContent=row.paused?'재생':'일시정지';};
        row.slider.oninput=()=>{row.paused=true;row.time=Number(row.slider.value)/data.fps;row.dirty=true;tr.querySelector('button').textContent='재생';draw(row);};draw(row);
    }
    $('#status').value=`${rows.length}개 동작`;window.motionReview={rows};
    document.getElementById(location.hash.slice(1))?.scrollIntoView();
} catch(error){$('#status').value='불러오기 실패: '+error.message;throw error;}
const observer=new IntersectionObserver(entries=>{for(const entry of entries){const row=rows.find(r=>r.tr===entry.target);row.visible=entry.isIntersecting;row.dirty=true;}},{rootMargin:'100px'});
rows.forEach(row=>observer.observe(row.tr));
function button(){ $('#play').textContent=playing?'전체 일시정지':'전체 재생'; }
button();$('#play').onclick=()=>{playing=!playing;rows.forEach(row=>{row.paused=!playing;row.tr.querySelector('button').textContent=playing?'일시정지':'재생';});button();};
$('#reset').onclick=()=>rows.forEach(row=>{row.time=0;row.dirty=true;draw(row);});
$('#speed').onchange=event=>speed=Number(event.target.value);
$('#direction').onchange=event=>{direction=Number(event.target.value);rows.forEach(row=>{row.dirty=true;draw(row);});};
$('#in-game').onchange=async event=>{
    const toggle=event.target;
    try {
        if(toggle.checked) scenery=await loadScenery();
        $('#status').value=rows.length+'개 동작';
    } catch(error) {
        toggle.checked=false;
        $('#status').value='게임 지형을 불러오지 못했습니다.';
    }
    rows.forEach(row=>{row.dirty=true;draw(row);});
};
$('#door').onchange=()=>rows.filter(row=>row.kind==='Exiting').forEach(row=>{row.dirty=true;draw(row);});
document.addEventListener('visibilitychange',()=>last=performance.now());
function loop(now){const dt=Math.min(.1,(now-last)/1000);last=now;if(!document.hidden)for(const row of rows){if(!row.paused)row.time+=dt*speed;if(row.visible)draw(row);}requestAnimationFrame(loop);}
requestAnimationFrame(loop);
