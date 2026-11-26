# -*- coding: utf-8 -*-
# Live apply for UIMain lobby button fixes without rebuilding the whole lobby.
import sys, traceback

LOG = r"D:\Game\RosOfflineReborn\tools\servers\logs\UIMAIN_BUTTON_FIX_LIVE.txt"
MAIN = r"D:\Game\RosOfflineReborn\tools\cc_mainlobby.py"


def log(s):
    try:
        f = open(LOG, "a")
        f.write(str(s) + "\n")
        f.close()
    except Exception:
        pass


def find_inst(cls):
    if cls is None:
        return None
    try:
        import gc
        for o in gc.get_objects():
            try:
                if isinstance(o, cls):
                    return o
            except Exception:
                pass
    except Exception:
        pass
    return None


try:
    log("")
    log("================ UIMAIN BUTTON FIX LIVE ================")
    sys._ros_mainlobby_done = True
    ns = {}
    execfile(MAIN, ns)

    import Globals as g
    try: import BigWorld
    except Exception: BigWorld = None
    stub = None
    try:
        stub = BigWorld.player() if BigWorld is not None else None
    except Exception:
        stub = None

    m = __import__('ui.UIMain', fromlist=['UIMain'])
    UIMain = getattr(m, 'UIMain', None)
    UIModes = getattr(m, 'UIModes', None)
    log("[classes] UIMain=%r UIModes=%r stub=%r" % (UIMain, UIModes, stub))

    for nm, args in (
        ('_enable_hall_touch_filters', (g,)),
        ('_seed_entrance_switches', ()),
        ('_patch_uimain_missing_handlers', (UIMain,)),
        ('_preimport_settings', ()),
        ('_patch_activity_autofill', ()),
        ('_preimport_controllers', ()),
        ('_patch_mall_supply_autofill', ()),
        ('_patch_chat_cache', ()),
        ('_patch_new_recharge', ()),
    ):
        fn = ns.get(nm)
        if callable(fn):
            try:
                fn(*args)
                log("[applied] %s" % nm)
            except Exception as e:
                log("[apply ERR] %s %r\n%s" % (nm, e, traceback.format_exc()))
        else:
            log("[missing fn] %s" % nm)

    inst = find_inst(UIMain)
    log("[uimain inst] %r" % (inst,))
    if inst is not None:
        try:
            # Rebuild cached bindings after adding the missing commander delegate. Existing path bindings are
            # overwritten by WidgetTouchesBinder.SetBinding in this OLD UIBase path.
            inst._add_btn_binder()
            log("[uimain _add_btn_binder replayed]")
        except Exception as e:
            log("[uimain _add_btn_binder replay ERR %r]" % e)
        try:
            fn = getattr(inst, 'refreshQuickMessage', None)
            if callable(fn):
                fn()
                log("[refreshQuickMessage OK]")
        except Exception as e:
            log("[refreshQuickMessage ERR %r]" % e)

    if UIModes is not None:
        modes = find_inst(UIModes)
        log("[uimodes inst] %r (Start/Ready force intentionally disabled)" % (modes,))

    log("[done]")
except Exception as e:
    log("[fatal %r]\n%s" % (e, traceback.format_exc()))
