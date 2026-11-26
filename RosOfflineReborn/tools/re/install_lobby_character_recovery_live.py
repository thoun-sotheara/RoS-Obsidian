# -*- coding: utf-8 -*-
# Live watchdog: if the UIMain lobby loses its dataosha character, rebuild one merged animated base.
import sys, traceback

LOG = r"D:\Game\RosOfflineReborn\tools\servers\logs\LOBBY_CHARACTER_RECOVERY_LIVE.txt"


def log(s):
    try:
        f = open(LOG, "a")
        f.write(str(s) + "\n")
        f.close()
    except Exception:
        pass


def active_ui(g):
    try:
        return list(getattr(g.uiMgr, '____all_ui__', []))
    except Exception:
        return []


def scene(g):
    try:
        sc = getattr(g, 'loginScene', None)
        if sc is not None:
            return sc
        import world as W
        return W.get_active_scene()
    except Exception:
        return None


def has_dataosha(sc):
    found = []
    try:
        for m in list(sc.get_models()):
            try:
                fn = m.get_file_path() if hasattr(m, 'get_file_path') else getattr(m, 'filename', '')
            except Exception:
                fn = ''
            s = str(fn)
            if 'dataosha' in s:
                visible = '?'
                try: visible = getattr(m, 'visible', '?')
                except Exception: pass
                found.append((s, visible))
    except Exception as e:
        log("[scan ERR %r]" % e)
    return found


def rebuild(reason):
    try:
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
            log("[transform read skip %r]" % e)
        ns = {}
        execfile(r"D:\Game\RosOfflineReborn\tools\cc_model.py", ns)
        build = ns.get('build')
        if callable(build):
            build(male=True, pos=pos, anim=idle)
            log("[rebuild dispatched reason=%r pos=%r idle=%r]" % (reason, pos, idle))
            return True
        log("[rebuild failed: cc_model.build missing]")
    except Exception as e:
        log("[rebuild ERR %r]\n%s" % (e, traceback.format_exc()))
    return False


try:
    log("")
    log("================ LOBBY CHARACTER RECOVERY LIVE ================")
    import Globals as g
    import BigWorld
    ticks = {'n': 0}

    def check():
        ticks['n'] += 1
        try:
            sc = scene(g)
            found = has_dataosha(sc) if sc is not None else []
            log("[check %d active=%r found=%d %r]" % (ticks['n'], active_ui(g), len(found), found[:4]))
            if 'UIMain' in active_ui(g) and not found:
                rebuild('watchdog-no-dataosha')
            if ticks['n'] < 6:
                BigWorld.callback(3.0, check)
        except Exception as e:
            log("[check fatal %r]\n%s" % (e, traceback.format_exc()))

    # Rebuild immediately if missing, then re-check a few times because some UIs destroy/re-show lobby models.
    BigWorld.callback(0.0, check)
except Exception as e:
    log("[fatal %r]\n%s" % (e, traceback.format_exc()))
