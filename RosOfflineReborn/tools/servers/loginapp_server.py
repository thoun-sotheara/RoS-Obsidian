#!/usr/bin/env python3
"""
loginapp_server.py -- the RoS/NeoX BigWorld loginapp (Phase 2: decrypt + REPLY).

Flow now:
  1. receive the client's UDP login (RSA-OAEP, our injected pubkey) -> decrypt with our privkey.
  2. parse the LogOnParams (username, token, blowfish session key).
  3. send a BigWorld login REPLY candidate: status LOGGED_ON + LoginReplyRecord{baseAppAddr, sessionKey},
     Blowfish-encrypted with the client's session key, echoing the request's reply-id.
  4. optionally sweep reply-envelope variants across retries. If the client dials the baseapp port
     (20015), that envelope was accepted.

The 32-bit client accepts the u32/msgbody reply envelope (`00 00 ff <u32 len=37> <replyID>
<status+enc>`). ROS_REPLY_SWEEP=1 remains available to cycle other envelope shapes for A/B tests.

Usage:  python loginapp_server.py [login_port=20013] [baseapp_port=20015]
Logs -> tools/servers/logs/LOGINAPP.txt unless ROS_LOGINAPP_LOG is set.
"""
import sys, os, socket, struct, threading, time, binascii

LOGIN_PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 20013
BASEAPP_PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 20015
BIND_HOST = os.environ.get("ROS_BIND_HOST", "127.0.0.1")
PUBLIC_HOST = os.environ.get("ROS_PUBLIC_HOST", BIND_HOST)
HERE = os.path.dirname(os.path.abspath(__file__))
PRIV = os.path.join(HERE, "our_loginapp.priv.pem")
LOG = os.environ.get("ROS_LOGINAPP_LOG", os.path.join(HERE, "logs", "LOGINAPP.txt"))
VARIANT = int(os.environ.get("ROS_REPLY", "0"))
REPLY_SWEEP = int(os.environ.get("ROS_REPLY_SWEEP", "0"))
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


from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP, Blowfish
_priv = RSA.import_key(open(PRIV).read())

# --- pure-Python Blowfish using a PRE-COMPUTED schedule (the client's per-session context, captured by
# Frida and forced back onto the client at decrypt time, so both sides share this fixed context). The
# client's cipher is Blowfish, big-endian blocks, CBC with IV=0 (RE'd from 0x1501080 / 0x14b50b0 /0x242d6a).
_BFCTX = os.path.join(HERE, "bfctx.bin")
_M = 0xffffffff


class BlowfishCtx:
    def __init__(self, ctx_bytes):
        self.P = list(struct.unpack_from("<18I", ctx_bytes, 0))
        self.S = list(struct.unpack_from("<1024I", ctx_bytes, 0x48))

    def _f(self, x):
        S = self.S
        a = (x >> 24) & 0xff; b = (x >> 16) & 0xff; c = (x >> 8) & 0xff; d = x & 0xff
        return ((((S[a] + S[0x100 + b]) & _M) ^ S[0x200 + c]) + S[0x300 + d]) & _M

    def enc_block(self, L, R):
        P = self.P
        for i in range(16):
            L ^= P[i]; R ^= self._f(L); L, R = R, L
        L, R = R, L
        R ^= P[16]; L ^= P[17]
        return L & _M, R & _M

    def encrypt_cbc_iv0(self, data):
        # The client chains with the previous PLAINTEXT block (RE'd: block i decrypts to D(C[i]) XOR P[i-1],
        # IV=0). So to make the client recover P[i], encrypt C[i] = E(P[i] XOR P[i-1]).
        assert len(data) % 8 == 0
        out = bytearray(); prevL = prevR = 0
        for i in range(0, len(data), 8):
            L, R = struct.unpack_from(">II", data, i)
            pL, pR = L, R                               # remember this plaintext block for the next chaining
            L ^= prevL; R ^= prevR                      # XOR with previous PLAINTEXT (IV=0 for block 0)
            cL, cR = self.enc_block(L, R)
            out += struct.pack(">II", cL, cR)
            prevL, prevR = pL, pR
        return bytes(out)


_bfctx = BlowfishCtx(open(_BFCTX, "rb").read()) if os.path.exists(_BFCTX) else None


def decrypt_login(data):
    """Return the decrypted LogOnParams blob (RSA-OAEP @ offset 15) or None."""
    for off in (15, 16, 14, 13, 17):
        if off + 128 > len(data):
            continue
        try:
            pt = PKCS1_OAEP.new(_priv).decrypt(data[off:off+128])
            if pt:
                return pt, off
        except Exception:
            continue
    return None, None


def _rd_packed(b, i):
    """BigWorld packed-length string: 1-byte length (or 0xff + 3-byte LE), then that many bytes."""
    n = b[i]; i += 1
    if n == 0xff:
        n = int.from_bytes(b[i:i+3], "little"); i += 3
    return b[i:i+n], i + n


def parse_params(pt):
    """Decode the RSA-OAEP LogOnParams blob and return the per-session Blowfish ENCRYPTION KEY.

    LIVE-VERIFIED LAYOUT (2026-06-30, G-A resolved + confirmed across two boots):
        flags(u8) | username(packed-str) | password(packed-str) | encryptionKey(packed-str)
                  | digest(16 = entityDefsMD5 EB029A35..FC58) | tail(u32)
    The encryptionKey is the **3rd packed string** -- it is the per-session Blowfish session key that the
    client uses to initialise its Mercury::EncryptionFilter (EncryptionFilter::initKey). PROVEN it is the
    session key (not the digest) because across two fresh boots only this field changed
    (`0391deeb` -> `dfc59eb9`) while username/password/digest stayed constant; the whole blob parses to
    EXACTLY 52 bytes with no leftover. The OLD `rstrip(\x00)[-16:]` heuristic returned the *digest tail*
    (`9a35..a63f`), i.e. garbage -- which only "worked" because Frida force-keys the client filter to the
    captured bfctx.bin instead. Returning the real key here is the foundation for SELF-KEYING
    (BlowfishCtx.from_key(session_key) for the loginApp reply AND the baseApp channel -> deletes forcectx +
    the 0x242df0 validity-force + the disconnect-NOP). NOTE: the active variant-0 reply still encrypts with
    _bfctx (force) until self-keying is verified on a clean boot; this function now reports the correct key.
    """
    i = 0
    flags = pt[i]; i += 1
    user,  i = _rd_packed(pt, i)
    token, i = _rd_packed(pt, i)
    bf_key, i = _rd_packed(pt, i)        # 3rd packed string = the per-session Blowfish session key
    rest = pt[i:]                        # digest(16) + tail(u32)
    return flags, user, token, rest, bf_key


def _bf_cbc_iv0_encrypt(key, data):
    """Blowfish CBC-IV0 with previous-PLAINTEXT chaining (the NeoX EncryptionFilter scheme, big-endian word
    XOR == byte XOR for standard Blowfish), keyed by the client's per-session `key`. This is the cipher the
    32-bit client actually uses -- standard MODE_CBC (ciphertext-chaining) garbles block 2+ (the magic)."""
    ecb = Blowfish.new(key, Blowfish.MODE_ECB)
    out = bytearray(); prev = b"\x00" * 8
    for i in range(0, len(data), 8):
        blk = data[i:i + 8]
        out += ecb.encrypt(bytes(a ^ b for a, b in zip(blk, prev)))
        prev = blk
    return bytes(out)


def _reply_payload(bf_key):
    """Return the login reply payload after the Mercury replyID: status + encrypted record.

    The record reader is known: auth/session key at record[16:20], baseApp address in the first
    8 bytes, optional magic/varstr after the 20-byte record. The current blocker is not this
    payload; live hooks show failed attempts are dropped before the record parser fires.
    """
    status = b"\x01"  # LOGGED_ON
    record = (socket.inet_aton(PUBLIC_HOST) + struct.pack(">H", BASEAPP_PORT)
              + b"\x00" * 2
              + b"\x00" * 8
              + struct.pack("<I", 0x12345678))
    magic = struct.pack("<I", 0x32ef9816)
    varstr = b"\x00"
    plain = record + magic + varstr
    plain += b"\x00" * ((8 - len(plain) % 8) % 8)
    if os.environ.get("ROS_REPLY_BFKEY", "1") == "1":
        enc = _bf_cbc_iv0_encrypt(bf_key, plain)
    else:
        enc = _bfctx.encrypt_cbc_iv0(plain)
    return status + enc


def _frame_reply(replyID, data, flags=0x0000, len_width=16, len_basis="data", include_nro=False):
    """Build the outer Mercury reply candidate.

    len_basis:
      data    -> len(status+enc), mirroring request payload-after-replyID/NRO semantics
      msgbody -> len(replyID + optional NRO + status+enc), the older 64-bit-style framing
    """
    msgbody = struct.pack("<I", replyID)
    if include_nro:
        msgbody += b"\x00\x00"
    msgbody += data
    lenval = len(msgbody) if len_basis == "msgbody" else len(data)
    hdr = struct.pack("<H", flags) + b"\xff"
    if len_width == 16:
        hdr += struct.pack("<H", lenval)
    else:
        hdr += struct.pack("<I", lenval)
    return hdr + msgbody


def build_reply(replyID, bf_key, variant=0, attempt=0):
    """Build a login reply candidate and return (packet, description)."""
    sessionKey = 0x12345678

    if variant == 0:
        data = _reply_payload(bf_key)
        if REPLY_SWEEP:
            modes = [
                ("u16/data flags=0",       0x0000, 16, "data",    False),
                ("u16/msgbody flags=0",    0x0000, 16, "msgbody", False),
                ("u32/msgbody flags=0",    0x0000, 32, "msgbody", False),
                ("u16/data flags=1",       0x0001, 16, "data",    False),
                ("u16/data flags=1+nro",   0x0001, 16, "data",    True),
                ("u16/msgbody flags=1+nro",0x0001, 16, "msgbody", True),
            ]
            desc, flags, width, basis, nro = modes[attempt % len(modes)]
            return _frame_reply(replyID, data, flags, width, basis, nro), desc
        basis = "msgbody" if os.environ.get("ROS_REPLY_LENINC", "0") == "1" else os.environ.get("ROS_REPLY_LEN_BASIS", "msgbody")
        width = 16 if os.environ.get("ROS_REPLY_LEN", "32") == "16" else 32
        flags = int(os.environ.get("ROS_REPLY_FLAGS", "0"), 0)
        nro = os.environ.get("ROS_REPLY_NRO", "0") == "1"
        desc = "u%d/%s flags=0x%04x%s" % (width, basis, flags, "+nro" if nro else "")
        return _frame_reply(replyID, data, flags, width, basis, nro), desc

    record = socket.inet_aton(PUBLIC_HOST) + struct.pack(">H", BASEAPP_PORT) + struct.pack("<I", sessionKey)
    pad = (8 - len(record) % 8) % 8
    enc = Blowfish.new(bf_key, Blowfish.MODE_ECB).encrypt(record + b"\x00" * pad)
    status = b"\x01"  # LOGGED_ON
    body = status + enc

    if variant == 1:
        # like the request framing: flags 0x01 + replyID echoed at offset 6 + status/enc inline
        hdr = b"\x01\x00\x00" + struct.pack("B", len(body) + 2) + b"\x00\x00" + struct.pack("<H", replyID) + b"\x00\x00\x00"
        return hdr + body + b"\x02\x00", "legacy variant 1"
    if variant == 2:
        # plaintext record (no blowfish) -- in case the loginapp reply isn't encrypted
        rec = socket.inet_aton(PUBLIC_HOST) + struct.pack(">H", BASEAPP_PORT) + struct.pack("<I", sessionKey)
        return b"\x00" + b"\xff" + struct.pack("<H", replyID) + struct.pack("<i", 1 + len(rec)) + b"\x01" + rec, "legacy variant 2"
    return b"\x00" + b"\xff" + struct.pack("<H", replyID) + struct.pack("<i", len(body)) + body, "legacy fallback"


def login_server():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((BIND_HOST, LOGIN_PORT))
    log("[LOGINAPP] listening UDP %s:%d advertise=%s:%d (reply variant=%d, sweep=%d)"
        % (BIND_HOST, LOGIN_PORT, PUBLIC_HOST, BASEAPP_PORT, VARIANT, REPLY_SWEEP))
    replied = {}
    attempts_by_addr = {}
    last_bf_key = {"global": None}
    keys_by_identity = {}
    while True:
        try:
            data, addr = s.recvfrom(65535)
        except Exception as e:
            log("[LOGINAPP] recv err: %s" % e); time.sleep(0.3); continue
        if len(data) < 130:
            continue
        pt, off = decrypt_login(data)
        if pt is None:
            log("[LOGINAPP] %d bytes from %s -- could NOT decrypt (pubkey not ours?)" % (len(data), addr))
            continue
        flags, user, token, rest, bf_key = parse_params(pt)
        if not (4 <= len(bf_key) <= 56):
            replyID = struct.unpack_from("<I", data, 5)[0] if len(data) >= 9 else 0
            cached = keys_by_identity.get((user, token)) or last_bf_key["global"]
            log("\n[LOGINAPP] login from %s: user=%r token=%r replyID=%d" % (addr, user, token, replyID))
            if cached is None:
                log("           INVALID blowfish key length=%d; request skipped (server kept alive)" % len(bf_key))
                log("           full params: %s" % pt.hex(' '))
                log("           RAW REQUEST (%dB, RSA@%s): %s" % (len(data), off, data[:32].hex(' ')))
                continue
            log("           INVALID blowfish key length=%d; reusing cached key=%s for reconnect"
                % (len(bf_key), cached.hex()))
            log("           full params: %s" % pt.hex(' '))
            log("           RAW REQUEST (%dB, RSA@%s): %s" % (len(data), off, data[:32].hex(' ')))
            bf_key = cached
        else:
            last_bf_key["global"] = bf_key
            keys_by_identity[(user, token)] = bf_key
        # publish the per-session Blowfish key so the baseApp (separate process) can key the channel with it
        try:
            open(os.path.join(HERE, "session_bfkey.bin"), "wb").write(bf_key)
        except Exception:
            pass
        # RE-DERIVED request layout (Bundle::iterator::unpack 0x240a80): the request ID is a uint32 at
        # offset 5 (after flags[0:2] + msgid[2] + 2-byte length[3:5]), then uint16 NRO at [9:11].
        # We were reading uint16@6 -> wrong value -> handleMessage "Couldn't find handler for reply id".
        replyID = struct.unpack_from("<I", data, 5)[0]
        key = (addr, replyID)
        if key not in replied:
            log("\n[LOGINAPP] login from %s: user=%r token=%r replyID=%d" % (addr, user, token, replyID))
            log("           blowfish key (guess) = %s" % bf_key.hex())
            log("           full params: %s" % pt.hex(' '))
            log("           RAW REQUEST (%dB, RSA@%s): %s" % (len(data), off, data[:32].hex(' ')))
        attempt = attempts_by_addr.get(addr, 0)
        attempts_by_addr[addr] = attempt + 1
        try:
            rep, rep_desc = build_reply(replyID, bf_key, VARIANT, attempt)
        except Exception as e:
            log("           reply build failed for replyID=%d: %r (server kept alive)" % (replyID, e))
            continue
        s.sendto(rep, addr)
        if key not in replied:
            replied[key] = 1
            log("           -> SENT reply (%d bytes, variant %d, attempt %d, %s):"
                % (len(rep), VARIANT, attempt + 1, rep_desc))
            log(hexdump(rep, "           "))
            log("           (watching baseapp :%d -- a dial there = reply ACCEPTED)" % BASEAPP_PORT)


def baseapp_server():
    """If the client accepts our login reply, it will dial the baseapp. Listen TCP+UDP to detect it."""
    def udp():
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind((BIND_HOST, BASEAPP_PORT))
            while True:
                d, a = s.recvfrom(65535)
                log("\n[BASEAPP] *** UDP %d bytes from %s -- CLIENT ACCEPTED THE LOGIN REPLY! ***" % (len(d), a))
                log(hexdump(d, "           "))
        except Exception as e:
            log("[BASEAPP] udp err: %s" % e)
    def tcp():
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind((BIND_HOST, BASEAPP_PORT)); s.listen(4)
            while True:
                c, a = s.accept()
                log("\n[BASEAPP] *** TCP connection from %s -- CLIENT ACCEPTED THE LOGIN REPLY! ***" % (a,))
                try:
                    d = c.recv(65535)
                    if d: log(hexdump(d, "           "))
                except Exception: pass
                c.close()
        except Exception as e:
            log("[BASEAPP] tcp err: %s" % e)
    threading.Thread(target=udp, daemon=True).start()
    threading.Thread(target=tcp, daemon=True).start()


def kill_stale_on_ports(ports):
    """Kill any OTHER process holding our UDP/TCP ports (a stale loginapp/sniffer that would steal
    packets). Excludes our own PID. Best-effort (needs admin, which the launcher provides)."""
    import subprocess
    me = os.getpid()
    try:
        out = subprocess.run(["netstat", "-ano"], capture_output=True, text=True).stdout
    except Exception:
        return
    victims = set()
    for ln in out.splitlines():
        parts = ln.split()
        if len(parts) < 4:
            continue
        if not (parts[0].upper() in ("TCP", "UDP")):
            continue
        local = parts[1]
        if any(local.endswith(":%d" % p) for p in ports):
            pid = parts[-1]
            if pid.isdigit() and int(pid) != me:
                victims.add(pid)
    for pid in victims:
        try:
            subprocess.run(["taskkill", "/f", "/pid", pid], capture_output=True)
            log("[*] killed stale process %s holding our port" % pid)
        except Exception:
            pass
    if victims:
        time.sleep(1.0)


def main():
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    open(LOG, "w").close()
    log("=" * 70)
    try:
        socket.inet_aton(PUBLIC_HOST)
    except Exception:
        raise SystemExit("ROS_PUBLIC_HOST must be an IPv4 address, got %r" % PUBLIC_HOST)
    log("[LOGINAPP] RUN-MARKER %s" % os.environ.get("ROS_RUN_MARKER", "UNMARKED"))
    log("RoS/NeoX loginapp server -- bind %s:%d, advertise %s:%d  (reply variant %d)" %
        (BIND_HOST, LOGIN_PORT, PUBLIC_HOST, BASEAPP_PORT, VARIANT))
    log("=" * 70)
    kill_stale_on_ports([LOGIN_PORT, BASEAPP_PORT])
    if os.environ.get("ROS_NO_BASEAPP"):
        # the dedicated baseapp_server.py owns :20015 now -- don't bind it here (would split packets)
        log("[LOGINAPP] baseapp listener disabled (ROS_NO_BASEAPP) -- baseapp_server.py handles :%d" % BASEAPP_PORT)
    else:
        baseapp_server()
    login_server()


if __name__ == "__main__":
    main()
