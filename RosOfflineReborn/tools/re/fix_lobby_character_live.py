# -*- coding: utf-8 -*-
# Live helper: clear late resolved-part lobby fallback and rebuild the genuine UIMain character once.
import sys, traceback
LOG = r"D:\Game\RosOfflineReborn\tools\servers\logs\FIX_LOBBY_CHARACTER_LIVE.txt"


def log(s):
    try:
        f = open(LOG, "a"); f.write(str(s) + "\n"); f.close()
    except Exception:
        pass


def find_uimain(uiMgr):
    try:
        d = getattr(uiMgr, '_UIMgr____all_ui__', None) or {}
        for kk, v in (d.items() if hasattr(d, 'items') else []):
            if getattr(getattr(v, '__class__', None), '__name__', '') == 'UIMain':
                return v
    except Exception:
        pass
    for a in dir(uiMgr):
        try: vv = getattr(uiMgr, a, None)
        except Exception: continue
        if hasattr(vv, 'items'):
            try:
                for kk, v in vv.items():
                    if getattr(getattr(v, '__class__', None), '__name__', '') == 'UIMain':
                        return v
            except Exception:
                pass
    return None


try:
    import Globals as g
    uiMgr = g.uiMgr
    inst = find_uimain(uiMgr)
    log("[uimain=%r]" % (inst,))

    pos = (1.0, -11.0, -26.0)
    idle = 'login_idle_02'
    try:
        from shared import legacyProperties as LP
        conf = LP.getSelectcharacterData(1)
        p = getattr(conf, 'CHARACTER_POS', None)
        if p:
            pos = (p[0], p[1], p[2])
        i = getattr(conf, 'IDLE_ANIM_NAME', None)
        if i:
            idle = i
    except Exception as e:
        log("[row1 transform read skip %r]" % (e,))

    ns = {}
    execfile(r"D:\Game\RosOfflineReborn\tools\cc_model.py", ns)
    build = ns.get('build')
    if callable(build):
        build(male=True, pos=pos, anim=idle)
        log("[merged-base lobby rebuild dispatched pos=%r idle=%r]" % (pos, idle))
    else:
        log("[cc_model build missing]")
except Exception as e:
    log("[fatal %r]\n%s" % (e, traceback.format_exc()))
