# -*- coding: utf-8 -*-
"""Bounded OLD-only create/destroy probe for a genuine ClientTeammate entity.

This tests whether the native no-space id (0) can host a client-only spatial
entity in the offline battle.  It does not bind the Player transform or alter
the active collision.
"""
import time
import traceback

import BigWorld
import Globals


LOG = (r"D:\Game\RosOfflineReborn\tools\logs"
       r"\OLD_CLIENT_ENTITY_CREATE_AB.log")


def write(message):
    try:
        stream = open(LOG, "a")
        stream.write("%.6f %s\n" % (time.time(), message))
        stream.close()
    except Exception:
        pass


def render(value, limit=500):
    try:
        text = repr(value)
    except Exception as exc:
        text = "<repr-error %r>" % (exc,)
    return text[:limit]


def entity_state(label, entity_id):
    entities = getattr(BigWorld, "entities", None)
    entity = None
    try:
        entity = entities.get(entity_id)
    except Exception:
        pass
    fields = {}
    for name in ("id", "spaceID", "position", "direction", "yaw",
                 "vehicleID", "inWorld", "ownerID", "nickname",
                 "nationalFlag", "gameObject"):
        try:
            fields[name] = getattr(entity, name)
        except Exception as exc:
            fields[name] = "<error %r>" % (exc,)
    write("STATE label=%s entityID=%r entity=%s fields=%s entitiesLen=%r" %
          (label, entity_id, render(entity), render(fields, 2500),
           len(entities) if entities is not None else None))


try:
    stream = open(LOG, "w")
    stream.write("OLD_CLIENT_ENTITY_CREATE_AB OLD_ONLY=1\n")
    stream.close()
    battle_character = getattr(Globals, "_ow_mc", None)
    collision = getattr(battle_character, "character", None)
    collision_position = getattr(collision, "position", None)
    if collision_position is None:
        raise RuntimeError("active collision position unavailable")
    position = (float(collision_position.x), float(collision_position.y),
                float(collision_position.z))
    properties = {
        "ownerID": int(getattr(BigWorld.player(), "id", 0) or 0),
        "nickname": "Survivor",
        "nationalFlag": "",
    }
    write("BEFORE entitiesLen=%r collision=%s position=%s properties=%s" %
          (len(BigWorld.entities), render(collision), render(position),
           render(properties)))
    entity_id = BigWorld.createEntity(
        "ClientTeammate", 0, 0, position, (0.0, 0.0, 0.0), properties)
    Globals._wj_client_entity_create_ab_id = entity_id
    write("CREATE_RESULT entityID=%r type=%s" %
          (entity_id, type(entity_id).__name__))
    entity_state("immediate", entity_id)
    BigWorld.callback(0.25, lambda: entity_state("after-0.25s", entity_id))
    BigWorld.callback(1.0, lambda: entity_state("after-1.0s", entity_id))

    def cleanup():
        try:
            entity_state("before-destroy", entity_id)
            result = BigWorld.destroyEntity(entity_id)
            write("DESTROY_RESULT %r" % (result,))
            entity_state("after-destroy", entity_id)
        except Exception as exc:
            write("DESTROY_FATAL %r trace=%s" %
                  (exc, traceback.format_exc().replace("\n", " | ")))
        try:
            del Globals._wj_client_entity_create_ab_id
        except Exception:
            pass

    BigWorld.callback(2.0, cleanup)
except Exception as exc:
    write("FATAL %r trace=%s" %
          (exc, traceback.format_exc().replace("\n", " | ")))
