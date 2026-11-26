# -*- coding: utf-8 -*-
"""Reversible OLD-only Transform.Bind capability check for a base PlayerAvatar."""
from __future__ import print_function

import os
import time
import traceback

import BigWorld


LOG_DIR = (r"D:\Game\RosOfflineReborn\tools\logs")
LOG_PATH = os.path.join(
    LOG_DIR, "OLD_BASE_AVATAR_TRANSFORM_BIND_AB_%d.log" % os.getpid())
stream = open(LOG_PATH, "w")
state = {"transform": None, "player": None, "bound": False, "closed": False}


def write(message):
    if state["closed"]:
        return
    stream.write("%.6f %s\n" % (time.time(), message))
    stream.flush()


def value(owner, name, default=None):
    try:
        return getattr(owner, name)
    except Exception:
        return default


def snapshot(label):
    player = state["player"]
    transform = state["transform"]
    write(
        "SNAPSHOT label=%s playerType=%s playerID=%r playerPosition=%r "
        "inWorld=%r spaceID=%r rootPosition=%r rootLocalPosition=%r "
        "rootEntityIsPlayer=%r bound=%r" % (
            label, type(player).__name__ if player is not None else None,
            value(player, "id"), value(player, "position"),
            value(player, "inWorld"), value(player, "spaceID"),
            value(transform, "position"), value(transform, "localPosition"),
            value(value(player, "gameObject"), "entity") is player,
            state["bound"]))


def cleanup():
    try:
        snapshot("before-unbind")
        result = state["transform"].Bind(None)
        state["bound"] = False
        write("UNBIND_RESULT contract=Transform.Bind(None) result=%r" %
              (result,))
        snapshot("after-unbind")
    except Exception as error:
        write("UNBIND_ERROR error=%r trace=%s" %
              (error, traceback.format_exc().replace("\n", "\\n")))
    finally:
        write("DONE")
        stream.close()
        state["closed"] = True


def sample_two():
    snapshot("bound-frame-2")
    cleanup()


def sample_one():
    snapshot("bound-frame-1")
    BigWorld.callback(0.2, sample_two)


def run():
    player = BigWorld.player()
    if (player is None or type(player).__name__ != "PlayerAvatar" or
            bool(value(player, "_cc_stub", False))):
        raise RuntimeError("requires genuine base PlayerAvatar")
    game_object = value(player, "gameObject")
    transform = value(game_object, "transform")
    if game_object is None or transform is None:
        raise RuntimeError("PlayerAvatar GameObject/Transform missing")
    if value(game_object, "entity") is not player:
        raise RuntimeError("PlayerAvatar GameObject entity mismatch")
    state["player"] = player
    state["transform"] = transform
    snapshot("before-bind")
    write("BIND_CALL contract=Transform.Bind(genuine base PlayerAvatar) player=%r" %
          (player,))
    try:
        result = transform.Bind(player)
        state["bound"] = True
        write("BIND_RESULT result=%r" % (result,))
        snapshot("after-bind")
        BigWorld.callback(0.2, sample_one)
    except Exception as error:
        write("BIND_ERROR error=%r trace=%s" %
              (error, traceback.format_exc().replace("\n", "\\n")))
        write("DONE")
        stream.close()
        state["closed"] = True


try:
    run()
except Exception as error:
    write("PROBE_ERROR error=%r trace=%s" %
          (error, traceback.format_exc().replace("\n", "\\n")))
    write("DONE")
    stream.close()
    state["closed"] = True
