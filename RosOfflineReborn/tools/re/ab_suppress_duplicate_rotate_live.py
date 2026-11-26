# -*- coding: utf-8 -*-
"""Runtime-only A/B: suppress the proven raw-pixel/radian bypass."""
import os
import time
import traceback
import types

PATH = r"D:\Game\RosOfflineReborn\tools\logs\OLD_CLIENT_CONTROL_PROBE.log"


def log(message):
    try:
        f = open(PATH, "a")
        try:
            f.write("%.3f AB pid=%s %s\n" %
                    (time.time(), os.getpid(), message))
            f.flush()
        finally:
            f.close()
    except Exception:
        pass


try:
    import BigWorld
    import Globals

    graph = getattr(Globals, "_wj_native_player_weapon_graph", None)
    op = graph.get("fightOperation") if isinstance(graph, dict) else None
    mc = getattr(Globals, "_ow_mc", None)
    if op is None or mc is None:
        raise RuntimeError("operation or BattleCharacter missing")
    if not hasattr(op, "_wj_ab_original_rotate"):
        op._wj_ab_original_rotate = op.Rotate
    state = {"suppressed": 0, "sample": 0}

    def guarded(self, vec=None, *args, **kwargs):
        graph_now = getattr(Globals, "_wj_native_player_weapon_graph", None)
        fallback_owner = bool(getattr(getattr(Globals, "_ow_mc", None),
                                      "_wj_uses_battle_character", False))
        native_owner = bool(graph_now.get("nativeCameraOwner")) if isinstance(graph_now, dict) else False
        if fallback_owner and not native_owner:
            state["suppressed"] += 1
            if state["suppressed"] <= 30:
                log("[AB_SUPPRESS n=%d vec=%r cam=(%r,%r)]" %
                    (state["suppressed"], vec,
                     getattr(mc, "camYaw", None),
                     getattr(mc, "camPitch", None)))
            return None
        return self._wj_ab_original_rotate(vec, *args, **kwargs)

    try:
        op.Rotate = types.MethodType(guarded, op, op.__class__)
    except TypeError:
        op.Rotate = types.MethodType(guarded, op)

    def sample():
        state["sample"] += 1
        log("[AB_SAMPLE n=%d cam=(%r,%r) rotats=%r suppressed=%d]" %
            (state["sample"], getattr(mc, "camYaw", None),
             getattr(mc, "camPitch", None),
             list(getattr(mc, "rotats", None) or [])[-4:],
             state["suppressed"]))
        if state["sample"] < 40:
            BigWorld.callback(0.25, sample)

    log("[AB_INSTALLED op=%r nativeOwner=%r fallbackOwner=%r]" %
        (id(op), graph.get("nativeCameraOwner") if isinstance(graph, dict) else None,
         bool(getattr(mc, "_wj_uses_battle_character", False))))
    BigWorld.callback(0.05, sample)
except Exception as exc:
    log("[AB_FATAL err=%r trace=%r]" % (exc, traceback.format_exc()))
