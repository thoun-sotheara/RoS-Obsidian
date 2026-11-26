from __future__ import print_function

"""Repeatable live jump and landing verification for the revived 32-bit client.

Run while ros.exe is on foot in open battle geometry:
  python tools/re/verify_old_jump.py

The verifier uses the existing WJ_CMD sidecar so it works across the elevated
32-bit client boundary. It performs standing and forward jumps, then reports
the capsule arc, touchdown count, real-appearance event result, and fallback
animation transition sequence without changing physics configuration.
"""

import argparse
import os
import re
import time

LOG = r"D:\Game\RosOfflineReborn\tools\logs\FLOW.txt"
CMD = r"D:\Game\RosOfflineReborn\tools\logs\WJ_CMD.txt"
START_RE = re.compile(r"jumparc START phase=([^ ]+) frame=([0-9]+)")
END_RE = re.compile(
    r"jumparc END reason=([^ ]+) .*?peakRel=([-0-9.]+) .*?airtimeSec=([-0-9.]+).*?verdict=([^\]]+)")
GROUND_RE = re.compile(
    r"landing EVENT kind=set_ground_mode frame=([0-9]+) touchSpeed=([^ ]+) wasAirborne=(True|False)")
END_EVENT_RE = re.compile(
    r"landing EVENT kind=onJumpEnd frame=([0-9]+) ok=(True|False) args=([^ ]+)")
ANIM_RE = re.compile(r"fallback anim switch state=([^ ]+) clip='([^']+)' basis=([^ ]+)")
TAKEOFF_TIMING_RE = re.compile(
    r"jump takeoff authored timing clip='([^']+)' rawLen=([^ ]+) "
    r"exitTime=([-0-9.]+) window=([-0-9.]+)s transitFactor=([-0-9.]+)")
JUMP_ACCEPT_RE = re.compile(r"space-press outcome=jump \(normal ballistic arc\)")
JUMP_BLOCK_RE = re.compile(r"space-press outcome=blocked reason=([^\]]+)")


def write_cmd(tokens):
    with open(CMD, "w") as handle:
        handle.write(",".join(tokens))


def run_trial(label, launch_tokens, airborne_tokens, press_seconds, airborne_seconds, settle_seconds):
    print("TRIAL %s" % label)
    # Guarantee one observed release frame before the next rising edge. The
    # embedded input path debounces Space through its held set, just like the
    # physical key path.
    write_cmd(())
    time.sleep(0.25)
    write_cmd(launch_tokens)
    time.sleep(press_seconds)
    write_cmd(airborne_tokens)
    time.sleep(airborne_seconds)
    write_cmd(())
    time.sleep(settle_seconds)


def read_window(offset):
    with open(LOG, "rb") as handle:
        handle.seek(offset)
        return handle.read().decode("utf-8", "replace").splitlines()


def summarize(lines):
    starts = []
    ends = []
    grounds = []
    end_events = []
    anims = []
    takeoff_timings = []
    mode_lines = []
    accepted = 0
    blocked = []
    for line in lines:
        if JUMP_ACCEPT_RE.search(line):
            accepted += 1
        match = JUMP_BLOCK_RE.search(line)
        if match:
            blocked.append(match.group(1))
        match = START_RE.search(line)
        if match:
            starts.append(match.groups())
        match = END_RE.search(line)
        if match:
            ends.append(match.groups())
        match = GROUND_RE.search(line)
        if match:
            grounds.append(match.groups())
        match = END_EVENT_RE.search(line)
        if match:
            end_events.append(match.groups())
        match = ANIM_RE.search(line)
        if match:
            state, clip, basis = match.groups()
            if ("jump" in state or state.endswith(":idle:hand") or
                    state.endswith(":fwd:hand") or state.endswith(":run:hand")):
                anims.append((state, clip, basis))
        match = TAKEOFF_TIMING_RE.search(line)
        if match:
            takeoff_timings.append(match.groups())
        if "jump-fallback-anim" in line:
            mode_lines.append(line.strip())

    print("accepted=%d blocked=%r starts=%d ends=%d touchdowns=%d "
          "airborneTouchdowns=%d onJumpEnd=%d success=%d" % (
        accepted, blocked, len(starts), len(ends), len(grounds),
        sum(1 for row in grounds if row[2] == "True"), len(end_events),
        sum(1 for row in end_events if row[1] == "True")))
    if ends:
        print("arcs=%r" % [dict(reason=row[0], peakRel=float(row[1]),
                                   airtime=float(row[2]), verdict=row[3]) for row in ends])
    print("touchdowns=%r" % grounds)
    print("onJumpEnd=%r" % end_events)
    print("animSequence=%r" % anims)
    print("takeoffTimings=%r" % takeoff_timings)
    states = [row[0].split(":")[1] if ":" in row[0] else row[0] for row in anims]
    print("phaseCounts=%r" % {
        "takeoff": sum(1 for state in states if state in ("jump", "jump_fwd")),
        "air": sum(1 for state in states if state in ("jump_air", "jump_air_fwd", "fall")),
        "landing": sum(1 for state in states if state in ("jump_end", "jump_end_fwd")),
    })
    if mode_lines:
        print("mode=%s" % mode_lines[-1])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--press", type=float, default=0.14)
    parser.add_argument("--airborne", type=float, default=1.75)
    parser.add_argument("--settle", type=float, default=1.0)
    args = parser.parse_args()

    if not os.path.exists(LOG):
        raise RuntimeError("live FLOW.txt not found")
    write_cmd(())
    time.sleep(0.3)
    start = os.path.getsize(LOG)
    try:
        for index in range(args.repeats):
            run_trial("stand-%d" % (index + 1), ("SPACE",), (),
                      args.press, args.airborne, args.settle)
            run_trial("forward-%d" % (index + 1), ("W", "SPACE"), ("W",),
                      args.press, args.airborne, args.settle)
    finally:
        write_cmd(())
    lines = read_window(start)
    print("newLines=%d" % len(lines))
    summarize(lines)


if __name__ == "__main__":
    main()
