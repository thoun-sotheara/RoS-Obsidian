# -*- coding: utf-8 -*-
"""Read-only live census of old-client UIMain and its widget tree.

Inject with: python tools/re/inject_old.py tools/re/dump_uimain_inventory_live.py
This payload never changes UI state.
"""
import gc
import time
import traceback

LOG = r"D:\Game\RosOfflineReborn\tools\servers\logs\UIMAIN_INVENTORY.txt"


def log(value):
    try:
        try:
            text = unicode(value)
        except Exception:
            text = str(value)
        f = open(LOG, "ab")
        f.write((text + u"\n").encode("utf-8", "replace"))
        f.close()
    except Exception:
        pass


def value(obj, names):
    for name in names:
        try:
            item = getattr(obj, name, None)
            if item is None:
                continue
            return item() if callable(item) else item
        except Exception:
            pass
    return None


def children(node):
    for name in ("getChildren", "get_children", "children"):
        try:
            item = getattr(node, name, None)
            if item is None:
                continue
            item = item() if callable(item) else item
            if item is not None:
                return list(item)
        except Exception:
            pass
    return []


def find_uimain(all_ui):
    if hasattr(all_ui, "get"):
        try:
            found = all_ui.get("UIMain")
            if found is not None:
                return found
        except Exception:
            pass
    for obj in gc.get_objects():
        try:
            if getattr(getattr(obj, "__class__", None), "__name__", "") == "UIMain":
                return obj
        except Exception:
            pass
    return None


def run():
    import Globals
    mgr = Globals.uiMgr
    all_ui = getattr(mgr, "____all_ui__", None) or {}
    log("")
    log("================ LIVE UIMAIN INVENTORY %.3f ================" % time.time())
    rows = all_ui.items() if hasattr(all_ui, "items") else []
    log("[ui-manager count=%d]" % (len(all_ui) if hasattr(all_ui, "__len__") else -1))
    for key, ui in rows:
        try:
            log("[ui] name=%r class=%s active=%r visible=%r enabled=%r panel=%r" %
                (key, getattr(getattr(ui, "__class__", None), "__name__", "?"),
                 value(ui, ("is_active", "active")),
                 value(ui, ("isVisible", "visible", "getCWidgetVisible")),
                 value(ui, ("isEnabled", "enabled")), getattr(ui, "panel", None)))
        except Exception as exc:
            log("[ui] name=%r ERR %r" % (key, exc))

    inst = find_uimain(all_ui)
    log("[uimain instance=%r]" % (inst,))
    if inst is None:
        return

    roots = []
    for label, obj in (
        ("panel.widget", getattr(getattr(inst, "panel", None), "widget", None)),
        ("widget", getattr(inst, "widget", None)),
        ("gameObject", getattr(inst, "gameObject", None)),
    ):
        if obj is not None and not any(id(obj) == id(existing) for _, existing in roots):
            roots.append((label, obj))

    seen = set()
    count = [0]

    def walk(node, node_path, depth):
        if node is None or depth > 40 or count[0] >= 5000:
            return
        marker = id(node)
        if marker in seen:
            return
        seen.add(marker)
        count[0] += 1
        name = value(node, ("getName", "get_name", "name"))
        text = value(node, ("getString", "GetString", "string"))
        visible = value(node, ("isVisible", "getVisible", "visible"))
        enabled = value(node, ("isEnabled", "getEnabled", "enabled"))
        opacity = value(node, ("getOpacity", "opacity"))
        textures = []
        for method in (
            "getTextureFilenameNormal", "getTextureFilenamePressed",
            "getTextureFilenameDisabled", "getTexture", "getImageFile",
            "getFileName", "getResourceName",
        ):
            item = value(node, (method,))
            if item not in (None, "", False):
                textures.append((method, item))
        kids = children(node)
        log("[node] path=%r name=%r class=%s visible=%r enabled=%r opacity=%r text=%r textures=%r children=%d repr=%r" %
            (node_path, name, getattr(getattr(node, "__class__", None), "__name__", "?"),
             visible, enabled, opacity, text, textures, len(kids), node))
        for index, child in enumerate(kids):
            child_name = value(child, ("getName", "get_name", "name"))
            part = child_name if child_name not in (None, "") else "#%d" % index
            walk(child, "%s/%s" % (node_path, part), depth + 1)

    for label, root in roots:
        log("[root] %s=%r" % (label, root))
        walk(root, label, 0)
    log("[inventory complete nodes=%d roots=%d]" % (count[0], len(roots)))


try:
    run()
except Exception as exc:
    log("[inventory fatal %r]\n%s" % (exc, traceback.format_exc()))
