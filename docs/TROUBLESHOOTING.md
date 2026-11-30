# Troubleshooting

> **On a real Wii U?** See [WIIU_CONSOLE.md](WIIU_CONSOLE.md#troubleshooting). **Hosting your own server?** Server
> problems are in [HOSTING.md](HOSTING.md#if-something-goes-wrong).

## "Connected to the internet", then back to the village

The game couldn't reach the server. Check, in order:

1. **The server address.** Open `MH3U_Online.exe` → **Join**: is the right server picked? For a friend's server, is
   the address the one they gave you? **Test connection** tells you whether the server answers.
2. **The server is up.** For the official server, the launcher shows how many hunters are online; Discord has news
   when it's down. For a friend's server, ask them whether it's running.
3. **You're using the bundle's Cemu.** Only `Cemu_release.exe` from the bundle (or the
   [Cemu fork](https://github.com/Matt-Wood-23/Cemu/tree/mh3u-revival)) knows about Revival servers.
4. **On a friend's server over a VPN app** (Radmin VPN, Tailscale): the VPN must be connected and you must be in
   their network. See [HOSTING.md](HOSTING.md#a-vpn-app-radmin-vpn-or-tailscale).

## "Failed to retrieve OAuth token" / "Invalid CA certificate"

The game is trying to reach Nintendo instead of a Revival server. Either it's a stock Cemu rather than the bundle's
`Cemu_release.exe`, or `portable\mh3u_server.txt` is missing. Run `MH3U_Online.exe` → **Join** → **Save + Play** once:
it writes the file and starts the right Cemu.

## "Everything works — halls, chat, seeing each other — but the moment we join a Room, it disconnects"

Halls and chat go through the server, but in a room the players' games connect to each other too. When that
connection is blocked, it's almost always **Windows Firewall** on one of the PCs.

**Fix, on every player's PC** (the room creator's matters most):

1. Press `Win+R`, run `wf.msc`, open **Inbound Rules**, sort by name and find the **Cemu** entries. Delete any with a
   red block icon. Windows creates these when someone clicks *Cancel* on its "allow network access" popup, and a
   block rule wins over any allow rule.
2. Then allow Cemu: *Windows Security → Firewall & network protection → Allow an app through firewall*, find your
   `Cemu_release.exe` and tick **both Private and Public**. VPN apps often count as Public networks.
3. When Windows asks about network access on a fresh PC, tick both boxes.

## Two specific players can't share a room

A and B play fine with everyone else, but whenever both are in one room, the later one is kicked out a few seconds
after joining. In a room, every player connects to every other player, so one broken pair only shows when those two
meet.

1. **Both** players do the firewall fix above. A block rule on either side breaks exactly that pair.
2. **On the official server** that's usually all: game traffic goes through the server. If it still happens, report
   it with both players' logs (see [Reporting a bug](#reporting-a-bug)).
3. **On a friend's server**, the host can relay all game traffic through the server, which fixes players behind
   strict home or mobile internet (5G home internet, Starlink, hotspots, shared Wi-Fi):
   [HOSTING.md](HOSTING.md#the-relay). Without that, have the player with the weakest connection **create** the room.
   Links to the room's creator survive strict internet better than links between two guests.
4. **On a VPN app**, everyone's `mh3u_server.txt` must hold the host's **VPN** address (Radmin `26.x`, Tailscale
   `100.x`), never their public one. One player with the public address reproduces exactly this problem.

## The game crashes when you enter Network Mode

Your save is from a different version of the game (for example a European save in the US game). The save carries its
region, and mixing them crashes online. Use a save made in your game's version, or start a new hunter.

## Cemu doesn't list the game

In *File → Add games directory* you picked a game folder itself. Pick the folder that **contains** it instead.

## No green online checkmark, or "not linked to a NNID or PNID"

Cemu made an offline account before the launcher could set yours up. Close Cemu, run `MH3U_Online.exe` → **Join** →
**Save + Play**: it replaces that account with your online one (the old one is kept as `account.dat.offline.bak`), and
the check goes green.

The *Network Service* options looking greyed out is normal: Cemu only lets you change them when no game is running and
the account is valid. The bundle already has them set to Nintendo, which is what Revival servers need.

## JP version (MH3G HD Ver.) — extra setup

The Japanese version (title ID `0005000010104D00`) needs system files that the US and EU versions don't, on any Cemu.
Like the game, they're Nintendo files, so you bring your own:

1. **Sound libraries:** `snd_user.rpl` and `snduser2.rpl` in the bundle's `portable\cafeLibs\` folder (create it if
   it's missing). Without them the game hangs at boot.
2. **Japanese system files** (fonts and more): fetch the JPN system titles with
   [CemuMegaDownloader](https://github.com/Xpl0itU/CemuMegaDownloader) and merge its `mlc01` output into the bundle's
   `portable\mlc01`. Without them the game crashes at the name-entry keyboard.

**The keyboard doesn't appear when naming your hunter:** it's on the GamePad screen. In Cemu, hold **Tab** to peek at
it or press **Ctrl+Tab** to switch; mouse clicks act as touches.

## FPS Normalization doesn't change anything

If even the 30 FPS preset doesn't cap your frame rate, the pack isn't loading:

1. **Is FPS Normalization ticked** in *Options → Graphic packs*? Picking a preset isn't enough. Restart the game after
   any change.
2. **Is the update installed?** Cemu's game list should show **v32** (US, EU) or **v96** (Japan).
3. **Is your game modded?** Mods that change the game's main file (`code\MH3G_Cafe_*.rpx`) stop the pack from loading,
   except [chantox1's EU patcher](https://github.com/chantox1/MH3U-RPX-Patcher), which it supports. Mods installed as
   Cemu graphic packs are fine.

To be sure, open Cemu's `log.txt` (*File → Open Cemu folder*) after starting the game: `Applying patch group
'MH3U_FpsCap_...'` means the pack loaded.

## Can I put a tunnel (playit.gg, ngrok…) in front of a server?

No. The server tells players its own address for the second step of logging in, so a tunnel's different address or
port breaks it. Use the official server, a VPN app, or the host's public IP ([HOSTING.md](HOSTING.md)).

## Reporting a bug

Report it on the [issue tracker](https://github.com/Matt-Wood-23/mh3u-revival/issues) or in
[Discord](https://discord.gg/HTEWJDYgzJ). What helps most:

- what you were doing, and whether you created the room or joined it;
- your game's version (US, EU or Japan) and which server;
- your logs: press **Copy my logs** on the launcher's Join tab and paste the result. On a launcher without that
  button, attach `portable\log.txt` from the bundle folder, taken right after the problem (Cemu rewrites it every time
  it starts).

If you host the server, add its log lines from around the problem.
