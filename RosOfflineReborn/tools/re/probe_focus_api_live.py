# -*- coding: utf-8 -*-
"""Read-only inventory of OLD-client focus APIs."""
import os
import time
import traceback

PATH = r"D:\Game\RosOfflineReborn\tools\logs\OLD_CLIENT_CONTROL_PROBE.log"


def log(message):
    try:
        f = open(PATH, "a")
        try:
            f.write("%.3f FOCUSAPI pid=%s %s\n" %
                    (time.time(), os.getpid(), message))
            f.flush()
        finally:
            f.close()
    except Exception:
        pass


def inspect_obj(label, obj):
    rows = []
    for name in dir(obj):
        low = name.lower()
        if not any(part in low for part in
                   ("focus", "foreground", "window", "active", "cursor")):
            continue
        try:
            value = getattr(obj, name)
            if callable(value) and (name.lower().startswith("get") or
                                    name.lower().startswith("is") or
                                    "focus" in low or "active" in low):
                try:
                    shown = ("call", value())
                except Exception as exc:
                    shown = ("call-err", repr(exc))
            else:
                shown = repr(value)
        except Exception as exc:
            shown = "get-err:%r" % (exc,)
        rows.append((name, shown))
    log("[FOCUS_ATTRS label=%s rows=%r]" % (label, rows))


try:
    import Globals
    import game
    import game3d

    graph = getattr(Globals, "_wj_native_player_weapon_graph", None)
    inspect_obj("game", game)
    inspect_obj("game3d", game3d)
    inspect_obj("Globals", Globals)
    inspect_obj("uiMgr", getattr(Globals, "uiMgr", None))
    inspect_obj("graphInput", graph.get("input") if isinstance(graph, dict) else None)
    try:
        import ctypes
        user32 = ctypes.windll.user32
        hwnd = user32.GetForegroundWindow()
        pid = ctypes.c_ulong(0)
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        log("[FOCUS_WIN32 hwnd=%r foregroundPid=%r ownPid=%r focused=%r]" %
            (hwnd, pid.value, os.getpid(), pid.value == os.getpid()))
    except Exception as exc:
        log("[FOCUS_WIN32_ERR %r]" % (exc,))
except Exception as exc:
    log("[FOCUS_FATAL err=%r trace=%r]" % (exc, traceback.format_exc()))
