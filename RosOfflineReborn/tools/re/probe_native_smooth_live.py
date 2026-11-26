# -*- coding: utf-8 -*-
"""Disposable OLD-client black-box probe for IptMsg_RotateCamera smoothing."""
import os
import time
import traceback
import types

PATH = r"D:\Game\RosOfflineReborn\tools\logs\OLD_CLIENT_CONTROL_PROBE.log"


def log(message):
    try:
        f = open(PATH, "a")
        try:
            f.write("%.3f SMOOTH pid=%s %s\n" %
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
    inp = graph.get("input") if isinstance(graph, dict) else None
    controller = graph.get("cameraController") if isinstance(graph, dict) else None
    camera = graph.get("camera") if isinstance(graph, dict) else None
    if inp is None or controller is None or camera is None:
        raise RuntimeError("native graph input/controller missing")
    cls = controller.__class__
    original_send = camera.SendMessage
    captured = []

    def capture_send(self, *args, **kwargs):
        decoded = []
        for value in args:
            decoded.append((repr(value),
                            repr(getattr(value, "dxy", None)),
                            repr(getattr(value, "rotType", None))))
        captured.append((decoded, kwargs))
        return None

    old_input = getattr(inp, "_inputEnable", None)
    old_rotate = getattr(inp, "_canRotateCamera", None)
    old_show = getattr(inp, "showCursor", None)
    old_controller_enabled = getattr(controller, "enabled", None)
    rotate_type = getattr(getattr(ClientConsts, "RotateCameraEnum", None),
                          "DEFAULT", 0)
    try:
        try:
            camera.SendMessage = types.MethodType(
                capture_send, camera, camera.__class__)
        except TypeError:
            camera.SendMessage = types.MethodType(capture_send, camera)
        inp._inputEnable = True
        inp._canRotateCamera = True
        inp.showCursor = False
        controller.enabled = True
        for x, y in ((0, 0), (1, 0), (29, 0), (30, 0), (31, 0),
                     (79, 0), (80, 0), (81, 0), (100, 0),
                     (21, 21), (22, 22), (56, 56), (57, 57),
                     (-31, 0), (5, 2)):
            del captured[:]
            try:
                result = inp.IptMsg_RotateCamera(
                    Vector2(float(x), float(y)), False, rotate_type)
                log("[SMOOTH_RESULT input=(%s,%s) calls=%r return=%r]" %
                    (x, y, captured, result))
            except Exception as exc:
                log("[SMOOTH_RESULT input=(%s,%s) ERR=%r trace=%r]" %
                    (x, y, exc, traceback.format_exc()))
    finally:
        camera.SendMessage = original_send
        if old_input is not None:
            inp._inputEnable = old_input
        if old_rotate is not None:
            inp._canRotateCamera = old_rotate
        if old_show is not None:
            inp.showCursor = old_show
        if old_controller_enabled is not None:
            controller.enabled = old_controller_enabled
    log("[SMOOTH_DONE alpha=%r beta=%r factor1=%r factor2=%r]" %
        (getattr(getattr(Globals, "settings", None), "_avatarSmoothAccAlpha", None),
         getattr(getattr(Globals, "settings", None), "_avatarSmoothAccBeta", None),
         getattr(getattr(Globals, "settings", None), "_avatarSmoothAccFactor1", None),
         getattr(getattr(Globals, "settings", None), "_avatarSmoothAccFactor2", None)))
except Exception as exc:
    log("[SMOOTH_FATAL err=%r trace=%r]" % (exc, traceback.format_exc()))
