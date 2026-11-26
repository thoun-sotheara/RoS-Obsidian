#!/usr/bin/env python3
"""Bounded read-only OLD Avatar stage-4 stream/deserializer diagnostic.

Attach this probe before createBasePlayer(type 0x15). It observes only the
exact 32-bit OLD ros.exe and records the stream-mode decision inside native
EntityType construction plus per-property DataDescription callbacks. It never
calls client functions and never writes packet, stream, entity, or Python state.
"""
from __future__ import print_function

import ctypes
import hashlib
import json
import os
import struct
import sys
import threading
import time

import frida


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir,
                                    os.pardir))
EXPECTED_EXE = os.path.normcase(os.path.normpath(
    os.path.join(ROOT, "ros", "ros.exe")))
EXPECTED_SHA256 = (
    "184962db92cecdbf1afb78c97d2f7d8c3b6959c7b6bffe2e782795ae1fe81d89"
)
EXPECTED_IMAGE_SIZE = 0x038AA000
LOG_DIR = os.path.join(ROOT, "tools", "servers", "logs")
DEFAULT_SECONDS = 90
MAX_SECONDS = 300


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
        raise RuntimeError("expected executable has no DOS header")
    pe_offset = struct.unpack_from("<I", header, 0x3C)[0]
    if pe_offset < 0x40 or pe_offset + 0x60 > len(header):
        raise RuntimeError("expected executable has invalid PE offset")
    if header[pe_offset:pe_offset + 4] != b"PE\0\0":
        raise RuntimeError("expected executable has no PE signature")
    machine = struct.unpack_from("<H", header, pe_offset + 4)[0]
    optional = pe_offset + 0x18
    magic = struct.unpack_from("<H", header, optional)[0]
    image_size = struct.unpack_from("<I", header, optional + 0x38)[0]
    return machine, magic, image_size


def query_process_image(pid):
    if os.name != "nt":
        raise RuntimeError("this OLD-client guard requires Windows")
    kernel32 = ctypes.windll.kernel32
    kernel32.OpenProcess.argtypes = (
        ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong)
    kernel32.OpenProcess.restype = ctypes.c_void_p
    kernel32.QueryFullProcessImageNameW.argtypes = (
        ctypes.c_void_p, ctypes.c_ulong, ctypes.c_wchar_p,
        ctypes.POINTER(ctypes.c_ulong))
    kernel32.QueryFullProcessImageNameW.restype = ctypes.c_int
    kernel32.CloseHandle.argtypes = (ctypes.c_void_p,)
    kernel32.CloseHandle.restype = ctypes.c_int
    process = kernel32.OpenProcess(0x1000, False, pid)
    if not process:
        raise ctypes.WinError()
    try:
        size = ctypes.c_ulong(32768)
        buffer = ctypes.create_unicode_buffer(size.value)
        if not kernel32.QueryFullProcessImageNameW(
                process, 0, buffer, ctypes.byref(size)):
            raise ctypes.WinError()
        return os.path.normcase(os.path.normpath(buffer.value))
    finally:
        kernel32.CloseHandle(process)


def build_script():
    source = r"""
var expectedPath = __EXPECTED_PATH__;
var expectedSha256 = '__EXPECTED_SHA256__';
var expectedImageSize = __EXPECTED_IMAGE_SIZE__;
var avatarTypeID = 0x15;
var maxEvents = 1400;
var maxDescriptorCallbacks = 192;
var maxDefaultProperties = 600;
var propertyStride = 0x50;
var maxPropertyCount = 2048;
var maxNameLength = 160;
var mainModule = Process.enumerateModules()[0];
var ros = Process.findModuleByName('ros.exe');
var B = ros ? ros.base : ptr(0);
var eventCount = 0;
var descriptorCount = 0;
var limitEmitted = false;
var baseFrames = {};
var entityFrames = {};
var streamFrames = {};
var defaultFrames = {};
var remainingHooks = {};
var lastNaturalRemaining = {};
var trackedStreams = {};
var acceptedAvatar = false;
var descriptorLimitEmitted = false;
var defaultPropertyCount = 0;
var defaultLimitEmitted = false;

function normalPath(value) {
  return (value || '').replace(/\\/g, '/').toLowerCase();
}

function hex32(value) {
  return '0x' + ('00000000' + ((value >>> 0).toString(16))).slice(-8);
}

function emit(kind, data) {
  if (eventCount >= maxEvents) {
    if (!limitEmitted) {
      limitEmitted = true;
      send({kind: 'event-limit', pid: Process.id, limit: maxEvents});
    }
    return false;
  }
  eventCount++;
  data = data || {};
  data.kind = kind;
  data.event_index = eventCount;
  data.pid = Process.id;
  data.module = ros ? ros.name : null;
  data.path = ros ? ros.path : null;
  data.base = ros ? B.toString() : null;
  data.exe_sha256 = expectedSha256;
  send(data);
  return true;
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

function executableAddress(address) {
  try {
    var range = Process.findRangeByAddress(address);
    return !!range && range.protection.indexOf('x') >= 0;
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
  requireValue(readableSpan(address, 0x18), label + ' string unreadable');
  var length = address.add(0x10).readU32();
  var capacity = address.add(0x14).readU32();
  requireValue(length > 0 && length <= maxNameLength,
               label + ' invalid length ' + length);
  requireValue(capacity >= length && capacity <= 0x100000,
               label + ' invalid capacity ' + capacity);
  if (capacity < 0x10) {
    requireValue(length <= 0x0f, label + ' invalid SSO length');
  }
  var data = capacity >= 0x10 ? address.readPointer() : address;
  requireValue(!data.isNull() && readableSpan(data, length),
               label + ' bytes unreadable');
  var raw = new Uint8Array(data.readByteArray(length));
  var value = '';
  for (var i = 0; i < raw.length; i++) {
    requireValue(raw[i] < 0x80, label + ' is not ASCII');
    value += String.fromCharCode(raw[i]);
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
  requireValue(matchBytes(B.add(0x14df70),
                          [0x55, 0x8b, 0xec, 0x6a, 0xff, 0x68]),
               'stream-mode function signature mismatch');
  requireValue(matchBytes(B.add(0x14df9d),
                          [0x8b, 0x75, 0x08, 0x8b, 0xce, 0x8b, 0x06,
                           0xff, 0x50, 0x08, 0x85, 0xc0, 0x75, 0x24]),
               'stream-mode decision signature mismatch');
  requireValue(matchBytes(B.add(0x14dfab),
                          [0x51, 0x8b, 0xc4, 0x8b, 0xcb, 0xc7, 0x00,
                           0x00, 0x00, 0x00, 0x00]),
               'empty/default branch signature mismatch');
  requireValue(matchBytes(B.add(0x14dfcf),
                          [0xe8, 0x1c, 0x0e, 0xd6, 0x00, 0x8b, 0x55,
                           0x0c, 0x89, 0x45, 0xec, 0x83, 0xfa, 0x02]),
               'nonempty branch signature mismatch');
  requireValue(matchBytes(B.add(0x14e290),
                          [0x55, 0x8b, 0xec, 0x6a, 0xff, 0x68]),
               'empty/default initializer signature mismatch');
  requireValue(matchBytes(B.add(0x14e2f0),
                          [0x53, 0x8b, 0xcf, 0xe8, 0x18, 0x56, 0x01,
                           0x00, 0x8b, 0xd8]),
               'default property loop signature mismatch');
  requireValue(matchBytes(B.add(0x164180),
                          [0x55, 0x8b, 0xec, 0x6a, 0xff, 0x68]),
               'descriptor callback signature mismatch');
  requireValue(matchBytes(B.add(0x1641a6),
                          [0x8b, 0xf9, 0x0f, 0xb6, 0x47, 0x0c,
                           0x8b, 0x75, 0x08, 0x8b, 0xce, 0x50,
                           0xff, 0x77, 0x04]),
               'descriptor/stream argument signature mismatch');
  requireValue(matchBytes(B.add(0x16f9e0), [0x8b, 0xc1, 0xc3]),
               'DataDescription::name signature mismatch');
  requireValue(matchBytes(B.add(0x16f820),
                          [0x8b, 0x41, 0x1c, 0xc1, 0xe8, 0x03,
                           0x83, 0xe0, 0x01, 0xc3]),
               'DataDescription flags signature mismatch');
  requireValue(matchBytes(B.add(0x16fc50),
                          [0x55, 0x8b, 0xec, 0x83, 0xec, 0x08,
                           0x56, 0x8b, 0xf1]),
               'DataDescription default-value signature mismatch');
}

function validateAvatarType(entityType) {
  var beginSlot = B.add(0x20e9f2c);
  var endSlot = B.add(0x20e9f30);
  requireValue(readableSpan(beginSlot, 8), 'type-vector globals unreadable');
  var begin = beginSlot.readPointer();
  var end = endSlot.readPointer();
  requireValue(!begin.isNull() && !end.isNull(), 'type vector is null');
  var used = end.toUInt32() - begin.toUInt32();
  requireValue(used >= (avatarTypeID + 1) * 4 && (used & 3) === 0,
               'invalid type-vector span');
  requireValue(readableSpan(begin, used), 'type vector unreadable');
  var avatar = begin.add(avatarTypeID * 4).readPointer();
  requireValue(!avatar.isNull() && avatar.equals(entityType),
               'EntityType is not runtime type 0x15');
  requireValue(readableSpan(entityType, 0x17c), 'Avatar EntityType unreadable');
  requireValue(readIdentifierString32(entityType.add(0x160),
                                      'EntityType name') === 'Avatar',
               'runtime type 0x15 is not Avatar');

  var propertyBegin = entityType.add(0x54).readPointer();
  var propertyEnd = entityType.add(0x58).readPointer();
  var propertyCapacity = entityType.add(0x5c).readPointer();
  requireValue(!propertyBegin.isNull() && !propertyEnd.isNull() &&
               !propertyCapacity.isNull(), 'property vector is null');
  var propertyBytes = propertyEnd.toUInt32() - propertyBegin.toUInt32();
  requireValue(propertyBytes > 0 && propertyBytes % propertyStride === 0,
               'property vector is not 0x50-stride');
  var propertyCount = propertyBytes / propertyStride;
  requireValue(propertyCount <= maxPropertyCount,
               'property count exceeds bound: ' + propertyCount);
  requireValue(propertyCapacity.compare(propertyEnd) >= 0,
               'property capacity precedes end');
  requireValue(readableSpan(propertyBegin, propertyBytes),
               'property records unreadable');
  return {begin: propertyBegin, end: propertyEnd,
          capacity: propertyCapacity, count: propertyCount};
}

function pushFrame(table, tid, value) {
  if (!table[tid]) table[tid] = [];
  table[tid].push(value);
}

function topFrame(table, tid) {
  var rows = table[tid];
  return rows && rows.length ? rows[rows.length - 1] : null;
}

function popFrame(table, tid, expected) {
  var rows = table[tid];
  if (!rows || !rows.length) return;
  if (!expected || rows[rows.length - 1] === expected) rows.pop();
  if (!rows.length) delete table[tid];
}

function streamWords(stream) {
  var rows = [];
  if (!readableSpan(stream, 0x28)) return rows;
  for (var off = 0; off <= 0x24; off += 4) {
    rows.push({offset: off, offset_hex: hex32(off),
               value: stream.add(off).readU32(),
               value_hex: hex32(stream.add(off).readU32())});
  }
  return rows;
}

function deriveRemainingModel(stream, expected) {
  var words = streamWords(stream);
  var candidates = [];
  var i;
  for (i = 1; i < words.length; i++) {
    if (words[i].value === expected) {
      candidates.push({kind: 'u32', offset: words[i].offset});
    }
  }
  for (i = 1; i < words.length; i++) {
    var current = words[i].value;
    if (current < 0x10000) continue;
    for (var j = 1; j < words.length; j++) {
      if (i === j) continue;
      var end = words[j].value;
      if (end >= current && end - current === expected) {
        candidates.push({kind: 'pointer-delta',
                         current_offset: words[i].offset,
                         end_offset: words[j].offset});
      }
    }
  }
  return {status: candidates.length === 1 ? 'unique' :
                  (candidates.length ? 'ambiguous' : 'unavailable'),
          expected: expected, candidates: candidates, words: words,
          model: candidates.length === 1 ? candidates[0] : null};
}

function readDerivedRemaining(stream, model) {
  try {
    if (!model) return null;
    if (model.kind === 'u32') return stream.add(model.offset).readU32();
    if (model.kind === 'pointer-delta') {
      var current = stream.add(model.current_offset).readU32();
      var end = stream.add(model.end_offset).readU32();
      if (end < current) return null;
      return end - current;
    }
  } catch (e) {}
  return null;
}

function installNaturalRemainingHook(stream) {
  try {
    requireValue(readableSpan(stream, 4), 'stream vtable unreadable');
    var vtable = stream.readPointer();
    requireValue(!vtable.isNull() && readableSpan(vtable, 12),
                 'stream vtable slots unreadable');
    var getter = vtable.add(8).readPointer();
    requireValue(!getter.isNull() && executableAddress(getter),
                 'stream remaining getter is not executable');
    trackedStreams[stream.toString()] = true;
    var key = getter.toString();
    if (remainingHooks[key]) return getter;
    remainingHooks[key] = Interceptor.attach(getter, {
      onEnter: function () {
        this.stream = this.context.ecx;
        this.tracked = !!this.stream && !this.stream.isNull() &&
                       !!trackedStreams[this.stream.toString()];
      },
      onLeave: function (retval) {
        if (!this.tracked) return;
        var streamKey = this.stream.toString();
        var value = retval.toUInt32();
        lastNaturalRemaining[streamKey] = {
          value: value, thread_id: this.threadId,
          observation_index: eventCount + 1
        };
      }
    });
    return getter;
  } catch (e) {
    emit('remaining-hook-unavailable', {error: '' + e,
                                        stream: stream.toString()});
    return null;
  }
}

function descriptorRow(frame, descriptor) {
  requireValue(!descriptor.isNull() && readableSpan(descriptor, propertyStride),
               'descriptor record unreadable');
  var beginValue = frame.properties.begin.toUInt32();
  var descriptorValue = descriptor.toUInt32();
  var endValue = frame.properties.end.toUInt32();
  requireValue(descriptorValue >= beginValue && descriptorValue < endValue,
               'descriptor is outside Avatar property vector');
  var delta = descriptorValue - beginValue;
  requireValue(delta % propertyStride === 0,
               'descriptor is not aligned to property stride');
  var ordinal = delta / propertyStride;
  requireValue(ordinal < frame.properties.count,
               'descriptor ordinal exceeds property count');
  var name = readIdentifierString32(descriptor,
                                    'DataDescription[' + ordinal + ']');
  var flags = descriptor.add(0x1c).readU32();
  var domains = {0: 'CELL_PRIVATE', 1: 'CELL_PUBLIC',
                 3: 'OTHER_CLIENTS', 4: 'OWN_CLIENT',
                 5: 'CELL_PUBLIC_AND_OWN', 7: 'ALL_CLIENTS',
                 8: 'BASE', 12: 'BASE_AND_CLIENT'};
  var domain = flags & 0x0f;
  return {descriptor: descriptor.toString(), ordinal: ordinal,
          name: name, flags: flags, flags_hex: hex32(flags),
          distribution: Object.prototype.hasOwnProperty.call(domains, domain) ?
                        domains[domain] : 'UNKNOWN_' + domain};
}

try {
  validateBuild();
  emit('armed', {expected_path: expectedPath,
                 pointer_size: Process.pointerSize,
                 pe_image_size: expectedImageSize,
                 avatar_type_id: avatarTypeID,
                 max_events: maxEvents,
                 max_descriptor_callbacks: maxDescriptorCallbacks});

  Interceptor.attach(B.add(0x10a1a0), {
    onEnter: function () {
      try {
        var typeID = this.context.esp.add(8).readU16();
        if (typeID !== avatarTypeID || acceptedAvatar) return;
        var token = {entity_id: this.context.esp.add(4).readU32(),
                     entity_type_id: typeID, thread_id: this.threadId};
        acceptedAvatar = true;
        pushFrame(baseFrames, this.threadId, token);
        this.token = token;
        emit('avatar-on-base-player-create', token);
      } catch (e) {
        emit('hook-error', {where: 'onBasePlayerCreate', error: '' + e});
      }
    },
    onLeave: function () {
      if (this.token) popFrame(baseFrames, this.threadId, this.token);
    }
  });

  Interceptor.attach(B.add(0x14e4d0), {
    onEnter: function () {
      var token = topFrame(baseFrames, this.threadId);
      if (!token) return;
      try {
        var entityID = this.context.esp.add(4).readU32();
        requireValue(entityID === token.entity_id,
                     'newEntity entity ID does not match base-create token');
        var frame = {entity_id: entityID, thread_id: this.threadId,
                     entity_type: this.context.ecx,
                     properties: validateAvatarType(this.context.ecx)};
        pushFrame(entityFrames, this.threadId, frame);
        this.frame = frame;
        emit('avatar-new-entity-enter', {
          thread_id: frame.thread_id, entity_id: frame.entity_id,
          entity_type: frame.entity_type.toString(),
          property_count: frame.properties.count
        });
      } catch (e) {
        emit('hook-error', {where: 'EntityType::newEntity', error: '' + e});
      }
    },
    onLeave: function (retval) {
      if (!this.frame) return;
      emit('avatar-new-entity-leave', {
        thread_id: this.threadId, entity_id: this.frame.entity_id,
        result: retval.toString()
      });
      popFrame(entityFrames, this.threadId, this.frame);
      emit('probe-complete', {entity_id: this.frame.entity_id,
                              descriptor_callbacks: descriptorCount});
    }
  });

  Interceptor.attach(B.add(0x14df70), {
    onEnter: function () {
      var entity = topFrame(entityFrames, this.threadId);
      if (!entity) return;
      try {
        var stream = this.context.esp.add(4).readPointer();
        var mode = this.context.esp.add(8).readU32();
        requireValue(!stream.isNull() && readableSpan(stream, 4),
                     'entry stream pointer unreadable');
        var frame = {entity: entity, stream: stream, mode: mode,
                     thread_id: this.threadId, branch: null,
                     remaining_model: null};
        installNaturalRemainingHook(stream);
        pushFrame(streamFrames, this.threadId, frame);
        this.frame = frame;
        emit('stream-mode-enter', {
          thread_id: this.threadId, entity_id: entity.entity_id,
          entity_type: entity.entity_type.toString(),
          stream: stream.toString(), mode: mode,
          stream_words: streamWords(stream)
        });
      } catch (e) {
        emit('hook-error', {where: 'stream-mode-entry', error: '' + e});
      }
    },
    onLeave: function (retval) {
      if (!this.frame) return;
      var natural = lastNaturalRemaining[this.frame.stream.toString()] || null;
      emit('stream-mode-leave', {
        thread_id: this.threadId,
        entity_id: this.frame.entity.entity_id,
        stream: this.frame.stream.toString(), mode: this.frame.mode,
        branch: this.frame.branch, result: retval.toString(),
        last_natural_remaining: natural,
        derived_remaining: readDerivedRemaining(
            this.frame.stream, this.frame.remaining_model),
        stream_words: streamWords(this.frame.stream)
      });
      popFrame(streamFrames, this.threadId, this.frame);
      delete trackedStreams[this.frame.stream.toString()];
    }
  });

  Interceptor.attach(B.add(0x14dfab), {
    onEnter: function () {
      var frame = topFrame(streamFrames, this.threadId);
      if (!frame || frame.branch) return;
      frame.branch = 'empty-default';
      emit('stream-branch-empty-default', {
        thread_id: this.threadId, entity_id: frame.entity.entity_id,
        stream: frame.stream.toString(), mode: frame.mode,
        remaining_from_branch: this.context.eax.toUInt32()
      });
    }
  });

  Interceptor.attach(B.add(0x14dfcf), {
    onEnter: function () {
      var frame = topFrame(streamFrames, this.threadId);
      if (!frame || frame.branch) return;
      var remaining = this.context.eax.toUInt32();
      var derived = deriveRemainingModel(frame.stream, remaining);
      frame.branch = 'nonempty';
      frame.remaining_model = derived.model;
      emit('stream-branch-nonempty', {
        thread_id: this.threadId, entity_id: frame.entity.entity_id,
        stream: frame.stream.toString(), mode: frame.mode,
        remaining_from_branch: remaining,
        remaining_model_status: derived.status,
        remaining_model_candidates: derived.candidates,
        stream_words: derived.words
      });
    }
  });

  Interceptor.attach(B.add(0x14e290), {
    onEnter: function () {
      var streamFrame = topFrame(streamFrames, this.threadId);
      if (!streamFrame || streamFrame.branch !== 'empty-default') return;
      var frame = {stream: streamFrame, thread_id: this.threadId,
                   current: null};
      pushFrame(defaultFrames, this.threadId, frame);
      this.frame = frame;
      emit('default-initializer-enter', {
        thread_id: this.threadId,
        entity_id: streamFrame.entity.entity_id,
        property_count: streamFrame.entity.properties.count
      });
    },
    onLeave: function (retval) {
      if (!this.frame) return;
      emit('default-initializer-leave', {
        thread_id: this.threadId,
        entity_id: this.frame.stream.entity.entity_id,
        result: retval.toString(),
        default_properties_seen: defaultPropertyCount
      });
      popFrame(defaultFrames, this.threadId, this.frame);
    }
  });

  Interceptor.attach(B.add(0x14e2f8), {
    onEnter: function () {
      var frame = topFrame(defaultFrames, this.threadId);
      if (!frame) return;
      if (defaultPropertyCount >= maxDefaultProperties) {
        if (!defaultLimitEmitted) {
          defaultLimitEmitted = true;
          emit('default-property-limit', {
            limit: maxDefaultProperties,
            entity_id: frame.stream.entity.entity_id
          });
        }
        return;
      }
      defaultPropertyCount++;
      try {
        var descriptor = this.context.eax;
        var row = descriptorRow(frame.stream.entity, descriptor);
        frame.current = row;
        emit('default-property-loop', {
          default_index: defaultPropertyCount,
          thread_id: this.threadId,
          entity_id: frame.stream.entity.entity_id,
          descriptor: row.descriptor,
          ordinal: row.ordinal,
          name: row.name,
          flags: row.flags,
          flags_hex: row.flags_hex,
          distribution: row.distribution
        });
      } catch (e) {
        emit('default-property-guard-failed', {
          default_index: defaultPropertyCount,
          thread_id: this.threadId,
          entity_id: frame.stream.entity.entity_id,
          error: '' + e
        });
      }
    }
  });

  Interceptor.attach(B.add(0x16fc50), {
    onEnter: function () {
      var frame = topFrame(defaultFrames, this.threadId);
      if (!frame) return;
      try {
        var row = descriptorRow(frame.stream.entity, this.context.ecx);
        this.row = row;
        this.frame = frame;
        emit('default-value-enter', {
          default_index: defaultPropertyCount,
          thread_id: this.threadId,
          entity_id: frame.stream.entity.entity_id,
          descriptor: row.descriptor,
          ordinal: row.ordinal,
          name: row.name,
          flags: row.flags,
          flags_hex: row.flags_hex,
          distribution: row.distribution
        });
      } catch (e) {
        emit('default-value-guard-failed', {
          default_index: defaultPropertyCount,
          thread_id: this.threadId,
          entity_id: frame.stream.entity.entity_id,
          error: '' + e
        });
      }
    },
    onLeave: function (retval) {
      if (!this.row || !this.frame) return;
      emit('default-value-leave', {
        default_index: defaultPropertyCount,
        thread_id: this.threadId,
        entity_id: this.frame.stream.entity.entity_id,
        descriptor: this.row.descriptor,
        ordinal: this.row.ordinal,
        name: this.row.name,
        flags: this.row.flags,
        flags_hex: this.row.flags_hex,
        distribution: this.row.distribution,
        result_holder: retval.toString()
      });
    }
  });

  Interceptor.attach(B.add(0x164180), {
    onEnter: function () {
      var frame = topFrame(streamFrames, this.threadId);
      if (!frame || frame.branch !== 'nonempty') return;
      if (descriptorCount >= maxDescriptorCallbacks) {
        if (!descriptorLimitEmitted) {
          descriptorLimitEmitted = true;
          emit('descriptor-limit', {limit: maxDescriptorCallbacks,
                                    entity_id: frame.entity.entity_id});
        }
        return;
      }
      descriptorCount++;
      try {
        var callbackObject = this.context.ecx;
        var descriptor = this.context.esp.add(4).readPointer();
        requireValue(!callbackObject.isNull() &&
                     readableSpan(callbackObject, 0x10),
                     'descriptor callback object unreadable');
        var callbackStream = callbackObject.add(4).readPointer();
        requireValue(callbackStream.equals(frame.stream),
                     'callback stream does not match active stream');
        var row = descriptorRow(frame.entity, descriptor);
        row.callback_index = descriptorCount;
        row.thread_id = this.threadId;
        row.entity_id = frame.entity.entity_id;
        row.stream = callbackStream.toString();
        row.mode = frame.mode;
        row.remaining_before = readDerivedRemaining(
            callbackStream, frame.remaining_model);
        row.stream_words_before = streamWords(callbackStream);
        this.row = row;
        this.stream = callbackStream;
        this.remainingModel = frame.remaining_model;
        emit('descriptor-enter', row);
      } catch (e) {
        emit('descriptor-guard-failed', {
          callback_index: descriptorCount, thread_id: this.threadId,
          entity_id: frame.entity.entity_id, error: '' + e
        });
      }
    },
    onLeave: function (retval) {
      if (!this.row) return;
      var after = readDerivedRemaining(this.stream, this.remainingModel);
      emit('descriptor-leave', {
        callback_index: this.row.callback_index,
        thread_id: this.threadId, entity_id: this.row.entity_id,
        descriptor: this.row.descriptor, ordinal: this.row.ordinal,
        name: this.row.name, flags: this.row.flags,
        flags_hex: this.row.flags_hex,
        distribution: this.row.distribution,
        stream: this.stream.toString(), mode: this.row.mode,
        remaining_before: this.row.remaining_before,
        remaining_after: after,
        remaining_monotonic: this.row.remaining_before === null ||
                             after === null ? null :
                             after <= this.row.remaining_before,
        result: retval.toUInt32(),
        stream_words_after: streamWords(this.stream)
      });
    }
  });
} catch (e) {
  emit('guard-failed', {expected_path: expectedPath,
                        pointer_size: Process.pointerSize,
                        error: '' + e});
}
"""
    source = source.replace("__EXPECTED_PATH__", json.dumps(EXPECTED_EXE))
    source = source.replace("__EXPECTED_SHA256__", EXPECTED_SHA256)
    source = source.replace("__EXPECTED_IMAGE_SIZE__",
                            "0x%08x" % EXPECTED_IMAGE_SIZE)
    return source


def main():
    if len(sys.argv) < 2:
        raise SystemExit(
            "usage: probe_old_avatar_stage4_stream_branch.py PID [seconds]")
    pid = int(sys.argv[1])
    seconds = int(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_SECONDS
    if pid <= 0 or seconds <= 0 or seconds > MAX_SECONDS:
        raise SystemExit("PID must be positive; seconds must be 1..%d" %
                         MAX_SECONDS)

    actual_image = query_process_image(pid)
    if actual_image != EXPECTED_EXE:
        raise SystemExit(
            "OLD process path guard failed: expected %r, got %r" %
            (EXPECTED_EXE, actual_image))
    actual_sha256 = sha256_file(EXPECTED_EXE)
    if actual_sha256 != EXPECTED_SHA256:
        raise SystemExit(
            "OLD ros.exe SHA-256 guard failed: expected %s, got %s" %
            (EXPECTED_SHA256, actual_sha256))
    machine, magic, image_size = pe_identity(EXPECTED_EXE)
    if (machine, magic, image_size) != (
            0x014C, 0x010B, EXPECTED_IMAGE_SIZE):
        raise SystemExit(
            "OLD PE guard failed: machine=0x%x magic=0x%x image=0x%x" %
            (machine, magic, image_size))

    os.makedirs(LOG_DIR, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    log_path = os.path.join(
        LOG_DIR, "OLD_AVATAR_STAGE4_STREAM_BRANCH_%d_%s.jsonl" %
        (pid, stamp))
    done = threading.Event()
    output = open(log_path, "w", encoding="utf-8")

    def write_row(row):
        row.setdefault("wall_time", time.time())
        output.write(json.dumps(row, sort_keys=True) + "\n")
        output.flush()

    write_row({
        "kind": "host-guard-passed",
        "pid": pid,
        "process_path": actual_image,
        "exe_sha256": actual_sha256,
        "pe_machine": machine,
        "pe_magic": magic,
        "pe_image_size": image_size,
        "timeout_seconds": seconds,
    })

    def on_message(message, data):
        payload = message.get("payload")
        if isinstance(payload, dict):
            write_row(payload)
            if payload.get("kind") in (
                    "probe-complete", "guard-failed", "event-limit"):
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
        script = session.create_script(build_script())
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
        output.close()
    print(log_path)


if __name__ == "__main__":
    main()
