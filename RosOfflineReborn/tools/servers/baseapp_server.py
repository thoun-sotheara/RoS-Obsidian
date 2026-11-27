#!/usr/bin/env python3
"""
baseapp_server.py -- the RoS/NeoX BigWorld BASEAPP (next layer after the loginapp).

Flow: once the client accepts our loginapp reply, it dials the baseapp address we gave it
(127.0.0.1:20015) and sends a BigWorld baseapp-login REQUEST (Mercury, flags
HAS_REQUESTS). This server answers that request and then observes what the client does next, so we can
reverse the baseapp handshake the same iterative way we cracked the loginapp.

Observed baseapp-login request (24 bytes, UDP):
  01 00 | 00 | 0b 00 | <replyID u32@5> | 00 00 | <data 11B> | 02 00
  flags=0x0001(HAS_REQUESTS)  msgid=0x00  len=11  replyID  NRO=0  data  footer(firstReqOff=2)
  data = 00 00 00 00 01 00 00 00 14 00 00   (login key / params -- TBD)

The reply is not the loginApp status+record payload. For the known baseApp path, the reply body is a
bare u32 newSessionKey, wrapped in a Mercury reply frame and then channel-encrypted.
ROS_BASEAPP_REPLY env selects the body variant (we iterate by watching the client: stops retrying = matched;
keeps retrying = rejected; new message ids = it progressed).
ROS_BASEAPP_SWEEP=1 cycles likely baseApp reply/channel envelopes across retry replyIDs.

Usage:  python baseapp_server.py [port=20015]
Logs -> tools/servers/logs/BASEAPP.txt unless ROS_BASEAPP_LOG is set.
"""
import sys, os, socket, struct, time, threading

from old_avatar_base import build_avatar_base_stream

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 20015
BIND_HOST = os.environ.get("ROS_BIND_HOST", "127.0.0.1")
PUBLIC_HOST = os.environ.get("ROS_PUBLIC_HOST", BIND_HOST)
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.environ.get("ROS_BASEAPP_LOG", os.path.join(HERE, "logs", "BASEAPP.txt"))
VARIANT = int(os.environ.get("ROS_BASEAPP_REPLY", "0"))
BASEAPP_SWEEP = int(os.environ.get("ROS_BASEAPP_SWEEP", "0"))
_BFCTX = os.path.join(HERE, "bfctx.bin")
_lock = threading.Lock()


def log(s):
    with _lock:
        print(s, flush=True)
        try:
            with open(LOG, "a", encoding="utf-8", errors="replace") as f:
                f.write(s + "\n")
        except Exception:
            pass


def hexdump(data, prefix="    "):
    out = []
    for i in range(0, len(data), 16):
        c = data[i:i+16]
        out.append("%s%04x  %-47s  %s" % (prefix, i, " ".join("%02x" % b for b in c),
                                          "".join(chr(b) if 32 <= b < 127 else "." for b in c)))
    return "\n".join(out)


# --- Blowfish with a pre-computed schedule (the client's per-session context, also forced by Frida).
# Same cipher the loginapp uses: big-endian blocks, CBC with PLAINTEXT chaining, IV=0.
_M = 0xffffffff


class BlowfishCtx:
    def __init__(self, ctx_bytes):
        self.P = list(struct.unpack_from("<18I", ctx_bytes, 0))
        self.S = list(struct.unpack_from("<1024I", ctx_bytes, 0x48))

    def _f(self, x):
        S = self.S
        a = (x >> 24) & 0xff; b = (x >> 16) & 0xff; c = (x >> 8) & 0xff; d = x & 0xff
        return ((((S[a] + S[0x100 + b]) & _M) ^ S[0x200 + c]) + S[0x300 + d]) & _M

    def _enc_block(self, L, R):
        P = self.P
        for i in range(16):
            L ^= P[i]; R ^= self._f(L); L, R = R, L
        L, R = R, L; R ^= P[16]; L ^= P[17]
        return L & _M, R & _M

    def encrypt_cbc_iv0(self, data):
        assert len(data) % 8 == 0
        out = bytearray(); pL = pR = 0
        for i in range(0, len(data), 8):
            L, R = struct.unpack_from(">II", data, i)
            keepL, keepR = L, R
            L ^= pL; R ^= pR
            cL, cR = self._enc_block(L, R)
            out += struct.pack(">II", cL, cR)
            pL, pR = keepL, keepR      # chain with the PLAINTEXT block
        return bytes(out)

    def _dec_block(self, L, R):
        P = self.P                     # Blowfish decrypt = encrypt with P[] reversed (17..0)
        for i in range(17, 1, -1):
            L ^= P[i]; R ^= self._f(L); L, R = R, L
        L, R = R, L                    # undo last swap
        R ^= P[1]; L ^= P[0]
        return L & _M, R & _M

    def decrypt_cbc_iv0(self, data):
        assert len(data) % 8 == 0
        out = bytearray(); pL = pR = 0
        for i in range(0, len(data), 8):
            cL, cR = struct.unpack_from(">II", data, i)
            dL, dR = self._dec_block(cL, cR)
            L = dL ^ pL; R = dR ^ pR    # XOR with previous PLAINTEXT (plaintext-chain inverse)
            out += struct.pack(">II", L, R)
            pL, pR = L, R               # previous plaintext = this decrypted block
        return bytes(out)


_bfctx = BlowfishCtx(open(_BFCTX, "rb").read()) if os.path.exists(_BFCTX) else None

# --- 32-BIT BUILD FIX (2026-07-02): key the Mercury channel with the client's PER-SESSION Blowfish key
# (published by loginapp_server.py to session_bfkey.bin), not the fixed captured bfctx.bin. CBC-IV0 with
# previous-PLAINTEXT chaining (the NeoX EncryptionFilter scheme). This is the same fix that made the
# loginApp reply accepted; the channel breaks in BOTH directions without it. ------------------------------
from Crypto.Cipher import Blowfish as _Blowfish
_SESS = os.path.join(HERE, "session_bfkey.bin")
_sess_cache = {"mtime": None, "cipher": None}

class SessionCipher:
    def __init__(self, key):
        self.ecb = _Blowfish.new(key, _Blowfish.MODE_ECB)
    def encrypt_cbc_iv0(self, data):
        out = bytearray(); prev = b"\x00" * 8
        for i in range(0, len(data), 8):
            blk = data[i:i + 8]
            out += self.ecb.encrypt(bytes(a ^ b for a, b in zip(blk, prev))); prev = blk
        return bytes(out)
    def decrypt_cbc_iv0(self, data):
        out = bytearray(); prev = b"\x00" * 8
        for i in range(0, len(data), 8):
            blk = data[i:i + 8]
            p = bytes(a ^ b for a, b in zip(self.ecb.decrypt(blk), prev)); out += p; prev = p
        return bytes(out)

def sess_cipher():
    """The per-session channel cipher (keyed from session_bfkey.bin); falls back to _bfctx if absent."""
    try:
        m = os.path.getmtime(_SESS)
    except OSError:
        return _bfctx
    if m != _sess_cache["mtime"]:
        _sess_cache["mtime"] = m
        _sess_cache["cipher"] = SessionCipher(open(_SESS, "rb").read())
    return _sess_cache["cipher"]


def active_channel_cipher():
    """Cipher used for this run's baseApp channel.

    Normal mode follows the loginApp session key. For the old 32-bit client we can force the
    native recv filter to bfctx.bin via Frida; in that mode all server channel packets must
    use the same bfctx schedule.
    """
    if BASEAPP_KEY_MODE == "bfctx":
        return _bfctx
    if BASEAPP_KEY_MODE == "new_le":
        return SessionCipher(struct.pack("<I", NEW_KEY))
    if BASEAPP_KEY_MODE == "new_be":
        return SessionCipher(struct.pack(">I", NEW_KEY))
    return sess_cipher()

ENC = int(os.environ.get("ROS_BASEAPP_ENC", "1"))   # 1 = channel-encrypt the reply (live-confirmed needed)
BASEAPP_REPLY_PLAIN = int(os.environ.get("ROS_BASEAPP_REPLY_PLAIN", "1"))
BASEAPP_KEY_MODE = os.environ.get("ROS_BASEAPP_KEY_MODE", "sess")
# Inner Mercury packet flags for the (channel-encrypted) reply. 0x0000=off-channel (decrypts but dropped at
# "absence of local channel" since it's delivered ON a channel); 0x0008=ON_CHANNEL; 0x0048=ON_CHANNEL|
# HAS_SEQUENCE (+u32 seq footer). Iterating to find what the channel msg processor (0x293590) accepts.
INNER_FLAGS = int(os.environ.get("ROS_INNER_FLAGS", "0x0008"), 0)
INNER_SEQ = int(os.environ.get("ROS_INNER_SEQ", "0"), 0)
KEY_OFFSET = int(os.environ.get("ROS_KEY_OFFSET", "8"))   # record offset of the NEW sessionKey (8 or 16)
BARE = int(os.environ.get("ROS_BASEAPP_BARE", "1"))       # 1 = correct baseApp reply = bare u32 newSessionKey
NEW_KEY = int(os.environ.get("ROS_NEW_KEY", "0x12345678"), 0)   # the new session key value (must be non-zero)
PUSH = int(os.environ.get("ROS_PUSH", "0"))               # 1 = push the downstream entity-create burst
# PUSH_ON_RELIABLE (2026-06-30 entity-delivery agent): only advance the burst on the client's RELIABLE
# packets (flags&0x40). The client's FIRST reliable packet is its `authenticate` (sent BY logOnComplete), so
# gating on it guarantees stage1 createBasePlayer lands with SC+0x140 set (an earlier push, on a pre-auth
# keepalive, is dropped at the login gate). Each subsequent reliable packet is the client's upstream
# handshake (proof the prior entity was built), so with STAGE_REPEAT=1 the chain advances ONE entity per
# client response -> each createBasePlayer is sent EXACTLY ONCE (no 4x re-create thrash that tore the entity
# down mid-construction before this fix).
PUSH_ON_RELIABLE = int(os.environ.get("ROS_PUSH_ON_RELIABLE", "1"))
CBP_MSGID = int(os.environ.get("ROS_CBP_MSGID", "5"), 0)  # createBasePlayer msgid (live RE in progress)
BASE_ENTITY_ID = int(os.environ.get("ROS_BASE_EID", "0x01000001"), 0)  # server-assigned base-player EntityID
LOGINPROXY_TYPE = int(os.environ.get("ROS_LOGINPROXY_TYPE", "0x13"), 0)   # OLD 32-bit runtime EntityTypeID
# 2026-07-02 live correction: the previous 0x28/0x29/0x38 values were from a mismatched runtime table and
# decoded as TransferStone/RaceJudgeArea/WildDungeonNpc in this client. The OLD runtime table is the master
# entities.xml archive block with a -46 offset: LoginProxy=0x13, Account=0x14, Avatar=0x15, Athlete=0x16.
PUSH_FLAGS = int(os.environ.get("ROS_PUSH_FLAGS", "0x08"), 0)   # inner flags for downstream pushes
# PUSH_WIDTH: width=2 DELIVERS the real entity (createBasePlayer is var-len with a 2-BYTE length prefix);
# width=1 = the client drops the malformed createBasePlayer (len 0x06->0x0106=262 underflow) so NO real entity
# is created. ★ DEFAULT GATED TO ROS_ENTITY_WIN (2026-06-30): the user's PLAYABLE boot (cc_show offline lobby)
# needs NO real entity (width=1 = clean cc_show); delivering the real PERSISTING entity (width=2) while cc_show
# also drives makes BOTH fight -> cc_show's loading cover never dismisses (the ~60% stall the user hit). So:
# width=2 ONLY when ROS_ENTITY_WIN=1 (Tier-2 dev path, which also flips attach_armplay's cc_show-suppress gate);
# else width=1 (drop the entity -> clean playable cc_show). Explicit ROS_PUSH_WIDTH still overrides.
PUSH_WIDTH = int(os.environ.get("ROS_PUSH_WIDTH", "2" if os.environ.get("ROS_ENTITY_WIN", "") == "1" else "1"))
# (history: width=2 is the only effect-proven createBasePlayer, memory 2026-06-27; the entity-delivery agent's
# createCellPlayer/spaceData (all channel_msg). entity_method picks its own width (2 for msgid<=190).


def channel_encrypt(inner):
    """Wrap an inner Mercury packet in the client's CompressionEncryptionFilter format (RE'd live:
    send 0x2434d0/0x243560, recv 0x242df0/0x242d10). The :20015 channel's Blowfish recv-filter shreds a
    plaintext reply BEFORE handleMessage, so the whole reply must be encrypted exactly like the client's
    send path: append the uncompressed flag 0x4e INSIDE the block, pad to a multiple of 8 where the LAST
    byte = the wastage/pad count (1..8), then Blowfish-CBC-IV0 (plaintext-chain) encrypt the entire thing.
    Cipher == the loginApp body cipher (same encrypt_cbc_iv0); key == bfctx.bin (forced via 0x242df0).
    Datagram body = ciphertext only (no plaintext header; the dispatcher routes by UDP source addr)."""
    P = inner + b"\x4e"                        # 'N' = uncompressed, the last real byte of the plaintext
    L = len(P)
    cl = ((-(L + 1)) & 7) + 1                  # wastage count, 1..8  (== 0x243631 neg/and7/inc)
    P = P + b"\x00" * (cl - 1) + bytes([cl])   # pad, final byte = wastage count -> len(P) % 8 == 0
    _c = active_channel_cipher()
    return _c.encrypt_cbc_iv0(P) if _c else P


def channel_decrypt(blob):
    """Inverse of channel_encrypt: Blowfish-CBC-IV0 decrypt, strip the wastage pad + the 0x4e flag ->
    the inner Mercury packet. Returns None if it doesn't look like an uncompressed channel packet."""
    if not _bfctx or not blob or len(blob) % 8 != 0:
        return None
    try:
        P = active_channel_cipher().decrypt_cbc_iv0(blob)
    except Exception:
        return None
    cl = P[-1]                                  # wastage/pad count (1..8)
    if cl < 1 or cl > 8 or cl >= len(P):
        return None
    P = P[:-cl]                                 # strip the padding
    if not P or P[-1] != 0x4e:                  # 0x4e = uncompressed flag (compressed not handled yet)
        return None
    return P[:-1]                               # strip the flag -> inner Mercury packet


def channel_rx(blob):
    """Decrypt an incoming CLIENT channel packet -> inner Mercury packet. The client's send filter is the
    plain EncryptionFilter: [Mercury packet][pad...][wastage byte] (NO 0x4e compression flag), so we strip
    only the wastage bytes. Returns None on bad length / wastage."""
    if not _bfctx or not blob or len(blob) % 8 != 0:
        return None
    try:
        P = active_channel_cipher().decrypt_cbc_iv0(blob)
    except Exception:
        return None
    cl = P[-1]
    if not (1 <= cl <= 8) or cl >= len(P):
        return None
    return P[:-cl]


# --- UPSTREAM DECODER (2026-06-30 Tier-2 persistence agent): after the real entity exists the client makes
#     in-game-login RPCs (LoginProxy.handshake, then base exposed calls like getGMTable / the enter-game flow).
#     The blocker = the entity dies ~2-5s after creation; the leading suspect is an UNANSWERED reliable RPC
#     (resend ceiling) vs a login-completion DEADLINE. To disambiguate empirically we decode + log EVERY client
#     channel packet's msgid (NOT just the first 24 reliable ones) + keep a per-msgid histogram, so a repeated
#     unanswered reliable RPC (same msgid resent N times then disconnect) is visible. Observation only -- does
#     NOT change ACK/push behaviour. ---
UPLOG = os.environ.get("ROS_UPSTREAM_LOG", os.path.join(HERE, "logs", "UPSTREAM.txt"))
_up_hist = {}        # msgid -> total count seen
_up_logged = [0]     # how many per-packet lines we've written (cap to avoid runaway)
_UP_LOG_CAP = 400


def uplog(s):
    with _lock:
        try:
            with open(UPLOG, "a", encoding="utf-8", errors="replace") as f:
                f.write("[%.3f] %s\n" % (time.time(), s))
        except Exception:
            pass


def decode_upstream(merc, addr, reliable, seq):
    """Best-effort decode of a decrypted client->server inner Mercury packet for OBSERVATION. Logs the leading
    message header (flags, msgid, reliable, seq) + hex, and bumps the msgid histogram. A packet may bundle
    several messages; we only break out the first header (enough to see which RPC the client is (re)sending)."""
    if not merc or len(merc) < 3:
        return
    flags = struct.unpack_from("<H", merc, 0)[0]
    msgid = merc[2]
    _up_hist[msgid] = _up_hist.get(msgid, 0) + 1
    if _up_logged[0] < _UP_LOG_CAP:
        _up_logged[0] += 1
        body = merc[3:len(merc) - 4] if reliable else merc[3:]
        uplog("[UP] %s flags=0x%04x msgid=%3d (0x%02x) reliable=%d seq=%s len=%d  body=%s"
              % (addr, flags, msgid, msgid, int(reliable), seq, len(merc), body[:48].hex(" ")))
    # periodic histogram dump so an unanswered-RPC resend pattern is obvious
    tot = sum(_up_hist.values())
    if tot % 25 == 0:
        uplog("[UP-HIST] after %d pkts: %s"
              % (tot, ", ".join("msgid%d=%d" % (k, v) for k, v in sorted(_up_hist.items()))))


def channel_encrypt_plain(inner):
    """Like channel_encrypt but WITHOUT the 0x4e compression flag -- matches the CLIENT's own send format
    ([Mercury packet][pad][wastage byte], no flag). For footer-bearing packets (acks) where a trailing 0x4e
    would be misread as the first tail-footer byte."""
    if not _bfctx:
        return inner
    L = len(inner)
    cl = (-L) % 8 or 8                          # pad count 1..8, last byte = wastage count
    return active_channel_cipher().encrypt_cbc_iv0(inner + b"\x00" * (cl - 1) + bytes([cl]))


# PUSH_PLAIN (entity-delivery A/B, 2026-06-30): if set, createBasePlayer (channel_msg) + entity-method pushes
# are sent PLAIN (channel_encrypt_plain, NO 0x4e) -- the SAME format the durability fix proved correct for
# ACKs (this channel's client filter is a plain Mercury::EncryptionFilter; the 0x4e is never stripped). The
# legacy default keeps 0x4e (createBasePlayer was effect-proven with a trailing 0x4e in the 2026-06-27 harness
# era), so this is a ready fallback IF a clean boot still shows BigWorld.entities=0 after the burst.
PUSH_PLAIN = int(os.environ.get("ROS_PUSH_PLAIN", "1"))


ACK_ORDER = int(os.environ.get("ROS_ACK_ORDER", "1"))   # 0=[ackCount][seq], 1=[seq][ackCount] (footers read tail-first => ackCount last)
# ACK_ORDER MUST be 1. LIVE-VERIFIED against the genuine footer parser (Nub::processFilteredPacket, footer
# loop +0x1d2bf0..+0x1d2f00): for FLAG_HAS_ACKS the parser reads ackCount from the LAST footer byte
# (+0x1d2cdb movzx edx,[rcx+rsi+0x60]) and each ack seq from the 4 bytes right after the 2-byte flags word
# (+0x1d2daa mov r13d,[rax+rsi+0x60] -> delResendTimer +0x1d2db5). So the wire footer is
# [flags 0x000C][seq u32][ackCount u8] = ACK_ORDER 1.
#
# *** ACK_PLAIN MUST BE 1 (no 0x4e). LIVE-RE'd 2026-06-30 (trace_ack), this OVERTURNS the prior KB/memory
# claim that the channel uses CompressionEncryptionFilter and needs a 0x4e/0x38 compression flag. ***
# Hooking the live client during the authenticate-resend churn proved: (a) CompressionEncryptionFilter::recv
# (0x243240) is NEVER invoked for this channel -- its recv chain is a PLAIN Mercury::EncryptionFilter
# (0x242df0) with NO compression wrapper (the 0x4e-strip at +0x24329d/+0x2432a6 therefore never runs); and
# (b) every 0x4e ACK tripped "Nub::processFilteredPacket: Not enough footers for N acks" (+0x1d2d4d) because
# the un-stripped trailing 0x4e is read as ackCount=0x4e(78) -> needs 312 footer bytes -> drop BEFORE
# delResendTimer -> the client's reliable `authenticate` resend window never clears -> once-off resend
# ceiling -> onAddressDead -> entity wiped -> churn. A PLAIN ack (last byte = ackCount=0x01) is read cleanly
# by the same parser -> delResendTimer(seq) -> resend clears. (Entity/createBasePlayer pushes tolerate the
# spurious 0x4e only because they carry NO ack/seq footer for it to corrupt; an ACK is footer-only, so the
# 0x4e is fatal there.) Override only to A/B test.
ACK_PLAIN = int(os.environ.get("ROS_ACK_PLAIN", "1"))   # 1=plain (CORRECT, no compression on this channel); 0=legacy 0x4e (DROPPED)


def build_ack(seq):
    """Minimal Mercury ACK: flags=0x000C (HAS_ACKS|ON_CHANNEL), ack footer [seq u32][ackCount=1] (the
    tail-first footer reader takes ackCount from the last byte, then the preceding u32 as the acked seq).
    Acking the client's reliable seq clears its resend window (RE: Channel::delResendTimer 0x2397b0) so the
    client stops resending its reliable `authenticate` -> no once-off resend-ceiling disconnect. The packet is
    sent PLAIN (channel_encrypt_plain, NO 0x4e) because this channel's filter is a plain EncryptionFilter --
    see ACK_PLAIN note above (live-verified)."""
    if ACK_ORDER == 0:
        footer = bytes([1]) + struct.pack("<I", seq & 0xffffffff)
    else:
        footer = struct.pack("<I", seq & 0xffffffff) + bytes([1])
    inner = struct.pack("<H", 0x000C) + footer
    return channel_encrypt_plain(inner) if ACK_PLAIN else channel_encrypt(inner)


KEEPALIVE = float(os.environ.get("ROS_KEEPALIVE", "0"))   # >0 = send a keepalive ack every N sec to the active conn
_last_addr = [None]                                       # the connection we last interacted with (for keepalive)


def keepalive_loop(s):
    """Proactively send a keepalive ack to the active connection so the client's InactivityTimeout never fires
    (after the client's authenticate is acked it stops sending, so the server must keep the channel warm)."""
    while True:
        time.sleep(KEEPALIVE if KEEPALIVE > 0 else 2.0)
        a = _last_addr[0]
        if a is not None and KEEPALIVE > 0:
            try:
                s.sendto(build_ack(0), a)
            except Exception:
                pass


# --- on-channel server->client downstream message (RE 2026-06-27, on-channel-send agent) ----------
# Inner Mercury packet: [u16 flags][u8 msgid][length field][payload][u32 sequence footer] -> channel_encrypt.
# flags = ON_CHANNEL(0x08) | HAS_SEQUENCE(0x40) = 0x48, non-reliable so it dispatches on arrival (no ack/
# resend window). length field: OMIT for a FIXED-length message; else `width` bytes LE = len(payload).
# Dispatch on the client: msgid indexes InterfaceElement[ [Nub+0x48] + msgid*0x20 ]; handler @ [ie+0x10].
_chan_seq = [0]   # monotonic channel sequence number (the HAS_SEQUENCE footer)
_chan_logged = [0]   # how many client channel packets we've decrypted+logged (to learn the footer format)


def channel_msg(msgid, payload=b"", fixed=False, width=2):
    flags = PUSH_FLAGS                               # 0x08=ON_CHANNEL; 0x48=+HAS_SEQUENCE; 0x58=+IS_RELIABLE
    lenfield = b"" if fixed else struct.pack("<I", len(payload))[:width]
    inner = struct.pack("<H", flags) + bytes([msgid & 0xff]) + lenfield + payload
    if flags & 0x40:                                 # HAS_SEQUENCE_NUMBER -> u32 seq footer at the tail
        inner += struct.pack("<I", _chan_seq[0]); _chan_seq[0] += 1
    if not ENC:
        return inner
    return channel_encrypt_plain(inner) if PUSH_PLAIN else channel_encrypt(inner)


def bw_python(obj=None):
    """BigWorld PYTHON arg = pickle bytes as a 1-byte-length-prefixed blob (best-guess for the trigger)."""
    import pickle
    p = pickle.dumps(obj, protocol=2)
    return bytes([len(p) & 0xff]) + p


ENTITY_FLAGS = int(os.environ.get("ROS_ENTITY_FLAGS", "0x08"), 0)   # 0x08 non-reliable; 0x58 reliable (+seq)


def entity_method(entity_id, method_index, args=b""):
    """Server->client entity method call (RE 2026-06-28): msgid = 128+exposedClientMethodIndex; payload =
    [u32 entityID][args in BigWorld stream order]. Per-slot length width: msgid 128-190 -> 2 bytes,
    191-251 -> 1 byte.
    Encryption follows the running PUSH_PLAIN default: plain EncryptionFilter framing, no 0x4e compression
    marker. Set ROS_PUSH_PLAIN=0 only for legacy A/B tests.
    Dispatch on client: shared handler +1fcfd0 (index=msgid&0x7f) -> +1fcd40 reads u32 entityID from stream."""
    msgid = 128 + method_index
    width = 2 if msgid <= 190 else 1
    payload = struct.pack("<I", entity_id) + args
    lenfield = struct.pack("<I", len(payload))[:width]
    inner = struct.pack("<H", ENTITY_FLAGS) + bytes([msgid & 0xff]) + lenfield + payload
    if ENTITY_FLAGS & 0x40:
        inner += struct.pack("<I", _chan_seq[0]); _chan_seq[0] += 1
    return channel_encrypt_plain(inner) if PUSH_PLAIN else channel_encrypt(inner)


SWEEP = int(os.environ.get("ROS_SWEEP", "0"))           # 1 = sweep entity-method indices to find onChannelLogin
SWEEP_LO = int(os.environ.get("ROS_SWEEP_LO", "0"))
SWEEP_HI = int(os.environ.get("ROS_SWEEP_HI", "63"))
PREP = int(os.environ.get("ROS_PREP", "0"))             # 1 = send updateFrequencyNotification + setGameTime before createBasePlayer
UPDATE_HZ = int(os.environ.get("ROS_UPDATE_HZ", "10"))
GAME_TIME = int(os.environ.get("ROS_GAME_TIME", "0"))

# ===========================================================================
#  ENTITY-CREATION BURST CHAIN (LoginProxy -> Account -> Avatar -> loadMap)
#  Drive the server-side downstream sequence that walks the client from the
#  login proxy into the hall. Each stage is gated by ROS_STAGE so we can
#  advance/observe one step at a time (per RE_METHODOLOGY: observe the game).
#
#  Runtime EntityTypeIDs (live-verified from the 208-entry client type vector):
#    LoginProxy=0x28  Account=0x29  Avatar=0x2b
#  createBasePlayer = channel msgid 5, var-len width 2,
#    payload = [u32 entityID][u16 entityTypeID][client base-prop stream].
#  The base-prop stream carries ONLY the BASE_AND_CLIENT properties, in def
#  order (interfaces in <Implements> order, then own <Properties>). Proven by
#  LoginProxy: it implements only iProxyNoCell and has 0 own client base props
#  -> its stream was EMPTY (010000012800) and PlayerLoginProxy built cleanly.
# ===========================================================================
STAGE = int(os.environ.get("ROS_STAGE", "1"))                  # highest stage to drive to (1..5)
STAGE_REPEAT = int(os.environ.get("ROS_STAGE_REPEAT", "1"))    # channel pushes per stage before advancing
# *** DEFAULT 4->1 (2026-06-30): with PUSH_ON_RELIABLE=1 the burst advances ONE stage per client reliable
# response (authenticate -> handshake -> handshake), so each createBasePlayer is delivered EXACTLY ONCE and the
# whole chain (LoginProxy->Account->onLogin) completes within the ~3 reliable packets the client actually sends.
# With the old default 4, a reliable-gated burst would need 12 reliable packets to reach stage3 and would stall
# at stage1 (the client only sends ~3). Set ROS_STAGE_REPEAT>1 + ROS_PUSH_ON_RELIABLE=0 for the legacy mode. ***
PUSH_ANY = int(os.environ.get("ROS_PUSH_ANY", "0"))           # 1 = push to ANY active channel addr (the game is
#   already logged on from a prior boot -> we never see a fresh login request, so push on channel traffic).
ACCOUNT_EID  = int(os.environ.get("ROS_ACCOUNT_EID", "0x01000002"), 0)
AVATAR_EID   = int(os.environ.get("ROS_AVATAR_EID", "0x01000003"), 0)
ACCOUNT_TYPE = int(os.environ.get("ROS_ACCOUNT_TYPE", "0x14"), 0)
AVATAR_TYPE  = int(os.environ.get("ROS_AVATAR_TYPE", "0x15"), 0)
# --- Account CLIENT-method exposed indices (msgid = 128+index). OLD 32-bit publish XMLs:
#   Account <Implements> = iProxyNoCell, iQueue, iActivation; client-method table = each
#   interface's client methods (in <Implements> order, recursively interface-first) THEN Account's own.
#     iProxyNoCell  = 68f77735 -> 7 own client methods
#                     (onSetSwitches, onSetConst, onAddForbiddenID, onDelForbiddenID,
#                      sendHotfixMD5, sendHotfix, syncGameMode) -> indices 0..6.
#     iQueue        = 9671fd21 -> onRankRefresh, onEnterQueueFailed -> indices 7..8.
#     iActivation   = ffde8f29 -> onRequireActivation -> index 9.
#     Account own   -> loadSceneAfterReconnect(10), onLogin(11), onChannelLogin(12), refreshSwitches(13), ...
#   The previous 15/16 defaults came from the newer 64-bit method table and silently missed the callbacks here.
#   Override via env if a live ROS_ONLOGIN_SWEEP disproves it.
ONLOGIN_IDX        = int(os.environ.get("ROS_ONLOGIN_IDX", "11"))         # Account.onLogin(INT32,STRING) idx
ONCHANNELLOGIN_IDX = int(os.environ.get("ROS_ONCHANNELLOGIN_IDX", "12"))  # Account.onChannelLogin(UINT8,PYTHON) idx
CHANNELLOGIN_OK    = int(os.environ.get("ROS_CHANNELLOGIN_OK", "0"))      # ChannelLoginRetEnum.OK (UINT8, assumed 0)
SAUTH_UID          = os.environ.get("ROS_SAUTH_UID", "1")
SAUTH_AID          = os.environ.get("ROS_SAUTH_AID", "1")
SAUTH_USERNAME     = os.environ.get("ROS_SAUTH_USERNAME", "player")
SAUTH_SERVERNAME   = os.environ.get("ROS_SAUTH_SERVERNAME", "RosOfflineReborn")
# Live-confirm the onLogin index: push onLogin(OK,'') to every index in [LO..HI] (one per channel pkt) and
# watch which dismisses 'UILoginLoop' (Account.onLogin's only OK-path effect). 0 = off (use ONLOGIN_IDX).
ONLOGIN_SWEEP    = int(os.environ.get("ROS_ONLOGIN_SWEEP", "0"))
ONLOGIN_SWEEP_LO = int(os.environ.get("ROS_ONLOGIN_SWEEP_LO", "11"))
ONLOGIN_SWEEP_HI = int(os.environ.get("ROS_ONLOGIN_SWEEP_HI", "22"))
_onlogin_sweep_at = [ONLOGIN_SWEEP_LO]
CELL_MSGID   = int(os.environ.get("ROS_CELL_MSGID", "6"))      # createCellPlayer
SPACE_MSGID  = int(os.environ.get("ROS_SPACE_MSGID", "7"))     # spaceData
LOADMAP_IDX  = int(os.environ.get("ROS_LOADMAP_IDX", "-1"))    # Avatar.loadMap client-method exposed index
HALL_MAP_ID  = int(os.environ.get("ROS_HALL_MAP_ID", "20"))
_push_count = {}   # addr -> how many downstream pushes we've sent it (drives stage progression)
_athlete_pushed = set()   # addrs we've already giveClientTo(Athlete) (push once)

# ===========================================================================
#  ROLE-LIST / CREATE-CHARACTER (RE'd 2026-06-28, cc_findtrigger/cc_show, live-verified client-side)
# ---------------------------------------------------------------------------
#  GOAL: after the Account entity is created, make the client leave the login
#  screen and show the Create-Character screen (ui.UISelectCharacter: 3D char +
#  "Tap to Enter Name" + CREATE + gender select).
#
#  HOW THE CLIENT DECIDES (the real mechanism, from the live game's own code):
#   * The Account CLIENT method `onLogin(INT32 ret, STRING reason)` (Account.py:159)
#     is the login RESULT callback: ret==LoginRetCode.OK just DISMISSES the
#     'UILoginLoop' loading UI (it does NOT itself navigate).
#   * The actual login-screen<->create-character switch is
#     `ConnectMonitor.showLogOffUI()` (ConnectMonitor.py:496): it reads
#     `Globals.MAP_ID` and, when MAP_ID == -1 (no last map / no character),
#     does `uiMgr.destroy_ui_obj(UILogin); uiMgr.enter_ui('UISelectCharacter')`.
#     (When MAP_ID != -1 it routes to UILogin / loads the map instead.)
#   * So there is NO literal "onRoleList" RPC on the Account in this build -- an
#     EMPTY role list == "the server delivered Account + onLogin(OK) but NO
#     Avatar/character, so MAP_ID stays -1" -> the client's post-login logic
#     calls showLogOffUI() -> UISelectCharacter.
#
#  WHAT THE SERVER PUSHES (this stage): the canonical empty-role-list signal =
#     Account.onLogin(ret=LoginRetCode.OK=0, reason="")   [an Account CLIENT
#     entity method: msgid 128+exposedIndex, payload [u32 AccountEID][INT32 ret]
#     [STRING reason]], and it intentionally does NOT create an Avatar / sets no
#     map, so MAP_ID stays -1 -> create-character.
#  The exposed index is RUNTIME-generated from the def ordering (interfaces
#  first); set it via ROS_ONLOGIN_IDX (recover with ROS_SWEEP once a stable
#  entity exists). LoginRetCode.OK is 0 in this build (Account.onLogin checks it).
#
#  NOTE ON LIVE DELIVERY: this push rides the same baseApp entity channel whose
#  single-connection STABILITY is the project's known open blocker (the client
#  re-logs-in ~every 5s and wipes the entity). When that is fixed this stage
#  delivers the create-character transition over the real protocol. Until then,
#  the SAME transition is produced client-side by cc_show.py / attach_armplay.py
#  (sanctioned client-side drive, exactly like the hall-render path).
# ===========================================================================
SEND_ROLELIST = int(os.environ.get("ROS_SEND_ROLELIST", "0"))   # 1 = push the empty-role-list (onLogin OK) signal
LOGIN_OK      = int(os.environ.get("ROS_LOGIN_OK", "0"))        # LoginRetCode.OK value (0 in this build)

# --- giveClientTo(Athlete): the GENUINE lobby player switch (TIER2_SPEC STEP 9). After onChannelLogin+onLogin
#     the server re-points BigWorld.player() to the Athlete via a 3rd createBasePlayer (Athlete typeID 0x16,
#     iProxyNoCell, own BASE_AND_CLIENT stream). PlayerAthlete.onBecomePlayer runs setInHall(True)/onLoadCharacter ->
#     the client is in the HALL (no longer login-pending), so it stops the login-completion countdown that
#     otherwise disconnects (resend ceiling) and wipes the proxy. Without this the entity is created but never
#     stabilised -> torn down (E1/E3: stopping at Account is the WRONG target). ---
PUSH_ATHLETE = int(os.environ.get("ROS_PUSH_ATHLETE", "0"))      # 1 = giveClientTo(Athlete) after onLogin
ATHLETE_EID  = int(os.environ.get("ROS_ATHLETE_EID", "0x01000003"), 0)
ATHLETE_TYPE = int(os.environ.get("ROS_ATHLETE_TYPE", "0x16"), 0)   # OLD 32-bit runtime typeID


def sauth_dict():
    """The pickled sauthInfo dict for Account.onChannelLogin / channel_login.onLoginByServerSauth.
    Keys read by the client: 'uid' (channel_login.onLoginByServerSauth + Account.onChannelLogin co_const[4]),
    'aid' (USERINFO_AID), 'username' (Account.onChannelLogin co_const[7] -> ConnectMonitor.username),
    'server_name' (co_const[8] -> ConnectMonitor.servername). Source: KB/src/channel_login.dump.txt:415-439,
    Account.dump.txt:104. Values are placeholders -- the client only stores/displays them."""
    return {"uid": SAUTH_UID, "aid": SAUTH_AID, "username": SAUTH_USERNAME, "server_name": SAUTH_SERVERNAME}


def onchannellogin_args():
    """Args for Account.onChannelLogin(UINT8 ret, PYTHON sauthInfo)  (def Account_3F2FECCF.xml:96-99)."""
    return enc_prop("UINT8", CHANNELLOGIN_OK) + enc_prop("PYTHON", sauth_dict())


def onlogin_args():
    """Args for Account.onLogin(INT32 ret, STRING reason): ret=LoginRetCode.OK=0, reason="" (def :92-95)."""
    return enc_prop("INT32", LOGIN_OK) + enc_prop("STRING", "")


def push_onchannellogin(s, addr):
    """Push Account.onChannelLogin(OK, sauthInfo). ret==ChannelLoginRetEnum.OK -> the client runs
    channel_login.onLoginByServerSauth(sauthInfo) -> game_login_success (channel-login complete). This is the
    prerequisite that must precede onLogin (T2_03 STEP 7). Exposed client-method index 12 (msgid 140) for
    Account -- derived from the def XMLs (see ONCHANNELLOGIN_IDX)."""
    if ONCHANNELLOGIN_IDX < 0:
        return
    args = onchannellogin_args()
    s.sendto(entity_method(ACCOUNT_EID, ONCHANNELLOGIN_IDX, args), addr)
    log("           -> [login] Account.onChannelLogin(OK=%d, sauth=%r) idx=%d msgid=%d args=%s"
        % (CHANNELLOGIN_OK, sauth_dict(), ONCHANNELLOGIN_IDX, 128 + ONCHANNELLOGIN_IDX, args.hex()))


def push_rolelist(s, addr):
    """Push the genuine login-completion signal so the client LEAVES UILoginLoop and stops the resend-ceiling
    churn:  Account.onChannelLogin(OK, sauth)  THEN  Account.onLogin(OK, "").
    onChannelLogin runs channel_login.onLoginByServerSauth -> game_login_success; onLogin(0,"") dismisses
    'UILoginLoop' (Account.dump.txt:164-174 -> uiMgr.leave_ui('UILoginLoop')). With NO Avatar/role delivered
    and MAP_ID == -1 the post-login logic then routes to the Create-Character screen.
    Exposed client-method indices: onChannelLogin=12 (msgid 140), onLogin=11 (msgid 139) -- DERIVED from the
    Account def + its interface defs (see ONLOGIN_IDX/ONCHANNELLOGIN_IDX). Set ROS_ONLOGIN_SWEEP=1 to instead
    sweep onLogin over [LO..HI] and watch which index dismisses UILoginLoop (live confirmation)."""
    # 1) onChannelLogin first (channel-login -> game_login_success), then 2) onLogin (leave UILoginLoop).
    push_onchannellogin(s, addr)
    if ONLOGIN_SWEEP:
        idx = _onlogin_sweep_at[0]
        if idx <= ONLOGIN_SWEEP_HI:
            s.sendto(entity_method(ACCOUNT_EID, idx, onlogin_args()), addr)
            log("           -> [onlogin-SWEEP] Account.onLogin(OK,'') idx=%d msgid=%d  (watch UILoginLoop dismiss)"
                % (idx, 128 + idx))
            _onlogin_sweep_at[0] = idx + 1
        return
    if ONLOGIN_IDX < 0:
        log("           -> [login] ROS_ONLOGIN_IDX not set; cannot push Account.onLogin")
        return
    args = onlogin_args()
    s.sendto(entity_method(ACCOUNT_EID, ONLOGIN_IDX, args), addr)
    log("           -> [login] Account.onLogin(OK=%d,'') idx=%d msgid=%d args=%s  (leave UILoginLoop -> Create-Character)"
        % (LOGIN_OK, ONLOGIN_IDX, 128 + ONLOGIN_IDX, args.hex()))


# --- BigWorld property stream encoders (createFromStream widths). Used to build the client base-prop stream
#     from a def's BASE_AND_CLIENT properties. Only the scalar types we actually need are implemented; the
#     serializer raises on an unimplemented type so a wrong guess fails loudly (observe-the-error).
def _packed_int(n):
    """BigWorld BinaryIStream packed length: 1 byte if <0xff else 0xff + 3-byte LE."""
    if n < 0xff:
        return bytes([n])
    return b"\xff" + struct.pack("<I", n)[:3]


def enc_prop(ptype, value=None):
    t = ptype.upper()
    if t.startswith("ARRAY"):
        t = "ARRAY"
    if t in ("PY_DICT", "PY_SET", "PY_CLASS", "PY_SIMPLE"):
        t = "PYTHON"
    if t == "SCORE":
        t = "UINT64"
    if t == "PLAYER_RANK_RECORD":
        return struct.pack("<I", 0)                     # fixed-dict elements: ARRAY<PLAYER_RANK_ITEM>
    if t in ("DTS_APPEARANCE_PACKAGE3", "DTS_APPEARANCE_REPERTORY_PACKAGE3"):
        return dts_package3_stream()
    if t == "CHILD_BASE_CLIENT_PROPERTY_LIST":
        return child_base_client_property_list_stream()
    if t in ("BOOL", "INT8", "UINT8", "INT-8", "UINT-8"):
        return struct.pack("<B", (value or 0) & 0xff)
    if t in ("INT16", "UINT16"):
        return struct.pack("<H", (value or 0) & 0xffff)
    if t in ("INT32", "INT"):
        return struct.pack("<i", value or 0)
    if t in ("UINT32", "UINT"):
        return struct.pack("<I", (value or 0) & 0xffffffff)
    if t in ("INT64", "UINT64"):
        return struct.pack("<q", value or 0)
    if t in ("FLOAT", "FLOAT32"):
        return struct.pack("<f", value or 0.0)
    if t in ("DOUBLE", "FLOAT64"):
        return struct.pack("<d", value or 0.0)
    if t in ("STRING", "BLOB", "KEY_NAME"):
        b = (value or "")
        b = b.encode() if isinstance(b, str) else b
        return _packed_int(len(b)) + b
    if t == "OBJECT_UUID":
        b = value or (b"\x00" * 16)
        b = b.encode() if isinstance(b, str) else b
        b = (b + (b"\x00" * 16))[:16]
        if int(os.environ.get("ROS_UUID_RAW", "0")):
            return b
        return _packed_int(len(b)) + b
    if t == "PYTHON":
        import pickle
        p = pickle.dumps(value, protocol=2)
        return _packed_int(len(p)) + p
    if t in ("VECTOR2",):
        return struct.pack("<2f", *(value or (0, 0)))
    if t in ("VECTOR3",):
        return struct.pack("<3f", *(value or (0, 0, 0)))
    # cell-prop types (createCellPlayer stream)
    if t in ("ENTITY_ID",):
        return struct.pack("<i", value or 0)
    if t in ("GID", "DBID"):
        return struct.pack("<q", value or 0)             # 8-byte global/db id (width TBD)
    if t in ("UUID",):
        return b"\x00" * 16
    if t in ("ARRAY",):
        if int(os.environ.get("ROS_ARRAY_COUNT_U32", "0")):
            return struct.pack("<I", 0)
        return _packed_int(0)                            # BigWorld packed element count
    raise NotImplementedError("enc_prop: unhandled type %r" % ptype)


def dts_package3_stream():
    """Default PackageConvert3 fixed-dict: itemList=[], layoutInfo=[], capacity=0."""
    return b"".join((
        enc_prop("ARRAY", []),
        enc_prop("PYTHON", []),
        enc_prop("UINT32", 0),
    ))


def child_base_client_property_list_stream():
    """iChildTable.childBaseClientPropertyList default.

    The OLD client declares this as ARRAY<FIXED_DICT> size 1. It appears before
    Athlete.hostID, so even an empty offline role must serialize the one default
    child record to keep the remaining stream aligned.
    """
    return b"".join((
        _packed_int(1),
        enc_prop("INT64", 0),       # huiliuLastOnlineTimeInReturn
        enc_prop("BOOL", 0),        # huiliuIsReturnState
        enc_prop("INT32", 0),       # huiliuOldPlayerReturnVersion
        enc_prop("INT32", 0),       # huiliuLoginAwardLevel
        enc_prop("INT64", 0),       # huiliuReturnStateStartTime
        enc_prop("INT64", 0),       # huiliuLoginAwardGetTime
        enc_prop("DTS_APPEARANCE_REPERTORY_PACKAGE3", None),
        enc_prop("BOOL", 0),        # allowFirstDownloadFPSMode
        enc_prop("BOOL", 0),        # isPauseDownloadingFPSMode
        enc_prop("INT32", 0),       # huiliuOldPlayerTaskProgress
        enc_prop("PY_DICT", {}),    # huiliuOldPlayerTaskData
        enc_prop("ARRAY", []),      # huiliuProgressAwardInfo
        enc_prop("PY_DICT", {}),    # huiliuOldPlayerTaskGetData
        enc_prop("INT32", 0),       # huiliuHadStateOnce
        enc_prop("PYTHON", {}),     # itemConvertTimes
        enc_prop("PYTHON", {}),     # timeRangePayAwardInfo
        enc_prop("INT8", 0),        # dataRedHint
        enc_prop("STRING", ""),     # portrait
    ))


# Client-visible BASE prop streams. In this build createBasePlayer streams the entity's own
# BASE_AND_CLIENT props in the flattened interface order first, then the entity's own props.
def iproxynocell_base_stream():
    name = os.environ.get("ROS_PLAYER_NAME", "RoSGuest")
    nick = os.environ.get("ROS_PLAYER_NICK", "Survivor")
    gid = int(os.environ.get("ROS_PLAYER_GID", "10001"), 0)
    return b"".join((
        enc_prop("OBJECT_UUID", b"\x00" * 16),
        enc_prop("KEY_NAME", name),
        enc_prop("KEY_NAME", name),
        enc_prop("KEY_NAME", name),
        enc_prop("KEY_NAME", nick),
        enc_prop("GID", gid),
    ))


def loginproxy_base_stream():
    return b""


def account_base_stream():
    return iproxynocell_base_stream() + enc_prop("BOOL", 0)


def athlete_interface_base_stream():
    name = os.environ.get("ROS_PLAYER_NAME", "RoSGuest")
    nick = os.environ.get("ROS_PLAYER_NICK", "Survivor")
    gid = int(os.environ.get("ROS_PLAYER_GID", "10001"), 0)
    fields = [
        ("OBJECT_UUID", b"\x00" * 16),  # playerUUID
        ("KEY_NAME", name),  # playerName
        ("KEY_NAME", name),  # bindedPlayerName
        ("KEY_NAME", name),  # identifierName
        ("KEY_NAME", nick),  # baseNickname
        ("GID", gid),  # gid
        ("STRING", ""),  # lastBindMonth
        ("STRING", ""),  # encBindedPhoneNumber
        ("BOOL", 0),  # hasGetMonthlyAward
        ("BOOL", 0),  # hasBindPhone
        ("BOOL", 0),  # firstTimeBind
        ("STRING", ""),  # mobileAccountLastAwardMonth
        ("PYTHON", {}),  # telNoInviteInfo
        ("BOOL", 0),  # canMatchBigMap
        ("BOOL", 0),  # canMatchFPSMode
        ("INT8", 0),  # occupation
        ("BOOL", 0),  # isMuzzled
        ("INT32", 0),  # historyPayedYuanbao
        ("ARRAY", None),  # historyPayGoodsIDs
        ("INT32", 0),  # firstPayStateAdvance
        ("INT32", 0),  # payYuanbaoDuringEvent
        ("PYTHON", {}),  # payRebateAwardInfo
        ("INT64", 0),  # payRebateVersion
        ("INT32", 0),  # newFirstPayState
        ("INT32", 0),  # newFirstPayTime
        ("INT32", 0),  # newFirstPayAccumulate
        ("INT32", 0),  # newFirstPayAccumulateState
        ("INT32", 0),  # payMoneyDuringMonth
        ("PYTHON", {}),  # monthPayRebateAwardInfo
        ("INT64", 0),  # monthPayRebateVersion
        ("PLAYER_RANK_RECORD", None),  # rankRecord
        ("SCORE", 0),  # score
        ("INT64", 0),  # maxScore
        ("INT32", 0),  # ownSeasonID
        ("BOOL", 0),  # hasNewInfo
        ("ARRAY", None),  # currencyList
        ("ARRAY", None),  # freezedCurrencyIDs
        ("INT64", 0),  # gp
        ("UINT64", 0),  # sp
        ("INT64", 0),  # freeYuanbao
        ("INT64", 0),  # payYuanbao
        ("BOOL", 0),  # isFreezeYuanbao
        ("PYTHON", {}),  # instantExchangedCurrency
        ("INT32", 0),  # lastWroteLoveLetter2018
        ("INT32", 0),  # lastLikeLoveLetter2018
        ("INT32", 0),  # dayLikeCountLoveLetter2018
        ("PYTHON", {}),  # followList
        ("BOOL", 0),  # needOBRoomTip
        ("BOOL", 0),  # needNormalRoomTip
        ("BOOL", 0),  # canCreateRoom
        ("DTS_APPEARANCE_PACKAGE3", None),  # dtsAppearancePackage
        ("ARRAY", None),  # dtsWearableAppearanceList
        ("ARRAY", None),  # dtsBodyAppearanceList
        ("INT32", 1),  # dtsAppearanceGender
        ("INT8", 0),  # dtsAppearanceEthnicity
        ("ARRAY", None),  # dtsDyeingAppearanceList
        ("ARRAY", None),  # dtsWeaponAppearanceList
        ("ARRAY", None),  # dtsBattlegroundPropAppearanceList
        ("ARRAY", None),  # dtsVehicleAppearanceList
        ("ARRAY", None),  # dtsShowWearableAppearanceList
        ("ARRAY", None),  # dtsShowBodyAppearanceList
        ("ARRAY", None),  # dtsShowDyeingAppearanceList
        ("ARRAY", None),  # dtsShowWeaponAppearanceList
        ("ARRAY", None),  # dtsShowBattlegroundPropAppearanceList
        ("ARRAY", None),  # dtsShowVehicleAppearanceList
        ("ARRAY", None),  # dtsTagAppearanceList
        ("ARRAY", None),  # dtsShowTagAppearanceList
        ("PYTHON", {}),  # newActivityRedPointInfo
        ("INT32", 0),  # shareCount
        ("INT32", 0),  # nextReward
        ("INT32", 0),  # finalReward
        ("ARRAY", None),  # rewards
        ("INT32", 0),  # periodShareCount
        ("INT32", 0),  # periodNextReward
        ("ARRAY", None),  # periodRewards
        ("INT32", 0),  # lastShare
        ("INT32", 0),  # lastOpenDailyBox
        ("INT32", 0),  # lastGetNewbieReward
        ("INT32", 0),  # numFreeChestOpenedToday
        ("INT32", 0),  # dailyActivity
        ("ARRAY", None),  # dailyActivityRewardState
        ("INT32", 0),  # weeklyActivity
        ("ARRAY", None),  # weeklyActivityRewardState
        ("ARRAY", None),  # activityProgress
        ("ARRAY", None),  # activityState
        ("PYTHON", {}),  # customControlSchemeDicts
        ("INT32", 0),  # freshManSurveyLeftCnt
        ("INT32", 0),  # versionSurveyLeftCnt
        ("STRING", ""),  # lastVersionUrl
        ("INT32", 0),  # showSurveyIndex
        ("BOOL", 0),  # showSurveyRedPoint
        ("PY_DICT", {}),  # shareMallGoodCntDictDay
        ("PY_DICT", {}),  # shareMallGoodCntDictWeek
        ("PY_DICT", {}),  # shareMallGoodCntDictForEver
        ("ARRAY", None),  # purchasedWelfare
        ("ARRAY", None),  # nationalityInfo
        ("ARRAY", None),  # courseFavoriteList
        ("INT32", 0),  # blackMarketState
        ("INT32", 0),  # currentBlackMarketItemID
        ("INT32", 0),  # boughtBlackMarketItemID
        ("PYTHON", {}),  # limitPackageBuyTimes
        ("PYTHON", {}),  # halfMonthPackageBuyTimes
        ("INT32", 0),  # quizRebornCard
        ("FLOAT", 0),  # chongdingAward
        ("BOOL", 0),  # inviterSetted
        ("BOOL", 0),  # allowFirstDownloadBigMap
        ("BOOL", 0),  # isPauseDownloadingBigMap
        ("INT32", 0),  # curGameEnterMapType
        ("ARRAY", None),  # exchangedItemList
        ("INT32", 0),  # openSupplyScore
        ("PYTHON", {}),  # openSupplyTimes
        ("PYTHON", {}),  # openMallTimes
        ("PYTHON", {}),  # openHalfMonthPackageTimes
        ("INT32", 0),  # openWorkShopScore
        ("PYTHON", {}),  # openSupplyGiftInfo
        ("INT32", 0),  # appearanceWarehousePoint
        ("INT32", 0),  # appearanceWarehouseLevel
        ("ARRAY", None),  # videoAdvertisementInfo
        ("INT32", 0),  # springGameOpenNum
        ("STRING", ""),  # springGameShareUrl
        ("INT32", 0),  # springShareNum
        ("INT32", 0),  # springInviteNewNum
        ("ARRAY", None),  # springGameInviteAwardList
        ("CHILD_BASE_CLIENT_PROPERTY_LIST", None),  # childBaseClientPropertyList
        ("BOOL", 0),  # equipmentCultivateState
        ("INT32", 0),  # headFrameTag
        ("INT32", 0),  # chatBubbleTag
        ("PYTHON", {}),  # shareGiftInfoTemp
        ("PYTHON", {}),  # battleGiftInfoTemp
        ("PYTHON", {}),  # redPacketGiftInfoTemp
        ("PYTHON", {}),  # watchLiveGiftInfoTemp
        ("PYTHON", {}),  # availableConvertItem
        ("BOOL", 0),  # enableCommanderMode
    ]
    return b"".join(enc_prop(t, v) for t, v in fields)


def athlete_base_stream():
    # OLD Athlete flattening: 133 interface BASE_AND_CLIENT props, then f1373664.xml own props.
    # hostID is the 136th flattened property, so an own-only stream is shifted and leaves hostID missing.
    override = os.environ.get("ROS_ATHLETE_STREAM_HEX")
    if override is not None:
        if override.strip().lower() in ("", "empty", "none"):
            return b""
        return bytes.fromhex("".join(override.split()))
    host_id = int(os.environ.get("ROS_ATHLETE_HOST_ID", "4708287"), 0)
    character_type = int(os.environ.get("ROS_BASE_CHARACTER_TYPE", "10002"), 0)
    now = int(os.environ.get("ROS_ROLE_CREATE_TIME", str(int(time.time()))), 0)
    fields = [
        enc_prop("STRING", ""),          # msToken
        enc_prop("STRING", ""),          # msTicket
        enc_prop("INT32", host_id),      # hostID
        enc_prop("PYTHON", [PUBLIC_HOST, 80, False]), # msHttpAP
        enc_prop("BOOL", 0),             # freshManState
        enc_prop("BOOL", 1),             # finishedDtsTraining
        enc_prop("UINT32", character_type),
        enc_prop("INT32", 1),            # baseLevel
        enc_prop("BOOL", 0),             # isMobileAccount
        enc_prop("FLOAT", 0.0),          # lastLogInTime
        enc_prop("FLOAT", 0.0),          # lastLogOutTime
        enc_prop("FLOAT", 0.0),          # createTime
        enc_prop("INT32", now),          # roleCreatTimestamp
        enc_prop("INT32", 0),            # exp
        enc_prop("ARRAY", []),           # processedRedPoints
        enc_prop("PYTHON", {}),          # redBadgeInfo
        enc_prop("INT32", 0),            # identifyTagID
        enc_prop("BOOL", 1),             # readGMRedhintMsg
        enc_prop("STRING", ""),          # filePickerToken
        enc_prop("INT32", 0),            # tantanSex
        enc_prop("INT32", 0),            # tantanPicCount
    ]
    if int(os.environ.get("ROS_ATHLETE_DUP_BASELEVEL", "0")):
        fields.insert(15, enc_prop("INT32", 1))
    own = b"".join(fields)
    if int(os.environ.get("ROS_ATHLETE_OWN_ONLY", "0")):
        return own
    return athlete_interface_base_stream() + own


def cbp_payload(eid, etype, stream=b""):
    return struct.pack("<I", eid) + struct.pack("<H", etype) + stream


# --- createCellPlayer (msgid 6) + spaceData (msgid 7): place the player in a real space so the NATURAL
#     enterWorld -> enterSpace -> onEnterSpace(pos) path fires (loads map geometry + creates the camera).
#     Format = BigWorld ClientInterface (message names matched ClientInterface exactly):
#       createCellPlayer: [SpaceID u32][EntityID vehicleID u32][Position3D 3*f32][Direction3D 3*f32][cell stream]
#       spaceData:        [SpaceID u32][SpaceEntryID 8B][uint16 key][data...]
#     (The base player id is implicit -- set by the prior createBasePlayer, like BigWorld id_.)
SPACE_ID = int(os.environ.get("ROS_SPACE_ID", "1"))
CELL_POS = tuple(float(x) for x in os.environ.get("ROS_CELL_POS", "0,0,0").split(","))
CELL_DIR = tuple(float(x) for x in os.environ.get("ROS_CELL_DIR", "0,0,0").split(","))
SEND_SPACEDATA = int(os.environ.get("ROS_SEND_SPACEDATA", "1"))
SPACE_KEY = int(os.environ.get("ROS_SPACE_KEY", "0"))
SPACE_DATA_HEX = os.environ.get("ROS_SPACE_DATA_HEX", "")
CELL_STREAM_HEX = os.environ.get("ROS_CELL_STREAM_HEX", "")


def avatar_cell_stream():
    """Rejected partial diagnostic; not a production owner-cell encoder.

    The guarded OLD native table selects 161 owner-cell roots by own bit set
    and base bit clear (domains OWN_CLIENT, CELL_PUBLIC_AND_OWN, ALL_CLIENTS).
    This direct-Avatar XML loop emits only 23 of them, misses 138 flattened
    interface roots, omits CELL_PUBLIC_AND_OWN, and silently skips unsupported
    types. Any output is therefore positionally invalid. Keep this function
    disabled until the captured 161-root/25-node schema has evidence-backed
    values and a consume trace.
    """
    stream = b""
    for nm, ty, fl in own_cell_client_props(AVATAR_DEF):
        try:
            stream += enc_prop(ty)
        except NotImplementedError:
            pass
    return stream


def createcellplayer_payload():
    if CELL_STREAM_HEX:
        cell_stream = bytes.fromhex(CELL_STREAM_HEX)
    else:
        cell_stream = avatar_cell_stream()
    return (struct.pack("<I", SPACE_ID) + struct.pack("<I", 0)
            + struct.pack("<3f", *CELL_POS) + struct.pack("<3f", *CELL_DIR) + cell_stream)


def spacedata_payload():
    data = bytes.fromhex(SPACE_DATA_HEX) if SPACE_DATA_HEX else b""
    entry_id = b"\x00" * 8                      # SpaceEntryID (Mercury::Address 6B + salt 2B)
    return struct.pack("<I", SPACE_ID) + entry_id + struct.pack("<H", SPACE_KEY) + data


# Generic def-driven base-prop serializer: read a def XML, emit its BASE_AND_CLIENT properties (in file
# order) with default values. NOTE: this reads ONLY the named def file's own <Properties>; it does NOT
# resolve <Implements> interfaces (their hashes are NeoX-custom and unresolved), so for an interface-heavy
# entity (Avatar) the stream is INCOMPLETE -- used only to OBSERVE the client's deserialize error and
# iterate. Account is handled by the verified account_base_stream() above instead.
import re as _re
AVATAR_DEF = os.environ.get("ROS_AVATAR_DEF")


def own_client_base_props(def_path):
    """Return [(name,type,flags)] for the def's own <Properties> whose Flags include CLIENT visibility AND
    are base-resident (BASE_AND_CLIENT). createBasePlayer streams the base-resident client props only."""
    try:
        t = open(def_path, "r", encoding="utf-8", errors="replace").read()
    except Exception:
        return []
    t = _re.sub(r"<!--.*?-->", "", t, flags=_re.S)
    m = _re.search(r"<Properties>(.*?)</Properties>", t, _re.S)
    if not m:
        return []
    out = []
    for pm in _re.finditer(r"<(\w+)>(.*?)</\1>", m.group(1), _re.S):
        nm, inner = pm.group(1), pm.group(2)
        ty = _re.search(r"<Type>\s*([\w]+)", inner)
        fl = _re.search(r"<Flags>\s*([\w]+)", inner)
        if ty and fl and fl.group(1) == "BASE_AND_CLIENT":
            out.append((nm, ty.group(1), fl.group(1)))
    return out


def own_cell_client_props(def_path):
    """Return only the def's direct OWN_CLIENT/ALL_CLIENTS properties.

    This intentionally does not represent the native owner-cell stream: it
    omits flattened interfaces and CELL_PUBLIC_AND_OWN. It remains for rejected
    baseline diagnostics only; see avatar_cell_stream().
    """
    try:
        t = open(def_path, "r", encoding="utf-8", errors="replace").read()
    except Exception:
        return []
    t = _re.sub(r"<!--.*?-->", "", t, flags=_re.S)
    m = _re.search(r"<Properties>(.*?)</Properties>", t, _re.S)
    if not m:
        return []
    out = []
    for pm in _re.finditer(r"<(\w+)>(.*?)</\1>", m.group(1), _re.S):
        nm, inner = pm.group(1), pm.group(2)
        ty = _re.search(r"<Type>\s*([\w]+)", inner)
        fl = _re.search(r"<Flags>\s*([\w]+)", inner)
        if ty and fl and fl.group(1) in ("OWN_CLIENT", "ALL_CLIENTS"):
            out.append((nm, ty.group(1), fl.group(1)))
    return out


def avatar_base_stream():
    # Explicit override remains diagnostic-only. Normal production builds the
    # stream from the captured OLD runtime schema and server-owned values.
    ov = os.environ.get("ROS_AVATAR_STREAM_HEX")
    if ov is not None:
        return bytes.fromhex(ov)
    return build_avatar_base_stream()


def push_createbaseplayer(s, addr, eid, etype, stream, label):
    payload = cbp_payload(eid, etype, stream)
    s.sendto(channel_msg(CBP_MSGID, payload, width=PUSH_WIDTH), addr)
    return payload


def push_downstream(s, addr):
    """Drive the server->client entity-creation chain ON the channel, one stage at a time. Stage advances
    every STAGE_REPEAT pushes (the client emits a channel keepalive ~1/s, so each push ~= 1s apart, giving
    the client time to process). Capped at ROS_STAGE so we can observe each step:
       1 createBasePlayer(LoginProxy)   2 createBasePlayer(Account)
       3 Account + Account.onLogin      4 createBasePlayer(Avatar)+createCellPlayer+spaceData
       5 Avatar.loadMap(HALL_MAP_ID)
    """
    n = _push_count.get(addr, 0)
    _push_count[addr] = n + 1
    stage = min(STAGE, 1 + n // STAGE_REPEAT)
    # CRITICAL: once we've sent the final stage STAGE_REPEAT times, STOP. Re-creating the player entity on
    # every channel packet rebuilds its GameObjects mid-load -> the client's load coroutine dies with
    # "RuntimeError: dictionary changed size during iteration" (PreloadLevel/_purgeAudio FindAll). The built
    # entity persists client-side, so no re-push is needed; going quiet lets the hall finish loading.
    if n >= STAGE * STAGE_REPEAT:
        if n == STAGE * STAGE_REPEAT:
            log("           -> [stage%d] entity chain delivered; HOLDING (no more createBasePlayer re-push)" % STAGE)
        return

    if PREP and stage == 1 and n == 0:
        s.sendto(channel_msg(2, struct.pack("<I", UPDATE_HZ), fixed=True), addr)   # updateFrequencyNotification
        s.sendto(channel_msg(3, struct.pack("<I", GAME_TIME), fixed=True), addr)    # setGameTime

    if stage == 1:
        p = push_createbaseplayer(s, addr, BASE_ENTITY_ID, LOGINPROXY_TYPE, loginproxy_base_stream(), "LoginProxy")
        if n % STAGE_REPEAT == 0:
            log("           -> [stage1] createBasePlayer(LoginProxy 0x%02x) eid=0x%08x payload=%s"
                % (LOGINPROXY_TYPE, BASE_ENTITY_ID, p.hex()))
        if SWEEP:
            for idx in range(SWEEP_LO, SWEEP_HI):
                args = bytes([idx & 0xff]) + bw_python(None)
                s.sendto(entity_method(BASE_ENTITY_ID, idx, args), addr)
    elif stage == 2:
        p = push_createbaseplayer(s, addr, ACCOUNT_EID, ACCOUNT_TYPE, account_base_stream(), "Account")
        if n % STAGE_REPEAT == 0:
            log("           -> [stage2] createBasePlayer(Account 0x%02x) eid=0x%08x payload=%s"
                % (ACCOUNT_TYPE, ACCOUNT_EID, p.hex()))
    elif stage == 3:
        # Account was already created in stage 2 (it persists client-side) -- do NOT re-push createBasePlayer
        # here (re-creating the player entity mid-load rebuilds its GameObjects -> the client load coroutine
        # dies). Push only the genuine LOGIN-COMPLETION signal so the client leaves UILoginLoop and the
        # baseApp-login resend ceiling never trips (the churn fix):
        #   Account.onChannelLogin(OK, sauth)  ->  channel_login.onLoginByServerSauth -> game_login_success
        #   Account.onLogin(OK, "")            ->  uiMgr.leave_ui('UILoginLoop')  (dismiss the login loader)
        # With NO Avatar/role delivered + MAP_ID == -1, the post-login logic then routes to Create-Character.
        if SEND_ROLELIST or ONLOGIN_IDX >= 0 or ONCHANNELLOGIN_IDX >= 0 or ONLOGIN_SWEEP:
            if n % STAGE_REPEAT == 0:
                log("           -> [stage3] login-completion: onChannelLogin(idx=%d)+onLogin(idx=%d) on Account 0x%08x"
                    % (ONCHANNELLOGIN_IDX, ONLOGIN_IDX, ACCOUNT_EID))
            push_rolelist(s, addr)
        elif n % STAGE_REPEAT == 0:
            log("           -> [stage3] no login-completion index configured; nothing pushed")
        # giveClientTo(Athlete): re-point player() to the genuine lobby Athlete so it persists (setInHall).
        # Pushed ONCE (first time we reach stage3) in the SAME trigger as onLogin so it lands inside the
        # login-completion window. eid distinct from LoginProxy(0x01000001)/Account(0x01000002).
        if PUSH_ATHLETE and addr not in _athlete_pushed:
            _athlete_pushed.add(addr)
            p = push_createbaseplayer(s, addr, ATHLETE_EID, ATHLETE_TYPE, athlete_base_stream(), "Athlete")
            log("           -> [stage3] giveClientTo: createBasePlayer(Athlete 0x%02x) eid=0x%08x payload=%s"
                % (ATHLETE_TYPE, ATHLETE_EID, p.hex()))
    elif stage == 4:
        # OLD runtime type 0x15 consumes exactly 94 B&C descriptors. The normal
        # path derives their order/types from the captured native schema.
        av_stream = avatar_base_stream()
        p = push_createbaseplayer(s, addr, AVATAR_EID, AVATAR_TYPE, av_stream, "Avatar")
        # createCellPlayer (msgid 6) + spaceData (msgid 7) -- stubbed minimal; iterate from the game's errors.
        if n % STAGE_REPEAT == 0:
            log("           -> [stage4] createBasePlayer(Avatar 0x%02x) eid=0x%08x streamLen=%d payload=%s"
                % (AVATAR_TYPE, AVATAR_EID, len(av_stream), p.hex()[:64]))
    elif stage == 5:
        # THE SPACE: place the (already-built) Avatar in a real space so enterWorld->enterSpace fires
        # naturally (loads map geometry + camera) instead of us driving the load-state flags by hand.
        # OLD native order: createCellPlayer creates SVID 0 + the space record,
        # consumes the owner stream, and drives enterWorld. spaceData does not
        # enter the player; sending it first takes the missing-viewport branch.
        cp = createcellplayer_payload()
        s.sendto(channel_msg(CELL_MSGID, cp, width=PUSH_WIDTH), addr)             # createCellPlayer
        if SEND_SPACEDATA:
            sd = spacedata_payload()
            s.sendto(channel_msg(SPACE_MSGID, sd, width=PUSH_WIDTH), addr)        # spaceData for existing SVID 0
        if LOADMAP_IDX >= 0:
            s.sendto(entity_method(AVATAR_EID, LOADMAP_IDX, b""), addr)           # Avatar.loadMap() (optional)
        if n % STAGE_REPEAT == 0:
            log("           -> [stage5] createCellPlayer(cell=%dB) pos=%s + spaceData(space=%d)%s"
                % (len(cp), CELL_POS, SPACE_ID,
                   "" if SEND_SPACEDATA else "(skipped)"))


def parse_request(d):
    """Parse a Mercury request packet (same layout as the loginapp request)."""
    if len(d) < 11:
        return None
    flags = struct.unpack_from("<H", d, 0)[0]
    msgid = d[2]
    length = struct.unpack_from("<H", d, 3)[0]
    replyID = struct.unpack_from("<I", d, 5)[0]
    nro = struct.unpack_from("<H", d, 9)[0]
    payload = d[11:11 + length]
    footer = struct.unpack_from("<H", d, len(d) - 2)[0] if len(d) >= 2 else None
    return dict(flags=flags, msgid=msgid, length=length, replyID=replyID, nro=nro,
               payload=payload, footer=footer)


def build_reply(replyID, variant=0):
    """Build the baseApp login reply.

    The normal body is a bare u32 newSessionKey. It is wrapped as an inner Mercury reply and then
    channel-encrypted. The legacy loginApp-format body is kept behind BARE=0 for A/B tests only.
    """
    # ★ CORRECT baseApp reply (RE 2026-06-27): the baseApp login reply is read by an ON-CHANNEL handler
    # 0x1ff2d0 -> consumer 0x1fe5c0 that reads a BARE u32 newSessionKey (4 bytes) -- NOT the loginApp
    # status+Blowfish(record+magic+varstr) format that the OFF-channel reader 0x1feb40 reads. 0x1fe5c0 sets
    # SC+0x140 (winning baseApp record) + marks the record ready -> logOnComplete finalizes the login.
    if BARE:
        body = struct.pack("<I", NEW_KEY)        # the entire baseApp reply body = 4-byte new session key
    else:
        # legacy loginApp-format body (status + Blowfish(record[20]+magic+varstr)); kept for the loginApp.
        _key = struct.pack("<I", 0x12345678)
        if KEY_OFFSET == 16:
            record = socket.inet_aton(PUBLIC_HOST) + struct.pack(">H", PORT) + b"\x00" * 2 + b"\x00" * 8 + _key
        else:
            record = socket.inet_aton(PUBLIC_HOST) + struct.pack(">H", PORT) + b"\x00" * 2 + _key + b"\x00" * 8
        plain = record + struct.pack("<I", 0x32ef9816) + b"\x00"
        plain += b"\x00" * ((8 - len(plain) % 8) % 8)
        body = b"\x01" + (_bfctx.encrypt_cbc_iv0(plain) if _bfctx else plain)
    # Mercury REPLY message: [0xff][len][u32 replyID][body].
    # 32-BIT BUILD FIX (2026-07-02): this build uses a u16 length (same as the loginApp reply fix). Default u16.
    if os.environ.get("ROS_BASEAPP_LEN", "16") == "16":
        msg = b"\xff" + struct.pack("<H", 4 + len(body)) + struct.pack("<I", replyID) + body
    else:
        msg = b"\xff" + struct.pack("<I", 4 + len(body)) + struct.pack("<I", replyID) + body
    if variant == 0:
        # CHANNEL-ENCRYPTED reply: the :20015 channel decrypts packets before handleMessage, so wrap the
        # inner Mercury reply in the same plain EncryptionFilter framing used by ACKs and pushes by default.
        # Set ROS_BASEAPP_REPLY_PLAIN=0 only to retry the legacy 0x4e compression-marker wrapper.
        inner = struct.pack("<H", INNER_FLAGS) + msg
        if INNER_FLAGS & 0x40:                      # HAS_SEQUENCE_NUMBER -> append u32 seq footer (tail)
            inner = inner + struct.pack("<I", INNER_SEQ)
        if not ENC:
            return inner
        if BASEAPP_KEY_MODE != "sess":
            cipher = _cipher_for_mode(BASEAPP_KEY_MODE)
            return (_encrypt_plain_with(cipher, inner)
                    if BASEAPP_REPLY_PLAIN else _encrypt_legacy_with(cipher, inner))
        return channel_encrypt_plain(inner) if BASEAPP_REPLY_PLAIN else channel_encrypt(inner)
    elif variant == 1:
        # (WRONG -- kept for reference) the old ON-CHANNEL attempt: flags 0x0058 + channel-version + sequence
        ver = 1; seq = 0
        return (struct.pack("<H", 0x0058) + msg
                + struct.pack("<I", ver) + struct.pack("<I", seq))
    else:
        return struct.pack("<H", 0x0000) + msg


def _baseapp_body_for_sweep():
    if BARE:
        return struct.pack("<I", NEW_KEY), "bare-u32"
    _key = struct.pack("<I", 0x12345678)
    if KEY_OFFSET == 16:
        record = socket.inet_aton(PUBLIC_HOST) + struct.pack(">H", PORT) + b"\x00" * 2 + b"\x00" * 8 + _key
    else:
        record = socket.inet_aton(PUBLIC_HOST) + struct.pack(">H", PORT) + b"\x00" * 2 + _key + b"\x00" * 8
    plain = record + struct.pack("<I", 0x32ef9816) + b"\x00"
    plain += b"\x00" * ((8 - len(plain) % 8) % 8)
    body = b"\x01" + (_bfctx.encrypt_cbc_iv0(plain) if _bfctx else plain)
    return body, "legacy-login-record"


def _cipher_for_mode(key_mode):
    if key_mode == "new_le":
        return SessionCipher(struct.pack("<I", NEW_KEY))
    if key_mode == "new_be":
        return SessionCipher(struct.pack(">I", NEW_KEY))
    if key_mode == "bfctx":
        return _bfctx
    return sess_cipher()


def _encrypt_plain_with(cipher, inner):
    if cipher is None:
        return inner
    L = len(inner)
    cl = (-L) % 8 or 8
    return cipher.encrypt_cbc_iv0(inner + b"\x00" * (cl - 1) + bytes([cl]))


def _encrypt_legacy_with(cipher, inner):
    if cipher is None:
        return inner
    P = inner + b"\x4e"
    L = len(P)
    cl = ((-(L + 1)) & 7) + 1
    return cipher.encrypt_cbc_iv0(P + b"\x00" * (cl - 1) + bytes([cl]))


def _wrap_baseapp_for_sweep(replyID, body, inner_flags, len_width, len_basis, enc_mode, seq=0, key_mode="sess"):
    lenval = 4 + len(body) if len_basis == "msgbody" else len(body)
    if len_width == 16:
        msg = b"\xff" + struct.pack("<H", lenval) + struct.pack("<I", replyID) + body
    else:
        msg = b"\xff" + struct.pack("<I", lenval) + struct.pack("<I", replyID) + body
    inner = struct.pack("<H", inner_flags) + msg
    if inner_flags & 0x40:
        inner += struct.pack("<I", seq)
    if enc_mode == "none":
        return inner
    cipher = _cipher_for_mode(key_mode)
    if enc_mode == "plain":
        return _encrypt_plain_with(cipher, inner)
    return _encrypt_legacy_with(cipher, inner)


def build_reply_candidate(replyID, variant=0, attempt=0):
    """Return (packet, description). Use ROS_BASEAPP_SWEEP=1 to A/B likely channel envelopes."""
    if not BASEAPP_SWEEP:
        return build_reply(replyID, variant), "default inner=0x%04x enc=%s key=%s" % (
            INNER_FLAGS, "plain" if BASEAPP_REPLY_PLAIN else "legacy-0x4e", BASEAPP_KEY_MODE)
    body, body_desc = _baseapp_body_for_sweep()
    modes = [
        ("plain canonical key=new_le", 0x0008, 32, "msgbody", "plain", "new_le"),
        ("legacy canonical key=new_le", 0x0008, 32, "msgbody", "legacy", "new_le"),
        ("plain canonical key=new_be", 0x0008, 32, "msgbody", "plain", "new_be"),
        ("legacy canonical key=new_be", 0x0008, 32, "msgbody", "legacy", "new_be"),
        ("plain canonical key=login_bf", 0x0008, 32, "msgbody", "plain", "sess"),
        ("legacy canonical key=login_bf", 0x0008, 32, "msgbody", "legacy", "sess"),
        ("plain canonical key=bfctx", 0x0008, 32, "msgbody", "plain", "bfctx"),
        ("legacy canonical key=bfctx", 0x0008, 32, "msgbody", "legacy", "bfctx"),
        ("off-channel u32/msgbody", 0x0000, 32, "msgbody", "none", "sess"),
        ("plain inner=0x0048 u32/msgbody+seq key=new_le", 0x0048, 32, "msgbody", "plain", "new_le"),
    ]
    desc, flags, width, basis, enc, key_mode = modes[attempt % len(modes)]
    return (_wrap_baseapp_for_sweep(replyID, body, flags, width, basis, enc, INNER_SEQ, key_mode),
            "%s body=%s" % (desc, body_desc))


def kill_stale_on_port(port):
    import subprocess
    me = os.getpid()
    try:
        out = subprocess.run(["netstat", "-ano"], capture_output=True, text=True).stdout
    except Exception:
        return
    for ln in out.splitlines():
        p = ln.split()
        if len(p) >= 4 and p[0].upper() in ("TCP", "UDP") and p[1].endswith(":%d" % port):
            pid = p[-1]
            if pid.isdigit() and int(pid) != me:
                try:
                    subprocess.run(["taskkill", "/f", "/pid", pid], capture_output=True)
                    log("[*] killed stale %s holding :%d" % (pid, port))
                except Exception:
                    pass
    time.sleep(0.5)


def main():
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    open(LOG, "w").close()
    try:
        open(UPLOG, "w").close()
    except Exception:
        pass
    log("=" * 70)
    try:
        socket.inet_aton(PUBLIC_HOST)
    except Exception:
        raise SystemExit("ROS_PUBLIC_HOST must be an IPv4 address, got %r" % PUBLIC_HOST)
    log("RoS/NeoX BASEAPP server -- UDP bind %s:%d advertise=%s:%d  (reply variant %d, bfctx=%s)"
        % (BIND_HOST, PORT, PUBLIC_HOST, PORT, VARIANT, "loaded" if _bfctx else "MISSING"))
    log("[BASEAPP] RUN-MARKER %s" % os.environ.get("ROS_BASEAPP_RUN", "UNMARKED"))
    log("[BASEAPP] config: key_mode=%s len=%s push=%d stage=%d repeat=%d on_reliable=%d width=%d athlete=%d keepalive=%.1f"
        % (BASEAPP_KEY_MODE, os.environ.get("ROS_BASEAPP_LEN", "16"), PUSH, STAGE, STAGE_REPEAT,
           PUSH_ON_RELIABLE, PUSH_WIDTH, PUSH_ATHLETE, KEEPALIVE))
    log("=" * 70)
    kill_stale_on_port(PORT)

    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((BIND_HOST, PORT))
    log("[BASEAPP] listening UDP %s:%d advertise=%s:%d" % (BIND_HOST, PORT, PUBLIC_HOST, PORT))
    if KEEPALIVE > 0:
        threading.Thread(target=keepalive_loop, args=(s,), daemon=True).start()
        log("[BASEAPP] keepalive ack every %.1fs to the active connection" % KEEPALIVE)

    # REPLY-ID LIVENESS (proven by disasm of Mercury::Nub::handleMessage @ +0x1d11a0):
    #   - The "couldn't find handler for reply id" drop is a PURE hash-map miss: handleMessage
    #     reads replyID (esi) from the reply body, FNV-1a hashes it, and looks it up in the
    #     per-Nub replyHandlers_ map. The decision is cmp esi,[rbx+0x10] @+0x1d12ad / je 0x1d1438,
    #     and the empty/end-of-chain misses @+0x1d12a4 & +0x1d12b5 -> not-found path +0x1d1438 ->
    #     string 0x1bf0770 @+0x1d1443. There is NO timeout/erase BEFORE the lookup.
    #   - The handler is ONE-SHOT: on a successful match it is UNLINKED from the map @+0x1d1372..
    #     +0x1d1404 and finalized @+0x1d142e. => echoing a replyID a SECOND time always misses.
    #   - A separate client timer purges handlers for stale requests, so the client keeps only the
    #     NEWEST replyID(s) live. Replying to an old/backlogged replyID lands on a removed handler.
    # FIX: (1) NEVER re-send a replyID (one-shot). (2) On a burst, drain the socket and answer ONLY
    #      the NEWEST datagram per addr, so our reply hits a still-live handler.
    # A GENUINE baseApp-login request is plaintext: flags=0x0001(HAS_REQUESTS), msgid=0x00, len=0x0b(11).
    # The client ALSO streams encrypted channel keepalives/acks (high-entropy: random flags, absurd len) --
    # replying to THOSE produces junk replies that hit handleMessage's gate-A as garbage replyIDs (the noise).
    # So answer ONLY real login requests; ignore the channel chatter (its ack handling is a later build step).
    def is_login_req(r):
        return r is not None and r["flags"] == 0x0001 and r["msgid"] == 0x00 and r["length"] == 11
    ignored = 0
    login_replied = set()   # addrs we've sent a login reply to (login completes shortly after)
    pushed_addrs = set()    # addrs we've pushed the downstream burst to (once each)
    reliable_seen = set()   # addrs from which we've seen a RELIABLE pkt (authenticate) -> safe to start the burst
    baseapp_attempts = {}
    while True:
        try:
            d, addr = s.recvfrom(65535)
        except Exception as e:
            log("[BASEAPP] recv err: %s" % e); time.sleep(0.2); continue
        # drain the wakeup batch
        batch = [(addr, d)]
        s.setblocking(False)
        try:
            while True:
                d2, a2 = s.recvfrom(65535); batch.append((a2, d2))
        except (BlockingIOError, OSError):
            pass
        finally:
            s.setblocking(True)
        # keep only the NEWEST genuine login request per addr; count+skip the rest (keepalives/acks)
        login_latest = {}
        skipped = 0
        for a, dd in batch:
            r = parse_request(dd)
            if is_login_req(r):
                login_latest[a] = (dd, r)
            else:
                skipped += 1
                _last_addr[0] = a   # track the active connection so the keepalive thread knows where to send
                # decrypt + log the client's channel packets to learn their exact footer format (seq/acks)
                merc = channel_rx(dd)
                is_reliable = False
                if merc and len(merc) >= 6:
                    fl = struct.unpack_from("<H", merc, 0)[0]
                    seq = None
                    if fl & 0x40:   # HAS_SEQUENCE -> reliable; ACK it (clears resend window + keeps channel alive)
                        is_reliable = True
                        reliable_seen.add(a)
                        seq = struct.unpack_from("<I", merc, len(merc) - 4)[0]
                        s.sendto(build_ack(seq), a)
                        if _chan_logged[0] < 24:
                            _chan_logged[0] += 1
                            log("[ACK->] %s seq=%d (client flags=0x%04x merc=%dB): %s"
                                % (a, seq, fl, len(merc), merc.hex(" ")))
                    # OBSERVE every upstream packet (which RPC the client (re)sends after the entity exists)
                    decode_upstream(merc, a, is_reliable, seq)
                # the client's first post-login (non-login) packet = the authenticate it sends after
                # logOnComplete -> it's logged on + ready for the downstream entity-creation burst.
                # PUSH_ANY: the game may already be logged on from a prior boot (persistence patch) so we
                # never see a fresh login request -> treat any active channel addr as logged-on and push.
                # PUSH_ON_RELIABLE: only advance the burst on a RELIABLE client packet (its authenticate /
                # upstream handshakes), so stage1 lands post-logOnComplete and each createBasePlayer fires once.
                logged_on = (a in login_replied or PUSH_ANY)
                gate_ok = is_reliable if PUSH_ON_RELIABLE else True
                if PUSH and logged_on and gate_ok:
                    if a not in pushed_addrs:
                        pushed_addrs.add(a)
                        log("[BASEAPP] %s active channel -> PUSHING entity chain (STAGE=%d, push_any=%d, on_reliable=%d)"
                            % (a, STAGE, PUSH_ANY, PUSH_ON_RELIABLE))
                    push_downstream(s, a)   # advance one stage per client reliable response (createBasePlayer gates on SC+0x140)
        if skipped:
            ignored += skipped
            if ignored in (1, 100, 500) or ignored % 1000 == 0:
                log("[BASEAPP] (ignored %d channel keepalive/ack packets -- not login requests)" % ignored)
        for a, (dd, r) in login_latest.items():
            rid = r["replyID"]
            log("\n[BASEAPP] LOGIN REQUEST from %s: flags=0x%04x msgid=0x%02x len=%d replyID=%d nro=%d footer=%s"
                % (a, r["flags"], r["msgid"], r["length"], rid, r["nro"], r["footer"]))
            log("           payload: %s" % r["payload"].hex(" "))
            attempt = baseapp_attempts.get(a, 0)
            baseapp_attempts[a] = attempt + 1
            rep, rep_desc = build_reply_candidate(rid, VARIANT, attempt)
            s.sendto(rep, a)      # answer the newest live login replyID
            log("           -> SENT reply (%d bytes, attempt %d, %s): %s"
                % (len(rep), attempt + 1, rep_desc, rep.hex()))
            log("           (watch: client STOPS retrying replyID=%d => MATCHED; keeps retrying => rejected)" % rid)
            login_replied.add(a)  # logged-on-pending; push the burst when it sends post-login channel traffic


if __name__ == "__main__":
    main()
