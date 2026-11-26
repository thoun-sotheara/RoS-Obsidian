#!/usr/bin/env python3
"""Read-only OLD Avatar owner-cell DataType schema snapshot.

The probe performs one immediate memory read. It installs no hooks, invokes no
target functions, and writes no target memory. Output is committed only after
the exact native property order and owner-visible subset validate host-side.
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
EXPECTED_PROPERTY_COUNT = 533
EXPECTED_PROPERTY_HASH = (
    "89da23899833b2f6612e9b326d1333172de4e8399c63900c187bbc4e2d916ab5"
)
EXPECTED_OWNER_COUNT = 161
EXPECTED_OWNER_HASH = (
    "1d2a7bf0503f61d04486190f17f6c7f238993bed3c682f4d035bfa9346f9ca75"
)
EXPECTED_DISTRIBUTIONS = {
    "OWN_CLIENT": 49,
    "CELL_PUBLIC_AND_OWN": 10,
    "ALL_CLIENTS": 102,
}
OUTPUT_DIR = os.path.join(ROOT, "progress")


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
        raise RuntimeError("expected executable has an invalid PE offset")
    if header[pe_offset:pe_offset + 4] != b"PE\0\0":
        raise RuntimeError("expected executable has no PE signature")
    machine = struct.unpack_from("<H", header, pe_offset + 4)[0]
    optional = pe_offset + 0x18
    magic = struct.unpack_from("<H", header, optional)[0]
    image_size = struct.unpack_from("<I", header, optional + 0x38)[0]
    return machine, magic, image_size


def query_process_image(pid):
    if os.name != "nt":
        raise RuntimeError("the OLD-client process guard requires Windows")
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


def ordered_hash(rows):
    canonical = "".join(
        "%d\t%s\t%08x\n" % (
            int(row["ordinal"]), row["name"],
            int(row["flags"]) & 0xFFFFFFFF)
        for row in rows
    ).encode("ascii")
    return hashlib.sha256(canonical).hexdigest()


def validate_result(result):
    properties = result.get("properties")
    roots = result.get("roots")
    nodes = result.get("nodes")
    if not isinstance(properties, list) or not isinstance(roots, list):
        raise RuntimeError("probe result is missing property/root arrays")
    if not isinstance(nodes, dict):
        raise RuntimeError("probe result is missing the DataType node map")
    if result.get("property_count") != EXPECTED_PROPERTY_COUNT:
        raise RuntimeError("native property_count is not 533")
    if len(properties) != EXPECTED_PROPERTY_COUNT:
        raise RuntimeError("property array length is not 533")
    if [row.get("ordinal") for row in properties] != list(
            range(EXPECTED_PROPERTY_COUNT)):
        raise RuntimeError("property ordinals are not contiguous")

    property_hash = ordered_hash(properties)
    if property_hash != EXPECTED_PROPERTY_HASH:
        raise RuntimeError(
            "full property-order hash mismatch: %s" % property_hash)

    expected_roots = [
        row for row in properties
        if (int(row["flags"]) & 0x04) != 0
        and (int(row["flags"]) & 0x08) == 0
    ]
    if result.get("owner_count") != EXPECTED_OWNER_COUNT:
        raise RuntimeError("native owner_count is not 161")
    if len(roots) != EXPECTED_OWNER_COUNT:
        raise RuntimeError("owner root array length is not 161")
    root_projection = [
        (row.get("ordinal"), row.get("name"), row.get("flags"),
         row.get("data_type")) for row in roots
    ]
    expected_projection = [
        (row.get("ordinal"), row.get("name"), row.get("flags"),
         row.get("data_type")) for row in expected_roots
    ]
    if root_projection != expected_projection:
        raise RuntimeError("owner roots do not equal the filtered native table")
    if [row.get("owner_ordinal") for row in roots] != list(
            range(EXPECTED_OWNER_COUNT)):
        raise RuntimeError("owner ordinals are not contiguous")

    owner_hash = ordered_hash(roots)
    if owner_hash != EXPECTED_OWNER_HASH:
        raise RuntimeError("owner-order hash mismatch: %s" % owner_hash)

    distribution_counts = {}
    for row in roots:
        name = row.get("distribution")
        distribution_counts[name] = distribution_counts.get(name, 0) + 1
    if distribution_counts != EXPECTED_DISTRIBUTIONS:
        raise RuntimeError(
            "owner distribution counts mismatch: %r" % distribution_counts)

    for root in roots:
        if root.get("data_type") not in nodes:
            raise RuntimeError(
                "root %s references an absent DataType node" % root.get("name"))
    for key, node in nodes.items():
        if node.get("ptr") != key:
            raise RuntimeError("DataType node key/pointer mismatch at %s" % key)
        kind = node.get("kind")
        if kind == "array":
            child = node.get("element")
            if not child or child not in nodes:
                raise RuntimeError("array %s has an absent element node" % key)
            if not isinstance(node.get("fixed_size"), int):
                raise RuntimeError("array %s has no integer fixed_size" % key)
        elif kind == "fixed_dict":
            fields = node.get("fields")
            if not isinstance(fields, list):
                raise RuntimeError("fixed dict %s has no field array" % key)
            if node.get("field_count") != len(fields):
                raise RuntimeError("fixed dict %s field count mismatch" % key)
            if [field.get("ordinal") for field in fields] != list(
                    range(len(fields))):
                raise RuntimeError("fixed dict %s field ordinals are invalid" % key)
            for field in fields:
                if field.get("type") not in nodes:
                    raise RuntimeError(
                        "fixed dict %s field %s has an absent child node" %
                        (key, field.get("name")))
        elif kind != "leaf":
            raise RuntimeError("DataType node %s has unknown kind %r" %
                               (key, kind))

    return {
        "full_order_sha256": property_hash,
        "owner_order_sha256": owner_hash,
        "owner_distribution_counts": distribution_counts,
        "node_count": len(nodes),
    }


def build_script():
    source = r"""
var expectedPath = __EXPECTED_PATH__;
var expectedSha256 = '__EXPECTED_SHA256__';
var expectedImageSize = __EXPECTED_IMAGE_SIZE__;
var expectedPropertyCount = __EXPECTED_PROPERTY_COUNT__;
var expectedOwnerCount = __EXPECTED_OWNER_COUNT__;
var avatarTypeID = 0x15;
var propertyStride = 0x50;
var fixedFieldStride = 0x24;
var maxNameLength = 160;
var maxRttiLength = 512;
var maxNodes = 4096;
var maxDepth = 32;
var maxFixedFields = 1024;
var mainModule = Process.enumerateModules()[0];
var ros = Process.findModuleByName('ros.exe');
var B = ros ? ros.base : ptr(0);

function normalPath(value) {
  return (value || '').replace(/\\/g, '/').toLowerCase();
}

function hex32(value) {
  return '0x' + ('00000000' + ((value >>> 0).toString(16))).slice(-8);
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

function readAsciiCString(address, maxLength, label) {
  requireValue(readableSpan(address, 1), label + ' is unreadable');
  var value = '';
  for (var i = 0; i < maxLength; i++) {
    requireValue(readableSpan(address.add(i), 1),
                 label + ' crosses unreadable memory');
    var ch = address.add(i).readU8();
    if (ch === 0) return value;
    requireValue(ch >= 0x20 && ch < 0x7f,
                 label + ' contains non-ASCII data');
    value += String.fromCharCode(ch);
  }
  throw new Error(label + ' is not terminated within ' + maxLength + ' bytes');
}

function readIdentifierString32(address, label) {
  requireValue(readableSpan(address, 0x18), label + ' string is unreadable');
  var length = address.add(0x10).readU32();
  var capacity = address.add(0x14).readU32();
  requireValue(length > 0 && length <= maxNameLength,
               label + ' has invalid length ' + length);
  requireValue(capacity >= length && capacity <= 0x100000,
               label + ' has invalid capacity ' + capacity);
  if (capacity < 0x10) {
    requireValue(length <= 0x0f, label + ' has invalid SSO length');
  }
  var data = capacity >= 0x10 ? address.readPointer() : address;
  requireValue(!data.isNull() && readableSpan(data, length),
               label + ' bytes are unreadable');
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

function pointerRva(address) {
  if (address.compare(B) < 0 || address.compare(B.add(expectedImageSize)) >= 0) {
    return null;
  }
  return hex32(address.sub(B).toUInt32());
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
  requireValue(readableSpan(B, 0x1000), 'PE headers are unreadable');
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

  requireValue(matchBytes(B.add(0x163910),
                          [0x55, 0x8b, 0xec, 0x56, 0x8b, 0xf1,
                           0xb8, 0x67, 0x66, 0x66, 0x66]),
               'EntityDescription::property signature mismatch');
  requireValue(matchBytes(B.add(0x163950),
                          [0x8b, 0x51, 0x58, 0xb8, 0x67, 0x66,
                           0x66, 0x66, 0x2b, 0x51, 0x54]),
               'EntityDescription::propertyCount signature mismatch');
  requireValue(matchBytes(B.add(0x16f860),
                          [0x55, 0x8b, 0xec, 0x8b, 0x49, 0x18,
                           0x85, 0xc9, 0x74, 0x08, 0x8b, 0x01]),
               'DataDescription DataType pointer signature mismatch');
  requireValue(matchBytes(B.add(0x16f820),
                          [0x8b, 0x41, 0x1c, 0xc1, 0xe8, 0x03,
                           0x83, 0xe0, 0x01, 0xc3]),
               'DataDescription base-bit signature mismatch');
  requireValue(matchBytes(B.add(0x16f980),
                          [0x8b, 0x41, 0x1c, 0xc1, 0xe8, 0x02,
                           0x83, 0xe0, 0x01, 0xc3]),
               'DataDescription own-client-bit signature mismatch');
  requireValue(matchBytes(B.add(0x1a2d9f),
                          [0x83, 0x79, 0x18, 0x00, 0x8b, 0x56, 0x04,
                           0x8b, 0x5e, 0x08, 0x75, 0x0f]),
               'ArrayDataType fixed-size signature mismatch');
  requireValue(matchBytes(B.add(0x1aad2e),
                          [0x8b, 0x7e, 0x14, 0x3b, 0x7e, 0x18,
                           0x74, 0x74]),
               'FixedDictDataType field-vector signature mismatch');
  requireValue(matchBytes(B.add(0x1aad62),
                          [0x8b, 0x4f, 0x18, 0x56, 0x8b, 0x01,
                           0x8b, 0x40, 0x20]),
               'FixedDict field child signature mismatch');
  requireValue(matchBytes(B.add(0x1aad94),
                          [0x8b, 0x45, 0xf0, 0x83, 0xc7, 0x24]),
               'FixedDict field-stride signature mismatch');
}

function avatarType() {
  var beginSlot = B.add(0x20e9f2c);
  var endSlot = B.add(0x20e9f30);
  var capacitySlot = B.add(0x20e9f34);
  requireValue(readableSpan(beginSlot, 12), 'type-vector globals unreadable');
  var begin = beginSlot.readPointer();
  var end = endSlot.readPointer();
  var capacity = capacitySlot.readPointer();
  requireValue(!begin.isNull() && !end.isNull() && !capacity.isNull(),
               'type-vector pointer is null');
  requireValue(end.compare(begin) >= 0 && capacity.compare(end) >= 0,
               'invalid type-vector ordering');
  var used = end.sub(begin).toUInt32();
  requireValue((used & 3) === 0 && used / 4 > avatarTypeID,
               'type vector does not contain type 0x15');
  requireValue(readableSpan(begin, used), 'type-vector entries unreadable');
  var avatar = begin.add(avatarTypeID * 4).readPointer();
  requireValue(!avatar.isNull() && readableSpan(avatar, 0x17c),
               'Avatar EntityType is unreadable');
  requireValue(readIdentifierString32(avatar.add(0x160),
                                      'EntityType name') === 'Avatar',
               'runtime type 0x15 is not Avatar');
  return avatar;
}

function dataTypeClass(dataType, label) {
  requireValue(!dataType.isNull() && readableSpan(dataType, 4),
               label + ' DataType is unreadable');
  var vtable = dataType.readPointer();
  requireValue(!vtable.isNull() && readableSpan(vtable.sub(4), 8),
               label + ' DataType vtable is unreadable');
  var firstMethod = vtable.readPointer();
  requireValue(!firstMethod.isNull() && executableAddress(firstMethod),
               label + ' DataType vtable has no executable first slot');
  var col = vtable.sub(4).readPointer();
  requireValue(!col.isNull() && readableSpan(col, 0x14),
               label + ' CompleteObjectLocator is unreadable');
  var typeDescriptor = col.add(0x0c).readPointer();
  requireValue(!typeDescriptor.isNull() && readableSpan(typeDescriptor, 9),
               label + ' TypeDescriptor is unreadable');
  var rttiName = readAsciiCString(typeDescriptor.add(8), maxRttiLength,
                                  label + ' RTTI name');
  requireValue(/^\.\?A[UV]/.test(rttiName),
               label + ' has invalid MSVC RTTI name ' + rttiName);
  return {
    vtable: vtable.toString(),
    vtable_rva: pointerRva(vtable),
    complete_object_locator: col.toString(),
    type_descriptor: typeDescriptor.toString(),
    rtti_name: rttiName
  };
}

function dumpSchema(avatar) {
  var begin = avatar.add(0x54).readPointer();
  var end = avatar.add(0x58).readPointer();
  var capacity = avatar.add(0x5c).readPointer();
  requireValue(!begin.isNull() && !end.isNull() && !capacity.isNull(),
               'Avatar property vector is null');
  requireValue(end.compare(begin) >= 0 && capacity.compare(end) >= 0,
               'invalid Avatar property-vector ordering');
  var used = end.sub(begin).toUInt32();
  requireValue(used % propertyStride === 0,
               'Avatar property vector is not 0x50-stride');
  var propertyCount = used / propertyStride;
  requireValue(propertyCount === expectedPropertyCount,
               'Avatar property count is ' + propertyCount + ', expected 533');
  requireValue(readableSpan(begin, used), 'Avatar property records unreadable');

  var domainNames = {
    0x0: 'CELL_PRIVATE', 0x1: 'CELL_PUBLIC',
    0x3: 'OTHER_CLIENTS', 0x4: 'OWN_CLIENT',
    0x5: 'CELL_PUBLIC_AND_OWN', 0x7: 'ALL_CLIENTS',
    0x8: 'BASE', 0xc: 'BASE_AND_CLIENT'
  };
  var properties = [];
  var roots = [];
  var seenNames = {};

  for (var i = 0; i < propertyCount; i++) {
    var record = begin.add(i * propertyStride);
    var name = readIdentifierString32(record, 'property[' + i + ']');
    requireValue(!seenNames[name], 'duplicate property name ' + name);
    seenNames[name] = true;
    var dataType = record.add(0x18).readPointer();
    requireValue(!dataType.isNull() && readableSpan(dataType, 4),
                 'property[' + i + '] ' + name + ' has invalid DataType');
    var flags = record.add(0x1c).readU32();
    var domain = flags & 0x0f;
    requireValue(Object.prototype.hasOwnProperty.call(domainNames, domain),
                 'property[' + i + '] ' + name +
                 ' has unknown distribution ' + hex32(domain));
    var row = {
      ordinal: i,
      name: name,
      flags: flags,
      flags_hex: hex32(flags),
      distribution: domainNames[domain],
      data_type: dataType.toString()
    };
    properties.push(row);
    if ((flags & 0x04) !== 0 && (flags & 0x08) === 0) {
      var root = {};
      for (var key in row) root[key] = row[key];
      root.owner_ordinal = roots.length;
      roots.push(root);
    }
  }
  requireValue(roots.length === expectedOwnerCount,
               'owner root count is ' + roots.length + ', expected 161');

  var nodes = {};
  var nodeCount = 0;

  function addLabel(node, label) {
    if (node.labels.indexOf(label) < 0) node.labels.push(label);
  }

  function walk(dataType, label, depth) {
    requireValue(depth <= maxDepth, label + ' exceeds schema depth limit');
    var key = dataType.toString();
    if (Object.prototype.hasOwnProperty.call(nodes, key)) {
      addLabel(nodes[key], label);
      return key;
    }
    requireValue(nodeCount < maxNodes, 'DataType node limit exceeded');
    var classInfo = dataTypeClass(dataType, label);
    var node = {
      ptr: key,
      class_info: classInfo,
      kind: 'leaf',
      labels: [label]
    };
    nodes[key] = node;
    nodeCount++;

    if (classInfo.rtti_name.indexOf('ArrayDataType@bwclient@neox') >= 0) {
      requireValue(readableSpan(dataType, 0x1c),
                   label + ' ArrayDataType body is unreadable');
      var element = dataType.add(0x14).readPointer();
      requireValue(!element.isNull(), label + ' array element is null');
      var fixedSize = dataType.add(0x18).readS32();
      requireValue(fixedSize >= 0 && fixedSize <= 0x100000,
                   label + ' array fixed_size is out of bounds: ' + fixedSize);
      node.kind = 'array';
      node.element = element.toString();
      node.fixed_size = fixedSize;
      walk(element, label + '[]', depth + 1);
    } else if (classInfo.rtti_name.indexOf(
                   'FixedDictDataType@bwclient@neox') >= 0) {
      requireValue(readableSpan(dataType, 0x20),
                   label + ' FixedDictDataType body is unreadable');
      var fieldBegin = dataType.add(0x14).readPointer();
      var fieldEnd = dataType.add(0x18).readPointer();
      var fieldCapacity = dataType.add(0x1c).readPointer();
      var fieldCount = 0;
      if (fieldBegin.isNull() || fieldEnd.isNull() || fieldCapacity.isNull()) {
        requireValue(fieldBegin.isNull() && fieldEnd.isNull() &&
                     fieldCapacity.isNull(),
                     label + ' fixed-dict vector is partially null');
      } else {
        requireValue(fieldEnd.compare(fieldBegin) >= 0 &&
                     fieldCapacity.compare(fieldEnd) >= 0,
                     label + ' has invalid fixed-dict vector ordering');
        var fieldBytes = fieldEnd.sub(fieldBegin).toUInt32();
        requireValue(fieldBytes % fixedFieldStride === 0,
                     label + ' field vector is not 0x24-stride');
        fieldCount = fieldBytes / fixedFieldStride;
        requireValue(fieldCount <= maxFixedFields,
                     label + ' fixed-dict field count exceeds bound');
        requireValue(readableSpan(fieldBegin, fieldBytes),
                     label + ' fixed-dict fields are unreadable');
      }
      node.kind = 'fixed_dict';
      node.field_vector = {
        begin: fieldBegin.toString(),
        end: fieldEnd.toString(),
        capacity: fieldCapacity.toString(),
        stride: fixedFieldStride
      };
      node.field_count = fieldCount;
      node.fields = [];
      var fieldNames = {};
      for (var j = 0; j < fieldCount; j++) {
        var field = fieldBegin.add(j * fixedFieldStride);
        var fieldName = readIdentifierString32(
            field, label + ' field[' + j + ']');
        requireValue(!fieldNames[fieldName],
                     label + ' has duplicate field ' + fieldName);
        fieldNames[fieldName] = true;
        var child = field.add(0x18).readPointer();
        requireValue(!child.isNull(),
                     label + ' field ' + fieldName + ' has null DataType');
        node.fields.push({
          ordinal: j,
          name: fieldName,
          type: child.toString(),
          raw_1c: field.add(0x1c).readU32(),
          raw_20: field.add(0x20).readU32()
        });
        walk(child, label + '.' + fieldName, depth + 1);
      }
    }
    return key;
  }

  for (var rootIndex = 0; rootIndex < roots.length; rootIndex++) {
    walk(ptr(roots[rootIndex].data_type), roots[rootIndex].name, 0);
  }

  return {
    kind: 'old-avatar-owner-cell-schema',
    pid: Process.id,
    path: ros.path,
    module: ros.name,
    base: B.toString(),
    exe_sha256: expectedSha256,
    pointer_size: Process.pointerSize,
    entity_type_id: avatarTypeID,
    entity_type: avatar.toString(),
    property_vector: {
      begin: begin.toString(),
      end: end.toString(),
      capacity: capacity.toString(),
      stride: propertyStride
    },
    property_count: propertyCount,
    owner_filter: '(flags & 0x04) != 0 && (flags & 0x08) == 0',
    owner_count: roots.length,
    properties: properties,
    roots: roots,
    nodes: nodes
  };
}

try {
  validateBuild();
  var avatar = avatarType();
  send(dumpSchema(avatar));
} catch (error) {
  send({kind: 'probe-error', error: String(error),
        stack: error && error.stack ? String(error.stack) : null});
}
"""
    return (source
            .replace("__EXPECTED_PATH__",
                     json.dumps(EXPECTED_EXE.replace("\\", "/")))
            .replace("__EXPECTED_SHA256__", EXPECTED_SHA256)
            .replace("__EXPECTED_IMAGE_SIZE__", hex(EXPECTED_IMAGE_SIZE))
            .replace("__EXPECTED_PROPERTY_COUNT__",
                     str(EXPECTED_PROPERTY_COUNT))
            .replace("__EXPECTED_OWNER_COUNT__", str(EXPECTED_OWNER_COUNT)))


def main():
    if len(sys.argv) != 2:
        raise SystemExit(
            "usage: dump_old_avatar_owner_cell_schema.py PID")
    try:
        pid = int(sys.argv[1], 0)
    except ValueError:
        raise SystemExit("PID must be an integer")
    if pid <= 0:
        raise SystemExit("PID must be positive")

    actual_sha256 = sha256_file(EXPECTED_EXE)
    if actual_sha256 != EXPECTED_SHA256:
        raise SystemExit(
            "OLD ros.exe SHA-256 guard failed: expected %s, got %s" %
            (EXPECTED_SHA256, actual_sha256))
    machine, magic, image_size = pe_identity(EXPECTED_EXE)
    if (machine, magic, image_size) != (
            0x014C, 0x010B, EXPECTED_IMAGE_SIZE):
        raise SystemExit(
            "OLD ros.exe PE guard failed: machine=0x%04x magic=0x%04x "
            "image_size=0x%x" % (machine, magic, image_size))
    process_image = query_process_image(pid)
    if process_image != EXPECTED_EXE:
        raise SystemExit(
            "PID %d image mismatch: expected %s, got %s" %
            (pid, EXPECTED_EXE, process_image))

    completed = threading.Event()
    state = {"result": None, "error": None}

    def on_message(message, _data):
        if message.get("type") == "error":
            state["error"] = message.get("stack") or message.get(
                "description") or repr(message)
        else:
            payload = message.get("payload")
            if isinstance(payload, dict) and payload.get("kind") == "probe-error":
                state["error"] = payload.get("error")
                if payload.get("stack"):
                    state["error"] += "\n" + payload["stack"]
            else:
                state["result"] = payload
        completed.set()

    session = None
    try:
        session = frida.attach(pid)
        script = session.create_script(build_script())
        script.on("message", on_message)
        script.load()
        if not completed.wait(15.0):
            raise RuntimeError("timed out waiting for the read-only snapshot")
    finally:
        if session is not None:
            try:
                session.detach()
            except Exception:
                pass

    if state["error"]:
        raise SystemExit("probe failed: %s" % state["error"])
    if not isinstance(state["result"], dict):
        raise SystemExit("probe returned no schema object")

    try:
        validation = validate_result(state["result"])
    except Exception as error:
        raise SystemExit("host validation failed: %s" % error)
    state["result"]["validation"] = validation
    state["result"]["captured_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(
        OUTPUT_DIR,
        "OLD_AVATAR_OWNER_CELL_SCHEMA_%d_%s.json" % (pid, stamp))
    temporary_path = output_path + ".tmp"
    with open(temporary_path, "w", encoding="utf-8", newline="\n") as stream:
        json.dump(state["result"], stream, indent=2, sort_keys=True)
        stream.write("\n")
    os.replace(temporary_path, output_path)

    print("[owner-cell-schema] properties=%d roots=%d nodes=%d" % (
        state["result"]["property_count"],
        state["result"]["owner_count"], validation["node_count"]))
    print("[owner-cell-schema] owner_order_sha256=%s" %
          validation["owner_order_sha256"])
    print("[owner-cell-schema] wrote %s" % output_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
