# -*- coding: utf-8 -*-
"""Bounded OLD-client A/B for the original entity-backed Transform.Bind path.

The shipped PlayerAvatar path binds the native Player GameObject to a genuine
client Entity and MoveUnit assigns that entity id to its collision Character.
This diagnostic recreates only that ownership contract with the smallest
client-only entity type whose OLD schema and create/destroy lifecycle have
already been verified.  It never writes a transform or a mount offset.

This is a disposable-runtime diagnostic, not a production compatibility fix.
"""
import os
import struct
import sys
import tempfile
import time
import traceback

import BigWorld
import Globals
from libclaudia.Classes import GameObject


if getattr(Globals, "_wj_genuine_entity_bind_ab_active", False):
    raise RuntimeError("genuine entity bind A/B already active")

EXPECTED_EXE = (r"D:\Game\RosOfflineReborn"
                r"\ros\ros.exe")
ARM_PATH = (r"D:\Game\RosOfflineReborn\progress"
            r"\ARM_OLD_GENUINE_ENTITY_BIND_AB.txt")
CLIENT_ONLY_ENTITY_ID_MIN = 0x40000001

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
    prefix="OLD_GENUINE_ENTITY_TRANSFORM_BIND_AB_%d_" % os.getpid(),
    suffix=".log", dir=LOG_DIR)
os.close(log_fd)

# Diagnostic sampling/rollback windows only; these are not gameplay values.
SAMPLES = ((0.25, "after-0.25s"),
           (1.0, "after-1.0s"),
           (2.5, "after-2.5s"),
           (5.0, "after-5.0s"),
           (8.0, "after-8.0s"),
           (15.0, "after-15.0s"),
           (25.0, "after-25.0s"))
ROLLBACK_DELAY = 30.0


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


def rotation(owner):
    if owner is None:
        return None
    for candidate in (getattr(owner, "transform", None), owner):
        if candidate is None:
            continue
        for name in ("rotation", "direction", "yaw"):
            try:
                return getattr(candidate, name)
            except Exception:
                pass
    return None


def vector_tuple(value):
    return (float(value.x), float(value.y), float(value.z))


def first_text(owner, names):
    for name in names:
        try:
            value = getattr(owner, name)
        except Exception:
            continue
        if isinstance(value, basestring):
            return value
    return ""


def resolve():
    graph = getattr(Globals, "_wj_native_player_weapon_graph", None) or {}
    player_go = graph.get("playerGO") or GameObject.Find("Player")
    appear = graph.get("appear")
    if appear is None and player_go is not None:
        try:
            appear = player_go.GetComponent("PlayerFPAppear")
        except Exception:
            pass
    battle_character = getattr(Globals, "_ow_mc", None)
    collision = getattr(battle_character, "character", None)
    return graph, player_go, appear, battle_character, collision


CTX = {
    "entityID": None,
    "entity": None,
    "collision": None,
    "oldBindingEntityID": None,
    "bind": None,
    "bindAttempted": False,
    "bound": False,
    "started": False,
    "sampleCallbacks": [],
    "cleanupInProgress": False,
    "cleanupComplete": False,
    "oldGlobalActivePresent": False,
    "oldGlobalActive": None,
    "oldGlobalContextPresent": False,
    "oldGlobalContext": None,
    "oldGlobalLogPresent": False,
    "oldGlobalLog": None,
    "baselineEntityCount": None,
}


def entity_from_registry():
    entity_id = CTX.get("entityID")
    if entity_id is None:
        return None
    try:
        return BigWorld.entities.get(entity_id)
    except Exception:
        return CTX.get("entity")


def state(label):
    graph, player_go, appear, battle_character, collision = resolve()
    entity = entity_from_registry()
    weapon = getattr(appear, "weapon_obj", None)
    weapon_appear = None
    if weapon is not None:
        try:
            weapon_appear = weapon.GetComponent("WeaponFPAppear")
        except Exception:
            pass
    hp_hand = getattr(getattr(weapon, "transform", None), "parent", None)
    native_model = getattr(appear, "underlyingModel", None)
    weapon_model = getattr(weapon_appear, "underlyingModel", None)
    renderer = None
    if weapon is not None:
        try:
            renderer = weapon.GetComponent("MeshRenderer")
        except Exception:
            pass
    fallback = getattr(battle_character, "model", None)
    camera_controller = graph.get("cameraController")
    camera_target = getattr(camera_controller, "target", None)
    write(
        "STATE label=%s entityID=%r entity=%s entityInWorld=%r "
        "entityPos=%r entityRot=%r entityGO=%s entityGOPos=%r "
        "collision=%s collisionPos=%r collisionRot=%r bindingEntityID=%r "
        "bindingOffset=%r playerGO=%s playerGOPos=%r playerGORot=%r "
        "nativeModel=%s nativeModelPos=%r hpHand=%s hpHandPos=%r "
        "weapon=%s weaponPos=%r weaponLocalPos=%r weaponModel=%s "
        "weaponModelPos=%r renderer=%s rendererEnabled=%r "
        "weaponMask=%r fallback=%s fallbackPos=%r cameraTarget=%s "
        "cameraTargetPos=%r entitiesLen=%r bound=%r" %
        (label, CTX.get("entityID"), desc(entity),
         read(entity, "inWorld"), position(entity), rotation(entity),
         desc(getattr(entity, "gameObject", None)),
         position(getattr(entity, "gameObject", None)), desc(collision),
         position(collision), rotation(collision),
         read(collision, "bindingEntityID"),
         read(collision, "bindingOffset"), desc(player_go),
         position(player_go), rotation(player_go), desc(native_model),
         position(native_model), desc(hp_hand), position(hp_hand),
         desc(weapon), position(weapon),
         read(getattr(weapon, "transform", None), "localPosition"),
         desc(weapon_model), position(weapon_model), desc(renderer),
         read(renderer, "enabled"), read(weapon_appear, "_invisibleFlag"),
         desc(fallback), position(fallback), desc(camera_target),
         position(camera_target), len(BigWorld.entities), CTX.get("bound")))


def cleanup(reason):
    if CTX.get("cleanupComplete") or CTX.get("cleanupInProgress"):
        return
    CTX["cleanupInProgress"] = True
    write("CLEANUP_BEGIN reason=%r" % (reason,))
    for callback_id in CTX.get("sampleCallbacks", []):
        try:
            BigWorld.cancelCallback(callback_id)
        except Exception:
            pass
    CTX["sampleCallbacks"] = []
    try:
        state("before-unbind")
    except Exception as exc:
        write("CLEANUP_STATE_ERR %r" % (exc,))

    bind = CTX.get("bind")
    if callable(bind) and CTX.get("bindAttempted"):
        try:
            result = bind(None)
            CTX["bindAttempted"] = False
            CTX["bound"] = False
            write("UNBIND_RESULT contract=Transform.Bind(None) result=%r" %
                  (result,))
        except Exception as exc:
            write("UNBIND_FATAL %r trace=%s" %
                  (exc, traceback.format_exc().replace("\n", " | ")))
            CTX["cleanupInProgress"] = False
            write("CLEANUP_ABORT retainedEntity=1 reason='unbind-failed'")
            return

    collision = CTX.get("collision")
    if collision is not None:
        try:
            collision.bindingEntityID = CTX.get("oldBindingEntityID")
            restored_binding = read(collision, "bindingEntityID")
            write("RESTORE_COLLISION_BINDING result=%r" %
                  (restored_binding,))
            if restored_binding != CTX.get("oldBindingEntityID"):
                raise RuntimeError(
                    "collision binding restore readback mismatch: %r != %r" %
                    (restored_binding, CTX.get("oldBindingEntityID")))
        except Exception as exc:
            write("RESTORE_COLLISION_BINDING_FATAL %r" % (exc,))
            CTX["cleanupInProgress"] = False
            write("CLEANUP_ABORT retainedEntity=1 "
                  "reason='collision-restore-failed'")
            return

    entity_id = CTX.get("entityID")
    if entity_id is not None:
        try:
            result = BigWorld.destroyEntity(entity_id)
            write("DESTROY_RESULT entityID=%r result=%r entitiesLen=%r" %
                  (entity_id, result, len(BigWorld.entities)))
            if BigWorld.entities.get(entity_id) is not None:
                raise RuntimeError("destroyed entity remains registered")
            if len(BigWorld.entities) != CTX.get("baselineEntityCount"):
                raise RuntimeError(
                    "entity registry did not return to baseline: %r != %r" %
                    (len(BigWorld.entities),
                     CTX.get("baselineEntityCount")))
        except Exception as exc:
            write("DESTROY_FATAL %r trace=%s" %
                  (exc, traceback.format_exc().replace("\n", " | ")))
            CTX["cleanupInProgress"] = False
            write("CLEANUP_ABORT retainedEntity=1 reason='destroy-failed'")
            return
    CTX["entityID"] = None
    CTX["entity"] = None
    try:
        if CTX.get("oldGlobalActivePresent"):
            Globals._wj_genuine_entity_bind_ab_active = \
                CTX.get("oldGlobalActive")
        else:
            del Globals._wj_genuine_entity_bind_ab_active
    except Exception:
        pass
    try:
        if CTX.get("oldGlobalContextPresent"):
            Globals._wj_genuine_entity_bind_ab_context = \
                CTX.get("oldGlobalContext")
        else:
            del Globals._wj_genuine_entity_bind_ab_context
    except Exception as exc:
        write("GLOBAL_RESTORE_ERR %r" % (exc,))
    try:
        if CTX.get("oldGlobalLogPresent"):
            Globals._wj_genuine_entity_bind_ab_log = \
                CTX.get("oldGlobalLog")
        else:
            del Globals._wj_genuine_entity_bind_ab_log
    except Exception as exc:
        write("GLOBAL_LOG_RESTORE_ERR %r" % (exc,))
    try:
        state("after-cleanup")
    except Exception as exc:
        write("AFTER_CLEANUP_STATE_ERR %r" % (exc,))
    CTX["collision"] = None
    CTX["bind"] = None
    CTX["bindAttempted"] = False
    CTX["bound"] = False
    CTX["cleanupComplete"] = True
    CTX["cleanupInProgress"] = False
    write("CLEANUP_END")


def run():
    stream = open(LOG, "a")
    stream.write("OLD_GENUINE_ENTITY_TRANSFORM_BIND_AB OLD_ONLY=1 "
                 "DIAGNOSTIC_ONLY=1\n")
    stream.close()
    old_active_present = hasattr(
        Globals, "_wj_genuine_entity_bind_ab_active")
    old_active = getattr(
        Globals, "_wj_genuine_entity_bind_ab_active", None)
    old_context_present = hasattr(
        Globals, "_wj_genuine_entity_bind_ab_context")
    old_context = getattr(
        Globals, "_wj_genuine_entity_bind_ab_context", None)
    old_log_present = hasattr(Globals, "_wj_genuine_entity_bind_ab_log")
    old_log = getattr(Globals, "_wj_genuine_entity_bind_ab_log", None)
    if old_active:
        raise RuntimeError("genuine entity bind A/B already active")
    graph, player_go, appear, battle_character, collision = resolve()
    transform = getattr(player_go, "transform", None)
    bind = getattr(transform, "Bind", None)
    if player_go is None or collision is None or not callable(bind):
        raise RuntimeError("Player root, active collision, or Bind unavailable")
    baseline_entity_count = len(BigWorld.entities)
    if baseline_entity_count:
        raise RuntimeError("entity registry is not empty before diagnostic")

    collision_position = position(collision)
    if collision_position is None:
        raise RuntimeError("active collision position unavailable")
    position_arg = vector_tuple(collision_position)
    player = BigWorld.player()
    properties = {
        "ownerID": int(getattr(player, "id")),
        "nickname": first_text(
            player, ("nickname", "playerName", "baseNickname")),
        "nationalFlag": first_text(player, ("nationalFlag",)),
    }
    old_binding = read(collision, "bindingEntityID")
    if isinstance(old_binding, basestring) and old_binding.startswith("<error"):
        raise RuntimeError("collision.bindingEntityID is unreadable")

    CTX["collision"] = collision
    CTX["oldBindingEntityID"] = old_binding
    CTX["bind"] = bind
    CTX["oldGlobalActivePresent"] = old_active_present
    CTX["oldGlobalActive"] = old_active
    CTX["oldGlobalContextPresent"] = old_context_present
    CTX["oldGlobalContext"] = old_context
    CTX["oldGlobalLogPresent"] = old_log_present
    CTX["oldGlobalLog"] = old_log
    CTX["baselineEntityCount"] = baseline_entity_count
    CTX["started"] = True
    Globals._wj_genuine_entity_bind_ab_active = True
    Globals._wj_genuine_entity_bind_ab_context = CTX
    Globals._wj_genuine_entity_bind_ab_log = LOG
    state("before-create")

    # The OLD iBattleGround teammate factory passes an empty direction vector.
    entity_id = BigWorld.createEntity(
        "ClientTeammate", 0, 0, position_arg, (0.0, 0.0, 0.0), properties)
    CTX["entityID"] = entity_id
    entity = BigWorld.entities.get(entity_id)
    if entity is None:
        raise RuntimeError("createEntity returned an unregistered entity id")
    CTX["entity"] = entity
    entity_meta_name = type(type(entity)).__name__
    entity_game_object = getattr(entity, "gameObject", None)
    if entity_id < CLIENT_ONLY_ENTITY_ID_MIN:
        raise RuntimeError("createEntity returned non-client-only id %r" %
                           (entity_id,))
    if entity_meta_name != "ClientEntityMeta":
        raise RuntimeError("created entity metaclass is %r" %
                           (entity_meta_name,))
    if entity_game_object is None:
        raise RuntimeError("created entity has no native GameObject")
    if len(BigWorld.entities) != baseline_entity_count + 1:
        raise RuntimeError("createEntity changed registry by more than one")
    write("CREATE_RESULT entityID=%r entity=%s properties=%r" %
          (entity_id, desc(entity), properties))
    state("after-create")

    collision.bindingEntityID = entity_id
    bound_entity_id = read(collision, "bindingEntityID")
    write("COLLISION_BIND_RESULT old=%r new=%r" %
          (old_binding, bound_entity_id))
    if bound_entity_id != entity_id:
        raise RuntimeError(
            "collision binding write readback mismatch: %r != %r" %
            (bound_entity_id, entity_id))
    state("after-collision-bind")

    write("BIND_CALL contract=Transform.Bind(genuine ClientEntityMeta) "
          "transform=%s entity=%s" % (desc(transform), desc(entity)))
    CTX["bindAttempted"] = True
    result = bind(entity)
    CTX["bound"] = True
    write("BIND_RESULT result=%r" % (result,))
    state("immediate")
    snapshot = getattr(Globals, "_wj_old_weapon_visibility_snapshot", None)
    if callable(snapshot):
        snapshot("genuine-entity-bind-immediate")
    for delay, label in SAMPLES:
        callback_id = BigWorld.callback(
            delay, lambda name=label: state(name))
        CTX["sampleCallbacks"].append(callback_id)
    BigWorld.callback(ROLLBACK_DELAY,
                      lambda: cleanup("scheduled-observation-complete"))


try:
    run()
except Exception as exc:
    write("FATAL err=%r trace=%s" %
          (exc, traceback.format_exc().replace("\n", " | ")))
    if CTX.get("started"):
        try:
            cleanup("exception")
        except Exception as cleanup_exc:
            write("FATAL_CLEANUP err=%r trace=%s" %
                  (cleanup_exc,
                   traceback.format_exc().replace("\n", " | ")))
