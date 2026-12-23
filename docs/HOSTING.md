# Hosting your own server

The [official server](../README.md#the-official-server) is the easiest way to play. Host your own to play privately
with your group, on your home network, or for a community of your own. A server holds up to 16 hunters per hall and 4
per room.

## Quick start: the launcher's Host tab

Hosting is built into the same bundle you play with (`server.exe` is in it).

1. Decide how your friends will reach you: [see below](#how-your-friends-reach-you).
2. Open **`MH3U_Online.exe`** → **Host**. Pick the address your friends will use: the launcher finds your Radmin,
   Tailscale and home network addresses, or type any address (such as your public IP) under *or type any IP*.
3. Tick **Relay hunt traffic through this PC** if friends connect over your public IP ([the relay](#the-relay)).
4. Press **Start Server**. The launcher shows *Friends connect to: (your address)* and the server's log. Leave it
   running while you play.
5. To play on the same PC, pick Cemu or Cha-Cha under *Play with* and press **Host + Play** instead: it starts the
   server and joins it with that game.

Friends then open their launcher → **Join** → **A friend's server**, type your address, and press **Save + Play**.

## How your friends reach you

| Your friends are… | Use | The address they type |
|---|---|---|
| in your home | nothing extra | your PC's home address (`192.168.x.x`, from `ipconfig`) |
| anywhere, and everyone can install an app | [a VPN app](#a-vpn-app-radmin-vpn-or-tailscale) | your VPN address |
| anywhere, without an app, or on a real Wii U | [your public IP](#your-public-ip-port-forwarding) | your public IP |

### A VPN app (Radmin VPN or Tailscale)

A free VPN app puts everyone on one private network: nothing to set up on your router, and your public IP stays
private. A real Wii U can't use one.

**Radmin VPN** (usually the simplest): install [Radmin VPN](https://www.radmin-vpn.com/) on every PC. You create a
network; friends choose *Network → Join an existing network* with its name and password. Your address is the
`26.x.x.x` shown next to your PC. A friend can check they reach you with `ping <your 26.x address>`.

**Tailscale:** install [Tailscale](https://tailscale.com/download) and sign in. In the admin console, *Users → Invite
external users*, and send each friend the link. They accept it, install Tailscale on their gaming PC and sign in with
the same account. Your address is the `100.x` one from `tailscale ip -4`.

> **The usual Tailscale snag: "I invited them but their PC never shows up."** Accepting the invite makes them a member
> of your network, but their app often stays on their own network. They switch to yours in the Tailscale app, then
> **log out and back in**. Or give them an auth key (*Settings → Keys → Generate auth key*, tick *Pre-approved*) and
> have them run `tailscale up --authkey=<key> --force-reauth`. Check with `tailscale ping <your 100.x address>`.

Everyone's server address must be your **VPN** address, never your public one.

### Your public IP (port forwarding)

Friends need nothing but your address, including players on mobile or satellite internet and real Wii U consoles.
You need admin access to your router, and everyone you invite sees your public IP.

**1. Find your public IP and check you have a real one.** Run `curl.exe -4 ifconfig.me` in a terminal: that's the
address friends type. It's **not** the `192.168.x.x` address `ipconfig` shows; that one only works inside your home.
If your router's own status page shows a different internet address, or one starting `100.64` to `100.127`, your
internet provider shares your address with other customers (CGNAT) and no router setting can fix that: use a VPN app
instead. Home addresses can change, so check again before each session.

**2. Forward the ports** on your router to your PC's home address, all **UDP**:

| Ports (UDP) | For |
|---|---|
| `1223`–`1224` | logging in and the halls |
| `10025` | the connection check the game runs before creating a room. Without it, players see the halls but can't create rooms |
| `27100`–`27387` | the relay, if you use it |

Router forms often default to TCP: check every rule says UDP, points at your PC, and is enabled. Some routers need a
reboot to apply new rules. If yours offers **DMZ** or **IP passthrough** instead (everything sent to your PC), that
works too, but then Windows Firewall is the only thing protecting your PC.

**3. Allow the ports in Windows Firewall.** In a terminal opened as administrator:

```bat
netsh advfirewall firewall add rule name="MH3U NEX 1223" dir=in action=allow protocol=UDP localport=1223
netsh advfirewall firewall add rule name="MH3U NEX 1224" dir=in action=allow protocol=UDP localport=1224
netsh advfirewall firewall add rule name="MH3U NAT check" dir=in action=allow protocol=UDP localport=10025
netsh advfirewall firewall add rule name="MH3U relay" dir=in action=allow protocol=UDP localport=27100-27387
```

Each prints `Ok.`. Then look for **block** rules, which win over allow rules: Windows creates them for a program when
someone clicks *Cancel* on its network popup. In an administrator PowerShell:

```powershell
Get-NetFirewallRule -Direction Inbound -Enabled True -Action Block | Format-Table DisplayName, Profile
```

If one names `server.exe`, Python or Cemu, switch it to allow:
`Get-NetFirewallRule -DisplayName '<name>' | Set-NetFirewallRule -Action Allow`.

**4. Start the server** with your public IP typed in the Host tab, the relay ticked.

**5. Test from outside your home.** A test from inside proves nothing: many routers can't reach their own public IP
from inside. A laptop on a phone hotspot is ideal: its launcher's **Test connection** (Join tab, with your address
typed in) checks that the server answers on port 10025, then try joining your room.

**Playing on your own Wii U** on the same network as the server: put the server PC's home address (`192.168.x.x`) in
the console's plugin. Friends still use your public IP. Your router then has to pass traffic from inside your home to
your own public IP and back (called NAT loopback or hairpin NAT); many do. If your console can't get online but friends
can, that's why.

To undo it all: delete the router rules and the four firewall rules
(`netsh advfirewall firewall delete rule name="MH3U NEX 1223"`, and so on).

## The relay

Normally, the players in a room connect to each other directly. With the relay, game traffic goes through your server
instead:

- friends need no port forwarding, even on mobile or satellite internet;
- players don't see each other's IP addresses.

The cost: all game traffic flows through your internet connection, both ways (about 1–1.6 KB/s each way for each pair
of players in a room), and you must forward ports 27100–27387.

The launcher's relay checkbox relays **every** link, as the official server does (`MH3U_RELAY=force` and
`MH3U_RELAY_ALL=1`), so a player behind strict internet stays in rooms of three or more. Links between two guests take
about 15 seconds longer to come up that way. Running `server.exe` yourself: set both variables, or only
`MH3U_RELAY=force` to relay just the links to the room's creator.

## Run it from source

You need [Python](https://www.python.org/downloads/) (the official server runs 3.13; tick *Add python.exe to PATH*
in the installer) and [Git](https://git-scm.com/downloads). In a terminal:

```bash
git clone https://github.com/Matt-Wood-23/mh3u-revival.git
git clone --branch mh3u-revival https://github.com/Matt-Wood-23/NintendoClients.git external/NintendoClients
cd mh3u-revival
pip install -r requirements.txt
python server.py
```

The second line puts the one library that isn't on pip (a patched NintendoClients) where the server looks for it:
`external/NintendoClients` next to the `mh3u-revival` folder. Without it the server stops with an `import nintendo`
error. Without Git, download both as ZIPs from GitHub (*Code → Download ZIP*) and arrange them the same way, renaming
the library's folder to `NintendoClients`.

Tell the server the address your friends use:

```bash
set MH3U_ADVERTISE=<address> & python server.py        # Windows
MH3U_ADVERTISE=<address> python server.py              # Linux, macOS
```

## Settings

Set these as environment variables before starting the server. The common ones:

| Setting | Default | What it does |
|---|---|---|
| `MH3U_ADVERTISE` | none | the address players reach the server at (the Host tab sets it) |
| `MH3U_RELAY` | `off` | `force` relays game traffic through the server; `auto` relays only pairs whose direct connection failed |
| `MH3U_RELAY_ALL` | off | `1` (with `MH3U_RELAY=force`): relay every link, guests' too |
| `MH3U_HALL_NAMES` | `Gathering Hall 1`… | comma-separated hall names, such as `Americas,Europe,Asia/Oceania`; also sets how many halls there are |
| `MH3U_HALL_MAX` | `16` | hunters per hall |
| `MH3U_STATUS_PORT` | off | a TCP port for a public status page (player and room counts, no names). The launcher shows it as "12 hunters online" for servers listed in `servers.json` |
| `MH3U_ADMIN_PORT` | off | a TCP port on 127.0.0.1 for announcements, planned restarts and the admin page ([below](#announcements-and-planned-restarts)) |

Every setting, with the details, is in [llms.txt](../llms.txt) under *Server settings*.

## A public server

For a server that runs all the time, a small cloud VM works well. `deploy/oracle_vm_setup.sh` sets up a fresh Oracle
Cloud VM (Ubuntu or Oracle Linux, x86 or Arm) in one command: the server as a system service that restarts itself,
its settings in `/etc/mh3u.env`, the VM's firewall, and swap. Its header lists the ports to open in Oracle's console
first. Run it again later to update.

```bash
sudo bash oracle_vm_setup.sh <public-ip> force
journalctl -u mh3u -f                 # live log
```

`MH3U_DISCORD_STATUS_WEBHOOK` keeps a Discord message up to date with the player count, and
`MH3U_DISCORD_ALERT_WEBHOOK` posts when the server starts, stops or comes back after a crash.

## Announcements and planned restarts

With `MH3U_ADMIN_PORT` set (for example `8081`), you can talk to the server from the machine it runs on. It listens
on 127.0.0.1 only.

```sh
# a chat message from "Server" to everyone in a hall or room (?scope=halls or ?scope=rooms for one of the two)
curl -s -X POST --data-binary "Event quest night at 8pm ET!" localhost:8081/announce

# restart once nobody is in a room, so no hunt is cut short (gives up after 60 min)
curl -s -X POST "localhost:8081/restart?wait=idle&max_minutes=60"
curl -s localhost:8081/restart              # is one planned?
curl -s -X POST localhost:8081/restart/cancel

# who's online: hunter name, HR, game version, hall, room, time online
curl -s localhost:8081/players
```

`wait=empty` waits until nobody is online, `wait=now` restarts after a 15-second warning. Players see the plan in chat
(in their language) when it's set, every 15 minutes while it waits, and 5 and 1 minutes before. Under the system
service the server comes straight back with whatever code is on disk, so updating is `git pull`, then `/restart`.

The same port serves an admin page with all of this. Open it from your own PC through SSH:

```sh
ssh -N -L 18081:127.0.0.1:8081 <user>@<server>     # then open http://localhost:18081/
```

### Play metrics

On a public server (status page or Discord on), the admin page also shows play metrics for the last 7 days, 30 days
or all time: players per day and hour, new and returning players, playtime, how reliably players get into rooms, a
world map of where players are with their ping, game versions, rooms, relay traffic and chat. The server keeps them in
`<state dir>/metrics/` as one JSON line per session, room, join and link: player IDs, hunter names and HR, never IP
addresses.

Player locations (country and state or province) need a location database on the server, built from DB-IP's free
IP to City Lite file (CC BY 4.0, "IP Geolocation by DB-IP"). Addresses are looked up on the server and never sent
anywhere, and only the country and state are kept.

```sh
sudo /opt/mh3u/venv/bin/python deploy/geoip_update.py --dir /var/lib/mh3u/geoip --owner mh3u
```

To fill in metrics from before you updated, rebuild them once from the server's log:
`sudo /opt/mh3u/venv/bin/python deploy/metrics_backfill.py --env /etc/mh3u.env --dir /var/lib/mh3u/metrics --owner mh3u`.

## If something goes wrong

- **Friends log in, then drop back to the village:** the server hands out the address from `MH3U_ADVERTISE` (the Host
  tab's choice). It must be the address friends actually use: your VPN or public address, not `192.168.x.x` for
  people outside your home.
- **Halls work but "Create Room" fails:** UDP port 10025 isn't reaching the server. Forward it and allow it in the
  firewall (step 2 and 3 above).
- **It works for you but nobody else can join:** you gave out your home address. Give your public IP, or use a VPN app.
- **A Tailscale friend's PC never appears:** they're still on their own Tailscale network; see the snag above.
- **A friend on your home network can't connect at all:** some home and Wi-Fi networks block PCs from talking to each
  other. Use a VPN app.
- **Rooms of three or more drop a player:** see [the relay](#the-relay), or have the player with the weakest
  internet create the room.
- **`pip install` asks for a compiler:** update your copy of the repo (`git pull`); the current requirements need
  none.

Players' own problems (firewall, saves, versions) are in [TROUBLESHOOTING.md](TROUBLESHOOTING.md).
