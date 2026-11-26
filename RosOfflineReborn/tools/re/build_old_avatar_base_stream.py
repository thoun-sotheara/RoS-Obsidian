#!/usr/bin/env python3
"""Build an OLD Avatar base stream from captured native DataType metadata.

The property order and recursive type graph come from guarded, read-only OLD
client censuses. This tool contains no literal wire-order list.
"""

from __future__ import print_function

import argparse
import hashlib
import json
import os
import pickle
import struct
import sys


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir,
                                    os.pardir))
DEFAULT_ORDER = os.path.join(
    ROOT, "progress", "OLD_AVATAR_ENTITYTYPE_EXACT_45504_20260711_031904.jsonl")
DEFAULT_SCHEMA = os.path.join(
    ROOT, "progress", "OLD_AVATAR_DATATYPE_SCHEMA_39404_20260711.json")
EXPECTED_ORDER_HASH = (
    "6d2f690f86d225c018cf877faec5510047636e954a46f0b0fc47ebc8086f3282"
)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--order", default=DEFAULT_ORDER)
    parser.add_argument("--schema", default=DEFAULT_SCHEMA)
    parser.add_argument("--output", required=True)
    parser.add_argument("--manifest")
    parser.add_argument("--portable-schema")
    parser.add_argument("--player-name", default="RoSGuest")
    parser.add_argument("--nickname", default="Survivor")
    parser.add_argument("--gid", type=int, default=10001)
    parser.add_argument("--character-type", type=int, default=10002)
    parser.add_argument("--gender", type=int, default=2)
    parser.add_argument("--current-map-id", type=int, default=20)
    return parser.parse_args()


def load_order(path):
    row = None
    with open(path, "r", encoding="utf-8") as source:
        for line in source:
            candidate = json.loads(line)
            if candidate.get("kind") == "avatar-property-order":
                if row is not None:
                    raise RuntimeError("multiple avatar-property-order rows")
                row = candidate
    if row is None:
        raise RuntimeError("avatar-property-order row missing")
    if row.get("base_and_client_sha256") != EXPECTED_ORDER_HASH:
        raise RuntimeError("OLD Avatar B&C order hash mismatch")
    return row["base_and_client"]


def packed_length(length):
    if length < 0 or length > 0xFFFFFF:
        raise ValueError("packed length outside OLD 24-bit range: %d" % length)
    if length < 0xFF:
        return struct.pack("<B", length)
    return b"\xff" + struct.pack("<I", length)[:3]


def as_bytes(value, label):
    if isinstance(value, bytes):
        return value
    if isinstance(value, str):
        return value.encode("utf-8")
    raise TypeError("%s requires bytes/text, got %r" % (label, type(value)))


class NativeSchemaEncoder(object):
    def __init__(self, schema):
        self.nodes = schema["nodes"]

    def default_value(self, node_id):
        node = self.nodes[node_id]
        name = node["class_info"]["name"]
        if "IntegerDataType" in name or "LongIntegerDataType" in name:
            return 0
        if "FloatDataType" in name:
            return 0.0
        if name in ("BlobDataType@bwclient@neox",
                    "StringDataType@bwclient@neox"):
            return b""
        if name == "PythonDataType@bwclient@neox":
            return {}
        if name == "ArrayDataType@bwclient@neox":
            fixed = int(node["fixed_size"])
            return [self.default_value(node["element"])
                    for _ in range(fixed)] if fixed else []
        if name == "FixedDictDataType@bwclient@neox":
            return dict((field["name"], self.default_value(field["type"]))
                        for field in node["fields"])
        raise NotImplementedError("unrecognized OLD DataType %r" % name)

    def encode(self, node_id, value, label):
        node = self.nodes[node_id]
        name = node["class_info"]["name"]
        if name == "?$IntegerDataType@D@bwclient@neox":
            return struct.pack("<b", int(value))
        if name == "?$IntegerDataType@F@bwclient@neox":
            return struct.pack("<h", int(value))
        if name == "?$IntegerDataType@H@bwclient@neox":
            return struct.pack("<i", int(value))
        if name == "?$LongIntegerDataType@I@bwclient@neox":
            return struct.pack("<I", int(value) & 0xFFFFFFFF)
        if name == "?$LongIntegerDataType@_J@bwclient@neox":
            return struct.pack("<q", int(value))
        if name == "?$LongIntegerDataType@_K@bwclient@neox":
            return struct.pack("<Q", int(value) & 0xFFFFFFFFFFFFFFFF)
        if name == "?$FloatDataType@M@bwclient@neox":
            return struct.pack("<f", float(value))
        if name in ("BlobDataType@bwclient@neox",
                    "StringDataType@bwclient@neox"):
            data = as_bytes(value, label)
            return packed_length(len(data)) + data
        if name == "PythonDataType@bwclient@neox":
            data = pickle.dumps(value, protocol=2)
            return packed_length(len(data)) + data
        if name == "ArrayDataType@bwclient@neox":
            values = list(value)
            fixed = int(node["fixed_size"])
            if fixed and len(values) != fixed:
                raise ValueError("%s requires exactly %d elements" %
                                 (label, fixed))
            prefix = b"" if fixed else struct.pack("<I", len(values))
            body = b"".join(
                self.encode(node["element"], item,
                            "%s[%d]" % (label, index))
                for index, item in enumerate(values))
            return prefix + body
        if name == "FixedDictDataType@bwclient@neox":
            if not isinstance(value, dict):
                raise TypeError("%s requires a dict" % label)
            unknown = set(value) - set(field["name"]
                                       for field in node["fields"])
            if unknown:
                raise ValueError("%s has unknown fields %r" %
                                 (label, sorted(unknown)))
            encoded = []
            for field in node["fields"]:
                field_name = field["name"]
                field_value = value.get(
                    field_name, self.default_value(field["type"]))
                encoded.append(self.encode(
                    field["type"], field_value,
                    "%s.%s" % (label, field_name)))
            return b"".join(encoded)
        raise NotImplementedError("unrecognized OLD DataType %r" % name)


def fixture_values(args):
    package = {"itemList": [], "layoutInfo": [], "_packageCapacity": 0}
    return {
        "playerUUID": b"\x00" * 16,
        "playerName": args.player_name,
        "bindedPlayerName": args.player_name,
        "identifierName": args.player_name,
        "baseNickname": args.nickname,
        "gid": args.gid,
        "deviceInfo": {},
        "legionLabData": {},
        "credit_dict": {},
        "credit_daily_gain": {},
        "area_task_get_dict": {},
        "area_pvp_task_dict": {},
        "currency_dict": {},
        "appearanceWarehouseLevel": 1,
        "dtsItemPackage": dict(package),
        "customControlSchemeDicts": {},
        "dtsAppearanceGender": args.gender,
        "itemPackage": dict(package),
        "missionPackage": dict(package),
        "costumePackage": dict(package),
        "vehiclePackage": dict(package),
        "temporaryPackage": dict(
            package, seqList=[]),
        "repertoryPackage": {
            "repertoryItemList": [], "repertoryCount": 2,
            "_packageCapacity": 2, "layoutInfoList": [],
        },
        "levelAwards": {},
        "forceAwards": {},
        "onlineAward": {},
        "payAwards": {},
        "dailyPayAwards": {},
        "consumeAwards": {},
        "dailyConsumeAwards": {},
        "unGetAwards": {},
        "growthFundGainDict": {},
        "equipmentCultivateState": 1,
        "weaponBag": [b"", b""],
        "openChestCount": {},
        "baseLevel": 1,
        "currentMapID": args.current_map_id,
        "baseCharacterType": args.character_type,
        "dungeonKORecord": {},
    }


def portable_type(schema, node_id):
    node = schema["nodes"][node_id]
    name = node["class_info"]["name"]
    kinds = {
        "?$IntegerDataType@D@bwclient@neox": "int8",
        "?$IntegerDataType@F@bwclient@neox": "int16",
        "?$IntegerDataType@G@bwclient@neox": "uint16",
        "?$IntegerDataType@H@bwclient@neox": "int32",
        "?$LongIntegerDataType@I@bwclient@neox": "uint32",
        "?$LongIntegerDataType@_J@bwclient@neox": "int64",
        "?$LongIntegerDataType@_K@bwclient@neox": "uint64",
        "?$FloatDataType@M@bwclient@neox": "float32",
        "BlobDataType@bwclient@neox": "blob",
        "StringDataType@bwclient@neox": "string",
        "PythonDataType@bwclient@neox": "python",
    }
    if name in kinds:
        return {"kind": kinds[name]}
    if name == "ArrayDataType@bwclient@neox":
        return {
            "kind": "array",
            "fixed_size": int(node["fixed_size"]),
            "element": portable_type(schema, node["element"]),
        }
    if name == "FixedDictDataType@bwclient@neox":
        return {
            "kind": "fixed_dict",
            "allow_none": bool(node["allow_none"]),
            "fields": [
                {"name": field["name"],
                 "type": portable_type(schema, field["type"])}
                for field in node["fields"]
            ],
        }
    raise NotImplementedError("unrecognized OLD DataType %r" % name)


def json_value(value):
    if isinstance(value, bytes):
        return {"bytes_hex": value.hex()}
    if isinstance(value, list):
        return [json_value(item) for item in value]
    if isinstance(value, dict):
        return dict((key, json_value(item)) for key, item in value.items())
    if isinstance(value, (bool, int, float, str)) or value is None:
        return value
    raise TypeError("value is not portable JSON data: %r" % (value,))


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    args = parse_args()
    order = load_order(args.order)
    with open(args.schema, "r", encoding="utf-8") as source:
        schema = json.load(source)
    roots = schema["roots"]
    if len(order) != 94 or len(roots) != 94:
        raise RuntimeError("expected exactly 94 OLD Avatar B&C roots")
    expected = [(int(row["ordinal"]), row["name"]) for row in order]
    actual = [(int(row["ordinal"]), row["name"]) for row in roots]
    if actual != expected:
        raise RuntimeError("runtime type roots do not match native property order")

    encoder = NativeSchemaEncoder(schema)
    values = fixture_values(args)
    unknown_overrides = set(values) - set(row["name"] for row in roots)
    if unknown_overrides:
        raise RuntimeError("fixture overrides unknown roots: %r" %
                           sorted(unknown_overrides))

    chunks = []
    manifest_rows = []
    offset = 0
    for base_ordinal, root in enumerate(roots):
        name = root["name"]
        value = values.get(name, encoder.default_value(root["type"]))
        encoded = encoder.encode(root["type"], value, name)
        chunks.append(encoded)
        manifest_rows.append({
            "base_ordinal": base_ordinal,
            "ordinal": int(root["ordinal"]),
            "name": name,
            "offset": offset,
            "length": len(encoded),
            "type_class": schema["nodes"][root["type"]]["class_info"]["name"],
            "value_source": "fixture" if name in values else "type-default",
        })
        offset += len(encoded)
    stream = b"".join(chunks)
    with open(args.output, "wb") as output:
        output.write(stream)

    digest = hashlib.sha256(stream).hexdigest()
    manifest = {
        "kind": "old-avatar-base-stream",
        "property_count": len(roots),
        "property_order_sha256": EXPECTED_ORDER_HASH,
        "stream_sha256": digest,
        "stream_length": len(stream),
        "order_source": os.path.abspath(args.order),
        "schema_source": os.path.abspath(args.schema),
        "rows": manifest_rows,
    }
    if args.manifest:
        with open(args.manifest, "w", encoding="utf-8") as output:
            json.dump(manifest, output, indent=2, sort_keys=True)
            output.write("\n")
    if args.portable_schema:
        portable = {
            "kind": "old-avatar-base-schema",
            "format_version": 1,
            "old_exe_sha256": (
                "184962db92cecdbf1afb78c97d2f7d8c3b6959c7b6bffe2e782795ae1fe81d89"
            ),
            "property_count": len(roots),
            "property_order_sha256": EXPECTED_ORDER_HASH,
            "evidence": {
                "order_sha256": file_sha256(args.order),
                "datatype_schema_sha256": file_sha256(args.schema),
            },
            "roots": [],
        }
        for base_ordinal, root in enumerate(roots):
            name = root["name"]
            value = values.get(name, encoder.default_value(root["type"]))
            portable["roots"].append({
                "base_ordinal": base_ordinal,
                "ordinal": int(root["ordinal"]),
                "name": name,
                "type": portable_type(schema, root["type"]),
                "default": json_value(value),
                "default_source": (
                    "offline-server-state" if name in values
                    else "native-type-empty-default"),
            })
        directory = os.path.dirname(os.path.abspath(args.portable_schema))
        if directory and not os.path.isdir(directory):
            os.makedirs(directory)
        with open(args.portable_schema, "w", encoding="utf-8") as output:
            json.dump(portable, output, indent=2, sort_keys=True)
            output.write("\n")
    print("OLD Avatar B&C stream: properties=%d bytes=%d sha256=%s output=%s" %
          (len(roots), len(stream), digest, os.path.abspath(args.output)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
