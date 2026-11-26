# -*- coding: utf-8 -*-
"""Read-only live probe for UIMain promotion owner handles."""
import gc
import traceback

LOG = r"D:\Game\RosOfflineReborn\tools\servers\logs\UIMAIN_PROMOTION_OWNERS.txt"


def log(value):
    try:
        try: text = unicode(value)
        except Exception: text = str(value)
        f = open(LOG, 'ab')
        f.write((text + u'\n').encode('utf-8', 'replace'))
        f.close()
    except Exception:
        pass


def clsname(obj):
    try: return getattr(getattr(obj, '__class__', None), '__name__', '?')
    except Exception: return '?'


def inspect_owner(label, obj):
    log('[owner] %s=%r class=%s' % (label, obj, clsname(obj)))
    if obj is None:
        return
    for attr in ('widget', 'panel', 'gameObject', 'g89na_main', 'UIMainLiveIcon',
                 'btn_quest', 'btn_count_down', 'newFirstPayIcon', 'holidayPayIcon',
                 'activityLive', 'activityFestival'):
        try:
            val = getattr(obj, attr, None)
            if val is not None:
                log('  attr %s=%r class=%s' % (attr, val, clsname(val)))
        except Exception as exc:
            log('  attr %s ERR %r' % (attr, exc))
    getter = getattr(obj, 'get_widget_by_path', None)
    if callable(getter):
        for path in ('anchor-upper-left/ui_spring_offer', 'anchor-upper-left/ui_holiday',
                     'live_icon/activity_live', 'live_icon/activity_festival',
                     'anchor-upper-left/ui_quest/live_icon/activity_live'):
            try:
                widget = getter(path)
                vis = widget.isVisible() if widget is not None and hasattr(widget, 'isVisible') else None
                log('  path %r -> %r class=%s visible=%r' % (path, widget, clsname(widget), vis))
            except Exception as exc:
                log('  path %r ERR %r' % (path, exc))


try:
    import Globals
    mgr = Globals.uiMgr
    log('')
    log('================ UIMAIN PROMOTION OWNER PROBE ================')
    all_ui = getattr(mgr, '____all_ui__', None) or {}
    inst = all_ui.get('UIMain') if hasattr(all_ui, 'get') else None
    inspect_owner('UIMain', inst)

    for name in ('UIMainLiveIcon', 'UIG89MainScene', 'UIMainSourse'):
        try: inspect_owner('uiMgr.%s' % name, getattr(mgr, name, None))
        except Exception as exc: log('[uiMgr.%s ERR %r]' % (name, exc))

    for name in ('g89na_main', 'uiModes', 'gameObject'):
        try: inspect_owner('UIMain.%s' % name, getattr(inst, name, None))
        except Exception as exc: log('[UIMain.%s ERR %r]' % (name, exc))

    go = getattr(inst, 'gameObject', None)
    for module_name, class_name in (
        ('ui.UIG89MainScene', 'UIG89MainScene'),
        ('ui.UIMainLiveIcon', 'UIMainLiveIcon'),
    ):
        try:
            module = __import__(module_name, fromlist=[class_name])
            cls = getattr(module, class_name, None)
            log('[class] %s.%s=%r' % (module_name, class_name, cls))
            if go is not None and cls is not None:
                for method in ('GetComponent', 'getComponent'):
                    fn = getattr(go, method, None)
                    if callable(fn):
                        try:
                            component = fn(cls)
                            inspect_owner('gameObject.%s(%s)' % (method, class_name), component)
                        except Exception as exc:
                            log('[%s(%s) ERR %r]' % (method, class_name, exc))
        except Exception as exc:
            log('[import %s ERR %r]' % (module_name, exc))

    counts = {}
    for obj in gc.get_objects():
        try:
            name = clsname(obj)
            if name in ('UIMain', 'UIG89MainScene', 'UIMainLiveIcon'):
                counts[name] = counts.get(name, 0) + 1
                inspect_owner('gc.%s.%d' % (name, counts[name]), obj)
        except Exception:
            pass
    log('[gc counts=%r]' % counts)
except Exception as exc:
    log('[FATAL %r]\n%s' % (exc, traceback.format_exc()))
