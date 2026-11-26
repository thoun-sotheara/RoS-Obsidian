from __future__ import print_function

"""Select and optionally fire the source-backed single M4A1 diagnostic loadout.

The loadout itself is owned by WJ_SEED_SINGLE_TEST_GUN.txt and the existing
flow_reveal/battle_character weapon bag. This verifier only drives physical
slot-1 and LMB input, preserves fresh log windows, and captures the client.
"""

import argparse
import ctypes
import os
import subprocess
import time

ROOT = r"D:\Game\RosOfflineReborn"
RUNTIME_LOGS = r"D:\Game\RosOfflineReborn\tools\logs"
FLAG = os.path.join(RUNTIME_LOGS, "WJ_SEED_SINGLE_TEST_GUN.txt")
NO_WEAPON_FLAG = os.path.join(RUNTIME_LOGS, "WJ_NO_WEAPON_LOGIC.txt")
FLOW = os.path.join(RUNTIME_LOGS, "FLOW.txt")
PROBE = os.path.join(RUNTIME_LOGS, "WJ_PROBE.log")
FIRE = os.path.join(RUNTIME_LOGS, "WJ_FIRE_PROBE.log")
SHOT = os.path.join(ROOT, "tools", "servers", "logs", "CLIENT_SHOT_WEAPON_DIAGNOSTIC.png")

VK_1 = 0x31
KEYUP = 0x0002
MOUSE_LEFT_DOWN = 0x0002
MOUSE_LEFT_UP = 0x0004


def write_flag(path, enabled):
    parent = os.path.dirname(path)
    if not os.path.isdir(parent):
        os.makedirs(parent)
    with open(path, "w") as handle:
        handle.write("1\n" if enabled else "0\n")


def find_ros_window():
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    result = [0]
    enum_proc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    @enum_proc
    def callback(hwnd, _lparam):
        pid = ctypes.c_ulong()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if not user32.IsWindowVisible(hwnd):
            return True
        handle = kernel32.OpenProcess(0x1000, False, pid.value)
        if not handle:
            return True
        try:
            buf = ctypes.create_unicode_buffer(1024)
            size = ctypes.c_ulong(len(buf))
            if kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)):
                if buf.value.lower().endswith("\\ros.exe"):
                    result[0] = hwnd
                    return False
        finally:
            kernel32.CloseHandle(handle)
        return True

    user32.EnumWindows(callback, 0)
    return result[0]


def offset(path):
    try:
        return os.path.getsize(path)
    except OSError:
        return 0


def read_new(path, start):
    try:
        with open(path, "rb") as handle:
            handle.seek(start)
            return handle.read().decode("utf-8", "replace").splitlines()
    except IOError:
        return []


def relevant(lines, tokens, limit=80):
    found = []
    for line in lines:
        lower = line.lower()
        if any(token.lower() in lower for token in tokens):
            found.append(line)
    return found[-limit:]


def press_key(user32, vk, seconds=0.12):
    user32.keybd_event(vk, 0, 0, 0)
    time.sleep(seconds)
    user32.keybd_event(vk, 0, KEYUP, 0)


def click_left(user32, seconds=0.08):
    user32.mouse_event(MOUSE_LEFT_DOWN, 0, 0, 0, 0)
    time.sleep(seconds)
    user32.mouse_event(MOUSE_LEFT_UP, 0, 0, 0, 0)


def capture():
    command = [
        "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
        "-File", os.path.join(ROOT, "tools", "shot_client.ps1"),
        "-Out", SHOT,
    ]
    return subprocess.call(command) == 0 and os.path.exists(SHOT)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fire", action="store_true",
                        help="send one physical LMB click after selecting slot 1")
    parser.add_argument("--settle", type=float, default=2.0)
    args = parser.parse_args()

    write_flag(FLAG, True)
    write_flag(NO_WEAPON_FLAG, False)
    starts = dict((path, offset(path)) for path in (FLOW, PROBE, FIRE))

    user32 = ctypes.windll.user32
    hwnd = find_ros_window()
    print("ros_hwnd=%r" % hwnd)
    if not hwnd:
        raise RuntimeError("visible ros.exe window not found")
    user32.ShowWindow(hwnd, 9)
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.6)

    print("selecting slot 1 (dts slot 0 / M4A1 prop 1001)")
    press_key(user32, VK_1)
    time.sleep(args.settle)
    if args.fire:
        print("sending one physical LMB click")
        click_left(user32)
        time.sleep(args.settle)

    shot_ok = capture()
    print("screenshot=%r path=%s" % (shot_ok, SHOT))

    flow_lines = read_new(FLOW, starts[FLOW])
    probe_lines = read_new(PROBE, starts[PROBE])
    fire_lines = read_new(FIRE, starts[FIRE])
    selected = relevant(flow_lines, (
        "single-test-gun", "ChangeWeapon", "weapon model", "weaponID=1001",
        "dtsCurWeapon", "fallback anim switch", "rifle_",
    ))
    probes = relevant(probe_lines, (
        "WEAPON_INIT", "WEAPON", "AMMO", "slot=0", "wid=1001",
    ))
    fired = relevant(fire_lines, (
        "LMB", "StartFire", "weapon=1001", "weaponID=1001", "shot", "muzzle",
    ))
    print("flowMatches=%d" % len(selected))
    for line in selected:
        print(line)
    print("probeMatches=%d" % len(probes))
    for line in probes:
        print(line)
    print("fireMatches=%d" % len(fired))
    for line in fired:
        print(line)


if __name__ == "__main__":
    main()
