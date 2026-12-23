# Playing online

> **On a real Wii U?** See [WIIU_CONSOLE.md](WIIU_CONSOLE.md). **Something not working?** See
> [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## Cemu on Windows (the bundle)

The **MH3U Online Bundle** is a ready-to-run Cemu set up for online play, with a launcher. You bring only your own
copy of the game.

### 1. Unzip the bundle

Download `MH3U_Online_Bundle.zip` from the newest release on the
[Releases page](https://github.com/Matt-Wood-23/mh3u-revival/releases) and unzip it anywhere you can write to, such as
`C:\MH3U_Online`. Keep everything in it together.

Windows may warn about `MH3U_Online.exe` and `Cemu_release.exe`: they're unsigned builds made for this project. Choose
*More info → Run anyway*, or allow them in your antivirus. If your antivirus deletes `MH3U_Online.exe` outright, use
`If antivirus blocks the launcher - JOIN.bat` in the same folder: it does the Join setup without the launcher.

### 2. Add your game

You need the base game and its update, from your own Wii U or disc. Either:

- **Point Cemu at them (easiest):** open `Cemu_release.exe`, choose *File → Add games directory*, and pick the folder
  that **contains** the game folders, not a game folder itself. Cemu lists the games it finds inside the folder you
  pick.
- **Or copy them into the bundle:** the base game's `code`, `content` and `meta` folders go in
  `portable\mlc01\usr\title\00050000\10118300\`, the update's in `portable\mlc01\usr\title\0005000e\10118300\`.

| Version | Title ID | Update |
|---|---|---|
| US | `0005000010118300` | v32 |
| EU | `0005000010117200` | v32 |
| Japan (*MH3G HD Ver.*) | `0005000010104D00` | v96 |

The paths above use the US title ID: use yours. The Japanese version needs a few extra system files:
[see here](TROUBLESHOOTING.md#jp-version-mh3g-hd-ver--extra-setup).

### 3. Bring your save (optional)

The bundle is a fresh Cemu, so it starts without your save. Start the game once so Cemu creates the save folder,
close it, then copy your save's files into `portable\mlc01\usr\save\00050000\10118300\user\80000001\` (use your
version's title ID). The save must come from the same version (US, EU or Japan) as the game, or the game crashes when
you go online.

### 4. Join

Open **`MH3U_Online.exe`** and go to **Join**:

- Pick **Official server**, or **A friend's server** and type the address your friend gives you.
- **Test connection** checks that the server answers.
- Tick **Add the official event quests** if you want them (see [Event quests](#event-quests)).
- Press **Save + Play**. Cemu starts.

The first time, the launcher gives you your own player ID, saved in the bundle's `portable` folder: keep that folder
to stay the same player. After that you can also start `Cemu_release.exe` directly.

### 5. Play

In the game, choose **Network Mode**, then a hall. Create a room or join one. On the official server, each hall lists
the rooms made in it, so meet your friends in the same hall.

**Updates:** when a new version is out, the launcher offers it. It keeps your game files, saves, player ID and server
choice.

## Event quests

With **Add the official event quests** ticked, **Save + Play** puts these in your game:

- this project's own event quests, from [`events/`](../events/README.md);
- the 28 event quests and 10 Arena Challenge quests Capcom used to offer as downloads. They're copied from your own
  game's files, so nothing from the game is downloaded.

No save yet? Press **Save + Play** and keep the launcher open until the game's title screen: it adds the quests as
soon as the game has made its save. If you closed it too early, they're added the next time you press **Save + Play**.

On the Japanese game you get this project's event quests, in English: it doesn't read the save's event packs, so
the launcher puts them in the cross-version event quest fix pack instead. Online, event quests come from the room's
host, so only the host needs them.

**Mixed versions in one room:** a player whose version differs from the host's crashes on the host's event quest
without the **cross-version event quest fix**, a Cemu graphic pack that's on in the bundle. Each Cemu player in a
mixed room needs it. A real Wii U can't run it.

## FPS Normalization (60 FPS)

MH3U was made for 30 fps, but Cemu runs it at 60 or faster, and some things then move too fast. This graphic pack
switches on the game's own frame limiter and corrects those things for the frame rate you choose. It was called FPS
Cap before; same pack, same folder.

| At 60 fps without the pack | With the pack |
| --- | --- |
| The camera turns about 1.8x too fast with the stick (underwater too) | normal speed |
| Lance charge drains stamina twice as fast | normal rate |
| Buff icons beside your name cycle twice as fast | normal speed |
| The hammer golf swing out of the Spinning Bludgeon can't be done, on land or underwater | works again |
| Pierce shots, Normal S Lv3 and Pierce arrows land fewer hits; Arc Shot lands one too many | the same hits as at 30 fps |
| Alatreon's running turn plays twice as fast | normal speed |
| The low-air beep underwater comes every second instead of every two | every two seconds |
| Turning your hunter in the item box and Smithy previews is twice as fast | normal speed |

60 fps also halves input lag: the game takes about 6 frames to react to a button, about 200 ms at 30 fps and 100 ms
at 60.

**Presets:** 60 FPS (recommended), 45 FPS, 30 FPS (exactly as designed), and Uncapped (the game as it ships, for
comparing).

**The bundle has it on at 60.** To change it: in Cemu, *Options → Graphic packs → Monster Hunter 3 Ultimate → Mods →
FPS Normalization*, pick a preset, then restart the game. Untick it to play without it.

**For your own Cemu:** the pack comes with the bundle. Copy `MH3U_FPS_Cap` from the bundle's `portable\graphicPacks`
folder into your Cemu's `graphicPacks` folder (*File → Open Cemu folder*; create it if it's missing), then switch it on
as above. The other packs work the same way.

It needs the game's latest update (v32 for US and EU, v96 for Japan). Each player chooses for themselves online. Known
issues at 60: some hit reactions (probably roars or tremors) push you back about twice as far, and a few Arzuros and
Zinogre jumps may still be fast. Not loading? See
[TROUBLESHOOTING.md](TROUBLESHOOTING.md#fps-normalization-doesnt-change-anything).

The technique follows [fadillzzz/mh3u-patches](https://github.com/fadillzzz/mh3u-patches), a frame-rate patch for the
3DS version, which shares much of its code with the Wii U game.

## Transmog (optional)

Your hunter wears the look of one of your Equipment Sets while keeping the stats of what you actually wear: defense,
skills and resistances stay your real gear's. On Cemu it is this graphic pack; Cha-Cha has it as a mod with its own
item box screen ([Cha-Cha's README](https://github.com/Matt-Wood-23/Cha-Cha-MH3U-Revival#gameplay-mods-each-one-a-switch)).

The pack is in the bundle, switched off.

1. In the game, register the look as an Equipment Set: at the item box, put that armor on, then *Equipment Sets →
   Register Equipment*. Then put your real gear back on.
2. In Cemu, *Options → Graphic packs → Monster Hunter 3 Ultimate → Mods → Transmog*: tick it, click its name, and pick
   the set's number under *Active preset*. Restart the game.

Any set works, also a Gunner set on a Blademaster and the other way round. Pieces the set doesn't have keep your real look. The set's weapon shows only while you wear a weapon of the same type.
Changes to the set show the next time you equip something or change area. To recolour the look, recolour the set's
piece: put it on, *Change Appearance → Change Armor Pigment*, then your real gear again. On the status page, layered
pieces show the look's name in light blue. Gear you try on at the Smithy, or put on in the Equip screen, shows as
itself until you leave that screen.

Online, players with this pack or Cha-Cha's Transmog see your look; everyone else sees your real armor in the look's
colours. It needs the game's latest update (v32 for US and EU, v96 for Japan).

## Ultrawide (optional)

Renders the game wider than 16:9 instead of stretching it: the HUD sits at the screen edges, and menus stay 16:9 in the
middle. The pack is in the bundle, switched off. In Cemu, *Options → Graphic packs → Monster Hunter 3 Ultimate → Graphics →
Ultrawide*: tick it, pick your monitor's resolution and restart the game. Turn off the community Resolution pack while it's
on, and set Cemu's scaling to *Keep aspect ratio*. Cha-Cha has its own Aspect Ratio setting.

## MH3G Exclusive Gear

47 crossover armor pieces only the Japanese game let you forge, at the Smithy of the US and European game, with English
names. It's on in the bundle and in Cha-Cha. Each set needs a ticket from an event quest; with *Add the official event
quests* ticked, the launcher puts those quests in your save. Which quest gives which ticket:
[MH3G Exclusive Gear](https://github.com/Matt-Wood-23/mh3g-exclusive-gear#armor).

- **Weapons:** the seven crossover weapons are a [separate download](https://github.com/Matt-Wood-23/mh3g-exclusive-gear#install-the-weapons).
  Without it, leave the pack on *Armor only*: the weapons would be invisible.
- **Japanese weapon looks:** the West gave 19 weapons another look and name. The same download has the Japanese ones. In
  Cemu, pick the preset *Armor, weapons and Japanese looks*; in Cha-Cha, switch on *MH3G Weapon Looks* under *DLC → Mods*.
  They only change what you see yourself.
- **Online:** players who have it on see the gear on each other. Everyone else sees Leather armor and iron weapons.
- **To switch it off:** in Cemu, *Options → Graphic packs → Monster Hunter 3 Ultimate → Mods → MH3G Exclusive Gear*; in
  Cha-Cha, *DLC → Mods*. The launcher then takes its ticket quests out again. Gear you made stays in your box, but is
  called "DUMMY" and looks like Leather until it's back on.

It needs the game's latest update (v32).

## Cemu Enhanced (optional, experimental)

A heavier build of the bundle's Cemu. Online play and custom textures work the same, and it adds:

- **Save states:** *File → Save state / Load state*, 10 slots per game.
- **Pause:** *File → Pause emulation*, and an option to pause when Cemu loses focus.
- **Cheats:** edited under *Tools → Cheats* (see jM5557's set below).
- **Screen layouts** for the TV and GamePad screens, under *View → Screen Layout*.
- **Game Mode:** a controller-friendly launcher (*View → Game Mode*) and an in-game menu on **F10** (or Guide, or a
  long press of the menu button, on a controller).

Pause, cheats, screen layouts and Game Mode are jM5557's work. Save states and pause are blocked while you're online,
because either one drops you from the room. Go back to the village first.

**Install (Windows):** download `Cemu-Enhanced-Windows.zip` from the
[Releases page](https://github.com/Matt-Wood-23/mh3u-revival/releases), keep a copy of the bundle's
`Cemu_release.exe`, and put the one from the zip in its place. To go back, put the original back. Updating the bundle
also puts the normal Cemu back. **Linux / Steam Deck:** take the AppImage from the
[Cemu fork's release](https://github.com/Matt-Wood-23/Cemu/releases/tag/enhanced-v0.1.2), rename it to
`Cemu.AppImage` in place of the bundle's, and `chmod +x` it.

**jM5557's quality-of-life cheats** ([MH3U-Cemu-Cheats](https://github.com/jM5557/MH3U-Cemu-Cheats)): hold A to carve
and gather, skip the end-of-quest timer, send all rewards to the box, and more. Put the file for your game in the
bundle's `portable\cheats\` folder (create it if needed): `0005000010118300.txt` (US), `0005000010117200.txt` (EU) or
`0005000010104d00.txt` (Japan). They need the game's latest update, or the game crashes. Back up your save before
trying the experimental ones.

## Cha-Cha (native PC port)

[Cha-Cha MH3U Revival](https://github.com/Matt-Wood-23/Cha-Cha-MH3U-Revival/releases) is the Cha-Cha PC port with
online play, no emulator needed. Windows, US or European version with update v32. The Japanese version has its own
build, Cha-Cha JP (below).

**With the launcher:** on the Join tab, pick **Cha-Cha** under *Play with*, then **Save + Play**. The first time, the
launcher downloads Cha-Cha into the `ChaCha` folder next to it, points it at the game your Cemu already knows (the US
one if you have both), and copies that game's Cemu save over. It sets the server and adds the event quests every time, as it does for Cemu, and **Update
now** keeps Cha-Cha up to date too.

**On its own:** download the zip from the link above, add your game as its README.txt says, and choose Network Mode:
it's set up for the official server. For a friend's server, put the address in `data\mh3u_server.txt`.

### Cha-Cha's save

Cha-Cha keeps its own save in `ChaCha\data\save\80000001\`. The launcher copies your Cemu save there only once, when
Cha-Cha has no save yet. After that the two are separate: progress in Cemu doesn't show in Cha-Cha, or the other way.

To carry progress over by hand:

1. Close Cemu and Cha-Cha.
2. Back up the folder you're copying **to** (copy it somewhere safe).
3. Copy the save files, the ones with no extension (`system`, `user1`, `user2`, `quest1` to `quest4`, `card1` to
   `card3`, `cardbox`, `phrase1` to `phrase3`, `cec`), from one folder to the other:
   - Cemu: `portable\mlc01\usr\save\00050000\10118300\user\80000001\` (US) or
     `portable\mlc01\usr\save\00050000\10117200\user\80000001\` (European)
   - Cha-Cha: `ChaCha\data\save\80000001\`

Copy the whole set, never single files. Cha-Cha takes US and European saves; copy a save back to Cemu only into the
version it came from. Japanese saves go to Cha-Cha JP.

### Cha-Cha JP (the Japanese game)

Cha-Cha JP is the same port built from the Japanese game, **Monster Hunter 3 (tri-) G HD Ver.** with update v96. It plays
online with the US and European games: same halls, rooms and event quests (a Western host's quest shows in English).

**With the launcher:** on the Join tab, pick **Cha-Cha (native PC version, Japanese game)** under *Play with*, then
**Save + Play**. The first time, the launcher downloads Cha-Cha JP into the `ChaChaJP` folder next to it, points it at
the Japanese game your Cemu knows, and copies its Cemu save over once. The official event quests go into
`ChaChaJP\data\mods\content\nativeCafe\quest\`, and they show in the Tavern's Event Quests. **Update now** keeps it up
to date too.

**On its own:** download the `Cha-Cha-JP-...-windows-x64.zip` from the
[Cha-Cha MH3U Revival releases](https://github.com/Matt-Wood-23/Cha-Cha-MH3U-Revival/releases), add your game as its
README.txt says, and run `Cha-Cha-JP.exe`.

Its save is `ChaChaJP\data\save\80000001\`; the Cemu one is
`portable\mlc01\usr\save\00050000\10104d00\user\80000001\`. Carry progress over the same way as for Cha-Cha above.

## Linux / Steam Deck (experimental)

A community build by **jM5557**: `MH3U_Online_Linux.zip` on the
[v0.2.0-beta release](https://github.com/Matt-Wood-23/mh3u-revival/releases/tag/v0.2.0-beta). The same patched Cemu as
an AppImage, the same `portable` folder, and a launcher of its own, for x86-64 Linux and SteamOS.

1. Unzip it and add your game as in [step 2](#2-add-your-game).
2. Run `./MH3U_Online`. Mouse, keyboard and controller all work.
3. **Join Online** asks for the server address and creates your player ID; **Launch Game** starts the game.

On a Steam Deck, run it once in Desktop mode, then *Add to Steam* to start it from Gaming Mode. There's no automatic
update: check the Releases page. Its built-in server is older than the Windows one, so to host from Linux, run the
server [from source](HOSTING.md#run-it-from-source).

## Android (experimental)

**jM5557** maintains an Android build of Cemu with this project's online changes:
[Cemu-Android-MH3U-Revival](https://github.com/jM5557/Cemu-Android-MH3U-Revival/releases). It joins servers (it can't
host one). Setup and updates come from that page, and it can lag a release behind.

## Your own Cemu (no bundle)

Online play needs the patched Cemu (`Cemu_release.exe` from the bundle, or built from the
[Cemu fork](https://github.com/Matt-Wood-23/Cemu/tree/mh3u-revival)). To set up a Cemu folder by hand:

```bash
python dist/make_online_files.py "<cemu folder>"                                       # placeholder online files
python dist/make_account.py "<cemu folder>/mlc01/usr/save/system/act/80000001"         # your player ID
```

Then write the server's address in `<cemu folder>/mh3u_server.txt`, set *Options → General Settings → Account →
Network Service* to **Nintendo**, and restart Cemu.
