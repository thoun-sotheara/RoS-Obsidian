import struct

# Mercury Packet Flags
FLAG_HAS_REQUESTS         = 0x0001
FLAG_HAS_PIGGYBACKS       = 0x0002
FLAG_HAS_ACKS             = 0x0004
FLAG_ON_CHANNEL           = 0x0008
FLAG_IS_RELIABLE          = 0x0010
FLAG_IS_FRAGMENT          = 0x0020
FLAG_HAS_SEQUENCE_NUMBER  = 0x0040
FLAG_INDEXED_CHANNEL      = 0x0080
FLAG_HAS_CHECKSUM         = 0x0100
FLAG_CREATE_CHANNEL       = 0x0200
FLAG_HAS_CUMULATIVE_ACK   = 0x0400
KNOWN_FLAGS               = 0x07FF

# BigWorld Message Types / Commands
MSG_LOGIN_REPLY           = 0xFF  # BigWorld Mercury Reply
MSG_BASEAPP_LOGIN         = 0x00
MSG_AUTHENTICATE          = 0x01
MSG_BASEAPP_CREATE_CELL   = 0x02

def pack_mercury_reply(reply_id: int, payload: bytes) -> bytes:
    """
    Wrap payload in a BigWorld Mercury reply frame:
    Format: 00 00 ff <u32 length> <reply_id u32> <payload>
    """
    frame_len = len(payload) + 4  # length includes reply_id
    header = struct.pack("<BBBI", 0x00, 0x00, MSG_LOGIN_REPLY, frame_len)
    reply_hdr = struct.pack("<I", reply_id)
    return header + reply_hdr + payload

def parse_mercury_packet(data: bytes) -> dict:
    """
    Parse a Mercury header and its fixed footers.
    """
    if len(data) < 2:
        return {"error": "packet too short", "raw": data}

    flags = struct.unpack_from("<H", data, 0)[0]
    res = {
        "flags": flags,
        "has_requests": bool(flags & FLAG_HAS_REQUESTS),
        "has_piggybacks": bool(flags & FLAG_HAS_PIGGYBACKS),
        "has_acks": bool(flags & FLAG_HAS_ACKS),
        "on_channel": bool(flags & FLAG_ON_CHANNEL),
        "is_reliable": bool(flags & FLAG_IS_RELIABLE),
        "is_fragment": bool(flags & FLAG_IS_FRAGMENT),
        "has_seq": bool(flags & FLAG_HAS_SEQUENCE_NUMBER),
        "raw_len": len(data),
    }
    footer_end = len(data)

    def need_footer(size: int, name: str) -> bool:
        if footer_end - 2 < size:
            res["error"] = f"truncated {name} footer"
            res["raw"] = data
            return False
        return True

    if flags & FLAG_HAS_CHECKSUM:
        if not need_footer(4, "checksum"):
            return res
        footer_end -= 4
        res["checksum"] = struct.unpack_from("<I", data, footer_end)[0]

    if flags & FLAG_INDEXED_CHANNEL:
        if not need_footer(4, "indexed channel"):
            return res
        res["channel_id"] = struct.unpack_from("<H", data, footer_end - 2)[0]
        res["channel_version"] = struct.unpack_from("<H", data, footer_end - 4)[0]
        footer_end -= 4

    if flags & FLAG_HAS_CUMULATIVE_ACK:
        if not need_footer(4, "cumulative ACK"):
            return res
        footer_end -= 4
        res["cumulative_ack"] = struct.unpack_from("<I", data, footer_end)[0]

    if flags & FLAG_HAS_ACKS:
        if not need_footer(1, "ACK count"):
            return res
        ack_count = data[footer_end - 1]
        ack_bytes = ack_count * 4
        if not need_footer(ack_bytes + 1, "ACK list"):
            return res
        ack_start = footer_end - ack_bytes - 1
        res["acks"] = [
            struct.unpack_from("<I", data, ack_start + index * 4)[0]
            for index in range(ack_count)
        ]
        res["ack_count"] = ack_count
        footer_end = ack_start

    if flags & FLAG_HAS_SEQUENCE_NUMBER:
        if not need_footer(4, "sequence"):
            return res
        footer_end -= 4
        res["seq"] = struct.unpack_from("<I", data, footer_end)[0]

    if flags & FLAG_IS_FRAGMENT:
        if not need_footer(8, "fragment"):
            return res
        footer_end -= 8
        res["fragment_begin"], res["fragment_end"] = struct.unpack_from(
            "<II", data, footer_end
        )

    res["body"] = data[2:footer_end]
    return res
