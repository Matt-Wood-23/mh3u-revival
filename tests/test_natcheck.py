"""natcheck.py: answers, the dropped 0x66, and filling in a probe type the
client's router lost (the game's NAT test needs both 0x65 and 0x67 answered).

Run:  python -m pytest tests/test_natcheck.py -q
"""
import asyncio
import os
import socket
import struct
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_ROOT, "..", "external", "NintendoClients"))
sys.path.insert(0, _ROOT)

import pytest

import config
import natcheck


class Client(asyncio.DatagramProtocol):
    def __init__(self):
        self.q = asyncio.Queue()

    def connection_made(self, transport):
        self.transport = transport

    def datagram_received(self, data, addr):
        self.q.put_nowait(struct.unpack(">IIII", data))

    def error_received(self, exc):
        pass

    @property
    def port(self):
        return self.transport.get_extra_info("sockname")[1]

    def probe(self, type_, server, n=5):
        for _ in range(n):
            self.transport.sendto(struct.pack(">IIII", type_, 0, 0, 0), server)

    async def answers(self, wait=0.4):
        await asyncio.sleep(wait)
        out = []
        while not self.q.empty():
            out.append(self.q.get_nowait())
        return out


@pytest.fixture
async def rig():
    old = config.ADVERTISE_ADDRESS
    config.ADVERTISE_ADDRESS = ""
    loop = asyncio.get_running_loop()
    st, _ = await loop.create_datagram_endpoint(natcheck._NatCheckProtocol,
                                                local_addr=("127.0.0.1", 0))
    ct, client = await loop.create_datagram_endpoint(Client, local_addr=("127.0.0.1", 0))
    yield client, st.get_extra_info("sockname")
    ct.close(); st.close()
    config.ADVERTISE_ADDRESS = old


def _types(answers):
    return sorted(a[0] for a in answers)


async def test_full_burst_answers_each_probe_once(rig):
    client, server = rig
    for t in (0x65, 0x66, 0x67):
        client.probe(t, server)
    got = await client.answers()
    assert _types(got) == [0x65] * 5 + [0x67] * 5        # 0x66 dropped, nothing extra
    lo = struct.unpack(">I", socket.inet_aton("127.0.0.1"))[0]
    assert all(a[1] == client.port and a[2] == lo for a in got)


async def test_lost_0x67_is_filled_in(rig):
    client, server = rig
    client.probe(0x65, server, n=1)                       # the rest of the burst lost
    got = await client.answers()
    assert _types(got) == [0x65, 0x67]
    assert got[0][1:] == got[1][1:]                       # same reported endpoint


async def test_lost_0x65_is_filled_in(rig):
    client, server = rig
    client.probe(0x67, server, n=1)
    assert _types(await client.answers()) == [0x65, 0x67]


async def test_0x66_alone_gets_nothing(rig):
    client, server = rig
    client.probe(0x66, server, n=1)
    assert await client.answers() == []


async def test_fill_stops_at_the_cap(rig, monkeypatch):
    client, server = rig
    monkeypatch.setattr(natcheck, "_FILL_MAX", 0)
    client.probe(0x65, server, n=1)
    assert _types(await client.answers()) == [0x65]
