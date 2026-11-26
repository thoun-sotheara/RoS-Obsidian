#!/usr/bin/env python3
"""Read-only OLD owner-cell DataType codec snapshot.

This diagnostic resolves selected genuine Avatar DataType descriptors, their
runtime vtables, and bounded code prefixes. It installs no hooks, invokes no
target functions, writes no target memory, and sends no gameplay packets.
"""
from __future__ import print_function

import argparse
import ctypes
import hashlib
import json
import os
import struct
import subprocess
import sys
import threading

import frida


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir,
                                    os.pardir))
EXPECTED_EXE = os.path.normcase(os.path.normpath(
    os.path.join(ROOT, "ros", "ros.exe")))
EXPECTED_SHA256 = (
    "184962db92cecdbf1afb78c97d2f7d8c3b6959c7b6bffe2e782795ae1fe81d89"
)
EXPECTED_IMAGE_SIZE = 0x038AA000
EXPECTED_PROPERTY_COUNT = 533
EXPECTED_TARGETS = {
    "campType": ".?AVFixedDictDataType@bwclient@neox@@",
    "observeType": ".?AV?$IntegerDataType@E@bwclient@neox@@",
    "ownMarkPos": ".?AV?$VectorDataType@VVector2@bwclient@neox@@@bwclient@neox@@",
    "slidingDirection": ".?AV?$VectorDataType@VVector3@bwclient@neox@@@bwclient@neox@@",
}
EXPECTED_VTABLE_RVAS = {
    "campType": "0x017252f0",
    "observeType": "0x017253e0",
    "ownMarkPos": "0x01725d0c",
    "slidingDirection": "0x01726b50",
}
def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def pe_identity(path):
    with open(path, "rb") as stream:
        header = stream.read(0x1000)
    if len(header) < 0x100 or header[:2] != b"MZ":
        raise RuntimeError("OLD executable has no DOS header")
    pe_offset = struct.unpack_from("<I", header, 0x3C)[0]
    if header[pe_offset:pe_offset + 4] != b"PE\0\0":
        raise RuntimeError("OLD executable has no PE signature")
    machine = struct.unpack_from("<H", header, pe_offset + 4)[0]
    optional = pe_offset + 0x18
    magic = struct.unpack_from("<H", header, optional)[0]
    image_size = struct.unpack_from("<I", header, optional + 0x38)[0]
    return machine, magic, image_size


def process_image(pid):
    kernel32 = ctypes.windll.kernel32
    kernel32.OpenProcess.argtypes = (
        ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong)
    kernel32.OpenProcess.restype = ctypes.c_void_p
    kernel32.QueryFullProcessImageNameW.argtypes = (
        ctypes.c_void_p, ctypes.c_ulong, ctypes.c_wchar_p,
        ctypes.POINTER(ctypes.c_ulong))
    kernel32.QueryFullProcessImageNameW.restype = ctypes.c_int
    kernel32.CloseHandle.argtypes = (ctypes.c_void_p,)
    handle = kernel32.OpenProcess(0x1000, False, pid)
    if not handle:
        raise ctypes.WinError()
    try:
        size = ctypes.c_ulong(32768)
        buffer = ctypes.create_unicode_buffer(size.value)
        if not kernel32.QueryFullProcessImageNameW(
                handle, 0, buffer, ctypes.byref(size)):
            raise ctypes.WinError()
        return os.path.normcase(os.path.normpath(buffer.value))
    finally:
        kernel32.CloseHandle(handle)


def assert_no_ros64_process():
    result = subprocess.run(
        ["tasklist", "/FI", "IMAGENAME eq ros64.exe", "/FO", "CSV", "/NH"],
        check=True, capture_output=True, text=True)
    rows = [row.strip() for row in result.stdout.splitlines() if row.strip()]
    if any(row.lower().startswith('"ros64.exe"') for row in rows):
        raise RuntimeError("ros64.exe process is running")


def build_script():
    source = r"""
var expectedPath = __EXPECTED_PATH__;
var expectedImageSize = __EXPECTED_IMAGE_SIZE__;
var expectedPropertyCount = __EXPECTED_PROPERTY_COUNT__;
var targets = __TARGETS__;
var expectedVtables = __VTABLES__;
var ros = Process.findModuleByName('ros.exe');
var mainModule = Process.enumerateModules()[0];
var B = ros ? ros.base : ptr(0);

function requireValue(value, message) {
  if (!value) throw new Error(message);
}

function normalPath(value) {
  return (value || '').replace(/\\/g, '/').toLowerCase();
}

function hex32(value) {
  return '0x' + ('00000000' + ((value >>> 0).toString(16))).slice(-8);
}

function pointerRva(address) {
  if (address.compare(B) < 0 || address.compare(B.add(expectedImageSize)) >= 0) {
    return null;
  }
  return hex32(address.sub(B).toUInt32());
}

function readableSpan(address, size) {
  try {
    if (!address || address.isNull() || size < 0) return false;
    if (size === 0) return true;
    var at = address;
    var left = size;
    while (left > 0) {
      var range = Process.findRangeByAddress(at);
      if (!range || range.protection.indexOf('r') < 0) return false;
      var end = range.base.add(range.size);
      var available = end.sub(at).toUInt32();
      if (available === 0) return false;
      var step = Math.min(left, available);
      at = at.add(step);
      left -= step;
    }
    return true;
  } catch (error) {
    return false;
  }
}

function executableAddress(address) {
  try {
    var range = Process.findRangeByAddress(address);
    return !!range && range.protection.indexOf('x') >= 0;
  } catch (error) {
    return false;
  }
}

function matchBytes(address, expected) {
  if (!readableSpan(address, expected.length)) return false;
  for (var i = 0; i < expected.length; i++) {
    if (address.add(i).readU8() !== expected[i]) return false;
  }
  return true;
}

function bytesHex(address, size, label) {
  requireValue(readableSpan(address, size), label + ' is unreadable');
  var raw = new Uint8Array(address.readByteArray(size));
  var value = '';
  for (var i = 0; i < raw.length; i++) {
    value += ('0' + raw[i].toString(16)).slice(-2);
  }
  return value;
}

function readAscii(address, limit, label) {
  requireValue(readableSpan(address, 1), label + ' is unreadable');
  var value = '';
  for (var i = 0; i < limit; i++) {
    var ch = address.add(i).readU8();
    if (ch === 0) return value;
    requireValue(ch >= 0x20 && ch < 0x7f, label + ' is not ASCII');
    value += String.fromCharCode(ch);
  }
  throw new Error(label + ' is unterminated');
}

function readIdentifier(address, label) {
  requireValue(readableSpan(address, 0x18), label + ' is unreadable');
  var length = address.add(0x10).readU32();
  var capacity = address.add(0x14).readU32();
  requireValue(length > 0 && length <= 160, label + ' length is invalid');
  requireValue(capacity >= length && capacity <= 0x100000,
               label + ' capacity is invalid');
  var data = capacity >= 0x10 ? address.readPointer() : address;
  var raw = new Uint8Array(data.readByteArray(length));
  var value = '';
  for (var i = 0; i < raw.length; i++) value += String.fromCharCode(raw[i]);
  requireValue(/^[A-Za-z_][A-Za-z0-9_]*$/.test(value),
               label + ' is not an identifier');
  return value;
}

function validateBuild() {
  requireValue(Process.pointerSize === 4, 'process is not 32-bit');
  requireValue(Process.findModuleByName('ros64.exe') === null,
               'ros64.exe is loaded');
  requireValue(ros !== null && mainModule.base.equals(ros.base),
               'ros.exe is not the main module');
  requireValue(normalPath(ros.path) === normalPath(expectedPath),
               'path mismatch: ' + ros.path);
  requireValue(B.readU16() === 0x5a4d, 'missing MZ signature');
  var peOffset = B.add(0x3c).readU32();
  var pe = B.add(peOffset);
  requireValue(pe.readU32() === 0x00004550, 'missing PE signature');
  requireValue(pe.add(4).readU16() === 0x014c, 'PE is not i386');
  var optional = pe.add(0x18);
  requireValue(optional.readU16() === 0x010b, 'PE is not PE32');
  requireValue(optional.add(0x38).readU32() === expectedImageSize,
               'SizeOfImage mismatch');
  requireValue(matchBytes(B.add(0x163910),
      [0x55, 0x8b, 0xec, 0x56, 0x8b, 0xf1, 0xb8, 0x67, 0x66, 0x66, 0x66]),
      'EntityDescription::property signature mismatch');
  requireValue(matchBytes(B.add(0x16f860),
      [0x55, 0x8b, 0xec, 0x8b, 0x49, 0x18, 0x85, 0xc9, 0x74, 0x08, 0x8b, 0x01]),
      'DataDescription DataType signature mismatch');
}

function dataTypeInfo(dataType, label) {
  requireValue(readableSpan(dataType, 0x80), label + ' object is unreadable');
  var vtable = dataType.readPointer();
  var col = vtable.sub(4).readPointer();
  requireValue(readableSpan(col, 0x14), label + ' COL is unreadable');
  var typeDescriptor = col.add(0x0c).readPointer();
  var rtti = readAscii(typeDescriptor.add(8), 512, label + ' RTTI');
  var slots = [];
  for (var i = 0; i < 48; i++) {
    var method = vtable.add(i * 4).readPointer();
    var executable = executableAddress(method);
    slots.push({
      ordinal: i,
      address: method.toString(),
      rva: pointerRva(method),
      executable: executable,
      code_prefix: executable && readableSpan(method, 96)
          ? bytesHex(method, 96, label + ' slot ' + i) : null
    });
  }
  return {
    ptr: dataType.toString(),
    object_prefix: bytesHex(dataType, 0x80, label + ' object'),
    vtable: vtable.toString(),
    vtable_rva: pointerRva(vtable),
    complete_object_locator: col.toString(),
    type_descriptor: typeDescriptor.toString(),
    rtti_name: rtti,
    slots: slots
  };
}

function avatarType() {
  var begin = B.add(0x20e9f2c).readPointer();
  var end = B.add(0x20e9f30).readPointer();
  requireValue(!begin.isNull() && end.compare(begin) > 0,
               'EntityType vector is unavailable');
  var avatar = begin.add(0x15 * 4).readPointer();
  requireValue(readIdentifier(avatar.add(0x160), 'EntityType name') === 'Avatar',
               'type 0x15 is not Avatar');
  return avatar;
}

function snapshot() {
  validateBuild();
  var avatar = avatarType();
  var begin = avatar.add(0x54).readPointer();
  var end = avatar.add(0x58).readPointer();
  var count = end.sub(begin).toUInt32() / 0x50;
  requireValue(count === expectedPropertyCount, 'Avatar property count mismatch');
  var found = {};
  for (var i = 0; i < count; i++) {
    var record = begin.add(i * 0x50);
    var name = readIdentifier(record, 'property ' + i);
    if (targets.hasOwnProperty(name)) {
      var dataType = record.add(0x18).readPointer();
      var info = dataTypeInfo(dataType, name);
      requireValue(info.rtti_name === targets[name], name + ' RTTI mismatch');
      requireValue(info.vtable_rva === expectedVtables[name],
                   name + ' vtable mismatch: ' + info.vtable_rva);
      info.property_ordinal = i;
      found[name] = info;
    }
  }
  Object.keys(targets).forEach(function(name) {
    requireValue(found.hasOwnProperty(name), 'missing target ' + name);
  });
  return {
    kind: 'old-owner-cell-codec-snapshot',
    path: ros.path,
    module: ros.name,
    base: B.toString(),
    pointer_size: Process.pointerSize,
    property_count: count,
    targets: found
  };
}

try {
  send({kind: 'result', result: snapshot()});
} catch (error) {
  send({kind: 'error', error: String(error), stack: error.stack || ''});
}
"""
    return (source
            .replace("__EXPECTED_PATH__", json.dumps(EXPECTED_EXE.replace("\\", "/")))
            .replace("__EXPECTED_IMAGE_SIZE__", str(EXPECTED_IMAGE_SIZE))
            .replace("__EXPECTED_PROPERTY_COUNT__", str(EXPECTED_PROPERTY_COUNT))
            .replace("__TARGETS__", json.dumps(EXPECTED_TARGETS, sort_keys=True))
            .replace("__VTABLES__", json.dumps(EXPECTED_VTABLE_RVAS, sort_keys=True)))


def validate_result(result):
    if result.get("kind") != "old-owner-cell-codec-snapshot":
        raise RuntimeError("unexpected result kind")
    if result.get("pointer_size") != 4:
        raise RuntimeError("snapshot is not 32-bit")
    if result.get("property_count") != EXPECTED_PROPERTY_COUNT:
        raise RuntimeError("snapshot property count mismatch")
    targets = result.get("targets")
    if set(targets or {}) != set(EXPECTED_TARGETS):
        raise RuntimeError("snapshot target set mismatch")
    for name, expected_rtti in EXPECTED_TARGETS.items():
        row = targets[name]
        if row.get("rtti_name") != expected_rtti:
            raise RuntimeError("%s RTTI mismatch" % name)
        if row.get("vtable_rva") != EXPECTED_VTABLE_RVAS[name]:
            raise RuntimeError("%s vtable mismatch" % name)
        slots = row.get("slots")
        if not isinstance(slots, list) or len(slots) != 48:
            raise RuntimeError("%s vtable slot count mismatch" % name)
        if [slot.get("ordinal") for slot in slots] != list(range(48)):
            raise RuntimeError("%s vtable ordinals are invalid" % name)
        if len(row.get("object_prefix", "")) != 0x100:
            raise RuntimeError("%s object prefix is incomplete" % name)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("pid", type=int, help="PID of exact ros\\ros.exe")
    parser.add_argument("--output", help="JSON output path")
    args = parser.parse_args()

    if os.name != "nt":
        raise RuntimeError("OLD runtime diagnostic requires Windows")
    if not os.path.isfile(EXPECTED_EXE):
        raise RuntimeError("missing OLD executable")
    if sha256_file(EXPECTED_EXE) != EXPECTED_SHA256:
        raise RuntimeError("OLD executable SHA-256 mismatch")
    if pe_identity(EXPECTED_EXE) != (0x014C, 0x010B, EXPECTED_IMAGE_SIZE):
        raise RuntimeError("OLD executable PE identity mismatch")
    assert_no_ros64_process()
    if process_image(args.pid) != EXPECTED_EXE:
        raise RuntimeError("PID does not belong to exact ros\\ros.exe")

    completed = threading.Event()
    state = {"result": None, "error": None}

    def on_message(message, _data):
        if message.get("type") == "error":
            state["error"] = message.get("stack") or message.get("description")
            completed.set()
            return
        payload = message.get("payload", {})
        if payload.get("kind") == "result":
            state["result"] = payload.get("result")
            completed.set()
        elif payload.get("kind") == "error":
            state["error"] = payload.get("error") + "\n" + payload.get("stack", "")
            completed.set()

    session = frida.attach(args.pid)
    try:
        script = session.create_script(build_script())
        script.on("message", on_message)
        script.load()
        if not completed.wait(10.0):
            raise RuntimeError("timed out waiting for read-only snapshot")
    finally:
        session.detach()
    if state["error"]:
        raise RuntimeError(state["error"])
    validate_result(state["result"])

    result = state["result"]
    result["exe_sha256"] = EXPECTED_SHA256
    canonical = json.dumps(result, indent=2, sort_keys=True) + "\n"
    artifact_sha256 = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    output = args.output or os.path.join(
        ROOT, "progress", "OLD_OWNER_CELL_CODEC_%d.json" % args.pid)
    temporary = output + ".tmp.%d" % os.getpid()
    with open(temporary, "w", encoding="utf-8", newline="\n") as stream:
        stream.write(canonical)
    os.replace(temporary, output)
    print("snapshot=%s sha256=%s" % (os.path.abspath(output), artifact_sha256))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        print("error: %s" % error, file=sys.stderr)
        sys.exit(1)
