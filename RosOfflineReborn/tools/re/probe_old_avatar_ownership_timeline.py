# -*- coding: utf-8 -*-
"""Read-only OLD PlayerAvatar ownership timeline across create and battle entry."""


def _old_avatar_ownership_timeline_install():
    import os
    import time
    import traceback

    import BigWorld
    import Globals as globals_module

    log_path = (r"D:\Game\RosOfflineReborn\tools\servers\logs"
                r"\OLD_AVATAR_OWNERSHIP_TIMELINE_%s.log" % os.getpid())
    sample = [0]

    def write(message):
        try:
            handle = open(log_path, "a")
            handle.write(str(message) + "\n")
            handle.close()
        except Exception:
            pass

    def describe(value):
        if value is None:
            return "None"
        return "type=%s module=%s repr=%r fixedDict=%r" % (
            type(value).__name__, getattr(type(value), "__module__", None),
            value, getattr(value, "fixedDict", "<absent>"))

    def active_ui_names():
        manager = getattr(globals_module, "uiMgr", None)
        if manager is None:
            return []
        for name in ("____all_ui__", "_UIMgr__all_ui", "all_ui"):
            value = getattr(manager, name, None)
            if value is not None:
                try:
                    return list(value)
                except Exception:
                    try:
                        return list(value.keys())
                    except Exception:
                        return []
        return []

    def tick():
        sample[0] += 1
        try:
            player = BigWorld.player()
            fields = []
            for name in ("baseCharacterType", "characterType", "campType",
                         "dtsCurWeapon", "dtsWeapon0", "dtsWeapon1",
                         "dtsWeapon2", "dtsItemPackage"):
                try:
                    fields.append("%s={%s}" % (name, describe(getattr(player, name))))
                except Exception as exc:
                    fields.append("%s=ERROR(%r)" % (name, exc))
            battle_character = getattr(globals_module, "_ow_mc", None)
            write("sample=%02d time=%.6f player=%s module=%s id=%r inWorld=%r "
                  "spaceID=%r phase=%r ui=%r battleCharacter=%r realReady=%r "
                  "realKind=%r realEntityIsPlayer=%r realErr=%r %s" % (
                      sample[0], time.time(), type(player).__name__,
                      getattr(type(player), "__module__", None),
                      getattr(player, "id", None), getattr(player, "inWorld", None),
                      getattr(player, "spaceID", None),
                      getattr(globals_module, "_flow_phase", None), active_ui_names(),
                      battle_character,
                      getattr(battle_character, "_real_appear_ready", None),
                      getattr(battle_character, "_real_appear_kind", None),
                      getattr(battle_character, "_real_appear_entity", None) is player,
                      getattr(battle_character, "_real_appear_err", None),
                      " ".join(fields)))
        except Exception as exc:
            write("sample=%02d ERROR %r\n%s" %
                  (sample[0], exc, traceback.format_exc()))
        if sample[0] < 40:
            BigWorld.callback(0.25, tick)
        else:
            write("complete samples=%d" % sample[0])

    write("===== OLD Avatar ownership timeline =====")
    BigWorld.callback(0.0, tick)


_old_avatar_ownership_timeline_install()
del _old_avatar_ownership_timeline_install
