#!/usr/bin/env python3
"""Exact read-only OLD 32-bit Avatar EntityDescription property dump.

Attach before createBasePlayer(type 0x15). The probe only reads the confirmed
OLD EntityType/EntityDescription layout. It does not scan child pointers, call
client functions, change packet/entity state, or fall back to ros64 layouts.
"""
from __future__ import print_function

import hashlib
import json
import os
import sys
import threading
import time

import frida


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir,
                                    os.pardir))
EXPECTED_EXE = os.path.normcase(os.path.normpath(
    os.path.join(ROOT, "ros", "ros.exe")))
EXPECTED_SHA256 = "184962db92cecdbf1afb78c97d2f7d8c3b6959c7b6bffe2e782795ae1fe81d89"
LOG_DIR = os.path.join(ROOT, "progress")


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ordered_hash(rows, ordinal_key):
    canonical = "".join(
        "%d\t%s\t%08x\n" %
        (int(row[ordinal_key]), row["name"], int(row["flags"]) & 0xffffffff)
        for row in rows
    ).encode("ascii")
    return hashlib.sha256(canonical).hexdigest()


def main():
    if len(sys.argv) < 2:
        raise SystemExit(
            "usage: probe_old_avatar_entitytype_native.py PID [seconds]")
    pid = int(sys.argv[1])
    seconds = int(sys.argv[2]) if len(sys.argv) > 2 else 90
    if pid <= 0 or seconds <= 0:
        raise SystemExit("PID and seconds must be positive")

    actual_sha256 = sha256_file(EXPECTED_EXE)
    if actual_sha256 != EXPECTED_SHA256:
        raise SystemExit(
            "OLD ros.exe SHA-256 guard failed: expected %s, got %s" %
            (EXPECTED_SHA256, actual_sha256))

    os.makedirs(LOG_DIR, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    log_path = os.path.join(
        LOG_DIR, "OLD_AVATAR_ENTITYTYPE_EXACT_%d_%s.jsonl" % (pid, stamp))
    done = threading.Event()

    script_source = r"""
var expectedPath = __EXPECTED_PATH__;
var expectedSha256 = '__EXPECTED_SHA256__';
var expectedImageSize = 0x38aa000;
var maxPropertyCount = 2048;
var maxPropertyCapacity = 4096;
var maxPropertyNameLength = 160;
var avatarTypeID = 0x15;
var mainModule = Process.enumerateModules()[0];
var ros = Process.findModuleByName('ros.exe');
var B = ros ? ros.base : ptr(0);
var pending = {};
var dumpedEntityIDs = {};
var propertyOrderDumped = false;

function normalPath(value) {
  return (value || '').replace(/\\/g, '/').toLowerCase();
}

function hex32(value) {
  return '0x' + ('00000000' + ((value >>> 0).toString(16))).slice(-8);
}

function emit(kind, data) {
  data = data || {};
  data.kind = kind;
  data.pid = Process.id;
  data.module = ros ? ros.name : null;
  data.path = ros ? ros.path : null;
  data.base = ros ? B.toString() : null;
  data.exe_sha256 = expectedSha256;
  send(data);
}

function requireValue(condition, message) {
  if (!condition) throw new Error(message);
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
      var rangeEnd = range.base.add(range.size);
      if (at.compare(rangeEnd) >= 0) return false;
      var available = rangeEnd.sub(at).toUInt32();
      if (available === 0) return false;
      var step = Math.min(left, available);
      at = at.add(step);
      left -= step;
    }
    return true;
  } catch (e) {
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

function readIdentifierString32(address, label) {
  requireValue(readableSpan(address, 0x18), label + ' string object unreadable');
  var length = address.add(0x10).readU32();
  var capacity = address.add(0x14).readU32();
  requireValue(length > 0 && length <= maxPropertyNameLength,
               label + ' invalid length ' + length);
  requireValue(capacity >= length && capacity <= 0x100000,
               label + ' invalid capacity ' + capacity);
  if (capacity < 0x10) {
    requireValue(length <= 0x0f, label + ' invalid SSO length');
  }
  var data = capacity >= 0x10 ? address.readPointer() : address;
  requireValue(!data.isNull() && readableSpan(data, length),
               label + ' character data unreadable');
  var raw = new Uint8Array(data.readByteArray(length));
  var value = '';
  for (var i = 0; i < raw.length; i++) {
    var ch = raw[i];
    requireValue(ch < 0x80, label + ' is not ASCII');
    value += String.fromCharCode(ch);
  }
  requireValue(/^[A-Za-z_][A-Za-z0-9_]*$/.test(value),
               label + ' is not an identifier: ' + value);
  return value;
}

function validateBuild() {
  requireValue(Process.pointerSize === 4,
               'pointerSize=' + Process.pointerSize + ', expected 4');
  requireValue(Process.findModuleByName('ros64.exe') === null,
               'ros64.exe is loaded');
  requireValue(ros !== null, 'ros.exe module not found');
  requireValue(mainModule && mainModule.base.equals(ros.base),
               'ros.exe is not the main module');
  requireValue(normalPath(ros.path) === normalPath(expectedPath),
               'path mismatch: ' + ros.path);
  requireValue(readableSpan(B, 0x1000), 'PE headers unreadable');
  requireValue(B.readU16() === 0x5a4d, 'missing MZ signature');
  var peOffset = B.add(0x3c).readU32();
  requireValue(peOffset >= 0x40 && peOffset <= 0x800,
               'invalid PE offset ' + hex32(peOffset));
  var pe = B.add(peOffset);
  requireValue(pe.readU32() === 0x00004550, 'missing PE signature');
  requireValue(pe.add(4).readU16() === 0x014c, 'PE is not i386');
  var optional = pe.add(0x18);
  requireValue(optional.readU16() === 0x010b, 'PE is not PE32');
  requireValue(optional.add(0x38).readU32() === expectedImageSize,
               'SizeOfImage mismatch');

  requireValue(matchBytes(B.add(0x10a1a0),
                          [0x55, 0x8b, 0xec, 0x83, 0xec, 0x30]),
               'onBasePlayerCreate signature mismatch');
  requireValue(matchBytes(B.add(0x14e4d0),
                          [0x55, 0x8b, 0xec, 0x6a, 0xff, 0x68]),
               'EntityType::newEntity signature mismatch');
  requireValue(matchBytes(B.add(0x163910),
                          [0x55, 0x8b, 0xec, 0x56, 0x8b, 0xf1,
                           0xb8, 0x67, 0x66, 0x66, 0x66]),
               'EntityDescription::property signature mismatch');
  requireValue(matchBytes(B.add(0x163950),
                          [0x8b, 0x51, 0x58, 0xb8, 0x67, 0x66,
                           0x66, 0x66, 0x2b, 0x51, 0x54]),
               'EntityDescription::propertyCount signature mismatch');
  requireValue(matchBytes(B.add(0x16f9e0), [0x8b, 0xc1, 0xc3]),
               'DataDescription::name signature mismatch');
  requireValue(matchBytes(B.add(0x16f820),
                          [0x8b, 0x41, 0x1c, 0xc1, 0xe8, 0x03,
                           0x83, 0xe0, 0x01, 0xc3]),
               'DataDescription::isBaseData signature mismatch');

  var find = B.add(0x14d6f0);
  requireValue(find.add(3).readU8() === 0xa1 &&
               find.add(4).readU32() === B.add(0x20e9f30).toUInt32(),
               'EntityType::find end-global relocation mismatch');
  requireValue(find.add(8).readU8() === 0x8b &&
               find.add(9).readU8() === 0x15 &&
               find.add(10).readU32() === B.add(0x20e9f2c).toUInt32(),
               'EntityType::find begin-global relocation mismatch');
}

function validateAvatarType(entityType) {
  var beginSlot = B.add(0x20e9f2c);
  var endSlot = B.add(0x20e9f30);
  var capacitySlot = B.add(0x20e9f34);
  requireValue(readableSpan(beginSlot, 12), 'type-vector globals unreadable');
  var begin = beginSlot.readPointer();
  var end = endSlot.readPointer();
  var capacity = capacitySlot.readPointer();
  requireValue(!begin.isNull() && !end.isNull() && !capacity.isNull(),
               'type-vector pointer is null');
  var beginValue = begin.toUInt32();
  var endValue = end.toUInt32();
  var capacityValue = capacity.toUInt32();
  requireValue((beginValue & 3) === 0 && endValue >= beginValue &&
               capacityValue >= endValue, 'invalid type-vector ordering');
  var used = endValue - beginValue;
  var allocated = capacityValue - beginValue;
  requireValue((used & 3) === 0 && (allocated & 3) === 0,
               'type-vector span is not pointer aligned');
  var count = used / 4;
  requireValue(count > avatarTypeID && count <= 1024,
               'invalid type count ' + count);
  requireValue(allocated / 4 <= 2048, 'invalid type capacity');
  requireValue(readableSpan(begin, used), 'type-vector entries unreadable');
  var avatar = begin.add(avatarTypeID * 4).readPointer();
  requireValue(!avatar.isNull() && avatar.equals(entityType),
               'ECX does not equal type-vector entry 0x15');
  requireValue(readableSpan(avatar, 0x17c), 'Avatar EntityType unreadable');
  var typeName = readIdentifierString32(avatar.add(0x160), 'EntityType name');
  requireValue(typeName === 'Avatar',
               'type-vector entry 0x15 is ' + typeName + ', not Avatar');
  return {begin: begin.toString(), end: end.toString(),
          capacity: capacity.toString(), count: count,
          avatar: avatar.toString(), name: typeName};
}

function dumpAvatar(entityType, entityID) {
  var typeTable = validateAvatarType(entityType);
  requireValue(readableSpan(entityType.add(0x54), 12),
               'Avatar property-vector triple unreadable');
  var begin = entityType.add(0x54).readPointer();
  var end = entityType.add(0x58).readPointer();
  var capacity = entityType.add(0x5c).readPointer();
  requireValue(!begin.isNull() && !end.isNull() && !capacity.isNull(),
               'Avatar property-vector pointer is null');
  var beginValue = begin.toUInt32();
  var endValue = end.toUInt32();
  var capacityValue = capacity.toUInt32();
  requireValue((beginValue & 3) === 0 && endValue >= beginValue &&
               capacityValue >= endValue,
               'invalid Avatar property-vector ordering');
  var used = endValue - beginValue;
  var allocated = capacityValue - beginValue;
  requireValue(used > 0 && used % 0x50 === 0,
               'used property span is not a non-empty multiple of 0x50');
  requireValue(allocated % 0x50 === 0,
               'allocated property span is not a multiple of 0x50');
  var count = used / 0x50;
  var capacityCount = allocated / 0x50;
  requireValue(count > 0 && count <= maxPropertyCount,
               'invalid property count ' + count);
  requireValue(capacityCount >= count &&
               capacityCount <= maxPropertyCapacity,
               'invalid property capacity ' + capacityCount);
  requireValue(readableSpan(begin, used),
               'Avatar property records are not fully readable');

  var domainNames = {
    0x0: 'CELL_PRIVATE', 0x1: 'CELL_PUBLIC',
    0x3: 'OTHER_CLIENTS', 0x4: 'OWN_CLIENT',
    0x5: 'CELL_PUBLIC_AND_OWN', 0x7: 'ALL_CLIENTS',
    0x8: 'BASE', 0xc: 'BASE_AND_CLIENT'
  };
  var properties = [];
  var baseAndClient = [];
  var seenNames = {};
  var baseResidentCount = 0;
  var sentinels = {friendList: true, currentMapID: true,
                   nickname: true, level: true, nationalFlag: true};
  var sentinelHits = [];

  for (var i = 0; i < count; i++) {
    var record = begin.add(i * 0x50);
    var name = readIdentifierString32(record, 'property[' + i + ']');
    requireValue(!seenNames[name], 'duplicate property name ' + name);
    seenNames[name] = true;
    if (sentinels[name]) sentinelHits.push(name);
    var flags = record.add(0x1c).readU32();
    var domain = flags & 0x0f;
    requireValue(Object.prototype.hasOwnProperty.call(domainNames, domain),
                 'property[' + i + '] ' + name +
                 ' has unknown distribution nibble ' + hex32(domain));
    if ((flags & 0x08) !== 0) baseResidentCount++;
    var row = {ordinal: i, name: name, flags: flags,
               flags_hex: hex32(flags), distribution: domainNames[domain]};
    properties.push(row);
    if (domain === 0x0c) {
      baseAndClient.push({base_ordinal: baseAndClient.length,
                          ordinal: i, name: name, flags: flags,
                          flags_hex: hex32(flags),
                          distribution: domainNames[domain]});
    }
  }

  requireValue(sentinelHits.length >= 3,
               'fewer than three OLD Avatar sentinel properties found');
  requireValue(baseAndClient.length > 0,
               'Avatar has no BASE_AND_CLIENT properties');
  return {
    entity_id: entityID,
    entity_type_id: avatarTypeID,
    entity_type: entityType.toString(),
    type_table: typeTable,
    property_vector: {begin: begin.toString(), end: end.toString(),
                      capacity: capacity.toString(), count: count,
                      capacity_count: capacityCount, stride: 0x50},
    sentinel_hits: sentinelHits,
    base_resident_count: baseResidentCount,
    properties: properties,
    base_and_client: baseAndClient
  };
}

function immediateAvatarSnapshot() {
  var beginSlot = B.add(0x20e9f2c);
  var endSlot = B.add(0x20e9f30);
  requireValue(readableSpan(beginSlot, 8),
               'type-vector globals unreadable at arm time');
  var begin = beginSlot.readPointer();
  var end = endSlot.readPointer();
  requireValue(!begin.isNull() && !end.isNull(),
               'type vector is not initialized at arm time');
  var beginValue = begin.toUInt32();
  var endValue = end.toUInt32();
  requireValue(endValue >= beginValue &&
               (endValue - beginValue) % 4 === 0,
               'invalid type-vector span at arm time');
  requireValue((endValue - beginValue) / 4 > avatarTypeID,
               'type-vector entry 0x15 is unavailable at arm time');
  requireValue(readableSpan(begin.add(avatarTypeID * 4), 4),
               'type-vector entry 0x15 unreadable at arm time');
  var avatar = begin.add(avatarTypeID * 4).readPointer();
  requireValue(!avatar.isNull(), 'type-vector entry 0x15 is null at arm time');
  var result = dumpAvatar(avatar, null);
  result.source = 'immediate-type-table';
  return result;
}

try {
  validateBuild();
  emit('armed', {expected_path: expectedPath, pointer_size: Process.pointerSize,
                 pe_image_size: expectedImageSize,
                 frida_module_span: ros.size,
                 avatar_type_id: avatarTypeID,
                 property_stride: 0x50, max_property_count: maxPropertyCount});

  Interceptor.attach(B.add(0x10a1a0), {
    onEnter: function () {
      try {
        var typeID = this.context.esp.add(8).readU16();
        if (typeID !== avatarTypeID) return;
        var entityID = this.context.esp.add(4).readU32();
        var tid = this.threadId;
        var token = {entityID: entityID, typeID: typeID};
        if (!pending[tid]) pending[tid] = [];
        pending[tid].push(token);
        this.avatarToken = token;
        emit('avatar-on-base-player-create',
             {thread_id: tid, entity_id: entityID, entity_type_id: typeID});
      } catch (e) {
        emit('hook-error', {where: 'onBasePlayerCreate', error: '' + e});
      }
    },
    onLeave: function () {
      if (!this.avatarToken) return;
      var stack = pending[this.threadId];
      if (stack && stack.length) stack.pop();
      if (!stack || stack.length === 0) delete pending[this.threadId];
    }
  });

  Interceptor.attach(B.add(0x14e4d0), {
    onEnter: function () {
      var stack = pending[this.threadId];
      if (!stack || stack.length === 0) return;
      var token = stack[stack.length - 1];
      try {
        if (propertyOrderDumped) return;
        var entityID = this.context.esp.add(4).readU32();
        requireValue(entityID === token.entityID,
                     'newEntity ID does not match onBasePlayerCreate ID');
        var key = '' + entityID;
        if (dumpedEntityIDs[key]) return;
        var result = dumpAvatar(this.context.ecx, entityID);
        dumpedEntityIDs[key] = true;
        propertyOrderDumped = true;
        result.source = 'onBasePlayerCreate/newEntity';
        emit('avatar-property-order', result);
      } catch (e) {
        emit('avatar-vector-guard-failed',
             {thread_id: this.threadId, entity_id: token.entityID,
              error: '' + e});
      }
    }
  });

  try {
    var immediate = immediateAvatarSnapshot();
    propertyOrderDumped = true;
    emit('avatar-property-order', immediate);
  } catch (e) {
    emit('avatar-immediate-snapshot-unavailable', {error: '' + e});
  }
} catch (e) {
  emit('guard-failed', {expected_path: expectedPath,
                        pointer_size: Process.pointerSize, error: '' + e});
}
""".replace("__EXPECTED_PATH__", json.dumps(EXPECTED_EXE))
    script_source = script_source.replace("__EXPECTED_SHA256__",
                                          EXPECTED_SHA256)

    stream = open(log_path, "w", encoding="utf-8")
    stream.write(json.dumps({
        "kind": "host-guard-passed",
        "pid": pid,
        "expected_path": EXPECTED_EXE,
        "exe_sha256": actual_sha256,
        "wall_time": time.time(),
    }, sort_keys=True) + "\n")
    stream.flush()

    def write_row(row):
        row.setdefault("wall_time", time.time())
        stream.write(json.dumps(row, sort_keys=True) + "\n")
        stream.flush()

    def on_message(message, data):
        payload = message.get("payload")
        if isinstance(payload, dict):
            if payload.get("kind") == "avatar-property-order":
                payload["properties_sha256"] = ordered_hash(
                    payload["properties"], "ordinal")
                payload["base_and_client_sha256"] = ordered_hash(
                    payload["base_and_client"], "base_ordinal")
                payload["hash_format"] = "ordinal\\tname\\tflags_u32_hex\\n"
            write_row(payload)
            if payload.get("kind") in (
                    "avatar-property-order", "avatar-vector-guard-failed",
                    "guard-failed"):
                done.set()
        else:
            write_row({"kind": "frida-message", "message": message})

    def on_detached(reason, crash):
        write_row({"kind": "detached", "reason": reason,
                   "crash": repr(crash)})
        done.set()

    session = None
    try:
        session = frida.attach(pid)
        session.on("detached", on_detached)
        script = session.create_script(script_source)
        script.on("message", on_message)
        script.load()
        done.wait(seconds)
        if not done.is_set():
            write_row({"kind": "timeout", "seconds": seconds})
    finally:
        if session is not None:
            try:
                session.detach()
            except Exception:
                pass
        stream.close()
    print(log_path)


if __name__ == "__main__":
    main()
