# -*- coding: utf-8 -*-
# Undo the broken Start+Ready force from the previous UIMain button pass.
import sys, traceback

import os

def _get_tools_dir():
    if '__file__' in globals() and __file__:
        d = os.path.dirname(os.path.abspath(__file__))
        if os.path.basename(d).lower() in ('re', 'servers'):
            return os.path.dirname(d)
        return d
    cwd = os.path.abspath(os.getcwd())
    if os.path.basename(cwd).lower() == 'ros':
        return os.path.normpath(os.path.join(cwd, '..', 'tools'))
    if os.path.exists(os.path.join(cwd, 'tools')):
        return os.path.join(cwd, 'tools')
    return cwd

_TOOLS_DIR = _get_tools_dir()
LOG = os.path.join(_TOOLS_DIR, 'servers', 'logs', 'UNDO_UIMAIN_START_READY.txt')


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


def call_bool(widget, names, val):
    for nm in names:
        try:
            fn = getattr(widget, nm, None)
            if callable(fn):
                fn(val)
        except Exception:
            pass


try:
    log("")
    log("================ UNDO UIMAIN START/READY ================")
    try:
        import BigWorld
    except Exception:
        BigWorld = None
    m = __import__('ui.UIMain', fromlist=['UIMain', 'UIModes'])
    UIModes = getattr(m, 'UIModes', None)
    log("[UIModes=%r]" % (UIModes,))

    if UIModes is not None:
        fn = getattr(UIModes, 'onGoEvent', None)
        if callable(fn) and getattr(fn, '_cc_start_wire', False):
            orig = None
            try:
                names = list(getattr(fn, 'func_code', None).co_freevars)
                cells = list(getattr(fn, 'func_closure', None) or [])
                if 'orig' in names:
                    orig = cells[names.index('orig')].cell_contents
            except Exception as e:
                log("[restore onGoEvent closure read ERR %r]" % e)
            if callable(orig):
                UIModes.onGoEvent = orig
                log("[restored original UIModes.onGoEvent]")
            else:
                log("[original UIModes.onGoEvent not found; leaving current method]")

    try:
        pp = BigWorld.player() if BigWorld is not None else None
        base = getattr(pp, 'base', None)
        for nm in ('createHallTeam', 'getReadyForBattleGround', 'matchBattleGround',
                   'match', 'changeHallTeamMapGroup', 'changeHallTeamMatchingRandom'):
            try:
                if base is not None and nm in getattr(base, '__dict__', {}):
                    delattr(base, nm)
                    log("[removed stub base.%s override]" % nm)
            except Exception as e:
                log("[remove base.%s ERR %r]" % (nm, e))
    except Exception as e:
        log("[remove base overrides ERR %r]" % e)

    inst = find_inst(UIModes)
    log("[UIModes inst=%r]" % (inst,))
    if inst is not None:
        for nm in ('_refresh_ui_leader', '_refresh_ready', '_refresh_no_leader_show'):
            try:
                fn = getattr(inst, nm, None)
                if callable(fn):
                    fn()
                    log("[called %s]" % nm)
            except Exception as e:
                log("[call %s ERR %r]" % (nm, e))

        # Solo fallback should show Start, not Ready. Keep the container alone; only hide the ready buttons.
        for attr in ('b_ready', 'b_undo_ready'):
            w = getattr(inst, attr, None)
            if w is not None:
                call_bool(w, ('setVisible', 'setTouchEnabled', 'setEnabled', 'setBright'), False)
                log("[hid %s]" % attr)
        for attr in ('b_start', 'b_go'):
            w = getattr(inst, attr, None)
            if w is not None:
                call_bool(w, ('setVisible', 'setTouchEnabled', 'setEnabled', 'setBright'), True)
                log("[kept %s visible]" % attr)
    log("[done]")
except Exception as e:
    log("[fatal %r]\n%s" % (e, traceback.format_exc()))
