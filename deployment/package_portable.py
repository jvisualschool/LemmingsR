"""Assemble a portable download from a verified prepare_web output. No network or publishing."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))

from tools.package_assets import GAME_FILES, game_pins
from tools.release_package import WEB_FILES
from tools.web_build import stage_music_files, stage_music_index

RANKS = ("fun", "tricky", "taxing", "mayhem")
TRACKS = {f"bgm/{rank}-{i:02d}.mp3" for rank in RANKS for i in range(1, 31)} | {"bgm/pause.mp3"}
LAUNCH = ROOT / "deployment/portable"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(ok, item):
    if not ok:
        raise ValueError(f"Invalid release input: {item}")


def inventory(site):
    files = set(WEB_FILES) | {"LICENSE", "THIRD_PARTY_NOTICES.txt", "audio-source.zip",
        "audio-source.json", "LGPL-2.1-or-later.txt", "HD-PRESENTATION", "HD-WEB.json",
        "GAME-DATA.json", "bgm/stages.json"}
    tracks = stage_music_files(ROOT)
    require(set(tracks) == TRACKS, "missing or extra stage recordings")
    require(stage_music_index(tracks) == (site / "bgm/stages.json").read_bytes(), "track names")
    require(set(read(site / "stage-music-titles.json")) ==
            {Path(k).stem for k in TRACKS} - {"pause"}, "stage translations")
    for name, (master, _) in tracks.items():
        require(sha(site / name) == sha(master), name)
    files.update(tracks)
    files.update(f"stage-maps/{r}.webp" for r in RANKS)
    metadata = read(site / "audio-source.json")
    for name, field in [("audio-source.zip", "archive_sha256"),
                        ("pkg/lemmings_web_bg.wasm", "wasm_sha256"),
                        ("LGPL-2.1-or-later.txt", "license_sha256")]:
        require(sha(site / name) == metadata[field], name)
    with zipfile.ZipFile(site / "audio-source.zip") as archive:
        for name in archive.namelist():
            path = Path(name)
            require(not path.is_absolute() and ".." not in path.parts
                    and path.suffix.lower() not in {".dat", ".exe", ".rom", ".pem", ".key"}
                    and not name.startswith("assets/local/"), name)
    for page in read(site / "HD-WEB.json")["pages"]:
        name = page["path"]
        require(name == "web-hd/" + page["sha256"] + ".hdpz" and sha(site / name) == page["sha256"], name)
        files.add(name)
    base = site / "sfx-review"
    files.update("sfx-review/" + name for name in
                 ("app.js", "effects.json", "game-scene.js", "index.html", "scene.js", "style.css"))
    for kind in ("motion/*.webp", "scenery/*.png", "audio/*.wav"):
        files.update(p.relative_to(site).as_posix() for p in base.glob(kind))
    sounds = {v["url"] for row in read(base / "effects.json")["effects"] for v in row["variants"]}
    require(sounds == {p.relative_to(base).as_posix() for p in (base / "audio").glob("*.wav")}, "effects")
    pins = {p["name"]: p["sha256"] for p in game_pins(ROOT)[1]}
    rows = read(site / "GAME-DATA.json")["files"]
    require(len(rows) == len(GAME_FILES) and {p["name"]: p["sha256"] for p in rows} == pins, "DOS VGA inventory")
    for name, digest in pins.items():
        data = site / "data" / name
        require(data.is_file() and sha(data) == digest, name)
        files.add("data/" + name)
    for name in files:
        path = site / name
        require(path.resolve() == path and path.is_file() and path.stat().st_size, name)
    return files


def launchers(temp):
    go = shutil.which("go")
    if not go:
        raise SystemExit("The packager needs Go 1.24 or later.")
    env = dict(os.environ, CGO_ENABLED="0", GOPROXY="off", GOTOOLCHAIN="local")
    subprocess.run([go, "test", "launcher.go", "launcher_test.go"], cwd=LAUNCH, env=env, check=True)
    goroot = subprocess.check_output([go, "env", "GOROOT"], env=env, text=True).strip()
    files = {"GO-LICENSE.txt": Path(goroot) / "LICENSE"}
    for binary, system, arch in [("Play.exe", "windows", "amd64"), ("Play-Mac", "darwin", "arm64")]:
        dest = temp / binary
        subprocess.run([go, "build", "-trimpath", "-ldflags=-s -w", "-o", str(dest), "launcher.go"],
                       cwd=LAUNCH, env=dict(env, GOOS=system, GOARCH=arch), check=True)
        files[binary] = dest
    return files


def add(archive, name, data):
    entry = zipfile.ZipInfo("LemmingsR/" + name)
    entry.create_system = 3
    entry.external_attr = (0o100755 if name in ("Play.exe", "Play-Mac") else 0o100644) << 16
    method = zipfile.ZIP_STORED if Path(name).suffix in (".zip", ".webp", ".hdpz", ".mp3", ".png") else zipfile.ZIP_DEFLATED
    archive.writestr(entry, data, compress_type=method)


def build(site, output):
    site = site.resolve()
    files = inventory(site)
    output.mkdir(parents=True, exist_ok=True)
    version = (ROOT / "deployment/VERSION").read_text(encoding="ascii").strip()
    require(len(version.split(".")) == 3 and all(part.isascii() and part.isdecimal()
                                              for part in version.split(".")), "release version")
    stem = f"LemmingsR-{version}-Portable"
    final = output / (stem + ".zip")
    checksum = output / (stem + ".zip.sha256")
    if final.exists() or checksum.exists():
        raise FileExistsError(final)
    with tempfile.TemporaryDirectory(dir=output) as scratch:
        temp = Path(scratch).resolve()
        members = {"game/" + name: site / name for name in files}
        members.update(launchers(temp))
        for name in ("README.md", "README.ko.md", "LICENSE", "THIRD_PARTY_NOTICES.txt",
                     "DOS-DATA-RIGHTS.txt", "CREDITS-AND-RIGHTS.md",
                     "guide/stages.md", "guide/stages.ko.md", "guide/play.png", "guide/splash.png",
                     "guide/music.png", *(f"guide/{rank}.png" for rank in RANKS),
                     *(f"guide/{image}.png" for image in (
                         "assign", "digger", "goal", "menu", "rescue", "skills", "sounds", "tunnel"))):
            members[name] = ROOT / name
        packaged = temp / final.name
        with zipfile.ZipFile(packaged, "x") as archive:
            for name, src in sorted(members.items()):
                add(archive, name, src.read_bytes())
            # The web host changes .hdp.gz to .hdpz. Keep its offline inventory accurate too.
            hd = read(site / "HD-ASSETS.json")
            names = sorted(n for n in files if n == "HD-WEB.json" or n.startswith("web-hd/"))
            hd["files"] = [{"path": n, "bytes": (site / n).stat().st_size, "sha256": sha(site / n)} for n in names]
            add(archive, "game/HD-ASSETS.json", json.dumps(hd, indent=2).encode())
            start = (LAUNCH / "START-HERE.txt").read_text(encoding="utf-8").replace("{version}", version)
            add(archive, "START-HERE.txt", start.replace("\n", "\r\n").encode("utf-8-sig"))
            add(archive, "game/data/FILES.txt", ("\r\n".join(GAME_FILES) + "\r\n").encode())
        with zipfile.ZipFile(packaged) as archive:
            require(archive.testzip() is None, final.name)
            require(sum(name.endswith(".mp3") for name in archive.namelist()) == 121, "music count")
            data_prefix = "LemmingsR/game/data/"
            archived_data = {name.removeprefix(data_prefix) for name in archive.namelist()
                             if name.startswith(data_prefix)}
            require(archived_data == set(GAME_FILES) | {"FILES.txt"}, "DOS VGA inventory in ZIP")
            require("LemmingsR/DOS-DATA-RIGHTS.txt" in archive.namelist(), "DOS data rights notice")
        require(packaged.stat().st_size < 2 ** 31, "release asset size")
        digest = sha(packaged)
        packaged.rename(final)
        checksum.write_text(f"{digest}  {final.name}\n", encoding="ascii")
        print(final.name, final.stat().st_size, digest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.site, args.output)
