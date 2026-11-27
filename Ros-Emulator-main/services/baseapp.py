import os
import socket
import struct
import threading
import time
from pathlib import Path
from Crypto.Cipher import Blowfish

from config.settings import (
    BIND_HOST, PUBLIC_HOST, BASEAPP_PORT,
    BFCTX_PATH, SESSION_BFKEY_PATH, BASEAPP_KEY_MODE, BASEAPP_SESSION_KEY
)
from common.logger import ServerLogger
from common.blowfish import BlowfishCtx
from common.mercury import (
    FLAG_HAS_ACKS,
    FLAG_HAS_SEQUENCE_NUMBER,
    FLAG_IS_RELIABLE,
    FLAG_ON_CHANNEL,
    KNOWN_FLAGS,
    pack_mercury_reply,
    parse_mercury_packet,
)
from services.avatar_stream import build_avatar_base_stream

logger = ServerLogger("BASEAPP")

class SessionCipher:
    def __init__(self, key: bytes):
        self.ecb = Blowfish.new(key, Blowfish.MODE_ECB)

    def encrypt_cbc_iv0(self, data: bytes) -> bytes:
        out = bytearray()
        prev = b"\x00" * 8
        for i in range(0, len(data), 8):
            blk = data[i:i + 8]
            out += self.ecb.encrypt(bytes(a ^ b for a, b in zip(blk, prev)))
            prev = blk
        return bytes(out)

    def decrypt_cbc_iv0(self, data: bytes) -> bytes:
        out = bytearray()
        prev = b"\x00" * 8
        for i in range(0, len(data), 8):
            blk = data[i:i + 8]
            p = bytes(a ^ b for a, b in zip(self.ecb.decrypt(blk), prev))
            out += p
            prev = p
        return bytes(out)

class BaseAppServer:
    def __init__(self, host: str = BIND_HOST, port: int = BASEAPP_PORT):
        self.host = host
        self.port = port
        self.running = False
        self.sock = None
        self.thread = None

        self.bfctx = BlowfishCtx.from_file(BFCTX_PATH) if BFCTX_PATH.exists() else None
        self.session_cipher = None
        self.baseapp_session_cipher = SessionCipher(
            struct.pack("<I", BASEAPP_SESSION_KEY)
        )
        self._sess_mtime = None
        self._last_inbound_cipher_name = None
        self.baseapp_key_mode = os.environ.get(
            "ROS_BASEAPP_KEY_MODE", BASEAPP_KEY_MODE
        ).strip().lower() or "bfctx"
        if self.baseapp_key_mode not in ("bfctx", "session"):
            raise ValueError(
                "ROS_BASEAPP_KEY_MODE must be 'bfctx' or 'session'"
            )
        if self.baseapp_key_mode == "bfctx" and self.bfctx is None:
            raise RuntimeError(
                f"BaseApp cipher mode 'bfctx' requires {BFCTX_PATH}"
            )
        logger.info(
            f"BaseApp cipher mode: outbound={self.baseapp_key_mode}, "
            "inbound=session/baseapp-session/bfctx fallback"
        )

        self.active_client = None
        self.chan_seq = 0
        self.client_stages = {}
        self.client_last_seq = {}

        # Entity IDs
        self.BASE_EID = 0x01000001
        self.ACCOUNT_EID = 0x01000002
        self.AVATAR_EID = 0x01000003

        # Entity Types
        self.TYPE_LOGINPROXY = 0x13
        self.TYPE_ACCOUNT = 0x14
        self.TYPE_AVATAR = 0x15

    def _refresh_session_cipher(self):
        try:
            if SESSION_BFKEY_PATH.exists():
                mtime = os.path.getmtime(SESSION_BFKEY_PATH)
                if mtime != self._sess_mtime:
                    self._sess_mtime = mtime
                    with open(SESSION_BFKEY_PATH, "rb") as f:
                        key = f.read()
                    if key and 4 <= len(key) <= 56:
                        self.session_cipher = SessionCipher(key)
                        logger.info(f"Loaded active session cipher with key {key.hex()}")
        except Exception as e:
            logger.warn(f"Error checking session key: {e}")

    def _get_outbound_cipher(self):
        self._refresh_session_cipher()
        if self.baseapp_key_mode == "bfctx":
            return self.bfctx
        return self.session_cipher or self.bfctx

    def _get_inbound_ciphers(self):
        self._refresh_session_cipher()
        ciphers = []
        if self.session_cipher is not None:
            ciphers.append(("session", self.session_cipher))
        ciphers.append(("baseapp-session", self.baseapp_session_cipher))
        if self.bfctx is not None:
            ciphers.append(("bfctx", self.bfctx))
        return ciphers

    def channel_encrypt_plain(self, inner: bytes) -> bytes:
        """BigWorld plaintext-chaining Blowfish CBC (IV=0) with wastage padding."""
        cipher = self._get_outbound_cipher()
        if not cipher:
            return inner

        L = len(inner)
        cl = (-L) % 8 or 8  # wastage count 1..8
        plain = inner + (b"\x00" * (cl - 1)) + bytes([cl])
        return cipher.encrypt_cbc_iv0(plain)

    def channel_decrypt_plain(self, blob: bytes) -> bytes | None:
        """Decrypt incoming client channel packet and strip wastage padding."""
        if len(blob) % 8 != 0:
            return None

        candidates = []
        plausible_candidates = []
        for cipher_name, cipher in self._get_inbound_ciphers():
            try:
                plain = cipher.decrypt_cbc_iv0(blob)
            except Exception:
                continue

            if not plain:
                continue
            cl = plain[-1]
            if not (1 <= cl <= 8) or cl >= len(plain):
                continue

            inner = plain[:-cl]
            candidates.append((cipher_name, inner))
            if len(inner) < 2:
                continue

            parsed = parse_mercury_packet(inner)
            if "error" in parsed or parsed["flags"] & ~KNOWN_FLAGS:
                continue

            plausible_candidates.append((cipher_name, inner))
            if parsed["is_reliable"] and parsed["has_seq"] and "seq" in parsed:
                self._report_inbound_cipher(cipher_name)
                return inner

        if plausible_candidates:
            cipher_name, inner = plausible_candidates[0]
            self._report_inbound_cipher(cipher_name)
            return inner
        if candidates:
            cipher_name, inner = candidates[0]
            self._report_inbound_cipher(cipher_name)
            return inner
        return None

    def _report_inbound_cipher(self, cipher_name: str):
        if cipher_name != self._last_inbound_cipher_name:
            self._last_inbound_cipher_name = cipher_name
            logger.info(f"Decoded BaseApp channel datagrams with {cipher_name} cipher")

    def build_ack(self, seq: int) -> bytes:
        """Build an on-channel ACK with one sequence in the Mercury footer."""
        footer = struct.pack("<I", seq & 0xFFFFFFFF) + bytes([1])
        flags = FLAG_HAS_ACKS | FLAG_ON_CHANNEL
        inner = struct.pack("<H", flags) + footer
        logger.debug(f"TX Mercury ACK seq={seq & 0xFFFFFFFF}, flags=0x{flags:04X}")
        return self.channel_encrypt_plain(inner)

    def channel_msg(self, msgid: int, payload: bytes = b"", width: int = 2) -> bytes:
        """Construct a reliable channel message with its sequence footer."""
        flags = FLAG_ON_CHANNEL | FLAG_IS_RELIABLE | FLAG_HAS_SEQUENCE_NUMBER
        lenfield = struct.pack("<I", len(payload))[:width]
        inner = (
            struct.pack("<H", flags)
            + bytes([msgid & 0xFF])
            + lenfield
            + payload
            + struct.pack("<I", self.chan_seq)
        )
        seq = self.chan_seq
        self.chan_seq = (self.chan_seq + 1) & 0xFFFFFFFF
        logger.debug(
            f"TX channel msgid={msgid & 0xFF}, seq={seq}, "
            f"flags=0x{flags:04X}, payload_len={len(payload)}"
        )
        return self.channel_encrypt_plain(inner)

    def entity_method(self, entity_id: int, method_index: int, args: bytes = b"") -> bytes:
        """Invoke an entity exposed client method: msgid = 128 + method_index."""
        msgid = 128 + method_index
        width = 2 if msgid <= 190 else 1
        payload = struct.pack("<I", entity_id) + args
        return self.channel_msg(msgid, payload, width)

    def push_create_base_player(self, addr: tuple[str, int], entity_id: int, entity_type: int, stream: bytes = b""):
        """Deliver createBasePlayer (channel msgid 5)."""
        payload = struct.pack("<IH", entity_id, entity_type) + stream
        pkt = self.channel_msg(5, payload, width=2)
        self.sock.sendto(pkt, addr)
        logger.info(f"Pushed createBasePlayer: EID=0x{entity_id:08X}, Type=0x{entity_type:02X}, stream_len={len(stream)}B -> {addr}")

    def push_login_progression(self, addr: tuple[str, int]):
        """Advance client through login entity lifecycle."""
        stage = self.client_stages.get(addr, 0)

        if stage == 0:
            # Stage 1: Create LoginProxy entity
            self.push_create_base_player(addr, self.BASE_EID, self.TYPE_LOGINPROXY, b"")
            self.client_stages[addr] = 1

        elif stage == 1:
            # Stage 2: Create Account entity
            self.push_create_base_player(addr, self.ACCOUNT_EID, self.TYPE_ACCOUNT, b"")
            self.client_stages[addr] = 2

        elif stage == 2:
            # Stage 3: Call Account.onLogin (method index 11) -> dismisses UILoginLoop
            errcode = struct.pack("<i", 0)  # 0 = SUCCESS
            msg_str = b""
            packed_msg = struct.pack("<B", len(msg_str)) + msg_str
            pkt = self.entity_method(self.ACCOUNT_EID, 11, errcode + packed_msg)
            self.sock.sendto(pkt, addr)
            logger.info(f"Pushed Account.onLogin(0, '') -> {addr}")
            self.client_stages[addr] = 3

        elif stage == 3:
            # Stage 4: Create Avatar entity with full schema properties
            avatar_stream = build_avatar_base_stream()
            self.push_create_base_player(addr, self.AVATAR_EID, self.TYPE_AVATAR, avatar_stream)
            logger.info(f"Pushed Avatar entity into active world -> {addr}")
            self.client_stages[addr] = 4

    def handle_packet(self, data: bytes, addr: tuple[str, int]):
        self.active_client = addr
        logger.debug(
            f"RX BaseApp UDP datagram from {addr}: len={len(data)}, "
            f"prefix={data[:8].hex()}"
        )

        # Check if it's the raw unencrypted baseapp-login request (24B)
        # 01 00 | 00 | 0b 00 | <replyID u32@5> | ...
        if len(data) >= 9 and data[0:2] == b"\x01\x00" and data[2] == 0x00:
            reply_id = struct.unpack_from("<I", data, 5)[0]
            logger.info(f"Received BaseApp initial login request from {addr}, replyID={reply_id}")
            self.client_stages.pop(addr, None)
            self.client_last_seq.pop(addr, None)
            self.chan_seq = 0

            # Initial login is an off-channel Mercury reply, not a reliable
            # channel packet. Its replyID follows the 32-bit length field.
            inner = pack_mercury_reply(
                reply_id, struct.pack("<I", BASEAPP_SESSION_KEY)
            )
            enc_reply = self.channel_encrypt_plain(inner)
            self.sock.sendto(enc_reply, addr)
            logger.info(f"Sent BaseApp login reply ({len(enc_reply)}B, replyID={reply_id}) to {addr}")
            return

        # Attempt channel decryption
        merc = self.channel_decrypt_plain(data)
        if merc is None or len(merc) < 2:
            logger.warn(
                f"Could not decrypt BaseApp channel datagram from {addr} "
                f"({len(data)}B) with session or bfctx cipher"
            )
            return

        parsed = parse_mercury_packet(merc)
        if "error" in parsed:
            logger.warn(f"Malformed BaseApp Mercury packet from {addr}: {parsed['error']}")
            return
        flags = parsed["flags"]
        is_reliable = parsed["is_reliable"]
        seq = parsed.get("seq")

        logger.debug(f"RX Channel packet from {addr}: len={len(merc)}, flags=0x{flags:04X}, seq={seq}, reliable={is_reliable}")
        if parsed.get("acks"):
            logger.debug(f"RX Mercury ACKs from {addr}: {parsed['acks']}")

        # If client sent reliable packet, ACK it immediately
        if is_reliable and seq is not None:
            ack_pkt = self.build_ack(seq)
            self.sock.sendto(ack_pkt, addr)
            logger.debug(f"ACKed client reliable packet seq={seq} -> {addr}")

            last_seq = self.client_last_seq.get(addr)
            if last_seq == seq:
                logger.debug(f"Ignoring retransmitted client sequence {seq} from {addr}")
                return
            if last_seq is not None and seq != ((last_seq + 1) & 0xFFFFFFFF):
                logger.warn(
                    f"Out-of-order client sequence from {addr}: "
                    f"expected={(last_seq + 1) & 0xFFFFFFFF}, got={seq}"
                )
                return

            self.client_last_seq[addr] = seq
            self.push_login_progression(addr)

    def run(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        # Fix Windows UDP WSAECONNRESET bug
        try:
            # SIO_UDP_CONNRESET = 0x9800000C
            self.sock.ioctl(0x9800000C, struct.pack("I", 0))
        except Exception:
            pass

        self.sock.bind((self.host, self.port))
        self.running = True
        logger.info(f"Listening on UDP {self.host}:{self.port} (BigWorld BaseApp Channel)")

        while self.running:
            try:
                data, addr = self.sock.recvfrom(65535)
                if not data:
                    continue
                self.handle_packet(data, addr)
            except socket.timeout:
                continue
            except OSError as e:
                # Handle connection reset gracefully on Windows
                if getattr(e, "winerror", None) == 10054:
                    continue
                if self.running:
                    logger.error(f"BaseApp receive error: {e}")
                    time.sleep(0.1)
            except Exception as e:
                if self.running:
                    logger.error(f"BaseApp receive error: {e}")
                    time.sleep(0.1)

    def start(self):
        if self.running:
            return
        self.thread = threading.Thread(target=self.run, name="BaseApp-Worker", daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.sock:
            try:
                self.sock.close()
            except Exception:
                pass
        logger.info("BaseApp stopped.")
