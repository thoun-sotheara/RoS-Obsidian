import os
import sys
import struct
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from services import baseapp
from common.mercury import (
    FLAG_HAS_ACKS,
    FLAG_HAS_SEQUENCE_NUMBER,
    FLAG_IS_RELIABLE,
    FLAG_ON_CHANNEL,
    parse_mercury_packet,
)
from config.settings import BASEAPP_SESSION_KEY


SESSION_KEY = bytes.fromhex("311bd10b")


def _pad(inner):
    count = (-len(inner)) % 8 or 8
    return inner + (b"\x00" * (count - 1)) + bytes([count])


def _unpad(plain):
    return plain[:-plain[-1]]


class BaseAppCipherModeTests(unittest.TestCase):
    def _with_server(self, mode, check):
        with tempfile.TemporaryDirectory() as temp_dir:
            key_path = Path(temp_dir) / "session_bfkey.bin"
            key_path.write_bytes(SESSION_KEY)
            with mock.patch.object(baseapp, "SESSION_BFKEY_PATH", key_path), \
                    mock.patch.object(baseapp, "BASEAPP_KEY_MODE", mode), \
                    mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop("ROS_BASEAPP_KEY_MODE", None)
                check(baseapp.BaseAppServer())

    def test_bfctx_mode_encrypts_forced_client_context_and_decrypts_session_packets(self):
        inner = b"\x08\xff\x04\x00"

        def check(server):
            class FakeSocket:
                def __init__(self):
                    self.sent = []

                def sendto(self, packet, address):
                    self.sent.append((packet, address))

            fake_socket = FakeSocket()
            server.sock = fake_socket
            reply_id = 88648
            request = bytearray(9)
            request[:3] = b"\x01\x00\x00"
            struct.pack_into("<I", request, 5, reply_id)
            address = ("127.0.0.1", 50000)
            server.handle_packet(bytes(request), address)

            self.assertEqual(len(fake_socket.sent), 1)
            encrypted_reply, sent_address = fake_socket.sent[0]
            self.assertEqual(sent_address, address)
            self.assertEqual(len(encrypted_reply), 16)
            forced_context_plain = _unpad(
                server.bfctx.decrypt_cbc_iv0(encrypted_reply)
            )
            expected_reply = (
                b"\x00\x00\xff"
                + struct.pack("<I", 8)
                + struct.pack("<I", reply_id)
                + struct.pack("<I", BASEAPP_SESSION_KEY)
            )
            self.assertEqual(forced_context_plain, expected_reply)

            client_packet = baseapp.SessionCipher(SESSION_KEY).encrypt_cbc_iv0(
                _pad(inner)
            )
            self.assertEqual(server.channel_decrypt_plain(client_packet), inner)

        self._with_server("bfctx", check)

    def test_session_mode_keeps_symmetric_session_cipher(self):
        inner = b"\x08\xff\x04\x00"

        def check(server):
            encrypted_reply = server.channel_encrypt_plain(inner)
            session_plain = baseapp.SessionCipher(SESSION_KEY).decrypt_cbc_iv0(
                encrypted_reply
            )
            self.assertEqual(_unpad(session_plain), inner)

            client_packet = baseapp.SessionCipher(SESSION_KEY).encrypt_cbc_iv0(
                _pad(inner)
            )
            self.assertEqual(server.channel_decrypt_plain(client_packet), inner)

        self._with_server("session", check)

    def test_reliable_sequence_zero_advances_login_progression(self):
        def check(server):
            class FakeSocket:
                def __init__(self):
                    self.sent = []

                def sendto(self, packet, address):
                    self.sent.append((packet, address))

            fake_socket = FakeSocket()
            server.sock = fake_socket
            address = ("127.0.0.1", 50000)
            body = bytes.fromhex("01785634") + bytes(17)
            inner = (
                struct.pack(
                    "<H",
                    FLAG_IS_RELIABLE | FLAG_ON_CHANNEL | FLAG_HAS_SEQUENCE_NUMBER,
                )
                + body
                + struct.pack("<I", 0)
            )
            parsed = parse_mercury_packet(inner)
            self.assertEqual(len(inner), 27)
            self.assertEqual(parsed["flags"], 0x0058)
            self.assertEqual(parsed["seq"], 0)
            self.assertTrue(parsed["is_reliable"])
            self.assertTrue(parsed["on_channel"])
            self.assertEqual(parsed["body"], body)
            client_packet = baseapp.SessionCipher(SESSION_KEY).encrypt_cbc_iv0(
                _pad(inner)
            )

            server.handle_packet(client_packet, address)

            self.assertEqual(server.client_stages[address], 1)
            self.assertEqual(len(fake_socket.sent), 2)
            self.assertTrue(all(sent_address == address
                                for _, sent_address in fake_socket.sent))
            ack = _unpad(server.bfctx.decrypt_cbc_iv0(fake_socket.sent[0][0]))
            parsed_ack = parse_mercury_packet(ack)
            self.assertEqual(parsed_ack["flags"], 0x000C)
            self.assertEqual(parsed_ack["acks"], [0])
            self.assertEqual(parsed_ack["body"], b"")

        self._with_server("bfctx", check)

    def test_unsequenced_on_channel_packet_layout_has_no_sequence_number(self):
        def check(server):
            inner = struct.pack("<H", FLAG_ON_CHANNEL) + bytes(21)
            parsed = parse_mercury_packet(inner)

            self.assertEqual(len(inner), 23)
            self.assertEqual(parsed["flags"], 0x0008)
            self.assertFalse(parsed["is_reliable"])
            self.assertTrue(parsed["on_channel"])
            self.assertFalse(parsed["has_seq"])
            self.assertNotIn("seq", parsed)

            class FakeSocket:
                def __init__(self):
                    self.sent = []

                def sendto(self, packet, address):
                    self.sent.append((packet, address))

            fake_socket = FakeSocket()
            server.sock = fake_socket
            address = ("127.0.0.1", 50000)
            client_packet = server.bfctx.encrypt_cbc_iv0(_pad(inner))
            server.handle_packet(client_packet, address)
            self.assertNotIn(address, server.client_stages)
            self.assertEqual(fake_socket.sent, [])

        self._with_server("bfctx", check)

    def test_duplicate_reliable_sequence_is_acked_but_does_not_repeat_progression(self):
        def check(server):
            class FakeSocket:
                def __init__(self):
                    self.sent = []

                def sendto(self, packet, address):
                    self.sent.append((packet, address))

            fake_socket = FakeSocket()
            server.sock = fake_socket
            address = ("127.0.0.1", 50000)
            inner = (
                struct.pack(
                    "<H",
                    FLAG_IS_RELIABLE | FLAG_ON_CHANNEL | FLAG_HAS_SEQUENCE_NUMBER,
                )
                + bytes(21)
                + struct.pack("<I", 0)
            )
            client_packet = server.bfctx.encrypt_cbc_iv0(_pad(inner))

            server.handle_packet(client_packet, address)
            server.handle_packet(client_packet, address)

            self.assertEqual(server.client_stages[address], 1)
            self.assertEqual(len(fake_socket.sent), 3)
            repeated_ack = _unpad(server.bfctx.decrypt_cbc_iv0(fake_socket.sent[2][0]))
            self.assertEqual(parse_mercury_packet(repeated_ack)["acks"], [0])

        self._with_server("bfctx", check)

    def test_client_ack_footer_layouts_are_parsed_without_advancing_login(self):
        def check(server):
            class FakeSocket:
                def __init__(self):
                    self.sent = []

                def sendto(self, packet, address):
                    self.sent.append((packet, address))

            fake_socket = FakeSocket()
            server.sock = fake_socket
            address = ("127.0.0.1", 50000)

            for body_len in (21, 25):
                inner = (
                    struct.pack("<H", FLAG_HAS_ACKS | FLAG_ON_CHANNEL)
                    + bytes(body_len)
                    + struct.pack("<I", 0)
                    + b"\x01"
                )
                parsed = parse_mercury_packet(inner)
                self.assertEqual(len(inner), body_len + 7)
                self.assertEqual(parsed["flags"], 0x000C)
                self.assertEqual(parsed["acks"], [0])
                self.assertEqual(parsed["body"], bytes(body_len))

                client_packet = server.bfctx.encrypt_cbc_iv0(_pad(inner))
                server.handle_packet(client_packet, address)

            self.assertNotIn(address, server.client_stages)
            self.assertEqual(fake_socket.sent, [])

        self._with_server("bfctx", check)

    def test_bfctx_encrypted_reliable_sequence_zero_uses_inbound_fallback(self):
        def check(server):
            class FakeSocket:
                def __init__(self):
                    self.sent = []

                def sendto(self, packet, address):
                    self.sent.append((packet, address))

            fake_socket = FakeSocket()
            server.sock = fake_socket
            address = ("127.0.0.1", 50000)
            inner = (
                struct.pack(
                    "<H",
                    FLAG_IS_RELIABLE | FLAG_ON_CHANNEL | FLAG_HAS_SEQUENCE_NUMBER,
                )
                + bytes(21)
                + struct.pack("<I", 0)
            )
            client_packet = server.bfctx.encrypt_cbc_iv0(_pad(inner))

            server.handle_packet(client_packet, address)

            self.assertEqual(server.client_stages[address], 1)
            self.assertEqual(len(fake_socket.sent), 2)

        self._with_server("bfctx", check)

    def test_baseapp_session_key_encrypted_sequence_zero_uses_inbound_fallback(self):
        def check(server):
            class FakeSocket:
                def __init__(self):
                    self.sent = []

                def sendto(self, packet, address):
                    self.sent.append((packet, address))

            fake_socket = FakeSocket()
            server.sock = fake_socket
            address = ("127.0.0.1", 50000)
            inner = (
                struct.pack(
                    "<H",
                    FLAG_IS_RELIABLE | FLAG_ON_CHANNEL | FLAG_HAS_SEQUENCE_NUMBER,
                )
                + bytes(21)
                + struct.pack("<I", 0)
            )
            reply_key = struct.pack("<I", BASEAPP_SESSION_KEY)
            client_packet = baseapp.SessionCipher(reply_key).encrypt_cbc_iv0(
                _pad(inner)
            )

            server.handle_packet(client_packet, address)

            self.assertEqual(server.client_stages[address], 1)
            self.assertEqual(len(fake_socket.sent), 2)

        self._with_server("bfctx", check)

    def test_baseapp_session_key_advances_through_account_and_avatar_creation(self):
        def check(server):
            class FakeSocket:
                def __init__(self):
                    self.sent = []

                def sendto(self, packet, address):
                    self.sent.append((packet, address))

            fake_socket = FakeSocket()
            server.sock = fake_socket
            address = ("127.0.0.1", 50000)
            reply_key = struct.pack("<I", BASEAPP_SESSION_KEY)
            client_cipher = baseapp.SessionCipher(reply_key)

            for seq in range(4):
                inner = (
                    struct.pack(
                        "<H",
                        FLAG_IS_RELIABLE | FLAG_ON_CHANNEL | FLAG_HAS_SEQUENCE_NUMBER,
                    )
                    + bytes(21)
                    + struct.pack("<I", seq)
                )
                client_packet = client_cipher.encrypt_cbc_iv0(_pad(inner))
                server.handle_packet(client_packet, address)

            self.assertEqual(server.client_stages[address], 4)
            self.assertEqual(len(fake_socket.sent), 8)

            created_entities = []
            downstream_seqs = []
            downstream_flags = []
            for packet, _ in fake_socket.sent:
                inner = _unpad(server.bfctx.decrypt_cbc_iv0(packet))
                parsed = parse_mercury_packet(inner)
                if parsed["has_seq"]:
                    downstream_seqs.append(parsed["seq"])
                    downstream_flags.append(parsed["flags"])
                body = parsed["body"]
                if len(body) >= 9 and body[0] == 5:
                    created_entities.append(struct.unpack_from("<IH", body, 3))

            self.assertEqual(created_entities, [
                (server.BASE_EID, server.TYPE_LOGINPROXY),
                (server.ACCOUNT_EID, server.TYPE_ACCOUNT),
                (server.AVATAR_EID, server.TYPE_AVATAR),
            ])
            self.assertEqual(downstream_seqs, [0, 1, 2, 3])
            self.assertEqual(downstream_flags, [0x0058] * 4)

        self._with_server("bfctx", check)


if __name__ == "__main__":
    unittest.main()
