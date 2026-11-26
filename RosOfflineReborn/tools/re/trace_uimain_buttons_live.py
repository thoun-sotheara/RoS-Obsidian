# -*- coding: utf-8 -*-
# Live diagnostic for OLD UIMain lobby buttons. Inject with tools\re\inject_old.py.
import sys, traceback

LOG = r"D:\Game\RosOfflineReborn\tools\servers\logs\UIMAIN_BUTTON_TRACE.txt"


def log(s):
    try:
        f = open(LOG, "a")
        f.write(str(s) + "\n")
        f.close()
    except Exception:
        pass


def active_ui(g):
    out = []
    try:
        d = getattr(g.uiMgr, '_UIMgr____all_ui__', None) or {}
        for k, v in (d.items() if hasattr(d, 'items') else []):
            try:
                if getattr(v, 'is_active', False) or getattr(v, 'active', False):
                    out.append(str(k))
            except Exception:
                out.append(str(k))
    except Exception:
        pass
    return out


def touch_ended(args):
    if not args:
        return True
    t = args[0]
    try:
        ph = getattr(t, 'phase', None)
        if ph is None:
            return True
        try:
            from libclaudia.Classes.Input import TouchPhase
        except Exception:
            TouchPhase = None
        ended = getattr(TouchPhase, 'Ended', None) if TouchPhase is not None else None
        return ended is None or ph == ended
    except Exception:
        return True


def dump_filters(g):
    try:
        vals = []
        try:
            import ClientConsts as C
            for nm in ('UI_TOUCH_FILTER_IN_HALL', 'UI_TOUCH_FILTER_HALL_SCENE_READY'):
                if hasattr(C, nm):
                    vals.append((nm, getattr(C, nm)))
        except Exception as e:
            vals.append(('ClientConstsERR', repr(e)))
        tf = '?'
        try:
            m = __import__('libclaudia.Classes.WidgetTouchesBinder', fromlist=['WidgetTouchesBinder'])
            WTB = getattr(m, 'WidgetTouchesBinder', None)
            tf = getattr(WTB, 'touchFilters', '?')
        except Exception as e:
            tf = 'ERR %r' % (e,)
        log("[filters] consts=%r touchFilters=%r hallSceneReady=%r isInHall=%r" %
            (vals, tf, getattr(g, 'hallSceneReady', '?'), getattr(g, 'isInHall', '?')))
    except Exception as e:
        log("[filters fatal %r]" % e)


def find_uimain_class():
    try:
        m = __import__('ui.UIMain', fromlist=['UIMain'])
        return getattr(m, 'UIMain', None)
    except Exception as e:
        log("[import ui.UIMain ERR %r]" % e)
        return None


def wrap_uimain_handlers(cls):
    names = [
        'onProfileEvent', 'onFriendEvent', 'onActivitiesPressEvent',
        'onChangeClothesPressEvent', 'onMallEvent', 'onCompetitionEvent',
        'onRankEvent', 'onSettingClick', 'onBtnQuickMessage',
        'onQuickMsgBackGroundTouched', 'onWelfareBtnClicked',
        'onLimitWelfareBtnClicked', 'onEnterQuest', 'onBtnCCLiveTouch',
        'onSpiritClick', 'onGiftExchangeEvent', 'onDtsSurveyBtnEvent',
        'onAssistantBtnEvent', 'onInviteFriendEvent', 'onReturnEvent',
        'onChooseCareer', 'onCommanderBtnEvent', 'onFPSDLCDownloadBtnEvent',
        'onAutoMatchStateChange', 'onRandomMatchStateChange'
    ]
    done = []
    try:
        import Globals as g
    except Exception:
        g = None
    for nm in names:
        try:
            orig = getattr(cls, nm, None)
            if not callable(orig) or getattr(orig, '_cc_btn_trace', False):
                continue

            def mk(orig, nm):
                def wrp(self, *a, **k):
                    if touch_ended(a):
                        try:
                            log("[btn enter] %s active-before=%r" % (nm, active_ui(g) if g is not None else []))
                        except Exception:
                            pass
                    try:
                        r = orig(self, *a, **k)
                        if touch_ended(a):
                            try:
                                log("[btn exit] %s -> %r active-after=%r" %
                                    (nm, r, active_ui(g) if g is not None else []))
                            except Exception:
                                pass
                        return r
                    except Exception as e:
                        log("[btn ERR] %s %r\n%s" % (nm, e, traceback.format_exc()))
                        return None
                wrp._cc_btn_trace = True
                return wrp
            setattr(cls, nm, mk(orig, nm))
            done.append(nm)
        except Exception as e:
            log("[wrap handler %s ERR %r]" % (nm, e))
    log("[wrapped handlers] %r" % done)


def wrap_ui_mgr(g):
    try:
        uiMgr = g.uiMgr
        orig = getattr(uiMgr, 'enter_ui', None)
        if callable(orig) and not getattr(orig, '_cc_enter_trace', False):
            def enter_ui(name, *a, **k):
                log("[enter_ui call] %r args=%r active-before=%r" % (name, a, active_ui(g)))
                try:
                    r = orig(name, *a, **k)
                    log("[enter_ui ret] %r -> %r active-after=%r" % (name, r, active_ui(g)))
                    return r
                except Exception as e:
                    log("[enter_ui ERR] %r %r\n%s" % (name, e, traceback.format_exc()))
                    raise
            enter_ui._cc_enter_trace = True
            uiMgr.enter_ui = enter_ui
            log("[wrapped uiMgr.enter_ui]")
        for nm in ('systemJumpTip', 'showGlobalTip'):
            orig2 = getattr(uiMgr, nm, None)
            if callable(orig2) and not getattr(orig2, '_cc_tip_trace', False):
                def mk(orig2, nm):
                    def wrp(*a, **k):
                        log("[%s] args=%r" % (nm, a))
                        try:
                            return orig2(*a, **k)
                        except Exception as e:
                            log("[%s ERR] %r" % (nm, e))
                            return None
                    wrp._cc_tip_trace = True
                    return wrp
                setattr(uiMgr, nm, mk(orig2, nm))
                log("[wrapped uiMgr.%s]" % nm)
    except Exception as e:
        log("[wrap_ui_mgr ERR %r]\n%s" % (e, traceback.format_exc()))


try:
    log("")
    log("================ UIMAIN BUTTON TRACE ATTACH ================")
    import Globals as g
    dump_filters(g)
    cls = find_uimain_class()
    log("[uimain class] %r" % (cls,))
    if cls is not None:
        try:
            log("[btn_func_list len=%r sample=%r]" %
                (len(getattr(cls, 'btn_func_list', []) or []), getattr(cls, 'btn_func_list', [])[:6]))
        except Exception as e:
            log("[btn_func_list inspect ERR %r]" % e)
        wrap_uimain_handlers(cls)
    wrap_ui_mgr(g)
    dump_filters(g)
except Exception as e:
    log("[fatal %r]\n%s" % (e, traceback.format_exc()))
