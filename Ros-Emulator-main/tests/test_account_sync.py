import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
CLIENT_TOOLS = ROOT.parent / "RosOfflineReborn" / "tools"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(CLIENT_TOOLS))

import account_manager
import cc_stub_player


class AccountSyncTests(unittest.TestCase):
    def test_client_resolves_configured_server_account_file(self):
        with mock.patch.dict(os.environ, {"ROS_SERVER_DIR": r"D:\Game\Ros-Emulator-main"}):
            self.assertEqual(
                cc_stub_player._server_account_file(),
                os.path.join(r"D:\Game\Ros-Emulator-main", "data", "accounts.json"),
            )

        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(cc_stub_player._server_account_file())

    def test_account_manager_syncs_client_store_state_from_user_info(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            data_dir = Path(temp_dir) / "data"
            docs_dir = Path(temp_dir) / "Documents"
            data_dir.mkdir()
            docs_dir.mkdir()
            accounts_file = data_dir / "accounts.json"
            session_file = data_dir / "current_session.json"
            user_info_file = docs_dir / "user_info.txt"

            accounts_file.write_text(json.dumps({
                "accounts": {
                    "alice": {
                        "username": "alice",
                        "role_id": 10001,
                        "nickname": "Alice",
                        "user_info": {},
                    }
                },
                "last_logged_in": "alice",
            }), encoding="utf-8")
            state = {
                "playerAccount": "alice",
                "playerNickname": "Alice",
                "owned_appearances": [490067],
                "dtsShowWearableAppearanceList": [490067],
                "gp": 965,
                "yuanbao": 20,
                "payYuanbao": 5,
            }
            user_info_file.write_text(json.dumps(state), encoding="utf-8")

            with mock.patch.object(account_manager, "DATA_DIR", data_dir), \
                    mock.patch.object(account_manager, "ACCOUNTS_FILE", accounts_file), \
                    mock.patch.object(account_manager, "SESSION_FILE", session_file), \
                    mock.patch.object(account_manager, "GAME_DOC_PATHS", [user_info_file]):
                account_manager.sync_from_game("alice")

            saved = json.loads(accounts_file.read_text(encoding="utf-8"))
            self.assertEqual(saved["accounts"]["alice"]["user_info"], state)
            self.assertEqual(saved["accounts"]["alice"]["nickname"], "Alice")
            self.assertTrue(session_file.exists())


if __name__ == "__main__":
    unittest.main()
