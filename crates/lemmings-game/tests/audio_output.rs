use lemmings_core::SoundCue;
use lemmings_game::audio::{AudioOutput, decode_adlib, demo_image};
use lemmings_game::sound::{SoundBatch, SoundEvent};
use lemmings_resources::AdlibCommand;
use lemmings_session::SessionSound;
fn batch(generation: u64, sequence: u64, command: Option<AdlibCommand>) -> SoundBatch {
    SoundBatch {
        generation,
        reset: false,
        dropped: 0,
        sequence_exhausted: false,
        music_index: 5,
        music_playing: true,
        events: command
            .map(|command| {
                vec![SoundEvent {
                    sequence,
                    source: SessionSound {
                        control_step: 0,
                        iteration: 0,
                        sequence: 0,
                        input_sequence: None,
                        actor_id: None,
                        cue: SoundCue::MusicStart,
                    },
                    command: Some(command),
                    raw_trap: None,
                    mapping_error: None,
                }]
            })
            .unwrap_or_default(),
    }
}
#[test]
fn activation_and_generation_resync_current_music_without_replaying_old_effects() {
    let mut a = AudioOutput::new(demo_image(), 44100).unwrap();
    let mut b = AudioOutput::new(demo_image(), 44100).unwrap();
    assert!(
        a.synchronize(&batch(0, 0, Some(AdlibCommand::Effect(7))), true)
            .unwrap()
    );
    b.synchronize(&batch(0, 0, None), true).unwrap();
    let mut x = [0; 4096];
    let mut y = [0; 4096];
    a.render(&mut x).unwrap();
    b.render(&mut y).unwrap();
    assert_eq!(x, y);
    assert!(x.iter().any(|&v| v != 0));
    a.synchronize(&batch(1, 0, None), true).unwrap();
    assert_eq!(a.frames(), 0);
}
#[test]
fn mute_hide_and_lost_batches_silence_and_resume_with_bounded_fresh_pcm() {
    let mut a = AudioOutput::new(demo_image(), 48000).unwrap();
    a.synchronize(&batch(0, 0, None), true).unwrap();
    let mut x = [0; 1024];
    a.render(&mut x).unwrap();
    let frames = a.frames();
    assert!(
        a.synchronize(&batch(0, 1, Some(AdlibCommand::Effect(2))), false)
            .unwrap()
    );
    a.render(&mut x).unwrap();
    assert_eq!(x, [0; 1024]);
    assert_eq!(a.frames(), frames);
    assert!(a.synchronize(&batch(0, 2, None), true).unwrap());
    assert_eq!(a.frames(), 0);
    let mut lost = batch(0, 3, None);
    lost.dropped = 9;
    assert!(a.synchronize(&lost, true).unwrap());
    assert!(a.render(&mut [1; 8193]).is_err());
}
#[test]
fn invalid_assets_volume_stale_generation_and_duplicate_commands_preserve_playback() {
    assert!(AudioOutput::new(vec![], 44100).is_err());
    assert!(AudioOutput::new(demo_image(), 0).is_err());
    assert!(decode_adlib(&[]).is_err());
    let mut a = AudioOutput::new(demo_image(), 44100).unwrap();
    let mut b = AudioOutput::new(demo_image(), 44100).unwrap();
    for p in [&mut a, &mut b] {
        p.set_volume(100).unwrap();
        p.synchronize(&batch(1, 2, Some(AdlibCommand::Music(5))), true)
            .unwrap();
    }
    assert!(a.set_volume(101).is_err());
    assert!(a.synchronize(&batch(0, 3, None), true).is_err());
    assert!(
        a.synchronize(&batch(1, 2, Some(AdlibCommand::Effect(0))), true)
            .is_err()
    );
    assert!(
        a.synchronize(&batch(1, 3, Some(AdlibCommand::Effect(18))), true)
            .is_err()
    );
    let mut x = [0; 4096];
    let mut y = [0; 4096];
    a.render(&mut x).unwrap();
    b.render(&mut y).unwrap();
    assert_eq!(x, y);
}
#[test]
fn volume_scaling_and_output_partitioning_are_exact_and_zero_is_silent() {
    let mut a = AudioOutput::new(demo_image(), 44100).unwrap();
    let mut b = AudioOutput::new(demo_image(), 44100).unwrap();
    a.set_volume(100).unwrap();
    b.set_volume(33).unwrap();
    for p in [&mut a, &mut b] {
        p.synchronize(&batch(0, 0, None), true).unwrap();
    }
    let mut x = [0; 4096];
    let mut y = [0; 4096];
    a.render(&mut x).unwrap();
    for c in y.chunks_mut(137) {
        b.render(c).unwrap();
    }
    assert_eq!(y, x.map(|v| (i32::from(v) * 33 / 100) as i16));
    a.set_volume(0).unwrap();
    a.render(&mut x).unwrap();
    assert_eq!(x, [0; 4096]);
}

#[test]
fn music_can_be_silent_while_all_effects_and_the_driver_clock_continue() {
    for effect in 0..18 {
        let mut output = AudioOutput::new(demo_image(), 44100).unwrap();
        output.set_mix(0, 100).unwrap();
        output.set_volume(100).unwrap();
        output.synchronize(&batch(0, 0, None), true).unwrap();
        let mut samples = [0; 4096];
        output.render(&mut samples).unwrap();
        assert!(samples.iter().all(|&v| v == 0), "original music leaked");
        output
            .synchronize(&batch(0, 1, Some(AdlibCommand::Effect(effect))), true)
            .unwrap();
        output.render(&mut samples).unwrap();
        assert!(
            samples.iter().any(|&v| v != 0),
            "effect {effect} was silenced"
        );
        assert_eq!(output.frames(), 8192);
    }
}

#[test]
fn independent_gains_preserve_default_pcm_and_reject_invalid_changes_atomically() {
    let mut unchanged = AudioOutput::new(demo_image(), 48000).unwrap();
    let mut explicit = AudioOutput::new(demo_image(), 48000).unwrap();
    explicit.set_mix(100, 100).unwrap();
    for output in [&mut unchanged, &mut explicit] {
        output.synchronize(&batch(0, 0, None), true).unwrap();
    }
    let mut a = [0; 4096];
    let mut b = [0; 4096];
    assert!(explicit.set_mix(101, 0).is_err());
    assert!(explicit.set_mix(0, 101).is_err());
    unchanged.render(&mut a).unwrap();
    explicit.render(&mut b).unwrap();
    assert_eq!(a, b);
    explicit.set_mix(0, 0).unwrap();
    explicit.render(&mut b).unwrap();
    // The bounded native/resampler pipeline drains before absolute silence.
    explicit.render(&mut b).unwrap();
    assert!(b.iter().all(|&v| v == 0));
    assert_eq!(explicit.frames(), 12288);
}

#[test]
fn digging_whoosh_is_audible_chunk_independent_and_respects_effects_volume() {
    let mut a = AudioOutput::new(demo_image(), 48000).unwrap();
    let mut initial = batch(7, 0, None);
    initial.music_playing = false;
    a.synchronize(&initial, true).unwrap();
    let mut stroke = batch(7, 1, Some(AdlibCommand::Stop));
    stroke.music_playing = false;
    stroke.events[0].command = None;
    stroke.events[0].source.cue = SoundCue::DigStroke;
    a.synchronize(&stroke, true).unwrap();
    let mut pcm = [0; 8192];
    a.render(&mut pcm).unwrap();
    assert!(pcm.iter().any(|&v| v != 0));
    assert!(pcm[6000..].iter().all(|&v| v == 0));
    let mut b = AudioOutput::new(demo_image(), 48000).unwrap();
    b.synchronize(&initial, true).unwrap();
    b.synchronize(&stroke, true).unwrap();
    let mut split = [0; 8192];
    for chunk in split.chunks_mut(127) {
        b.render(chunk).unwrap();
    }
    assert_eq!(pcm, split);
    let mut muted = AudioOutput::new(demo_image(), 48000).unwrap();
    muted.set_mix(100, 0).unwrap();
    muted.synchronize(&initial, true).unwrap();
    muted.synchronize(&stroke, true).unwrap();
    muted.render(&mut pcm).unwrap();
    assert!(pcm.iter().all(|&v| v == 0));
}

#[test]
fn prepare_game_routes_opening_hatch_pcm_by_difficulty_and_level() {
    use lemmings_core::{Difficulty, LevelId};
    use lemmings_game::{Assets, LevelRun, pacing::Pacing};

    let revised = include_bytes!("../../../assets/sfx-logic/fun-01-03/sfx_hatch_open_logic_01.wav");
    let legacy = include_bytes!("../sfx/sfx_hatch_open_01.wav");
    let mut output = AudioOutput::new(demo_image(), 48000).unwrap();
    output.enable_game_samples();
    output.set_volume(100).unwrap();
    output.set_mix(0, 100).unwrap();

    for (generation, (difficulty, number)) in [
        (Difficulty::Fun, 1),
        (Difficulty::Fun, 2),
        (Difficulty::Fun, 3),
        (Difficulty::Fun, 4),
        (Difficulty::Tricky, 2),
        (Difficulty::Fun, 1),
    ]
    .into_iter()
    .enumerate()
    {
        let level = LevelId::new(difficulty, number).unwrap();
        let mut game =
            LevelRun::new_for_level(Assets::synthetic_builder(), level, None, Pacing::Reference)
                .unwrap();
        let generation = generation as u64;
        assert!(
            output
                .prepare_game(&mut game, &batch(generation, 0, None), true)
                .unwrap()
        );
        let mut hatch = batch(generation, 1, Some(AdlibCommand::Effect(1)));
        hatch.events[0].source.cue = SoundCue::EntranceOpening;
        output.prepare_game(&mut game, &hatch, true).unwrap();

        let wav: &[u8] = if difficulty == Difficulty::Fun && number <= 3 {
            revised
        } else {
            legacy
        };
        let data = wav.windows(4).position(|tag| tag == b"data").unwrap() + 8;
        let expected: Vec<_> = wav[data..]
            .chunks_exact(3)
            .take(2048)
            .map(|s| (i32::from(i16::from_le_bytes([s[1], s[2]])) * 40 / 100) as i16)
            .collect();
        let mut pcm = [0; 2048];
        output.render(&mut pcm).unwrap();
        assert_eq!(pcm.as_slice(), expected, "{level:?}");
    }
}

#[test]
fn fun_opening_plays_revised_dig_and_exit_cheer_from_game_events() {
    use lemmings_game::{Assets, LevelRun, pacing::Pacing};

    let dig = include_bytes!("../../../assets/sfx-logic/fun-01-03/sfx_dig_soil_logic_01.wav");
    let cheer = include_bytes!("../../../assets/sfx-logic/fun-01-03/sfx_exit_cheer_logic_01.wav");
    let mut output = AudioOutput::new(demo_image(), 48000).unwrap();
    output.enable_game_samples();
    output.set_volume(100).unwrap();
    output.set_mix(0, 100).unwrap();
    let mut game = LevelRun::new(Assets::synthetic_builder(), 1, None, Pacing::Reference).unwrap();

    for (generation, (cue, wav, gain)) in [
        (SoundCue::DigStroke, dig.as_slice(), 40),
        (SoundCue::Yippee, cheer.as_slice(), 67),
    ]
    .into_iter()
    .enumerate()
    {
        let generation = generation as u64;
        output
            .prepare_game(&mut game, &batch(generation, 0, None), true)
            .unwrap();
        let mut event = batch(generation, 1, Some(AdlibCommand::Effect(1)));
        event.events[0].source.cue = cue;
        event.events[0].command = None;
        output.prepare_game(&mut game, &event, true).unwrap();

        let data = wav.windows(4).position(|tag| tag == b"data").unwrap() + 8;
        let expected: Vec<_> = wav[data..]
            .chunks_exact(3)
            .take(2048)
            .map(|s| (i32::from(i16::from_le_bytes([s[1], s[2]])) * gain / 100) as i16)
            .collect();
        let mut pcm = [0; 2048];
        output.render(&mut pcm).unwrap();
        assert_eq!(pcm.as_slice(), expected, "{cue:?}");
    }
}

#[test]
fn fatal_fall_in_fun_03_plays_the_voice_in_air_and_the_impact_on_contact() {
    let recording =
        include_bytes!("../../../assets/sfx-logic/fun-01-03/sfx_fatal_fall_logic_01.wav");
    assert_synchronized_fall(recording, AudioOutput::enable_game_samples);
}

#[test]
fn web_fatal_fall_uses_the_elevenlabs_recording_on_contact() {
    let recording = include_bytes!("../../../assets/sfx-elevenlabs/sfx_fatal_fall_01.wav");
    assert_synchronized_fall(
        recording,
        AudioOutput::enable_game_samples_with_all_level_revisions,
    );
}

fn assert_synchronized_fall(recording: &[u8], enable_samples: fn(&mut AudioOutput)) {
    use lemmings_core::{Actor, EntrancePoint, MotionRules, SpawnRequest, TerrainMask};
    use lemmings_game::{Assets, LevelRun, pacing::Pacing};

    let mut output = AudioOutput::new(demo_image(), 48000).unwrap();
    enable_samples(&mut output);
    output.set_volume(100).unwrap();
    output.set_mix(0, 100).unwrap();
    let mut game = LevelRun::new(Assets::synthetic_builder(), 3, None, Pacing::Reference).unwrap();
    output
        .prepare_game(&mut game, &batch(0, 0, None), true)
        .unwrap();

    let fall = |sequence| {
        let mut event = batch(0, sequence, Some(AdlibCommand::Effect(1)));
        event.events[0].source.cue = SoundCue::Splat;
        event.events[0].command = None;
        event
    };
    game.view.camera = 0;
    game.session.actors.push(
        Actor::from_spawn(
            SpawnRequest {
                actor_id: 0,
                entrance_index: 0,
                iteration: 0,
            },
            &[EntrancePoint { x: 40, y: 0 }],
            MotionRules::default(),
        )
        .unwrap(),
    );
    let terrain_pixels = game.assets.terrain.clone();
    let terrain = TerrainMask::new(game.assets.width, game.assets.height, &terrain_pixels).unwrap();
    let mut heard_voice = false;
    let mut landed = false;
    for _ in 0..40 {
        let motion = game.session.actors[0].advance(terrain).unwrap();
        if motion.splat_started {
            assert_eq!(game.session.actors[0].state().y, 100);
            landed = true;
            break;
        }
        output
            .prepare_game(&mut game, &batch(0, 0, None), true)
            .unwrap();
        let mut before_contact = [0; 2824];
        output.render(&mut before_contact).unwrap();
        heard_voice |= before_contact.iter().any(|&sample| sample != 0);
    }
    assert!(landed && heard_voice);
    output.prepare_game(&mut game, &fall(1), true).unwrap();

    let data = recording.windows(4).position(|tag| tag == b"data").unwrap() + 8;
    let expected: Vec<_> = recording[data..]
        .chunks_exact(3)
        .map(|s| (i32::from(i16::from_le_bytes([s[1], s[2]])) * 67 / 100) as i16)
        .collect();
    assert_eq!(expected.len(), 152_640);
    let impact = &expected[79_200..];
    let mut actual = vec![0; impact.len()];
    for (index, chunk) in actual.chunks_mut(4096).enumerate() {
        if index == 1 {
            output.prepare_game(&mut game, &fall(2), true).unwrap();
        }
        output.render(chunk).unwrap();
    }
    assert!(
        actual == impact,
        "the first contact must begin at the recorded impact"
    );
    let mut after = [0; 512];
    output.render(&mut after).unwrap();
    assert_eq!(after, [0; 512]);
}

#[test]
fn web_drowning_plays_the_yelp_then_bubbles_after_170_ms() {
    use lemmings_game::{Assets, LevelRun, pacing::Pacing};

    let splash = include_bytes!("../../../assets/sfx-elevenlabs/sfx_water_splash_01.wav");
    let bubbles = include_bytes!("../../../assets/sfx-elevenlabs/sfx_underwater_bubble_01.wav");
    let mut game = LevelRun::new(Assets::synthetic_builder(), 3, None, Pacing::Reference).unwrap();
    let mut output = AudioOutput::new(demo_image(), 48000).unwrap();
    output.enable_game_samples_with_all_level_revisions();
    output.set_volume(100).unwrap();
    output.set_mix(0, 100).unwrap();
    output
        .prepare_game(&mut game, &batch(0, 0, None), true)
        .unwrap();
    let mut event = batch(0, 1, Some(AdlibCommand::Effect(1)));
    event.events[0].source.cue = SoundCue::Drowning;
    event.events[0].command = None;
    output.prepare_game(&mut game, &event, true).unwrap();

    let mut expected = vec![0; 36000];
    for (wav, offset, gain) in [(splash.as_slice(), 0, 57), (bubbles.as_slice(), 8160, 40)] {
        let data = wav.windows(4).position(|tag| tag == b"data").unwrap() + 8;
        for (i, s) in wav[data..].chunks_exact(3).enumerate() {
            expected[offset + i] +=
                (i32::from(i16::from_le_bytes([s[1], s[2]])) * gain / 100) as i16;
        }
    }
    let mut actual = vec![0; expected.len()];
    for buffer in actual.chunks_mut(4096) {
        output.render(buffer).unwrap();
    }
    assert!(
        actual == expected,
        "drowning should play the new two-part recording"
    );
    assert!(actual[..8160].iter().any(|&s| s != 0));
    assert!(actual[25920..].iter().any(|&s| s != 0));
}
