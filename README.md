# Lemmings R 0.9.1

English | [한국어](README.ko.md) &nbsp; / &nbsp; [Live demo](https://jvisualschool.github.io/ohmylemmings/) &nbsp; / &nbsp; [Play online](https://jvibeschool.org/LemmingsR/) &nbsp; / &nbsp; [Download for PC](#download-for-pc) &nbsp; / &nbsp; [120-stage guide](guide/stages.md)

Ten little walkers drop into a cave. The exit is one floor below them, and no one knows when to stop walking. Pick a digger and decide where to break through.

![Lemmings R start screen with the yellow Start button at the bottom](guide/splash.png)

Lemmings R builds on [Oh My Lemmings by Edward Kim and contributors](https://github.com/edwardkim/ohmylemmings). This edition adds backpack-wearing characters, a visual stage selector and a different recording for every stage. Jinho Jung handled character modeling, rigging, animation, UI, BGM and sound design. [Full credits and rights](CREDITS-AND-RIGHTS.md)

## Download for PC

The [online game](https://jvibeschool.org/LemmingsR/) is the quickest way to try it. For offline play, use this repository’s portable release. The ZIP includes the launcher, all 28 original DOS VGA files, 120 stage tracks and the pause theme. Once extracted, the game runs offline in your browser.

1. On this repository’s GitHub home page, open [Releases] and choose the latest release with an [Assets] section. Look for `LemmingsR-0.9.1-Portable.zip`. If the file is not listed yet, use the online game. GitHub’s [Source code] and [Code → Download ZIP] downloads are for developers.
2. Save the ZIP. In File Explorer, right-click it and select [Extract All]. Allow about 1.5 GB of free space for the download and the extracted files. Open the extracted `LemmingsR` folder.
3. On a 64-bit Intel or AMD Windows PC, double-click `Play.exe`. Keep its window open. If the browser does not open automatically, paste the full address beginning with `http://127.0.0.1` from that window into Chrome or Edge.
4. Wait for the yellow [게임 시작] button and click it to start. When you finish, close the game tab and press [Ctrl + C] in the launcher window.

The launcher reads the DOS files directly from `game/data`. For the inventory, open `game/data/FILES.txt`.

<details>
<summary>Mac, Linux or a blocked launcher</summary>

Apple silicon Macs can use `Play-Mac` in the extracted folder. Both launchers are unsigned. Only run a download you trust. If the system blocks the launcher, you can use an installed Python 3 instead. Open a terminal in the extracted folder that contains `game` and run the line for your system.

Windows

```powershell
py -3 -m http.server 8081 --bind 127.0.0.1 --directory game
```

macOS or Linux

```sh
python3 -m http.server 8081 --bind 127.0.0.1 --directory game
```

Open [the local game](http://127.0.0.1:8081/) while the command is running. If port 8081 is busy, change it to 8082 in both the command and address. Stop with [Ctrl + C].

</details>

## Your first rescue

![Fun 01 in play. The hatch is above the walkers, the exit is below to the right and Digger is selected in orange.](guide/play.png)

1. Start on [Fun 01 / JUST DIG!]. Find the door with two flames in the lower passage.
2. Click [Digger] on the bottom bar or press [D]. Wait until the first walker is on solid ground above the passage. Click the walker. A green check confirms the assignment.
3. Watch the tunnel open. Walkers following the same path can drop through it. You only need to save one of ten in five minutes. Try saving all ten on your next run.

The number on each skill is how many assignments remain. Click inside the game before using the keyboard. [Space] pauses or resumes, [R] restarts, and [Enter] advances after a win. Use [←] and [→] to scroll. [↑] and [↓] change the speed of the whole game in 10% steps from 50% to 200%.

| Key | Skill | What to try |
| --- | --- | --- |
| [C] | Climber | Send a scout up a vertical wall. |
| [F] | Floater | Give a walker an umbrella for a long fall. |
| [E] | Bomber | Open a hole with a timed explosion. You lose that walker. |
| [K] | Blocker | Turn the others back while you work on a crossing. |
| [U] | Builder | Begin a staircase just before the edge. |
| [B] | Basher | Cut horizontally into a wall. |
| [M] | Miner | Make a downward diagonal tunnel. |
| [D] | Digger | Dig straight down through the floor. |

## Pick a stage

Click the rank and number at the top right, then choose a rank and one of the 30 numbered pictures. Each picture shows a detail of the terrain. Close the picker with [Esc] to return to your current run. Choosing a different stage starts a new run.

![The Fun selector with four rank tabs and 30 numbered terrain previews](guide/fun.png)

| Rank | Where to start |
| --- | --- |
| [Fun 01–30](guide/stages.md#fun) | Try the first seven lessons, then combine skills in caves and forests. |
| [Tricky 01–30](guide/stages.md#tricky) | Compare Tricky 15 with Fun 01. The same cave now gives you bombs. |
| [Taxing 01–30](guide/stages.md#taxing) | Revisit the water crossing in Taxing 29 with just five staircases. |
| [Mayhem 01–30](guide/stages.md#mayhem) | Take the one-minute challenge in Mayhem 03 or join two groups in the finale. |

[The complete stage guide](guide/stages.md) lists every level’s starting conditions, one clue and its music title. For additional reading in Korean, see the [NamuWiki stage list](https://namu.wiki/w/%EB%A0%88%EB%B0%8D%EC%A6%88/%EC%8A%A4%ED%85%8C%EC%9D%B4%EC%A7%80%20%EC%9D%BC%EB%9E%8C).

## Listen to the music

Open the gear at the top right and choose [배경음악 듣기] (Music). Search by stage number or song title, select a rank, or click [일시정지] to hear “A Quiet Shelter”. The 120 stage tracks and the pause theme are included in the ZIP. Use [효과음 확인] to try the effects separately.

![Music player with the Fun 01 track Shovel Swing playing and a search box in the upper right](guide/music.png)

## If you get stuck

- A blank screen usually means the browser opened a file directly. Close that tab and use the launcher’s address. Keep the entire extracted folder together.
- If the game is silent, click the speaker beside the stage selector. Check the gear menu under [음량 설정] (Volume) and your browser tab’s mute setting.
- If the launcher lists missing or incompatible files, extract the full ZIP again and open the launcher from the new folder.

## Source and credits

This project uses the Rust game core and WebAssembly application from [edwardkim/ohmylemmings](https://github.com/edwardkim/ohmylemmings). Credit for that work goes to Edward Kim and contributors. The [MIT license](LICENSE) and [third-party notices](THIRD_PARTY_NOTICES.txt) are included. The original Lemmings was developed by DMA Design. The original manual gives the copyright credit to Psygnosis Ltd. (1991). The bundled DOS files and original game assets are outside the scope of the project’s MIT license. The rights notice covers the 28 files and the scope of the credit. [Original manual, p. 18](https://www.dosdays.co.uk/media/games/lemmings/Lemmings%20-%20Manual.pdf#page=18) | [DOS data rights notice](DOS-DATA-RIGHTS.txt)

The portable package includes the OPL license, source archive and rebuild information under `game/`. See `game/audio-license.html` through the local server. The launcher uses Go’s standard library. Its license is in `GO-LICENSE.txt`.
