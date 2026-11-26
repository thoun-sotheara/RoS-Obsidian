# -*- coding: utf-8 -*-
"""Read-only snapshot of genuine OLD PlayerAvatar battle-facing properties."""


def _old_genuine_avatar_battle_properties_probe():
    import os
    import traceback

    log_path = (r"D:\Game\RosOfflineReborn\tools\servers\logs"
                r"\OLD_GENUINE_AVATAR_BATTLE_PROPERTIES_%s.log" % os.getpid())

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

    write("===== genuine Avatar battle properties =====")
    try:
        import BigWorld
        import Globals as globals_module

        player = BigWorld.player()
        write("player type=%s module=%s id=%r inWorld=%r spaceID=%r" %
              (type(player).__name__, getattr(type(player), "__module__", None),
               getattr(player, "id", None), getattr(player, "inWorld", None),
               getattr(player, "spaceID", None)))
        for name in ("campType", "baseCharacterType", "characterType",
                     "battleState", "identityType", "dtsCurWeapon",
                     "dtsWeapon0", "dtsWeapon1", "dtsWeapon2", "dtsWeapon3",
                     "dtsWeapon4", "dtsWeapon9", "dtsItemPackage"):
            try:
                write("%s %s" % (name, describe(getattr(player, name))))
            except Exception as exc:
                write("%s ERROR %r" % (name, exc))
        battle_character = getattr(globals_module, "_ow_mc", None)
        write("battleCharacter=%r realReady=%r realGO=%r realErr=%r" %
              (battle_character,
               getattr(battle_character, "_real_appear_ready", None),
               getattr(battle_character, "_real_appear_go", None),
               getattr(battle_character, "_real_appear_err", None)))
    except Exception as exc:
        write("ERROR %r\n%s" % (exc, traceback.format_exc()))


_old_genuine_avatar_battle_properties_probe()
del _old_genuine_avatar_battle_properties_probe
