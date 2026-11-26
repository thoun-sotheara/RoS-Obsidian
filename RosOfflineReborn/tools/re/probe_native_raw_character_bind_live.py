# -*- coding: utf-8 -*-
"""Bounded OLD-client A/B for CTransform's raw Character provider.

The OLD native converter accepts ``collision.Character`` directly.  This probe
binds the detached native Player root to the already-authoritative battle
collision, records several frames, then uses the shipped ``Bind(None)``
teardown.  It never creates a second collision or writes a transform.
"""
import time
import traceback

import BigWorld
import Globals
from libclaudia.Classes import GameObject


LOG = (r"D:\Game\RosOfflineReborn\tools\logs"
       r"\OLD_NATIVE_RAW_CHARACTER_BIND_AB.log")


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
        return repr(value)[:160]


def value(owner, name):
    try:
        return getattr(owner, name)
    except Exception as exc:
        return "<error %r>" % (exc,)


def position(owner):
    for candidate in (getattr(owner, "transform", None), owner):
        if candidate is None:
            continue
        try:
            return getattr(candidate, "position")
        except Exception:
            pass
    return None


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


def state(label):
    graph, player_go, appear, battle_character, collision = resolve()
    weapon = getattr(appear, "weapon_obj", None)
    hp_hand = getattr(getattr(weapon, "transform", None), "parent", None)
    model = getattr(appear, "underlyingModel", None)
    fallback = getattr(battle_character, "model", None)
    camera = getattr(battle_character, "camera", None)
    target = getattr(graph.get("cameraController"), "target", None)
    write(
        "STATE label=%s graphReady=%r playerGO=%s playerGOPos=%r "
        "model=%s modelPos=%r hpHand=%s hpHandPos=%r weapon=%s weaponPos=%r "
        "collision=%s collisionPos=%r collisionBindingEntityID=%r "
        "collisionBindingOffset=%r fallback=%s fallbackPos=%r "
        "camera=%s cameraPos=%r cameraTarget=%s cameraTargetPos=%r" %
        (label, graph.get("ready"), desc(player_go), position(player_go),
         desc(model), position(model), desc(hp_hand), position(hp_hand),
         desc(weapon), position(weapon), desc(collision), position(collision),
         value(collision, "bindingEntityID"), value(collision, "bindingOffset"),
         desc(fallback), position(fallback), desc(camera), position(camera),
         desc(target), position(target)))


def run():
    try:
        stream = open(LOG, "w")
        stream.write("OLD_NATIVE_RAW_CHARACTER_BIND_AB OLD_ONLY=1\n")
        stream.close()
    except Exception:
        pass
    graph, player_go, appear, battle_character, collision = resolve()
    transform = getattr(player_go, "transform", None)
    bind = getattr(transform, "Bind", None)
    state("before")
    write("CALL contract=Transform.Bind(raw collision.Character) bind=%r "
          "transform=%s collision=%s" %
          (bool(callable(bind)), desc(transform), desc(collision)))
    if player_go is None or collision is None or not callable(bind):
        raise RuntimeError("Player root, active collision, or Bind unavailable")
    result = bind(collision)
    Globals._wj_raw_character_bind_ab_active = True
    write("CALL_RESULT result=%r" % (result,))
    state("immediate")
    snapshot = getattr(Globals, "_wj_old_weapon_visibility_snapshot", None)
    if callable(snapshot):
        snapshot("raw-character-bind-immediate")
    for delay, label in ((0.25, "after-0.25s"), (1.0, "after-1.0s"),
                         (2.5, "after-2.5s"), (5.0, "after-5.0s")):
        BigWorld.callback(delay, lambda name=label: state(name))

    def rollback():
        try:
            state("before-unbind")
            result = bind(None)
            write("ROLLBACK contract=Transform.Bind(None) result=%r" %
                  (result,))
            state("after-unbind")
        except Exception as exc:
            write("ROLLBACK_FATAL err=%r trace=%s" %
                  (exc, traceback.format_exc().replace("\n", " | ")))
        try:
            Globals._wj_raw_character_bind_ab_active = False
        except Exception:
            pass

    BigWorld.callback(7.0, rollback)


try:
    run()
except Exception as exc:
    write("FATAL err=%r trace=%s" %
          (exc, traceback.format_exc().replace("\n", " | ")))
