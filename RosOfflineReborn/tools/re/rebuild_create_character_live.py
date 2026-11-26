# -*- coding: utf-8 -*-
# Live helper: rebuild the create-screen character with cc_model.py.
import sys, traceback
LOG = r"D:\Game\RosOfflineReborn\tools\servers\logs\REBUILD_CREATE_CHARACTER.txt"


def log(s):
    try:
        f = open(LOG, "a"); f.write(str(s) + "\n"); f.close()
    except Exception:
        pass


try:
    ns = {}
    execfile(r"D:\Game\RosOfflineReborn\tools\cc_model.py", ns)
    build = ns.get('build')
    male = True
    try:
        import Globals as g
        uiMgr = g.uiMgr
        for a in dir(uiMgr):
            vv = getattr(uiMgr, a, None)
            if hasattr(vv, 'items'):
                for kk, v2 in vv.items():
                    if getattr(getattr(v2, '__class__', None), '__name__', '') == 'UISelectCharacter':
                        male = bool(getattr(v2, 'male', True))
                        break
    except Exception:
        pass
    if callable(build):
        build(male=male)
        log("[rebuild dispatched male=%s]" % male)
    else:
        log("[build missing from cc_model namespace]")
except Exception as e:
    log("[fatal %r]\n%s" % (e, traceback.format_exc()))
