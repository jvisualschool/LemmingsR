# Packaging Lemmings R

Run this command from the repository root with Python 3.11 or newer and Go 1.24 or newer. Use a staged game directory from `deployment/prepare_web.py` with the original DOS data, HD catalog, four stage atlases, WebAssembly app, audio source, 121 recordings and effects review page. You can also use an extracted portable release’s `LemmingsR/game` folder. Use the same source revision for the guide and soundtrack manifest.

```sh
python3 deployment/package_portable.py path/to/game assets/local/portable-next
```

The packager tests the launcher and builds Windows x64 and macOS arm64 binaries. It verifies the 28 DOS files against the pinned hashes, checks the audio and HD assets, and writes a ZIP and SHA-256 sidecar. Use a new output directory for each build.

## GitHub release files

- Attach `LemmingsR-0.9.1-Portable.zip` and `LemmingsR-0.9.1-Portable.zip.sha256` to the release. Use [the bilingual release draft](RELEASE.md) for the description.
- See the [original DOS data rights notice](../DOS-DATA-RIGHTS.txt) in the repository or at the top of the extracted ZIP. The original DOS files are included as binary release assets. Keep the repository source archive focused on the project’s source and soundtrack.
- On Windows, compare `Get-FileHash .\LemmingsR-0.9.1-Portable.zip -Algorithm SHA256` with the sidecar. On macOS, run `shasum -a 256 -c LemmingsR-0.9.1-Portable.zip.sha256` in the download directory.
- Extract the whole ZIP into a fresh directory. Open the launcher from that folder and check Fun 01, the four rank tabs, the music player and the sound effects page.
- The launcher chooses a local port and prints the address. Run with `-no-browser` for automated testing.
