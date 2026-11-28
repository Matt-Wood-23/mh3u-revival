"""Windows: keep UDP sockets reading after an ICMP "port unreachable".

Windows reports an ICMP port-unreachable (a datagram sent to a port the other side has already closed) as WinError
10054 on the socket's next receive. asyncio's Proactor event loop, the Windows default, passes that to error_received
and then never posts another receive (CPython proactor_events._ProactorDatagramTransport._loop_reading), so the socket
keeps sending but never reads again. Seen 2026-11-27 in a local test: the NAT-check responder went deaf after one
such error, and the next player to join a room was disconnected. Linux doesn't report these errors on unconnected UDP
sockets, so Linux hosts never hit it.

install() turns that reporting off (SIO_UDP_CONNRESET = FALSE, as Cemu and Cha-Cha do for the game's sockets) on every
datagram transport the loop creates: ours (natcheck, relay) and anyio's (the game ports, through anynet)."""
import logging
import sys

logger = logging.getLogger(__name__)

SIO_UDP_CONNRESET = 0x9800000C  # _WSAIOW(IOC_VENDOR, 12)
_ioctl = None


def disable_connreset(sock):
    """True when the option was set (always False off Windows)."""
    global _ioctl
    if sys.platform != "win32":
        return False
    import ctypes
    from ctypes import wintypes
    if _ioctl is None:
        f = ctypes.WinDLL("ws2_32").WSAIoctl
        f.argtypes = [ctypes.c_size_t, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p,
                      wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p, ctypes.c_void_p]
        f.restype = ctypes.c_int
        _ioctl = f
    off = wintypes.BOOL(False)
    got = wintypes.DWORD(0)
    ok = _ioctl(sock.fileno(), SIO_UDP_CONNRESET, ctypes.byref(off), ctypes.sizeof(off), None, 0,
                ctypes.byref(got), None, None) == 0
    if not ok:
        logger.warning("winudp: SIO_UDP_CONNRESET failed on %s", sock)
    return ok


def install():
    """Patch the Proactor datagram transport once, before the event loop starts. No-op off Windows."""
    if sys.platform != "win32":
        return
    from asyncio import proactor_events
    cls = proactor_events._ProactorDatagramTransport
    if getattr(cls, "_mh3u_connreset_off", False):
        return
    orig = cls.__init__

    def __init__(self, loop, sock, *args, **kwargs):
        disable_connreset(sock)
        orig(self, loop, sock, *args, **kwargs)

    cls.__init__ = __init__
    cls._mh3u_connreset_off = True
