"""Ticket quests for the MH3G collab gear, made from the player's own US/EU game files.

The Cha-Cha mod "MH3G Exclusive Gear" and the Cemu pack of the same gear bring back armor and weapons only the Japanese
game let you forge. Each set needs a ticket. The Western game files still hold those quests: seven whole but titled
DUMMY, three turned into Western quests with another reward. Those three are copied under a number of their own with
the ticket back as the first (always) and last (by chance) main reward. Nothing of the game is shipped here, only our
English texts. Cha-Cha makes the same quests for its DLC list (src/game/gear3g.cpp): keep the two in step.
"""
import struct

from eventfix_names import JP_NAMES

_FAIL = "Reward hits 0, or time\r\nexpires."
_COPIES = {     # number: (the game's quest, ticket item, texts: name, objective, sub objective, failure, client, summary)
    20330: (20302, 1435, ["JUMP: Hellgate's Keeper", "Hunt a Stygian Zinogre", "", _FAIL, "One-Eyed Blackbeard",
                          "Now and then nature makes a\r\nbeast beyond the limits of its\r\nkind, like that dark Zinogre\r\n"
                          "they found at the volcano. It's\r\noff the charts in every way...\r\nCare to take it on?"]),
    20331: (20309, 1441, ["Attack on Titan: Day Off", "Hunt a Rust Duramboros", "", _FAIL, "Girl with a Big Appetite",
                          "My first time in the desert, and\r\nit's so full of life! The liver\r\nof that sand-swimming fish was\r\n"
                          "divine. Next, I'd like a taste\r\nof the mountain-sized one. I\r\nhear its hump is a delicacy."]),
    20332: (20310, 1442, ["Sgt. Frog: Invasion Plan", "Hunt 2 Green Plesioth", "", _FAIL, "Keronians in Hiding",
                          "We must clear out any beast that\r\ncould hinder our invasion! Get\r\nthem while small, and they're\r\n"
                          "nothing to fear. No need for my\r\nplatoon to march out: I leave\r\nthis one to you hunters!"]),
}
ARMOR_NOS = (20204, 20208, 20305, 20330, 20331, 20332)      # (MonHun Club's 20209 is one of Capcom's Western quests)
WEAPON_NOS = (20206, 20207, 20304)                          # for the weapons, which need their model files
ALL_NOS = ARMOR_NOS + WEAPON_NOS

_GAPS = (2, 2, 2, 6, 0, 0)          # the bytes after each of the six text fields (after the first: the quest number)
_TO_REWARDS = 2 + 8 + 5 * 11 + 6


def _remake(rec, no, texts, ticket):
    """A Western quest record with other texts, number and ticket. ValueError / struct.error if `rec` isn't one."""
    if rec[:8] != b"QTDS\x05\0\0\0":
        raise ValueError("not a Western quest record")
    out, o = bytearray(rec[:8]), 8
    for i, (text, gap) in enumerate(zip(texts, _GAPS)):
        for _ in range(5):
            n = struct.unpack_from("<I", rec, o)[0]
            if n > 0x1000 or o + 4 + n > len(rec):
                raise ValueError("bad text length")
            o += 4 + n
        t = text.encode("utf-8")
        out += (struct.pack("<I", len(t)) + t) * 5
        out += struct.pack("<H", no) if i == 0 else rec[o:o + gap]
        o += gap
    if o + _TO_REWARDS + 256 > len(rec):
        raise ValueError("record too short")
    r = len(out) + _TO_REWARDS          # main reward i = 4 bytes at r + 8 * i: u16 item, u8 count, u8 chance
    out += rec[o:]
    if ticket:
        last = 0
        while last < 31 and struct.unpack_from("<H", out, r + 8 * (last + 1))[0]:
            last += 1
        if not last:
            raise ValueError("no rewards")
        struct.pack_into("<HBB", out, r + 8 * last, ticket, 1, out[r + 8 * last + 3] + out[r + 3])
        struct.pack_into("<HBB", out, r, ticket, 1, 0)
    return bytes(out)


def gear_quests(read, weapons=False):
    """{number: record}: read(number) = the game's own q_<number>.quest, b"" if missing."""
    out = {}
    for no in ARMOR_NOS + (WEAPON_NOS if weapons else ()):
        src, ticket, texts = _COPIES.get(no) or (no, 0, JP_NAMES[str(no)])
        try:
            out[no] = _remake(read(src), no, texts, ticket)
        except (ValueError, struct.error):
            pass
    return out
