import os
import json
import time
from pathlib import Path

from config.settings import CLIENT_DIR, BASE_DIR

DATA_DIR = BASE_DIR / "data"
ACCOUNTS_FILE = DATA_DIR / "accounts.json"
SESSION_FILE = DATA_DIR / "current_session.json"

GAME_DOC_PATHS = [
    CLIENT_DIR / "Documents" / "user_info.txt",
    CLIENT_DIR / "ros" / "Documents" / "user_info.txt",
]

def ensure_data_dir():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

def load_accounts_data():
    ensure_data_dir()
    if not ACCOUNTS_FILE.exists():
        # Initialize with migration from existing user_info.txt if available
        data = {
            "accounts": {},
            "last_logged_in": "embege"
        }
        
        # Check current user_info.txt to migrate existing Embege character
        existing_info = None
        for p in GAME_DOC_PATHS:
            if p.exists():
                try:
                    with open(p, "r", encoding="utf-8") as f:
                        existing_info = json.loads(f.read().strip())
                        break
                except Exception:
                    pass
        
        if existing_info and existing_info.get("playerNickname"):
            nick = existing_info.get("playerNickname", "Embege")
            role_id = existing_info.get("roleID", 10001)
            data["accounts"]["embege"] = {
                "username": "embege",
                "password": "123",
                "role_id": role_id,
                "nickname": nick,
                "created": True,
                "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "last_login": time.strftime("%Y-%m-%d %H:%M:%S"),
                "user_info": existing_info
            }
            data["last_logged_in"] = "embege"
        else:
            # Default starter account
            data["accounts"]["user1"] = {
                "username": "user1",
                "password": "123",
                "role_id": 10001,
                "nickname": "",
                "created": False,
                "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "last_login": "",
                "user_info": {}
            }
            data["last_logged_in"] = "user1"
            
        save_accounts_data(data)
        return data
        
    try:
        with open(ACCOUNTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"accounts": {}, "last_logged_in": ""}

def save_accounts_data(data):
    ensure_data_dir()
    with open(ACCOUNTS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def get_account(username):
    data = load_accounts_data()
    return data.get("accounts", {}).get(username.strip().lower())

def authenticate(username, password):
    u = username.strip().lower()
    data = load_accounts_data()
    acc = data.get("accounts", {}).get(u)
    if not acc:
        return None, "Account not found!"
    if acc.get("password") != password:
        return None, "Incorrect password!"
    
    acc["last_login"] = time.strftime("%Y-%m-%d %H:%M:%S")
    data["last_logged_in"] = u
    save_accounts_data(data)
    return acc, "OK"

def register(username, password, nickname=""):
    u = username.strip().lower()
    if not u or len(u) < 3:
        return None, "Username must be at least 3 characters!"
    if not password or len(password) < 3:
        return None, "Password must be at least 3 characters!"
        
    data = load_accounts_data()
    accounts = data.setdefault("accounts", {})
    if u in accounts:
        return None, f"Username '{u}' is already registered!"
        
    # Generate next role_id
    max_role = 10000
    for a in accounts.values():
        rid = a.get("role_id", 10000)
        if isinstance(rid, int) and rid > max_role:
            max_role = rid
    new_role_id = max_role + 1
    
    clean_nick = nickname.strip()
    is_created = bool(clean_nick)
    
    default_user_info = {
        "playerAccount": u,
        "roleID": new_role_id,
        "playerNickname": clean_nick,
        "defaultServerName": "local",
        "defaultZoneName": "local",
        "defaultGroupId": "10001",
        "isLogin": True,
        "announcement": "d41d8cd98f00b204e9800998ecf8427e",
        "showNumOfA": 2,
        "playerUID": None,
        "remindGuestBindTimestamp": 0,
        "serverRoleInfo": {
            "10001": {
                "groupId": "10001",
                "roleID": new_role_id,
                "playerUID": None
            }
        }
    }
    
    acc = {
        "username": u,
        "password": password,
        "role_id": new_role_id,
        "nickname": clean_nick,
        "created": is_created,
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "last_login": time.strftime("%Y-%m-%d %H:%M:%S"),
        "user_info": default_user_info
    }
    accounts[u] = acc
    data["last_logged_in"] = u
    save_accounts_data(data)
    return acc, "OK"

def delete_account(username):
    u = username.strip().lower()
    data = load_accounts_data()
    accounts = data.get("accounts", {})
    if u in accounts:
        del accounts[u]
        if data.get("last_logged_in") == u:
            data["last_logged_in"] = next(iter(accounts.keys())) if accounts else ""
        save_accounts_data(data)
        return True
    return False

def get_last_account():
    data = load_accounts_data()
    last = data.get("last_logged_in", "")
    if last and last in data.get("accounts", {}):
        return data["accounts"][last]
    accounts = data.get("accounts", {})
    if accounts:
        return next(iter(accounts.values()))
    return None

def sync_to_game(account):
    """Write account information into game's user_info.txt files."""
    user_info = account.get("user_info", {})
    if not user_info:
        user_info = {
            "playerAccount": account["username"],
            "roleID": account["role_id"],
            "playerNickname": account.get("nickname", ""),
            "defaultServerName": "local",
            "defaultZoneName": "local",
            "defaultGroupId": "10001",
            "isLogin": True,
            "announcement": "d41d8cd98f00b204e9800998ecf8427e",
            "showNumOfA": 2,
            "playerUID": None,
            "remindGuestBindTimestamp": 0,
            "serverRoleInfo": {
                "10001": {
                    "groupId": "10001",
                    "roleID": account["role_id"],
                    "playerUID": None
                }
            }
        }
    else:
        # Guarantee local server and active account id
        user_info["playerAccount"] = account["username"]
        user_info["roleID"] = account["role_id"]
        user_info["defaultServerName"] = "local"
        user_info["defaultZoneName"] = "local"
        user_info["defaultGroupId"] = "10001"
        user_info["playerNickname"] = account.get("nickname", "")
        user_info["isLogin"] = True

    txt = json.dumps(user_info, ensure_ascii=False)
    for p in GAME_DOC_PATHS:
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(txt)
        except Exception as e:
            print(f"[!] Warning writing {p}: {e}")

    # Also save current session for offline tools
    try:
        ensure_data_dir()
        session_info = {
            "username": account["username"],
            "role_id": account["role_id"],
            "nickname": account.get("nickname", ""),
            "created": account.get("created", False),
            "fallback_mode": "uimain" if account.get("created") and account.get("nickname") else "select"
        }
        with open(SESSION_FILE, "w", encoding="utf-8") as f:
            json.dump(session_info, f, indent=2)
    except Exception:
        pass

def sync_from_game(username):
    """Read game's user_info.txt and update account in accounts.json."""
    u = username.strip().lower()
    data = load_accounts_data()
    acc = data.get("accounts", {}).get(u)
    if not acc:
        return
        
    game_info = None
    for p in GAME_DOC_PATHS:
        if p.exists():
            try:
                with open(p, "r", encoding="utf-8") as f:
                    game_info = json.loads(f.read().strip())
                    if game_info and game_info.get("playerNickname"):
                        break
            except Exception:
                pass
                
    if not game_info:
        return
        
    nick = game_info.get("playerNickname", "").strip()
    role_id = game_info.get("roleID", acc.get("role_id", 10001))
    
    changed = False
    if nick and nick != acc.get("nickname"):
        acc["nickname"] = nick
        acc["created"] = True
        changed = True
    if role_id and role_id != acc.get("role_id"):
        acc["role_id"] = role_id
        changed = True
        
    # Update saved user_info
    acc["user_info"] = game_info
    changed = True
    
    if changed:
        save_accounts_data(data)
        # Update session file too
        try:
            session_info = {
                "username": acc["username"],
                "role_id": acc["role_id"],
                "nickname": acc.get("nickname", ""),
                "created": acc.get("created", False),
                "fallback_mode": "uimain" if acc.get("created") and acc.get("nickname") else "select"
            }
            with open(SESSION_FILE, "w", encoding="utf-8") as f:
                json.dump(session_info, f, indent=2)
        except Exception:
            pass
