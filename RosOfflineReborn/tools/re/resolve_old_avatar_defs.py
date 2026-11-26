"""Resolve OLD Avatar interface names to members of ``entities.npk``.

The package stores XML members under opaque 32-bit signatures.  This tool uses
the generated OLD client modules as the second half of the evidence: client
method names and referenced property/RPC names are matched against each XML
schema.  It is read-only and prints ranked candidates with the matching names.
"""
from __future__ import print_function

import argparse
import json
import os
import struct
import sys
import xml.etree.ElementTree as ET
import zlib


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir))
ENTITIES_NPK = os.path.join(ROOT, "ros", "res", "entities.npk")
SCRIPT_NPK = os.path.join(ROOT, "ros", "script.npk")
AVATAR_SIGNATURE = 0x9C05FC29

sys.path.insert(0, HERE)
import ros_script_decrypt as RS  # noqa: E402


def _text(value):
    if isinstance(value, bytes):
        return value.decode("latin1", "ignore")
    if value is None:
        return ""
    return str(value)


def _seq(value):
    return value if isinstance(value, (list, tuple)) else ()


def _is_code(value):
    return isinstance(value, dict) and "code" in value and "names" in value


def _npk_members(path):
    data = open(path, "rb").read()
    if data[:4] != b"NXPK":
        raise RuntimeError("not an NXPK file: %s" % path)
    count = struct.unpack_from("<I", data, 4)[0]
    index_offset = struct.unpack_from("<I", data, 0x14)[0]
    members = {}
    for index in range(count):
        base = index_offset + index * 28
        signature, offset, length, original_length, _, _, zip_flag, _ = (
            struct.unpack_from("<IIIIIIHH", data, base))
        raw = data[offset:offset + length]
        if zip_flag == 1:
            raw = zlib.decompress(raw)
        elif zip_flag != 0:
            continue
        if original_length and len(raw) != original_length:
            raise RuntimeError("member %08x length mismatch" % signature)
        members[signature] = raw
    return members


def _tag_set(parent):
    if parent is None:
        return set()
    return set(child.tag.strip() for child in list(parent)
               if isinstance(child.tag, str))


def _schema(signature, raw):
    try:
        root = ET.fromstring(raw)
    except Exception:
        return None
    properties = _tag_set(root.find("Properties"))
    base_methods = _tag_set(root.find("BaseMethods"))
    cell_methods = _tag_set(root.find("CellMethods"))
    client_methods = _tag_set(root.find("ClientMethods"))
    implements = []
    section = root.find("Implements")
    if section is not None:
        for child in list(section):
            if child.tag == "Interface" and child.text:
                implements.append(child.text.strip())
    client_name = ""
    node = root.find("ClientName")
    if node is not None and node.text:
        client_name = node.text.strip()
    return {
        "signature": signature,
        "raw": raw,
        "properties": properties,
        "base": base_methods,
        "cell": cell_methods,
        "client": client_methods,
        "methods": base_methods | cell_methods | client_methods,
        "implements": implements,
        "client_name": client_name,
    }


def _script_modules(path):
    data = open(path, "rb").read()
    count = struct.unpack_from("<I", data, 4)[0]
    index_offset = struct.unpack_from("<I", data, 0x14)[0]
    modules = {}
    for index in range(count):
        base = index_offset + index * 28
        _, offset, length, _ = struct.unpack_from("<IIII", data, base)
        raw = data[offset:offset + length]
        if raw[:2] != b"\x7a\x1c":
            continue
        try:
            code = RS.P(RS.member_marshal(raw)).load()
        except Exception:
            continue
        filename = _text(code.get("file")).replace("\\", "/")
        modules[filename.lower()] = code
    return modules


def _find_code(code, wanted):
    if _text(code.get("name")) == wanted:
        return code
    for child in _seq(code.get("consts")):
        if _is_code(child):
            found = _find_code(child, wanted)
            if found is not None:
                return found
    return None


def _code_facts(module, interface_name):
    class_code = _find_code(module, interface_name) or module
    direct_methods = set()
    for child in _seq(class_code.get("consts")):
        if _is_code(child):
            name = _text(child.get("name"))
            if name and not name.startswith("<"):
                direct_methods.add(name)
    references = set()

    def walk(code):
        for name in _seq(code.get("names")):
            name = _text(name)
            if name:
                references.add(name)
        for child in _seq(code.get("consts")):
            if _is_code(child):
                walk(child)

    walk(class_code)
    setter_properties = set(name[4:] for name in direct_methods
                            if name.startswith("set_") and len(name) > 4)
    return direct_methods, references, setter_properties


def _module_for_interface(modules, interface_name):
    suffix = "/entities/%s.py" % interface_name.lower()
    exact = [value for path, value in modules.items() if path.endswith(suffix)]
    if len(exact) == 1:
        return exact[0]
    suffix = "/%s.py" % interface_name.lower()
    loose = [value for path, value in modules.items() if path.endswith(suffix)]
    return loose[0] if len(loose) == 1 else None


def _rank(interface_name, module, schemas):
    direct, refs, setters = _code_facts(module, interface_name)
    ranked = []
    for schema in schemas:
        # Entity definitions declare ClientName; interface definitions do not.
        # Mixing entities into this candidate set produced false low-score
        # matches such as iSwim -> Avatar itself.
        if schema["client_name"]:
            continue
        client_hits = direct & schema["client"]
        method_hits = (direct | refs) & schema["methods"]
        property_hits = (refs | setters) & schema["properties"]
        setter_hits = setters & schema["properties"]
        score = (len(client_hits) * 16 + len(method_hits) * 5 +
                 len(property_hits) * 4 + len(setter_hits) * 8)
        if score:
            ranked.append((score, schema, client_hits, method_hits,
                           property_hits, setter_hits))
    ranked.sort(key=lambda item: (-item[0], item[1]["signature"]))
    return ranked


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--json-out")
    args = parser.parse_args()

    entity_members = _npk_members(ENTITIES_NPK)
    schemas = [schema for schema in
               (_schema(signature, raw)
                for signature, raw in entity_members.items())
               if schema is not None]
    avatar = next((schema for schema in schemas
                   if schema["signature"] == AVATAR_SIGNATURE), None)
    if avatar is None or avatar["client_name"] != "Avatar":
        raise RuntimeError("OLD Avatar schema 9c05fc29 not found")
    modules = _script_modules(SCRIPT_NPK)

    print("Avatar %08x implements=%d" %
          (avatar["signature"], len(avatar["implements"])))
    unresolved = 0
    ambiguous = 0
    result_rows = []
    for interface_name in avatar["implements"]:
        module = _module_for_interface(modules, interface_name)
        if module is None:
            unresolved += 1
            result_rows.append({
                "interface": interface_name,
                "status": "unresolved-module",
            })
            print("UNRESOLVED module=%s" % interface_name)
            continue
        ranked = _rank(interface_name, module, schemas)
        if not ranked:
            unresolved += 1
            result_rows.append({
                "interface": interface_name,
                "status": "unresolved-schema",
            })
            print("UNRESOLVED schema=%s" % interface_name)
            continue
        top_score = ranked[0][0]
        tied = [item for item in ranked if item[0] == top_score]
        if len(tied) != 1:
            ambiguous += 1
        result_rows.append({
            "interface": interface_name,
            "status": "confirmed-unique" if len(tied) == 1 else "ambiguous",
            "best_signature": "%08x" % ranked[0][1]["signature"],
            "best_score": top_score,
            "tied": len(tied),
            "candidates": [
                {
                    "signature": "%08x" % item[1]["signature"],
                    "score": item[0],
                    "client_hits": sorted(item[2]),
                    "method_hits": sorted(item[3]),
                    "property_hits": sorted(item[4]),
                    "setter_hits": sorted(item[5]),
                }
                for item in ranked[:args.limit]
            ],
        })
        print("INTERFACE %s best=%08x score=%d tied=%d" %
              (interface_name, ranked[0][1]["signature"], top_score,
               len(tied)))
        for score, schema, client_hits, method_hits, property_hits, setter_hits in ranked[:args.limit]:
            print("  %08x score=%d client=%s methods=%s props=%s setters=%s" %
                  (schema["signature"], score,
                   sorted(client_hits), sorted(method_hits),
                   sorted(property_hits), sorted(setter_hits)))
    print("SUMMARY interfaces=%d unresolved=%d ambiguous=%d" %
          (len(avatar["implements"]), unresolved, ambiguous))
    if args.json_out:
        output = {
            "source_entities": ENTITIES_NPK,
            "source_scripts": SCRIPT_NPK,
            "avatar_signature": "%08x" % avatar["signature"],
            "interface_count": len(avatar["implements"]),
            "unresolved": unresolved,
            "ambiguous": ambiguous,
            "interfaces": result_rows,
        }
        with open(args.json_out, "w") as stream:
            json.dump(output, stream, indent=2, sort_keys=True)
            stream.write("\n")


if __name__ == "__main__":
    main()
