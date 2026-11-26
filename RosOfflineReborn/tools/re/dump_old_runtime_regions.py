#!/usr/bin/env python3
"""Dump narrow decrypted code ranges from the exact OLD 32-bit client process."""

from __future__ import print_function

import argparse
import hashlib
import os
import sys
import time

import frida


EXPECTED_EXE = os.path.normcase(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "ros", "ros.exe"))
)
REGIONS = (
    ("etype_helpers", 0x14D000, 0x2000),
    ("desc_vectors", 0x163000, 0x1800),
    ("datadesc", 0x16F000, 0x2000),
    ("entity_ctor", 0x156000, 0x1200),
)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("pid", type=int, help="PID of ros\\ros.exe")
    parser.add_argument(
        "--output-dir",
        default=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "progress")),
    )
    return parser.parse_args()


def main():
    args = parse_args()
    os.makedirs(args.output_dir, exist_ok=True)

    script_source = """
const expectedPath = %s;
const module = Process.findModuleByName('ros.exe');
if (Process.pointerSize !== 4) {
  send({kind: 'guard_error', error: 'pointerSize=' + Process.pointerSize});
} else if (module === null) {
  send({kind: 'guard_error', error: 'ros.exe module missing'});
} else if (module.path.replace(/\\\\/g, '/').toLowerCase() !== expectedPath.toLowerCase()) {
  send({kind: 'guard_error', error: 'path=' + module.path});
} else {
  send({kind: 'identity', path: module.path, base: module.base.toString(), pointerSize: Process.pointerSize});
  const regions = %s;
  for (const region of regions) {
    try {
      const bytes = module.base.add(region.rva).readByteArray(region.size);
      send({kind: 'region', name: region.name, rva: region.rva, size: region.size}, bytes);
    } catch (error) {
      send({kind: 'region_error', name: region.name, error: String(error)});
    }
  }
}
""" % (
        repr(EXPECTED_EXE.replace("\\", "/")),
        repr([{"name": name, "rva": rva, "size": size} for name, rva, size in REGIONS]).replace("'", '"'),
    )

    received = {}
    errors = []

    def on_message(message, data):
        payload = message.get("payload", {})
        kind = payload.get("kind")
        if kind == "identity":
            print(
                "[identity] path=%s base=%s pointerSize=%s"
                % (payload.get("path"), payload.get("base"), payload.get("pointerSize"))
            )
        elif kind == "region" and data is not None:
            name = payload["name"]
            output_path = os.path.join(args.output_dir, "old_runtime_%s.bin" % name)
            with open(output_path, "wb") as output:
                output.write(data)
            digest = hashlib.sha256(data).hexdigest().upper()
            received[name] = len(data)
            print("[region] %s bytes=%d sha256=%s path=%s" % (name, len(data), digest, output_path))
        elif kind in ("guard_error", "region_error"):
            error = "%s: %s" % (kind, payload)
            errors.append(error)
            print("[error] %s" % error)
        elif message.get("type") == "error":
            errors.append(message.get("description", "Frida script error"))
            print("[error] %s" % message)

    try:
        session = frida.attach(args.pid)
        script = session.create_script(script_source)
        script.on("message", on_message)
        script.load()
        time.sleep(1.0)
        session.detach()
    except Exception as error:
        print("[error] attach/dump failed: %s" % error)
        return 1

    missing = [name for name, _rva, _size in REGIONS if name not in received]
    if errors or missing:
        if missing:
            print("[error] missing regions: %s" % ", ".join(missing))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
