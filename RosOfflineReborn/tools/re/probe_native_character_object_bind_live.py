# -*- coding: utf-8 -*-
"""Disposable OLD-client A/B for the engine CharacterObject transform provider.

This does not install gameplay behavior.  It binds the detached native Player
root to the already-authoritative fallback collision for a bounded observation
window, then calls the shipped ``Transform.Bind(None)`` rollback.
"""
import time
import traceback

import BigWorld
import Globals
from libclaudia.Classes import GameObject, Vector3
from libclaudia.Classes.Transform import CharacterObject


LOG = (r"D:\Game\RosOfflineReborn\tools\logs"
       r"\OLD_NATIVE_CHARACTER_OBJECT_BIND_AB.log")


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


def resolve():
    player_go = GameObject.Find("Player")
    appear = None
    if player_go is not None:
        try:
            appear = player_go.GetComponent("PlayerFPAppear")
        except Exception:
            pass
    battle_character = getattr(Globals, "_ow_mc", None)
    collision = getattr(battle_character, "character", None)
    return player_go, appear, battle_character, collision


def state(label):
    player_go, appear, battle_character, collision = resolve()
    weapon = getattr(appear, "weapon_obj", None)
    parent = getattr(getattr(weapon, "transform", None), "parent", None)
    write(
        "STATE label=%s playerGO=%s playerGOPos=%r appear=%s "
        "battleCharacter=%s collision=%s collisionPos=%r hpHand=%s "
        "hpHandPos=%r weapon=%s weaponPos=%r" %
        (label, desc(player_go), position(player_go), desc(appear),
         desc(battle_character), desc(collision), position(collision),
         desc(parent), position(parent), desc(weapon), position(weapon)))


try:
    stream = open(LOG, "w")
    stream.write("OLD_NATIVE_CHARACTER_OBJECT_BIND_AB OLD_ONLY=1\n")
    stream.close()
    player_go, appear, battle_character, collision = resolve()
    transform = getattr(player_go, "transform", None)
    bind = getattr(transform, "Bind", None)
    state("before")
    if player_go is None or collision is None or not callable(bind):
        raise RuntimeError("required Player root/collision/Bind unavailable")
    offset = Vector3(0.0, 0.0, 0.0)
    provider = CharacterObject(collision, offset)
    Globals._wj_character_object_bind_ab_provider = provider
    write("PROVIDER value=%s collision=%s offset=%r" %
          (desc(provider), desc(collision), offset))
    result = bind(provider)
    write("CALL contract=Transform.Bind(CharacterObject(character, offset)) "
          "result=%r" % (result,))
    state("immediate")
    BigWorld.callback(0.25, lambda: state("after-0.25s"))
    BigWorld.callback(1.0, lambda: state("after-1.0s"))
    BigWorld.callback(4.0, lambda: state("after-4.0s"))
    BigWorld.callback(6.0, lambda: state("after-6.0s"))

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
            del Globals._wj_character_object_bind_ab_provider
        except Exception:
            pass

    BigWorld.callback(7.0, rollback)
except Exception as exc:
    write("FATAL err=%r trace=%s" %
          (exc, traceback.format_exc().replace("\n", " | ")))
