# -*- coding: utf-8 -*-
import traceback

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
LOG = os.path.join(_TOOLS_DIR, 'servers', 'logs', 'HIDE_FALLBACK_CHARACTER.txt')


def log(msg):
    try:
        f = open(LOG, 'a'); f.write(str(msg) + '\n'); f.close()
    except Exception:
        pass


def active_ui():
    try:
        import Globals
        return list(getattr(Globals.uiMgr, '____all_ui__', []))
    except Exception:
        return []


def patch_select_update():
    try:
        import ui.UISelectCharacter as USM
        cls = getattr(USM, 'UISelectCharacter', None)
        if cls is None:
            return False
        orig = getattr(cls, 'UpdateInterval', None)
        if orig is None or getattr(orig, '_ros_hide_guard', False):
            return True

        def safe_update(self, *args, **kwargs):
            try:
                return orig(self, *args, **kwargs)
            except RuntimeError as e:
                if 'Invalid model' in str(e):
                    return None
                raise
            except Exception:
                log('[UpdateInterval swallowed]\n' + traceback.format_exc())
                return None

        safe_update._ros_hide_guard = True
        setattr(cls, 'UpdateInterval', safe_update)
        log('[patched UISelectCharacter.UpdateInterval]')
        return True
    except Exception:
        log('[patch_select_update error]\n' + traceback.format_exc())
        return False


def hide_or_clear_models():
    removed = 0
    hidden = 0
    try:
        import Globals
        try:
            import world
        except Exception:
            world = None
        sc = getattr(Globals, 'loginScene', None)
        if sc is None and world is not None:
            try:
                sc = world.get_active_scene()
            except Exception:
                sc = None
        if sc is None:
            return (hidden, removed)
        hide_only = 'UISelectCharacter' in active_ui()
        getter = getattr(sc, 'get_models', None)
        models = list(getter() or []) if callable(getter) else []
        for model in models:
            try:
                path = model.get_file_path() if hasattr(model, 'get_file_path') else getattr(model, 'filename', '')
            except Exception:
                path = ''
            s = str(path)
            if ('dataosha' not in s) and ('terminator' not in s) and ('zhongjiezhe' not in s):
                continue
            if hide_only:
                try:
                    model.visible = False
                    hidden += 1
                except Exception:
                    pass
            else:
                try:
                    model.destroy()
                    removed += 1
                except Exception:
                    try:
                        sc.remove_object(model)
                        removed += 1
                    except Exception:
                        pass
        log('[hide_or_clear_models hidden=%d removed=%d active=%r]' % (hidden, removed, active_ui()))
    except Exception:
        log('[hide_or_clear_models error]\n' + traceback.format_exc())
    return (hidden, removed)


def drop_select_ui():
    try:
        import Globals
        uiMgr = Globals.uiMgr
        try:
            uiMgr.destroy_ui('UISelectCharacter')
            log('[destroy_ui UISelectCharacter]')
        except Exception:
            try:
                uiMgr.leave_ui('UISelectCharacter')
                log('[leave_ui UISelectCharacter]')
            except Exception:
                pass
    except Exception:
        log('[drop_select_ui error]\n' + traceback.format_exc())


patch_select_update()
hide_or_clear_models()
drop_select_ui()
hide_or_clear_models()
log('[done]')
