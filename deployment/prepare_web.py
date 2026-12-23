"""Export a standalone, progressively loaded Lemmings R web build for the gallery host."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tarfile
import zipfile

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.build_sfx_review import build as build_sfx_review
from tools.web_build import write_stage_music
from tools.capture_stage_maps import capture as capture_stage_maps


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, info):
    path.write_text(json.dumps(info, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def replace_once(path, old, new):
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise ValueError(f"Expected one {old!r} in {path}")
    path.write_text(text.replace(old, new), encoding="utf-8")


def package_hd(source, dest):
    # The gallery host reserves .gz for private backups. Serve content-addressed
    # game pages as .hdpz, retaining the loader's gzip and integrity checks.
    info = read_json(source / "HD-WEB.json")
    (dest / "web-hd").mkdir(exist_ok=True)
    for page in info["pages"]:
        sha = page["sha256"]
        if page["path"] != f"web-hd/{sha}.hdp.gz":
            raise ValueError("Unexpected HD file path")
        payload = (source / page["path"]).read_bytes()
        if digest(payload) != sha:
            raise ValueError("HD file digest mismatch")
        page["path"] = f"web-hd/{sha}.hdpz"
        (dest / page["path"]).write_bytes(payload)
    del info["transport_sha256"]
    info["transport_sha256"] = digest(json.dumps(info, sort_keys=True, separators=(",", ":")).encode())
    write_json(dest / "HD-WEB.json", info)
    replace_once(dest / "progressive-hd.js", "web-hd/${row.sha256}.hdp.gz", "web-hd/${row.sha256}.hdpz")


def package_audio_source(source, dest):
    info = read_json(source / "audio-source.json")
    archive = source / "audio-source.tar.gz"
    if digest(archive.read_bytes()) != info["archive_sha256"]:
        raise ValueError("Source digest mismatch")
    output = dest / "audio-source.zip"
    with tarfile.open(archive, "r:gz") as original, zipfile.ZipFile(output, "w") as result:
        for entry in original:
            if not entry.isfile() or Path(entry.name).is_absolute() or ".." in Path(entry.name).parts:
                raise ValueError(f"Unexpected source member {entry.name}")
            member = zipfile.ZipInfo(entry.name)
            member.external_attr = (0o100000 | entry.mode) << 16
            result.writestr(member, original.extractfile(entry).read(), compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(output) as result:
        manifest = json.loads(result.read("SOURCE-MANIFEST.json"))
        if len(manifest) != info["source_files"] or len(result.namelist()) != len(manifest) + 1:
            raise ValueError("Source inventory mismatch")
        for entry in manifest:
            if digest(result.read(entry["path"])) != entry["sha256"]:
                raise ValueError(f"Incorrect source member {entry['path']}")
    info.update(archive=output.name, archive_bytes=output.stat().st_size, archive_sha256=digest(output.read_bytes()))
    write_json(dest / "audio-source.json", info)
    replace_once(dest / "audio-license.html", "./audio-source.tar.gz", "./audio-source.zip")


def public_music(dest):
    # This site publishes the complete stage assignment, including the pause cue.
    tracks = write_stage_music(dest, local=True)
    expected = {f"bgm/{rank}-{number:02d}.mp3"
                for rank in ("fun", "tricky", "taxing", "mayhem")
                for number in range(1, 31)} | {"bgm/pause.mp3"}
    if set(tracks) != expected:
        raise ValueError(f"Unexpected soundtrack inventory: {sorted(set(tracks) ^ expected)}")
    for name, (master, _) in tracks.items():
        if not master.stat().st_size or digest(master.read_bytes()) != digest((dest / name).read_bytes()):
            raise ValueError(f"Stage music digest mismatch: {name}")


def prepare(source, dest):
    if dest.is_relative_to(source):
        raise ValueError("Output must be outside the packaged game")
    shutil.copytree(source, dest, ignore=shutil.ignore_patterns("bgm", "sfx-review", "stage-maps", "web-hd", "audio-source.tar.gz", ".DS_Store"))
    public_music(dest)
    build_sfx_review(dest / "sfx-review")
    package_hd(source, dest)
    package_audio_source(source, dest)
    capture_stage_maps(dest)
    index = dest / "index.html"
    replace_once(index, "<head>", '<head>\n    <meta name="game-stage-maps" content="./stage-maps/">')
    if 'name="robots"' not in index.read_text(encoding="utf-8"):
        replace_once(index, "<head>", '<head>\n    <meta name="robots" content="noindex, nofollow">')


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: prepare_web.py WEB_BUILD NEW_OUTPUT_DIRECTORY")
    prepare(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
