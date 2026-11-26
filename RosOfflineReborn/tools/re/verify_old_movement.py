from __future__ import print_function

"""Repeatable live WASD verification for the revived 32-bit client.

Run while ros.exe is on foot in battle:
  python tools/re/verify_old_movement.py --mode sidecar --clear-right 4
  python tools/re/verify_old_movement.py --mode physical
  python tools/re/verify_old_movement.py --mode physical --trials A+S,D+S

The sidecar mode measures command, native-capsule displacement, wall contact,
and release latency. Physical mode injects real Win32 key state and proves the
GetAsyncKeyState polling path receives one stable signed axis per key.
"""

import argparse
import ctypes
import os
import re
import time

LOG = r"D:\Game\RosOfflineReborn\tools\logs\WJ_PROBE.log"
CMD = r"D:\Game\RosOfflineReborn\tools\logs\WJ_CMD.txt"
FIELD = re.compile(r"(?:^| )([A-Za-z][A-Za-z0-9]*)=([^ ]*)")
FED_VEC = re.compile(r"fedVec=\(([-0-9.]+),\s*([-0-9.]+)\)")
VK = {"A": 0x41, "D": 0x44, "W": 0x57, "S": 0x53}
KEYUP = 0x0002


def parse_trials(value):
    trials = []
    for raw_trial in value.split(","):
        keys = tuple(key.strip().upper() for key in raw_trial.split("+") if key.strip())
        if not keys or any(key not in VK for key in keys):
            raise argparse.ArgumentTypeError("trials must use A/D/W/S, for example A+S,D+S")
        if len(set(keys)) != len(keys):
            raise argparse.ArgumentTypeError("a trial cannot contain the same key twice")
        trials.append(("+".join(keys), keys))
    return trials


def held_matches(raw_held, keys):
    held = set(key for key in raw_held.lower().split(",") if key)
    return held == set(key.lower() for key in keys)


def parse_probe_fields(line, tag):
    if "WJ %s " % tag not in line:
        return None
    try:
        stamp = float(line.split(None, 1)[0])
    except (IndexError, ValueError):
        return None
    return stamp, dict(FIELD.findall(line))


def parse_native(line):
    parsed = parse_probe_fields(line, "NATVERT")
    if parsed is None:
        return None
    stamp, fields = parsed
    fed = FED_VEC.search(line)
    if fed is None:
        return None
    try:
        return (stamp, float(fields["dXZFrame"]), int(fields["touchWall"]),
                float(fed.group(1)), float(fed.group(2)))
    except (KeyError, TypeError, ValueError):
        return None


def write_cmd(value):
    with open(CMD, "w") as handle:
        handle.write(value)


def read_new(offset):
    with open(LOG, "rb") as handle:
        handle.seek(offset)
        return handle.read().decode("utf-8", "replace").splitlines()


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


def summarize_sidecar(label, keys, lines, hold_start, hold_end, release_end):
    rows = []
    actual = []
    release = []
    anim_rows = []
    for line in lines:
        move = parse_probe_fields(line, "MOVE")
        if move is not None:
            _stamp, fields = move
            if held_matches(fields.get("held", ""), keys):
                try:
                    rows.append(tuple(float(fields[name]) for name in (
                        "ax", "az", "speed", "tgtSpd", "velMag",
                        "camYaw", "bodyYaw", "tgtYaw")))
                except (KeyError, TypeError, ValueError):
                    pass
                try:
                    local = (float(fields["animLX"]), float(fields["animLZ"]))
                except (KeyError, TypeError, ValueError):
                    local = (fields.get("animLX"), fields.get("animLZ"))
                anim_rows.append((fields.get("animState"),
                                  fields.get("animBasis"), local))
        native = parse_native(line)
        if native is not None:
            row = native
            stamp = row[0]
            if hold_start <= stamp <= hold_end:
                actual.append(row)
            elif hold_end < stamp <= release_end:
                release.append(row)
    if not rows:
        print("%s samples=0" % label)
        return
    axes = sorted(set((row[0], row[1]) for row in rows))
    speeds = sorted(set(row[2] for row in rows))
    targets = sorted(set(row[3] for row in rows))
    velocities = sorted(set(row[4] for row in rows))
    cams = [row[5] for row in rows]
    bodies = [row[6] for row in rows]
    target_yaws = [row[7] for row in rows]
    target_wraps = sum(1 for left, right in zip(target_yaws, target_yaws[1:])
                       if abs(right - left) > 3.0)
    print("%s samples=%d axes=%r speed=%r target=%r velocity=%r "
          "camDelta=%.4f bodyRawDelta=%.4f targetDelta=%.4f targetWraps=%d" % (
              label, len(rows), axes, speeds, targets, velocities,
              cams[-1] - cams[0], bodies[-1] - bodies[0],
              target_yaws[-1] - target_yaws[0], target_wraps))
    if actual:
        disps = [row[1] for row in actual]
        moving_disps = [value for value in disps if value > 0.0005]
        mean = sum(moving_disps) / len(moving_disps) if moving_disps else 0.0
        print("%s nativeFrames=%d movingFrames=%d dXZ=[%.4f,%.4f] mean=%.4f "
              "total=%.3f wallFrames=%d" % (
                  label, len(actual), len(moving_disps), min(disps), max(disps),
                  mean, sum(disps), sum(row[2] for row in actual)))
        print("%s fedVectors=%r" %
              (label, sorted(set((row[3], row[4]) for row in actual))))
    stop_latency = None
    for stamp, displacement, _wall, _fed_x, _fed_z in release:
        if displacement <= 0.0005:
            stop_latency = stamp - hold_end
            break
    print("%s sidecarStopLatency=%r releaseFrames=%d" %
          (label, stop_latency, len(release)))
    print("%s animStates=%r animBases=%r animLocal=%r" % (
        label, sorted(set(row[0] for row in anim_rows if row[0] is not None)),
        sorted(set(row[1] for row in anim_rows if row[1] is not None)),
        sorted(set(row[2] for row in anim_rows))))


def run_sidecar(hold, release, clear_right, trials):
    write_cmd("")
    if clear_right > 0.0:
        print("PREMOVE D %.2fs to clear local wall/obstacle" % clear_right)
        write_cmd("D")
        time.sleep(clear_right)
        write_cmd("")
        time.sleep(release)
    start = os.path.getsize(LOG)
    windows = {}
    try:
        for label, keys in trials:
            print("SIDECAR HOLD %s" % label)
            hold_start = time.time()
            write_cmd(",".join(keys))
            time.sleep(hold)
            hold_end = time.time()
            write_cmd("")
            time.sleep(release)
            windows[label] = (hold_start, hold_end, time.time())
    finally:
        write_cmd("")
    lines = read_new(start)
    print("new_lines=%d move_lines=%d" %
          (len(lines), sum(1 for line in lines if "WJ MOVE" in line)))
    for label, keys in trials:
        summarize_sidecar(label, keys, lines, *windows[label])


def run_physical(hold, release, trials):
    write_cmd("")
    user32 = ctypes.windll.user32
    hwnd = find_ros_window()
    print("ros_hwnd=%r" % hwnd)
    if not hwnd:
        raise RuntimeError("visible ros.exe window not found")
    user32.ShowWindow(hwnd, 9)
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.5)
    start = os.path.getsize(LOG)
    pressed = []
    try:
        for label, keys in trials:
            print("PHYSICAL HOLD %s" % label)
            pressed = [VK[key] for key in keys]
            for virtual_key in pressed:
                user32.keybd_event(virtual_key, 0, 0, 0)
            time.sleep(hold)
            for virtual_key in reversed(pressed):
                user32.keybd_event(virtual_key, 0, KEYUP, 0)
            pressed = []
            time.sleep(release)
    finally:
        for virtual_key in reversed(pressed):
            user32.keybd_event(virtual_key, 0, KEYUP, 0)
    lines = read_new(start)
    for label, keys in trials:
        rows = []
        for line in lines:
            move = parse_probe_fields(line, "MOVE")
            if move is None:
                continue
            _stamp, fields = move
            if held_matches(fields.get("held", ""), keys):
                try:
                    rows.append((fields["held"], float(fields["ax"]),
                                 float(fields["az"]), float(fields["speed"]),
                                 float(fields["velMag"])))
                except (KeyError, TypeError, ValueError):
                    pass
        print("%s samples=%d axes=%r heldStates=%r speed=%r velocity=%r" % (
            label, len(rows), sorted(set((row[1], row[2]) for row in rows)),
            sorted(set(row[0] for row in rows)), sorted(set(row[3] for row in rows)),
            sorted(set(row[4] for row in rows))))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("sidecar", "physical"), default="sidecar")
    parser.add_argument("--hold", type=float, default=2.25)
    parser.add_argument("--release", type=float, default=0.8)
    parser.add_argument("--clear-right", type=float, default=0.0)
    parser.add_argument("--trials", type=parse_trials,
                        default=parse_trials("A,D,W,S"),
                        help="comma-separated trials; join simultaneous keys with +")
    args = parser.parse_args()
    if args.mode == "physical":
        run_physical(args.hold, args.release, args.trials)
    else:
        run_sidecar(args.hold, args.release, args.clear_right, args.trials)


if __name__ == "__main__":
    main()
