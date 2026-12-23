import {GameSoundtrack, LocalMusic} from './local-music.js';
// Bounded AudioBufferSource scheduling works on LAN HTTP without a worklet.
// Rust owns decoding/OPL/PCM; this adapter owns activation, nodes and device time.
export class AudioHost {
    constructor(getGame, WebAudio, changed = () => {}, active = () => true,
        createContext = () => new globalThis.AudioContext({latencyHint:'interactive'}), musicChanged = () => {}) {
        this.getGame=getGame;this.WebAudio=WebAudio;this.changed=changed;this.active=active;this.createContext=createContext;
        this.music=new LocalMusic(()=>this.context,musicChanged);
        this.soundtrack = new GameSoundtrack(() => this.context);
        this.pauseTrack = new LocalMusic(() => this.context, () => {}, {revokeURL: () => {}});
        this.waiting = false;
        this.pauseTrackTitle = null;
        this.nativeMusic=true;this.musicMode='original';this.musicVolume=100;this.effectsVolume=100;
        this.context=null;this.pipe=null;this.sources=new Set();this.nextTime=0;
        this.muted=true;this.held=false;this.starting=false;this.volume=40;this.ticket=0;this.timer=null;
        this.submitted=0;this.underruns=0;this.error=null;
        this.notify('off');
    }
    notify(state) { this.changed({state,volume:this.volume,muted:this.muted,error:this.error}); }
    clear() {
        for(const source of this.sources) {source.onended=null;try{source.stop();}catch{}try{source.disconnect();}catch{}}
        this.sources.clear();this.nextTime=0;
    }
    stopTimer() {if(this.timer!==null)clearInterval(this.timer);this.timer=null;}
    ensureContext() {
        if (this.context && this.context.state !== 'closed') return this.context;
        this.pipe?.free(); this.pipe = null;
        this.music.resetContext();
        this.soundtrack.resetContext();
        this.pauseTrack.resetContext();
        const context = this.createContext();
        this.context = context;
        context.onstatechange = () => {
            if (context === this.context && !this.muted && !this.held && !this.starting && context.state !== 'running') {
                this.failure(new Error('audio context interrupted'));
            }
        };
        return context;
    }
    startIfAllowed() {
        if (!this.muted || this.held || !this.active()) return;
        try {
            const context = this.ensureContext();
            const ticket = this.ticket;
            const start = () => {
                if (context === this.context && context.state === 'running' &&
                    ticket === this.ticket && this.muted && !this.held && this.active()) void this.activate();
            };
            if (context.state === 'running') start();
            else context.addEventListener('statechange', start, {once: true});
        } catch { /* Manual activation can retry if the browser needs a gesture. */ }
    }
    async activate() {
        const ticket=++this.ticket;this.muted=false;this.error=null;
        if(this.held){this.notify('held');return;}
        this.starting=true;this.notify('starting');
        try {
            const context = this.ensureContext();
            // resume is invoked synchronously inside the user's click handler.
            // A blocked context may leave its promise pending; allow a retry.
            let timeout;
            try {await Promise.race([context.resume(),new Promise((_,reject)=>{timeout=setTimeout(()=>reject(new Error('activation timeout')),3000);})]);}
            finally {clearTimeout(timeout);}
            if(ticket!==this.ticket||this.muted||this.held||context!==this.context)return;
            if(context.state!=='running')throw new Error('audio context suspended');
            if(!this.pipe)this.pipe=new this.WebAudio(context.sampleRate);
            this.pipe.set_volume(this.volume);this.applyMix();this.pipe.suspend();this.clear();
            this.starting=false;
            this.service();
            if(!this.muted) {
                this.stopTimer();this.timer=setInterval(()=>this.service(),20);this.notify('on');
            }
        } catch(error) {if(ticket===this.ticket)this.failure(error);}
    }
    mute() {
        ++this.ticket;this.muted=true;this.starting=false;this.stopTimer();this.clear();this.pipe?.suspend();this.pauseMusic();
        this.context?.suspend().catch(()=>{});this.notify('off');
    }
    hold(value) {
        if(this.held===value)return;
        this.held=value;
        if(value) {this.pauseMusic();++this.ticket;this.starting=false;this.stopTimer();this.clear();this.pipe?.suspend();this.context?.suspend().catch(()=>{});if(!this.muted)this.notify('held');}
        else if(!this.muted)void this.activate();
    }
    setVolume(value) {
        if(!Number.isInteger(value)||value<0||value>100)throw new Error('volume must be in 0..=100');
        this.pipe?.set_volume(value);this.volume=value;this.applyMix();this.clear();
        this.notify(this.muted?'off':this.held?'held':this.starting?'starting':'on');
    }
    pauseMusic() {
        this.music.sync(false, null, false);
        this.soundtrack.sync(false, null, false);
        this.pauseTrack.sync(false, null, false);
        this.waiting = false;
    }
    applyMix() {
        this.pipe?.set_mix?.(this.nativeMusic&&!this.waiting?this.musicVolume:0,this.effectsVolume);
        for (const player of [this.music, this.soundtrack, this.pauseTrack]) {
            player.setVolume(this.musicVolume);
            player.setMasterVolume(this.volume);
        }
    }
    setMusicMode(mode) {
        if(!['logic','original','custom','off'].includes(mode))throw new Error('invalid music mode');
        this.musicMode=mode;this.nativeMusic=mode==='original';this.pauseMusic();this.applyMix();this.clear();
        this.service();
    }
    setLogicMusic({pause, ...stages}) {
        this.pauseTrack.dispose();
        this.pauseTrackTitle = pause || null;
        this.soundtrack.setStageTracks(stages);
    }
    setMix(music,effects) {
        for(const value of [music,effects])if(!Number.isInteger(value)||value<0||value>100)throw new Error('volume must be in 0..=100');
        this.musicVolume=music;this.effectsVolume=effects;this.applyMix();this.clear();
    }
    failure(error) {
        this.pauseMusic();
        ++this.ticket;this.error=String(error);this.muted=true;this.starting=false;
        this.stopTimer();this.clear();this.pipe?.suspend();this.context?.suspend().catch(()=>{});this.notify('error');
    }
    service() {
        if(!this.pipe||!this.context||this.starting||this.muted||this.held)return;
        try {
            const audible=this.active()&&this.context.state==='running';
            if(this.nextTime&&this.nextTime<this.context.currentTime-0.15) {
                this.underruns++;this.clear();this.pipe.suspend();
            }
            const game=this.getGame();
            if(this.pipe.prepare(game,audible))this.clear();
            const state=game.sound_state?JSON.parse(game.sound_state()):{generation:0,playing:true};
            const paused = Boolean(game.paused?.());
            const waiting = audible && paused && this.musicMode !== 'off';
            // The public soundtrack has fewer MP3s than the local studio build.
            const nativeMusic = this.musicMode === 'original' || (this.musicMode === 'logic' &&
                !this.soundtrack.stageTracks.has(game.difficulty() + '-' + String(game.level()).padStart(2, '0')));
            if (waiting !== this.waiting || nativeMusic !== this.nativeMusic) {
                this.nativeMusic = nativeMusic;
                this.waiting = waiting;
                this.applyMix();
                this.clear();
            }
            this.music.sync(audible&&!paused&&this.musicMode==='custom',state.generation,state.playing,!paused);
            if (this.musicMode === 'logic') {
                this.soundtrack.syncLevel(audible&&!paused, state.generation, game.level(), state.playing, game.difficulty());
            }
            if (waiting && this.pauseTrackTitle && !this.pauseTrack.media) {
                this.pauseTrack.install('./bgm/pause.mp3', this.pauseTrackTitle);
            }
            this.pauseTrack.sync(waiting, state.generation, waiting);
            if(!audible){this.clear();return;}
            const now=this.context.currentTime;
            // Each call schedules at most eight small mono buffers. Neither
            // event-loop stalls nor device clock jumps accumulate playback debt.
            for(let n=0;n<8&&this.sources.size<8;n++) {
                const at=Math.max(this.nextTime,now+0.005);
                if(at>=now+0.06)break;
                const pcm=this.pipe.render(512);
                const buffer=this.context.createBuffer(1,pcm.length,this.context.sampleRate);
                const samples=buffer.getChannelData(0);
                for(let i=0;i<pcm.length;i++)samples[i]=pcm[i]/32768;
                const source=this.context.createBufferSource();source.buffer=buffer;
                source.connect(this.context.destination);source.onended=()=>{source.disconnect();this.sources.delete(source);};
                this.sources.add(source);source.start(at);
                this.nextTime=at+pcm.length/this.context.sampleRate;this.submitted+=pcm.length;
            }
        }catch(error){this.failure(error);}
    }
    async dispose() {
        this.mute();this.music.dispose();this.soundtrack.dispose();this.pauseTrack.dispose();this.pipe?.free();this.pipe=null;
        const context=this.context;this.context=null;
        if(context){context.onstatechange=null;try{await context.close();}catch{}}
    }
}
