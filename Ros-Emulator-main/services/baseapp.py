import os
import socket
import struct
import threading
import time
from pathlib import Path
from Crypto.Cipher import Blowfish

from config.settings import (
    BIND_HOST, PUBLIC_HOST, BASEAPP_PORT,
    BFCTX_PATH, SESSION_BFKEY_PATH
)
from common.logger import ServerLogger
from common.blowfish import BlowfishCtx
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
        self.keepalive_thread = None

        self.bfctx = BlowfishCtx.from_file(BFCTX_PATH) if BFCTX_PATH.exists() else None
        self.session_cipher = None
        self._sess_mtime = None

        self.active_client = None
        self.chan_seq = 0
        self.client_stages = {}

        # Entity IDs
        self.BASE_EID = 0x01000001
        self.ACCOUNT_EID = 0x01000002
        self.AVATAR_EID = 0x01000003

        # Entity Types
        self.TYPE_LOGINPROXY = 0x13
        self.TYPE_ACCOUNT = 0x14
        self.TYPE_AVATAR = 0x15

    def _get_channel_cipher(self):
        """Load session key from file if updated, otherwise fallback to bfctx."""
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

        return self.session_cipher or self.bfctx

    def channel_encrypt_plain(self, inner: bytes) -> bytes:
        """BigWorld plaintext-chaining Blowfish CBC (IV=0) with wastage padding."""
        cipher = self._get_channel_cipher()
        if not cipher:
            return inner

        L = len(inner)
        cl = (-L) % 8 or 8  # wastage count 1..8
        plain = inner + (b"\x00" * (cl - 1)) + bytes([cl])
        return cipher.encrypt_cbc_iv0(plain)

    def channel_decrypt_plain(self, blob: bytes) -> bytes | None:
        """Decrypt incoming client channel packet and strip wastage padding."""
        cipher = self._get_channel_cipher()
        if not cipher or len(blob) % 8 != 0:
            return None

        try:
            plain = cipher.decrypt_cbc_iv0(blob)
        except Exception:
            return None

        cl = plain[-1]
        if not (1 <= cl <= 8) or cl >= len(plain):
            return None
        return plain[:-cl]

    def build_ack(self, seq: int) -> bytes:
        """Minimal Mercury ACK: flags=0x000C, footer=[seq u32][ackCount=1]."""
        footer = struct.pack("<I", seq & 0xFFFFFFFF) + bytes([1])
        inner = struct.pack("<H", 0x000C) + footer
        return self.channel_encrypt_plain(inner)

    def channel_msg(self, msgid: int, payload: bytes = b"", width: int = 2) -> bytes:
        """Construct on-channel downstream message."""
        flags = 0x08  # ON_CHANNEL
        lenfield = struct.pack("<I", len(payload))[:width]
        inner = struct.pack("<H", flags) + bytes([msgid & 0xFF]) + lenfield + payload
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

        # Check if it's the raw unencrypted baseapp-login request (24B)
        # 01 00 | 00 | 0b 00 | <replyID u32@5> | ...
        if len(data) >= 9 and data[0:2] == b"\x01\x00" and data[2] == 0x00:
            reply_id = struct.unpack_from("<I", data, 5)[0]
            logger.info(f"Received BaseApp initial login request from {addr}, replyID={reply_id}")

            # 32-bit BaseApp login reply candidate:
            # Mercury REPLY message: [0xff][u16 len=8][u32 replyID][u32 newSessionKey]
            # inner Mercury packet: [u16 flags 0x0008] + msg
            body = struct.pack("<I", 0x12345678)
            msg = b"\xff" + struct.pack("<H", 4 + len(body)) + struct.pack("<I", reply_id) + body
            inner = struct.pack("<H", 0x0008) + msg

            enc_reply = self.channel_encrypt_plain(inner)
            self.sock.sendto(enc_reply, addr)
            logger.info(f"Sent BaseApp login reply ({len(enc_reply)}B, replyID={reply_id}) to {addr}")
            return

        # Attempt channel decryption
        merc = self.channel_decrypt_plain(data)
        if not merc or len(merc) < 2:
            return

        flags = struct.unpack_from("<H", merc, 0)[0]
        is_reliable = bool(flags & 0x0008)
        has_seq = bool(flags & 0x0040)

        seq = None
        if has_seq and len(merc) >= 6:
            seq = struct.unpack_from("<I", merc, 2)[0]

        logger.debug(f"RX Channel packet from {addr}: len={len(merc)}, flags=0x{flags:04X}, seq={seq}, reliable={is_reliable}")

        # If client sent reliable packet, ACK it immediately
        if is_reliable and seq is not None:
            ack_pkt = self.build_ack(seq)
            self.sock.sendto(ack_pkt, addr)
            logger.debug(f"ACKed client reliable packet seq={seq} -> {addr}")

            # Progress entity creation burst on reliable receipts
            self.push_login_progression(addr)

    def _keepalive_loop(self):
        while self.running:
            time.sleep(2.0)
            if self.active_client and self.sock:
                try:
                    ack = self.build_ack(0)
                    self.sock.sendto(ack, self.active_client)
                except Exception:
                    pass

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

        self.keepalive_thread = threading.Thread(target=self._keepalive_loop, daemon=True)
        self.keepalive_thread.start()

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
