# -*- coding: utf-8 -*-
"""Read-only OLD client snapshot for post-create route classification."""

import gc
import os
import sys
import traceback


LOG = (r"D:\Game\RosOfflineReborn\tools\servers\logs"
       r"\OLD_POST_CREATE_ROUTE_STATE_%s.log" % os.getpid())


def write(message):
    try:
        handle = open(LOG, "a")
        handle.write(str(message) + "\n")
        handle.close()
    except Exception:
        pass


write("===== post-create route state =====")
try:
    import BigWorld
    import Globals as g
    avatar_module = __import__('entities.Avatar', fromlist=['PlayerAvatar'])
    avatar_class = getattr(avatar_module, 'PlayerAvatar')
    player = BigWorld.player()
    try:
        entity_id = int(getattr(player, 'id'))
        id_error = None
    except Exception as exc:
        entity_id = None
        id_error = repr(exc)
    try:
        instance_result = isinstance(player, avatar_class)
        instance_error = None
    except Exception as exc:
        instance_result = None
        instance_error = repr(exc)
    matching_gc = []
    for value in gc.get_objects():
        try:
            if type(value).__name__ == 'PlayerAvatar':
                matching_gc.append((id(value), repr(value),
                                    value.__class__ is avatar_class,
                                    isinstance(value, avatar_class),
                                    getattr(value, 'id', None)))
        except Exception:
            pass
    write("player repr=%r objectID=%r type=%r module=%r classID=%r" %
          (player, id(player) if player is not None else None,
           type(player).__name__ if player is not None else None,
           getattr(type(player), '__module__', None) if player is not None else None,
           id(type(player)) if player is not None else None))
    write("avatarClass=%r module=%r classID=%r classIdentity=%r "
          "isinstance=%r isinstanceError=%r" %
          (avatar_class, getattr(avatar_class, '__module__', None),
           id(avatar_class),
           (type(player) is avatar_class) if player is not None else None,
           instance_result, instance_error))
    write("stub=%r entityID=%r idError=%r inWorld=%r spaceID=%r "
          "created=%r active=%r phase=%r" %
          (getattr(player, '_cc_stub', None) if player is not None else None,
           entity_id, id_error,
           getattr(player, 'inWorld', None) if player is not None else None,
           getattr(player, 'spaceID', None) if player is not None else None,
           getattr(sys, '_ros_created', None),
           list(getattr(g.uiMgr, '____all_ui__', [])),
           getattr(g, '_flow_phase', None)))
    write("gcPlayerAvatars=%r" % (matching_gc,))
except Exception as exc:
    write("ERROR %r\n%s" % (exc, traceback.format_exc()))
