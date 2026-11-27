# Rules of Survival (RoS) - Offline Emulator Server & Client Injector

An offline server emulator and injection framework for **Rules of Survival (PC Client)**.

---

## 🌟 Features

- **WebStub Server:** Emulates NetEase HTTP/HTTPS endpoints (`HTTP 80` & `HTTPS 443`) for version checks, patch skipping, and DNS resolution.
- **LoginApp Server:** UDP server (`Port 20013`) handling client handshake, RSA key exchange, and BaseApp redirection.
- **BaseApp Server:** UDP server (`Port 20015`) managing player entities, character data, inventory, and lobby synchronization.
- **Client Hook & Injector (Frida):** Dynamic memory hook attaching to `ros.exe` to bypass encryption filters and inject custom Python hooks (`login_fix_hall.py`).
- **Account & Character Manager:** Interactive CLI launcher supporting Quick Login, Registration, Multiple Accounts, and automated session syncing to database (`data/accounts.json`).
- **Centralized Configuration:** One-click configuration via `config.json` for paths, ports, server IPs, and host bindings.
- **NPK Studio GUI:** Built-in tool in `tools/npk_gui.py` to inspect, unpack, and view game NPK assets.

---

## 📋 Requirements & Prerequisites

1. **Operating System:** Windows 10 / 11 (64-bit)
2. **Python:** Python 3.10, 3.11, or 3.12
   - ⚠️ *Make sure to check **"Add Python to PATH"** during Python installation.*
3. **Administrator Privileges:**
   - Required to bind ports `80` & `443` (HTTP/HTTPS) and allow Frida to attach to `ros.exe`.
4. **RoS PC Game Client:**
   - Clean Rules of Survival PC client folder containing `ros.exe`.

---

## 🚀 Quick Setup & Installation

### Step 1: Clone the Repository
```bash
git clone https://github.com/aqli-project/Ros-Emulator.git
cd Ros-Emulator
```

### Step 2: Install Python Dependencies
Open PowerShell or Command Prompt as **Administrator** and run:
```bash
pip install -r requirements.txt
```

### Step 3: Configure `config.json`
Open `config.json` in the root folder and configure your game directory and server IP:
```json
{
  "game_directory": "D:\\Game\\RosOfflineReborn",
  "server_host": "127.0.0.1",
  "bind_host": "0.0.0.0",
  "http_port": 80,
  "https_port": 443,
  "loginapp_port": 20013,
  "baseapp_port": 20015,
  "server_name": "local"
}
```

- **`game_directory`**: Path to your RoS game client folder (where `ros.exe` is located).
- **`server_host`**: Set to `127.0.0.1` for single-player offline mode, or your LAN/Public IP for multiplayer network play.
- **`server_name`**: Server name displayed on the in-game login screen.

---

## 🎮 Running the Game & Server

### Option A: One-Click Launch (Recommended)
Simply **right-click and Run as Administrator** (or double-click):
```
launch_client.bat
```
This batch script will automatically:
1. Elevate to Administrator privileges.
2. Check and start the Emulator Server (`run_server.py`) in the background if not already running.
3. Open the Account Manager CLI (Select account, Register, or Quick Login).
4. Launch the Frida Client Hook & Injector agent.
5. Launch `ros.exe` and automatically synchronize character progress upon exiting.

When the login screen appears, wait for the injector's `CLIENT READY` message and click **PLAY** once. The
client hook configures the selected account for the local LoginApp (`127.0.0.1:20013`, group `10001`), suppresses
duplicate dials while a connection attempt is pending, and opens the genuine Athlete hall/UIMain flow only after
the server-created `PlayerAvatar` appears. It no longer dismisses the login screen and opens a local lobby before
a server login.

For the original 32-bit `ros.exe`, BaseApp replies use the fixed `bfctx.bin` schedule to match the injector's
receive-filter patch. Incoming channel packets are tried against the negotiated LoginApp key, the BaseApp
session key, and `bfctx.bin`, since the receive-filter hook does not prove which key the client uses for sends.
The outbound mode defaults to `ROS_BASEAPP_KEY_MODE=bfctx`; set it to `session` only for a client that expects
session-key encryption in both directions.

The RoS channel parser treats `0x0008` as reliable without a sequence field and `0x0058` as reliable with
the 32-bit sequence field (`0x0040`) following the flags. BaseApp's reliable channel messages include their
own sequence number; ACK/channel packets use the observed `0x0010` marker.

For verification, check `logs/loginapp.log` for the login request and `logs/baseapp.log` for the client
progression and Avatar creation. Client-side transition details are appended to
`RosOfflineReborn\tools\servers\logs\LOGIN_FIX_OLD.txt`; the rendered lobby trace is in
`RosOfflineReborn\tools\logs\CC_ATHLETE_HALL.txt` and `CC_MAINLOBBY.txt`.

---

### Option B: Manual / Standalone Commands

#### 1. Run Dedicated Emulator Server:
```bash
python run_server.py
```

#### 2. Run Interactive Client Launcher & Account Manager:
```bash
python launch_client.py
```

#### 3. Run Client Injector Agent Standalone:
```bash
python client_injector.py
```

#### 4. Launch NPK Asset Studio (GUI Tool):
```bash
python tools/npk_gui.py
```

---

## 🏗️ Architecture Overview

```
                      +-----------------------------+
                      |       RoS Game Client       |
                      |          (ros.exe)          |
                      +--------------+--------------+
                                     |
              +----------------------+----------------------+
              |                      |                      |
     [HTTP/HTTPS 80/443]       [UDP 20013]            [UDP 20015]
              v                      v                      v
     +-----------------+    +-----------------+    +-----------------+
     | WebStub Server  |    | LoginApp Server |    | BaseApp Server  |
     | (Auth/DNS/CDN)  |    | (Handshake/RSA) |    | (Lobby/Player)  |
     +-----------------+    +-----------------+    +-----------------+
              ^                      ^                      ^
              +----------------------+----------------------+
                                     |
                        +------------+------------+
                        | Frida Client Injector   |
                        | (PyRun login_fix_hall)  |
                        +-------------------------+
                                     |
                        +------------+------------+
                        |  Account & Data Store   |
                        |  (data/accounts.json)   |
                        +-------------------------+
```

---

## 📂 Project Structure

```
.
├── config.json            # Central configuration (game path, server IP, ports)
├── requirements.txt       # Python dependencies
├── launch_client.bat      # 1-Click Game & Server Launcher
├── launch_client.py       # Interactive Account Manager & Game Runner
├── start_server.bat       # Standalone Server Launcher
├── run_server.py          # Master Emulator Server Runner
├── client_injector.py     # Frida Memory Hook & Injection Agent
├── account_manager.py     # Account CRUD & user_info.txt Sync
├── certs/                 # SSL/TLS Certificates for HTTPS WebStub
├── common/                # Shared Crypto, Blowfish, Logger & Mercury Packets
├── config/                # Settings Loader & Path Configuration
├── crypto/                # Blowfish Keys & RSA Keypairs
├── data/                  # Persistent Account Database (accounts.json)
├── schemas/               # Entity & Avatar Base Stream Schemas
├── services/              # WebStub, LoginApp, and BaseApp Services
└── tools/                 # NPK Studio GUI & Asset Decoders
```

---

## ❓ Troubleshooting & FAQ

1. **Port 80 or 443 already in use:**
   - Ensure IIS, Apache, Nginx, or Skype/VMware services occupying port 80/443 are stopped (`netstat -ano | findstr :80`).
2. **Frida Access Denied / VirtualAllocEx error:**
   - Run Command Prompt / PowerShell as **Administrator**.
   - Make sure your antivirus is not blocking Frida injection.
3. **Character not saving:**
   - Close the game normally so `launch_client.py` can capture the process exit event and save character updates to `data/accounts.json`.

---

## 📄 License & Disclaimer

This project is created for educational, research, and preservation purposes only. Rules of Survival and all associated assets are property of NetEase Games.
