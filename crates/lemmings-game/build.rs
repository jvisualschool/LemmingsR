use std::{collections::BTreeMap, env, fmt::Write, fs, path::PathBuf};

fn pcm_chunk(bytes: &[u8]) -> (usize, usize) {
    assert_eq!(&bytes[..4], b"RIFF");
    assert_eq!(&bytes[8..12], b"WAVE");
    let mut offset = 12;
    let mut format = false;
    while offset + 8 <= bytes.len() {
        let size = u32::from_le_bytes(bytes[offset + 4..offset + 8].try_into().unwrap()) as usize;
        let start = offset + 8;
        let chunk = &bytes[start..start + size];
        match &bytes[offset..offset + 4] {
            b"fmt " => {
                assert_eq!(
                    &chunk[..8],
                    &[1, 0, 1, 0, 128, 187, 0, 0],
                    "expected mono 48000 Hz PCM"
                );
                assert_eq!(&chunk[12..16], &[3, 0, 24, 0]);
                format = true;
            }
            b"data" => {
                assert!(format && size >= 6 && size.is_multiple_of(3));
                return (start, size / 3);
            }
            _ => {}
        }
        offset = start + size + (size & 1);
    }
    panic!("missing PCM data");
}

fn clip_source(path: &str) -> String {
    let (offset, frames) = pcm_chunk(&fs::read(path).unwrap());
    format!(
        "Clip {{ bytes: include_bytes!(concat!(env!(\"CARGO_MANIFEST_DIR\"), \"/{path}\")), offset: {offset}, frames: {frames} }}"
    )
}

fn sample_groups(directory: &str) -> BTreeMap<String, Vec<String>> {
    let mut groups = BTreeMap::<String, Vec<String>>::new();
    for entry in fs::read_dir(directory).unwrap() {
        let name = entry.unwrap().file_name().into_string().unwrap();
        if let Some(stem) = name
            .strip_prefix("sfx_")
            .and_then(|s| s.strip_suffix(".wav"))
        {
            let (key, _) = stem.rsplit_once('_').unwrap();
            groups.entry(key.to_owned()).or_default().push(name);
        }
    }
    groups
}

fn write_clips(bank: &mut String, directory: &str, mut files: Vec<String>) {
    bank.push_str("&[\n");
    files.sort();
    for file in files {
        writeln!(bank, "{},", clip_source(&format!("{directory}/{file}"))).unwrap();
    }
    bank.push_str("],\n");
}

fn main() {
    let revision_directory = "../../assets/sfx-logic/fun-01-03";
    let web_directory = "../../assets/sfx-elevenlabs";
    println!("cargo:rerun-if-changed=sfx");
    println!("cargo:rerun-if-changed={revision_directory}");
    println!("cargo:rerun-if-changed={web_directory}");

    let groups = sample_groups("sfx");
    let mut web_groups = sample_groups(web_directory);
    assert_eq!(web_groups.values().map(Vec::len).sum::<usize>(), 46);
    let fatal = web_groups
        .remove("fatal_fall")
        .expect("missing combined fall WAV");
    assert_eq!(fatal.len(), 1);
    assert!(web_groups.insert("fall_yelp".into(), fatal).is_none());

    assert_eq!(groups.values().map(Vec::len).sum::<usize>(), 51);
    assert_eq!(groups.len(), 40);
    let mut code = String::from(
        "#[derive(Clone, Copy, Debug, PartialEq, Eq)]\n#[repr(usize)] pub enum Effect {\n",
    );
    let mut bank = String::from("const BANK: &[&[Clip]] = &[\n");
    let mut revision_bank = String::from("const REVISED_BANK: &[Option<Clip>] = &[\n");
    let mut web_bank = String::from("const WEB_BANK: &[&[Clip]] = &[\n");
    let mut revision_count = 0;
    for (key, files) in groups {
        let ident: String = key
            .split('_')
            .map(|s| s[..1].to_uppercase() + &s[1..])
            .collect();
        writeln!(code, "{ident},").unwrap();
        write_clips(&mut bank, "sfx", files);
        if key == "fall_splat" {
            // The web mixer plays the whole fall through FallYelp, with impact at contact.
            web_bank.push_str("&[],\n");
        } else {
            let takes = web_groups
                .remove(&key)
                .unwrap_or_else(|| panic!("missing web WAV: {key}"));
            write_clips(&mut web_bank, web_directory, takes);
        }
        let revision_key = if key == "fall_yelp" {
            "fatal_fall"
        } else {
            &key
        };
        let revision_path = format!("{revision_directory}/sfx_{revision_key}_logic_01.wav");
        if std::path::Path::new(&revision_path).is_file() {
            writeln!(revision_bank, "Some({}),", clip_source(&revision_path)).unwrap();
            revision_count += 1;
        } else {
            revision_bank.push_str("None,\n");
        }
    }
    assert!(web_groups.is_empty(), "unused web effects: {web_groups:?}");
    assert_eq!(revision_count, 10);
    revision_bank.push_str("];\n");
    code.push_str("}\n");
    code.push_str(&bank);
    code.push_str("];\n");
    code.push_str(&revision_bank);
    web_bank.push_str("];\n");
    code.push_str(&web_bank);
    fs::write(
        PathBuf::from(env::var_os("OUT_DIR").unwrap()).join("sample_bank.rs"),
        code,
    )
    .unwrap();
}
