# -*- coding: utf-8 -*-
"""One-shot OLD-client A/B for the shipped Player transform binding call.

The original ``PlayerAvatar._createPlayerGO`` calls ``player.transform.Bind(self)``,
where ``self`` is the entity, and teardown sites call ``Bind(None)``.  This probe
uses that exact argument contract and rolls the disposable runtime back with the
original unbind call after the observation window.
"""
import time
import traceback

import BigWorld
import Globals
from libclaudia.Classes import GameObject


LOG = (r"D:\Game\RosOfflineReborn\tools\logs"
       r"\OLD_NATIVE_TRANSFORM_BIND_AB.log")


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


def position(value):
    for owner in (getattr(value, "transform", None), value):
        if owner is None:
            continue
        try:
            return getattr(owner, "position")
        except Exception:
            pass
    return None


def resolve_graph_objects():
    graph = getattr(Globals, "_wj_native_player_weapon_graph", None) or {}
    player = graph.get("player") or BigWorld.player()
    player_go = graph.get("playerGO")
    if player_go is None:
        try:
            player_go = GameObject.Find("Player")
        except Exception:
            player_go = None
    behaviour = graph.get("entityBehaviour")
    appear = graph.get("appear")
    if player_go is not None:
        if behaviour is None:
            try:
                behaviour = player_go.GetComponent("PlayerAvatarBehaviour")
            except Exception:
                pass
        if appear is None:
            try:
                appear = player_go.GetComponent("PlayerFPAppear")
            except Exception:
                pass
    return player, player_go, behaviour, appear


def state(label):
    player, player_go, behaviour, appear = resolve_graph_objects()
    weapon_go = getattr(appear, "weapon_obj", None)
    parent = getattr(getattr(weapon_go, "transform", None), "parent", None)
    mc = getattr(Globals, "_ow_mc", None)
    collision = getattr(mc, "character", None)
    write(
        "STATE label=%s player=%s playerPos=%r playerGO=%s playerGOPos=%r "
        "behaviour=%s behaviourEntity=%s collision=%s collisionPos=%r "
        "hpHand=%s hpHandPos=%r weapon=%s weaponPos=%r appearEnabled=%r "
        "appearMask=%r weaponMask=%r" %
        (label, desc(player), position(player), desc(player_go),
         position(player_go), desc(behaviour),
         desc(getattr(behaviour, "entity", None)), desc(collision),
         position(collision), desc(parent), position(parent), desc(weapon_go),
         position(weapon_go), getattr(appear, "enabled", None),
         getattr(appear, "_invisibleFlag", None),
         getattr(getattr(weapon_go, "GetComponent", lambda value: None)(
             "WeaponFPAppear"), "_invisibleFlag", None)))


try:
    stream = open(LOG, "w")
    stream.write("OLD_NATIVE_TRANSFORM_BIND_AB OLD_ONLY=1\n")
    stream.close()
    player, player_go, behaviour, appear = resolve_graph_objects()
    transform = getattr(player_go, "transform", None)
    bind = getattr(transform, "Bind", None)
    state("before")
    write("CALL contract=Transform.Bind(entity) bind=%r transform=%s "
          "entity=%s behaviour=%s" %
          (bool(callable(bind)), desc(transform), desc(player), desc(behaviour)))
    if not callable(bind):
        raise RuntimeError("Player transform.Bind unavailable")
    if player is None:
        raise RuntimeError("Player entity unavailable")
    result = bind(player)
    write("CALL_RESULT result=%r" % (result,))
    state("immediate")
    snapshot = getattr(Globals, "_wj_old_weapon_visibility_snapshot", None)
    if callable(snapshot):
        snapshot("transform-bind-immediate")
    BigWorld.callback(0.25, lambda: state("after-0.25s"))
    BigWorld.callback(1.0, lambda: state("after-1.0s"))

    def rollback():
        try:
            state("before-unbind")
            unbind_result = bind(None)
            write("ROLLBACK contract=Transform.Bind(None) result=%r" %
                  (unbind_result,))
            state("after-unbind")
        except Exception as rollback_exc:
            write("ROLLBACK_FATAL err=%r trace=%s" %
                  (rollback_exc,
                   traceback.format_exc().replace("\n", " | ")))

    BigWorld.callback(1.25, rollback)
except Exception as exc:
    write("FATAL err=%r trace=%s" %
          (exc, traceback.format_exc().replace("\n", " | ")))
