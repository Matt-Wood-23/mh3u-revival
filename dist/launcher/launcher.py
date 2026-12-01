#!/usr/bin/env python3
"""MH3U Revival — unified Windows launcher.

A single-window app that replaces the two setup .bats (`PLAY MH3U ONLINE.bat`
and `HOST_MH3U.bat`) with dead-simple JOIN / HOST buttons for non-technical
friends. STDLIB ONLY (tkinter + urllib + zipfile + json + subprocess + …) so it
freezes to a self-contained `MH3U_Online.exe` with PyInstaller onefile and drops
into the bundle root next to `Cemu_release.exe`.

It ports the .bat behaviour byte-for-byte:
  * JOIN  — game-dump presence check, first-run NEX identity mint / repair into
            account.dat, host-IP prompt persisted to mh3u_server.txt, launch Cemu.
  * HOST  — detect Radmin/Tailscale/local IPs, set MH3U_ADVERTISE, run the server
            (server.exe preferred, `python server.py` fallback), stream its log.

The account-mint, mh3u_server.txt, version-compare and update file-filter logic
all live as PURE FUNCTIONS (no tkinter, no network) so they are unit-testable
headless via `python launcher.py --selftest`.

Run:
    python launcher.py             # GUI
    python launcher.py --selftest  # headless logic self-test (no GUI, no network)
"""
import os
import re
import sys
import json
import hashlib
import html
import secrets
import shutil
import struct
import time
import zipfile
import tempfile
import subprocess
import threading
import urllib.request
import zlib
from pathlib import Path

# The launcher's text in the six languages the games use (launcher_i18n.py, keyed by the
# English text). T() falls back to English, so a missing file or entry never breaks anything.
try:
    from launcher_i18n import LANGUAGES, STRINGS
except ImportError:
    LANGUAGES, STRINGS = (("en", "English"),), {}
try:                    # quest names for the event quest fix (optional, like the texts)
    import eventfix_names
except ImportError:
    eventfix_names = None
_lang = "en"


def set_language(code):
    """Switch T() to `code` (one of LANGUAGES); anything else means English."""
    global _lang
    _lang = code if code in dict(LANGUAGES) else "en"
    return _lang


def T(text, **fields):
    """`text` in the current language, with its {fields} filled in."""
    out = STRINGS.get(text, {}).get(_lang) or text
    if not fields:
        return out
    try:
        return out.format(**fields)
    except (KeyError, IndexError, ValueError):       # a broken translation: use English
        return text.format(**fields)


def system_language():
    """The PC's display language if the launcher has it, else English."""
    code = ""
    if os.name == "nt":
        try:
            import ctypes
            primary = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF
            code = {0x09: "en", 0x0C: "fr", 0x07: "de", 0x10: "it", 0x0A: "es",
                    0x11: "ja"}.get(primary, "")
        except Exception:
            code = ""
    if not code:
        import locale
        try:
            loc = locale.getlocale()[0] or os.environ.get("LANG", "")
        except ValueError:
            loc = os.environ.get("LANG", "")
        code = (loc or "")[:2].lower()
    return code if code in dict(LANGUAGES) else "en"

# ---------------------------------------------------------------------------
# Constants shared with the .bats / bundle layout
# ---------------------------------------------------------------------------
APP_TITLE = "MH3U Revival"
GITHUB_REPO = "Matt-Wood-23/mh3u-revival"
RELEASES_API = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
RELEASES_PAGE = f"https://github.com/{GITHUB_REPO}/releases"

BUNDLE_ZIP = "MH3U_Online_Bundle.zip"
# Legacy: server.exe now ships INSIDE BUNDLE_ZIP (all-in-one), so there is no
# separate host add-on to download or update. Kept only so the release-JSON
# parser test still exercises multi-asset parsing.
HOST_ZIP = "MH3U_Host_AddOn.zip"

CEMU_EXE = "Cemu_release.exe"
SERVER_EXE = "server.exe"
SERVER_PY = "server.py"
VERSION_FILE = "version.txt"

# paths relative to the bundle root (mirror the .bats exactly)
GAMEDIR_REL = os.path.join("portable", "mlc01", "usr", "title", "00050000", "10118300")
ACTDIR_REL = os.path.join("portable", "mlc01", "usr", "save", "system", "act", "80000001")
SRVFILE_REL = os.path.join("portable", "mh3u_server.txt")
PLACEHOLDER = "PASTE_HOST_IP_HERE"

# The official server list is a small JSON file in the repo, fetched at every start, so
# the server can move or post a news line without a launcher release. The last good copy
# is cached for offline starts. Format: see servers.json in the repo root.
SERVERS_URL = (os.environ.get("MH3U_SERVERS_URL", "").strip()     # testing: another list
               or f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/servers.json")
SERVERS_CACHE_REL = os.path.join("portable", "mh3u_servers_cache.json")
# The player's Join choice (official server or a friend's IP). User state.
LAUNCHER_SETTINGS_REL = os.path.join("portable", "mh3u_launcher.json")
# Official event quests: a list in the repo (events/events.json + the .quest files next to
# it) that the launcher copies into the player's event quest packs before starting Cemu.
EVENTS_BASE = (os.environ.get("MH3U_EVENTS_BASE", "").strip().rstrip("/")   # testing
               or f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/events")
EVENTS_CACHE_REL = os.path.join("portable", "mh3u_events_cache")
EVENTS_STATE_REL = os.path.join("portable", "mh3u_events_state.json")
CEMU_SETTINGS_REL = os.path.join("portable", "settings.xml")
PACKS_REL = os.path.join("portable", "graphicPacks")
STATUS_POLL_SECONDS = 60

# stock default Mii — cosmetic only, identical to the .bat's MIID / MIIN
DEFAULT_MII = ("010001100000d73e030034330100010001000100010001000100640065006600610075"
               "006c0074000000000000000100010001000100010001000106010001000100010001"
               "000100010001000100010001000100010001000100010001000100")
DEFAULT_MIINAME = "00640065006600610075006c00740000000000000000"  # "default" UTF-16LE

# the substring that marks a *valid online* account (vs a blank offline Cemu one)
ACCT_VALID_MARKER = "IsPasswordCacheEnabled=1"

# Paths (relative to bundle root) the updater must NEVER overwrite — user state.
# NB: `version.txt` is intentionally NOT here; it is rewritten LAST after success.
PROTECTED_PREFIXES = (
    SRVFILE_REL,                                                      # host IP the user typed
    LAUNCHER_SETTINGS_REL,                                            # official vs friend choice
    EVENTS_STATE_REL,                                                 # which quest slots are ours
    os.path.join("portable", "mlc01", "usr", "save"),                # account.dat + game saves
    os.path.join("portable", "mlc01", "usr", "title"),               # the user's game dump
    os.path.join("ChaCha", "data"),                                   # Cha-Cha's settings + saves
    os.path.join("ChaChaJP", "data"),                                 # Cha-Cha JP's
)


# ===========================================================================
# PURE LOGIC  (no tkinter, no network) — unit-testable via --selftest
# ===========================================================================

def _norm(p):
    """Normalise a zip-member / relative path to forward-slash, no leading slash."""
    return p.replace("\\", "/").lstrip("/")


def is_protected_path(rel_path):
    """True if `rel_path` (relative to bundle root) is user state the updater
    must never overwrite. Matches on path-segment boundaries so a sibling like
    `portable/mlc01/usr/savedata` is NOT falsely protected by `.../save`."""
    rel = _norm(rel_path)
    for prot in PROTECTED_PREFIXES:
        prot_n = _norm(prot)
        if rel == prot_n or rel.startswith(prot_n + "/"):
            return True
    return False


def plan_overwrite(zip_members):
    """Given the member list of an update zip, return the subset that should be
    written (i.e. everything that is NOT a directory entry and NOT protected).
    Pure — takes/returns plain strings so it is trivially testable."""
    out = []
    for m in zip_members:
        if m.endswith("/"):
            continue                       # directory entry
        if is_protected_path(m):
            continue                       # user state — never touch
        out.append(m)
    return out


def make_pid():
    """Random NEX PID matching the .bat's :randpid — 8 hex chars, high nibble
    4/5/6 -> range 0x40000000-0x6fffffff. Returns (pid_int, pid_hex_str)."""
    hi = secrets.choice("456")
    rest = "".join(secrets.choice("0123456789abcdef") for _ in range(7))
    hx = hi + rest
    return int(hx, 16), hx


def account_dat_text(pid_hex, tib=None, uuid=None, apc=None):
    """Build the exact account.dat body the .bat writes, given a lowercase 8-hex
    PID string. Random TransferableIdBase/Uuid/AccountPasswordCache unless pinned
    (pinning is only for the selftest). LF line endings, trailing newline —
    byte-identical to `>>` echo output run through normal Windows text.

    AccountId = CemuMH3U<last 4 of PID> (the .bat uses `%PID:~-4%`)."""
    tib = tib if tib is not None else secrets.token_hex(8)     # 16 hex
    uuid = uuid if uuid is not None else secrets.token_hex(16)  # 32 hex
    apc = apc if apc is not None else secrets.token_hex(32)     # 64 hex
    last4 = pid_hex[-4:]
    lines = [
        "AccountInstance_20120705",
        "PersistentId=80000001",
        f"TransferableIdBase={tib}",
        f"Uuid={uuid}",
        f"MiiData={DEFAULT_MII}",
        f"MiiName={DEFAULT_MIINAME}",
        f"AccountId=CemuMH3U{last4}",
        "BirthYear=0",
        "BirthMonth=0",
        "BirthDay=0",
        "Gender=0",
        "EmailAddress=",
        "Country=0",
        "SimpleAddressId=0",
        f"PrincipalId={pid_hex}",
        "IsPasswordCacheEnabled=1",
        f"AccountPasswordCache={apc}",
    ]
    return "\n".join(lines) + "\n"


def account_needs_mint(acct_path):
    """Return 'new' (missing), 'repair' (exists but blank offline account — no
    valid-online marker), or None (valid, leave alone). Mirrors the .bat's
    findstr /c: substring test — a substring test, NOT whole-line, so LF-only
    files (make_account.py output) still match."""
    p = Path(acct_path)
    if not p.exists():
        return "new"
    try:
        text = p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return "repair"
    if ACCT_VALID_MARKER in text:
        return None
    return "repair"


def write_account(act_dir, pid_hex=None):
    """Mint a fresh account.dat into `act_dir`. Returns (path, pid_int, pid_hex).
    Does NOT do the repair-backup move — the caller handles that so the pure
    write stays reusable."""
    if pid_hex is None:
        _, pid_hex = make_pid()
    pid_int = int(pid_hex, 16)
    os.makedirs(act_dir, exist_ok=True)
    path = os.path.join(act_dir, "account.dat")
    with open(path, "w", newline="\n", encoding="utf-8") as f:
        f.write(account_dat_text(pid_hex))
    return path, pid_int, pid_hex


def read_host_ip(srvfile_path):
    """Read the persisted host IP; return "" if unset or still the placeholder."""
    p = Path(srvfile_path)
    if not p.exists():
        return ""
    val = p.read_text(encoding="utf-8", errors="replace").splitlines()
    val = val[0].strip() if val else ""
    if not val or val == PLACEHOLDER:
        return ""
    return val


def write_host_ip(srvfile_path, ip):
    """Persist the host IP one-per-line, LF, matching the .bat's `> file echo`."""
    p = Path(srvfile_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", newline="\n", encoding="utf-8") as f:
        f.write(f"{ip.strip()}\n")


_VER_NUM_RE = re.compile(r"\d+")


def _ver_key(tag):
    """Numeric tuple key for a version string like 'v0.1.10-beta' -> (0,1,10).
    Non-numeric suffixes (-beta) are dropped for the *ordering* compare. Empty /
    unknown -> None (so it never wins a 'newer' check)."""
    if not tag:
        return None
    t = tag.strip()
    if t.lower() in ("unknown", "unknown version", ""):
        return None
    nums = _VER_NUM_RE.findall(t)
    if not nums:
        return None
    return tuple(int(n) for n in nums)


def is_newer(remote_tag, local_tag):
    """True if `remote_tag` is a strictly newer release than `local_tag`.

    * Numeric-part comparison so v0.1.10-beta > v0.1.7-beta (string compare would
      wrongly say '10' < '7').
    * Unknown / missing local version -> treat remote as newer (offer update)
      ONLY if remote parses; a dev/local build that doesn't parse never downgrades.
    * If tags are numerically equal, fall back to raw string inequality so a
      genuinely different tag (rebuild) can still be flagged — but equal strings
      are never 'newer'."""
    rk = _ver_key(remote_tag)
    if rk is None:
        return False                        # can't parse remote — never claim newer
    lk = _ver_key(local_tag)
    if lk is None:
        return True                         # unknown local, valid remote -> offer it
    # pad to equal length for tuple compare
    n = max(len(rk), len(lk))
    rk_p = rk + (0,) * (n - len(rk))
    lk_p = lk + (0,) * (n - len(lk))
    if rk_p > lk_p:
        return True
    if rk_p < lk_p:
        return False
    return False                            # numerically equal -> not newer


def read_version(bundle_root):
    """Read version.txt next to the launcher; 'unknown' if missing/empty."""
    p = Path(bundle_root) / VERSION_FILE
    if not p.exists():
        return "unknown"
    v = p.read_text(encoding="utf-8", errors="replace").strip()
    return v or "unknown"


def write_version(bundle_root, tag):
    """Rewrite version.txt LAST after a successful update."""
    p = Path(bundle_root) / VERSION_FILE
    with open(p, "w", newline="\n", encoding="utf-8") as f:
        f.write(f"{tag.strip()}\n")


def parse_latest_release(api_json_bytes):
    """Parse the GitHub latest-release JSON into (tag, {asset_name: url}).
    Pure — takes the raw bytes so it is testable without network."""
    data = json.loads(api_json_bytes)
    tag = data.get("tag_name", "")
    assets = {}
    for a in data.get("assets", []):
        name = a.get("name")
        url = a.get("browser_download_url")
        if name and url:
            assets[name] = url
    return tag, assets


# ---------------------------------------------------------------------------
# Official servers (servers.json) and the Join choice
# ---------------------------------------------------------------------------

_HOST_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9.-]{0,251}[A-Za-z0-9])?$")
_IPV4_RE = re.compile(r"^\d{1,3}(?:\.\d{1,3}){3}$")
EMPTY_SERVERS = {"news": "", "servers": []}


def parse_servers(raw):
    """servers.json (bytes or str) -> {"news": str, "servers": [{id, name, host,
    status_port}]}. Entries without an id or a plain host name / IPv4 are dropped (the
    host is used to build a URL, so nothing else gets through). Not JSON -> ValueError."""
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("servers.json is not a JSON object")
    servers, seen = [], set()
    for s in data.get("servers") or []:
        if not isinstance(s, dict):
            continue
        sid = str(s.get("id") or "").strip()
        host = str(s.get("host") or "").strip()
        if not sid or sid in seen or not _HOST_RE.match(host):
            continue
        seen.add(sid)
        try:
            port = int(s.get("status_port") or 0)
        except (TypeError, ValueError):
            port = 0
        servers.append({
            "id": sid,
            "name": str(s.get("name") or host).strip(),
            "host": host,
            "status_port": port if 0 < port < 65536 else 0,
        })
    news = data.get("news")
    return {"news": news.strip() if isinstance(news, str) else "", "servers": servers}


def load_servers(root, fetch=True, timeout=8):
    """The official server list: fetched live (and cached), else the cached copy, else
    none. Returns (data, source) with source "live", "cache" or "none"."""
    cache = Path(root) / SERVERS_CACHE_REL
    if fetch:
        try:
            req = urllib.request.Request(SERVERS_URL, headers={
                "User-Agent": "MH3U-Revival-Launcher", "Cache-Control": "no-cache"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read(256 * 1024)
            data = parse_servers(raw)
            try:
                cache.parent.mkdir(parents=True, exist_ok=True)
                cache.write_bytes(raw)
            except OSError:
                pass
            return data, "live"
        except Exception:
            pass
    try:
        return parse_servers(cache.read_bytes()), "cache"
    except Exception:
        return dict(EMPTY_SERVERS), "none"


def resolve_host(host):
    """A server's host name -> IPv4 string (an IPv4 is returned as is). Cemu's
    mh3u_server.txt takes an IP, so the launcher looks the name up at every launch and a
    moved server needs no change on the player's side. Raises OSError on failure."""
    import socket
    host = host.strip()
    if _IPV4_RE.match(host):
        return host
    infos = socket.getaddrinfo(host, None, socket.AF_INET, socket.SOCK_DGRAM)
    if not infos:
        raise OSError(f"no IPv4 address for {host}")
    return infos[0][4][0]


def fetch_status(host, port, timeout=4):
    """GET the server's status page (status_http.py) -> dict."""
    req = urllib.request.Request(f"http://{host}:{port}/status",
                                 headers={"User-Agent": "MH3U-Revival-Launcher"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read(64 * 1024))
    if not isinstance(data, dict):
        raise ValueError("status is not a JSON object")
    return data


NATCHECK_PORT = 10025


def natcheck_probe(ip, port=NATCHECK_PORT, timeout=2.0, tries=3):
    """Ask the server's NAT-check responder (natcheck.py) "what's my address?" over UDP,
    the first thing the game does online. Returns (True, "a.b.c.d:port" as the server
    sees us) or (False, reason). Same packet as tests/extkit/check_natcheck.py."""
    import socket
    import struct
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    reason = "no answer"
    try:
        for _ in range(tries):
            try:
                s.sendto(struct.pack(">IIII", 0x65, 0, 0, 0), (ip, port))
                data, _addr = s.recvfrom(64)
            except socket.timeout:
                continue
            except ConnectionResetError:
                # Windows reports an ICMP "port unreachable" this way: the machine is
                # there, but nothing listens on that port.
                reason = "port closed (the server isn't running)"
                continue
            except OSError as e:
                return False, str(e)
            if len(data) >= 16:
                _t, seen_port, seen_ip, _srv = struct.unpack(">IIII", data[:16])
                return True, f"{socket.inet_ntoa(struct.pack('>I', seen_ip))}:{seen_port}"
            reason = f"unexpected {len(data)}-byte reply"
    finally:
        s.close()
    return False, reason


def format_status(snap):
    """Status dict -> one short line, e.g. "12 hunters online · 3 rooms"."""
    try:
        p = int(snap.get("players", 0))
        r = int(snap.get("rooms", 0))
    except (TypeError, ValueError):
        return T("status unreadable")
    hunters = T("1 hunter") if p == 1 else T("{n} hunters", n=p)
    rooms = T("1 room") if r == 1 else T("{n} rooms", n=r)
    return T("{hunters} online · {rooms}", hunters=hunters, rooms=rooms)


# ---------------------------------------------------------------------------
# Official event quests
#
# The save folder holds four quest "packs" (quest1..quest4, 20 slots each). Tested in game
# (US): the Event Quests list reads quest1, quest2 and quest3, in that order (quest4 is the
# Arena's Challenge list), and from each it reads only as many slots from slot 0 as the pack
# has quests in it, so a gap hides the last quests. Every save file's header holds a hash of
# its own file name, and the game skips a file whose hash belongs to another name: a quest1
# copied to quest2 by hand is never read. The launcher puts the event quests into free
# slots of quest3, then quest1, then quest2, never into such a copy, closes up any pack it
# changes, and remembers a fingerprint of every slot it wrote. It only ever changes or
# clears a slot that still matches that fingerprint (closing up gaps may move a player's
# quest to an earlier slot, unchanged). Each pack is backed up once (questN.revival_backup)
# before the launcher first changes it.
#
# The quest number sets the rank the game lists it under: 201xx low, 202xx high, 203xx G
# rank. The official ones use the top half of each block, clear of Capcom's own event
# quests (20102-20104, 20201-20210, 20302-20324).
# ---------------------------------------------------------------------------
EVENT_NO_RANGES = ((20150, 20199), (20250, 20299), (20350, 20399))   # low, high, G rank


def event_number_ok(no):
    return any(lo <= no <= hi for lo, hi in EVENT_NO_RANGES)


EVENT_NO_TEXT = ", ".join(f"{lo}-{hi}" for lo, hi in EVENT_NO_RANGES)
EVENT_PACKS = ("quest3", "quest1", "quest2")    # the packs the Event Quests list reads, fill order
CHALLENGE_PACK = "quest4"                       # the Arena's Challenge Quests list reads it
SAVE_PACKS = ("quest1", "quest2", "quest3", "quest4")
CHALLENGE_NOS = tuple(range(61000, 61010))      # the only numbers that list lists (fixed in code)


def target_packs(no):
    """The packs a quest numbered `no` has to be in for the game to list it."""
    return (CHALLENGE_PACK,) if no in CHALLENGE_NOS else EVENT_PACKS
EVENT_TITLES = ("10118300", "10117200")          # US, EU (the JP game: install_jp_event_quests)
PACK_HEADER, PACK_SLOT, PACK_DATA, PACK_NAME, PACK_SLOTS = 0x28, 0x2010, 0x2000, 16, 20
PACK_NAME_HASH = 0x14                           # header offset of the file-name hash


def pack_hash(name):
    """The name hash a save file's header holds (JAMCRC of its own file name)."""
    return zlib.crc32(name.encode("ascii")) ^ 0xFFFFFFFF


def pack_copied_from(name, data):
    """The pack this one is a renamed copy of (its header names another quest pack, so the
    game skips it), or None."""
    h = int.from_bytes(data[PACK_NAME_HASH:PACK_NAME_HASH + 4], "big")
    if h == pack_hash(name):
        return None
    return next((n for n in SAVE_PACKS if n != name and pack_hash(n) == h), None)


def quest_record_no(rec):
    """Quest number of a QTDS quest record, or None if it isn't one we can read."""
    try:
        if rec[:4] != b"QTDS" or int.from_bytes(rec[4:8], "little") != 5:
            return None
        pos = 8
        for _ in range(5):                       # the quest name, in 5 languages
            pos += 4 + int.from_bytes(rec[pos:pos + 4], "little")
        if pos + 2 > len(rec):
            return None
        return int.from_bytes(rec[pos:pos + 2], "little")
    except (TypeError, IndexError):
        return None


def parse_events(raw):
    """events.json -> [{"file", "sha256"}]. Entries that aren't a plain q_NNNNN.quest
    file name with a sha256 are dropped."""
    data = json.loads(raw)
    out = []
    for q in data.get("quests", []) if isinstance(data, dict) else []:
        if not isinstance(q, dict):
            continue
        f, h = q.get("file"), q.get("sha256")
        if (isinstance(f, str) and re.fullmatch(r"q_\d{5}\.quest", f)
                and isinstance(h, str) and re.fullmatch(r"[0-9a-f]{64}", h.lower())):
            out.append({"file": f, "sha256": h.lower()})
    return out


def check_event_record(name, rec, sha256):
    """The record if it's a valid official event quest matching its listed hash, else
    raise ValueError saying why."""
    if hashlib.sha256(rec).hexdigest() != sha256:
        raise ValueError(T("{name}: checksum doesn't match the list", name=name))
    no = quest_record_no(rec)
    if no is None:
        raise ValueError(T("{name}: not a quest file", name=name))
    if not event_number_ok(no) or name != f"q_{no:05d}.quest":
        raise ValueError(T("{name}: quest number {no} is outside {range}",
                           name=name, no=no, range=EVENT_NO_TEXT))
    body = rec.rstrip(b"\0")
    if len(body) > PACK_DATA:
        raise ValueError(T("{name}: too big for a quest slot", name=name))
    return body


def load_event_quests(root, fetch=True, timeout=8, log=print):
    """{quest number: record} for the official event quests: downloaded (and cached), or
    the cached copies when offline. None if there is no list at all yet."""
    cache = Path(root) / EVENTS_CACHE_REL
    listing = None
    if fetch:
        try:
            req = urllib.request.Request(EVENTS_BASE + "/events.json", headers={
                "User-Agent": "MH3U-Revival-Launcher", "Cache-Control": "no-cache"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read(256 * 1024)
            listing = parse_events(raw)
            cache.mkdir(parents=True, exist_ok=True)
            (cache / "events.json").write_bytes(raw)
        except Exception as e:
            log(T("[Events] Couldn't get the event quest list ({err}); using the saved copy.", err=e))
    if listing is None:
        try:
            listing = parse_events((cache / "events.json").read_bytes())
        except (OSError, ValueError):
            return None
    quests = {}
    for q in listing:
        path = cache / q["file"]
        rec = path.read_bytes() if path.exists() else b""
        if hashlib.sha256(rec).hexdigest() != q["sha256"] and fetch:
            try:
                with urllib.request.urlopen(EVENTS_BASE + "/" + q["file"], timeout=timeout) as r:
                    rec = r.read(PACK_DATA + 1)
            except Exception as e:
                log(T("[Events] Couldn't download {file} ({err}).", file=q["file"], err=e))
                continue
        try:
            body = check_event_record(q["file"], rec, q["sha256"])
        except ValueError as e:
            log(T("[Events] Skipped {err}.", err=e))
            continue
        path.write_bytes(rec)
        quests[quest_record_no(body)] = body
    return quests


def event_save_dirs(root):
    """Save folders (US/EU) whose event quest packs exist; the game creates them. Only
    Cemu's own account folders (8 hex digits, e.g. 80000001): a copy someone made next
    to it ("80000001_BACKUP") is left alone."""
    base = Path(root) / "portable" / "mlc01" / "usr" / "save" / "00050000"
    out = []
    for title in EVENT_TITLES:
        users = base / title / "user"
        if users.is_dir():
            out += [d for d in sorted(users.iterdir())
                    if d.is_dir() and re.fullmatch(r"[0-9a-fA-F]{8}", d.name)
                    and all((d / p).is_file() for p in ("quest1", "quest3"))]
    chacha = Path(root) / CHACHA_SAVE_REL          # Cha-Cha (US or EU game) keeps one save
    if all((chacha / p).is_file() for p in ("quest1", "quest3")):
        out.append(chacha)
    return out


def save_is_chacha(root, save):
    return os.path.normcase(str(Path(save))) == os.path.normcase(str(Path(root) / CHACHA_SAVE_REL))


def _slot(pack, i):
    o = PACK_HEADER + i * PACK_SLOT
    return pack[o:o + PACK_SLOT]


def _slot_record(rec, no):
    name = f"q_{no:05d}.quest".encode("ascii")
    return rec + bytes(PACK_DATA - len(rec)) + name + bytes(PACK_NAME - len(name))


def _has_gap(pack):
    """True if an empty slot comes before a used one."""
    used = [bool(any(_slot(pack, i))) for i in range(PACK_SLOTS)]
    return any(not u and any(used[i + 1:]) for i, u in enumerate(used))


def _compact(pack):
    """Move the used slots of a pack (bytearray) to the front, in order. The game counts the
    used slots and reads only that many from slot 0, so a gap hides the last quests.
    Returns {old index: new index}."""
    used = [i for i in range(PACK_SLOTS) if any(_slot(pack, i))]
    slots = [bytes(_slot(pack, i)) for i in used]
    pack[PACK_HEADER:PACK_HEADER + PACK_SLOTS * PACK_SLOT] = bytes(PACK_SLOTS * PACK_SLOT)
    for new, s in enumerate(slots):
        o = PACK_HEADER + new * PACK_SLOT
        pack[o:o + PACK_SLOT] = s
    return {old: new for new, old in enumerate(used)}


def sync_event_packs(save_dir, quests, owned, keep=()):
    """Bring one save folder's packs in line with `quests` ({number: record}).
    `owned` ({"quest3/0": {"no", "sha256"}}) says which slots the launcher wrote; it's
    updated in place. Our slots holding a number in `keep` but not in `quests` stay as
    they are (their source couldn't be read this time). A pack that is a renamed copy of
    another (the game skips it) gets no quests, and ours found in it move to a pack the game
    reads. Every pack we change is closed up so it has no gaps. Returns (added, updated,
    removed, notes)."""
    save_dir = Path(save_dir)
    packs = {}
    for name in EVENT_PACKS + (CHALLENGE_PACK,):
        path = save_dir / name
        if not path.is_file():
            continue
        data = bytearray(path.read_bytes())
        if len(data) < PACK_HEADER + PACK_SLOTS * PACK_SLOT:
            return 0, 0, 0, [T("{name} looks damaged; left alone", name=name)]
        packs[name] = data
    before = {name: bytes(data) for name, data in packs.items()}
    notes = []
    skipped = {}                                     # renamed copies: the game never reads them
    for name, data in packs.items():
        src = pack_copied_from(name, data)
        if src:
            skipped[name] = src
            notes.append(T("{name} is a renamed copy of {other}, so the game skips it; "
                           "the launcher puts no quests there", name=name, other=src))
    added = updated = removed = 0
    # Forget slots that no longer hold exactly what we wrote (the player changed them). A
    # quest that only moved (Quest Studio closes gaps and has "Move to") is found again by
    # its fingerprint.
    sums = {f"{n}/{i}": hashlib.sha256(_slot(packs[n], i)).hexdigest()
            for n in packs for i in range(PACK_SLOTS)}
    for key, info in list(owned.items()):
        if sums.get(key) == info.get("sha256"):
            continue
        del owned[key]
        moved = next((k for k, s in sums.items() if s == info.get("sha256") and k not in owned
                      and any(_slot(packs[k.partition("/")[0]], int(k.partition("/")[2])))), None)
        if moved:
            owned[moved] = info
    placed, moving = set(), set()
    for key, info in list(owned.items()):
        name, _, idx = key.partition("/")
        o = PACK_HEADER + int(idx) * PACK_SLOT
        no = info.get("no")
        if name in skipped:                           # never shown there: move it
            rec = bytes(packs[name][o:o + PACK_DATA]).rstrip(b"\0")
            packs[name][o:o + PACK_SLOT] = bytes(PACK_SLOT)
            del owned[key]
            if no not in quests and no in keep:      # source unreadable: move our copy
                quests = dict(quests)
                quests[no] = rec
            if no in quests:
                moving.add(no)
            continue
        if no not in quests and no in keep and no not in placed:
            placed.add(no)
            continue
        if no not in quests or no in placed:          # event over (or a duplicate)
            packs[name][o:o + PACK_SLOT] = bytes(PACK_SLOT)
            del owned[key]
            removed += 1
            continue
        new = _slot_record(quests[no], no)
        if bytes(packs[name][o:o + PACK_SLOT]) != new:
            packs[name][o:o + PACK_SLOT] = new
            info["sha256"] = hashlib.sha256(new).hexdigest()
            updated += 1
        placed.add(no)
    # Quest numbers the player already has where the game shows them (not ours), per pack.
    theirs = {}
    for name in EVENT_PACKS + (CHALLENGE_PACK,):
        theirs[name] = set()
        if name not in packs or name in skipped:
            continue
        for i in range(PACK_SLOTS):
            key = f"{name}/{i}"
            if key not in owned and _slot(packs[name], i)[:4] == b"QTDS":
                theirs[name].add(quest_record_no(_slot(packs[name], i)))
    for no in sorted(set(quests) - placed):
        if any(no in theirs[p] for p in target_packs(no)):
            if no not in GAME_EVENT_NOS + CHALLENGE_NOS:   # Capcom's: many have the old downloads
                notes.append(T("quest {no} is already in your packs (not added by the launcher); "
                               "left alone", no=no))
            continue
        free = next(((n, i) for n in target_packs(no) if n in packs and n not in skipped
                     for i in range(PACK_SLOTS)
                     if f"{n}/{i}" not in owned and not any(_slot(packs[n], i))), None)
        if free is None:
            notes.append(T("no free event quest slot for quest {no}", no=no))
            continue
        name, i = free
        new = _slot_record(quests[no], no)
        o = PACK_HEADER + i * PACK_SLOT
        packs[name][o:o + PACK_SLOT] = new
        owned[f"{name}/{i}"] = {"no": no, "sha256": hashlib.sha256(new).hexdigest()}
        if no in moving:
            updated += 1
        else:
            added += 1
    # Close up the gaps in every pack we changed or that holds one of our quests behind a gap.
    for name in packs:
        if name in skipped:
            continue
        ours = any(k.partition("/")[0] == name for k in owned)
        if _has_gap(packs[name]) and (bytes(packs[name]) != before[name] or ours):
            moves = _compact(packs[name])
            mine = {k: owned.pop(k) for k in [k for k in owned if k.partition("/")[0] == name]}
            for key, info in mine.items():
                owned[f"{name}/{moves[int(key.partition('/')[2])]}"] = info
    for name in packs:
        path = save_dir / name
        if bytes(packs[name]) == before[name]:
            continue
        bak = save_dir / (name + ".revival_backup")
        if not bak.exists():
            shutil.copy2(path, bak)
        tmp = save_dir / (name + ".revival_tmp")
        tmp.write_bytes(bytes(packs[name]))
        os.replace(tmp, path)
    return added, updated, removed, notes


# ---------------------------------------------------------------------------
# Capcom's event quests, from the player's own game
#
# The US and EU games carry Capcom's old downloadable quests in
# content/nativeCafe/quest/us (and /eu, identical) but never list them: players had to
# download them. That download (Capcom's server, now the goshawk replacement servers) was
# exactly these 28 event quests plus the 10 Challenge Quests (61000-61009). The launcher
# copies all 38 from the player's own game into the save (event quests into the event packs,
# Challenge Quests into quest4), beside the official ones, so nothing from the game is
# redistributed. The nine collab quests are left out (their Western copies are placeholders
# named DUMMY). The Japanese game already lists all of its event quests.
# ---------------------------------------------------------------------------
GAME_EVENT_NOS = (20102, 20103, 20104,                                          # low rank
                  20201, 20202, 20203, 20205, 20209, 20210,                     # high rank
                  20302, 20303, 20306, 20307, 20309, 20310, 20311, 20312, 20314,
                  20315, 20316, 20317, 20318, 20319, 20320, 20321, 20322, 20323, 20324)  # G
WEST_GAME_TITLES = ("10118300", "10117200")       # US, EU


def settings_entries(text, tag):
    """The <Entry> values inside <tag> of Cemu's settings.xml text."""
    m = re.search(r"<%s>(.*?)</%s>" % (tag, tag), text, re.S)
    if not m:
        return []
    return [html.unescape(e.strip()) for e in re.findall(r"<Entry>(.*?)</Entry>", m.group(1), re.S)]


def find_west_game(root):
    """The quest folder of a US or EU game this bundle's Cemu or Cha-Cha knows about, or
    None. Looks in Cemu's own mlc01, then the recently launched games, then the Game Paths
    (two folders deep), then Cha-Cha's game folders. Only unpacked games count (code/
    content/meta folders, not .wua/.wud files)."""
    for c in _cemu_game_candidates(root) + chacha_game_folders(root):
        if str(c).lower().endswith(".wua"):
            continue
        qdir = Path(c) / "content" / "nativeCafe" / "quest"
        tid, _ = meta_title(c)
        if tid and tid[:8] == "00050000" and tid[8:] in WEST_GAME_TITLES and qdir.is_dir():
            return qdir
    return None


def chacha_game_folders(root):
    """Cha-Cha's game folders: its config.ini game lines and "game" folders, each with the
    folders inside it (one "game" folder may hold the game and its update)."""
    root = Path(root)
    tops = [root / CHACHA_DIR / "game", root / CHACHA_DATA_REL / "game"]
    try:
        tops += [Path(v) for v in chacha_game_lines(
            (root / CHACHA_CONFIG_REL).read_text(encoding="utf-8", errors="replace"))]
    except OSError:
        pass
    out = []
    for t in tops:
        if not t.is_dir():
            continue
        out.append(t)
        try:
            out += [e for e in sorted(t.iterdir()) if e.is_dir()][:50]
        except OSError:
            pass
    return out


def game_event_quests(qdir):
    """{number: record} of the GAME_EVENT_NOS and CHALLENGE_NOS quests in a game's quest
    folder ({} if None). A file that isn't that quest, or is a DUMMY placeholder, is skipped."""
    out = {}
    if qdir is None:
        return out
    for no in GAME_EVENT_NOS + CHALLENGE_NOS:
        for sub in ("us", "eu"):
            try:
                rec = (Path(qdir) / sub / f"q_{no:05d}.quest").read_bytes()
            except OSError:
                continue
            n = int.from_bytes(rec[8:12], "little") if len(rec) >= 12 else 0
            if (quest_record_no(rec) == no and len(rec) <= PACK_DATA
                    and not rec[12:12 + n].upper().startswith(b"DUMMY")):
                out[no] = rec
                break
    return out


# ---------------------------------------------------------------------------
# Event quests for the Japanese game
#
# The JP game never reads the save's quest packs: it loads every quest once at boot, from
# the list in its own quest00.arc. The event quest fix pack's JP group makes it also load
# a second list, quest\revival, which the game reads as loose files from the pack's
# content folder: nativeCafe/quest/revival.list, then q_NNNNN.quest for each number. The
# quests there are ours, in the JP layout (one string per text field instead of five, so
# English). The US/EU games never ask for these files.
# ---------------------------------------------------------------------------
EVENT_FIX_PACK = "MH3U_EventQuestFix"
JP_EVENT_REL = os.path.join(PACKS_REL, EVENT_FIX_PACK, "content", "nativeCafe", "quest")
JP_EVENT_LIST = "revival.list"
JP_BUILTIN_COPIES = (20151,)    # Western copies of the JP game's own quests (20101 Sgt. Frog)


def jp_quest_record(rec):
    """A US/EU quest record (five strings per text field) in the JP layout: the first
    (English) string of each field, everything else as it is. ValueError if the record
    can't be read."""
    if rec[:4] != b"QTDS" or int.from_bytes(rec[4:8], "little") != 5:
        raise ValueError("not a quest record")
    out, pos = bytearray(rec[:8]), 8

    def text():
        nonlocal pos
        first = None
        for _ in range(5):
            n = int.from_bytes(rec[pos:pos + 4], "little")
            if pos + 4 + n > len(rec):
                raise ValueError("the record ends inside a text")
            if first is None:
                first = rec[pos + 4:pos + 4 + n]
            pos += 4 + n
        out.extend(len(first).to_bytes(4, "little") + first)

    def raw(k):
        nonlocal pos
        if pos + k > len(rec):
            raise ValueError("the record is cut short")
        out.extend(rec[pos:pos + k])
        pos += k

    # name, number, objective, u16, sub objective, u16, failure, 6 bytes, client, description
    text(); raw(2); text(); raw(2); text(); raw(2); text(); raw(6); text(); text()
    out.extend(rec[pos:])
    return bytes(out)


def quest_list_xfs(nos):
    """An rQuestList resource listing the quest numbers `nos`: MT Framework XFS, big-endian.
    Root rQuestList {mQuality = 2, No = {mAutoDelete = 1, mpArray = [{quest_no}, ...]}}."""
    classes = ((0x7284DAF5, ((b"mQuality", 6, 0x91, 8), (b"No", 1, 0, 8))),
               (0x71134D41, ((b"mAutoDelete", 3, 0, 2), (b"mpArray", 2, 0xA0, 8))),
               (0x6F7DB50A, ((b"quest_no", 6, 0, 8),)))
    # class table (offsets relative to 0x18), then the classes, then their field names
    defs_at = 4 * len(classes)
    names_at = defs_at + sum(8 + 0x28 * len(f) for _, f in classes)
    names, name_off = b"", {}
    for _, fields in classes:
        for f in fields:
            name_off[f[0]] = names_at + len(names)
            names += f[0] + b"\0"
    offs, defs = [], b""
    for h, fields in classes:
        offs.append(defs_at + len(defs))
        defs += struct.pack(">IHH", h, len(fields) << 1, 0)
        for name, typ, attr, size in fields:
            defs += struct.pack(">IBBH", name_off[name], typ, attr, size) + bytes(0x20)
    table = b"".join(struct.pack(">I", o) for o in offs) + defs + names
    table += bytes(-len(table) % 4)
    head = struct.pack(">4sHHIIII", b"\0SFX", 0x0F, 1, 2 + len(nos), 0, len(classes), len(table))
    # objects: u16 0x8000|class, u16 id, u32 size (from itself to the object's end), then per
    # field a u32 count and the values
    data = (struct.pack(">HHI", 0x8000, 0, 0) + struct.pack(">III", 1, 2, 1)
            + struct.pack(">HHI", 0x8001, 1, 0) + struct.pack(">IBI", 1, 1, len(nos))
            + b"".join(struct.pack(">HHIII", 0x8002, 2 + i, 0x0C, 1, no)
                       for i, no in enumerate(nos)))
    out = bytearray(head + table + data)
    root = len(head) + len(table)
    for size_at in (root + 4, root + 0x18):          # the root object and the "No" object
        struct.pack_into(">I", out, size_at, len(out) - size_at)
    return bytes(out)


def install_jp_event_quests(root, official, log=print):
    """Write the official event quests for the Japanese game into the event quest fix pack
    (see above; write_jp_event_quests). Returns how many are in place, or None if the pack
    isn't in this bundle."""
    if not (Path(root) / PACKS_REL / EVENT_FIX_PACK / "rules.txt").is_file():
        return None
    return write_jp_event_quests(Path(root) / JP_EVENT_REL, official, log)


def write_jp_event_quests(qdir, official, log=print):
    """The official event quests for the Japanese game as files in `qdir` (a content layer's
    nativeCafe/quest: the event quest fix pack's on Cemu, Cha-Cha JP's data/mods/content),
    except copies of quests it already has; files for quests no longer listed are removed.
    Returns how many are in place."""
    qdir = Path(qdir)
    files = {}
    for no in sorted(official):
        if no in JP_BUILTIN_COPIES:
            continue
        name = f"q_{no:05d}.quest"
        try:
            files[name] = jp_quest_record(official[no])
        except ValueError as e:
            log(T("[Events] Skipped {err}.", err=f"{name}: {e}"))
    nos = sorted(int(n[2:7]) for n in files)
    files[JP_EVENT_LIST] = quest_list_xfs(nos)
    qdir.mkdir(parents=True, exist_ok=True)
    changed = False
    for name, data in files.items():
        path = qdir / name
        try:
            same = path.read_bytes() == data
        except OSError:
            same = False
        if not same:
            path.write_bytes(data)
            changed = True
    for path in qdir.glob("q_*.quest"):
        if re.fullmatch(r"q_\d{5}\.quest", path.name) and path.name not in files:
            path.unlink()
            changed = True
    if changed:
        log(T("[Events] Event quests for the Japanese game: {n} ready.", n=len(nos)))
    return len(nos)


# ---------------------------------------------------------------------------
# Graphic packs the launcher keeps switched on
#
# The bundle ships these in portable/graphicPacks. Before starting Cemu the launcher makes
# sure each is enabled in Cemu's settings.xml (an update replaces that file, and a player
# may untick the pack in Cemu). MH3U_EventQuestFix: without it the Japanese and US/EU games
# crash on each other's event quests, and it only protects the player who has it.
# ---------------------------------------------------------------------------
ALWAYS_ON_PACKS = ("MH3U_EventQuestFix",)


def enable_pack_entry(text, pack):
    """Cemu settings.xml text with graphicPacks/<pack>/rules.txt switched on (the same text
    if it already is), or None if there is no place to put it."""
    name = f"graphicPacks/{pack}/rules.txt"
    m = re.search(r'<Entry\s+filename="%s"([^>]*?)(/?)>' % re.escape(name), text, re.I)
    if m:                                         # listed: drop a disabled="true"
        attrs = re.sub(r'\s+disabled="[^"]*"', "", m.group(1))
        return text[:m.start()] + f'<Entry filename="{name}"{attrs}{m.group(2)}>' + text[m.end():]
    return _add_child(text, "GraphicPack", f'<Entry filename="{name}"/>')


def _add_child(text, section, child):
    """Cemu settings.xml text with the element `child` added at the end of <section> (made
    if there is none), or None if the text has no place for it."""
    nl = "\r\n" if "\r\n" in text else "\n"
    child = re.sub(r"\r?\n", nl, child)
    m = re.search(r"([ \t]*)<%s\s*/>" % section, text)
    if m:                                         # an empty section
        ind = m.group(1)
        return (text[:m.start()] + f"{ind}<{section}>{nl}{ind}    {child}{nl}"
                f"{ind}</{section}>" + text[m.end():])
    m = re.search(r"\r?\n([ \t]*)</%s>" % section, text)
    if m:
        ind = m.group(1)
        return text[:m.start()] + f"{nl}{ind}    {child}" + text[m.start():]
    m = re.search(r"\r?\n</content>", text)
    if m:                                         # no section at all
        return (text[:m.start()] + f"{nl}    <{section}>{nl}        {child}{nl}    </{section}>"
                + text[m.start():])
    return None


def _services(text):
    """{PersistentId: <SelectedService .../> element} in Cemu settings.xml text: each
    account's network service (Service="1" = Nintendo, what the online gate needs)."""
    m = re.search(r"<AccountService>(.*?)</AccountService>", text, re.S)
    if not m:
        return {}
    return {e.group(1): e.group(0)
            for e in re.finditer(r'<SelectedService\s+PersistentId="(\d+)"[^>]*/>', m.group(1))}


def pack_entries(text):
    """{graphic pack file name, lower case with /: its whole <Entry> element} in the
    <GraphicPack> section of Cemu settings.xml text."""
    m = re.search(r"<GraphicPack>(.*?)</GraphicPack>", text, re.S)
    if not m:
        return {}
    return {html.unescape(e.group(1)).replace("\\", "/").lower(): e.group(0)
            for e in re.finditer(r'<Entry\s+filename="([^"]*)"[^>]*?(?:/>|>.*?</Entry>)',
                                 m.group(1), re.S)}


def merge_cemu_settings(old, new):
    """What an update does with Cemu's settings.xml: the player's file `old` stays as it is
    (graphics, audio, game paths, custom textures, packs they switched on or off), plus each
    graphic pack the update's file `new` lists that `old` has never listed (a pack new in this
    update, switched on with the bundle's preset) and the update's network service for an
    account `old` has none for. None if `old` isn't a usable settings file (then the update's
    file is used as is)."""
    if not re.search(r"<content>.*</content>", old, re.S):
        return None
    have = pack_entries(old)
    out = old
    for key, entry in pack_entries(new).items():
        if key not in have:
            out = _add_child(out, "GraphicPack", entry) or out
    have = _services(old)
    for pid, entry in _services(new).items():
        if pid not in have:
            out = _add_child(out, "AccountService", entry) or out
    return out


def ensure_packs_enabled(root, log=print):
    """Switch on every ALWAYS_ON_PACKS pack that is in this bundle (not while Cemu is open:
    it writes settings.xml when it closes)."""
    root = Path(root)
    path = root / CEMU_SETTINGS_REL
    try:
        text = path.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return
    new = text
    for pack in ALWAYS_ON_PACKS:
        if (root / PACKS_REL / pack / "rules.txt").is_file():
            out = enable_pack_entry(new, pack)
            if out is not None and out != new:
                new = out
                log(T("[MH3U Online] Turned on the graphic pack {pack}.", pack=pack))
    if new != text:
        tmp = path.with_name(path.name + ".revival_tmp")
        tmp.write_bytes(new.encode("utf-8"))
        os.replace(tmp, path)


EVENT_FIX_ASM = os.path.join(PACKS_REL, EVENT_FIX_PACK, "patch_eventquest.asm")


def localize_event_fix(root, qdir, log=print):
    """Rebuild the event quest fix's name tables from the player's US/EU quest folder
    `qdir` (see eventfix_names.py). The bundle ships the pack with our nine names only;
    an update puts that copy back, and the next launch redoes this."""
    path = Path(root) / EVENT_FIX_ASM
    if qdir is None or eventfix_names is None or not path.is_file():
        return
    asm = path.read_bytes().decode("ascii")
    new = eventfix_names.localize(asm, qdir)
    if new != asm:
        tmp = path.with_name(path.name + ".revival_tmp")
        tmp.write_bytes(new.encode("ascii"))
        os.replace(tmp, path)
        log(T("[MH3U Online] Added the quest names from your game to the event quest fix."))


def prepare_packs(root, log=print):
    """Before Cemu starts: names into the event quest fix, then the always-on packs on.
    Skipped while Cemu is already open. Never blocks playing."""
    if is_running(CEMU_EXE):
        return
    try:
        localize_event_fix(root, find_west_game(root), log)
    except Exception as e:
        log(T("[MH3U Online] Couldn't add quest names to the event quest fix ({err}).", err=e))
    try:
        ensure_packs_enabled(root, log)
    except Exception as e:
        log(T("[MH3U Online] Couldn't turn on the graphic packs ({err}).", err=e))


def install_event_quests(root, log=print, fetch=True):
    """Put the official event quests (downloaded) and Capcom's event quests (from the
    player's own US/EU game) into every US/EU save in this bundle (Cemu's and Cha-Cha's),
    and the official ones into the event quest fix pack for the Japanese game. A save is
    left alone while its Cemu or Cha-Cha is open (the game would overwrite the packs)."""
    root = Path(root)
    cemu_open, chacha_open = is_running(CEMU_EXE), is_running(CHACHA_EXE)
    saves = []                        # none yet: the game creates the packs on its first save
    for save in event_save_dirs(root):
        if not save_is_chacha(root, save):
            if not cemu_open:
                saves.append(save)
        elif chacha_open:
            log(T("[Events] Cha-Cha is open; close it to update its event quests."))
        else:
            saves.append(save)
    if cemu_open:
        log(T("[Events] Cemu is open; close it to update the event quests."))
    jp = not cemu_open and (root / PACKS_REL / EVENT_FIX_PACK / "rules.txt").is_file()
    # Cha-Cha JP reads its files at save load: written even while it's open
    chacha_jp = chacha_installed(root, CHACHA_JP)
    if not saves and not jp and not chacha_jp:
        return
    official = load_event_quests(root, fetch=fetch, log=log)
    for target in ([root / JP_EVENT_REL] if jp else []) + ([root / CHACHA_JP.quest_rel]
                                                          if chacha_jp else []):
        if official is None:
            break
        try:
            write_jp_event_quests(target, official, log)
        except OSError as e:
            log(T("[Events] Couldn't write the event quests for the Japanese game ({err}).",
                  err=e))
    if not saves:
        return
    game = game_event_quests(find_west_game(root))
    if not game:
        log(T("[Events] Couldn't find your US/EU game's files, so Capcom's event quests "
              "weren't added this time."))
    if official is None and not game:
        return
    quests = dict(official or {})
    quests.update(game)
    state_path = root / EVENTS_STATE_REL
    try:
        state = json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        state = {}
    if not isinstance(state, dict):
        state = {}
    for save in saves:
        key = str(save.relative_to(root)).replace("\\", "/")
        owned = state.setdefault(key, {})
        keep = set()
        if official is None:        # no list yet: the official quests already in place stay
            keep |= {i.get("no") for i in owned.values() if isinstance(i.get("no"), int)
                     and event_number_ok(i["no"])}
        if not game:                # game not found this time: Capcom's quests stay
            keep |= set(GAME_EVENT_NOS + CHALLENGE_NOS)
        try:
            added, updated, removed, notes = sync_event_packs(save, quests, owned, keep)
        except OSError as e:
            log(T("[Events] Couldn't update the event quests in {key} ({err}).", key=key, err=e))
            continue
        for n in notes:
            log(T("[Events] Note: {note}.", note=n))
        if added or updated or removed:
            log(T("[Events] Event quests in save {save}: {added} added, {updated} updated, "
                  "{removed} removed ({n} installed).", save=save.name, added=added,
                  updated=updated, removed=removed, n=len(owned)))
    try:
        state_path.write_text(json.dumps(state, indent=1), encoding="utf-8")
    except OSError:
        pass


# ---------------------------------------------------------------------------
# Cha-Cha: BoyClinton's native PC port of the US game (it plays the European game too), with
# our online play added (source: CHACHA_SOURCE). An optional extra: the release's CHACHA_ZIP,
# unpacked into CHACHA_DIR
# next to the launcher the first time a player picks it, and kept up to date by the updater.
# It keeps everything of the player's in CHACHA_DIR/data (its portable.txt says so):
# settings (config.ini), saves, its online id (mh3u_account.txt), caches.
# ---------------------------------------------------------------------------
CHACHA_DIR = "ChaCha"
CHACHA_EXE = "Cha-Cha.exe"
CHACHA_ZIP = "MH3U_ChaCha.zip"
CHACHA_SOURCE = "https://github.com/Matt-Wood-23/Cha-Cha-MH3U-Revival"
CHACHA_DATA_REL = os.path.join(CHACHA_DIR, "data")
CHACHA_SRVFILE_REL = os.path.join(CHACHA_DATA_REL, "mh3u_server.txt")
CHACHA_CONFIG_REL = os.path.join(CHACHA_DATA_REL, "config.ini")
CHACHA_SAVE_REL = os.path.join(CHACHA_DATA_REL, "save", "80000001")
CHACHA_LOG_REL = os.path.join(CHACHA_DATA_REL, "log.txt")
CHACHA_ASSET_REL = os.path.join(CHACHA_DIR, "revival_asset.txt")   # which CHACHA_ZIP is in place
US_GAME_TITLE, US_UPDATE_TITLE = "0005000010118300", "0005000e10118300"
EU_GAME_TITLE, EU_UPDATE_TITLE = "0005000010117200", "0005000e10117200"
# The games Cha-Cha plays, the US one first: it runs the European game on the US code (its
# data is turned into the US data when it loads), so both play the same and share saves.
CHACHA_GAMES = {"us": (US_GAME_TITLE, US_UPDATE_TITLE), "eu": (EU_GAME_TITLE, EU_UPDATE_TITLE)}
CHACHA_UPDATE_VERSION = 32                        # Cha-Cha is built from the v32 code
CEMU_US_SAVE_REL = os.path.join("portable", "mlc01", "usr", "save", "00050000", "10118300",
                                "user", "80000001")
CEMU_EU_SAVE_REL = os.path.join("portable", "mlc01", "usr", "save", "00050000", "10117200",
                                "user", "80000001")
CHACHA_CONFIG_HEAD = ("# Cha-Cha settings. game = your own dump of Monster Hunter 3 Ultimate (US or "
                      "European) + update v32:\n# a .wua file or game folders (code, content, meta). "
                      "Several game lines are combined.\n")

# Cha-Cha JP: the same port recompiled from the Japanese game's code (Monster Hunter 3 (tri-) G HD
# Ver., update v96). A separate program (Cha-Cha-JP.exe) with its own folder, release asset and data,
# as the Japanese game has its own save; online it plays with the US/EU games (the server lists every
# hall for both). The official event quests reach it as files in its data folder's content layer
# (write_jp_event_quests), the same files the event quest fix pack gives the Japanese game on Cemu.
CHACHA_JP_DIR = "ChaChaJP"
CHACHA_JP_EXE = "Cha-Cha-JP.exe"
CHACHA_JP_ZIP = "MH3U_ChaCha_JP.zip"
JP_GAME_TITLE, JP_UPDATE_TITLE = "0005000010104d00", "0005000e10104d00"
CEMU_JP_SAVE_REL = os.path.join("portable", "mlc01", "usr", "save", "00050000", "10104d00",
                                "user", "80000001")
CHACHA_JP_CONFIG_HEAD = ("# Cha-Cha JP settings. game = your own dump of Monster Hunter 3 (tri-) G HD "
                         "Ver. (Japanese) + update v96:\n# a .wua file or game folders (code, "
                         "content, meta). Several game lines are combined.\n")


class ChaChaKind:
    """One Cha-Cha program and its folder: CHACHA (the US code: the US or European game) or
    CHACHA_JP (the Japanese code: the Japanese game)."""

    def __init__(self, key, folder, exe, zip_name, games, update_version, cemu_saves,
                 config_head):
        self.key, self.dir, self.exe, self.zip = key, folder, exe, zip_name
        self.games, self.update_version = games, update_version     # {region: (game, update)}
        self.cemu_saves, self.config_head = cemu_saves, config_head
        self.data_rel = os.path.join(folder, "data")
        self.srvfile_rel = os.path.join(self.data_rel, "mh3u_server.txt")
        self.config_rel = os.path.join(self.data_rel, "config.ini")
        self.save_rel = os.path.join(self.data_rel, "save", "80000001")
        self.asset_rel = os.path.join(folder, "revival_asset.txt")     # which zip is in place
        self.quest_rel = os.path.join(self.data_rel, "mods", "content", "nativeCafe", "quest")


CHACHA = ChaChaKind("chacha", CHACHA_DIR, CHACHA_EXE, CHACHA_ZIP, CHACHA_GAMES,
                    CHACHA_UPDATE_VERSION, (CEMU_US_SAVE_REL, CEMU_EU_SAVE_REL), CHACHA_CONFIG_HEAD)
CHACHA_JP = ChaChaKind("chacha_jp", CHACHA_JP_DIR, CHACHA_JP_EXE, CHACHA_JP_ZIP,
                       {"jp": (JP_GAME_TITLE, JP_UPDATE_TITLE)}, 96, (CEMU_JP_SAVE_REL,),
                       CHACHA_JP_CONFIG_HEAD)
CHACHA_KINDS = {k.key: k for k in (CHACHA, CHACHA_JP)}     # the Join tab's "Play with" values


def chacha_installed(root, kind=None):
    kind = kind or CHACHA
    return (Path(root) / kind.dir / kind.exe).is_file()


def release_asset_ids(api_json_bytes):
    """{asset name: identity} from the GitHub release JSON: the file's sha256 digest, or its
    size + upload time where the API gives no digest. A file replaced under the same tag
    gets a new identity, so the updater still sees it."""
    data = json.loads(api_json_bytes)
    out = {}
    for a in data.get("assets", []):
        name = a.get("name")
        if not name:
            continue
        out[name] = a.get("digest") or f"{a.get('size', 0)}@{a.get('updated_at', '')}"
    return out


def read_chacha_asset(root, kind=None):
    try:
        return (Path(root) / (kind or CHACHA).asset_rel).read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def chacha_update_needed(root, asset_ids, kind=None):
    """True if this Cha-Cha is installed and the release has a different zip of it."""
    kind = kind or CHACHA
    new = asset_ids.get(kind.zip)
    return bool(new) and chacha_installed(root, kind) and read_chacha_asset(root, kind) != new


def plan_chacha_files(members, exists):
    """[(zip member, path inside CHACHA_DIR)] to write from a Cha-Cha zip. A single top
    folder (Cha-Cha-<version>-windows-x64/) is dropped. data/ is the player's: only files
    that aren't there yet are written (`exists(rel)` says). Unsafe paths are skipped."""
    files = [m for m in members if not m.endswith("/")]
    norm = [_norm(m) for m in files]
    tops = {n.split("/", 1)[0] for n in norm}
    strip = len(tops) == 1 and all("/" in n for n in norm)
    out = []
    for m, n in zip(files, norm):
        rel = n.split("/", 1)[1] if strip else n
        parts = rel.split("/")
        if not rel or ".." in parts or ":" in rel:
            continue
        if parts[0].lower() == "data" and exists(rel):
            continue
        out.append((m, rel))
    return out


def apply_chacha_zip(zip_path, root, asset_id="", log=print, kind=None):
    """Unpack a Cha-Cha zip into its folder (see plan_chacha_files), then note which asset
    it was. Returns the number of files written."""
    kind = kind or CHACHA
    dest = Path(root) / kind.dir
    n = 0
    with zipfile.ZipFile(zip_path) as zf:
        plan = plan_chacha_files(zf.namelist(), lambda rel: (dest / rel).exists())
        if not any(rel.lower() == kind.exe.lower() for _, rel in plan):
            raise ValueError(f"{kind.exe} isn't in {Path(zip_path).name}")
        for m, rel in plan:
            target = dest / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                with zf.open(m) as src, open(target, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                n += 1
            except PermissionError:
                log(T("  skip (in use): {m}", m=rel))
    if asset_id:
        (Path(root) / kind.asset_rel).write_text(asset_id + "\n", encoding="utf-8")
    return n


def meta_title(folder):
    """(16-digit title id lowercased, title version) from an unpacked game or update
    folder's meta/meta.xml, or (None, None)."""
    try:
        text = (Path(folder) / "meta" / "meta.xml").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None, None
    tid = re.search(r"<title_id[^>]*>\s*([0-9A-Fa-f]{16})\s*<", text)
    ver = re.search(r"<title_version[^>]*>\s*(\d+)\s*<", text)
    return (tid.group(1).lower() if tid else None), (int(ver.group(1)) if ver else None)


def wua_titles(path):
    """The top folder names of a .wua (ZArchive) file, e.g. ['0005000010118300_v0',
    '0005000e10118300_v32'] (lowercased), or [] if it isn't one. Reads only the index."""
    try:
        with open(path, "rb") as f:
            f.seek(0, 2)
            size = f.tell()
            if size < 144:
                return []
            f.seek(size - 144)
            foot = f.read(144)
            if int.from_bytes(foot[-4:], "big") != 0x169F52D6:
                return []
            sec = [(int.from_bytes(foot[i * 16:i * 16 + 8], "big"),
                    int.from_bytes(foot[i * 16 + 8:i * 16 + 16], "big")) for i in range(6)]
            (no, ns), (to, ts) = sec[2], sec[3]
            if ns > (16 << 20) or ts > (64 << 20) or no + ns > size or to + ts > size:
                return []
            f.seek(no)
            names = f.read(ns)
            f.seek(to)
            tree = f.read(ts)
    except OSError:
        return []

    def node(i):
        e = tree[i * 16:i * 16 + 16]
        return (int.from_bytes(e[0:4], "big"), int.from_bytes(e[4:8], "big"),
                int.from_bytes(e[8:12], "big"))
    if len(tree) < 16:
        return []
    tn, first, count = node(0)
    if tn & 0x80000000 or (first + count) * 16 > len(tree):
        return []
    out = []
    for i in range(first, first + count):
        off = node(i)[0] & 0x7FFFFFFF
        if off == 0x7FFFFFFF or off >= len(names):
            continue
        ln, p = names[off] & 0x7F, off + 1
        if names[off] & 0x80 and p < len(names):
            ln |= names[p] << 7
            p += 1
        out.append(names[p:p + ln].decode("ascii", "replace").lower())
    return out


def _cemu_game_candidates(root, titles=WEST_GAME_TITLES):
    """Folders (and .wua files) where this bundle's Cemu may keep games: its own mlc01
    titles and updates (`titles`: the low halves of the title ids), the recently launched
    games, then the Game Paths (three levels)."""
    root = Path(root)
    mlc = root / "portable" / "mlc01" / "usr" / "title"
    cands = ([mlc / "00050000" / t for t in titles]
             + [mlc / "0005000e" / t for t in titles])
    try:
        text = (root / CEMU_SETTINGS_REL).read_text(encoding="utf-8", errors="replace")
    except OSError:
        text = ""
    for p in settings_entries(text, "RecentLaunchFiles"):
        p = Path(p)
        cands += [p, p.parent, p.parent.parent]          # a game folder, title.tmd or code/x.rpx
    for p in settings_entries(text, "GamePaths"):
        level = [Path(p)]
        for _ in range(3):
            cands += level
            nxt = []
            for d in level:
                try:
                    entries = list(d.iterdir())[:400]
                except OSError:
                    continue
                nxt += [e for e in entries if e.is_dir()][:200]
                cands += [e for e in entries if e.suffix.lower() == ".wua"]
            level = nxt[:400]
    seen, out = set(), []
    for c in cands:
        key = os.path.normcase(str(c))
        if key not in seen:
            seen.add(key)
            out.append(c)
    return out


def find_chacha_game(root, cands=None, kind=None):
    """What this Cha-Cha should play, from what this bundle's Cemu knows, as (sources, base
    found, update version found or None, region "us"/"eu"/"jp" or None). sources = [a .wua
    holding the game and its update (v32; Cha-Cha JP: v96)] or [game folder, update folder],
    or [] when there aren't both. Cha-Cha: the US game when there is one, else the European
    one; Cha-Cha JP: the Japanese game."""
    kind = kind or CHACHA
    games = kind.games
    if cands is None:
        cands = _cemu_game_candidates(root, tuple(g[8:] for g, _ in games.values()))
    v = kind.update_version
    wua = {}
    found = {r: [None, None, None] for r in games}      # base, update, update version
    for c in cands:
        if str(c).lower().endswith(".wua"):
            names = wua_titles(c)
            for r, (game, upd) in games.items():
                if r not in wua and f"{game}_v0" in names and f"{upd}_v{v}" in names:
                    wua[r] = c
            continue
        tid, ver = meta_title(c)           # an update's meta.xml has the game's id, version > 0
        for r, ids in games.items():
            if tid not in ids:
                continue
            f = found[r]
            if not ver:
                if f[0] is None and (Path(c) / "content").is_dir():
                    f[0] = c
            elif f[1] is None:
                f[2] = ver
                if ver == v:
                    f[1] = c
    for r in games:
        if r in wua:
            return [wua[r]], True, v, r
        if found[r][0] and found[r][1]:
            return [found[r][0], found[r][1]], True, v, r
    for r in games:                        # not both: say what was found
        if found[r][0]:
            return [], True, found[r][2], r
    for r in games:
        if found[r][2] is not None:
            return [], False, found[r][2], r
    return [], False, None, None


def chacha_game_lines(text):
    """The game= values in Cha-Cha's config.ini text."""
    out = []
    for line in text.splitlines():
        k, sep, v = line.partition("=")
        if sep and k.strip() == "game" and v.strip():
            out.append(v.strip())
    return out


def chacha_config_with_games(text, sources, head=CHACHA_CONFIG_HEAD):
    """config.ini text with `sources` as its game lines (Cha-Cha's own layout: the comment,
    the game lines, then the other settings as they were)."""
    keep = [line for line in text.splitlines()
            if line.strip() and not line.lstrip().startswith("#")
            and line.partition("=")[0].strip() != "game"]
    return (head + "".join(f"game={s}\n" for s in sources)
            + "".join(line + "\n" for line in keep))


def chacha_has_game(root, kind=None):
    """This Cha-Cha already knows a game: config.ini game lines, or a "game" folder."""
    kind = kind or CHACHA
    cdir = Path(root) / kind.dir
    try:
        if chacha_game_lines((Path(root) / kind.config_rel).read_text(encoding="utf-8",
                                                                       errors="replace")):
            return True
    except OSError:
        pass
    for d in (cdir / "game", cdir / "data" / "game"):
        try:
            if any(True for _ in d.iterdir()):
                return True
        except OSError:
            pass
    return False


def copy_save_once(src, dst):
    """Copy the game save files in `src` to `dst` if `dst` has no files yet (one time: from
    then on the two are separate). Only the game's own files (no extension): backups and
    other copies ("user1.BACKUP", "quest3.pre_x") stay behind. Returns the number copied."""
    src, dst = Path(src), Path(dst)
    try:
        if dst.is_dir() and any(e.is_file() for e in dst.iterdir()):
            return 0
        files = [e for e in src.iterdir() if e.is_file() and "." not in e.name
                 and "backup" not in e.name.lower()]
    except OSError:
        return 0
    if not any(f.name == "system" for f in files):
        return 0                                  # not a game save
    dst.mkdir(parents=True, exist_ok=True)
    for f in files:
        shutil.copy2(f, dst / f.name)
    return len(files)


def install_chacha(root, url, asset_id, progress=None, log=print, kind=None):
    """Download this Cha-Cha's zip from `url` and unpack it into its folder."""
    kind = kind or CHACHA
    tmpdir = Path(tempfile.mkdtemp(prefix="mh3u_chacha_"))
    try:
        dest = tmpdir / kind.zip
        download_file(url, dest, progress=progress)
        return apply_chacha_zip(dest, root, asset_id, log, kind)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def setup_chacha(root, log=print, kind=None):
    """A Cha-Cha's first-time setup, done again only where something is missing: its game
    (from what Cemu knows) and the Cemu save copied over once. Before the event quests:
    they go into the save's quest packs."""
    kind = kind or CHACHA
    root = Path(root)
    region = None
    if not chacha_has_game(root, kind):
        sources, base, upd, region = find_chacha_game(root, kind=kind)
        if sources:
            cfg = root / kind.config_rel
            try:
                old = cfg.read_text(encoding="utf-8", errors="replace")
            except OSError:
                old = ""
            cfg.parent.mkdir(parents=True, exist_ok=True)
            cfg.write_text(chacha_config_with_games(old, [str(s) for s in sources],
                                                    kind.config_head), encoding="utf-8")
            log(T("[Cha-Cha] Using your game from Cemu: {path}", path=sources[0]))
        elif kind is CHACHA_JP and base and upd is None:
            log(T("[Cha-Cha] Found your Japanese game but not its v96 update. Install the update "
                  "in Cemu, or put the game and update folders (or a .wua) in the {folder} "
                  "folder.", folder=str(Path(kind.dir) / "game")))
        elif kind is CHACHA_JP and base:
            log(T("[Cha-Cha] Your Japanese game's update is version {v}; Cha-Cha JP needs v96.",
                  v=upd))
        elif kind is CHACHA_JP:
            log(T("[Cha-Cha] Cha-Cha JP plays the Japanese game (3G HD Ver., with update v96). "
                  "Put your dump (a .wua, or the game and update folders) in the {folder} "
                  "folder.", folder=str(Path(kind.dir) / "game")))
        elif base and upd is None:
            log(T("[Cha-Cha] Found your game but not its v32 update. Install the update in "
                  "Cemu, or put the game and update folders (or a .wua) in the {folder} "
                  "folder.", folder=str(Path(CHACHA_DIR) / "game")))
        elif base:
            log(T("[Cha-Cha] Your game's update is version {v}; Cha-Cha needs v32.", v=upd))
        else:
            log(T("[Cha-Cha] Cha-Cha plays the US or European game (with update v32). Put "
                  "your dump (a .wua, or the game and update folders) in the {folder} folder.",
                  folder=str(Path(CHACHA_DIR) / "game")))
    # the save of the game found (the other region's when that one has none): Cha-Cha
    # plays both on the US code, so either save works. Cha-Cha JP: the Japanese game's.
    saves = list(kind.cemu_saves)
    if region == "eu":
        saves.reverse()
    n, used = 0, saves[0]
    try:
        for used in saves:
            n = copy_save_once(root / used, root / kind.save_rel)
            if n:
                break
    except OSError as e:
        n = 0
        log(T("[Cha-Cha] Couldn't copy your Cemu save ({err}).", err=e))
    if n:
        log(T("[Cha-Cha] Copied your Cemu save to Cha-Cha. From now on they are separate: "
              "progress in one doesn't show in the other."))
        log(T("[Cha-Cha] To carry progress over later: close Cemu and Cha-Cha, back up the "
              "folder you copy to, then copy all the save files (the ones with no extension) "
              "between {cemu} and {chacha}.", cemu=used, chacha=kind.save_rel))


def run_chacha_flow(root, host_ip, launch=True, log=print, host_label=None, kind=None):
    """The Join flow for a Cha-Cha: setup_chacha, the server address, then start it. Cha-Cha
    makes its own online id (data/mh3u_account.txt). Returns True on success."""
    kind = kind or CHACHA
    root = Path(root)
    if not chacha_installed(root, kind):
        log(T("[Cha-Cha] Cha-Cha isn't installed yet."))
        return False
    setup_chacha(root, log, kind)
    ip = (host_ip or "").strip()
    if ip and ip != PLACEHOLDER:
        write_host_ip(root / kind.srvfile_rel, ip)
        log(T("[MH3U Online] Saved host = {host}", host=host_label or ip))
    else:
        log(T("[MH3U Online] WARNING: no host IP set — enter the host's IP and Save first."))
    if not launch or os.environ.get("MH3U_NOLAUNCH") == "1":
        log(T("[MH3U Online] (launch suppressed)"))
        return True
    if is_running(kind.exe):
        log(T("[Cha-Cha] Cha-Cha is already open."))
        return True
    log(T("[Cha-Cha] Starting Cha-Cha..."))
    try:
        subprocess.Popen([str(root / kind.dir / kind.exe)], cwd=str(root / kind.dir))
    except OSError as e:
        log(T("[Cha-Cha] ERROR starting Cha-Cha: {err}", err=e))
        return False
    return True


def read_launcher_settings(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def write_launcher_settings(path, settings):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", newline="\n", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)
        f.write("\n")


def initial_join_choice(settings, saved_ip, servers):
    """What the Join tab preselects: "official:<id>" or "custom".

    An explicit earlier choice wins. An install that already has a friend's IP saved
    from before the official server existed stays on it (we don't move people silently).
    Everyone else starts on the first official server, when there is one."""
    ids = [s["id"] for s in servers]
    mode = settings.get("join_mode")
    if mode == "official":
        sid = settings.get("server_id")
        if sid in ids:
            return f"official:{sid}"
        return f"official:{ids[0]}" if ids else "custom"
    if mode == "custom" or saved_ip:
        return "custom"
    return f"official:{ids[0]}" if ids else "custom"


# ---------------------------------------------------------------------------
# IP detection (pure Python where possible; subprocess for tailscale)
# ---------------------------------------------------------------------------

def _run(cmd, timeout=6):
    """Run a command hidden (no console flash), return stdout text or ''."""
    try:
        flags = 0
        if os.name == "nt":
            flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        out = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout,
            creationflags=flags,
        )
        return (out.stdout or "").strip()
    except Exception:
        return ""


def detect_radmin_ip():
    """Radmin VPN address = a local IPv4 starting '26.' — same as the .bat's
    PowerShell Get-NetIPAddress filter, but done in pure Python via socket."""
    import socket
    candidates = set()
    try:
        host = socket.gethostname()
        for info in socket.getaddrinfo(host, None, socket.AF_INET):
            candidates.add(info[4][0])
    except Exception:
        pass
    # also try the all-interfaces enumeration Windows exposes via gethostbyname_ex
    try:
        _, _, addrs = socket.gethostbyname_ex(socket.gethostname())
        candidates.update(addrs)
    except Exception:
        pass
    for ip in sorted(candidates):
        if ip.startswith("26."):
            return ip
    return None


def detect_tailscale_ip():
    """Tailscale 100.x via `tailscale ip -4`, with the ProgramFiles fallback the
    .bat uses when tailscale isn't on PATH."""
    out = _run(["tailscale", "ip", "-4"])
    if out:
        return out.splitlines()[0].strip()
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    exe = os.path.join(pf, "Tailscale", "tailscale.exe")
    if os.path.exists(exe):
        out = _run([exe, "ip", "-4"])
        if out:
            return out.splitlines()[0].strip()
    return None


def detect_local_ip():
    """Best-guess LAN IPv4 (the address that routes to the internet)."""
    import socket
    s = None
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        if s:
            s.close()


def host_ip_choices():
    """Return an ordered list of (label, ip) host-IP options, preselect priority
    matching the .bat: Radmin > Tailscale > LAN. Radmin/Tailscale only appear
    when detected. Loopback is NOT offered as a normal choice — advertising
    127.0.0.1 only works for two Cemu instances on the same PC and breaks P2P
    for friends (the server publishes loopback as your peer address). It's kept
    only as a last-resort fallback so the picker is never empty; users who want
    a specific address can still type it in the override box."""
    choices = []
    rv = detect_radmin_ip()
    ts = detect_tailscale_ip()
    lan = detect_local_ip()
    if rv:
        choices.append((f"Radmin VPN — {rv}", rv))
    if ts:
        choices.append((f"Tailscale — {ts}", ts))
    if lan and lan != "127.0.0.1":
        choices.append((f"LAN — {lan}", lan))
    if not choices:
        # No routable address detected — degenerate fallback (same-PC only).
        choices.append((T("This PC only — 127.0.0.1"), "127.0.0.1"))
    return choices


# ---------------------------------------------------------------------------
# Process helpers
# ---------------------------------------------------------------------------

def is_running(exe_name):
    """True if a process named exe_name is running (Windows tasklist)."""
    if os.name != "nt":
        return False
    out = _run(["tasklist", "/FI", f"IMAGENAME eq {exe_name}", "/NH"], timeout=8)
    return exe_name.lower() in out.lower()


def bundle_root():
    """The directory the launcher lives in — frozen exe dir, or this file's dir."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


# ===========================================================================
# JOIN flow (ported from PLAY MH3U ONLINE.bat) — returns log lines
# ===========================================================================

def run_join_flow(root, host_ip, launch=True, log=print, host_label=None):
    """Execute the full join flow against bundle `root`.

      1. game-dump presence check (guidance if missing)
      2. mint OR repair account.dat (identical format + repair semantics)
      3. write host IP to mh3u_server.txt
      4. quest names into the event quest fix + switch on the always-on graphic packs
      5. launch Cemu_release.exe (unless launch=False or MH3U_NOLAUNCH=1)

    `log` is a callable taking one string (so the GUI can stream it). Returns
    True on success (Cemu launched or launch suppressed)."""
    root = Path(root)

    # 1) game-dump presence check
    gamedir = root / GAMEDIR_REL
    if not (gamedir / "code").exists():
        log(T("[MH3U Online] No MH3U game found in this bundle yet.\n"
              "  Cemu will still open, but its game list stays empty until you add\n"
              "  YOUR own legal MH3U dump. Two ways:\n"
              "    1) copy your dump's code/content/meta folders into:\n"
              "         {gamedir}\n"
              "    2) or in Cemu: Options > General Settings > Game Paths > add its folder",
              gamedir=gamedir))

    # 2) account mint / repair
    act_dir = root / ACTDIR_REL
    acct = act_dir / "account.dat"
    need = account_needs_mint(acct)
    if need == "repair":
        # move the blank offline account aside, exactly like the .bat
        try:
            bak = acct.with_suffix(".dat.offline.bak")
            if bak.exists():
                bak.unlink()
            acct.replace(bak)
        except OSError:
            pass
        log(T("[MH3U Online] Your Cemu account has no online identity yet — setting one up..."))
    elif need == "new":
        log(T("[MH3U Online] First run — creating your unique online identity..."))
    if need:
        path, pid_int, pid_hex = write_account(str(act_dir))
        log(T("[MH3U Online] Identity ready (NEX PID {pid}).", pid=pid_int))

    # 3) persist host IP
    ip = (host_ip or "").strip()
    if ip and ip != PLACEHOLDER:
        write_host_ip(root / SRVFILE_REL, ip)
        log(T("[MH3U Online] Saved host = {host}", host=host_label or ip))
    else:
        log(T("[MH3U Online] WARNING: no host IP set — enter the host's IP and Save first."))

    # 4) graphic packs the bundle keeps on (the cross-version event quest fix)
    prepare_packs(root, log)

    # 5) launch Cemu
    if not launch or os.environ.get("MH3U_NOLAUNCH") == "1":
        log(T("[MH3U Online] (launch suppressed)"))
        return True
    cemu = root / CEMU_EXE
    if not cemu.exists():
        log(T("[MH3U Online] ERROR: {exe} not found next to the launcher.", exe=CEMU_EXE))
        return False
    log(T("[MH3U Online] Host = {ip} — launching Cemu...", ip=ip))
    try:
        subprocess.Popen([str(cemu)], cwd=str(root))
    except OSError as e:
        log(T("[MH3U Online] ERROR launching Cemu: {err}", err=e))
        return False
    return True


# ===========================================================================
# HOST flow helpers
# ===========================================================================

def server_available(root):
    """Return 'exe', 'py', or None depending on what host backend is present."""
    root = Path(root)
    if (root / SERVER_EXE).exists():
        return "exe"
    if (root / SERVER_PY).exists():
        return "py"
    return None


def build_server_command(root):
    """Command list + kind for starting the server. server.exe preferred, then
    `python server.py` (or `py server.py`) fallback for source checkouts."""
    root = Path(root)
    if (root / SERVER_EXE).exists():
        return [str(root / SERVER_EXE)], "exe"
    if (root / SERVER_PY).exists():
        py = sys.executable or "python"
        return [py, str(root / SERVER_PY)], "py"
    return None, None


# ===========================================================================
# UPDATER (pure-ish; download/extract separated from GUI)
# ===========================================================================

def fetch_latest_release_raw(timeout=10):
    """GET the GitHub latest-release API: the raw JSON bytes, or raises."""
    req = urllib.request.Request(
        RELEASES_API, headers={"Accept": "application/vnd.github+json",
                               "User-Agent": "MH3U-Revival-Launcher"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def fetch_latest_release(timeout=10):
    """GET the GitHub latest-release API. Returns (tag, assets_dict) or raises."""
    return parse_latest_release(fetch_latest_release_raw(timeout))


def download_file(url, dest, progress=None, timeout=60):
    """Download `url` to `dest`, calling progress(fraction 0..1) as it goes."""
    req = urllib.request.Request(url, headers={"User-Agent": "MH3U-Revival-Launcher"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        total = int(r.headers.get("Content-Length", 0) or 0)
        got = 0
        chunk = 1024 * 128
        with open(dest, "wb") as f:
            while True:
                buf = r.read(chunk)
                if not buf:
                    break
                f.write(buf)
                got += len(buf)
                if progress and total:
                    progress(min(1.0, got / total))
    if progress:
        progress(1.0)


def apply_update_zip(zip_path, root, log=print):
    """Extract an update zip over `root`, skipping protected user-state paths and
    the running launcher exe (which can't overwrite itself). Returns the path of
    the extracted-but-deferred launcher exe (as MH3U_Online.exe.new) or None."""
    root = Path(root)
    deferred_launcher = None
    launcher_name = os.path.basename(sys.executable) if getattr(sys, "frozen", False) else "MH3U_Online.exe"
    with zipfile.ZipFile(zip_path) as zf:
        members = zf.namelist()
        for m in plan_overwrite(members):
            target = root / _norm(m)
            # Cemu's settings: keep the player's, add only the graphic packs new in this update
            if _norm(m).lower() == _norm(CEMU_SETTINGS_REL).lower() and target.is_file():
                try:
                    old = target.read_bytes().decode("utf-8")
                    merged = merge_cemu_settings(old, zf.read(m).decode("utf-8"))
                except (OSError, UnicodeDecodeError):
                    merged = None
                if merged is not None:
                    try:
                        if merged != old:
                            tmp = target.with_name(target.name + ".revival_tmp")
                            tmp.write_bytes(merged.encode("utf-8"))
                            os.replace(tmp, target)
                        log(T("  kept your Cemu settings ({m})", m=m))
                    except OSError:
                        log(T("  skip (in use): {m}", m=m))
                    continue
            # the running exe: stage as .new and let a helper .bat swap it post-exit
            if _norm(m).lower() == launcher_name.lower():
                new_path = root / (launcher_name + ".new")
                with zf.open(m) as src, open(new_path, "wb") as dst:
                    dst.write(src.read())
                deferred_launcher = new_path
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                with zf.open(m) as src, open(target, "wb") as dst:
                    dst.write(src.read())
            except PermissionError:
                log(T("  skip (in use): {m}", m=m))
    return deferred_launcher


def write_self_replace_bat(root, launcher_name):
    """Write replace.bat that waits for this exe to exit, swaps in the .new
    build, relaunches it, then deletes itself. Returns the .bat path."""
    root = Path(root)
    bat = root / "_mh3u_update_replace.bat"
    old = launcher_name
    new = launcher_name + ".new"
    content = (
        "@echo off\r\n"
        "rem auto-generated by MH3U launcher self-update; safe to delete\r\n"
        f'cd /d "{root}"\r\n'
        ":wait\r\n"
        "ping -n 2 127.0.0.1 >nul\r\n"
        f'tasklist /FI "IMAGENAME eq {old}" /NH 2>nul | find /I "{old}" >nul && goto wait\r\n'
        f'del /q "{old}" >nul 2>nul\r\n'
        f'ren "{new}" "{old}" >nul 2>nul\r\n'
        # Let Defender finish its on-write scan of the just-renamed exe before we
        # launch it. A freshly-written PyInstaller ONEFILE exe that runs instantly
        # can lose the _MEI python3xx.dll extraction race to the AV first-run scan
        # and pop "Failed to load Python DLL ... LoadLibrary: module not found".
        # A short settle makes the relaunch reliable (a second launch always worked).
        "ping -n 4 127.0.0.1 >nul\r\n"
        f'start "" "{old}"\r\n'
        '(goto) 2>nul & del "%~f0"\r\n'
    )
    with open(bat, "w", newline="") as f:
        f.write(content)
    return bat


# ---------------------------------------------------------------------------
# Copy my logs: one text to paste in Discord when asking for help. IP addresses keep only
# their first number and the Windows user name is hidden.
# ---------------------------------------------------------------------------
CEMU_LOG_REL = os.path.join("portable", "log.txt")
SUPPORT_REL = os.path.join("portable", "mh3u_support.txt")
_IPV4 = re.compile(r"(?<![\d.])(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})(?![\d.])")


def scrub(text, home=None, user=None):
    """`text` with each IPv4 address cut to its first number (26.x.x.x is Radmin, 100.x.x.x
    Tailscale, 192.x.x.x a LAN: enough to tell them apart) and the Windows user name hidden."""
    def ip(m):
        if max(int(g) for g in m.groups()) > 255 or m.group(0) in ("127.0.0.1", "0.0.0.0"):
            return m.group(0)
        return m.group(1) + ".x.x.x"
    text = _IPV4.sub(ip, text)
    home = os.path.expanduser("~") if home is None else home
    if home and len(home) > 3:
        for h in sorted({home, home.replace("\\", "/")}, key=len, reverse=True):
            text = re.sub(re.escape(h), "%USERPROFILE%", text, flags=re.I)
    user = os.environ.get("USERNAME", "") if user is None else user
    if len(user) >= 3:
        text = re.sub(r"(?<!\w)" + re.escape(user) + r"(?!\w)", "<user>", text, flags=re.I)
    return text


MH3U_TITLE_IDS = ("0005000010118300", "0005000010117200", "0005000010104d00")   # US, EU, JP


def _cemu_summary(text, root=None):
    """Graphics API, graphic packs on (with presets) and custom textures from settings.xml.
    With `root`, only the packs whose rules.txt is for MH3U (or can't be read) are listed."""
    api = re.search(r"<Graphic>.*?<api>(\d+)</api>", text, re.S)
    api = {"0": "OpenGL", "1": "Vulkan", "2": "Metal"}.get(api.group(1), api.group(1)) if api else "?"
    on = []
    for entry in pack_entries(text).values():
        if re.search(r'disabled="true"', entry.split(">", 1)[0], re.I):
            continue
        path = html.unescape(re.search(r'filename="([^"]*)"', entry).group(1)).replace("\\", "/")
        if root is not None:
            try:
                rules = (Path(root) / "portable" / path).read_text(encoding="utf-8", errors="replace")
                m = re.search(r"^\s*titleIds\s*=\s*(.*)$", rules, re.M | re.I)
                if m and not any(t in m.group(1).lower() for t in MH3U_TITLE_IDS):
                    continue                      # another game's pack
            except OSError:
                pass
        name = path.split("/")[-2] if path.count("/") >= 2 else path
        presets = [html.unescape(p) for p in re.findall(r"<preset>(.*?)</preset>", entry, re.S)]
        on.append(name + (f" ({', '.join(presets)})" if presets else ""))
    tex = "on" if re.search(r"<CustomTextures>.*?\|enabled\|1", text, re.S) else "off"
    return [f"Graphics API: {api}", "Graphic packs on: " + (", ".join(on) or "none"),
            f"Custom textures: {tex}"]


def support_report(root, launcher_text="", host_text="", head=40, tail=300):
    """The text Copy my logs puts on the clipboard: setup facts, this session's launcher and
    Host tab output, and the start and end of Cemu's log. Already scrubbed."""
    import platform
    root = Path(root)
    out = ["MH3U Online support info (IP addresses show only their first number; the Windows "
           "user name is hidden)", "",
           f"Launcher: {read_version(root)} | {platform.platform()} | language {_lang}"]
    js = read_launcher_settings(root / LAUNCHER_SETTINGS_REL)
    if js.get("join_mode") == "official":
        where = f"official server ({js.get('server_id', '?')})"
    else:
        where = f"a friend's server ({read_host_ip(root / SRVFILE_REL) or 'no IP saved'})"
    out.append(f"Join: {where} | event quests {'on' if js.get('events', True) is not False else 'off'}")
    acct = account_needs_mint(root / ACTDIR_REL / "account.dat")
    out.append("Account: " + {None: "online account OK", "new": "none yet",
                              "repair": "blank offline account (Save + Play repairs it)"}[acct])
    out.append("Game in Cemu's folder: " + ("yes" if (root / GAMEDIR_REL / "code").is_dir() else "no"))
    if chacha_installed(root):
        try:
            info = (root / CHACHA_DIR / "BUILDINFO.txt").read_text(encoding="utf-8-sig", errors="replace")
            ver = re.search(r"^Version:\s*(.+)$", info, re.M).group(1).strip()
        except (OSError, AttributeError):
            ver = "?"
        out.append(f"Cha-Cha: {ver} | plays with: {js.get('game', 'cemu')} | game "
                   f"{'set' if chacha_has_game(root) else 'NOT set'} | server "
                   f"{read_host_ip(root / CHACHA_SRVFILE_REL) or 'none'}")
    if chacha_installed(root, CHACHA_JP):
        try:
            info = (root / CHACHA_JP_DIR / "BUILDINFO.txt").read_text(encoding="utf-8-sig",
                                                                       errors="replace")
            ver = re.search(r"^Version:\s*(.+)$", info, re.M).group(1).strip()
        except (OSError, AttributeError):
            ver = "?"
        out.append(f"Cha-Cha JP: {ver} | game "
                   f"{'set' if chacha_has_game(root, CHACHA_JP) else 'NOT set'} | server "
                   f"{read_host_ip(root / CHACHA_JP.srvfile_rel) or 'none'}")
    try:
        qdir = find_west_game(root)
    except Exception:
        qdir = None
    out.append("US/EU quest files found: " + (str(qdir) if qdir else "no"))
    for d in event_save_dirs(root):
        packs = []
        for name in SAVE_PACKS:
            try:
                data = (d / name).read_bytes()
            except OSError:
                packs.append(f"{name} missing")
                continue
            src = pack_copied_from(name, data)
            used = sum(1 for i in range(PACK_SLOTS) if any(_slot(data, i)))
            packs.append(f"{name} " + (f"renamed copy of {src}" if src else
                                       f"{used} quest{'s' if used != 1 else ''}"
                                       + (" with a gap" if _has_gap(data) else "")))
        out.append(f"Save {d.parent.parent.name}/{d.name}: " + ", ".join(packs))
    try:
        out += _cemu_summary((root / CEMU_SETTINGS_REL).read_text(encoding="utf-8", errors="replace"),
                             root)
    except OSError:
        out.append("Cemu settings: none yet")
    if launcher_text.strip():
        out += ["", "--- Launcher (this session) ---", launcher_text.rstrip()]
    if host_text.strip():
        lines = host_text.rstrip().splitlines()
        out += ["", f"--- Host tab server log (last {min(len(lines), 150)} lines) ---"] + lines[-150:]
    try:
        lines = (root / CEMU_LOG_REL).read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        lines = None
    if lines is None:
        out += ["", "--- Cemu log: none yet (Cemu hasn't run from this folder) ---"]
    elif len(lines) <= head + tail:
        out += ["", "--- Cemu log (portable\\log.txt) ---"] + lines
    else:
        out += ["", f"--- Cemu log (portable\\log.txt, first {head} and last {tail} of {len(lines)} "
                    "lines) ---"] + lines[:head] + ["[...]"] + lines[-tail:]
    try:
        lines = (root / CHACHA_LOG_REL).read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        lines = None
    if lines is not None:
        part = lines if len(lines) <= head + tail else lines[:head] + ["[...]"] + lines[-tail:]
        out += ["", f"--- Cha-Cha log (ChaCha\\data\\log.txt, {len(lines)} lines) ---"] + part
    return scrub("\n".join(out) + "\n")


# ===========================================================================
# SELF-TEST  (headless, no GUI, no network)
# ===========================================================================

def _selftest():
    import tempfile
    import shutil
    ok = True

    def check(cond, msg):
        nonlocal ok
        status = "PASS" if cond else "FAIL"
        if not cond:
            ok = False
        print(f"  [{status}] {msg}")

    print("== account.dat mint format ==")
    pid_int, pid_hex = make_pid()
    check(len(pid_hex) == 8, f"PID hex is 8 chars ({pid_hex})")
    check(pid_hex[0] in "456", f"PID high nibble in 4/5/6 ({pid_hex[0]})")
    check(0x40000000 <= pid_int <= 0x6fffffff, f"PID in range 0x40000000-0x6fffffff ({pid_int:#x})")

    text = account_dat_text(pid_hex)
    required_keys = [
        "AccountInstance_20120705", "PersistentId=80000001",
        "TransferableIdBase=", "Uuid=", "MiiData=", "MiiName=",
        "AccountId=CemuMH3U", "BirthYear=0", "PrincipalId=",
        "IsPasswordCacheEnabled=1", "AccountPasswordCache=",
    ]
    for k in required_keys:
        check(k in text, f"account.dat contains {k!r}")
    check(text.endswith("\n") and "\r" not in text, "account.dat is LF-only with trailing newline")
    check(f"PrincipalId={pid_hex}" in text, "PrincipalId matches minted PID hex")
    check(f"AccountId=CemuMH3U{pid_hex[-4:]}" in text, "AccountId uses last 4 hex of PID")
    # hex field lengths
    m = re.search(r"^TransferableIdBase=([0-9a-f]+)$", text, re.M)
    check(bool(m) and len(m.group(1)) == 16, "TransferableIdBase is 16 hex chars")
    m = re.search(r"^Uuid=([0-9a-f]+)$", text, re.M)
    check(bool(m) and len(m.group(1)) == 32, "Uuid is 32 hex chars")
    m = re.search(r"^AccountPasswordCache=([0-9a-f]+)$", text, re.M)
    check(bool(m) and len(m.group(1)) == 64, "AccountPasswordCache is 64 hex chars")

    print("== account repair-detection ==")
    tmp = Path(tempfile.mkdtemp(prefix="mh3u_selftest_"))
    try:
        act = tmp / "act"
        act.mkdir()
        acct = act / "account.dat"

        # missing -> 'new'
        check(account_needs_mint(acct) == "new", "missing account.dat -> 'new'")

        # blank offline account (no marker) -> 'repair'
        acct.write_text("AccountInstance_20120705\nPersistentId=80000001\nPrincipalId=0\n",
                        encoding="utf-8", newline="\n")
        check(account_needs_mint(acct) == "repair", "blank offline account -> 'repair'")

        # valid LF-only file (make_account.py style) -> None (no re-mint)
        write_account(str(act), pid_hex=pid_hex)
        check(account_needs_mint(acct) is None, "valid LF-only account -> None (no spurious re-mint)")
        # confirm the on-disk file has the marker and no CR
        disk = acct.read_text(encoding="utf-8")
        check(ACCT_VALID_MARKER in disk, "written account has IsPasswordCacheEnabled=1")
        check("\r" not in disk, "written account is CRLF-free")

        print("== mh3u_server.txt read/write ==")
        srv = tmp / "portable" / "mh3u_server.txt"
        check(read_host_ip(srv) == "", "missing srvfile -> ''")
        write_host_ip(srv, "26.1.2.3")
        check(read_host_ip(srv) == "26.1.2.3", "round-trip host IP")
        raw = srv.read_text(encoding="utf-8")
        check(raw == "26.1.2.3\n", "srvfile is 'ip\\n' LF-only")
        write_host_ip(srv, PLACEHOLDER)
        check(read_host_ip(srv) == "", "placeholder reads back as ''")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("== version comparison ==")
    check(is_newer("v0.1.10-beta", "v0.1.7-beta"), "v0.1.10-beta > v0.1.7-beta (numeric)")
    check(not is_newer("v0.1.7-beta", "v0.1.10-beta"), "v0.1.7-beta is NOT newer than v0.1.10-beta")
    check(not is_newer("v0.1.7-beta", "v0.1.7-beta"), "equal tags are not newer")
    check(is_newer("v0.1.7-beta", "unknown"), "valid remote beats 'unknown' local")
    check(is_newer("v0.1.7-beta", ""), "valid remote beats missing local")
    check(not is_newer("unknown", "v0.1.7-beta"), "unknown remote never downgrades")
    check(not is_newer("", "v0.1.7-beta"), "empty remote never downgrades")
    check(is_newer("v0.2.0-beta", "v0.1.99-beta"), "minor bump beats larger patch")
    check(not is_newer("v0.1.7", "v0.1.7-beta"), "same numeric (suffix diff) not newer")

    print("== update file-filter (protected paths) ==")
    members = [
        "Cemu_release.exe",
        "If antivirus blocks the launcher - JOIN.bat",
        "MH3U_Online.exe",
        "version.txt",
        "portable/",                                             # dir entry
        "portable/settings.xml",
        "portable/mh3u_server.txt",                              # PROTECTED
        "portable/mlc01/usr/save/system/act/80000001/account.dat",  # PROTECTED
        "portable/mlc01/usr/save/00050000/10118300/user/80000001/game.sav",  # PROTECTED
        "portable/mlc01/usr/title/00050000/10118300/code/x.rpx",  # PROTECTED
        "portable/mlc01/sys/title/0005001b/10054000/content/scerts/COMODO_CA.der",
    ]
    plan = plan_overwrite(members)
    protected = [
        "portable/mh3u_server.txt",
        "portable/mlc01/usr/save/system/act/80000001/account.dat",
        "portable/mlc01/usr/save/00050000/10118300/user/80000001/game.sav",
        "portable/mlc01/usr/title/00050000/10118300/code/x.rpx",
    ]
    for p in protected:
        check(p not in plan, f"protected NOT in overwrite set: {p}")
    for p in ["Cemu_release.exe", "If antivirus blocks the launcher - JOIN.bat", "portable/settings.xml",
              "portable/mlc01/sys/title/0005001b/10054000/content/scerts/COMODO_CA.der"]:
        check(p in plan, f"non-protected IS in overwrite set: {p}")
    check("portable/" not in plan, "directory entry excluded from overwrite set")
    # the sys/ certs must be updatable (they are NOT under usr/save or usr/title)
    check(not is_protected_path("portable/mlc01/sys/title/x"), "sys/ tree is not protected")
    # a lookalike sibling must NOT be falsely protected
    check(not is_protected_path("portable/mlc01/usr/savedata/x"), "usr/savedata is not falsely protected")

    print("== release JSON parse ==")
    fake = json.dumps({
        "tag_name": "v0.1.8-beta",
        "assets": [
            {"name": BUNDLE_ZIP, "browser_download_url": "https://x/bundle.zip"},
            {"name": HOST_ZIP, "browser_download_url": "https://x/host.zip"},
            {"name": "MH3U_Online_Linux.zip", "browser_download_url": "https://x/linux.zip"},
        ],
    }).encode()
    tag, assets = parse_latest_release(fake)
    check(tag == "v0.1.8-beta", "parsed tag")
    check(assets.get(BUNDLE_ZIP) == "https://x/bundle.zip", "parsed bundle asset URL")
    check(HOST_ZIP in assets, "parsed host asset present")

    print("== servers.json parse ==")
    raw = json.dumps({
        "schema": 1,
        "news": "  Maintenance Sunday 18:00 UTC  ",
        "servers": [
            {"id": "us", "name": "Official (US)", "host": "mh3u.example.org", "status_port": 8080},
            {"id": "ip", "host": "203.0.113.7"},
            {"id": "us", "host": "dup.example.org"},                 # duplicate id
            {"id": "bad", "host": "evil.org/x?y"},                   # not a plain host
            {"id": "bad2", "host": "a b"},
            {"host": "no-id.example.org"},
            {"id": "port", "host": "p.example.org", "status_port": "99999"},
            "not a dict",
        ],
    })
    d = parse_servers(raw)
    ids = [x["id"] for x in d["servers"]]
    check(ids == ["us", "ip", "port"], f"valid entries kept, bad/dup dropped ({ids})")
    check(d["news"] == "Maintenance Sunday 18:00 UTC", "news trimmed")
    check(d["servers"][1]["name"] == "203.0.113.7", "name defaults to host")
    check(d["servers"][0]["status_port"] == 8080, "status_port kept")
    check(d["servers"][2]["status_port"] == 0, "out-of-range status_port -> 0")
    check(parse_servers(b'{"servers": null}') == EMPTY_SERVERS, "null server list -> empty")
    for junk in (b"[1,2]", b"not json"):
        try:
            parse_servers(junk)
            check(False, f"rejects {junk!r}")
        except ValueError:
            check(True, f"rejects {junk!r}")
    check(resolve_host(" 203.0.113.7 ") == "203.0.113.7", "IPv4 host needs no lookup")

    print("== NAT-check probe (loopback) ==")
    import socket
    import struct
    resp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    resp.bind(("127.0.0.1", 0))
    rport = resp.getsockname()[1]

    def answer_once():
        data, addr = resp.recvfrom(64)
        ip_u32 = struct.unpack(">I", socket.inet_aton(addr[0]))[0]
        resp.sendto(struct.pack(">IIII", struct.unpack(">I", data[:4])[0], addr[1], ip_u32, 0),
                    addr)
    t = threading.Thread(target=answer_once, daemon=True)
    t.start()
    got, info = natcheck_probe("127.0.0.1", port=rport, timeout=2)
    check(got and info.startswith("127.0.0.1:"), f"probe gets our address back ({info})")
    resp.close()
    got, info = natcheck_probe("127.0.0.1", port=rport, timeout=0.3, tries=1)
    check(not got, f"no responder -> failure ({info})")

    print("== status line ==")
    check(format_status({"players": 12, "rooms": 3}) == "12 hunters online · 3 rooms",
          "plural status line")
    check(format_status({"players": 1, "rooms": 1}) == "1 hunter online · 1 room",
          "singular status line")
    check(format_status({"players": "x"}) == "status unreadable", "junk status handled")

    print("== Join choice ==")
    srv = [{"id": "us"}, {"id": "eu"}]
    check(initial_join_choice({}, "", srv) == "official:us", "fresh install -> official")
    check(initial_join_choice({}, "", []) == "custom", "no official server -> custom")
    check(initial_join_choice({}, "26.1.2.3", srv) == "custom",
          "old install with a friend's IP stays on it")
    check(initial_join_choice({"join_mode": "official", "server_id": "eu"}, "x", srv)
          == "official:eu", "remembered official server")
    check(initial_join_choice({"join_mode": "official", "server_id": "gone"}, "", srv)
          == "official:us", "removed server -> first official")
    check(initial_join_choice({"join_mode": "official"}, "", []) == "custom",
          "official chosen but list empty -> custom")
    check(initial_join_choice({"join_mode": "custom"}, "", srv) == "custom",
          "remembered friend choice")
    check(is_protected_path("portable/mh3u_launcher.json"), "launcher settings are protected")
    check(not is_protected_path("portable/mh3u_servers_cache.json"), "server cache is not")
    tmp = Path(tempfile.mkdtemp(prefix="mh3u_selftest_"))
    try:
        sp = tmp / "portable" / "mh3u_launcher.json"
        check(read_launcher_settings(sp) == {}, "missing settings -> {}")
        write_launcher_settings(sp, {"join_mode": "official", "server_id": "us"})
        check(read_launcher_settings(sp) == {"join_mode": "official", "server_id": "us"},
              "settings round-trip")
        sp.write_text("[]", encoding="utf-8")
        check(read_launcher_settings(sp) == {}, "non-object settings -> {}")
        cache = tmp / SERVERS_CACHE_REL
        check(load_servers(tmp, fetch=False) == (EMPTY_SERVERS, "none"), "no cache -> none")
        cache.write_text(raw, encoding="utf-8")
        data, source = load_servers(tmp, fetch=False)
        check(source == "cache" and len(data["servers"]) == 3, "offline start uses the cache")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # --- event quests ---
    def qrec(no, filler=b"x" * 40):
        names = b"".join(len(t).to_bytes(4, "little") + t
                         for t in (b"Event", b"Ev", b"Ev", b"Ev", b"Ev"))
        return b"QTDS" + (5).to_bytes(4, "little") + names + no.to_bytes(2, "little") + filler

    def pack(slots=None, header=None):
        """A quest pack; `header` = the pack name its header hash belongs to."""
        data = bytearray(b"H" * PACK_HEADER + bytes(PACK_SLOTS * PACK_SLOT) + bytes(0x14))
        if header:
            data[PACK_NAME_HASH:PACK_NAME_HASH + 4] = pack_hash(header).to_bytes(4, "big")
        for i, (rec, no) in (slots or {}).items():
            o = PACK_HEADER + i * PACK_SLOT
            data[o:o + PACK_SLOT] = _slot_record(rec, no)
        return bytes(data)

    check(quest_record_no(qrec(20350)) == 20350, "quest number read from a record")
    check(quest_record_no(b"NOPE" + bytes(40)) is None, "non-quest -> None")
    good = qrec(20350)
    sha = hashlib.sha256(good).hexdigest()
    ev = parse_events(json.dumps({"quests": [
        {"file": "q_20350.quest", "sha256": sha},
        {"file": "../evil.quest", "sha256": sha},
        {"file": "q_20351.quest"}]}))
    check(ev == [{"file": "q_20350.quest", "sha256": sha}], "event list: unsafe/incomplete dropped")
    check(check_event_record("q_20350.quest", good + bytes(8), hashlib.sha256(good + bytes(8)).hexdigest())
          == good, "valid event record accepted (padding trimmed)")
    for bad, why in ((qrec(20102), "Capcom number"), (qrec(20350), "wrong hash")):
        try:
            check_event_record("q_20350.quest", bad,
                               "0" * 64 if why == "wrong hash" else hashlib.sha256(bad).hexdigest())
            check(False, f"rejects {why}")
        except ValueError:
            check(True, f"rejects {why}")
    check([event_number_ok(n) for n in (20150, 20199, 20250, 20399, 20149, 20200, 20210, 20324)]
          == [True] * 4 + [False] * 4, "low/high/G rank blocks, clear of Capcom's numbers")
    tmp = Path(tempfile.mkdtemp(prefix="mh3u_selftest_"))
    try:
        save = tmp / "portable/mlc01/usr/save/00050000/10118300/user/80000001"
        save.mkdir(parents=True)
        mine = qrec(20301, b"player's own")
        (save / "quest1").write_bytes(pack({0: (mine, 20301)}))
        (save / "quest2").write_bytes(pack())
        (save / "quest3").write_bytes(pack({0: (qrec(20360, b"player-made 20360"), 20360)}))
        (save / "quest4").write_bytes(pack())
        copy = save.with_name("80000001_BACKUP")              # a player's own backup copy
        shutil.copytree(save, copy)
        check(event_save_dirs(tmp) == [save], "finds the US save, skips a backup copy of it")
        shutil.rmtree(copy)
        owned = {}
        a, u, r, notes = sync_event_packs(save, {20350: qrec(20350), 20360: qrec(20360)}, owned)
        q3 = (save / "quest3").read_bytes()
        check((a, u, r) == (1, 0, 0) and any("20360" in n for n in notes),
              "adds new quest, leaves a player's quest with the same number alone")
        check(_slot(q3, 1)[:4] == b"QTDS" and quest_record_no(_slot(q3, 1)) == 20350,
              "first free slot of quest3 used")
        check((save / "quest3.revival_backup").exists(), "pack backed up before the first change")
        check((save / "quest1").read_bytes() == pack({0: (mine, 20301)}), "quest1 untouched")
        a, u, r, _ = sync_event_packs(save, {20350: qrec(20350, b"v2")}, owned)
        check((a, u, r) == (0, 1, 0), "updated in place")
        a, u, r, _ = sync_event_packs(save, {20350: qrec(20350, b"v2")}, owned)
        check((a, u, r) == (0, 0, 0), "no change -> nothing written")
        q3 = bytearray((save / "quest3").read_bytes())
        o = PACK_HEADER + 1 * PACK_SLOT
        q3[o + 100] ^= 0xFF                                  # the player edits our quest
        (save / "quest3").write_bytes(bytes(q3))
        a, u, r, _ = sync_event_packs(save, {}, owned)
        check((a, u, r) == (0, 0, 0) and owned == {}, "an edited slot is no longer ours")
        check(_slot((save / "quest3").read_bytes(), 1)[:4] == b"QTDS", "and is never cleared")
        (save / "quest3").write_bytes(pack())
        owned = {}
        sync_event_packs(save, {20350: qrec(20350)}, owned)
        a, u, r, _ = sync_event_packs(save, {}, owned)
        check((a, u, r) == (0, 0, 1) and not any(_slot((save / "quest3").read_bytes(), 0)),
              "event over -> our slot cleared")
        full = {i: (qrec(20100 + i), 20100 + i) for i in range(PACK_SLOTS)}
        for n in EVENT_PACKS:
            (save / n).write_bytes(pack(full))
        a, u, r, notes = sync_event_packs(save, {20350: qrec(20350)}, {})
        check(a == 0 and any("no free" in n for n in notes), "full packs -> a note, nothing lost")
        # offline: the cached list and quests are used
        cache = tmp / EVENTS_CACHE_REL
        cache.mkdir(parents=True)
        (cache / "events.json").write_text(json.dumps({"quests": [
            {"file": "q_20350.quest", "sha256": sha}]}), encoding="utf-8")
        (cache / "q_20350.quest").write_bytes(good)
        check(load_event_quests(tmp, fetch=False, log=lambda s: None) == {20350: good},
              "offline start uses the cached event quests")
        check(is_protected_path(EVENTS_STATE_REL), "event slot ownership is protected")

        print("== Event quests for the Japanese game ==")
        def s1(text):
            return len(text).to_bytes(4, "little") + text

        def full_rec(no):
            def s5(text):
                return b"".join(s1(text + k) for k in (b"", b"-fr", b"-de", b"-it", b"-es"))
            return (b"QTDS" + (5).to_bytes(4, "little") + s5(b"Event") + no.to_bytes(2, "little")
                    + s5(b"Hunt") + b"\x01\x00" + s5(b"") + b"\x02\x00" + s5(b"Fail") + b"\x03" * 6
                    + s5(b"Client") + s5(b"About") + b"TAIL" * 10)
        want = (b"QTDS" + (5).to_bytes(4, "little") + s1(b"Event") + (20150).to_bytes(2, "little")
                + s1(b"Hunt") + b"\x01\x00" + s1(b"") + b"\x02\x00" + s1(b"Fail") + b"\x03" * 6
                + s1(b"Client") + s1(b"About") + b"TAIL" * 10)
        check(jp_quest_record(full_rec(20150)) == want,
              "a US/EU quest in the JP layout keeps the English text and everything else")
        try:
            jp_quest_record(full_rec(20150)[:60])
            cut = False
        except ValueError:
            cut = True
        check(cut, "a cut-short quest record is refused")
        check(hashlib.sha256(quest_list_xfs([20150, 20250, 20350])).hexdigest()
              == "f4681c641a48114db8cd77574a233061865150f9627868e11c519c0e462fc402",
              "the quest list is byte-identical to the one tested in the JP game")
        jroot = tmp / "jp_bundle"
        qd = jroot / JP_EVENT_REL
        check(install_jp_event_quests(jroot, {20150: full_rec(20150)}, log=lambda s: None) is None
              and not qd.exists(), "no event quest fix pack -> no JP files")
        (jroot / PACKS_REL / EVENT_FIX_PACK).mkdir(parents=True)
        (jroot / PACKS_REL / EVENT_FIX_PACK / "rules.txt").write_text("x", encoding="utf-8")
        logs = []
        two = {20150: full_rec(20150), 20250: full_rec(20250)}
        n = install_jp_event_quests(jroot, two, log=logs.append)
        check(n == 2 and (qd / "q_20150.quest").read_bytes() == want
              and (qd / JP_EVENT_LIST).read_bytes() == quest_list_xfs([20150, 20250])
              and len(logs) == 1, "JP event quests + list written into the pack")
        logs.clear()
        install_jp_event_quests(jroot, two, log=logs.append)
        check(not logs, "a second run changes nothing")
        (qd / "notes.txt").write_text("keep", encoding="utf-8")
        install_jp_event_quests(jroot, {20250: full_rec(20250), 20152: b"QTDS junk",
                                        20151: full_rec(20151)}, log=logs.append)
        check(not (qd / "q_20150.quest").exists() and not (qd / "q_20152.quest").exists()
              and (qd / "notes.txt").exists()
              and (qd / JP_EVENT_LIST).read_bytes() == quest_list_xfs([20250]),
              "a quest off the list is removed, an unreadable one skipped, other files kept")
        check(not (qd / "q_20151.quest").exists(),
              "a Western copy of a quest the JP game has (20151 = its 20101) isn't added")
        jcache = jroot / EVENTS_CACHE_REL
        jcache.mkdir(parents=True)
        jrec = full_rec(20350)
        (jcache / "events.json").write_text(json.dumps({"quests": [
            {"file": "q_20350.quest", "sha256": hashlib.sha256(jrec).hexdigest()}]}),
            encoding="utf-8")
        (jcache / "q_20350.quest").write_bytes(jrec)
        running = globals()["is_running"]
        globals()["is_running"] = lambda exe: False
        try:
            install_event_quests(jroot, log=lambda s: None, fetch=False)
        finally:
            globals()["is_running"] = running
        check((qd / JP_EVENT_LIST).read_bytes() == quest_list_xfs([20350])
              and (qd / "q_20350.quest").is_file(),
              "a bundle with no US/EU save still gets the JP event quests")
        (jroot / CHACHA_JP_DIR).mkdir()
        (jroot / CHACHA_JP_DIR / CHACHA_JP_EXE).write_bytes(b"jp exe")
        globals()["is_running"] = lambda exe: exe == CEMU_EXE   # Cemu open: its pack waits
        try:
            install_event_quests(jroot, log=lambda s: None, fetch=False)
        finally:
            globals()["is_running"] = running
        cq = jroot / CHACHA_JP.quest_rel
        check((cq / JP_EVENT_LIST).read_bytes() == quest_list_xfs([20350])
              and (cq / "q_20350.quest").read_bytes() == jp_quest_record(jrec),
              "Cha-Cha JP gets them in its data folder's content layer (Cemu open or not)")

        print("== Capcom's event quests from the player's game ==")
        def dummy_rec(no):
            names = b"".join(len(t).to_bytes(4, "little") + t for t in [b"DUMMY"] * 5)
            return b"QTDS" + (5).to_bytes(4, "little") + names + no.to_bytes(2, "little") + bytes(40)
        game = tmp / "games" / "MH3U [0005000010118300]"
        qdir = game / "content" / "nativeCafe" / "quest"
        (qdir / "us").mkdir(parents=True)
        (game / "meta").mkdir()
        (game / "meta" / "meta.xml").write_text(
            '<?xml version="1.0"?><menu><title_id type="hexBinary" length="8">0005000010118300'
            '</title_id></menu>', encoding="utf-8")
        (qdir / "us" / "q_20102.quest").write_bytes(qrec(20102, b"capcom 20102"))
        (qdir / "us" / "q_20103.quest").write_bytes(qrec(20999))          # wrong number inside
        (qdir / "us" / "q_20204.quest").write_bytes(dummy_rec(20204))      # collab placeholder
        (qdir / "us" / "q_20310.quest").write_bytes(dummy_rec(20310))
        got = game_event_quests(qdir)
        (qdir / "us" / "q_61003.quest").write_bytes(qrec(61003, b"challenge 4"))
        got = game_event_quests(qdir)
        check(sorted(got) == [20102, 61003] and got[20102] == qrec(20102, b"capcom 20102"),
              "real Capcom event + Challenge quests are read (wrong number, DUMMY skipped)")
        (qdir / "us" / "q_61003.quest").unlink()
        got = game_event_quests(qdir)
        check(find_west_game(tmp) is None, "no settings -> game not found")
        cs = tmp / CEMU_SETTINGS_REL
        cs.write_text('<content>\n    <GamePaths>\n        <Entry>%s</Entry>\n    </GamePaths>\n'
                      '    <GraphicPack/>\n</content>\n' % (tmp / "games").as_posix(), encoding="utf-8")
        check(find_west_game(tmp) == qdir, "found through Cemu's Game Paths")
        cs.write_text('<content>\n    <RecentLaunchFiles>\n        <Entry>%s</Entry>\n'
                      '    </RecentLaunchFiles>\n</content>\n'
                      % (game / "code" / "x.rpx").as_posix(), encoding="utf-8")
        check(find_west_game(tmp) == qdir, "found through a recently launched rpx")
        for n in EVENT_PACKS:
            (save / n).write_bytes(pack())
        (save / "quest1").write_bytes(pack({0: (qrec(20103, b"old download"), 20103)}))
        owned = {}
        a, u, r, notes = sync_event_packs(save, {20102: got[20102], 20103: qrec(20103)}, owned)
        check((a, r) == (1, 0) and not notes, "adds 20102; a downloaded 20103 stays, without a note")
        a, u, r, _ = sync_event_packs(save, {}, owned, keep=set(GAME_EVENT_NOS))
        check((a, u, r) == (0, 0, 0) and len(owned) == 1, "game not found -> its quests stay")
        a, u, r, _ = sync_event_packs(save, {}, owned)
        check(r == 1 and not owned, "no longer wanted -> removed")

        print("== event packs, renamed copies, no gaps ==")
        def nos(n, k=4):
            d = (save / n).read_bytes()
            return [quest_record_no(_slot(d, i)) if _slot(d, i)[:4] == b"QTDS" else None for i in range(k)]
        def slot_sha(rec, no):
            return hashlib.sha256(_slot_record(rec, no)).hexdigest()
        check([pack_hash(n) for n in SAVE_PACKS] == [0xFFB38277, 0x66BAD3CD, 0x11BDE35B, 0x8FD976F8],
              "pack name hashes match real save files")
        check(pack_copied_from("quest2", pack(header="quest1")) == "quest1"
              and pack_copied_from("quest2", pack(header="quest2")) is None
              and pack_copied_from("quest2", pack()) is None, "a renamed copy is recognised by its header")
        for n in EVENT_PACKS + ("quest4",):
            (save / n).write_bytes(pack())
        (save / "quest2").write_bytes(pack({0: (qrec(20102, b"player"), 20102)}, header="quest2"))
        owned = {}
        a, u, r, notes = sync_event_packs(save, {20102: got[20102], 20250: qrec(20250), 20350: qrec(20350)},
                                          owned)
        check(a == 2 and nos("quest3") == [20250, 20350, None, None] and nos("quest2")[0] == 20102
              and not notes, "a Capcom quest the player already has in quest2 isn't added again")
        a, u, r, _ = sync_event_packs(save, {20350: qrec(20350)}, owned)
        check(r == 1 and nos("quest3") == [20350, None, None, None]
              and set(owned) == {"quest3/0"}, "removing a quest closes the gap")
        copied = pack({0: (qrec(20102, b"player"), 20102)}, header="quest1")
        (save / "quest2").write_bytes(copied)
        (save / "quest3").write_bytes(pack())
        owned = {}
        a, u, r, notes = sync_event_packs(save, {20102: got[20102]}, owned)
        check(a == 1 and nos("quest3")[0] == 20102 and (save / "quest2").read_bytes() == copied
              and any("quest2" in n and "quest1" in n for n in notes),
              "quest2 that is a renamed quest1 is skipped like the game does: 20102 added, quest2 untouched")
        (save / "quest3").write_bytes(pack({0: (qrec(20350), 20350)}))
        (save / "quest1").write_bytes(pack(full))
        (save / "quest2").write_bytes(pack())
        owned = {"quest3/0": {"no": 20350, "sha256": slot_sha(qrec(20350), 20350)}}
        a, u, r, _ = sync_event_packs(save, {20350: qrec(20350), 20250: qrec(20250), 20150: qrec(20150)}, owned)
        check(a == 2 and nos("quest3")[:3] == [20350, 20150, 20250], "quest3 fills first")
        (save / "quest3").write_bytes(pack(full))
        owned = {}
        a, u, r, _ = sync_event_packs(save, {20350: qrec(20350)}, owned)
        check(a == 1 and nos("quest2")[0] == 20350 and list(owned) == ["quest2/0"],
              "quest2 is used when quest3 and quest1 are full")
        for n in EVENT_PACKS:
            (save / n).write_bytes(pack())
        (save / "quest3").write_bytes(pack({2: (qrec(20360, b"player"), 20360)}))
        owned = {}
        sync_event_packs(save, {20350: qrec(20350)}, owned)
        check(nos("quest3") == [20350, 20360, None, None] and list(owned) == ["quest3/0"]
              and _slot((save / "quest3").read_bytes(), 1) == _slot_record(qrec(20360, b"player"), 20360),
              "a player's quest behind a gap moves up, unchanged")
        for n in EVENT_PACKS:
            (save / n).write_bytes(pack())
        (save / "quest4").write_bytes(pack({0: (qrec(61001, b"player's CQ2"), 61001)}))
        owned = {}
        a, u, r, notes = sync_event_packs(save, {61000: qrec(61000), 61001: qrec(61001), 20102: got[20102]}, owned)
        check(a == 2 and nos("quest4") == [61001, 61000, None, None] and nos("quest3")[0] == 20102
              and not notes, "Challenge Quests go into quest4 only; the player's own CQ2 stays")
        (save / "quest4").write_bytes(pack())
        owned = {"quest3/2": {"no": 20350, "sha256": slot_sha(qrec(20350), 20350)}}
        (save / "quest3").write_bytes(pack({0: (qrec(20350), 20350)}))   # Quest Studio moved it up
        a, u, r, _ = sync_event_packs(save, {20350: qrec(20350, b"v2")}, owned)
        check((a, u, r) == (0, 1, 0) and list(owned) == ["quest3/0"]
              and _slot((save / "quest3").read_bytes(), 0) == _slot_record(qrec(20350, b"v2"), 20350),
              "a quest of ours moved by Quest Studio is found again and still updated")
        (save / "quest2").write_bytes(pack({3: (qrec(20150), 20150)}))
        (save / "quest3").write_bytes(pack())
        owned = {"quest2/3": {"no": 20150, "sha256": slot_sha(qrec(20150), 20150)}}
        a, u, r, _ = sync_event_packs(save, {20150: qrec(20150)}, owned)
        check((a, u, r) == (0, 0, 0) and list(owned) == ["quest2/0"] and nos("quest2")[0] == 20150
              and nos("quest3") == [None] * 4, "our quest in quest2 stays there (moved up to close the gap)")
        (save / "quest2").write_bytes(pack({3: (qrec(20150), 20150)}, header="quest1"))
        owned = {"quest2/3": {"no": 20150, "sha256": slot_sha(qrec(20150), 20150)}}
        a, u, r, _ = sync_event_packs(save, {20150: qrec(20150)}, owned)
        check((a, u, r) == (0, 1, 0) and list(owned) == ["quest3/0"] and nos("quest2") == [None] * 4,
              "our quest in a renamed-copy quest2 moves to quest3")
        (save / "quest2").write_bytes(pack({0: (qrec(20102), 20102)}, header="quest1"))
        (save / "quest3").write_bytes(pack())
        owned = {"quest2/0": {"no": 20102, "sha256": slot_sha(qrec(20102), 20102)}}
        sync_event_packs(save, {}, owned, keep=set(GAME_EVENT_NOS))
        check(list(owned) == ["quest3/0"]
              and _slot((save / "quest3").read_bytes(), 0) == _slot_record(qrec(20102), 20102),
              "game files unreadable: our copy in a renamed-copy quest2 still moves, unchanged")

        print("== always-on graphic packs ==")
        fix = f'<Entry filename="graphicPacks/{ALWAYS_ON_PACKS[0]}/rules.txt"/>'
        empty = "<content>\n    <GraphicPack/>\n    <Graphic/>\n</content>\n"
        out = enable_pack_entry(empty, ALWAYS_ON_PACKS[0])
        check(out == "<content>\n    <GraphicPack>\n        " + fix + "\n    </GraphicPack>\n"
              "    <Graphic/>\n</content>\n", "added to an empty <GraphicPack/>")
        listed = ('<c>\r\n    <GraphicPack>\r\n        <Entry filename="graphicPacks/A/rules.txt">\r\n'
                  '            <Preset/>\r\n        </Entry>\r\n    </GraphicPack>\r\n</c>\r\n')
        out = enable_pack_entry(listed, ALWAYS_ON_PACKS[0])
        check(out == listed.replace("        </Entry>\r\n", "        </Entry>\r\n        " + fix + "\r\n"),
              "added after the other packs, keeping CRLF")
        check(enable_pack_entry(out, ALWAYS_ON_PACKS[0]) == out, "already on -> unchanged")
        off = out.replace(fix, fix[:-2] + ' disabled="true"/>')
        check(enable_pack_entry(off, ALWAYS_ON_PACKS[0]) == out, "disabled=\"true\" removed")
        check(enable_pack_entry("<content/>", ALWAYS_ON_PACKS[0]) is None, "no section -> None")
        cs.write_text(empty, encoding="utf-8")
        ensure_packs_enabled(tmp, log=lambda s: None)
        check(cs.read_text(encoding="utf-8") == empty, "pack not in the bundle -> settings untouched")
        pdir = tmp / PACKS_REL / ALWAYS_ON_PACKS[0]
        pdir.mkdir(parents=True)
        (pdir / "rules.txt").write_text("[Definition]\n", encoding="utf-8")
        lines = []
        ensure_packs_enabled(tmp, log=lines.append)
        check(fix in cs.read_text(encoding="utf-8") and len(lines) == 1, "pack in the bundle -> turned on")
        check(eventfix_names is not None, "eventfix_names module present (bundled into the exe)")
        if eventfix_names is not None:
            shipped = ("x\n_eqfUNames:\n.int 0\n.align 4\n\n0x02070000 = nop\n"
                       "_eqfENames:\n.int 0\n.align 4\n\ny\n")
            check(eventfix_names.localize(shipped.replace("\n", "\r\n"), qdir)
                  == eventfix_names.localize(shipped, qdir).replace("\n", "\r\n"),
                  "event fix names: a CRLF copy of the pack keeps CRLF")
            (pdir / "patch_eventquest.asm").write_bytes(shipped.encode("ascii"))
            (qdir / "us" / "q_20102.quest").write_bytes(b"QTDS" + (5).to_bytes(4, "little") + b"".join(
                len(t).to_bytes(4, "little") + t for t in [b"Streaking"] * 5) + (20102).to_bytes(2, "little")
                + b"".join((len(t).to_bytes(4, "little") + t) * 5 + bytes(2) for t in (b"Slay", b"", b"Fail"))
                + bytes(4) + b"".join(len(t).to_bytes(4, "little") + t for t in [b"Client"] * 5 + [b"Desc"] * 5))
            localize_event_fix(tmp, qdir, log=lines.append)
            asm = (pdir / "patch_eventquest.asm").read_text(encoding="ascii")
            check(asm.count(".int 10\n") == 2 and asm.count(".int 0x4E86,") == 2
                  and asm.startswith("x\n") and "0x02070000 = nop\n" in asm and asm.endswith("y\n"),
                  "event fix names: 20102 from the game + our 9, rest of the pack kept")
            localize_event_fix(tmp, qdir, log=lines.append)
            check((pdir / "patch_eventquest.asm").read_text(encoding="ascii") == asm and len(lines) == 2,
                  "event fix names: second run changes nothing")

        print("== Update now keeps Cemu's settings ==")
        import xml.etree.ElementTree as ET
        fps = ('<Entry filename="graphicPacks/MH3U_FPS_Cap/rules.txt">\n            <Preset>\n'
               '                <preset>60 FPS (normalized beta)</preset>\n            </Preset>\n'
               '        </Entry>')
        new = ('<?xml version="1.0" encoding="UTF-8"?>\n<content>\n    <GraphicPack>\n        '
               + fix + "\n        " + fps + "\n    </GraphicPack>\n    <Graphic>\n        <api>1</api>\n"
               "    </Graphic>\n    <AccountService>\n        <SelectedService PersistentId=\"2147483649\""
               " Service=\"1\"/>\n    </AccountService>\n</content>\n")
        mine = ('<?xml version="1.0" encoding="UTF-8"?>\r\n<content>\r\n    <GraphicPack>\r\n'
                '        <Entry filename="graphicPacks/MH3U_LocLac/rules.txt"/>\r\n        '
                + fix.replace("/>", ' disabled="true"/>') + "\r\n    </GraphicPack>\r\n    <Graphic>\r\n"
                "        <api>0</api>\r\n    </Graphic>\r\n</content>\r\n")
        out = merge_cemu_settings(mine, new)
        check(out is not None and "<api>0</api>" in out and "MH3U_LocLac" in out
              and out.count("MH3U_EventQuestFix") == 1 and 'disabled="true"' in out,
              "settings: the player's graphics, packs and unticked packs are kept")
        check(out is not None and "60 FPS (normalized beta)" in out and "\n" not in out.replace("\r\n", ""),
              "settings: a pack new in the update is added with its preset, keeping CRLF")
        try:
            ET.fromstring(out.encode("utf-8"))
            parsed = True
        except (ET.ParseError, AttributeError):
            parsed = False
        check(parsed, "settings: the merged file is still well-formed XML")
        check(merge_cemu_settings(out, new) == out, "settings: second update changes nothing")
        check(out is not None and 'PersistentId="2147483649" Service="1"' in out,
              "settings: no network service for the account -> the bundle's (Nintendo)")
        other = mine.replace("</content>", '    <AccountService>\r\n        <SelectedService '
                             'PersistentId="2147483649" Service="2"/>\r\n    </AccountService>\r\n</content>')
        out2 = merge_cemu_settings(other, new)
        check(out2 is not None and 'Service="2"' in out2 and 'Service="1"' not in out2,
              "settings: a network service the player picked is kept")
        off30 = other.replace('Service="2"', 'Service="1"').replace("    </GraphicPack>", '        <Entry filename="graphicPacks\\MH3U_FPS_Cap\\rules.txt"'
                             ' disabled="true">\r\n            <Preset>\r\n                <preset>30 FPS'
                             '</preset>\r\n            </Preset>\r\n        </Entry>\r\n    </GraphicPack>')
        check(merge_cemu_settings(off30, new) == off30, "settings: a pack the player set up stays as they left it")
        bare = '<?xml version="1.0"?>\n<content>\n    <GraphicPack/>\n</content>\n'
        out = merge_cemu_settings(bare, new)
        check(out is not None and fix in out and "60 FPS" in out, "settings: empty <GraphicPack/> gets both")
        check(merge_cemu_settings("", new) is None and merge_cemu_settings("<content", new) is None,
              "settings: an empty or broken file is replaced by the update's")
        up = tmp / "update_test"
        (up / "portable").mkdir(parents=True)
        zpath = tmp / "update_test.zip"
        with zipfile.ZipFile(zpath, "w") as z:
            z.writestr("portable/settings.xml", new)
            z.writestr("version.txt", "v9.9.9\n")
        (up / CEMU_SETTINGS_REL).write_bytes(mine.encode("utf-8"))
        lines = []
        apply_update_zip(zpath, up, log=lines.append)
        check((up / CEMU_SETTINGS_REL).read_bytes().decode("utf-8") == merge_cemu_settings(mine, new)
              and (up / "version.txt").is_file() and len(lines) == 1,
              "Update now: settings.xml merged, other files written")
        (up / CEMU_SETTINGS_REL).unlink()
        apply_update_zip(zpath, up, log=lines.append)
        check((up / CEMU_SETTINGS_REL).read_text(encoding="utf-8") == new,
              "Update now: no settings.xml yet -> the update's")

        print("== Copy my logs ==")
        s = scrub("to 26.10.20.30:1223 via 192.168.1.5, local 127.0.0.1, driver 31.0.101.5590, "
                  r"C:\Users\Bob\Desktop\MH3U and c:/users/bob/x, Bob's game, Bobby", home=r"C:\Users\Bob",
                  user="Bob")
        check(s == r"to 26.x.x.x:1223 via 192.x.x.x, local 127.0.0.1, driver 31.0.101.5590, "
                   r"%USERPROFILE%\Desktop\MH3U and %USERPROFILE%/x, <user>'s game, Bobby",
              "scrub: addresses cut to their first number, user name and home folder hidden")
        sr = tmp / "report_test"
        (sr / "portable").mkdir(parents=True)
        (sr / CEMU_SETTINGS_REL).write_text(new.replace("</content>", "<CustomTextures>\n<Entry>"
                                            "0005000010118300|enabled|1</Entry>\n</CustomTextures>\n</content>"),
                                            encoding="utf-8")
        (sr / CEMU_LOG_REL).write_text("".join(f"line {i} 8.8.{i % 200}.4\n" for i in range(500)),
                                       encoding="utf-8")
        (sr / SRVFILE_REL).write_text("26.1.2.3\n", encoding="utf-8")
        rep = support_report(sr, "[MH3U Online] launching\n", "", head=5, tail=10)
        check("Graphic packs on: MH3U_EventQuestFix, MH3U_FPS_Cap (60 FPS (normalized beta))" in rep
              and "Graphics API: Vulkan" in rep and "Custom textures: on" in rep,
              "report: graphic packs, presets, API and textures from settings.xml")
        check("a friend's server (26.x.x.x)" in rep and "8.8." not in rep and "26.1.2.3" not in rep,
              "report: no full IP address anywhere")
        check("first 5 and last 10 of 500 lines" in rep and "line 4 8.x.x.x" in rep
              and "line 499 8.x.x.x" in rep and "line 5 " not in rep and "[MH3U Online] launching" in rep,
              "report: start and end of Cemu's log, and this session's launcher lines")

        print("== Cha-Cha ==")
        top = "Cha-Cha-0.3.0-windows-x64/"
        plan = plan_chacha_files([top, top + "Cha-Cha.exe", top + "data/", top + "data/mh3u_server.txt",
                                  top + "data/new.txt", top + "../evil.txt"],
                                 lambda rel: rel == "data/mh3u_server.txt")
        check(plan == [(top + "Cha-Cha.exe", "Cha-Cha.exe"), (top + "data/new.txt", "data/new.txt")],
              "Cha-Cha zip: top folder dropped, the player's data kept, unsafe paths skipped")
        check([r for _, r in plan_chacha_files(["Cha-Cha.exe", "SDL3.dll"], lambda r: False)]
              == ["Cha-Cha.exe", "SDL3.dll"], "Cha-Cha zip without a top folder")
        cr = tmp / "chacha_test"
        cr.mkdir()
        zpath = tmp / CHACHA_ZIP

        def chacha_zip(exe):
            with zipfile.ZipFile(zpath, "w") as zf:
                zf.writestr(top + "Cha-Cha.exe", exe)
                zf.writestr(top + "portable.txt", "portable")
                zf.writestr(top + "data/mh3u_server.txt", "163.0.0.1\n")
        chacha_zip(b"exe v1")
        check(not chacha_installed(cr), "Cha-Cha not installed yet")
        check(apply_chacha_zip(zpath, cr, "sha256:aaa", log=lambda s: None) == 3
              and chacha_installed(cr) and read_chacha_asset(cr) == "sha256:aaa"
              and (cr / CHACHA_SRVFILE_REL).read_text() == "163.0.0.1\n", "Cha-Cha unpacked into ChaCha/")
        (cr / CHACHA_SRVFILE_REL).write_text("26.1.2.3\n", encoding="utf-8")
        chacha_zip(b"exe v2")
        apply_chacha_zip(zpath, cr, "sha256:bbb", log=lambda s: None)
        check((cr / CHACHA_DIR / CHACHA_EXE).read_bytes() == b"exe v2"
              and (cr / CHACHA_SRVFILE_REL).read_text() == "26.1.2.3\n"
              and read_chacha_asset(cr) == "sha256:bbb", "Cha-Cha update: program replaced, data kept")
        with zipfile.ZipFile(zpath, "w") as zf:
            zf.writestr("readme.txt", "no program")
        try:
            apply_chacha_zip(zpath, cr, "sha256:ccc", log=lambda s: None)
            check(False, "a zip without Cha-Cha.exe is refused")
        except ValueError:
            check(read_chacha_asset(cr) == "sha256:bbb", "a zip without Cha-Cha.exe is refused")
        ids = release_asset_ids(json.dumps({"tag_name": "v1", "assets": [
            {"name": CHACHA_ZIP, "digest": "sha256:bbb", "size": 5},
            {"name": BUNDLE_ZIP, "size": 7, "updated_at": "2026-11-29T00:00:00Z"}]}).encode())
        check(ids == {CHACHA_ZIP: "sha256:bbb", BUNDLE_ZIP: "7@2026-11-29T00:00:00Z"},
              "release asset ids: digest, else size + upload time")
        check(not chacha_update_needed(cr, ids), "same Cha-Cha build: no update")
        check(chacha_update_needed(cr, {CHACHA_ZIP: "sha256:ddd"}), "another Cha-Cha build: update")
        check(not chacha_update_needed(tmp / "nowhere", {CHACHA_ZIP: "sha256:ddd"}),
              "no Cha-Cha installed: nothing to update")
        check(not chacha_update_needed(cr, {}), "release without Cha-Cha: nothing to update")

        def wua(path, tops):
            names, offs = b"", []
            for t in tops:
                offs.append(len(names))
                names += bytes([len(t)]) + t.encode()
            tree = struct.pack(">IIII", 0x7FFFFFFF, 1, len(tops), 0)
            tree += b"".join(struct.pack(">IIII", o, 0, 0, 0) for o in offs)
            body = b"\0" * 16
            secs = [(0, 16), (16, 0), (16, len(names)), (16 + len(names), len(tree)), (0, 0), (0, 0)]
            total = len(body) + len(names) + len(tree) + 144
            foot = b"".join(struct.pack(">QQ", o, n) for o, n in secs) + bytes(32)
            foot += struct.pack(">QII", total, 0x61BF3A01, 0x169F52D6)
            Path(path).write_bytes(body + names + tree + foot)
        wpath = tmp / "games2" / "MH3U.wua"
        wpath.parent.mkdir()
        wua(wpath, ["0005000010118300_v0", "0005000E10118300_v32"])
        check(wua_titles(wpath) == ["0005000010118300_v0", "0005000e10118300_v32"], "a .wua's titles")
        check(wua_titles(cr / CHACHA_DIR / CHACHA_EXE) == [], "not a .wua")

        def meta(folder, tid, ver):
            (folder / "meta").mkdir(parents=True)
            (folder / "content").mkdir()
            (folder / "meta" / "meta.xml").write_text(
                '<?xml version="1.0"?><menu><title_version type="unsignedInt" length="4">%d'
                '</title_version><title_id type="hexBinary" length="8">%s</title_id></menu>'
                % (ver, tid), encoding="utf-8")
        gr = tmp / "us_games"
        meta(gr / "MH3U [Game]", "0005000010118300", 0)
        meta(gr / "MH3U [Update]", "0005000010118300", 31)          # as in real dumps
        cands = [gr / "MH3U [Game]", gr / "MH3U [Update]"]
        check(find_chacha_game(cr, cands) == ([], True, 31, "us"),
              "Cha-Cha: an update that isn't v32 is named")
        (gr / "MH3U [Update]" / "meta" / "meta.xml").write_text(
            '<menu><title_version>32</title_version><title_id>0005000E10118300</title_id></menu>',
            encoding="utf-8")
        check(find_chacha_game(cr, cands) == (cands, True, 32, "us"), "Cha-Cha: game + v32 update folders")
        check(find_chacha_game(cr, [wpath] + cands)[0] == [wpath], "Cha-Cha: a .wua with both")
        check(find_chacha_game(cr, [gr / "MH3U [Update]"]) == ([], False, 32, "us"), "Cha-Cha: no game")
        er = tmp / "eu_games"
        meta(er / "MH3U EU [Game]", "0005000010117200", 0)
        meta(er / "MH3U EU [Update]", "0005000e10117200", 32)
        ecands = [er / "MH3U EU [Game]", er / "MH3U EU [Update]"]
        check(find_chacha_game(cr, ecands) == (ecands, True, 32, "eu"), "Cha-Cha: the European game")
        check(find_chacha_game(cr, ecands + cands) == (cands, True, 32, "us"),
              "Cha-Cha: the US game first when there are both")
        check(find_chacha_game(cr, ecands[:1] + cands[:1]) == ([], True, None, "us"),
              "Cha-Cha: two games without updates: the US one is named")
        ewua = tmp / "games2" / "MH3U_EU.wua"
        wua(ewua, ["0005000010117200_v0", "0005000E10117200_v32"])
        check(find_chacha_game(cr, [ewua]) == ([ewua], True, 32, "eu"), "Cha-Cha: a European .wua")
        (cr / "portable").mkdir()
        (cr / CEMU_SETTINGS_REL).write_text(
            '<content>\n    <GamePaths>\n        <Entry>%s</Entry>\n    </GamePaths>\n</content>\n'
            % gr.as_posix(), encoding="utf-8")
        check(find_chacha_game(cr)[0] == cands, "Cha-Cha: the US game found through Cemu's Game Paths")
        eroot = tmp / "eu_root"
        (eroot / "portable").mkdir(parents=True)
        (eroot / CEMU_SETTINGS_REL).write_text(
            '<content>\n    <GamePaths>\n        <Entry>%s</Entry>\n    </GamePaths>\n</content>\n'
            % er.as_posix(), encoding="utf-8")
        (eroot / CEMU_EU_SAVE_REL).mkdir(parents=True)
        for n in ("system", "user1"):
            (eroot / CEMU_EU_SAVE_REL / n).write_bytes(b"eu " + n.encode())
        lines = []
        setup_chacha(eroot, log=lines.append)
        check(chacha_game_lines((eroot / CHACHA_CONFIG_REL).read_text()) == [str(c) for c in ecands]
              and (eroot / CHACHA_SAVE_REL / "user1").read_bytes() == b"eu user1"
              and any(CEMU_EU_SAVE_REL in line for line in lines),
              "Cha-Cha setup: the European game and its Cemu save")
        cfg = chacha_config_with_games("# old comment\ngame=D:\\old\nrender_scale=1.5\n\n",
                                       ["D:\\g", "D:\\u"])
        check(cfg == CHACHA_CONFIG_HEAD + "game=D:\\g\ngame=D:\\u\nrender_scale=1.5\n"
              and chacha_game_lines(cfg) == ["D:\\g", "D:\\u"], "Cha-Cha config.ini game lines")
        check(not chacha_has_game(cr), "Cha-Cha has no game yet")
        cemu_save = cr / CEMU_US_SAVE_REL
        cemu_save.mkdir(parents=True)
        for n in ("system", "user1", "quest1", "quest3", "user1.BACKUP", "x.bak", "quest3.pre_20204"):
            (cemu_save / n).write_bytes(n.encode())
        os.environ["MH3U_NOLAUNCH"] = "1"
        try:
            lines = []
            check(run_chacha_flow(cr, "26.9.9.9", log=lines.append), "Cha-Cha join flow")
        finally:
            os.environ.pop("MH3U_NOLAUNCH", None)
        got = sorted(e.name for e in (cr / CHACHA_SAVE_REL).iterdir())
        check(chacha_has_game(cr) and chacha_game_lines((cr / CHACHA_CONFIG_REL).read_text())
              == [str(c) for c in cands] and (cr / CHACHA_SRVFILE_REL).read_text() == "26.9.9.9\n"
              and got == ["quest1", "quest3", "system", "user1"],
              "Cha-Cha join: game lines written, server saved, Cemu save copied (no backups)")
        (cemu_save / "user1").write_bytes(b"newer")
        check(copy_save_once(cemu_save, cr / CHACHA_SAVE_REL) == 0
              and (cr / CHACHA_SAVE_REL / "user1").read_bytes() == b"user1",
              "the Cemu save is copied once only")
        check(any(save_is_chacha(cr, d) for d in event_save_dirs(cr)), "Cha-Cha's save gets event quests")
        (cr / CHACHA_LOG_REL).write_text("cha-cha line 1\n", encoding="utf-8")
        rep = support_report(cr)
        check("Cha-Cha: ? | plays with: cemu | game set | server 26.x.x.x" in rep
              and "cha-cha line 1" in rep, "report: Cha-Cha's setup and log")

        print("== Cha-Cha JP ==")
        jr = tmp / "jp_root"
        jzip = tmp / CHACHA_JP_ZIP
        jtop = "Cha-Cha-JP-0.1.0-windows-x64/"
        with zipfile.ZipFile(jzip, "w") as zf:
            zf.writestr(jtop + CHACHA_JP_EXE, b"jp exe")
            zf.writestr(jtop + "portable.txt", "portable")
            zf.writestr(jtop + "data/mh3u_server.txt", "163.0.0.1\n")
        check(not chacha_installed(jr, CHACHA_JP), "Cha-Cha JP not installed yet")
        check(apply_chacha_zip(jzip, jr, "sha256:jjj", log=lambda s: None, kind=CHACHA_JP) == 3
              and chacha_installed(jr, CHACHA_JP) and not chacha_installed(jr)
              and read_chacha_asset(jr, CHACHA_JP) == "sha256:jjj" and read_chacha_asset(jr) == ""
              and (jr / CHACHA_JP.srvfile_rel).read_text() == "163.0.0.1\n",
              "Cha-Cha JP unpacked into ChaChaJP/, apart from Cha-Cha")
        chacha_zip(b"us exe")
        try:
            apply_chacha_zip(zpath, jr, "sha256:us", log=lambda s: None, kind=CHACHA_JP)
            check(False, "a Cha-Cha (US) zip isn't taken for Cha-Cha JP")
        except ValueError:
            check(read_chacha_asset(jr, CHACHA_JP) == "sha256:jjj",
                  "a Cha-Cha (US) zip isn't taken for Cha-Cha JP")
        check(chacha_update_needed(jr, {CHACHA_JP_ZIP: "sha256:kkk"}, CHACHA_JP)
              and not chacha_update_needed(jr, {CHACHA_JP_ZIP: "sha256:jjj"}, CHACHA_JP)
              and not chacha_update_needed(jr, {CHACHA_ZIP: "sha256:kkk"}, CHACHA_JP)
              and not chacha_update_needed(jr, {CHACHA_JP_ZIP: "sha256:kkk"}),
              "Cha-Cha JP updates from its own release asset")
        jg = tmp / "jp_games"
        meta(jg / "MH3G [Game]", "0005000010104D00", 0)
        meta(jg / "MH3G [Update]", "0005000E10104D00", 96)
        jcands = [jg / "MH3G [Game]", jg / "MH3G [Update]"]
        check(find_chacha_game(jr, jcands + cands, kind=CHACHA_JP) == (jcands, True, 96, "jp")
              and find_chacha_game(jr, jcands + cands)[0] == cands,
              "Cha-Cha JP: the Japanese game + v96 (Cha-Cha still takes the US one)")
        jwua = tmp / "games2" / "MH3G.wua"
        wua(jwua, ["0005000010104D00_v0", "0005000E10104D00_v96"])
        check(find_chacha_game(jr, [wpath, jwua], kind=CHACHA_JP) == ([jwua], True, 96, "jp"),
              "Cha-Cha JP: a Japanese .wua")
        jr2 = tmp / "jp_root2"
        meta(jr2 / "portable" / "mlc01" / "usr" / "title" / "00050000" / "10104d00",
             "0005000010104d00", 0)
        lines = []
        setup_chacha(jr2, log=lines.append, kind=CHACHA_JP)
        check(not chacha_has_game(jr2, CHACHA_JP) and any("v96" in line for line in lines),
              "Cha-Cha JP: a Japanese game without its v96 update is named")
        mlc = jr / "portable" / "mlc01" / "usr" / "title"
        meta(mlc / "00050000" / "10104d00", "0005000010104d00", 0)
        meta(mlc / "0005000e" / "10104d00", "0005000e10104d00", 96)
        for rel, tag in ((CEMU_JP_SAVE_REL, b"jp "), (CEMU_US_SAVE_REL, b"us ")):
            (jr / rel).mkdir(parents=True)
            for n in ("system", "user1"):
                (jr / rel / n).write_bytes(tag + n.encode())
        os.environ["MH3U_NOLAUNCH"] = "1"
        try:
            check(run_chacha_flow(jr, "26.8.8.8", log=lambda s: None, kind=CHACHA_JP),
                  "Cha-Cha JP join flow")
        finally:
            os.environ.pop("MH3U_NOLAUNCH", None)
        jcfg = (jr / CHACHA_JP.config_rel).read_text(encoding="utf-8")
        check(jcfg.startswith(CHACHA_JP_CONFIG_HEAD)
              and chacha_game_lines(jcfg) == [str(mlc / "00050000" / "10104d00"),
                                              str(mlc / "0005000e" / "10104d00")]
              and (jr / CHACHA_JP.save_rel / "user1").read_bytes() == b"jp user1"
              and (jr / CHACHA_JP.srvfile_rel).read_text() == "26.8.8.8\n"
              and not (jr / CHACHA_SAVE_REL).exists(),
              "Cha-Cha JP join: the Japanese game from Cemu's titles, its Cemu save, the server")
        check(is_protected_path(os.path.join(CHACHA_JP.data_rel, "save", "80000001", "user1")),
              "Cha-Cha JP's data is protected from bundle updates")
        rep = support_report(jr)
        check("Cha-Cha JP: ? | game set | server 26.x.x.x" in rep, "report: Cha-Cha JP's setup")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("== translations ==")
    import ast
    import string

    def fields(text):
        return sorted(f for _, f, _, _ in string.Formatter().parse(text) if f)
    gaps, bad = [], []
    for en, tr in STRINGS.items():
        for code, _ in LANGUAGES[1:]:
            if not tr.get(code):
                gaps.append(f"{code} {en[:40]!r}")
            elif fields(tr[code]) != fields(en):
                bad.append(f"{code} {en[:40]!r}")
    check(len(LANGUAGES) == 6 and STRINGS, f"{len(LANGUAGES)} languages, {len(STRINGS)} texts")
    check(not gaps, "every text has all five translations" + (": missing " + "; ".join(gaps[:5]) if gaps else ""))
    check(not bad, "translations keep the English {fields}" + (": " + "; ".join(bad[:5]) if bad else ""))
    src = Path(__file__)
    if src.suffix == ".py" and src.exists():          # source run (the frozen exe has no .py)
        calls = [n for n in ast.walk(ast.parse(src.read_text(encoding="utf-8")))
                 if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "T"]
        check(all(n.args and isinstance(n.args[0], ast.Constant) for n in calls),
              f"all {len(calls)} T() calls pass literal English text")
        used = {n.args[0].value for n in calls if n.args and isinstance(n.args[0], ast.Constant)}
        missing, unused = sorted(used - set(STRINGS)), sorted(set(STRINGS) - used)
        check(not missing, "every T() text is in launcher_i18n.py"
              + (": " + "; ".join(repr(m[:40]) for m in missing[:5]) if missing else ""))
        check(not unused, "launcher_i18n.py has no unused texts"
              + (": " + "; ".join(repr(u[:40]) for u in unused[:5]) if unused else ""))
    before = _lang
    set_language("ja")
    check(format_status({"players": 2, "rooms": 1}) == "オンライン 2人・1部屋", "Japanese status line")
    check(T("{n} rooms", n=3) == "3部屋", "T() fills fields in the translation")
    set_language("xx")
    check(_lang == "en", "unknown language falls back to English")
    set_language(before)
    check(system_language() in dict(LANGUAGES), f"system language -> {system_language()}")

    print()
    print("SELFTEST", "PASSED" if ok else "FAILED")
    return 0 if ok else 1


# ===========================================================================
# GUI  (tkinter — imported lazily so --selftest works without a display)
# ===========================================================================

def _run_gui(smoke=False, carry=None):
    # smoke=True builds the whole window (every widget + the update thread) then
    # tears it down after ~0.4s WITHOUT blocking — used by `--smoke` to prove the
    # frozen exe's bundled tkinter and widget construction work headlessly.
    # Picking another language closes the window and returns `carry` (the language, the
    # open tab and the typed IP) so main() builds it again in that language.
    import tkinter as tk
    from tkinter import ttk, scrolledtext, messagebox

    ROOT_DIR = bundle_root()
    carry = carry or {}
    restart = {}
    busy = {"server": lambda: False}          # the Host tab says when its server runs
    settings_path = os.path.join(ROOT_DIR, LAUNCHER_SETTINGS_REL)
    jsettings = read_launcher_settings(settings_path)
    lang = set_language(carry.get("language") or jsettings.get("language") or system_language())
    UI_FONT = "Yu Gothic UI" if lang == "ja" else "Segoe UI"

    app = tk.Tk()
    if lang == "ja":                            # Windows' default UI font spaces kana out
        from tkinter import font as tkfont
        for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont",
                     "TkCaptionFont", "TkSmallCaptionFont", "TkIconFont", "TkTooltipFont"):
            try:
                tkfont.nametofont(name).configure(family=UI_FONT)
            except tk.TclError:
                pass
    app.title(APP_TITLE)
    app.geometry("640x520")
    app.minsize(560, 440)

    # shared update state (set by background thread)
    state = {"remote_tag": None, "assets": {}, "asset_ids": {}, "update_available": False,
             "bundle_newer": False, "chacha_newer": False}

    # --- top status strip -------------------------------------------------
    top = ttk.Frame(app, padding=(12, 8))
    top.pack(fill="x")
    ttk.Label(top, text=APP_TITLE, font=(UI_FONT, 16, "bold")).pack(side="left")
    local_ver = read_version(ROOT_DIR)
    ver_var = tk.StringVar(value=T("version {v}", v=local_ver))
    ttk.Label(top, textvariable=ver_var).pack(side="right")
    lang_codes = [c for c, _ in LANGUAGES]
    lang_box = ttk.Combobox(top, values=[n for _, n in LANGUAGES], state="readonly", width=9)
    lang_box.current(lang_codes.index(lang))
    lang_box.pack(side="right", padx=(0, 12))
    ttk.Label(top, text=T("Language:")).pack(side="right", padx=(0, 4))

    update_bar = ttk.Frame(app, padding=(12, 0))
    update_var = tk.StringVar(value=T("checking for updates…"))
    update_lbl = ttk.Label(update_bar, textvariable=update_var, foreground="#555")
    update_lbl.pack(side="left")
    update_btn = ttk.Button(update_bar, text=T("Update now"))
    # packed later only if an update exists
    update_bar.pack(fill="x")

    # --- notebook: Home / Join / Host ------------------------------------
    nb = ttk.Notebook(app)
    nb.pack(fill="both", expand=True, padx=12, pady=8)

    # ---------------- HOME ----------------
    home = ttk.Frame(nb, padding=20)
    nb.add(home, text=T("Home"))
    ttk.Label(home, text=T("What do you want to do?"),
              font=(UI_FONT, 12)).pack(pady=(10, 20))
    btn_join = ttk.Button(home, text=T("JOIN A GAME"), width=28,
                          command=lambda: nb.select(join))
    btn_join.pack(pady=6, ipady=8)
    btn_host = ttk.Button(home, text=T("HOST A SERVER"), width=28,
                          command=lambda: nb.select(host))
    btn_host.pack(pady=6, ipady=8)
    ttk.Label(home, text=T("JOIN = play on the official server or a friend's.\n"
                           "HOST = run the server for your friends."),
              foreground="#555", justify="center").pack(pady=(20, 8))
    home_status_var = tk.StringVar(value="")
    ttk.Label(home, textvariable=home_status_var, foreground="#555",
              justify="center").pack()
    NEWS_FG = "#8a5a00"
    home_news_var = tk.StringVar(value="")
    ttk.Label(home, textvariable=home_news_var, foreground=NEWS_FG, wraplength=520,
              justify="center").pack(pady=(8, 0))
    if lang != "en":
        ttk.Label(home, text=T("Translations other than English may be inaccurate."),
                  foreground="#999", justify="center").pack(side="bottom")

    # ---------------- JOIN ----------------
    join = ttk.Frame(nb, padding=16)
    nb.add(join, text=T("Join"))
    saved_ip = read_host_ip(os.path.join(ROOT_DIR, SRVFILE_REL))
    # mh3u_server.txt holds the official server's IP after an official launch, so the
    # friend's-IP box only falls back to it for installs that predate the choice.
    if jsettings.get("join_mode") == "official":
        start_custom_ip = jsettings.get("custom_ip", "")
    else:
        start_custom_ip = jsettings.get("custom_ip") or saved_ip
    if carry.get("ip") is not None:             # typed before switching languages
        start_custom_ip = carry["ip"]

    ttk.Label(join, text=T("Where do you want to play?"),
              font=(UI_FONT, 11, "bold")).pack(anchor="w", pady=(0, 4))
    choice_var = tk.StringVar(value="custom")
    jstate = {"servers": [], "touched": False, "status": {}}

    def touched(*_):
        jstate["touched"] = True

    official_frame = ttk.Frame(join)            # filled in once servers.json is loaded
    official_frame.pack(fill="x", anchor="w")
    ttk.Label(official_frame, text=T("Official server: checking…"),
              foreground="#555").pack(anchor="w")

    custom_row = ttk.Frame(join)
    custom_row.pack(fill="x", anchor="w", pady=(2, 0))
    ttk.Radiobutton(custom_row, text=T("A friend's server, IP:"), variable=choice_var,
                    value="custom", command=touched).pack(side="left")
    ip_var = tk.StringVar(value=start_custom_ip)
    ip_entry = ttk.Entry(custom_row, textvariable=ip_var, width=24)
    ip_entry.pack(side="left", padx=6)

    def ip_focus(_e):
        choice_var.set("custom")
        touched()
    ip_entry.bind("<FocusIn>", ip_focus)
    ttk.Label(join, text=T("Ask the host for their Tailscale (100.x), Radmin (26.x), "
                           "LAN or public IP."), foreground="#555").pack(anchor="w", padx=(22, 0))
    join_news_var = tk.StringVar(value="")
    ttk.Label(join, textvariable=join_news_var, foreground=NEWS_FG, wraplength=560,
              justify="left").pack(anchor="w", pady=(6, 0))
    events_var = tk.BooleanVar(value=jsettings.get("events", True) is not False)
    ttk.Checkbutton(join, variable=events_var,
                    text=T("Add the official event quests to my game (your own quests "
                           "are never changed)")).pack(anchor="w", pady=(6, 0))
    game_row = ttk.Frame(join)
    game_row.pack(anchor="w", pady=(6, 0))
    ttk.Label(game_row, text=T("Play with:")).grid(row=0, column=0, sticky="w")
    game_var = tk.StringVar(value=jsettings.get("game") if jsettings.get("game") in CHACHA_KINDS
                            else "cemu")
    ttk.Radiobutton(game_row, text="Cemu", variable=game_var,
                    value="cemu").grid(row=0, column=1, sticky="w", padx=(6, 0))
    ttk.Radiobutton(game_row, text=T("Cha-Cha (native PC version, US or EU game)"),
                    variable=game_var, value="chacha").grid(row=0, column=2, sticky="w", padx=(6, 0))
    ttk.Radiobutton(game_row, text=T("Cha-Cha (native PC version, Japanese game)"),     # under it
                    variable=game_var, value="chacha_jp").grid(row=1, column=2, sticky="w",
                                                               padx=(6, 0))
    join_btns = ttk.Frame(join)
    join_btns.pack(anchor="w", pady=10)
    join_play = ttk.Button(join_btns, text=T("Save + Play"))
    join_play.pack(side="left")
    join_test = ttk.Button(join_btns, text=T("Test connection"))
    join_test.pack(side="left", padx=6)
    join_logs = ttk.Button(join_btns, text=T("Copy my logs"))
    join_logs.pack(side="left")
    join_log = scrolledtext.ScrolledText(join, height=10, wrap="word", state="disabled")
    join_log.pack(fill="both", expand=True)

    def jlog(line):
        join_log.configure(state="normal")
        join_log.insert("end", line + "\n")
        join_log.see("end")
        join_log.configure(state="disabled")

    def post(fn, *args):
        """Run fn on the GUI thread; dropped once the window is gone (closed or rebuilt)."""
        try:
            app.after(0, fn, *args)
        except Exception:
            pass

    def chosen_server(choice, log):
        """The picked official server and its IP, or (None, None) after logging why."""
        sid = choice.split(":", 1)[1]
        srv = next((s for s in jstate["servers"] if s["id"] == sid), None)
        if srv is None:
            log(T("[MH3U Online] That server isn't in the list anymore; pick one again."))
            return None, None
        try:
            ip = resolve_host(srv["host"])
        except OSError as e:
            log(T("[MH3U Online] ERROR: couldn't look up {name} ({err}). "
                  "Check your internet connection.", name=srv["name"], err=e))
            return None, None
        return srv, ip

    def do_test():
        choice = choice_var.get()
        custom_ip = ip_var.get().strip()
        join_test.configure(state="disabled")

        def worker():
            log = lambda s: post(jlog, s)  # noqa: E731
            try:
                if choice.startswith("official:"):
                    srv, ip = chosen_server(choice, log)
                    if srv is None:
                        return
                    name = srv["name"]
                else:
                    srv, ip, name = None, custom_ip, T("your friend's server")
                    if not ip or ip == PLACEHOLDER:
                        log(T("[Test] Type your friend's IP first."))
                        return
                log(T("[Test] Asking {name} ({ip}) on UDP {port} ...", name=name, ip=ip, port=NATCHECK_PORT))
                ok, info = natcheck_probe(ip)
                if ok:
                    log(T("[Test] OK: the server answered and sees you at {addr}. "
                          "Your connection to it works.", addr=info))
                elif srv is not None:
                    log(T("[Test] FAILED ({info}). Either the server is down, or something "
                          "on your side blocks UDP: a firewall, a VPN, or a school/work "
                          "network.", info=info))
                else:
                    log(T("[Test] FAILED ({info}). Check that your friend's server is "
                          "running, that their router forwards UDP 1223, 1224 and "
                          "{port} to their PC, and their firewall allows them.",
                          info=info, port=NATCHECK_PORT))
                if srv is not None and srv["status_port"]:
                    try:
                        snap = fetch_status(srv["host"], srv["status_port"])
                        log(T("[Test] Server status: {status}", status=format_status(snap)))
                    except Exception as e:
                        log(T("[Test] Status page didn't answer ({err}).", err=e))
            finally:
                post(lambda: join_test.configure(state="normal"))
        threading.Thread(target=worker, daemon=True).start()

    join_test.configure(command=do_test)

    def do_logs():
        join_logs.configure(state="disabled")
        jtext = join_log.get("1.0", "end")
        htext = busy["host_log"]() if "host_log" in busy else ""

        def done(text, path):
            try:
                app.clipboard_clear()
                app.clipboard_append(text)
                app.update()                      # keep it on the clipboard
                copied = True
            except tk.TclError:
                copied = False
            if copied and path:
                jlog(T("[Logs] Copied. Paste them in Discord when you ask for help (IP addresses "
                       "and your Windows user name are hidden). Also saved as {path}.", path=path))
            elif copied:
                jlog(T("[Logs] Copied. Paste them in Discord when you ask for help (IP addresses "
                       "and your Windows user name are hidden)."))
            elif path:
                jlog(T("[Logs] Couldn't use the clipboard. Saved them as {path}: attach that "
                       "file in Discord.", path=path))
            else:
                jlog(T("[Logs] Couldn't copy or save them."))
            join_logs.configure(state="normal")

        def worker():
            try:
                text = support_report(ROOT_DIR, jtext, htext)
            except Exception as e:
                post(jlog, T("[Logs] Couldn't collect them ({err}).", err=e))
                post(lambda: join_logs.configure(state="normal"))
                return
            path = Path(ROOT_DIR) / SUPPORT_REL
            try:
                path.write_text(text, encoding="utf-8")
            except OSError:
                path = None
            post(done, text, path and str(Path("portable") / path.name))
        threading.Thread(target=worker, daemon=True).start()

    join_logs.configure(command=do_logs)

    def get_chacha(log, kind=CHACHA):
        """Download and unpack a Cha-Cha from the latest release. True when it's in place."""
        assets, ids = state["assets"], state["asset_ids"]
        test_url = os.environ.get("MH3U_CHACHA_JP_ZIP_URL" if kind is CHACHA_JP       # testing:
                                  else "MH3U_CHACHA_ZIP_URL", "").strip()            # another zip
        if test_url:
            assets, ids = {kind.zip: test_url}, {kind.zip: "test:" + test_url}
        if kind.zip not in assets:
            try:
                raw = fetch_latest_release_raw()
                assets, ids = parse_latest_release(raw)[1], release_asset_ids(raw)
            except Exception as e:
                log(T("[Cha-Cha] Couldn't reach GitHub to download Cha-Cha ({err}).", err=e))
                return False
        url = assets.get(kind.zip)
        if not url:
            log(T("[Cha-Cha] The current release doesn't include Cha-Cha JP yet.")
                if kind is CHACHA_JP else T("[Cha-Cha] The current release doesn't include Cha-Cha yet."))
            return False
        log(T("[Cha-Cha] Downloading Cha-Cha (about 30 MB)..."))
        marks = set()

        def prog(frac):
            q = int(frac * 4)
            if 0 < q < 4 and q not in marks:
                marks.add(q)
                log(f"  {q * 25}%")
        try:
            n = install_chacha(ROOT_DIR, url, ids.get(kind.zip, ""), progress=prog, log=log,
                               kind=kind)
        except Exception as e:
            log(T("[Cha-Cha] Download failed ({err}).", err=e))
            return False
        log(T("[Cha-Cha] Installed Cha-Cha ({n} files) in the {folder} folder. Its source "
              "code: {url}", n=n, folder=kind.dir, url=CHACHA_SOURCE))
        return True

    def do_join():
        choice = choice_var.get()
        custom_ip = ip_var.get().strip()
        game = game_var.get()
        join_play.configure(state="disabled")

        def worker():
            log = lambda s: post(jlog, s)  # noqa: E731
            try:
                if choice.startswith("official:"):
                    srv, ip = chosen_server(choice, log)
                    if srv is None:
                        return
                    label = srv["name"]      # the official server's address isn't shown
                    new = {"join_mode": "official", "server_id": srv["id"]}
                else:
                    ip = label = custom_ip
                    new = {"join_mode": "custom"}
                settings = dict(read_launcher_settings(settings_path))
                settings.update(new, custom_ip=custom_ip, events=bool(events_var.get()), game=game)
                try:
                    write_launcher_settings(settings_path, settings)
                except OSError:
                    pass
                kind = CHACHA_KINDS.get(game)
                if kind:
                    if not chacha_installed(ROOT_DIR, kind) and not get_chacha(log, kind):
                        return
                    setup_chacha(ROOT_DIR, log, kind)  # the save first: event quests go into it
                if events_var.get():
                    try:
                        install_event_quests(ROOT_DIR, log=log)
                    except Exception as e:          # never let this block playing
                        log(T("[Events] Skipped the event quests ({err}).", err=e))
                if kind:
                    run_chacha_flow(ROOT_DIR, ip, launch=True, log=log, host_label=label,
                                    kind=kind)
                else:
                    run_join_flow(ROOT_DIR, ip, launch=True, log=log, host_label=label)
            finally:
                post(lambda: join_play.configure(state="normal"))
        threading.Thread(target=worker, daemon=True).start()

    join_play.configure(command=do_join)

    # --- official server list + live player counts --------------------------
    OK_FG, BAD_FG, IDLE_FG = "#1a8f3a", "#c0392b", "#999"

    def set_status(sid, text, color):
        w = jstate["status"].get(sid)
        if w:
            w[0].configure(foreground=color)
            w[1].set(text)
        servers = jstate["servers"]
        if servers and servers[0]["id"] == sid:
            home_status_var.set(f"{servers[0]['name']}: {text}")

    def show_servers(data, source):
        servers = data["servers"]
        jstate["servers"] = servers
        jstate["status"] = {}
        for w in official_frame.winfo_children():
            w.destroy()
        if not servers:
            msg = (T("Official server: not available yet.") if source != "none" else
                   T("Official server: couldn't load the server list (offline?)."))
            ttk.Label(official_frame, text=msg, foreground="#555").pack(anchor="w")
        for s in servers:
            row = ttk.Frame(official_frame)
            row.pack(fill="x", anchor="w")
            ttk.Radiobutton(row, text=s["name"], variable=choice_var,
                            value="official:" + s["id"], command=touched).pack(side="left")
            dot = ttk.Label(row, text="●", foreground=IDLE_FG)
            text = tk.StringVar(value=T("checking…") if s["status_port"] else "")
            if s["status_port"]:
                dot.pack(side="left", padx=(8, 2))
                ttk.Label(row, textvariable=text, foreground="#555").pack(side="left")
            jstate["status"][s["id"]] = (dot, text)
        if not jstate["touched"]:
            choice_var.set(initial_join_choice(jsettings, saved_ip, servers))
        join_news_var.set(data["news"])
        home_news_var.set(data["news"])
        if servers and not servers[0]["status_port"]:
            home_status_var.set(T("Official server: {name}", name=servers[0]["name"]))

    def servers_worker():
        data, source = load_servers(ROOT_DIR)
        try:
            app.after(0, show_servers, data, source)
        except Exception:
            return                              # window already closed
        while True:
            for s in data["servers"]:
                if not s["status_port"]:
                    continue
                try:
                    text, color = format_status(fetch_status(s["host"], s["status_port"])), OK_FG
                except Exception:
                    text, color = T("not responding"), BAD_FG
                try:
                    app.after(0, set_status, s["id"], text, color)
                except Exception:
                    return                      # window already closed
            time.sleep(STATUS_POLL_SECONDS)

    threading.Thread(target=servers_worker, daemon=True).start()

    # ---------------- HOST ----------------
    host = ttk.Frame(nb, padding=16)
    nb.add(host, text=T("Host"))

    server_kind = server_available(ROOT_DIR)
    if server_kind is None:
        ttk.Label(host, text=T("server.exe is missing from this folder."),
                  font=(UI_FONT, 11, "bold")).pack(anchor="w", pady=(4, 2))
        ttk.Label(host, text=T("The all-in-one bundle ships server.exe next to this "
                               "launcher.\nIf it's gone (antivirus quarantine or a partial "
                               "unzip), re-download\nthe latest bundle from Releases and "
                               "extract it fully."), foreground="#555",
                  justify="left").pack(anchor="w")
        def open_releases():
            try:
                os.startfile(RELEASES_PAGE)  # noqa
            except Exception:
                pass
        ttk.Button(host, text=T("Open Releases page"), command=open_releases).pack(anchor="w", pady=8)
    else:
        ttk.Label(host, text=T("Which IP will friends connect to?"),
                  font=(UI_FONT, 11, "bold")).pack(anchor="w")
        ipframe = ttk.Frame(host)
        ipframe.pack(fill="x", pady=4)
        sel_ip = tk.StringVar()
        choices = host_ip_choices()
        for i, (label, ip) in enumerate(choices):
            rb = ttk.Radiobutton(ipframe, text=label, variable=sel_ip, value=ip)
            rb.pack(anchor="w")
            if i == 0:
                sel_ip.set(ip)  # preselect top-priority option
        override_row = ttk.Frame(host)
        override_row.pack(fill="x", pady=(4, 8))
        ttk.Label(override_row, text=T("or type any IP:")).pack(side="left")
        override_var = tk.StringVar()
        ttk.Entry(override_row, textvariable=override_var, width=22).pack(side="left", padx=6)

        relay_var = tk.BooleanVar(value=False)
        relay_row = ttk.Frame(host)
        relay_row.pack(fill="x", pady=(0, 8))
        ttk.Checkbutton(relay_row, text=T("Relay hunt traffic through this PC (experimental)"),
                        variable=relay_var).pack(anchor="w")
        ttk.Label(relay_row,
                  text=T("Friends won't need port forwarding, including on cellular / CGNAT,\n"
                         "and players won't see each other's IP addresses. All hunt traffic\n"
                         "uses your upload, and UDP 27100-27387 must be open too."),
                  foreground="#555", justify="left").pack(anchor="w", padx=(20, 0))

        banner_var = tk.StringVar(value="")
        banner = ttk.Entry(host, textvariable=banner_var, state="readonly",
                           font=("Consolas", 11))
        # packed on start

        btnrow = ttk.Frame(host)
        btnrow.pack(fill="x")
        start_btn = ttk.Button(btnrow, text=T("Start Server"))
        start_btn.pack(side="left")
        stop_btn = ttk.Button(btnrow, text=T("Stop Server"), state="disabled")
        stop_btn.pack(side="left", padx=6)
        hostplay_btn = ttk.Button(btnrow, text=T("Host + Play"))
        hostplay_btn.pack(side="left", padx=6)

        host_log = scrolledtext.ScrolledText(host, height=12, wrap="word", state="disabled")
        host_log.pack(fill="both", expand=True, pady=(8, 0))

        proc_holder = {"proc": None, "reader": None}
        busy["server"] = lambda: proc_holder["proc"] is not None
        busy["host_log"] = lambda: host_log.get("1.0", "end")

        def hlog(line):
            host_log.configure(state="normal")
            host_log.insert("end", line.rstrip("\n") + "\n")
            host_log.see("end")
            host_log.configure(state="disabled")

        def chosen_ip():
            return (override_var.get().strip() or sel_ip.get().strip() or "127.0.0.1")

        def start_server(ip=None):
            if proc_holder["proc"] is not None:
                hlog(T("[Host] Server already running."))
                return
            ip = ip or chosen_ip()
            cmd, kind = build_server_command(ROOT_DIR)
            if not cmd:
                hlog(T("[Host] ERROR: no server.exe or server.py found."))
                return
            env = dict(os.environ)
            env["MH3U_ADVERTISE"] = ip
            relay_on = bool(relay_var.get())
            if relay_on:
                # Deliberately not setting MH3U_RELAY_PROBES: "host" is the correct
                # default and "all" breaks 3-player rooms. MH3U_RELAY_ALL relays the
                # guest-to-guest links too, as the official server does (a guest behind a
                # strict NAT stays in rooms of 3+). See llms.txt (Guest pairs).
                env["MH3U_RELAY"] = "force"
                env["MH3U_RELAY_ALL"] = "1"
            banner_var.set(T("Friends connect to:  {ip}", ip=ip))
            if not banner.winfo_ismapped():
                banner.pack(fill="x", pady=6, before=btnrow)
            if relay_on:
                hlog(T("[Host] Starting server ({kind}), advertising {ip}, relay ON ...",
                       kind=kind, ip=ip))
            else:
                hlog(T("[Host] Starting server ({kind}), advertising {ip} ...", kind=kind, ip=ip))
            try:
                flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
                proc = subprocess.Popen(
                    cmd, cwd=ROOT_DIR, env=env,
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    stdin=subprocess.DEVNULL, text=True, bufsize=1,
                    creationflags=flags)
            except OSError as e:
                hlog(T("[Host] ERROR starting server: {err}", err=e))
                return
            proc_holder["proc"] = proc
            start_btn.configure(state="disabled")
            stop_btn.configure(state="normal")

            def reader():
                try:
                    for line in iter(proc.stdout.readline, ""):
                        if not line:
                            break
                        app.after(0, hlog, line)
                except Exception:
                    pass
                app.after(0, on_server_exit)
            t = threading.Thread(target=reader, daemon=True)
            proc_holder["reader"] = t
            t.start()

        def on_server_exit():
            hlog(T("[Host] Server stopped."))
            proc_holder["proc"] = None
            start_btn.configure(state="normal")
            stop_btn.configure(state="disabled")

        def _kill_proc_tree(proc):
            """server.exe is a PyInstaller *onefile*: the process we spawned is
            the bootloader, which launches the REAL server as a child that binds
            1223/1224/10025. terminate()/kill() on the parent alone orphans that
            child and leaves the ports held -- so kill the whole tree. On Windows
            taskkill /T walks the child tree; do it FIRST (before the parent dies,
            or the child gets reparented and slips the /T)."""
            if os.name == "nt":
                try:
                    subprocess.run(
                        ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                        timeout=10)
                except Exception:
                    pass
            else:
                try:
                    proc.terminate()
                except Exception:
                    pass
            try:
                proc.wait(timeout=5)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass

        def stop_server():
            proc = proc_holder["proc"]
            if proc is None:
                return
            hlog(T("[Host] Stopping server ..."))
            try:
                _kill_proc_tree(proc)
            except Exception as e:
                hlog(T("[Host] stop error: {err}", err=e))

        def host_and_play():
            # Use the SAME picked IP for advertise and for our own Cemu's connect.
            # They must match: the server publishes each peer's reflexive address
            # from how they connected, so if we host + play over loopback it hands
            # 127.0.0.1 to friends and nobody can reach us. Connecting over the
            # chosen plane (Radmin/Tailscale/LAN) makes the published address
            # reachable — and works for solo too (you reach your own overlay/LAN
            # IP locally, no P2P peers to publish to).
            ip = chosen_ip()
            start_server(ip)
            run_join_flow(ROOT_DIR, ip, launch=True,
                          log=lambda s: app.after(0, hlog, s))

        start_btn.configure(command=lambda: start_server())
        stop_btn.configure(command=stop_server)
        hostplay_btn.configure(command=host_and_play)

        def on_close():
            if proc_holder["proc"] is not None:
                stop_server()
            app.destroy()
        app.protocol("WM_DELETE_WINDOW", on_close)

    # --- background update check -----------------------------------------
    def do_update():
        if not state["update_available"]:
            return
        if is_running(CEMU_EXE) or is_running(SERVER_EXE) or is_running(CHACHA_EXE):
            messagebox.showwarning(
                APP_TITLE, T("Close Cemu, Cha-Cha and the server before updating."))
            return
        update_btn.configure(state="disabled")
        win = tk.Toplevel(app)
        win.title(T("Updating"))
        win.geometry("380x120")
        ttk.Label(win, text=T("Downloading update {tag} …", tag=state["remote_tag"])).pack(pady=8)
        pb = ttk.Progressbar(win, length=340, mode="determinate")
        pb.pack(pady=4)
        pstat = tk.StringVar(value="")
        ttk.Label(win, textvariable=pstat).pack()

        def prog(frac):
            app.after(0, lambda: (pb.configure(value=frac * 100),
                                  pstat.set(f"{int(frac * 100)}%")))

        def worker():
            try:
                tmpdir = Path(tempfile.mkdtemp(prefix="mh3u_update_"))
                assets = state["assets"]
                # All-in-one bundle carries server.exe too, so applying
                # BUNDLE_ZIP updates both player and host files in one shot —
                # no separate add-on download.
                want = [BUNDLE_ZIP] if state["bundle_newer"] else []
                deferred = None
                for name in want:
                    url = assets.get(name)
                    if not url:
                        continue
                    dest = tmpdir / name
                    download_file(url, dest, progress=prog)
                    d = apply_update_zip(dest, ROOT_DIR,
                                         log=lambda s: app.after(0, jlog, s))
                    deferred = deferred or d
                # each Cha-Cha that's installed and has another build in the release
                ids = state["asset_ids"]
                for kind in CHACHA_KINDS.values():
                    if assets.get(kind.zip) and chacha_update_needed(ROOT_DIR, ids, kind):
                        app.after(0, jlog, T("[Cha-Cha] Updating Cha-Cha..."))
                        install_chacha(ROOT_DIR, assets[kind.zip], ids[kind.zip], progress=prog,
                                       log=lambda s: app.after(0, jlog, s), kind=kind)
                # rewrite version LAST
                if state["bundle_newer"]:
                    write_version(ROOT_DIR, state["remote_tag"])
                if deferred:
                    launcher_name = (os.path.basename(sys.executable)
                                     if getattr(sys, "frozen", False) else "MH3U_Online.exe")
                    bat = write_self_replace_bat(ROOT_DIR, launcher_name)
                    app.after(0, lambda: (messagebox.showinfo(
                        APP_TITLE, T("Update ready — the launcher will restart.")),
                        subprocess.Popen(["cmd", "/c", str(bat)],
                                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)),
                        app.destroy()))
                else:
                    done_text = (T("Updated to {tag}.", tag=state["remote_tag"])
                                 if state["bundle_newer"] else T("Cha-Cha is up to date now."))
                    app.after(0, lambda: (messagebox.showinfo(APP_TITLE, done_text),
                        state["bundle_newer"] and ver_var.set(T("version {v}", v=state["remote_tag"])),
                        update_var.set(T("up to date")),
                        win.destroy()))
            except Exception as e:
                # Python unbinds `e` when this block ends, before the callback runs.
                err = str(e)
                app.after(0, lambda: (messagebox.showerror(
                    APP_TITLE, T("Update failed: {err}", err=err)), win.destroy(),
                    update_btn.configure(state="normal")))
        threading.Thread(target=worker, daemon=True).start()

    update_btn.configure(command=do_update)

    def check_updates():
        try:
            raw = fetch_latest_release_raw()
            tag, assets = parse_latest_release(raw)
            ids = release_asset_ids(raw)
        except Exception:
            app.after(0, lambda: update_var.set(T("update check failed — offline?")))
            return
        state["remote_tag"] = tag
        state["assets"] = assets
        state["asset_ids"] = ids
        newer = is_newer(tag, local_ver)
        chacha = any(chacha_update_needed(ROOT_DIR, ids, k) for k in CHACHA_KINDS.values())
        state.update(bundle_newer=newer, chacha_newer=chacha, update_available=newer or chacha)

        def show():
            if newer:
                update_var.set(T("Update {tag} available", tag=tag))
                update_btn.pack(side="left", padx=8)
            elif chacha:
                update_var.set(T("A new Cha-Cha build is available"))
                update_btn.pack(side="left", padx=8)
            else:
                update_var.set(T("up to date") if local_ver != "unknown"
                               else T("latest is {tag}", tag=tag))
        app.after(0, show)

    threading.Thread(target=check_updates, daemon=True).start()

    # --- language picker: save the choice, then rebuild the window in it ----
    def on_language(_e=None):
        code = lang_codes[lang_box.current()]
        if code == lang:
            return
        if busy["server"]():
            messagebox.showwarning(APP_TITLE, T("Stop the server before changing the language."))
            lang_box.current(lang_codes.index(lang))
            return
        settings = dict(read_launcher_settings(settings_path))
        settings["language"] = code
        try:
            write_launcher_settings(settings_path, settings)
        except OSError:
            pass
        restart["carry"] = {"language": code, "tab": nb.index("current"), "ip": ip_var.get()}
        app.destroy()

    lang_box.bind("<<ComboboxSelected>>", on_language)
    if carry.get("tab") is not None:
        try:
            nb.select(carry["tab"])
        except tk.TclError:
            pass

    if smoke:
        app.after(400, app.destroy)         # construct, settle, auto-close
    app.mainloop()
    return restart.get("carry")


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if "--selftest" in argv:
        return _selftest()
    carry = None
    while True:                             # built again after a language change
        carry = _run_gui(smoke="--smoke" in argv, carry=carry)
        if not carry:
            return 0


if __name__ == "__main__":
    sys.exit(main())
