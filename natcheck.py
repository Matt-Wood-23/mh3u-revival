"""NAT-check responder — tells each client its OWN address as this server sees it.

Why this exists (the rooms-of-2 bug, 2026-07-05): the game discovers its public
station by asking Nintendo's NAT-check service (nncs*.app.nintendowifi.net, still
alive) and then relays that station PEER-TO-PEER through the room host to set up
joiner<->joiner mesh links. That exchange never touches the NEX server, so the
RMC-side probe restamp can't fix it: on an overlay VPN that doesn't own the
default route (Radmin), every client self-publishes its raw ISP-NAT station, the
mesh candidates are on the wrong plane, and every joiner<->joiner link fails —
rooms cap at host+1. Host links survive only because the host's station comes
from get_session_urls / the restamped probes (server-built, right plane).

Fix: the patched Cemu resolves the nncs* hostnames to THIS server instead
(nsysnet DNS override reading mh3u_server.txt), so the game's NAT discovery runs
against us over whatever plane it uses to reach us — and we answer with the
source address+port we observe. The reply comes from the GAME socket's own
flow, so the reported port is the game socket's mapping (better than the RMC
restamp, which could only guess from the PRUDP socket). For a pure-public /
port-forward client the observed address equals what Nintendo would have said,
so behavior there is unchanged.

Wire format — reverse-engineered 2026-07-05 by replaying the GAME's captured
requests against Nintendo's still-live nncs1/nncs2.app.nintendowifi.net:10025
(scratchpad/probe_nncs.py). MH3U does NOT use Kinnay's type==1 shape; it sends:
  request  = >IIII (type, 0, 0, 0)      type cycles 0x65, 0x66, 0x67
  response = >IIII (type, observed_port, observed_ipv4_u32, server_ipv4_u32)
Real servers answer 0x65 and 0x67 (echoing the type) and DELIBERATELY DROP 0x66
(both real servers, consistently) — so we mirror that: reply to 0x65/0x67 only,
never 0x66. Verified against a live capture: the reply's word1 was the exact
source port the probe left from and word2 was the prober's observed public IPv4,
i.e. the server reports the source endpoint it observed — exactly what we do.
Anything else is logged (hexdumped) and NOT answered, so we don't act as a
general UDP reflector and any future format change surfaces in the log.
"""
import asyncio
import logging
import socket
import struct

import config
import limits

logger = logging.getLogger("mh3u.natcheck")

NATCHECK_PORT = limits._int_env("MH3U_NATCHECK_PORT", 10025)
NATCHECK_ENABLED = limits._bool_env("MH3U_NATCHECK", True)

# Request types the real nncs servers answer (echoing the type). 0x66 is sent by
# the game but intentionally dropped by the real servers, so we drop it too.
_REPLY_TYPES = (0x65, 0x67)

# Filling in a lost probe (2026-12-03). The game sends its NAT test as ONE burst
# from a fresh socket: 5x 0x65, 5x 0x66, 5x 0x67 within ~2 ms, and needs an answer
# to both 0x65 and 0x67 to work out its mapping. Some home routers drop every
# packet after the first of a burst on a brand-new UDP flow (seen on a Japanese
# MAP-E / v6plus line and a US cable line, Cemu and Cha-Cha alike): only one 0x65
# arrives, its answer does get back (the game then reports a real rtt), but the
# 0x67 never comes, so the game reports natm=0 after a 2.5 s timeout and refuses
# to create or join a room. nncs1 and nncs2 both resolve to this one server, so
# the 0x67 answer would carry exactly the endpoint the 0x65 answer did: when only
# one of the pair arrives from an endpoint, we send the other answer ourselves.
_FILL_DELAY = 0.1   # a healthy client's second type arrives ~1 ms after the first
_FILL_MAX = 4096    # endpoints waiting for a fill; past this just answer what arrives


def _ip_u32(dotted):
    return struct.unpack(">I", socket.inet_aton(dotted))[0]


class _NatCheckProtocol(asyncio.DatagramProtocol):
    def __init__(self):
        self.transport = None
        self._seen = {}          # (host, port) -> probe types seen in this burst

    def connection_made(self, transport):
        self.transport = transport

    def _answer(self, type_, addr):
        host, port = addr[0], addr[1]
        # Co-located host player: their bundle points at 127.0.0.1, so the
        # observed source is loopback — useless to a remote peer. Substitute
        # ADVERTISE (same rule as protocols._build_public). The port is still
        # right (loopback = no NAT = the game socket's real local port).
        report = host
        if config.ADVERTISE_ADDRESS and (host.startswith("127.") or host == "::1"):
            report = config.ADVERTISE_ADDRESS
        # word3 in the real reply is the responding server's own address; the
        # game uses word1(port)+word2(ip) as its discovered public endpoint.
        server_ip = config.ADVERTISE_ADDRESS or report
        resp = struct.pack(">IIII", type_, port, _ip_u32(report), _ip_u32(server_ip))
        self.transport.sendto(resp, addr)
        return report

    def _note(self, type_, addr):
        seen = self._seen.get(addr)
        if seen is not None:
            seen.add(type_)
        elif len(self._seen) < _FILL_MAX:
            self._seen[addr] = {type_}
            asyncio.get_running_loop().call_later(_FILL_DELAY, self._fill, addr)

    def _fill(self, addr):
        seen = self._seen.pop(addr, None)
        if not seen or len(seen) == len(_REPLY_TYPES):
            return
        if self.transport is None or self.transport.is_closing():
            return
        missing = 0x67 if 0x65 in seen else 0x65
        self._answer(missing, addr)
        logger.info("natcheck: %s:%d sent no 0x%x (lost in the client's burst); "
                    "answered it anyway", addr[0], addr[1], missing)

    def datagram_received(self, data, addr):
        host, port = addr[0], addr[1]
        if len(data) == 16:
            try:
                type_, _a, _b, _c = struct.unpack(">IIII", data)
            except struct.error:
                type_ = None
            if type_ == 0x66:
                return   # real servers silently drop 0x66; mirror that
            if type_ in _REPLY_TYPES:
                report = self._answer(type_, addr)
                self._note(type_, addr)
                logger.info("natcheck: type=0x%x %s:%d -> reported endpoint %s:%d",
                            type_, host, port, report, port)
                return
        logger.warning("natcheck: unrecognized %d-byte packet from %s:%d: %s",
                       len(data), host, port, data[:64].hex())

    def error_received(self, exc):
        logger.info("natcheck: transport error: %s", exc)


async def start(host):
    """Bind the responder; returns the transport (or None when disabled/bind fails).
    Fail-open: NAT-check is an assist for overlay-VPN mesh links, not a hard
    dependency — the server must come up even if the port is taken."""
    if not NATCHECK_ENABLED:
        logger.info("natcheck: disabled (MH3U_NATCHECK=0)")
        return None
    loop = asyncio.get_running_loop()
    try:
        transport, _ = await loop.create_datagram_endpoint(
            _NatCheckProtocol, local_addr=(host, NATCHECK_PORT))
    except OSError as e:
        logger.warning("natcheck: could not bind %s:%d (%s); NAT-check redirect inactive",
                       host, NATCHECK_PORT, e)
        return None
    logger.info("natcheck: reporting observed addresses on %s:%d", host, NATCHECK_PORT)
    return transport
