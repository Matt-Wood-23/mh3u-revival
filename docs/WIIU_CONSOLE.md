# Playing on a real Wii U

You can play online from an actual Wii U, in the same halls and rooms as Cemu and Cha-Cha players. You need a
console running [Aroma](https://wiiu.hacks.guide/) and one plugin file.

> **Tested on the official server:** a Wii U has hunted there in a full room of four with Cemu players. Consoles and
> PCs have also played together on self-hosted servers over the internet. The one thing a console can't do yet is
> join an event quest posted on the other version of the game (Japanese vs US/European): see
> [PLAYING.md](PLAYING.md#event-quests).

---

## Which server

- **The official server** works from a console as it is: nothing to set up beyond typing its address in (step 3).
  The address is the `host` in [servers.json](../servers.json). Leave the port at **1223**: the `status_port`
  (8080) next to it is the server's status page, not the game.
- **A friend's server:** a Wii U can't use a VPN app, so the friend has to host on their **public IP** with port
  forwarding: [HOSTING.md](HOSTING.md#your-public-ip-port-forwarding). Only the person running the server forwards
  anything; other players, consoles included, don't.

**Hosting and playing on your own Wii U?** Give friends your **public** IP, not the `192.168.x.x` address `ipconfig`
shows: that one only works inside your home, which is why your own console connects and nobody else can. On your
console, keep the server PC's `192.168.x.x` address. [HOSTING.md](HOSTING.md#your-public-ip-port-forwarding) has the
ports to open and the catch for your own console.

---

## What you need

- A Wii U with **Aroma** installed ([setup guide](https://wiiu.hacks.guide/))
- Your own copy of **Monster Hunter 3 Ultimate** (US, EU or JP all work)
- The console signed in to an **NNID** — the game reads its player ID from the account.
  It does not need to be online or valid any more; the account just has to exist
- The plugin, **[mh3u_revival.wps](https://github.com/Matt-Wood-23/mh3u-revival/releases/latest/download/mh3u_revival.wps)**
  (direct download from the [latest release](https://github.com/Matt-Wood-23/mh3u-revival/releases/latest))
- The server's **IP address**, from whoever is hosting

---

## Setup

1. **Copy the plugin.** Put `mh3u_revival.wps` in
   `sd:/wiiu/environments/aroma/plugins/` on your SD card.

2. **Boot Aroma.** At the Wii U menu you should see a notification:

   > `MH3U Revival v0.x.x loaded - no server address set yet (L + DPAD-Down + Minus)`

   If you see *nothing at all*, the plugin is not loading — jump to Troubleshooting.

3. **Set the server address.** Hold **L + DPAD-Down + Minus** on the GamePad to open
   Aroma's plugin config menu, then pick **MH3U Revival**.

   | Row | What to do |
   |---|---|
   | **Connect to MH3U Revival** | Leave **on**. Turn it off to use Pretendo or another network instead (see below) |
   | **Server IP address** | **A** to edit, **left/right** between the four numbers, **up/down** to change one (hold to scroll), **A** to confirm |
   | **Server port** | Leave at **1223** unless your host says otherwise (not 8080: that is the status page). Same controls as the IP row: **A**, **left/right** to pick a digit, **up/down** (hold to scroll), **A** to confirm, **B** to cancel |

   Press **B** to close. Everything below those rows is read-only status.

   > The `In use:` row only refreshes when you **reopen** the menu — that is normal. Close
   > it and open it again to confirm your address took.

4. **Launch MH3U** and go to **Network Mode**. You should see
   `NEX token redirected -> <the IP you set>`, and the host's server should log you
   connecting at the same moment.

That's it. The address is saved on the console and survives a reboot, so steps 1–3 are
one-time.

---

## Who creates the room matters (on a friend's server)

On the official server, game traffic goes through the server, so this doesn't apply.

On a friend's server that doesn't relay every link, **in a group of three or more, the person with the most
restrictive internet should CREATE the room.** Get this wrong and the third person to join is kicked back to
single-player a few seconds after entering, with no error that explains why. Mobile (5G) home internet, Starlink,
hotspots and shared apartment or campus Wi-Fi are the usual culprits; the server's log names the player when it's
about to happen. Two players are never affected. The host can fix it for good by relaying every link:
[HOSTING.md](HOSTING.md#the-relay).

---

## Changing the server address later

Repeat step 3. You never need to remove the SD card.

There is also an optional `sd:/wiiu/mh3u_server.txt` (one line, `<ip>` or `<ip>:<port>`)
if you prefer editing a file. **You do not need it** — the config menu is the normal way.
If you use both, whichever you edited most recently wins, and the menu's `Set from:` row
tells you which one is currently in effect.

---

## Turning it off (Pretendo, or another network)

If you also play MH3U on **Pretendo**, you do not need to delete the plugin. Open the config
menu (**L + DPAD-Down + Minus** → **MH3U Revival**), set **Connect to MH3U Revival** to
**off**, and press **B** to close. The plugin then leaves MH3U alone and the game goes
wherever your console would normally send it — Pretendo, if you have Inkay installed.

- It applies the next time MH3U connects. Simplest: switch it before starting MH3U, or
  restart the game after switching.
- The choice is saved on the console. Turn it back **on** the same way to return to Revival.
- Your server address is kept while it is off.

> Requires plugin v0.5.0 or later. On older versions, recent Aroma builds can switch a whole
> plugin off from their own menu: open the config menu, press **X** (*Manage plugins*),
> select **MH3U Revival**, press **A** to toggle it, then **+** to apply.

---

## Troubleshooting

**No notification at the Wii U menu, at all.**
The plugin is not loading. Check `mh3u_revival.wps` is in
`sd:/wiiu/environments/aroma/plugins/` (not a subfolder), and that you are booting **Aroma**
rather than plain Wii U menu. Some older Aroma builds lack the notification module — open
the config menu (step 3) instead, which does not depend on it. If the plugin appears there,
it is loaded and only the notifications are missing.

**`106-0502` on entering Network Mode.**
Transport failure — the console reached nothing. The address is wrong, the host's server
isn't running, or their port forwarding isn't set up. Check the `In use:` row matches what
the host gave you. For the official server it should read the `host` from
[servers.json](../servers.json) followed by `:1223`; a port of `8080` gives exactly this error.

**`106-0612`.**
You reached the server, but connecting to the other player in the room failed. Two known
causes:

- **Three or more players:** the "who creates the room" problem above.
- **Any number of players, when someone's connection to the server drops packets** (long
  distance, busy or patchy internet): servers before v0.2.1-beta waited 30 seconds before
  resending a lost message, but the game gives up on a join after 10. The first
  `MH3U NEX server` line of the host's server log should end with `prudp_resend=1s`. If it
  doesn't, the host should update to v0.2.1-beta or later.

**I host, my Wii U connects, but nobody else can.**
You gave friends your home (LAN) address, such as `192.168.1.50`. Give them your public IP
instead, and open the ports in [HOSTING.md](HOSTING.md#your-public-ip-port-forwarding). See
"Hosting and playing on your own Wii U?" near the top of this page.

**It worked yesterday and now it doesn't.**
If your host is on a home connection their public IP may have changed. Ask them to check,
then update it in the config menu.

**Anything else** — the plugin writes `sd:/wiiu/mh3u_plugin.log`. Send that to your host
along with which of the notifications you saw. Its `[nex] REDIRECTED` line proves the
plugin did its job and the problem is further along.

---

## For developers

The plugin source, how it works, and how to build it are in
[`wiiu_plugin/`](../wiiu_plugin/README.md). Short version: on a real console the game's
NEX-token fetch is a real HTTPS request with a pinned Nintendo certificate, so DNS
redirection cannot work. The plugin replaces the `nn::act::AcquireNexServiceToken` call
itself and hands the game your server's address directly — no TLS, no account server, and
no server-side changes.
