# -*- coding: utf-8 -*-
"""Runtime-only OLD-client probe for active InputInterpred identity."""
import os
import time
import traceback

PATH = r"D:\Game\RosOfflineReborn\tools\logs\OLD_CLIENT_CONTROL_PROBE.log"


def log(message):
    try:
        f = open(PATH, "a")
        try:
            f.write("%.3f INPUTID pid=%s %s\n" %
                    (time.time(), os.getpid(), message))
            f.flush()
        finally:
            f.close()
    except Exception:
        pass


try:
    import Globals
    import game
    import game3d

    graph = getattr(Globals, "_wj_native_player_weapon_graph", None)
    input_comp = graph.get("input") if isinstance(graph, dict) else None
    if input_comp is None:
        raise RuntimeError("graph input missing")
    cls = input_comp.__class__
    if not hasattr(cls, "_wj_control_original_deal_mouse"):
        cls._wj_control_original_deal_mouse = cls.dealWithMouseTouches
    original = cls._wj_control_original_deal_mouse
    state = {"n": 0, "per": {}}

    def wrapped(self, touches, *args, **kwargs):
        state["n"] += 1
        key = id(self)
        state["per"][key] = state["per"].get(key, 0) + 1
        n = state["n"]
        if n <= 260:
            try:
                go = getattr(self, "gameObject", None)
                touch_count = len(touches) if touches is not None else None
                log("[INPUT_CALL n=%d self=%r per=%d graph=%r enabled=%r active=%r "
                    "inputEnable=%r canRotate=%r showCursor=%r focus=%r go=%r "
                    "touches=%r gameAbs=(%r,%r) cursor=%r moving=%r]" %
                    (n, key, state["per"][key], id(input_comp),
                     getattr(self, "enabled", None),
                     getattr(self, "isActiveAndEnabled", None),
                     getattr(self, "_inputEnable", None),
                     getattr(self, "_canRotateCamera", None),
                     getattr(self, "showCursor", None),
                     getattr(self, "isWindowOnFocus", None),
                     repr(go), touch_count,
                     getattr(game, "mouse_x", None),
                     getattr(game, "mouse_y", None),
                     game3d.get_cursor_pos(),
                     getattr(self, "cursorMovingVector", None)))
            except Exception as exc:
                log("[INPUT_CALL_ERR n=%d self=%r err=%r]" %
                    (n, key, exc))
        return original(self, touches, *args, **kwargs)

    cls.dealWithMouseTouches = wrapped
    log("[INPUT_INSTALLED class=%s graph=%r instances=%r]" %
        (getattr(cls, "__name__", None), id(input_comp),
         [(id(obj), getattr(obj, "enabled", None),
           getattr(obj, "isActiveAndEnabled", None),
           repr(getattr(obj, "gameObject", None)))
          for obj in __import__("gc").get_objects()
          if isinstance(obj, cls)]))
except Exception as exc:
    log("[INPUT_FATAL err=%r trace=%r]" % (exc, traceback.format_exc()))
