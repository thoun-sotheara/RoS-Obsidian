# -*- coding: utf-8 -*-
"""Read-only OLD-client census for the native client-entity API."""
import time
import traceback

import BigWorld
import Globals


LOG = (r"D:\Game\RosOfflineReborn\tools\logs"
       r"\OLD_CREATE_ENTITY_API_SNAPSHOT.log")


def write(message):
    try:
        stream = open(LOG, "a")
        stream.write("%.6f %s\n" % (time.time(), message))
        stream.close()
    except Exception:
        pass


def render(value, limit=1200):
    try:
        text = repr(value)
    except Exception as exc:
        text = "<repr-error %r>" % (exc,)
    return text[:limit]


try:
    stream = open(LOG, "w")
    stream.write("OLD_CREATE_ENTITY_API_SNAPSHOT OLD_ONLY=1 READ_ONLY=1\n")
    stream.close()
    player = BigWorld.player()
    entities = getattr(BigWorld, "entities", None)
    create = getattr(BigWorld, "createEntity", None)
    destroy = getattr(BigWorld, "destroyEntity", None)
    write("ROOT player=%s entitiesType=%s entitiesLen=%r entities=%s" %
          (render(player), type(entities).__name__,
           len(entities) if entities is not None else None, render(entities)))
    write("API create=%s type=%s doc=%s destroy=%s destroyDoc=%s" %
          (render(create), type(create).__name__,
           render(getattr(create, "__doc__", None)), render(destroy),
           render(getattr(destroy, "__doc__", None))))
    names = [name for name in dir(BigWorld)
             if any(token in name.lower()
                    for token in ("entity", "space", "player"))]
    write("BIGWORLD_NAMES %s" % render(names, 4000))
    player_fields = {}
    for name in ("id", "spaceID", "position", "direction", "yaw",
                 "vehicleID", "inWorld", "gameObject"):
        try:
            player_fields[name] = getattr(player, name)
        except Exception as exc:
            player_fields[name] = "<error %r>" % (exc,)
    write("PLAYER_FIELDS %s" % render(player_fields, 3000))
    try:
        module = __import__("entities.ClientTeammate", fromlist=["*"])
        class_fields = {}
        for name in dir(module):
            try:
                value = getattr(module, name)
                if isinstance(value, type):
                    class_fields[name] = sorted(vars(value).keys())
            except Exception:
                pass
        write("CLIENT_TEAMMATE module=%s classes=%s" %
              (render(module), render(class_fields, 8000)))
    except Exception as exc:
        write("CLIENT_TEAMMATE_IMPORT_ERR %r" % (exc,))
    space_entity = getattr(Globals, "spaceEntity", None)
    space_fields = {}
    for name in ("id", "spaceID", "entityID", "mapID", "position"):
        try:
            own = getattr(space_entity, "__dict__", {})
            space_fields[name] = own.get(name, "<absent>")
        except Exception as exc:
            space_fields[name] = "<error %r>" % (exc,)
    scene = getattr(Globals, "_wj_scene", None)
    scene_fields = {}
    for name in ("id", "spaceID", "name"):
        try:
            scene_fields[name] = getattr(scene, name)
        except Exception as exc:
            scene_fields[name] = "<error %r>" % (exc,)
    write("GLOBALS mapID=%r flowPhase=%r spaceEntity=%s spaceFields=%s "
          "scene=%s sceneFields=%s" %
          (getattr(Globals, "MAP_ID", None),
           getattr(Globals, "_flow_phase", None), render(space_entity),
           render(space_fields), render(scene), render(scene_fields)))
except Exception as exc:
    write("FATAL %r trace=%s" %
          (exc, traceback.format_exc().replace("\n", " | ")))
