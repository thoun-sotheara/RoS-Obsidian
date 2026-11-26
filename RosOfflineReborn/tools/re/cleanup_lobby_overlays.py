# -*- coding: utf-8 -*-
LOG = r'D:/Game/RosOfflineReborn/tools/servers/logs/CLEANUP_LOBBY_OVERLAYS.txt'


def log(msg):
    try:
        f = open(LOG, 'a'); f.write(str(msg) + '\n'); f.close()
    except Exception:
        pass


def active_ui(uiMgr):
    try:
        return list(getattr(uiMgr, '____all_ui__', []))
    except Exception:
        return []


def cleanup():
    try:
        import Globals
        uiMgr = Globals.uiMgr
        before = active_ui(uiMgr)
        removed = []
        for nm in ('UILoading', 'UILoadingPanel', 'UILoadingScene',
                   'UIAdvertisementCenter', 'UIFirstPayEntrance', 'UIAnnounce',
                   'UIDialog', 'UICommonConfirm', 'UIMessageBox'):
            for meth in ('leave_ui', 'destroy_ui'):
                try:
                    fn = getattr(uiMgr, meth, None)
                    if callable(fn):
                        fn(nm)
                        removed.append('%s.%s' % (meth, nm))
                except Exception:
                    pass
        after = active_ui(uiMgr)
        log('[cleanup before=%r removed=%r after=%r]' % (before, removed, after))
    except Exception as e:
        log('[cleanup error %r]' % e)


cleanup()
try:
    import BigWorld
    BigWorld.callback(0.8, cleanup)
    BigWorld.callback(2.0, cleanup)
    BigWorld.callback(5.0, cleanup)
except Exception:
    pass
