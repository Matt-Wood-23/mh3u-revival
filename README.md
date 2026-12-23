<p align="center"><img src="docs/images/banner.png" alt="MH3U Revival: online play for Monster Hunter 3 Ultimate" width="646"></p>

<p align="center">
  <a href="https://github.com/Matt-Wood-23/mh3u-revival/releases/latest"><img src="https://img.shields.io/github/v/release/Matt-Wood-23/mh3u-revival?style=flat-square&label=release&labelColor=1d1e22&color=2b7fb8" alt="Latest release"></a>
  <a href="https://github.com/Matt-Wood-23/mh3u-revival/releases"><img src="https://img.shields.io/github/downloads/Matt-Wood-23/mh3u-revival/total?style=flat-square&label=downloads&labelColor=1d1e22&color=2b7fb8" alt="Downloads of all releases"></a>
  <a href="#the-official-server"><img src="https://img.shields.io/badge/dynamic/json?url=http%3A%2F%2F163.192.124.47%3A8080%2Fstatus&query=%24.players&label=hunters%20online&style=flat-square&labelColor=1d1e22&color=2ea44f&cacheSeconds=300" alt="Hunters on the official server right now"></a>
  <a href="#play"><img src="https://img.shields.io/badge/play%20on-Cemu%20%C2%B7%20Wii%20U%20%C2%B7%20Cha--Cha-2b7fb8?style=flat-square&labelColor=1d1e22" alt="Play on Cemu, Wii U or Cha-Cha"></a></p>

# MH3U Revival

Online play for **Monster Hunter 3 Ultimate** (Wii U) is back: Gathering Halls, rooms, chat and four-player
hunts, years after Nintendo switched the original servers off. Play on Cemu, on a real Wii U, or on Cha-Cha (a native
PC port), all in the same rooms. The US, European and Japanese versions play together.

![Four hunters waving together on a cliff above the sea, in an online quest](docs/images/hunting.jpg)

> 💬 **Discord: [discord.gg/HTEWJDYgzJ](https://discord.gg/HTEWJDYgzJ)**. Find people to hunt with, get help with
> setup, and hear about updates.

> **Video guides:** [How to play online](https://youtu.be/BTA-JB6Ya1E), the full setup with crossplay, 60 FPS and
> Loc Lac City. [Part 2: custom quests](https://youtu.be/6i1Qc2kNSzE), making quests in Quest Studio and hosting them
> online.

## Play

### PC, with Cemu (Windows)

1. Download **`MH3U_Online_Bundle.zip`** from the newest release on the
   [Releases page](https://github.com/Matt-Wood-23/mh3u-revival/releases) and unzip it anywhere.
2. Add your own copy of the game (the base game and its update). Nothing from the game is included.
   [How](docs/PLAYING.md#2-add-your-game)
3. Open **`MH3U_Online.exe`**, go to **Join**, pick **Official server**, and press **Save + Play**.
4. In the game, choose **Network Mode** and pick a hall.

Windows may warn that `MH3U_Online.exe` or `Cemu_release.exe` is unrecognized: they're unsigned builds made for this
project. Choose *More info → Run anyway*. The source of both is linked under [For developers](#for-developers).

The launcher offers each new version when it comes out. Full guide, including your old save, the Japanese version and
extras: **[docs/PLAYING.md](docs/PLAYING.md)**.

### Real Wii U

One plugin for [Aroma](https://wiiu.hacks.guide/)
([mh3u_revival.wps](https://github.com/Matt-Wood-23/mh3u-revival/releases/latest/download/mh3u_revival.wps)), and the
server's address typed in on the GamePad: **[docs/WIIU_CONSOLE.md](docs/WIIU_CONSOLE.md)**. Tested on the official
server, in rooms with Cemu players.

### PC, without an emulator: Cha-Cha

[Cha-Cha](https://github.com/BoyClinton/Cha-Cha) is a native PC port of MH3U.
**[Cha-Cha MH3U Revival](https://github.com/Matt-Wood-23/Cha-Cha-MH3U-Revival/releases)** is Cha-Cha with online
play added, set up for the official server. Windows, US or European version with update v32. The launcher can install
it and keep it up to date: pick **Cha-Cha** under *Play with* on the Join tab. The Japanese version (3G HD Ver., update
v96) has its own build, **Cha-Cha JP**: pick **Cha-Cha (native PC version, Japanese game)**. It plays online with the US
and European games.

### Linux, Steam Deck, Android

Community builds by jM5557: [Linux and Steam Deck](docs/PLAYING.md#linux--steam-deck-experimental),
[Android](docs/PLAYING.md#android-experimental). Both are experimental.

## The official server

The launcher lists it as **Official server**, and the Cha-Cha build and the Wii U plugin can use it too.

- **Three halls:** Americas, Europe and Asia/Oceania. Each hall lists the rooms made in it, so meet your friends in
  the same hall. Anyone can use any hall.
- **No setup on your side:** no port forwarding, no VPN. Game traffic goes through the server, so players never see
  each other's IP addresses.

## Host your own server

To play with your group on a server of your own, the launcher's **Host** tab runs one on your PC. Friends join with
your address instead of the official server: **[docs/HOSTING.md](docs/HOSTING.md)**.

## Extras

All optional. The Cemu graphic packs are all in the bundle; switch them under *Options → Graphic packs*.

- **Event quests:** tick *Add the official event quests* on the Join tab. You get this project's event quests, plus
  the 38 event and Challenge quests Capcom used to offer as downloads, copied from your own game. US and EU.
  [Make your own](events/README.md).
- **Cross-version event quests:** a Cemu graphic pack, on in the bundle, that lets players on different versions
  take on each other's event quests in one room.
- **FPS Normalization:** the 60 FPS fix. It runs the game at 30, 45 or 60 fps and corrects what moves too fast
  above 30. On at 60 in the bundle. [Details](docs/PLAYING.md#fps-normalization-60-fps)
- **Transmog:** a graphic pack, off until you tick it, that shows one of your Equipment Sets as your look while you
  keep the stats of your real gear; seen online by players with it or Cha-Cha. [Details](docs/PLAYING.md#transmog-optional)
- **Ultrawide:** a graphic pack, off until you tick it, that renders the game wider than 16:9 instead of stretching it.
  [Details](docs/PLAYING.md#ultrawide-optional)
- **[MH3G Exclusive Gear](https://github.com/Matt-Wood-23/mh3g-exclusive-gear):** the crossover armor only the
  Japanese game had, for the US and European game, on Cemu and Cha-Cha. On in the bundle; the launcher also adds the
  quests that give its tickets. Its seven weapons, and the Japanese looks of 19 more, are a separate download. [Details](docs/PLAYING.md#mh3g-exclusive-gear)
- **Cemu Enhanced:** the bundle's Cemu plus save states, pause, cheats and a controller-friendly game menu.
  [Details](docs/PLAYING.md#cemu-enhanced-optional-experimental)

## Something not working?

- **[docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)** has fixes for the common problems.
- Ask in Discord or open a [bug report](https://github.com/Matt-Wood-23/mh3u-revival/issues), with your logs (the
  launcher's **Copy my logs** button, or the bundle's `portable\log.txt` on a launcher without it), what you were
  doing, and which version of the game you have.

## More MH3U projects

- **[MH3U Quest Studio](https://github.com/Matt-Wood-23/mh3u-quest-studio):** edit quests (monsters, difficulty,
  rewards, text) and create new event quests. [Video guide](https://youtu.be/6i1Qc2kNSzE)
- **[Loc Lac City](https://github.com/Matt-Wood-23/mh3u-loc-lac):** the city from Monster Hunter Tri, in place of Port
  Tanzia.
- **[Cha-Cha MH3U Revival](https://github.com/Matt-Wood-23/Cha-Cha-MH3U-Revival):** the native PC port with online
  play.
- **[mh3u-arc-tool](https://github.com/Matt-Wood-23/mh3u-arc-tool):** unpack and repack the game's ARC archives.
- **[cemu-re-mcp](https://github.com/Matt-Wood-23/cemu-re-mcp):** live reverse engineering of Wii U games in Cemu,
  for AI assistants.

If this project helped you, a ⭐ helps other hunters find it.

## For developers

How it all works, every server setting and a map of the code are in **[llms.txt](llms.txt)**. It's written for AI
assistants, and it reads fine for people too.

- Server: this repo, Python. [Run it from source](docs/HOSTING.md#run-it-from-source).
- Patched Cemu: the [mh3u-revival branch of the Cemu fork](https://github.com/Matt-Wood-23/Cemu/tree/mh3u-revival).
- Wii U plugin: [`wiiu_plugin/`](wiiu_plugin/README.md).
- The networking library the server is built on, with the one patch MH3U needs:
  [NintendoClients @ mh3u-revival](https://github.com/Matt-Wood-23/NintendoClients/tree/mh3u-revival).

## License

The server is under the **GNU AGPL-3.0** ([LICENSE](LICENSE)): anyone who runs a modified version as a server must
publish its source. The patched Cemu stays under Cemu's **MPL-2.0**, and Cha-Cha under its **GPL-3.0**.

## Legal

An unofficial, non-commercial fan project, not affiliated with or endorsed by Nintendo or Capcom. Monster Hunter is a
trademark of Capcom.

- It ships no Nintendo or Capcom code, keys, certificates or game data. Every player brings their own copy of the
  game.
- The server is an independent reimplementation, made by studying how the game behaves online. The values it uses to
  talk to the game are built into the retail game, not secrets.

If you represent a rights holder and have a concern, please open an issue.

## Credits

- [NintendoClients](https://github.com/kinnay/NintendoClients) by Kinnay: the networking library the server is built
  on.
- The [Cemu](https://cemu.info) project: the emulator the patched client is a fork of.
- **jM5557:** the Linux and Steam Deck builds and launcher, the
  [Android build](https://github.com/jM5557/Cemu-Android-MH3U-Revival), custom texture loading fixes, and the MH3U
  quality-of-life cheats.
- **[Dogchydios](https://github.com/dogchydios):** the relay that carries game traffic through the server
  (`relay.py`, from their [fork](https://github.com/dogchydios/mh3u-revival-relay), commits kept intact). It's what
  lets players behind any kind of NAT hunt together.
- **[BoyClinton](https://github.com/BoyClinton):** [Cha-Cha](https://github.com/BoyClinton/Cha-Cha), the native PC
  port the Cha-Cha build is based on.
- [cemu-re-mcp](https://github.com/Matt-Wood-23/cemu-re-mcp) and
  [ghidra-mcp](https://github.com/bethington/ghidra-mcp) (an extended fork of
  [LaurieWired's GhidraMCP](https://github.com/LaurieWired/GhidraMCP)): the reverse-engineering tools used to work out
  the game's online protocol.
- [Claude Code](https://claude.com/claude-code) (Anthropic, Claude Opus 4.8 and Fable 5): AI pair programmer for the
  reverse engineering, the server and the docs.
- The MH3U and Wii U reverse-engineering community.
