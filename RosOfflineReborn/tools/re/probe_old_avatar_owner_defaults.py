# -*- coding: utf-8 -*-
"""Read-only bounded snapshot of OLD base-only Avatar owner-cell defaults.

Inject only after the guarded stage-4 PlayerAvatar exists. This diagnostic
does not assign player properties or publish helper globals into ``__main__``.
"""


def _old_avatar_owner_defaults_probe():
    import json
    import os
    import time
    import traceback

    import BigWorld

    schema_path = (r"D:\Game\RosOfflineReborn\progress"
                   r"\OLD_AVATAR_OWNER_CELL_SCHEMA_27068_20260711_121649.json")
    expected_owner_hash = (
        "1d2a7bf0503f61d04486190f17f6c7f238993bed3c682f4d035bfa9346f9ca75")
    output_path = (r"D:\Game\RosOfflineReborn\progress"
                   r"\OLD_AVATAR_OWNER_DEFAULTS_%s.json" % os.getpid())
    max_depth = 6
    max_items = 128
    max_repr = 320
    schema_nodes = {}

    try:
        text_type = unicode
    except NameError:
        text_type = str
    try:
        integer_types = (int, long)
    except NameError:
        integer_types = (int,)

    def clipped_repr(value):
        try:
            rendered = repr(value)
        except Exception as exc:
            rendered = "<repr-error %r>" % (exc,)
        if len(rendered) > max_repr:
            rendered = rendered[:max_repr] + "..."
        return rendered

    def type_row(value):
        value_type = type(value)
        return {
            "type": getattr(value_type, "__name__", "?"),
            "module": getattr(value_type, "__module__", None),
            "repr": clipped_repr(value),
        }

    def normalize(value, depth, seen):
        row = type_row(value)
        if value is None or isinstance(value, (bool, float) + integer_types):
            row["value"] = value
            return row
        if isinstance(value, (str, text_type)):
            row["value_repr"] = clipped_repr(value)
            return row
        if depth >= max_depth:
            row["truncated"] = "depth"
            return row
        identity = id(value)
        if identity in seen:
            row["cycle"] = True
            return row
        child_seen = set(seen)
        child_seen.add(identity)

        if isinstance(value, dict):
            entries = []
            try:
                keys = sorted(value.keys(), key=lambda item: clipped_repr(item))
            except Exception:
                keys = list(value.keys())
            for key in keys[:max_items]:
                try:
                    child = value[key]
                    entries.append({
                        "key_repr": clipped_repr(key),
                        "value": normalize(child, depth + 1, child_seen),
                    })
                except Exception as exc:
                    entries.append({
                        "key_repr": clipped_repr(key), "error": repr(exc)})
            row["entries"] = entries
            row["size"] = len(value)
            row["truncated"] = len(value) > max_items
            return row

        if isinstance(value, (list, tuple)):
            row["items"] = [
                normalize(item, depth + 1, child_seen)
                for item in list(value)[:max_items]
            ]
            row["size"] = len(value)
            row["truncated"] = len(value) > max_items
            return row

        try:
            fixed = getattr(value, "fixedDict")
        except Exception:
            fixed = None
        if fixed is not None and fixed is not value:
            row["fixedDict"] = normalize(fixed, depth + 1, child_seen)
        return row

    def typed_normalize(value, node_id, depth, seen):
        node = schema_nodes.get(node_id)
        if node is None or depth >= max_depth:
            return normalize(value, depth, seen)
        kind = node.get("kind")
        if kind == "array":
            row = type_row(value)
            try:
                values = list(value)
            except Exception as exc:
                row["error"] = repr(exc)
                return row
            row["items"] = [
                typed_normalize(item, node["element"], depth + 1, seen)
                for item in values[:max_items]
            ]
            row["size"] = len(values)
            row["truncated"] = len(values) > max_items
            return row
        if kind == "fixed_dict":
            row = type_row(value)
            row["fields"] = []
            for field in node.get("fields", [])[:max_items]:
                field_name = field["name"]
                field_row = {"name": field_name, "type": field["type"]}
                try:
                    try:
                        field_value = value[field_name]
                    except Exception:
                        field_value = getattr(value, field_name)
                    field_row["value"] = typed_normalize(
                        field_value, field["type"], depth + 1, seen)
                except Exception as exc:
                    field_row["error"] = repr(exc)
                row["fields"].append(field_row)
            row["field_count"] = len(node.get("fields", []))
            return row
        return normalize(value, depth, seen)

    result = {
        "kind": "old-avatar-owner-defaults",
        "pid": os.getpid(),
        "captured_at": time.time(),
        "schema_path": schema_path,
        "owner_order_sha256": expected_owner_hash,
        "rows": [],
    }
    try:
        schema = json.load(open(schema_path, "r"))
        if int(schema.get("owner_count", -1)) != 161:
            raise RuntimeError("owner schema count is not 161")
        validation = schema.get("validation", {})
        if validation.get("owner_order_sha256") != expected_owner_hash:
            raise RuntimeError("owner schema hash mismatch")
        roots = schema.get("roots", [])
        schema_nodes.update(schema.get("nodes", {}))
        if [int(row.get("owner_ordinal", -1)) for row in roots] != list(range(161)):
            raise RuntimeError("owner schema ordinals are not contiguous")

        player = BigWorld.player()
        player_class = type(player)
        player_module = __import__(player_class.__module__, fromlist=["PlayerAvatar"])
        if (getattr(player_module, "PlayerAvatar", None) is not player_class or
                player_class.__name__ != "PlayerAvatar" or
                bool(getattr(player, "_cc_stub", False))):
            raise RuntimeError("live player is not the genuine PlayerAvatar")
        if bool(getattr(player, "inWorld", False)):
            raise RuntimeError("probe requires the base-only pre-world Avatar")
        if getattr(player, "spaceID", 0) not in (None, 0):
            raise RuntimeError("probe requires spaceID 0/None")
        result["player"] = {
            "id": int(getattr(player, "id")),
            "type": player_class.__name__,
            "module": player_class.__module__,
            "inWorld": bool(getattr(player, "inWorld", False)),
            "spaceID": getattr(player, "spaceID", None),
        }

        for root in roots:
            name = root["name"]
            row = {
                "owner_ordinal": int(root["owner_ordinal"]),
                "global_ordinal": int(root["ordinal"]),
                "name": name,
                "distribution": root["distribution"],
                "data_type": root["data_type"],
            }
            try:
                value = getattr(player, name)
                row["present"] = True
                row["value"] = typed_normalize(
                    value, root["data_type"], 0, set())
            except Exception as exc:
                row["present"] = False
                row["error"] = repr(exc)
            result["rows"].append(row)
        result["complete"] = True
    except Exception as exc:
        result["complete"] = False
        result["error"] = repr(exc)
        result["traceback"] = traceback.format_exc()

    temporary_path = output_path + ".tmp"
    handle = open(temporary_path, "w")
    try:
        json.dump(result, handle, indent=2, sort_keys=True)
        handle.write("\n")
    finally:
        handle.close()
    try:
        if os.path.exists(output_path):
            os.remove(output_path)
        os.rename(temporary_path, output_path)
    except Exception:
        try:
            os.remove(temporary_path)
        except Exception:
            pass
        raise


_old_avatar_owner_defaults_probe()
del _old_avatar_owner_defaults_probe
