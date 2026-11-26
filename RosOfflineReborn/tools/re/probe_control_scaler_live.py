# -*- coding: utf-8 -*-
"""Read-only OLD-client probe for the shipped camera rotation converter."""
import os
import time
import traceback

PATH = r"D:\Game\RosOfflineReborn\tools\logs\OLD_CLIENT_CONTROL_PROBE.log"


def log(message):
    try:
        f = open(PATH, "a")
        try:
            f.write("%.3f SCALER pid=%s %s\n" %
                    (time.time(), os.getpid(), message))
            f.flush()
        finally:
            f.close()
    except Exception:
        pass


try:
    import Globals
    import ClientConsts
    from libclaudia import Vector2

    graph = getattr(Globals, "_wj_native_player_weapon_graph", None)
    controller = graph.get("cameraController") if isinstance(graph, dict) else None
    input_comp = graph.get("input") if isinstance(graph, dict) else None
    rotate_enum = getattr(getattr(ClientConsts, "RotateCameraEnum", None),
                          "DEFAULT", None)
    log("[SCALER_OWNER controller=%r class=%s enabled=%r nativeOwner=%r "
        "input=%r inputEnabled=%r canRotate=%r rotateType=%r]" %
        (id(controller) if controller is not None else None,
         getattr(getattr(controller, "__class__", None), "__name__", None),
         getattr(controller, "enabled", None),
         graph.get("nativeCameraOwner") if isinstance(graph, dict) else None,
         id(input_comp) if input_comp is not None else None,
         getattr(input_comp, "_inputEnable", None),
         getattr(input_comp, "_canRotateCamera", None), rotate_enum))
    for name in ("_rotate_factor_x", "_rotate_factor_y",
                 "_rotate_factor_x_abs", "_rotate_factor_y_abs",
                 "_rotate_factor_x_eye", "_rotate_factor_y_eye",
                 "_mode_rotate_factor", "_op_rotate_factor"):
        log("[SCALER_FIELD name=%s value=%r]" %
            (name, getattr(controller, name, None)))
    settings = getattr(Globals, "settings", None)
    for name in ("avatarSensibilityH", "avatarSensibilityV",
                 "opFreeSensibility", "_avatarSmoothAccAlpha",
                 "_avatarSmoothAccBeta", "_avatarSmoothAccFactor1",
                 "_avatarSmoothAccFactor2"):
        log("[SCALER_SETTING name=%s value=%r]" %
            (name, getattr(settings, name, None)))
    fn = getattr(controller, "modifyRotateFactor", None)
    if not callable(fn):
        log("[SCALER_RESULT unavailable]")
    else:
        for x, y in ((0, 0), (1, 0), (0, 1), (2, 0),
                     (5, 2), (-3, -2), (12, 1)):
            vec = Vector2(float(x), float(y))
            before = (repr(getattr(controller, "pivot", None)),
                      repr(getattr(controller, "target", None)))
            try:
                result = fn(vec, rotate_enum)
                log("[SCALER_RESULT input=(%s,%s) output=%r before=%r]" %
                    (x, y, result, before))
            except Exception as exc:
                log("[SCALER_RESULT input=(%s,%s) ERR=%r trace=%r]" %
                    (x, y, exc, traceback.format_exc()))
except Exception as exc:
    log("[SCALER_FATAL err=%r trace=%r]" % (exc, traceback.format_exc()))
