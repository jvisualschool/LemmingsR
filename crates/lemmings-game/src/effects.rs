//! The supplied 48 kHz recordings are shared by the web and SDL device adapters.
use crate::{LevelRun, sound::SoundEvent};
use lemmings_core::{ActorState, Difficulty, LevelId, MotionAction, SoundCue};

#[derive(Clone, Copy)]
struct Clip {
    bytes: &'static [u8],
    offset: usize,
    frames: usize,
}
include!(concat!(env!("OUT_DIR"), "/sample_bank.rs"));

impl Clip {
    fn sample(self, frame: usize) -> i32 {
        let i = self.offset + frame * 3;
        i32::from(i16::from_le_bytes([self.bytes[i + 1], self.bytes[i + 2]]))
    }

    fn interpolate(self, phase: u64, rate: u64) -> i32 {
        let frame = (phase / rate) as usize;
        let fraction = (phase % rate) as i64;
        let a = self.sample(frame);
        let b = self.sample((frame + 1).min(self.frames - 1));
        a + (i64::from(b - a) * fraction / rate as i64) as i32
    }
}

impl Effect {
    fn priority(self) -> u8 {
        use Effect::*;
        match self {
            BootStep | ClimbGrip | UmbrellaThrust | BlastDebris => 0,
            FallYelp | ResultWin | ResultLoss | NukeArm | BombReact | ExitCheer | BuilderWarn => 3,
            Blast | BlastBody | SkillBeep | BombBeep | FallSplat | WaterSplash | SkillDenied
            | SkillAssign => 2,
            _ => 1,
        }
    }
    fn gain(self) -> i32 {
        match self {
            Self::Blast => return 94,
            Self::BlastBody => return 39,
            Self::BlastDebris => return 30,
            Self::FallSplat => return 23,
            Self::SkillBeep | Self::BombBeep => return 65,
            Self::UmbrellaThrust => return 42,
            _ => {}
        }
        match self.priority() {
            0 => 20,
            1 => 40,
            2 => 57,
            _ => 67,
        }
    }
    fn cue(event: &SoundEvent) -> Option<Self> {
        use SoundCue::*;
        Some(match event.source.cue {
            SkillButtonSelect => Self::UiSelect,
            EntranceOpening => Self::HatchOpen,
            LetsGo => Self::StartCall,
            AssignSkill(_) => Self::SkillAssign,
            AssignmentBlocked(_) => Self::SkillDenied,
            OhNo => Self::BombReact,
            BuilderWarning => Self::BuilderWarn,
            HitsSteel => Self::SteelHit,
            Explosion => Self::Blast,
            Vaporizing => Self::Vaporize,
            Yippee => Self::ExitCheer,
            Drowning => Self::WaterSplash,
            Splat => Self::FallYelp,
            DigStroke => Self::DigSoil,
            Trap { .. } => match event.raw_trap? {
                6 => Self::Trap06,
                7 => Self::Trap07,
                9 => Self::Trap09,
                14 => Self::Trap14,
                15 => Self::Trap15,
                _ => return None,
            },
            MusicStart | LevelFinished => return None,
        })
    }
}

/// Coalesce crowd foley between audio services, including when muted.
#[derive(Default)]
pub(crate) struct Foley {
    bits: u64,
}
impl Foley {
    pub(crate) fn push(&mut self, effect: Effect) {
        self.bits |= 1 << effect as usize;
    }
    pub(crate) fn actor(&mut self, old: ActorState, a: ActorState, camera: i32) {
        use MotionAction::*;
        if a.removed.is_some() || !(camera..camera + 320).contains(&a.x) {
            return;
        }
        if a.countdown_digit().is_some() && old.countdown_digit() != a.countdown_digit() {
            self.push(if matches!(a.countdown_digit(), Some(1..=3)) {
                Effect::BombBeep
            } else {
                Effect::BombTick
            });
        }
        match a.action {
            Walking if matches!(old.action, Falling | Floating | Jumping | Hoisting) => {
                self.push(Effect::LedgeLand)
            }
            Walking if a.x != old.x && a.frame.is_multiple_of(4) => self.push(Effect::BootStep),
            Climbing | Hoisting if a.frame % 4 == 1 => self.push(Effect::ClimbGrip),
            Floating if old.action != Floating => self.push(Effect::UmbrellaOpen),
            Blocking if old.action != Blocking => self.push(Effect::StopSign),
            _ => {}
        }
    }
}

struct Voice {
    effect: Effect,
    clip: Clip,
    phase: u64,
    delay: u32,
}

// The first strong transient occurs just after this frame (1.65 s in the review).
const FALL_IMPACT_FRAME: u64 = 79_200;
const FALL_VOICE_FADE: u64 = 960;
const FALL_CROWD_FRAMES: u64 = 5_760;

struct FatalFallVoice {
    actor: Option<u32>,
    phase: u64,
    end_frame: u64,
}

impl FatalFallVoice {
    fn sample(&mut self, clip: Clip, rate: u64) -> i32 {
        let frame = self.phase / rate;
        if frame >= self.end_frame {
            return 0;
        }
        let mut sample = clip.interpolate(self.phase, rate);
        self.phase += 48_000;
        if self.actor.is_some() {
            let fade = FALL_VOICE_FADE.min(self.end_frame / 3).max(1);
            sample = sample * ((self.end_frame - frame).min(fade) as i32) / fade as i32;
        }
        sample * Effect::FallYelp.gain() / 100
    }
}

pub(crate) struct SampleMixer {
    voices: Vec<Voice>,
    fatal_fall: Option<FatalFallVoice>,
    revised_samples: bool,
    revise_all_levels: bool,
    variants: [u8; BANK.len()],
    clock: u64,
    next: [u64; BANK.len()],
}
impl Default for SampleMixer {
    fn default() -> Self {
        Self {
            voices: Vec::with_capacity(12),
            fatal_fall: None,
            revised_samples: false,
            revise_all_levels: false,
            variants: [0; BANK.len()],
            clock: 0,
            next: [0; BANK.len()],
        }
    }
}
impl SampleMixer {
    pub(crate) fn with_revisions_in_all_levels() -> Self {
        Self {
            revised_samples: true,
            revise_all_levels: true,
            ..Self::default()
        }
    }

    pub(crate) fn clear(&mut self) {
        self.voices.clear();
        self.fatal_fall = None;
        self.next.fill(0);
    }
    pub(crate) fn set_level(&mut self, level: LevelId) {
        let revised_samples = self.revise_all_levels
            || (level.difficulty() == Difficulty::Fun && matches!(level.number(), 1..=3));
        if self.revised_samples != revised_samples {
            self.clear();
            self.revised_samples = revised_samples;
        }
    }

    fn clips(&self, effect: Effect) -> &'static [Clip] {
        let index = effect as usize;
        if self.revise_all_levels {
            WEB_BANK[index]
        } else if self.revised_samples
            && let Some(clip) = &REVISED_BANK[index]
        {
            std::slice::from_ref(clip)
        } else {
            BANK[index]
        }
    }

    pub(crate) fn play(&mut self, effect: Effect, delay_ms: u32, rate: u32) {
        let i = effect as usize;
        let clips = self.clips(effect);
        if clips.is_empty() || self.clock < self.next[i] {
            return;
        }
        if self.voices.len() >= 12 {
            let (index, quietest) = self
                .voices
                .iter()
                .enumerate()
                .min_by_key(|(_, v)| v.effect.priority())
                .unwrap();
            if quietest.effect.priority() > effect.priority() {
                return;
            }
            self.voices.swap_remove(index);
        }
        let index = self.variants[i] as usize % clips.len();
        let clip = clips[index];
        self.variants[i] = ((index + 1) % clips.len()) as u8;
        let spacing_ms = match effect {
            Effect::BashHit | Effect::MineHit => 230,
            Effect::BootStep => 130,
            Effect::ExitCheer if self.revised_samples => 190,
            _ => 65,
        };
        self.next[i] = self.clock + u64::from(rate) * spacing_ms / 1000;
        self.voices.push(Voice {
            effect,
            clip,
            phase: 0,
            delay: delay_ms * rate / 1000,
        });
    }
    fn sync_fatal_fall(&mut self, events: &[SoundEvent], game: &LevelRun, rate: u32) {
        let rate = u64::from(rate);
        if events
            .iter()
            .any(|event| event.source.cue == SoundCue::Splat)
        {
            // Coalesce near-simultaneous contacts without layering this same clip.
            if !self.fatal_fall.as_ref().is_some_and(|voice| {
                voice.actor.is_none() && voice.phase / rate < FALL_IMPACT_FRAME + FALL_CROWD_FRAMES
            }) {
                self.fatal_fall = Some(FatalFallVoice {
                    actor: None,
                    phase: FALL_IMPACT_FRAME * rate,
                    end_frame: self.clips(Effect::FallYelp)[0].frames as u64,
                });
            }
            return;
        }
        if self
            .fatal_fall
            .as_ref()
            .is_some_and(|voice| voice.actor.is_none())
        {
            return;
        }
        if game.session.desired_paused() || game.session.result().is_some() {
            self.fatal_fall = None;
            return;
        }
        let current = self.fatal_fall.as_ref().and_then(|voice| voice.actor);
        let tick_rate = u64::from(game.ticks_per_second());
        let horizon = (FALL_IMPACT_FRAME * tick_rate).div_ceil(48_000) as u32;
        let terrain = game.session.terrain();
        let solid = |x: i32, y: i32| {
            x >= 0
                && y >= 0
                && (x as usize) < game.assets.width
                && (y as usize) < game.assets.height
                && terrain[y as usize * game.assets.width + x as usize] != 0
        };
        let next = game
            .session
            .actors
            .iter()
            .filter_map(|actor| {
                let a = actor.state();
                if !(game.view.camera..game.view.camera + 320).contains(&a.x) {
                    return None;
                }
                a.fatal_fall_landing_within(horizon, solid)
                    .map(|ticks| (a.id, ticks))
            })
            .min_by_key(|&(id, ticks)| (Some(id) != current, ticks));
        if next.map(|(id, _)| id) != current {
            self.fatal_fall = next.map(|(id, ticks)| FatalFallVoice {
                actor: Some(id),
                phase: 0,
                end_frame: (u64::from(ticks) * 48_000 / tick_rate).min(FALL_IMPACT_FRAME),
            });
        }
    }

    pub(crate) fn events(&mut self, events: &[SoundEvent], game: &LevelRun, rate: u32) {
        use Effect::*;
        if self.revised_samples {
            self.sync_fatal_fall(events, game, rate);
        }
        for e in events {
            if let Some(effect) = Effect::cue(e)
                && (!self.revised_samples || effect != FallYelp)
            {
                self.play(effect, 0, rate);
                match effect {
                    FallYelp => self.play(FallSplat, 75, rate),
                    Blast => {
                        self.play(BlastBody, 0, rate);
                        self.play(BlastDebris, 180, rate);
                    }
                    SkillAssign => self.play(SkillBeep, 0, rate),
                    WaterSplash => self.play(UnderwaterBubble, 170, rate),
                    ExitCheer => self.play(ExitStairs, 100, rate),
                    _ => {}
                }
            }
            if e.source.cue == SoundCue::LevelFinished
                && let Some(r) = game.session.result()
            {
                self.play(if r.success { ResultWin } else { ResultLoss }, 0, rate);
                if r.success {
                    self.play(VictoryDance, 380, rate);
                }
            }
        }
        for effect in [
            BootStep,
            ClimbGrip,
            LedgeLand,
            BrickPlace,
            BashHit,
            MineHit,
            StopSign,
            UmbrellaOpen,
            BombTick,
            BombBeep,
            NukeArm,
        ] {
            if game.foley.bits & (1 << effect as usize) != 0 {
                self.play(effect, 0, rate);
            }
        }
    }
    pub(crate) fn thrust(&mut self, enabled: bool, rate: u32) {
        let effect = Effect::UmbrellaThrust;
        if !enabled {
            self.voices.retain(|v| v.effect != effect);
        } else if !self.voices.iter().any(|v| v.effect == effect) {
            self.play(effect, 0, rate);
        }
    }
    pub(crate) fn mix(&mut self, out: &mut [i16], rate: u32, effects: u8) {
        self.clock += out.len() as u64;
        let rate = u64::from(rate);
        let fall = self.clips(Effect::FallYelp)[0];
        for sample in out {
            let mut sum = 0;
            if let Some(voice) = &mut self.fatal_fall {
                sum += voice.sample(fall, rate);
                if voice.actor.is_none() && voice.phase >= voice.end_frame * rate {
                    self.fatal_fall = None;
                }
            }
            self.voices.retain_mut(|v| {
                if v.delay > 0 {
                    v.delay -= 1;
                    return true;
                }
                let end = v.clip.frames as u64 * rate;
                sum += v.clip.interpolate(v.phase, rate) * v.effect.gain() / 100;
                v.phase += 48000;
                if v.effect == Effect::UmbrellaThrust {
                    v.phase %= end;
                }
                v.phase < end
            });
            *sample =
                (i32::from(*sample) + sum * i32::from(effects) / 100).clamp(-32768, 32767) as i16;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn opening_levels_select_ten_new_clips_and_preserve_other_cues() {
        use Effect::*;
        let cues = [
            DigSoil,
            ExitCheer,
            FallYelp,
            HatchOpen,
            LedgeLand,
            ResultLoss,
            ResultWin,
            StopSign,
            UmbrellaOpen,
            UmbrellaThrust,
        ];
        let mut mixer = SampleMixer::default();
        for level in [1, 2, 3, 4]
            .map(|n| LevelId::new(Difficulty::Fun, n).unwrap())
            .into_iter()
            .chain([LevelId::new(Difficulty::Tricky, 1).unwrap()])
        {
            mixer.set_level(level);
            for effect in cues.into_iter().chain([UiSelect, FallSplat]) {
                mixer.clear();
                mixer.variants.fill(0);
                mixer.play(effect, 0, 48000);
                let index = effect as usize;
                let clip = if level.difficulty() == Difficulty::Fun
                    && level.number() < 4
                    && cues.contains(&effect)
                {
                    REVISED_BANK[index].expect("opening WAV")
                } else {
                    BANK[index][0]
                };
                assert_eq!(
                    mixer.voices[0].clip.bytes, clip.bytes,
                    "{level:?} {effect:?}"
                );
            }
        }
    }

    #[test]
    fn all_levels_use_web_recordings_and_cycle_variants() {
        let mut mixer = SampleMixer::with_revisions_in_all_levels();
        let effects = [
            Effect::DigSoil,
            Effect::ExitCheer,
            Effect::FallYelp,
            Effect::HatchOpen,
            Effect::LedgeLand,
            Effect::ResultLoss,
            Effect::ResultWin,
            Effect::StopSign,
            Effect::UmbrellaOpen,
            Effect::UmbrellaThrust,
            Effect::UiSelect,
            Effect::Trap06,
            Effect::BootStep,
            Effect::StartCall,
            Effect::SkillBeep,
            Effect::BombBeep,
            Effect::BombReact,
            Effect::BlastBody,
        ];
        for rank in [
            Difficulty::Fun,
            Difficulty::Tricky,
            Difficulty::Taxing,
            Difficulty::Mayhem,
        ] {
            for number in 1..=30 {
                let level = LevelId::new(rank, number).unwrap();
                mixer.set_level(level);
                mixer.clear();
                mixer.play(Effect::FallSplat, 0, 48000);
                assert!(mixer.voices.is_empty());
                for effect in effects {
                    let expected = WEB_BANK[effect as usize];
                    mixer.variants.fill(0);
                    for clip in expected.iter().chain(expected.first()) {
                        mixer.clear();
                        mixer.play(effect, 0, 48000);
                        assert_eq!(
                            mixer.voices[0].clip.bytes, clip.bytes,
                            "{level:?} {effect:?}"
                        );
                    }
                }
            }
        }
    }

    #[test]
    fn changing_sample_sets_drops_the_old_umbrella_loop() {
        let mut mixer = SampleMixer::default();
        mixer.set_level(LevelId::new(Difficulty::Fun, 2).unwrap());
        mixer.thrust(true, 48000);
        assert_eq!(mixer.voices.len(), 1);
        mixer.set_level(LevelId::new(Difficulty::Fun, 4).unwrap());
        assert!(mixer.voices.is_empty());
        mixer.thrust(true, 48000);
        assert_eq!(
            mixer.voices[0].clip.bytes,
            BANK[Effect::UmbrellaThrust as usize][0].bytes
        );
    }

    #[test]
    fn umbrella_loops_across_sample_rates_and_stops_on_landing() {
        let mut mixer = SampleMixer::default();
        mixer.set_level(LevelId::new(Difficulty::Fun, 2).unwrap());
        for rate in [8000, 44100, 48000, 96000] {
            mixer.thrust(true, rate);
            let mut frames = vec![0; rate as usize * 2];
            mixer.mix(&mut frames, rate, 100);
            assert!(frames[rate as usize * 3 / 2..].iter().any(|&v| v != 0));
            mixer.thrust(false, rate);
            frames.fill(0);
            mixer.mix(&mut frames, rate, 100);
            assert!(frames.iter().all(|&v| v == 0));
        }
    }
}
