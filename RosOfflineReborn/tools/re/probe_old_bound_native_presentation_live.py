# -*- coding: utf-8 -*-
"""OLD-only handler-isolation A/B during a genuine entity bind.

Prerequisite: a fresh battle was constructed with the diagnostic synthetic-hide
guard enabled before PlayerFPAppear was created.  This probe records a stable
pre-handler phase, invokes the shipped type-level
PlayerCommonAppear.onVisibleChange exactly once, then records the result.  It
does not write render fields, hide the fallback, replay Awake/Start, change a
socket, reparent a weapon, or write a transform/scene flag.
"""
import os
import struct
import sys
import tempfile
import time
import traceback

import BigWorld
import Globals


if getattr(Globals, "_wj_bound_native_presentation_ab_active", False):
    raise RuntimeError("bound native presentation A/B already active")
if not getattr(Globals, "_wj_genuine_entity_bind_ab_active", False):
    raise RuntimeError("genuine entity bind A/B is not active")

EXPECTED_EXE = (r"D:\Game\RosOfflineReborn"
                r"\ros\ros.exe")
ARM_PATH = (r"D:\Game\RosOfflineReborn\progress"
            r"\ARM_OLD_BOUND_NATIVE_PRESENTATION_AB.txt")
actual_exe = os.path.normcase(os.path.normpath(
    getattr(sys, "executable", "")))
expected_exe = os.path.normcase(os.path.normpath(EXPECTED_EXE))
if actual_exe != expected_exe or struct.calcsize("P") != 4:
    raise RuntimeError(
        "OLD 32-bit executable guard failed: path=%r pointerBytes=%r" %
        (actual_exe, struct.calcsize("P")))
try:
    arm_stream = open(ARM_PATH, "r")
    arm_pid = int(arm_stream.read().strip())
    arm_stream.close()
except Exception as exc:
    raise RuntimeError("explicit PID arm unavailable: %r" % (exc,))
if arm_pid != os.getpid():
    raise RuntimeError("PID arm mismatch: expected=%r actual=%r" %
                       (arm_pid, os.getpid()))
os.remove(ARM_PATH)

LOG_DIR = r"D:\Game\RosOfflineReborn\tools\logs"
log_fd, LOG = tempfile.mkstemp(
    prefix="OLD_BOUND_NATIVE_PRESENTATION_AB_%d_" % os.getpid(),
    suffix=".log", dir=LOG_DIR)
os.close(log_fd)

PHASE_A_SAMPLES = ((0.25, "phase-a-0.25s"),
                   (1.0, "phase-a-1.0s"),
                   (2.0, "phase-a-2.0s"))
HANDLER_DELAY = 3.0
PHASE_B_SAMPLES = ((0.01, "phase-b-next-frame"),
                   (0.25, "phase-b-0.25s"),
                   (1.0, "phase-b-1.0s"),
                   (2.0, "phase-b-2.0s"),
                   (5.0, "phase-b-5.0s"),
                   (9.0, "phase-b-9.0s"))
COMPLETE_DELAY = 13.0


def write(message):
    try:
        stream = open(LOG, "a")
        stream.write("%.6f %s\n" % (time.time(), message))
        stream.flush()
        stream.close()
    except Exception:
        pass


def desc(value):
    if value is None:
        return "None"
    try:
        return "%s.%s@0x%x" % (
            type(value).__module__, type(value).__name__, id(value))
    except Exception:
        return repr(value)[:180]


def read(owner, name):
    try:
        return getattr(owner, name)
    except Exception as exc:
        return "<error %r>" % (exc,)


def position(owner):
    if owner is None:
        return None
    for candidate in (getattr(owner, "transform", None), owner):
        if candidate is None:
            continue
        try:
            return getattr(candidate, "position")
        except Exception:
            pass
    return None


def component(go, name):
    if go is None:
        return None
    try:
        return go.GetComponent(name)
    except Exception:
        return None


def underlying(owner):
    if owner is None:
        return None
    for name in ("underlyingModel", "_underlyingModel", "____model__",
                 "model", "mesh"):
        try:
            value = getattr(owner, name)
        except Exception:
            continue
        if value is not None:
            return value
    return None


def current_anim(model):
    if model is None:
        return None
    for name in ("cur_anim_name", "get_anim_name", "current_animation"):
        try:
            value = getattr(model, name)
            if callable(value):
                value = value()
            if value is not None:
                return value
        except Exception:
            pass
    return None


def resolve():
    outer = getattr(Globals, "_wj_genuine_entity_bind_ab_context", None) or {}
    graph = getattr(Globals, "_wj_native_player_weapon_graph", None) or {}
    battle_character = getattr(Globals, "_ow_mc", None)
    player_go = graph.get("playerGO")
    appear = graph.get("appear")
    collision = getattr(battle_character, "character", None)
    mesh_filter = component(player_go, "AutoMeshFilter")
    renderer = component(player_go, "MeshRenderer")
    native_model = underlying(mesh_filter)
    anim_mgr = getattr(appear, "animMgr", None)
    anim_model = getattr(anim_mgr, "_model", None)
    tpp = graph.get("perspective")
    fpp = component(player_go, "FPPAppear")
    weapon = getattr(appear, "weapon_obj", None)
    weapon_filter = component(weapon, "AutoMeshFilter")
    weapon_renderer = component(weapon, "MeshRenderer")
    weapon_model = underlying(weapon_filter)
    hp_hand = getattr(getattr(weapon, "transform", None), "parent", None)
    fallback = getattr(battle_character, "model", None)
    return (outer, graph, battle_character, player_go, appear, collision,
            mesh_filter, renderer, native_model, anim_mgr, anim_model, tpp,
            fpp, weapon, weapon_filter, weapon_renderer, weapon_model, hp_hand,
            fallback)


CTX = {
    "started": False,
    "handlerCalled": False,
    "callbackIDs": [],
    "complete": False,
    "oldGlobalActivePresent": False,
    "oldGlobalActive": None,
    "oldGlobalLogPresent": False,
    "oldGlobalLog": None,
}


def state(label):
    (outer, graph, battle_character, player_go, appear, collision,
     mesh_filter, renderer, native_model, anim_mgr, anim_model, tpp, fpp,
     weapon, weapon_filter, weapon_renderer, weapon_model, hp_hand,
     fallback) = resolve()
    entity_id = outer.get("entityID")
    try:
        entity = BigWorld.entities.get(entity_id)
    except Exception:
        entity = None
    try:
        logical_visible = bool(appear.isVisible)
    except Exception:
        logical_visible = None
    write(
        "STATE label=%s handlerCalled=%r outerBound=%r entityID=%r "
        "entityPos=%r collisionPos=%r playerPos=%r fppState=%r tpp=%s "
        "fppLeaf=%s activeCamera=%s appear=%s appearEnabled=%r "
        "logicalVisible=%r mask=%r filter=%s filterEnabled=%r renderer=%s "
        "rendererEnabled=%r rendererModel=%s nativeModel=%s nativeValid=%r "
        "nativeVisible=%r nativeLod=%r nativeAnim=%r nativeAnimTime=%r "
        "animMgr=%s animVisible=%r animModel=%s hpHand=%s hpHandPos=%r "
        "hpHandLocal=%r weapon=%s weaponPos=%r weaponLocal=%r "
        "weaponFilterEnabled=%r weaponRendererEnabled=%r weaponModel=%s "
        "weaponValid=%r weaponVisible=%r weaponLod=%r fallback=%s "
        "fallbackPos=%r fallbackVisible=%r fallbackLod=%r fallbackAnim=%r "
        "hideBlocked=%r rendererHideSeen=%r registryLen=%r" %
        (label, CTX.get("handlerCalled"), outer.get("bound"), entity_id,
         position(entity), position(collision), position(player_go),
         getattr(battle_character, "fpp", None), desc(tpp), desc(fpp),
         desc(graph.get("activeCamera")), desc(appear),
         read(appear, "enabled"), logical_visible,
         read(appear, "_invisibleFlag"), desc(mesh_filter),
         read(mesh_filter, "enabled"), desc(renderer),
         read(renderer, "enabled"), desc(underlying(renderer)),
         desc(native_model), read(native_model, "valid"),
         read(native_model, "visible"), read(native_model, "lod_visible"),
         current_anim(native_model), read(native_model, "anim_time"),
         desc(anim_mgr), read(anim_mgr, "_isVisible"), desc(anim_model),
         desc(hp_hand), position(hp_hand), read(hp_hand, "localPosition"),
         desc(weapon), position(weapon),
         read(getattr(weapon, "transform", None), "localPosition"),
         read(weapon_filter, "enabled"), read(weapon_renderer, "enabled"),
         desc(weapon_model), read(weapon_model, "valid"),
         read(weapon_model, "visible"), read(weapon_model, "lod_visible"),
         desc(fallback), position(fallback), read(fallback, "visible"),
         read(fallback, "lod_visible"), current_anim(fallback),
         getattr(Globals, "_wj_native_presentation_hide_blocked", None),
         getattr(Globals, "_wj_native_presentation_renderer_hide_seen", None),
         len(BigWorld.entities)))


def original_handler():
    if CTX.get("handlerCalled"):
        return
    (outer, graph, battle_character, player_go, appear, collision,
     mesh_filter, renderer, native_model, anim_mgr, anim_model, tpp, fpp,
     weapon, weapon_filter, weapon_renderer, weapon_model, hp_hand,
     fallback) = resolve()
    try:
        module = __import__(
            "player.appearance.PlayerCommonAppear",
            fromlist=["PlayerCommonAppear"])
        owner = getattr(module, "PlayerCommonAppear")
        if not isinstance(appear, owner):
            raise RuntimeError("live appear is not a PlayerCommonAppear")
        handler = owner.__dict__.get("onVisibleChange")
        handler = getattr(handler, "im_func", None) or handler
        if not callable(handler):
            raise RuntimeError("type-level onVisibleChange unavailable")
        visible = bool(appear.isVisible)
        write("HANDLER_CALL owner=%s handler=%s visible=%r" %
              (desc(owner), desc(handler), visible))
        result = handler(appear, visible)
        CTX["handlerCalled"] = True
        write("HANDLER_RESULT result=%r" % (result,))
        state("phase-b-immediate")
        for delay, label in PHASE_B_SAMPLES:
            callback_id = BigWorld.callback(
                delay, lambda name=label: state(name))
            CTX["callbackIDs"].append(callback_id)
    except Exception as exc:
        write("HANDLER_FATAL err=%r trace=%s" %
              (exc, traceback.format_exc().replace("\n", " | ")))


def finish():
    if CTX.get("complete"):
        return
    CTX["complete"] = True
    state("complete")
    try:
        if CTX.get("oldGlobalActivePresent"):
            Globals._wj_bound_native_presentation_ab_active = \
                CTX.get("oldGlobalActive")
        else:
            del Globals._wj_bound_native_presentation_ab_active
    except Exception as exc:
        write("GLOBAL_ACTIVE_RESTORE_ERR %r" % (exc,))
    try:
        if CTX.get("oldGlobalLogPresent"):
            Globals._wj_bound_native_presentation_ab_log = CTX.get("oldGlobalLog")
        else:
            del Globals._wj_bound_native_presentation_ab_log
    except Exception as exc:
        write("GLOBAL_LOG_RESTORE_ERR %r" % (exc,))
    write("COMPLETE outerStillBound=%r handlerCalled=%r" %
          (((getattr(Globals, "_wj_genuine_entity_bind_ab_context", None) or
             {}).get("bound")), CTX.get("handlerCalled")))


def run():
    stream = open(LOG, "a")
    stream.write("OLD_BOUND_NATIVE_PRESENTATION_AB OLD_ONLY=1 "
                 "HANDLER_ISOLATION=1\n")
    stream.close()
    (outer, graph, battle_character, player_go, appear, collision,
     mesh_filter, renderer, native_model, anim_mgr, anim_model, tpp, fpp,
     weapon, weapon_filter, weapon_renderer, weapon_model, hp_hand,
     fallback) = resolve()
    if not outer.get("bound") or outer.get("entityID") is None:
        raise RuntimeError("outer genuine-entity bind is not active")
    if BigWorld.entities.get(outer.get("entityID")) is None:
        raise RuntimeError("outer provider entity is not registered")
    required = (battle_character, player_go, appear, collision, mesh_filter,
                renderer, native_model, anim_mgr, tpp, weapon, weapon_model,
                hp_hand, fallback)
    if any(value is None for value in required):
        raise RuntimeError("native/fallback presentation graph incomplete")
    if bool(getattr(battle_character, "fpp", False)) or fpp is not None:
        raise RuntimeError("diagnostic requires stationary TPP with no FPPAppear")
    if int(getattr(appear, "_invisibleFlag", -1)) != 0:
        raise RuntimeError("native appearance visibility mask is not zero")
    if not bool(appear.isVisible):
        raise RuntimeError("native appearance is not logically visible")
    if int(getattr(
            Globals, "_wj_native_presentation_hide_blocked", 0) or 0) < 1:
        raise RuntimeError("fresh pre-suppression guard did not intercept hide")
    if bool(getattr(
            Globals, "_wj_native_presentation_renderer_hide_seen", False)):
        raise RuntimeError("renderer-hide path executed; diagnostic left TPP")

    CTX["oldGlobalActivePresent"] = hasattr(
        Globals, "_wj_bound_native_presentation_ab_active")
    CTX["oldGlobalActive"] = getattr(
        Globals, "_wj_bound_native_presentation_ab_active", None)
    CTX["oldGlobalLogPresent"] = hasattr(
        Globals, "_wj_bound_native_presentation_ab_log")
    CTX["oldGlobalLog"] = getattr(
        Globals, "_wj_bound_native_presentation_ab_log", None)
    CTX["started"] = True
    Globals._wj_bound_native_presentation_ab_active = True
    Globals._wj_bound_native_presentation_ab_log = LOG
    state("phase-a-immediate")
    for delay, label in PHASE_A_SAMPLES:
        callback_id = BigWorld.callback(
            delay, lambda name=label: state(name))
        CTX["callbackIDs"].append(callback_id)
    CTX["callbackIDs"].append(
        BigWorld.callback(HANDLER_DELAY, original_handler))
    BigWorld.callback(COMPLETE_DELAY, finish)


try:
    run()
except Exception as exc:
    write("FATAL err=%r trace=%s" %
          (exc, traceback.format_exc().replace("\n", " | ")))
    if CTX.get("started"):
        try:
            finish()
        except Exception as finish_exc:
            write("FATAL_FINISH err=%r trace=%s" %
                  (finish_exc,
                   traceback.format_exc().replace("\n", " | ")))
