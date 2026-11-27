import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CLIENT_TOOLS = ROOT.parent / "RosOfflineReborn" / "tools"
sys.path.insert(0, str(CLIENT_TOOLS))

from login_bridge import connect_local_server, is_server_player


class PlayerAccount:
    pass


class PlayerAvatar:
    pass


class StubPlayer:
    _cc_stub = True


class LoginBridgeTests(unittest.TestCase):
    def test_server_player_gate_accepts_avatar_not_account_or_stub(self):
        self.assertTrue(is_server_player(PlayerAvatar()))
        self.assertFalse(is_server_player(PlayerAccount()))
        self.assertFalse(is_server_player(StubPlayer()))
        self.assertFalse(is_server_player(None))

    def test_server_player_gate_accepts_player_athlete_subclasses(self):
        class PlayerAthlete:
            pass

        class CustomAvatar(PlayerAthlete):
            pass

        self.assertTrue(is_server_player(CustomAvatar(), PlayerAthlete))

    def test_configures_local_endpoint_before_connecting(self):
        calls = []

        class FakeConnectMonitor:
            def setLoginHostInfo(self, *args):
                calls.append(("set", args))

            def connectLoginHost(self):
                calls.append(("connect",))
                return "started"

        result = connect_local_server(
            FakeConnectMonitor(),
            "embege",
            host="127.0.0.1",
            port="20013",
            server_name="local",
            group_id="10001",
        )

        self.assertEqual(result, (True, "started"))
        self.assertEqual(calls, [
            ("set", ("embege", "local", "127.0.0.1", 20013, "10001")),
            ("connect",),
        ])

    def test_suppresses_duplicate_dial_until_guard_is_cleared(self):
        calls = []

        class FakeConnectMonitor:
            def setLoginHostInfo(self, *args):
                calls.append(("set", args))

            def connectLoginHost(self):
                calls.append(("connect",))
                return "started"

        monitor = FakeConnectMonitor()
        self.assertEqual(connect_local_server(monitor, "embege"), (True, "started"))
        self.assertEqual(connect_local_server(monitor, "embege"), (False, None))
        self.assertEqual(len(calls), 2)

        from login_bridge import clear_local_connect
        clear_local_connect(monitor)
        self.assertEqual(connect_local_server(monitor, "embege"), (True, "started"))
        self.assertEqual(len(calls), 4)

    def test_rejects_missing_username_or_monitor(self):
        with self.assertRaises(ValueError):
            connect_local_server(object(), "")
        with self.assertRaises(RuntimeError):
            connect_local_server(None, "embege")

    def test_propagates_connect_monitor_errors(self):
        class BrokenConnectMonitor:
            def setLoginHostInfo(self, *args):
                raise RuntimeError("configuration failed")

            def connectLoginHost(self):
                raise AssertionError("must not connect after setup failure")

        with self.assertRaisesRegex(RuntimeError, "configuration failed"):
            connect_local_server(BrokenConnectMonitor(), "embege")

    def test_failed_connect_releases_pending_guard(self):
        class BrokenConnectMonitor:
            def __init__(self):
                self.connect_calls = 0

            def setLoginHostInfo(self, *args):
                pass

            def connectLoginHost(self):
                self.connect_calls += 1
                if self.connect_calls == 1:
                    raise RuntimeError("connect failed")
                return "started"

        monitor = BrokenConnectMonitor()
        with self.assertRaisesRegex(RuntimeError, "connect failed"):
            connect_local_server(monitor, "embege")
        self.assertEqual(connect_local_server(monitor, "embege"), (True, "started"))


if __name__ == "__main__":
    unittest.main()
