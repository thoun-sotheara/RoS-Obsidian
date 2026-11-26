# -*- coding: utf-8 -*-
# cc_mainlobby.py -- render the GENUINE classic OLD-ROS main lobby (ui.UIMain) offline, over the 3D hall scene.
# Py2, runs in-game. Run standalone: python attach_run.py cc_mainlobby.py ros64.exe
#
# PHASE 1 CHANGE (2026-06-29): use the UNIFIED PlayerAthlete-shaped stub (cc_stub_player.py) and let the GAME'S
# OWN team pipeline run. The stub PASSES isinstance(stub, PlayerAthlete) (cc_stub_player.register_isinstance),
# so the genuine `player` property gates return the stub NATURALLY -- we no longer hand-patch the 6 gates. With
# the schema-correct solo team state (isInFormedTeam=False, hallTeamData={}, isInTeam() method), the game's own
#   UIMain.on_enter -> _init_ui_widgets + _refresh_members  (and SendMessage -> UIModes._refresh_members)
# blanket-hide every member-{i}/player-info then _display_self un-hides only the single self slot -> a clean,
# non-overlapping, NOT-"in-a-team" member area. Per PHASE0_lobby.md. We add swallow + native-Awake wrappers so a
# residual offline error (missing seasonal asset, None camera) does not abort the build -- the widgets are bound
# in _get_ui/createGO before on_enter, so the lobby stays on screen.
#
# WHY UIMain not UIR2Main: uiMgr.enterHallUI branches on RosVersionController.isRos2; we force False -> UIMain
# (the classic battle-royale lobby). UIR2Main is the ros2 redesign and hard-hangs offline.

import sys, os, json, traceback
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
_LOG = os.path.join(_TOOLS_DIR, 'servers', 'logs', 'CC_MAINLOBBY.txt')
_STUB = os.path.join(_TOOLS_DIR, 'cc_stub_player.py')
_RUNTIME_LOG_DIR = os.path.join(_TOOLS_DIR, 'servers', 'logs')


def _write_log(file_name, text):
    targets = []
    try:
        cwd = os.path.abspath(os.getcwd())
        targets.append(os.path.join(cwd, 'serverlogs'))
        if os.path.basename(cwd).lower() == 'ros':
            targets.append(os.path.normpath(os.path.join(cwd, '..', 'tools', 'servers', 'logs')))
            targets.append(os.path.normpath(os.path.join(cwd, '..', 'serverlogs')))
        else:
            targets.append(os.path.join(cwd, 'ros', 'serverlogs'))
            targets.append(os.path.join(cwd, 'tools', 'servers', 'logs'))
    except Exception:
        pass
    if '_TOOLS_DIR' in globals() and _TOOLS_DIR:
        targets.append(os.path.join(_TOOLS_DIR, 'servers', 'logs'))
    for d in targets:
        try:
            if not os.path.exists(d):
                os.makedirs(d)
            p = os.path.join(d, file_name)
            with open(p, 'a') as f:
                f.write(str(text) + '\n')
        except Exception:
            pass

def _w(s):
    _write_log('CC_MAINLOBBY.txt', s)


def _runtime_txt(fn, default=""):
    try:
        f = open(os.path.join(_RUNTIME_LOG_DIR, fn))
        s = f.read().strip()
        f.close()
        return s or default
    except Exception:
        return default


def _hide_fallback_character():
    show = os.environ.get('ROS_SHOW_FALLBACK_CHARACTER', '').lower() in ('1', 'true', 'yes', 'on')
    hide = os.environ.get('ROS_HIDE_FALLBACK_CHARACTER', '0').lower() in ('1', 'true', 'yes', 'on')
    return hide and not show


def _allow_lobby_part_fallback():
    return os.environ.get('ROS_LOBBY_PART_FALLBACK', '').lower() in ('1', 'true', 'yes', 'on')


# ============================ unified stub (cc_stub_player) ============================
def install_stub_player():
    """Install the unified PlayerAthlete-shaped stub as BigWorld.player() and register the isinstance net so the
    genuine `player` gates return it. Delegates to cc_stub_player (single source of truth). Idempotent."""
    try:
        ns = {}
        execfile(_STUB, ns)
        stub = ns['install'](force=True)
        _w("[stub installed via cc_stub_player: gid=%s name=%r isInFormedTeam=%s hallTeamData=%r]"
           % (getattr(stub, 'gid', '?'), getattr(stub, 'playerName', '?'),
              getattr(stub, 'isInFormedTeam', '?'), getattr(stub, 'hallTeamData', '?')))
        return stub
    except Exception as e:
        _w("[stub install ERR %r]\n%s" % (e, traceback.format_exc()))
        return None


def _preimport_hall_components():
    """Force-import the hall component modules UIMain imports LAZILY inside createGO, so their classes (and the
    PlayerAthlete `player`-gate getters) exist before the first enter."""
    mods = ('ui.main.HallDLCManager', 'ui.main.UIModes', 'ui.main.HallTheme',
            'ui.main.HallThemeData', 'helpers.YuanbaoBattleTipManager')
    done = []
    for m in mods:
        try:
            __import__(m); done.append(m)
        except Exception as e:
            _w("[preimport %s skip %r]" % (m, e))
    _w("[preimported hall components: %s]" % done)


# ============================ swallow-wrappers (cc_show pattern) ============================
_WRAP_EXACT = ('on_enter', 'onEnter', '_get_ui', 'createGO', 'create_go', '_createGO',
               'OnActive', 'OnInActive', 'onShow', 'show', 'initUI', '_initUI', 'init', 'initData',
               '_loadUI', 'loadUI', 'doNewFunctionGuide', '_get_ui_async')
_WRAP_PREFIX = ('refresh', 'update', 'set', '_refresh', '_update', 'show', 'on')


def _callable_argcount(fn):
    try:
        code = getattr(fn, 'func_code', None)
        if code is None:
            code = getattr(fn, '__code__', None)
        flags = getattr(code, 'co_flags', 0)
        if flags & 0x0c:
            return None
        argc = getattr(code, 'co_argcount', None)
        if argc is not None:
            return int(argc)
    except Exception:
        pass
    return None


def _copy_message_metadata(orig, wrapper):
    try:
        if getattr(orig, '____isMessageHandler__', False):
            # libclaudia discovers message receivers from this marker and
            # usually infers the payload count from the Python signature.
            wrapper.____isMessageHandler__ = True
            if hasattr(orig, '__user_argumentCount__'):
                wrapper.__user_argumentCount__ = getattr(orig, '__user_argumentCount__')
    except Exception:
        pass
    return wrapper


def _wrap_swallow(cls):
    wrapped = []
    try:
        names = set(_WRAP_EXACT)
        for nm in list(vars(cls).keys()):
            if not isinstance(nm, str) or nm.startswith('__'):
                continue
            for pre in _WRAP_PREFIX:
                if nm.startswith(pre):
                    names.add(nm); break
        for nm in names:
            orig = vars(cls).get(nm)
            if orig is None or not callable(orig) or getattr(orig, '_tol', False):
                continue

            def mk(orig, nm):
                def _run(self, *a, **k):
                    try:
                        return orig(self, *a, **k)
                    except Exception as e:
                        if nm in ('_get_ui', 'createGO', 'on_enter', 'onEnter', '_refresh_members'):
                            _w("[swallow %s: %r]\n%s" % (nm, e, traceback.format_exc()))
                        else:
                            _w("[swallow %s: %r]" % (nm, e))
                        return None
                argc = _callable_argcount(orig)
                exact_message_handler = bool(getattr(orig, '____isMessageHandler__', False))
                if not exact_message_handler or argc is None:
                    def wrp(self, *a, **k):
                        return _run(self, *a, **k)
                elif argc == 1:
                    def wrp(self):
                        return _run(self)
                elif argc == 2:
                    def wrp(self, arg=None):
                        return _run(self, arg)
                elif argc == 3:
                    def wrp(self, arg=None, arg2=None):
                        return _run(self, arg, arg2)
                elif argc == 4:
                    def wrp(self, arg=None, arg2=None, arg3=None):
                        return _run(self, arg, arg2, arg3)
                elif argc == 5:
                    def wrp(self, arg=None, arg2=None, arg3=None, arg4=None):
                        return _run(self, arg, arg2, arg3, arg4)
                else:
                    def wrp(self, *a, **k):
                        return _run(self, *a, **k)
                wrp._tol = True
                _copy_message_metadata(orig, wrp)
                return wrp
            try:
                setattr(cls, nm, mk(orig, nm)); wrapped.append(nm)
            except Exception:
                pass
    except Exception as e:
        _w("[wrap_swallow ERR %r]" % e)
    _w("[wrapped %d UIMain methods]" % len(wrapped))
    return wrapped


def _patch_widget_setters():
    """Coerce native WidgetRenderer setters to the type the C++ side demands, so a stray benign _NULL from the
    stub doesn't abort a genuine refresh:
       * setVisible(v)  -> bool(v)   (the 'cannot convert argument 1 to bool' in UIModes._refresh_ready)
       * setString(v)   -> a str/unicode  (the 'cannot convert argument 1 to std::string' in UIMain._get_ui)
    Real bools/ints/strings pass through unchanged. Idempotent."""
    try:
        wm = __import__('libclaudia.Classes.WidgetRenderer', fromlist=['WidgetRenderer'])
        # setVisible/setString live on a renderer class in WidgetRenderer.py that is NOT in
        # WidgetRenderer.__mro__ (the daily-activity widget etc. use sibling renderer classes) -- a
        # vars(WR)/MRO lookup returns owner=None and the patch no-ops, so the 'cannot convert argument 1 to
        # bool' abort persists. SCAN every class defined in the module and patch each one that owns
        # setVisible/setString in its own __dict__. Idempotent (tagged _cc_bool/_cc_str).
        patched = []

        def mkV(ov):
            def setVisible(self, v=True, *a, **k):
                try: v = bool(v)
                except Exception: v = False
                return ov(self, v, *a, **k)
            setVisible._cc_bool = True
            return setVisible

        def mkS(os_):
            def setString(self, v=u'', *a, **k):
                try:
                    if not isinstance(v, (str, unicode)):
                        v = unicode(v)
                except Exception:
                    v = u''
                return os_(self, v, *a, **k)
            setString._cc_str = True
            return setString

        for cname, cls in list(vars(wm).items()):
            if not isinstance(cls, type):
                continue
            ov = vars(cls).get('setVisible')
            if ov is not None and callable(ov) and not getattr(ov, '_cc_bool', False):
                try: cls.setVisible = mkV(ov); patched.append(cname + '.setVisible')
                except Exception as e: _w("[setVisible patch %s ERR %r]" % (cname, e))
            os_ = vars(cls).get('setString')
            if os_ is not None and callable(os_) and not getattr(os_, '_cc_str', False):
                try: cls.setString = mkS(os_); patched.append(cname + '.setString')
                except Exception as e: _w("[setString patch %s ERR %r]" % (cname, e))
        _w("[widget-setter patched: %s]" % patched)
    except Exception as e:
        _w("[widget-setter patch ERR %r]" % e)


def _wrap_component_awakes():
    """createGO adds native hall COMPONENTS via AddComponent -> each Awake()/Start()/OnEnable() runs natively
    (outside UIMain's own methods, so the UIMain swallow misses them). Offline they read real world/camera/scene
    state and raise (HallTheme.Awake -> None.GetComponent), aborting createGO/enter_ui. Wrap the lifecycle of
    every UI-namespace Behaviour subclass to swallow so AddComponent always succeeds. Idempotent."""
    beh = None
    try:
        bm = __import__('libclaudia.Classes.Behaviour', fromlist=['Behaviour'])
        beh = getattr(bm, 'Behaviour', None)
    except Exception as e:
        _w("[component-awake: Behaviour import ERR %r]" % e)
    LIFE = ('Awake', 'Start', 'OnEnable', 'OnActive', 'OnInActive')
    wrapped = []
    seen = set()
    for mn, mod in list(sys.modules.items()):
        if mod is None or not isinstance(mn, str) or not (mn.startswith('ui.') or mn == 'ui'):
            continue
        try:
            members = list(vars(mod).items())
        except Exception:
            continue
        for cn, cls in members:
            if not isinstance(cls, type) or id(cls) in seen:
                continue
            seen.add(id(cls))
            is_comp = False
            try:
                if beh is not None and issubclass(cls, beh):
                    is_comp = True
                elif 'Awake' in vars(cls):
                    is_comp = True
            except Exception:
                is_comp = 'Awake' in getattr(cls, '__dict__', {})
            if not is_comp:
                continue
            for nm in LIFE:
                orig = vars(cls).get(nm)
                if orig is None or not callable(orig) or getattr(orig, '_tol', False):
                    continue

                def mk(orig, nm, cn):
                    def wrp(self, *a, **k):
                        try:
                            return orig(self, *a, **k)
                        except Exception as e:
                            try:
                                battle = bool(getattr(sys, '_cc_battle_entry_active', False))
                            except Exception:
                                battle = False
                            if battle or 'RadarMap' in str(cn):
                                _w("[swallow comp %s.%s: %r]\n%s" %
                                   (cn, nm, e, traceback.format_exc()))
                            else:
                                _w("[swallow comp %s.%s: %r]" % (cn, nm, e))
                            return None
                    wrp._tol = True
                    return wrp
                try:
                    setattr(cls, nm, mk(orig, nm, cn)); wrapped.append("%s.%s" % (cn, nm))
                except Exception:
                    pass
    _w("[wrapped %d component lifecycle methods]" % len(wrapped))
    return wrapped


def _active_ui(g):
    try:
        return list(getattr(g.uiMgr, '____all_ui__', []))
    except Exception:
        return []


def _battle_entry_active():
    try:
        return bool(getattr(sys, '_cc_battle_entry_active', False))
    except Exception:
        return False


def _battle_flow_owns_screen():
    """True while the start->loading->map flow owns the screen.

    The lobby renderer schedules delayed repair callbacks. After battle reveal the
    `_cc_battle_entry_active` flag is cleared, but those callbacks can still fire
    and recreate UIMain over the map. Treat the battle phases as a stronger guard.
    """
    if _battle_entry_active():
        return True
    try:
        import Globals as _g
        phase = getattr(_g, '_flow_phase', None)
        if phase in ('SCHEDULED', 'LOADING', 'MAP_LOADING_NATIVE', 'MAP',
                     'MAP_FAILED', 'REVEALED'):
            return True
        active = _active_ui(_g)
        if phase == 'REVEALED' or ('UISwallow' in active and 'UIMain' not in active):
            return True
    except Exception:
        pass
    return False


def _find_live_ui_by_name(clsname):
    try:
        import gc
        for o in gc.get_objects():
            try:
                if getattr(getattr(o, '__class__', None), '__name__', '') == clsname:
                    return o
            except Exception:
                pass
    except Exception:
        pass
    return None


def _dump_uimain_inventory(reason):
    """Read-only census of the live UIMain UI registry and complete walkable widget tree.

    This deliberately changes no widget state. It records text and texture paths so entries
    whose English labels are baked into artwork can still be traced to their source nodes.
    """
    path = r"D:\Game\RosOfflineReborn\tools\servers\logs\UIMAIN_INVENTORY.txt"

    def _log(value):
        try:
            try:
                text = unicode(value)
            except Exception:
                text = str(value)
            f = open(path, 'ab')
            f.write((text + u'\n').encode('utf-8', 'replace'))
            f.close()
        except Exception:
            pass

    def _value(obj, names):
        for name in names:
            try:
                value = getattr(obj, name, None)
                if value is None:
                    continue
                return value() if callable(value) else value
            except Exception:
                pass
        return None

    def _children(node):
        for name in ('getChildren', 'get_children', 'children'):
            try:
                value = getattr(node, name, None)
                if value is None:
                    continue
                value = value() if callable(value) else value
                if value is not None:
                    return list(value)
            except Exception:
                pass
        return []

    try:
        import time as _time
        import Globals as _g
        mgr = _g.uiMgr
        _log('')
        _log('================ UIMAIN INVENTORY %.3f reason=%s ================' %
             (_time.time(), reason))
        all_ui = getattr(mgr, '____all_ui__', None) or {}
        rows = all_ui.items() if hasattr(all_ui, 'items') else []
        _log('[ui-manager count=%d]' % (len(all_ui) if hasattr(all_ui, '__len__') else -1))
        for key, ui in rows:
            try:
                _log('[ui] name=%r class=%s active=%r visible=%r enabled=%r panel=%r' %
                     (key, getattr(getattr(ui, '__class__', None), '__name__', '?'),
                      _value(ui, ('is_active', 'active', 'isVisible')),
                      _value(ui, ('isVisible', 'visible', 'getCWidgetVisible')),
                      _value(ui, ('isEnabled', 'enabled')),
                      getattr(ui, 'panel', None)))
            except Exception as e:
                _log('[ui] name=%r ERR %r' % (key, e))

        inst = None
        if hasattr(all_ui, 'get'):
            try:
                inst = all_ui.get('UIMain')
            except Exception:
                pass
        if inst is None:
            inst = _find_live_ui_by_name('UIMain')
        _log('[uimain instance=%r]' % (inst,))
        if inst is None:
            return

        roots = []
        for label, obj in (
                ('panel.widget', getattr(getattr(inst, 'panel', None), 'widget', None)),
                ('widget', getattr(inst, 'widget', None)),
                ('gameObject', getattr(inst, 'gameObject', None))):
            if obj is not None and not any(id(obj) == id(x[1]) for x in roots):
                roots.append((label, obj))

        seen = set()
        total = [0]

        def _walk(node, node_path, depth):
            if node is None or depth > 40 or total[0] >= 5000:
                return
            marker = id(node)
            if marker in seen:
                return
            seen.add(marker)
            total[0] += 1
            name = _value(node, ('getName', 'get_name', 'name'))
            clsname = getattr(getattr(node, '__class__', None), '__name__', '?')
            text = _value(node, ('getString', 'GetString', 'string'))
            visible = _value(node, ('isVisible', 'getVisible', 'visible'))
            enabled = _value(node, ('isEnabled', 'getEnabled', 'enabled'))
            opacity = _value(node, ('getOpacity', 'opacity'))
            textures = []
            for method in ('getTextureFilenameNormal', 'getTextureFilenamePressed',
                           'getTextureFilenameDisabled', 'getTexture', 'getImageFile',
                           'getFileName', 'getResourceName'):
                value = _value(node, (method,))
                if value not in (None, '', False):
                    textures.append((method, value))
            _log('[node] path=%r name=%r class=%s visible=%r enabled=%r opacity=%r '
                 'text=%r textures=%r children=%d repr=%r' %
                 (node_path, name, clsname, visible, enabled, opacity, text,
                  textures, len(_children(node)), node))
            for index, child in enumerate(_children(node)):
                child_name = _value(child, ('getName', 'get_name', 'name'))
                part = child_name if child_name not in (None, '') else '#%d' % index
                _walk(child, '%s/%s' % (node_path, part), depth + 1)

        for label, root in roots:
            _log('[root] %s=%r' % (label, root))
            _walk(root, label, 0)
        _log('[inventory complete nodes=%d roots=%d]' % (total[0], len(roots)))
    except Exception as e:
        _log('[inventory fatal %r]\n%s' % (e, traceback.format_exc()))


def _offline_battle_entry_block_reason():
    try:
        if _runtime_txt("WJ_DISABLE_OLD_NATIVE_BATTLE.txt", "0") == "1":
            return "old native battle loader disabled by WJ_DISABLE_OLD_NATIVE_BATTLE"
        if _runtime_txt("WJ_ALLOW_PARTIAL_XIUTZ.txt", "0") == "1":
            return None
        if _runtime_txt("WJ_ALLOW_XIUTZ_OFFLINE_FALLBACK.txt", "0") == "1":
            return None
        return None
    except Exception as e:
        return "battle-entry preflight failed: %r" % (e,)


def _ensure_loading_cover(g, progress=None, lock=False):
    try:
        uiMgr = getattr(g, 'uiMgr', None)
        if uiMgr is None:
            return None
        payloads = ({'lock': True}, [], None) if lock else ([], None)
        for payload in payloads:
            try:
                if payload is None:
                    uiMgr.enter_ui('UILoading')
                else:
                    uiMgr.enter_ui('UILoading', payload)
                break
            except Exception:
                pass
        inst = _find_live_ui_by_name('UILoading')
        if inst is not None:
            for mn in ('setVisible', 'setUIVisible'):
                fn = getattr(inst, mn, None)
                if callable(fn):
                    try: fn(True)
                    except Exception: pass
            if progress is not None:
                _set_loading_progress(g, progress)
        return inst
    except Exception as e:
        _w("[battle-entry loading cover ERR %r]" % e)
    return None


def _leave_loading_cover(g):
    try:
        uiMgr = getattr(g, 'uiMgr', None)
        if uiMgr is not None:
            for nm in ('UILoading', 'UILoadingPanel', 'UILoadingMap',
                       'UILoadingScene', 'LoadingPanel'):
                for method in ('leave_ui', 'destroy_ui'):
                    try:
                        fn = getattr(uiMgr, method, None)
                        if callable(fn):
                            fn(nm)
                    except Exception:
                        pass
        inst = _find_live_ui_by_name('UILoading')
        if inst is not None:
            for mn, args in (('setVisible', (False,)), ('setUIVisible', (False,)), ('hide', ())):
                fn = getattr(inst, mn, None)
                if callable(fn):
                    try: fn(*args)
                    except Exception: pass
    except Exception as e:
        _w("[battle-entry leave loading cover ERR %r]" % e)


def _set_loading_progress(g, percent):
    try:
        if percent < 0.0:
            percent = 0.0
        if percent > 100.0:
            percent = 100.0
        inst = _find_live_ui_by_name('UILoading')
        if inst is None:
            inst = _ensure_loading_cover(g)
        if inst is None:
            return False
        for mn in ('SetLoadingProcess', 'SetLoadingProcessWithLimit'):
            fn = getattr(inst, mn, None)
            if callable(fn):
                try:
                    fn(float(percent))
                    return True
                except Exception:
                    try:
                        fn(float(percent), 100.0)
                        return True
                    except Exception:
                        pass
    except Exception as e:
        _w("[battle-entry loading progress ERR %r]" % e)
    return False


def _exec_local_tool_script(name):
    try:
        path = os.path.join(os.path.dirname(_STUB), name)
        ns = {'__name__': '__main__', '__file__': path}
        execfile(path, ns)
        _w("[battle-entry exec %s OK]" % name)
        return True
    except BaseException as e:
        _w("[battle-entry exec %s ERR %r]\n%s" % (name, e, traceback.format_exc()))
        return False


def _start_offline_battle_entry(g, token=None):
    """Client-side battle-entry substitute for FLOW_battle_entry_scene_load.

    The faithful path needs a separate battle server. Offline we now drive
    flow_native_battle.py's player-free offlineClient.SceneSystem xiutz loader.
    The player-gated native MapLoader branch is diagnostic-only because the
    hall-only private server never creates a battle PlayerAvatar.
    """
    try:
        reason = _offline_battle_entry_block_reason()
        if reason:
            _w("[battle-entry blocked before teardown: %s]" % reason)
            try:
                g.uiMgr.showGlobalTip(reason)
            except Exception:
                pass
            try: sys._cc_smooth_loading_active = False
            except Exception: pass
            try: sys._cc_battle_entry_active = False
            except Exception: pass
            try: sys._cc_battle_entry_token = None
            except Exception: pass
            return False
        if getattr(sys, '_cc_battle_entry_active', False):
            _w("[battle-entry already active]")
            return False
        sys._cc_battle_entry_active = True
        sys._cc_smooth_loading_active = True
        sys._cc_battle_entry_token = token
        try:
            setattr(g, '_flow_phase', 'SCHEDULED')
        except Exception:
            pass
        _ensure_loading_cover(g, 4.0, True)

        try: import BigWorld
        except Exception: BigWorld = None

        def _same_token():
            try:
                return token is None or getattr(sys, '_cc_battle_entry_token', None) == token
            except Exception:
                return True
        state = {
            'loading_ok': False,
            'map_ok': False,
            'map_pending': False,
            'map_waits': 0,
            'progress': 0.0,
        }

        def _progress(pct):
            if not _same_token():
                return
            try:
                try:
                    pct = float(pct)
                    last = float(state.get('progress', 0.0))
                    if pct < last:
                        pct = last
                    state['progress'] = pct
                except Exception:
                    pass
                _ensure_loading_cover(g, pct, True)
                _set_loading_progress(g, pct)
            except Exception:
                pass

        def _run_loading():
            if not _same_token():
                return
            _progress(8.0)
            ok = _exec_local_tool_script('flow_loading.py')
            try:
                ok = ok and getattr(g, '_flow_phase', None) == 'LOADING'
            except Exception:
                pass
            state['loading_ok'] = bool(ok)
            if not ok:
                _w("[battle-entry loading phase failed phase=%r]" %
                   getattr(g, '_flow_phase', None))
                try: sys._cc_smooth_loading_active = False
                except Exception: pass
                try: sys._cc_battle_entry_active = False
                except Exception: pass
                return
            _progress(15.0)

        def _run_map():
            if not _same_token():
                return
            if not state.get('loading_ok'):
                _w("[battle-entry map skipped: loading phase not OK]")
                return
            _progress(36.0)
            ok = _exec_local_tool_script('flow_native_battle.py')
            try:
                phase = getattr(g, '_flow_phase', None)
            except Exception:
                phase = None
            if ok and phase == 'MAP':
                state['map_ok'] = True
                state['map_pending'] = False
                _progress(82.0)
            elif ok and phase == 'MAP_LOADING_NATIVE':
                state['map_ok'] = False
                state['map_pending'] = True
                state['map_waits'] = 0
                _w("[battle-entry map phase pending native loader]")
                _progress(62.0)
            else:
                state['map_ok'] = False
                state['map_pending'] = False
                _w("[battle-entry map phase failed phase=%r]" %
                   phase)
                _progress(62.0)

        def _run_reveal():
            if not _same_token():
                return
            if state.get('map_pending'):
                try:
                    phase = getattr(g, '_flow_phase', None)
                except Exception:
                    phase = None
                if phase == 'MAP':
                    state['map_ok'] = True
                    state['map_pending'] = False
                    _progress(92.0)
                    _w("[battle-entry native map completed]")
                elif phase == 'MAP_FAILED':
                    state['map_pending'] = False
                    state['map_ok'] = False
                    _w("[battle-entry native map failed: %r]" %
                       getattr(g, '_flow_error', None))
                else:
                    state['map_waits'] = int(state.get('map_waits', 0)) + 1
                    if state['map_waits'] <= 40:
                        _progress(min(96.0, 70.0 + state['map_waits']))
                        if state['map_waits'] in (1, 6, 12, 18, 24):
                            _w("[battle-entry waiting native map phase=%r wait=%d]" %
                               (phase, state['map_waits']))
                        if BigWorld is not None:
                            try: BigWorld.callback(0.70, _run_reveal)
                            except Exception: pass
                        return
                    state['map_pending'] = False
                    state['map_ok'] = False
                    _w("[battle-entry native map wait timed out phase=%r]" % phase)
            if not state.get('map_ok'):
                _w("[battle-entry reveal skipped: map phase not OK -> recovering lobby]")
                _progress(100.0)
                _exec_local_tool_script('flow_recover_lobby.py')
                try: sys._cc_smooth_loading_active = False
                except Exception: pass
                try: sys._cc_battle_entry_active = False
                except Exception: pass
                try: sys._cc_battle_entry_token = None
                except Exception: pass
                return
            _progress(100.0)
            def _leave_cover():
                if not _same_token():
                    return
                _exec_local_tool_script('flow_reveal.py')
                try: sys._cc_smooth_loading_active = False
                except Exception: pass
                try: sys._cc_battle_entry_active = False
                except Exception: pass
                try: sys._cc_battle_entry_token = None
                except Exception: pass
            if BigWorld is not None:
                try: BigWorld.callback(0.35, _leave_cover)
                except Exception: _leave_cover()
            else:
                _leave_cover()

        if BigWorld is not None:
            for delay, fn in ((0.05, _run_loading), (0.55, lambda: _progress(24.0)),
                              (0.90, _run_map), (1.70, lambda: _progress(58.0)),
                              (2.60, lambda: _progress(74.0)),
                              (3.50, lambda: _progress(90.0)), (4.35, _run_reveal)):
                try: BigWorld.callback(delay, fn)
                except Exception: pass
        else:
            _run_loading()
            _run_map()
            _run_reveal()
        _w("[battle-entry scheduled token=%r]" % (token,))
        return True
    except Exception as e:
        _w("[battle-entry start ERR %r]\n%s" % (e, traceback.format_exc()))
        try: sys._cc_smooth_loading_active = False
        except Exception: pass
        try: sys._cc_battle_entry_active = False
        except Exception: pass
    return False


_LOBBY_OVERLAY_UI_NAMES = (
    'UIDtsAppearanceMainController', 'UIDtsAppearanceCostume', 'UIDtsAppearanceRole',
    'UIDtsAppearanceWeapon', 'UIDtsAppearanceVehicle', 'UIDtsAppearanceOthers',
    'UIDtsAppearanceMall', 'UIDtsAppearanceWorkShop', 'UIDtsAppearanceRepertory',
    'UIDtsAppearanceVehicleCultivate', 'UIDtsAppearanceCostumeCultivate',
    'UIDtsAppearanceWeaponCultivate', 'UIMallController', 'UIMall', 'UIMallCloth',
    'UISupplyPackage', 'UIAdvanceSupplyPackage', 'UIAdvanceSupplyPackageVehicle',
    'UISupplyPackageWeapon', 'UIPayment', 'UIShareMall',
)


def _lobby_overlay_active():
    try:
        import Globals as _g
        active = set(_active_ui(_g))
        for name in _LOBBY_OVERLAY_UI_NAMES:
            if name in active:
                return name
    except Exception:
        pass
    return None


def _drop_select_character_ui(uiMgr):
    try:
        uiMgr.destroy_ui('UISelectCharacter')
        _w("[destroy_ui UISelectCharacter before UIMain]")
    except Exception:
        try:
            uiMgr.leave_ui('UISelectCharacter')
            _w("[leave_ui UISelectCharacter before UIMain]")
        except Exception:
            pass


def _drop_login_ui(uiMgr):
    for nm in ('UILogin', 'UILoginLoop', 'UIServerList', 'UIFollowonFacebook',
               'UILanguageBtn', 'UIFxOpenGeneralTypeTwo'):
        try:
            uiMgr.destroy_ui(nm)
        except Exception:
            pass
        try:
            uiMgr.leave_ui(nm)
        except Exception:
            pass


def _drop_lobby_overlays(uiMgr, tag='lobby'):
    """Remove optional popup/cover UIs that darken the offline lobby when their content does not render."""
    removed = []
    _drop_login_ui(uiMgr)
    keep_loading = bool(getattr(sys, '_cc_smooth_loading_active', False))
    for nm in ('UILoading', 'UILoadingPanel', 'UILoadingScene',
               'UIAdvertisementCenter', 'UIFirstPayEntrance', 'UIAnnounce',
               'UIDialog', 'UICommonConfirm', 'UIMessageBox',
               'UILogin', 'UILoginLoop', 'UIServerList', 'UIFollowonFacebook',
               'UILanguageBtn', 'UIFxOpenGeneralTypeTwo'):
        if keep_loading and nm in ('UILoading', 'UILoadingPanel', 'UILoadingScene'):
            continue
        for meth in ('leave_ui', 'destroy_ui'):
            try:
                fn = getattr(uiMgr, meth, None)
                if callable(fn):
                    fn(nm)
                    removed.append('%s.%s' % (meth, nm))
            except Exception:
                pass
    if removed:
        _w("[drop_lobby_overlays %s: %s]" % (tag, removed))
    return removed


def _force_ros1():
    try:
        import ros2_common
        ros2_common.RosVersionController.isRos2 = staticmethod(lambda *a, **k: False)
        _w("[isRos2 -> False]")
    except Exception as e:
        _w("[isRos2 ERR %r]" % e)


def _scene_character_base_candidates():
    """Return visible dataosha base models from the live render scene.

    The Create flow deliberately detaches its preview before destroying UISelectCharacter.  A single surviving
    male_base/female_base is therefore the strongest runtime-backed handoff candidate for UIMain.  Prefer the
    active scene over Globals.loginScene because the latter can retain a deleted-space wrapper.
    """
    result = []
    try:
        import Globals as g
        try: import world as W
        except Exception: W = None
        scenes = []
        if W is not None:
            try:
                active = W.get_active_scene()
                if active is not None:
                    scenes.append(active)
            except Exception:
                pass
        login = getattr(g, 'loginScene', None)
        if login is not None and all(login is not scene for scene in scenes):
            scenes.append(login)
        for sc in scenes:
            getter = getattr(sc, 'get_models', None)
            models = list(getter() or []) if callable(getter) else []
            for model in models:
                try:
                    path = model.get_file_path() if hasattr(model, 'get_file_path') else getattr(model, 'filename', '')
                except Exception:
                    path = ''
                normalized = str(path).replace('\\', '/').lower()
                if not (normalized.endswith('/male_base.gim') or normalized.endswith('/female_base.gim')):
                    continue
                try:
                    if getattr(model, 'visible', True) is False:
                        continue
                except Exception:
                    continue
                result.append((sc, model, normalized))
            if result:
                break
    except Exception as e:
        _w("[creation-preview census ERR %r]" % e)
    return result


def _capture_creation_preview():
    candidates = _scene_character_base_candidates()
    detached = getattr(sys, '_ros_creation_preview_model', None)
    if detached is not None:
        matches = [item for item in candidates if item[1] is detached]
        try: sys._ros_creation_preview_model = None
        except Exception: pass
        if len(matches) == 1:
            sc, model, path = matches[0]
            _w("[creation-preview captured explicitly detached model=%s scene=%r scene_id=%r for UIMain handoff]" %
               (path, sc, id(sc)))
            return model
        _w("[creation-preview detached token rejected: active-scene identity matches=%d candidates=%d]" %
           (len(matches), len(candidates)))
        return None
    if candidates:
        _w("[creation-preview handoff rejected: %d visible base candidate(s) but no explicit detached-owner token paths=%r]" %
           (len(candidates), [item[2] for item in candidates]))
    else:
        _w("[creation-preview handoff unavailable: no visible dataosha base model]")
    return None


def _uimain_model_entry_valid(inst, gid, model):
    """Verify the exact native `_init_model_state` record required by onModelClick."""
    try:
        models = getattr(inst, 'models', None)
        entry = models.get(gid) if hasattr(models, 'get') else None
        if not hasattr(entry, 'get'):
            return False, entry
        required = ('model', 'rotate', 'loader', 'dataID', 'characterType')
        for key in required:
            if key not in entry:
                return False, entry
        if entry.get('model') is not model:
            return False, entry
        if bool(entry.get('rotate')):
            return False, entry
        if entry.get('dataID') is None:
            return False, entry
        try:
            import BigWorld
            expected_type = BigWorld.player().getCharacterType()
            if entry.get('characterType') != expected_type:
                return False, entry
        except Exception:
            return False, entry
        # Touch rotation requires a live model object.  Accessing both path and
        # visibility rejects the deleted-space handles seen in build A.
        try:
            if hasattr(model, 'get_file_path'):
                model.get_file_path()
            getattr(model, 'visible', True)
        except Exception:
            return False, entry
        try:
            import world as W
            scene = W.get_active_scene()
            getter = getattr(scene, 'get_models', None) if scene is not None else None
            live_models = list(getter() or []) if callable(getter) else []
            if not any(candidate is model for candidate in live_models):
                return False, entry
        except Exception:
            return False, entry
        return True, entry
    except Exception:
        return False, None


def _clear_character(preserve_model=None):
    """Remove stale create-screen/dataosha models before rebuilding the single UIMain character.

    While UISelectCharacter is still active, hide rather than destroy its preview.  In UIMain, clear old
    character instances so the genuine-first builder and its generation guard start from one empty model slot.
    """
    n = 0
    try:
        import Globals as g
        try: import world as W
        except Exception: W = None
        try: active = list(getattr(g.uiMgr, '____all_ui__', []))
        except Exception: active = []
        hide_only = 'UISelectCharacter' in active
        sc = None
        if W is not None:
            try: sc = W.get_active_scene()
            except Exception: sc = None
        if sc is None:
            sc = getattr(g, 'loginScene', None)
        if sc is None:
            return 0
        getter = getattr(sc, 'get_models', None)
        models = list(getter() or []) if callable(getter) else []
        for m in models:
            if preserve_model is not None and m is preserve_model:
                continue
            try:
                fn = m.get_file_path() if hasattr(m, 'get_file_path') else getattr(m, 'filename', '')
            except Exception:
                fn = ''
            s = str(fn)
            if ('dataosha' in s) or ('terminator' in s) or ('zhongjiezhe' in s):
                if hide_only:
                    try: m.visible = False; n += 1
                    except Exception: pass
                else:
                    try: m.destroy(); n += 1
                    except Exception:
                        try: sc.remove_object(m); n += 1
                        except Exception: pass
        if n:
            action = "hid" if hide_only else "cleared"
            _w("[%s %d stale character model(s) -> clean UIMain model slot]" % (action, n))
    except Exception as e:
        _w("[clear_character ERR %r]" % e)
    return n


# ============================ punch-list fix seeds (LOBBY_FIX_SPEC steps 0,3,4,5,6) ============================
# Character item (3) -- genuine/default OLD lobby survivor. The preferred path is still the client's own
# UIMain._display_self -> player.hallScene.createDressModelAsync(model, dress, cb), but the runtime source is
# legacyProperties.getCharactersData(10002), not the older guessed `male.gim` row. On this install the live row is
# model `character/dataosha_male/male_base.gim` plus DTS dress `[1100,2100,4100,5100]`, which resolves through the
# old client's `*_show.gim` merge path. The older resolved-part fallback remains diagnostic-only behind
# ROS_LOBBY_PART_FALLBACK=1 because it can visually duplicate/glitch the genuine character.
_LOBBY_MALE_PARTS = [
    'character/dataosha_male/male_body/male_body.gim',
    'character/dataosha_male/male_leg/male_leg.gim',
    'character/dataosha_male/male_head/male_head.gim',
    'character/dataosha_male/male_hair/male_hair.gim',
]
_LOBBY_FEMALE_PARTS = [
    'character/dataosha_female/female_body/female_body.gim',
    'character/dataosha_female/female_leg/female_leg.gim',
    'character/dataosha_female/female_head/female_head.gim',
    'character/dataosha_female/female_hair/female_hair.gim',
]
# substrings that identify a visible lobby character from either the genuine runtime table
# (male_base + *_show.gim on this old install) or the older resolved-part diagnostic fallback.
_LOBBY_PART_KEYS = ('male_base', 'male_body_show', 'male_leg_show', 'male_head_show', 'male_hair_show',
                    'female_base', 'female_body_show', 'female_leg_show', 'female_head_show', 'female_hair_show',
                    'male_body', 'male_leg', 'male_head', 'male_hair',
                    'female_body', 'female_leg', 'female_head', 'female_hair')
_LCHAR_GEN = [0]                   # build-generation guard (race-proof single character)


def _model_visible(model):
    try:
        iv = getattr(model, 'isVisible', None)
        if callable(iv):
            return bool(iv())
    except Exception:
        pass
    try:
        return bool(getattr(model, 'visible', True))
    except Exception:
        return True


def _is_lobby_character_model(model):
    try:
        fn = model.get_file_path() if hasattr(model, 'get_file_path') else getattr(model, 'filename', '')
    except Exception:
        fn = ''
    s = str(fn)
    return ('dataosha' in s) or ('terminator' in s) or ('zhongjiezhe' in s)


def _force_lobby_character_visible(reason=''):
    """Restore local lobby character visibility after popups that hide/re-show server-backed models online."""
    n = 0
    try:
        overlay = _lobby_overlay_active()
        allow_overlay = any(token in str(reason) for token in
                            ('restore', 'on_leave', 'displayAll', 'leave'))
        if overlay and not allow_overlay:
            _w("[lobby-char] force visible skipped during %s reason=%s" %
               (overlay, reason))
            return 0
        import Globals as _g
        try: import world as _W
        except Exception: _W = None
        sc = getattr(_g, 'loginScene', None)
        if sc is None and _W is not None:
            try: sc = _W.get_active_scene()
            except Exception: sc = None
        if sc is None:
            return 0
        getter = getattr(sc, 'get_models', None)
        models = list(getter() or []) if callable(getter) else []
        for m in models:
            if not _is_lobby_character_model(m):
                continue
            applied = False
            try:
                sv = getattr(m, 'setVisible', None)
                if callable(sv):
                    try:
                        sv(True)
                        applied = True
                    except Exception:
                        pass
            except Exception:
                pass
            try:
                m.visible = True
                applied = True
            except Exception:
                pass
            if applied:
                n += 1
        if n:
            _w("[lobby-char] forced %d model(s) visible reason=%s" % (n, reason))
    except Exception as e:
        _w("[lobby-char] force visible ERR %r reason=%s" % (e, reason))
    return n


def _read_hallscene_transform():
    """Read the GENUINE lobby self transform from the shipped config table getSelectcharacterData(1)
    (HallSceneData, d8905440_1895 row 1). Returns (pos, scale, euler, idle). isRos2 (forced False -> ROS1)
    selects CHARACTER_POS vs CHARACTER_ROS2_POS. Cited literal fallbacks if the table read fails."""
    pos = (1.0, -11.0, -30.0); scale = (1.06, 1.1, 1.06); euler = (0.0, 0.0, 0.0); idle = 'login_idle_01'
    try:
        from shared import legacyProperties as LP
        conf = LP.getSelectcharacterData(1)
        is_ros2 = False
        try:
            import ros2_common
            is_ros2 = bool(ros2_common.RosVersionController.isRos2())
        except Exception:
            is_ros2 = False
        cpos = getattr(conf, 'CHARACTER_POS', None)
        rpos = getattr(conf, 'CHARACTER_ROS2_POS', None)
        p = rpos if (is_ros2 and rpos) else cpos
        if p:
            pos = (p[0], p[1], p[2])
        s = getattr(conf, 'CHARACTER_SCALE', None)
        if s:
            scale = (s[0], s[1], s[2])
        e = getattr(conf, 'DEFAULT_EULER', None)
        if e:
            euler = (e[0], e[1], e[2])
        i = getattr(conf, 'IDLE_ANIM_NAME', None)
        if i:
            idle = i
        _w("[lobby-char transform getSelectcharacterData(1): pos=%r scale=%r euler=%r idle=%r ros2=%s]"
           % (pos, scale, euler, idle, is_ros2))
    except Exception as ex:
        _w("[lobby-char transform read fail %r -> cited literals pos=%r scale=%r idle=%r]" % (ex, pos, scale, idle))
    return pos, scale, euler, idle


def _scene_body_part_models(sc):
    """Return the dressed-body PART models present on the scene (male_body/leg/head/hair, etc.) -- the resolved
    dataosha dress meshes that make a VISIBLE survivor, distinct from the bare male.gim skeleton."""
    out = []
    try:
        for m in list(sc.get_models()):
            try: fn = m.get_file_path() if hasattr(m, 'get_file_path') else getattr(m, 'filename', '')
            except Exception: fn = ''
            s = str(fn)
            for k in _LOBBY_PART_KEYS:
                if k in s and _model_visible(m):
                    out.append(m); break
    except Exception:
        pass
    return out


def _build_merged_lobby_character(pos=None, idle=None, male=True, reason=''):
    """Recover the lobby character with the safe merged-base path.

    This is not the old resolved-parts fallback that caused duplicate/glitched bodies. It calls cc_model.build(),
    which builds one animated `male_base.gim`/`female_base.gim` and attaches the `*_show.gim` meshes through the
    client's own UISelectCharacter.mergeModel path. Use only when the genuine UIMain/HallScene rebuild leaves no
    visible dataosha model."""
    try:
        if pos is None or idle is None:
            p, _s, _e, i = _read_hallscene_transform()
            if pos is None:
                pos = p
            if idle is None:
                idle = i
        ns = {}
        execfile(r"D:\Game\RosOfflineReborn\tools\cc_model.py", ns)
        build = ns.get('build')
        if callable(build):
            build(male=male, pos=pos, anim=idle)
            _w("[lobby-char] merged-base recovery dispatched reason=%r male=%s pos=%r idle=%r]" %
               (reason, male, pos, idle))
            return True
        _w("[lobby-char] merged-base recovery failed: cc_model.build missing]")
    except Exception as e:
        _w("[lobby-char] merged-base recovery ERR %r]" % e)
    return False


def _build_lobby_character(inst=None):
    """Render the GENUINE default lobby survivor in the hall self-card. Genuine-first, fallback-guaranteed:
      1) drive UIMain._display_self -> player.hallScene.createDressModelAsync -> onLoadDressModel (creates the
         base male.gim, places it at the genuine getSelectcharacterData(1) transform, applies DTS dress);
      2) WATCHDOG: if no visible body part is on the scene (DTS dress didn't render the body offline -- only the
         invisible male.gim skeleton), FALL BACK to placing the RESOLVED present parts at the SAME cited
         transform + idle. If body parts ARE present (genuine DTS wore them, or a prior build placed them), keep.
    Generation-guarded so repeated calls never double the character; main-thread (model work must be)."""
    if _hide_fallback_character():
        _clear_character()
        _w("[lobby-char skipped: fallback character hidden]")
        return
    import Globals as gg, BigWorld
    import world as W
    try: import math3d
    except Exception: math3d = None
    TT = getattr(W, 'TRANSIT_TYPE_CROSS', 0); LOOP = getattr(W, 'PLAY_FLAG_LOOP', 0)
    _LCHAR_GEN[0] += 1
    gen = _LCHAR_GEN[0]

    existing_bases = _scene_character_base_candidates()
    if len(existing_bases) == 1:
        existing_model = existing_bases[0][1]
        registered = False
        try:
            gid = getattr(BigWorld.player(), 'gid', None)
            registered, entry = _uimain_model_entry_valid(inst, gid, existing_model)
            if not registered and inst is not None:
                init_self_model = getattr(inst, '_init_self_model', None)
                if callable(init_self_model):
                    init_self_model(existing_model)
                    registered, entry = _uimain_model_entry_valid(inst, gid, existing_model)
        except Exception as e:
            _w("[lobby-char] existing-base native registration ERR %r" % e)
        if registered:
            _w("[lobby-char] kept existing single base model path=%s native_registered=True" %
               existing_bases[0][2])
            return
        _w("[lobby-char] existing base path=%s lacked complete native state; continuing genuine rebuild" %
           existing_bases[0][2])
    pos, scale, euler, idle = _read_hallscene_transform()

    female = False
    try:
        mp = str(getattr(BigWorld.player(), 'dts_show_model_path', '') or '')
        if 'female' in mp:
            female = True
    except Exception:
        pass
    parts = _LOBBY_FEMALE_PARTS if female else _LOBBY_MALE_PARTS

    def _scene():
        sc = None
        try: sc = W.get_active_scene()
        except Exception: sc = None
        if sc is None:
            sc = getattr(gg, 'loginScene', None)
        return sc

    def _clearall(sc):
        for m in list(sc.get_models()):
            try: fn = m.get_file_path() if hasattr(m, 'get_file_path') else getattr(m, 'filename', '')
            except Exception: fn = ''
            s = str(fn)
            if ('dataosha' in s) or ('terminator' in s) or ('zhongjiezhe' in s):
                try: m.destroy()
                except Exception:
                    try: sc.remove_object(m)
                    except Exception: pass

    def _place(model, path):
        sc = _scene()
        if sc is None or model is None:
            return
        try: sc.add_object(model)
        except Exception: pass
        try:
            if math3d is not None:
                model.scale = math3d.vector(scale[0], scale[1], scale[2])
                model.position = math3d.vector(pos[0], pos[1], pos[2])
        except Exception as e:
            _w("[lobby-char place-xform ERR %r]" % e)
        # rotation: euler is (0,0,0) for the lobby (DEFAULT_EULER) -> identity, so SKIP it (the math3d.matrix
        # build differs across engine builds: euler_to_matrix is absent on this one). Only rotate if non-zero.
        if math3d is not None and any(euler):
            for _api in ('euler_to_matrix', 'set_euler', 'setEuler'):
                try:
                    rm = math3d.matrix(); getattr(rm, _api)(math3d.vector(euler[0], euler[1], euler[2]))
                    model.do_rotation = rm; break
                except Exception:
                    continue
        try: model.cast_shadow = True; model.receive_shadow = True
        except Exception: pass
        # POSE-FLASH FIX (user: "it pose like that then poses correctly"): keep the model HIDDEN until the idle
        # animation is applied so the bind/T-pose never shows. Play the idle FIRST, reveal on the next frame
        # (the renderer has applied the idle pose by then).
        try: model.visible = False
        except Exception: pass
        played = None
        for an in (idle, 'login_idle_01', 'login_idle_sp_01'):
            try:
                model.play_animation(an, TT, -1, LOOP); played = an; break
            except Exception:
                pass

        def _reveal(_m=model):
            try: _m.visible = True
            except Exception: pass
        try: BigWorld.callback(0.06, _reveal)
        except Exception:
            try: model.visible = True
            except Exception: pass
        _w("[lobby-char] fallback placed %s pos=%r scale=%r idle=%r (hidden until posed)"
           % (path.split('/')[-1], pos, scale, played))

    def _mk(path):
        def cb(model, *a):
            if model is None:
                _w("[lobby-char] part MISSING (None): %s" % path); return
            if _LCHAR_GEN[0] != gen:
                try: model.destroy()
                except Exception: pass
                return
            try: _place(model, path)
            except Exception as e:
                _w("[lobby-char] place ERR %s %r" % (path, e))
        return cb

    _fb_dispatched = [False]
    _merged_dispatched = [False]

    def _fallback():
        if _LCHAR_GEN[0] != gen:
            return
        sc = _scene()
        if sc is None:
            return
        existing = _scene_body_part_models(sc)
        if len(existing) >= 1:
            _w("[lobby-char] %d body-part model(s) present -> genuine/prior dress kept, NO fallback" % len(existing))
            return
        if _fb_dispatched[0]:
            # already dispatched the parts this generation; they're still loading -> don't double-dispatch
            return
        _fb_dispatched[0] = True
        _w("[lobby-char] no visible body parts (male.gim skeleton only) -> FALLBACK: resolved parts at cited pos")
        _clearall(sc)
        for p in parts:
            try: W.create_model_async(p, _mk(p))
            except Exception as e:
                _w("[lobby-char] dispatch ERR %s %r" % (p, e))

    def _merged_watchdog(reason):
        if _LCHAR_GEN[0] != gen or _merged_dispatched[0]:
            return
        sc = _scene()
        if sc is None:
            return
        existing = _scene_body_part_models(sc)
        if existing:
            _w("[lobby-char] merged watchdog kept %d visible source-backed model(s) reason=%s" %
               (len(existing), reason))
            return
        _merged_dispatched[0] = True
        _w("[lobby-char] genuine path produced no visible model -> merged-base recovery reason=%s" % reason)
        _build_merged_lobby_character(pos=pos, idle=idle, male=(not female), reason=reason)

    def _genuine():
        sc = _scene()
        if sc is None:
            BigWorld.callback(0.3, _genuine); return
        if _LCHAR_GEN[0] != gen:
            return
        ran = False
        if inst is not None:
            # Prefer the owner-aware native reset.  Do not destroy scene models
            # first: resetMainModel/HallScene.resetCharacterModel must reconcile
            # their own model and loader references before _display_self runs.
            for nm in ('resetMainModel', '_display_self'):
                fn = getattr(inst, nm, None)
                if callable(fn):
                    try:
                        fn(); ran = True
                        _w("[lobby-char] GENUINE %s driven (createDressModelAsync -> onLoadDressModel)" % nm)
                        break
                    except Exception as e:
                        _w("[lobby-char] %s ERR %r" % (nm, e))
        if not ran:
            if _allow_lobby_part_fallback():
                _w("[lobby-char] no UIMain inst/_display_self -> diagnostic resolved-parts fallback")
                _fallback()
            else:
                _w("[lobby-char] no UIMain inst/_display_self; using merged-base recovery]")
                _build_merged_lobby_character(pos=pos, idle=idle, male=(not female), reason='genuine-not-run')
            return
        if _allow_lobby_part_fallback():
            BigWorld.callback(2.5, _fallback)
            BigWorld.callback(4.5, _fallback)
        else:
            # The native call can return successfully while HallScene owns a deleted
            # space object, producing no model at all.  Preserve the genuine-first
            # contract, then recover with one merged base plus the shipped *_show
            # dress meshes only when a delayed scene census proves it stayed empty.
            BigWorld.callback(2.5, lambda: _merged_watchdog('genuine-empty+2.5s'))
            BigWorld.callback(4.5, lambda: _merged_watchdog('genuine-empty+4.5s'))
            _w("[lobby-char] genuine path ran; exact merged-base empty-scene watchdog scheduled]")
    BigWorld.callback(0.0, _genuine)


# legacy flag retained for compatibility (no longer gates clearing; the survivor build supersedes it)
_SHOW_CHARACTER = False


def _seed_userinput(g):
    """STEP 0 — KEYSTONE (FIX_01). UIMain.on_enter:1583-1584 calls
       Globals.userInput.SendMessage('IptMsg_ShowSysMouse', flag, bool) to switch the PC mouse into the hall-UI
       cursor context. Offline userInput is None -> AttributeError aborts on_enter, skipping L1585..1932 (the
       currency value-set, the activity-entrance binding, daily-pay countdown, ...). Seed a non-None no-op
       receiver so on_enter runs to completion."""
    try:
        if getattr(g, 'userInput', None) is None:
            class _NoopInputComp(object):
                def SendMessage(self, *a, **k):
                    return None
                def GetComponent(self, *a, **k):
                    return self
                def __getattr__(self, n):
                    def _noop(*a, **k):
                        return None
                    return _noop
            class _NoopInput(object):
                def __init__(self):
                    self._comp = _NoopInputComp()
                    self._comp.fightOperation = self._comp
                def SendMessage(self, *a, **k):
                    return None
                def GetComponent(self, *a, **k):
                    return self._comp
                def __getattr__(self, n):
                    def _noop(*a, **k):
                        return None
                    return _noop
            g.userInput = _NoopInput()
            _w("[STEP0 seeded Globals.userInput so on_enter passes 1583]")
        else:
            _w("[STEP0 Globals.userInput already present: %r]" % (getattr(g, 'userInput', None),))
    except Exception as e:
        _w("[STEP0 userInput seed ERR %r]" % e)


def _get_switches():
    """The game's switches module is the branch-selected facade loaded as 'shared.switches' (NOT top-level
       'switches' -- `import switches` fails from our execfile context). Resolve it from sys.modules / UIMain."""
    try:
        m = sys.modules.get('shared.switches')
        if m is not None:
            return m
        um = sys.modules.get('ui.UIMain')
        if um is not None and getattr(um, 'switches', None) is not None:
            return um.switches
        for k, mod in list(sys.modules.items()):
            if isinstance(k, str) and k.endswith('.switches') and mod is not None:
                return mod
    except Exception as e:
        _w("[_get_switches ERR %r]" % e)
    return None


def _force_chat_switches():
    """STEP 5b (FIX_03 3b). Text chat ON (editable input + live channel tabs), voice OFF (no ccminiInstance)."""
    sw = _get_switches()
    if sw is None:
        _w("[STEP5 switches module not found]"); return
    for nm, val in (('SysEnableHallChat', True), ('EnableDtsCCMini', False), ('SysEnableBigSpeaker', False)):
        try: setattr(sw, nm, val)
        except Exception as e: _w("[STEP5 switch %s ERR %r]" % (nm, e))
    _w("[STEP5 chat switches restored: text chat on, voice off %r]" % getattr(sw, '__name__', '?'))


def _seed_entrance_switches():
    """STEP 3a (FIX_04 §6). Open the activity-entrance gate switches so the RightTop/FunctionEntrance panels
       bind their entries instead of setTouchEnabled(False)/systemJumpTip."""
    sw = _get_switches()
    if sw is None:
        _w("[STEP3 switches module not found]"); return
    gates = (
        'URGENT_SWITCH_ENABLE_NEW_PLAYER_TASK', 'URGENT_SWITCH_ENABLE_TIME_LIMIT_ACTIVITY_MAIN',
        'URGENT_SWITCH_ENABLE_DAILY_ACTIVITY', 'EnableWelfare', 'EnableLimitPackage',
        'URGENT_SWITCH_ENABLE_FREE_TREASURE_CHEST',
        'EnableDtsAppearance', 'SysEnableProfile', 'PCEnableMode', 'EnableNewPCSetting',
        'URGENT_SWITCH_ENABLE_SHARE',
    )
    done = []
    for nm in gates:
        try:
            setattr(sw, nm, True); done.append(nm)
        except Exception as e:
            _w("[STEP3 switch %s ERR %r]" % (nm, e))
    _w("[STEP3 entrance switches restored on %r: %s]" % (getattr(sw, '__name__', '?'), done))


def _patch_meethttp():
    """on_enter (after the keystone) reaches L1733 -> meethttp.httpMeetMyInfo -> HttpHelper.post_by_callback ->
       urllib.splittype(None) -> TypeError (no meet/analytics URL offline) -> aborts on_enter again, skipping the
       currency value-set (L1837) + onInitMainActivityEnter (L1932, binds activity entrances). No-op the analytics
       call so on_enter runs to completion."""
    try:
        mh = sys.modules.get('meethttp')
        if mh is None:
            try: mh = __import__('meethttp')
            except Exception as e: _w("[meethttp import skip %r]" % e); mh = None
        if mh is not None:
            for nm in ('httpMeetMyInfo', 'httpMeetReport', 'httpMeet'):
                fn = getattr(mh, nm, None)
                if callable(fn) and not getattr(fn, '_cc_noop', False):
                    def _mk(name):
                        def _noop(*a, **k):
                            return None
                        _noop._cc_noop = True
                        return _noop
                    try: setattr(mh, nm, _mk(nm)); _w("[STEP-extra no-op'd meethttp.%s]" % nm)
                    except Exception as e: _w("[meethttp patch %s ERR %r]" % (nm, e))
    except Exception as e:
        _w("[meethttp patch ERR %r]" % e)


def _seed_open_activities(g):
    """STEP 3a (FIX_04 §6b). Seed the server OPEN-STATE dict so the entrance catalog filter passes for the four
       headline activities; fired into the live UIMain later via onMainEntranceOpenStateChange."""
    try:
        import time
        try:
            from ClientConsts import MainActivityEntranceJumpID as J
            ids = [J.JUMP_MONTHLY_BENEFIT, J.JUMP_CARNIVAL_MISSION, J.JUMP_LUCKY_CARNIVAL, J.JUMP_NEW_PLAYER_TASK]
        except Exception:
            ids = [992, 8, 301, 408]
        far = int(time.time()) + 30 * 24 * 3600
        g.MainEntranceOpenActivities = dict((i, far) for i in ids)
        _w("[STEP3 restored core activity entrances=%r]" % (g.MainEntranceOpenActivities,))
    except Exception as e:
        _w("[STEP3 open-activities seed ERR %r]" % e)


def _strip_leftnav_filters(UIMain):
    """Repair stale class-level button mutations and disable only the proven Commander row.

    Limited Holiday Bonus, Spring Offer, and the live Million Reward Quiz are not
    represented in UIMain.btn_func_list. They are owned by UIG89MainScene and are
    filtered by exact leaf widget path in _hide_named_uimain_paths().
    """
    changed = 0
    try:
        lst = getattr(UIMain, 'btn_func_list', None)
        if not lst:
            _w('[STEP6 btn_func_list empty/absent]')
            return 0
        preserved_paths = (
            'anchor-middle-left/entry/activities',
            'anchor-upper-right/common-entry/welfare',
            'anchor-upper-right/common-entry/limit-welfare',
        )
        for d in lst:
            try:
                if not hasattr(d, 'get'):
                    continue
                _w('[STEP6 entrance candidate: %r]' % (d,))
                p = str(d.get('path', ''))
                if p in preserved_paths:
                    repaired = []
                    for key in ('disabled', 'visible', 'touch_enabled'):
                        if key in d:
                            d.pop(key, None)
                            repaired.append(key)
                    if repaired:
                        changed += 1
                        _w('[STEP6 repaired stale core entrance path=%s removed=%r]' %
                           (p, repaired))
                unwanted_paths = (
                    'anchor-middle-left/commander/commander_btn',
                )
                if p in unwanted_paths:
                    d['disabled'] = True
                    d['visible'] = False
                    d['touch_enabled'] = False
                    changed += 1
                    _group = 'Commander' if 'commander' in p else 'Welfare'
                    _w('[STEP6 disabled unwanted UIMain group=%s path=%s]' % (_group, p))
                    continue
                if p.startswith('anchor-middle-left/entry/') and 'touch_filter' in d:
                    d.pop('touch_filter', None)
                    changed += 1
            except Exception:
                pass
        _w('[STEP6 named-event filter changed %d entries]' % changed)
    except Exception as e:
        _w('[STEP6 strip ERR %r]' % e)
    return changed


def _hide_named_uimain_paths(uiMgr, g):
    """Hide only source-proven broken leaves, never shared parents or resident controllers."""
    hidden = []

    def _hide(owner, path, label):
        getter = getattr(owner, 'get_widget_by_path', None) if owner is not None else None
        if not callable(getter):
            return False
        try:
            widget = getter(path)
            if widget is None:
                return False
            widget.setVisible(False)
            try: widget.setEnabled(False)
            except Exception: pass
            try: widget.setTouchEnabled(False)
            except Exception: pass
            hidden.append('%s:%s' % (label, path))
            _w('[named UIMain leaf hidden label=%s owner=%s path=%s]' %
               (label, getattr(getattr(owner, '__class__', None), '__name__', '?'), path))
            return True
        except Exception as e:
            _w('[named UIMain leaf hide ERR label=%s path=%s err=%r]' % (label, path, e))
            return False

    def _show(owner, path, label):
        getter = getattr(owner, 'get_widget_by_path', None) if owner is not None else None
        if not callable(getter):
            return False
        try:
            widget = getter(path)
            if widget is None:
                return False
            widget.setVisible(True)
            try: widget.setEnabled(True)
            except Exception: pass
            try: widget.setTouchEnabled(True)
            except Exception: pass
            _w('[named UIMain core restored label=%s path=%s]' % (label, path))
            return True
        except Exception as e:
            _w('[named UIMain core restore ERR label=%s path=%s err=%r]' %
               (label, path, e))
            return False

    try:
        inst = None
        for a in dir(uiMgr):
            vv = getattr(uiMgr, a, None)
            if hasattr(vv, 'items'):
                for _, obj in vv.items():
                    if getattr(getattr(obj, '__class__', None), '__name__', '') == 'UIMain':
                        inst = obj
                        break
            if inst is not None:
                break
        # UIMain.on_enter currently aborts in embedded UIMainDailyActivity before native
        # visibility initialization finishes. Restore only the requested Events parent leaf.
        _show(inst, 'anchor-middle-left/entry/activities', 'Events')
        _hide(inst, 'anchor-middle-left/commander/commander_btn', 'Commander')

        # UIMain._get_ui stores the separately-rendered UIG89MainScene component on
        # self.g89na_main. Its promotion leaves are not descendants of UIMain.panel.widget.
        g89na_main = getattr(inst, 'g89na_main', None) if inst is not None else None
        if g89na_main is None:
            g89na_main = getattr(uiMgr, 'UIG89MainScene', None)
        spring_hidden = _hide(g89na_main, 'anchor-upper-left/ui_spring_offer', 'Spring Offer')
        holiday_hidden = _hide(g89na_main, 'anchor-upper-left/ui_holiday',
                               'Limited Holiday Bonus')
        quiz_hidden = _hide(g89na_main, 'anchor-upper-left/ui_quest',
                            'Million Reward Quiz')
        if not spring_hidden or not holiday_hidden or not quiz_hidden:
            _w('[named UIMain G89 owner/result owner=%r spring=%r holiday=%r quiz=%r]' %
               (g89na_main, spring_hidden, holiday_hidden, quiz_hidden))
    except Exception as e:
        _w('[named widget hide ERR %r]' % e)
    _w('[named UIMain widgets hidden: %r]' % hidden)
    return hidden


def _enable_hall_touch_filters(g):
    """Mirror the hall-ready state for the offline lobby.

    The ROS2/reference build had WidgetTouchesBinder touch-filter bits; this OLD 32-bit build does not expose
    that API (WidgetTouchBinding only has path/func/user_data/audio_type). The still-important part here is that
    the fallback Athlete path never runs the genuine `setInHall(True)` / `setHallSceneReady(True)` chain, so
    Globals.isInHall stayed False and downstream lobby code could take non-hall branches. Keep the genuine setter
    calls when present, otherwise set the module flags directly and log the binder API status explicitly."""
    ok = []
    try:
        for nm in ('setHallSceneReady', 'setInHall'):
            fn = getattr(g, nm, None)
            if callable(fn):
                try: fn(True); ok.append(nm)
                except Exception as e: _w("[STEP6 Globals.%s(True) ERR %r]" % (nm, e))
        for nm in ('hallSceneReady', 'isInHall'):
            try:
                if getattr(g, nm, None) is not True:
                    setattr(g, nm, True); ok.append('direct.%s' % nm)
            except Exception as e:
                _w("[STEP6 direct Globals.%s=True ERR %r]" % (nm, e))
        tf = '<absent>'
        api = []
        try:
            WTBmod = __import__('libclaudia.Classes.WidgetTouchesBinder', fromlist=['WidgetTouchesBinder'])
            WTB = getattr(WTBmod, 'WidgetTouchesBinder', None)
            tf = getattr(WTB, 'touchFilters', '<absent>')
            fn = getattr(WTB, 'enableBindingFilter', None)
            if callable(fn):
                api.append('enableBindingFilter')
                try:
                    import ClientConsts as C
                    for cn in ('UI_TOUCH_FILTER_IN_HALL', 'UI_TOUCH_FILTER_HALL_SCENE_READY'):
                        if hasattr(C, cn):
                            fn(getattr(C, cn)); ok.append('WTB.%s' % cn)
                except Exception as e:
                    _w("[STEP6 WTB enable constants ERR %r]" % e)
        except Exception as e:
            api.append('importERR:%r' % (e,))
        _w("[STEP6 hall-state mirror: called %r -> binder_api=%r touchFilters=%r hallSceneReady=%r isInHall=%r]"
           % (ok, api, tf, getattr(g, 'hallSceneReady', '?'), getattr(g, 'isInHall', '?')))
    except Exception as e:
        _w("[STEP6 enable_hall_touch_filters ERR %r]" % e)
    return ok


def _preimport_settings():
    """STEP 4 (FIX_02 §2.1). Pre-import + swallow-wrap the on-demand settings UIs so the gear builds to
       completion instead of aborting on the first offline gap. Returns the wrapped classes."""
    wrapped = []
    for mod in ('ui.UISettingForPC', 'ui.UISettings', 'ui.UIScopeSettingPanel'):
        try:
            m = __import__(mod, fromlist=['*'])
            base = mod.split('.')[-1]
            cls = getattr(m, base, None)
            if cls is not None:
                _wrap_swallow(cls); wrapped.append(base)
        except Exception as e:
            _w("[STEP4 preimport %s skip %r]" % (mod, e))
    _w("[STEP4 settings UIs pre-imported+wrapped: %s]" % wrapped)


def _preimport_controllers():
    """STEP 7 (FIX_05 §B). Pre-import + swallow-wrap the left-nav target controllers so a click OPENS the panel
       (chrome) instead of the panel's own on_enter aborting it back out of the active list. The data each panel
       shows is server-fed (mostly blocked offline); this only makes the panel STAY so item-6 clickability is
       demonstrable. UIHotActivityJumpBase is the shared base whose on_enter derefs the enter-param."""
    mods = ('ui.UIMallController', 'ui.UISupplyController', 'ui.UIPayController',
            'ui.UIDtsAppearanceMainController',
            'ui.UIDtsAppearanceCostume', 'ui.UIDtsAppearanceRole', 'ui.UIDtsAppearanceWeapon',
            'ui.UIDtsAppearanceVehicle', 'ui.UIDtsAppearanceOthers', 'ui.UIDtsAppearanceMall',
            'ui.UIDtsAppearanceWorkShop', 'ui.UIDtsAppearanceRepertory',
            'ui.UIDtsAppearanceVehicleCultivate', 'ui.UIDtsAppearanceCostumeCultivate',
            'ui.UIDtsAppearanceWeaponCultivate', 'ui.UIDecomposeAppearance',
            'ui.dtsAppearance.DtsAppearanceRightPanelPattern1',
            'ui.dtsAppearance.DtsAppearanceRightPanelPattern2',
            'ui.dtsAppearance.DtsRepertoryRightPanel',
            'ui.dtsAppearance.DtsAppearanceMiscPanel',
            'ui.dtsAppearance.DtsRepertoryMiscPanel',
            'ui.dtsAppearance.DtsAppearanceLeftPanelModel',
            'ui.dtsAppearance.DtsAppearanceLeftPanelItemModel',
            'ui.dtsAppearance.DtsAppearanceFilterAndSortUtils',
            'ui.dtsAppearance.DtsAppearanceFullScreenUtils',
            'ui.dtsAppearance.DtsAppearanceRightTabPanel',
            'ui.dtsAppearance.DtsAppearanceRemake',
            'ui.activities.UIHotActivityJumpBase',
            # OLD UIMain direct button targets. These exist in script.npk but were previously lazy-imported
            # only after the click, so their first offline Awake/on_enter gap could make a button look inert.
            'ui.UIDtsActivity', 'ui.UIFriendship', 'ui.UIRankList', 'ui.UINationalRank',
            'ui.UIMeetMainPage', 'ui.UIWelfareController', 'ui.UILimitWelfareController',
            'ui.UIDailyActivity', 'ui.UIItemDisplay',
            'ui.UIGift', 'ui.UIAssistant', 'ui.UICCLive', 'ui.UIDtsOccupationController',
            'ui.UIMainBattleGroundInvite', 'ui.UIMainBattleGroundShare',
            'ui.UIChatEmotionPanel',
            'ui.UIBattleGroundsMatchTimer',
            # Legacy/reference BraveBook modules are kept as optional imports for mixed dumps, but the current
            # OLD UIMain.btn_func_list does not expose a brave_book button.
            'ui.UIBraveBookController', 'ui.UIBraveBookMain', 'ui.UIBraveBookEntrance')
    done = []
    for mod in mods:
        try:
            m = __import__(mod, fromlist=['*'])
            base = mod.split('.')[-1]
            cls = getattr(m, base, None)
            if cls is not None:
                _wrap_swallow(cls); done.append(base)
        except Exception as e:
            _w("[STEP7 preimport %s skip %r]" % (mod, e))
    # re-run the component-awake wrap so the newly-imported ui.* Behaviours are guarded too
    try: _wrap_component_awakes()
    except Exception: pass
    _w("[STEP7 controllers pre-imported+wrapped: %s]" % done)


def _patch_chat_cache():
    """Make UIDtsChat.sendMessage safe offline.

    In the genuine client iChat.onBecomePlayer/loadChatHistory seeds chatCache.privateChatBuffer['recentMsg'].
    The fallback lobby skips that entity path, so a real Send click reaches chatCache.addRecentMsg and raises
    KeyError('recentMsg'). Seed and guard that one cache key; keep the existing UIDtsChat code path intact."""
    try:
        ccache = __import__('ui.chat.chatCache', fromlist=['*'])

        def ensure():
            buf = getattr(ccache, 'privateChatBuffer', None)
            if not isinstance(buf, dict):
                buf = {}
                try: setattr(ccache, 'privateChatBuffer', buf)
                except Exception: pass
            try:
                if not isinstance(buf.get('recentMsg', None), list):
                    buf['recentMsg'] = []
            except Exception:
                buf['recentMsg'] = []
            return buf

        ensure()
        orig = getattr(ccache, 'addRecentMsg', None)
        if callable(orig) and not getattr(orig, '_cc_recent_guard', False):
            def addRecentMsg(msg, *a, **k):
                buf = ensure()
                try:
                    return orig(msg, *a, **k)
                except Exception as e:
                    try:
                        recent = buf.setdefault('recentMsg', [])
                        try:
                            if msg in recent:
                                recent.remove(msg)
                        except Exception:
                            pass
                        recent.append(msg)
                        while len(recent) > 30:
                            recent.pop(0)
                        _w("[chatCache.addRecentMsg fallback after %r]" % (e,))
                    except Exception as e2:
                        _w("[chatCache.addRecentMsg fallback ERR %r / %r]" % (e, e2))
                    return None
            addRecentMsg._cc_recent_guard = True
            try: ccache.addRecentMsg = addRecentMsg
            except Exception as e: _w("[chatCache.addRecentMsg patch set ERR %r]" % e)
        _w("[chatCache recentMsg seeded+guarded]")
    except Exception as e:
        _w("[chatCache patch ERR %r]" % e)


def _patch_new_recharge():
    """Let the first-recharge popup survive offline when its 3D reward preview has no valid visible object."""
    try:
        m = __import__('ui.UINewRecharge', fromlist=['UINewRecharge'])
        cls = getattr(m, 'UINewRecharge', None)
        if cls is None:
            _w("[UINewRecharge patch: class not found]"); return

        def _active_ui_names():
            try:
                import Globals as _gg
                return list(getattr(_gg.uiMgr, '____all_ui__', []))
            except Exception:
                return []

        def _recharge_active():
            return bool(getattr(sys, '_cc_recharge_model_protect', False)) or ('UINewRecharge' in _active_ui_names())

        def _visible_arg(args, kwargs):
            vals = []
            try: vals.extend(list(args))
            except Exception: pass
            try:
                for _k, _v in kwargs.items():
                    if _k in ('visible', 'isVisible', 'show', 'flag'):
                        vals.append(_v)
            except Exception:
                pass
            for v in vals:
                if v is True:
                    return True
                if v is False:
                    return False
            if vals:
                try:
                    if vals[-1] in (0, 1):
                        return bool(vals[-1])
                except Exception:
                    pass
            return None

        def _protect_models(reason, seconds=2.0):
            try:
                import BigWorld
                token = int(getattr(sys, '_cc_recharge_model_protect_token', 0)) + 1
                sys._cc_recharge_model_protect_token = token
                sys._cc_recharge_model_protect = True
                _w("[UINewRecharge model protect ON reason=%s]" % reason)
                def _clear():
                    try:
                        if getattr(sys, '_cc_recharge_model_protect_token', None) == token:
                            sys._cc_recharge_model_protect = False
                            _w("[UINewRecharge model protect OFF reason=%s]" % reason)
                    except Exception:
                        pass
                try: BigWorld.callback(seconds, _clear)
                except Exception: pass
            except Exception as e:
                _w("[UINewRecharge model protect ERR %r]" % e)

        def _guard_uimain_model_visibility():
            try:
                um = __import__('ui.UIMain', fromlist=['UIMain'])
                UIMain = getattr(um, 'UIMain', None)
                if UIMain is None:
                    return
                for nm in ('setModelVisible', 'setMainModelVisible'):
                    orig = getattr(UIMain, nm, None)
                    if not callable(orig) or getattr(orig, '_cc_recharge_visible_guard', False):
                        continue
                    def _mk(_orig, _nm):
                        def _safe(self, *a, **k):
                            desired = _visible_arg(a, k)
                            try:
                                r = _orig(self, *a, **k)
                            except Exception as e:
                                _w("[UIMain.%s skipped offline: %r]" % (_nm, e))
                                r = None
                            if desired is True:
                                _force_lobby_character_visible('UIMain.%s desired=%r' % (_nm, desired))
                            return r
                        _safe._cc_recharge_visible_guard = True
                        return _safe
                    try:
                        setattr(UIMain, nm, _mk(orig, nm))
                        _w("[UIMain.%s guarded for UINewRecharge visibility]" % nm)
                    except Exception as e:
                        _w("[UIMain.%s guard set ERR %r]" % (nm, e))
            except Exception as e:
                _w("[UIMain model visibility guard ERR %r]" % e)

        _guard_uimain_model_visibility()

        def _restore_uimain_and_character(reason):
            """UINewRecharge hides UIMain on enter. If leave aborts offline, explicitly show it again."""
            _protect_models(reason, 2.5)
            try:
                import Globals as _gg
                inst = getattr(getattr(_gg, 'uiMgr', None), 'UIMain', None)
                try:
                    if inst is not None:
                        inst.modelVisible = True
                except Exception:
                    pass
                fn = getattr(inst, 'displayAll', None) if inst is not None else None
                if callable(fn):
                    try:
                        fn()
                        _w("[UINewRecharge restored UIMain.displayAll reason=%s]" % reason)
                    except Exception as e:
                        _w("[UINewRecharge displayAll restore ERR %r]" % e)
                for nm in ('setModelVisible', 'setMainModelVisible'):
                    try:
                        fn2 = getattr(inst, nm, None) if inst is not None else None
                        if callable(fn2):
                            fn2(True)
                    except Exception as e:
                        _w("[UINewRecharge %s(True) restore ERR %r]" % (nm, e))
            except Exception as e:
                _w("[UINewRecharge restore UIMain ERR %r]" % e)
            n = _force_lobby_character_visible(reason)
            try:
                import BigWorld
                BigWorld.callback(0.05, lambda: _force_lobby_character_visible(reason + '/late-visible'))
                def _build_if_missing():
                    try:
                        if _force_lobby_character_visible(reason + '/pre-rebuild-check') <= 0:
                            _build_merged_lobby_character(reason=reason)
                    except Exception:
                        pass
                if n <= 0:
                    BigWorld.callback(0.2, _build_if_missing)
                BigWorld.callback(0.6, lambda: _force_lobby_character_visible(reason + '/post-rebuild'))
            except Exception:
                pass

        def _guard_hallscene_set_model_visible():
            try:
                import helpers.character_scene as CS
                HS = getattr(CS, 'HallScene', None)
                orig = getattr(HS, 'setModelVisible', None) if HS is not None else None
                if callable(orig) and not getattr(orig, '_cc_visible_guard', False):
                    def _mirror_state(self, desired):
                        try:
                            self.modelVisible = bool(desired)
                        except Exception:
                            pass
                        try:
                            for load in list(getattr(self, 'loaders', []) or []):
                                try:
                                    load.isVisible = bool(desired)
                                except Exception:
                                    pass
                        except Exception:
                            pass
                    def setModelVisible(self, *a, **k):
                        desired = _visible_arg(a, k)
                        if desired is not None and _recharge_active():
                            _mirror_state(self, desired)
                            if desired is True:
                                _force_lobby_character_visible('HallScene.setModelVisible desired=True skipped during UINewRecharge')
                            _w("[HallScene.setModelVisible(%r) skipped during UINewRecharge]" % desired)
                            return None
                        try:
                            r = orig(self, *a, **k)
                        except Exception as e:
                            _w("[HallScene.setModelVisible skipped offline: %r]" % (e,))
                            if desired is not None:
                                _mirror_state(self, desired)
                            r = None
                        if desired is True:
                            _force_lobby_character_visible('HallScene.setModelVisible desired=%r' % desired)
                        return r
                    setModelVisible._cc_visible_guard = True
                    try:
                        HS.setModelVisible = setModelVisible
                        _w("[HallScene.setModelVisible guarded for offline model previews]")
                    except Exception as e:
                        _w("[HallScene.setModelVisible guard set ERR %r]" % e)
            except Exception as e:
                _w("[HallScene.setModelVisible guard ERR %r]" % e)

        _guard_hallscene_set_model_visible()

        orig_enter = vars(cls).get('on_enter')
        if callable(orig_enter) and not getattr(orig_enter, '_cc_enter_guard_v2', False):
            def on_enter(self, *a, **k):
                _protect_models('UINewRecharge.on_enter', 4.0)
                try:
                    return orig_enter(self, *a, **k)
                finally:
                    pass
            on_enter._cc_enter_guard_v2 = True
            try:
                cls.on_enter = on_enter
                _w("[UINewRecharge.on_enter guarded]")
            except Exception as e:
                _w("[UINewRecharge.on_enter patch set ERR %r]" % e)

        orig = vars(cls).get('_displayModel')
        if callable(orig) and not getattr(orig, '_cc_model_guard_v2', False):
            def _displayModel(self, *a, **k):
                _protect_models('UINewRecharge._displayModel', 4.0)
                try:
                    r = orig(self, *a, **k)
                except Exception as e:
                    _w("[UINewRecharge._displayModel skipped offline: %r]" % (e,))
                    r = None
                return r
            _displayModel._cc_model_guard = True
            _displayModel._cc_model_guard_v2 = True
            try:
                cls._displayModel = _displayModel
                _w("[UINewRecharge._displayModel guarded]")
            except Exception as e:
                _w("[UINewRecharge patch set ERR %r]" % e)
        orig_leave = vars(cls).get('on_leave')
        if callable(orig_leave) and not getattr(orig_leave, '_cc_leave_guard_v2', False):
            def on_leave(self, *a, **k):
                _protect_models('UINewRecharge.on_leave', 3.0)
                try:
                    r = orig_leave(self, *a, **k)
                except Exception as e:
                    _w("[UINewRecharge.on_leave skipped invalid offline reset: %r]" % (e,))
                    r = None
                _restore_uimain_and_character('UINewRecharge.on_leave')
                return r
            on_leave._cc_leave_guard = True
            on_leave._cc_leave_guard_v2 = True
            try:
                cls.on_leave = on_leave
                _w("[UINewRecharge.on_leave guarded]")
            except Exception as e:
                _w("[UINewRecharge.on_leave patch set ERR %r]" % e)
        for modname in ('ui.uiUtils.ModelDisplayUtils', 'uiUtils.ModelDisplayUtils'):
            try:
                md = __import__(modname, fromlist=['*'])
                mdcls = getattr(md, 'ModelDisplayUtils', None)
                if mdcls is not None:
                    def _mk_display_guard(_orig, _nm):
                        def _safe(self, *a, **k):
                            _guard_hallscene_set_model_visible()
                            try:
                                return _orig(self, *a, **k)
                            except Exception as e:
                                _w("[ModelDisplayUtils.%s skipped offline: %r]" % (_nm, e))
                                return None
                        _safe._cc_display_guard = True
                        return _safe
                    for _nm in ('display_reset', 'stopDisplayModel', 'startDisplayAvatarModel',
                                'startWeaponModelDisplay', 'startBattlegroundPropModelDisplay',
                                'startVehicleModelDisplay', 'startMultipleDisplay'):
                        _orig_m = getattr(mdcls, _nm, None)
                        if callable(_orig_m) and not getattr(_orig_m, '_cc_display_guard', False):
                            try:
                                setattr(mdcls, _nm, _mk_display_guard(_orig_m, _nm))
                                _w("[ModelDisplayUtils.%s guarded via %s]" % (_nm, modname))
                            except Exception as e:
                                _w("[ModelDisplayUtils.%s guard set ERR %r]" % (_nm, e))
                dr = getattr(md, 'display_reset', None)
                if callable(dr) and not getattr(dr, '_cc_reset_guard', False):
                    def display_reset(*a, **k):
                        try:
                            return dr(*a, **k)
                        except Exception as e:
                            _w("[ModelDisplayUtils.display_reset skipped offline: %r]" % (e,))
                            return None
                    display_reset._cc_reset_guard = True
                    try:
                        md.display_reset = display_reset
                        _w("[ModelDisplayUtils.display_reset guarded via %s]" % modname)
                    except Exception as e:
                        _w("[ModelDisplayUtils.display_reset patch set ERR %r]" % e)
            except Exception:
                pass
    except Exception as e:
        _w("[UINewRecharge patch ERR %r]" % e)


def _find_live_instance(cls):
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


def _patch_uimain_missing_handlers(UIMain):
    """Fix OLD btn_func_list rows that point at UIMain even though the real handler lives elsewhere."""
    if UIMain is None:
        return
    try:
        cur = getattr(UIMain, 'onCommanderBtnEvent', None)
        if callable(cur) and getattr(cur, '_cc_delegate', False):
            return
        if cur is None:
            def onCommanderBtnEvent(self, *a, **k):
                try:
                    uiModes = getattr(self, 'uiModes', None)
                    fn = getattr(uiModes, 'onCommanderBtnEvent', None)
                    if callable(fn):
                        _w("[UIMain.onCommanderBtnEvent delegated to UIModes]")
                        return fn(*a, **k)
                except Exception as e:
                    _w("[UIMain.onCommanderBtnEvent delegate ERR %r]" % e)
                return None
            onCommanderBtnEvent._cc_delegate = True
            UIMain.onCommanderBtnEvent = onCommanderBtnEvent
            _w("[patched missing UIMain.onCommanderBtnEvent delegate]")
    except Exception as e:
        _w("[patch missing UIMain handlers ERR %r]" % e)


def _store_ui_active():
    try:
        import Globals
        mgr = getattr(Globals, 'uiMgr', None)
        all_ui = getattr(mgr, '____all_ui__', None) or {}
        names = ('UIMallController', 'UIMall', 'UIMallCloth', 'UISupplyPackage',
                 'UISupplyPackageWeapon', 'UIAdvanceSupplyPackage',
                 'UIAdvanceSupplyPackageVehicle', 'UIPayment', 'UIShareMall')
        for name in names:
            try:
                if isinstance(all_ui, dict):
                    if name in all_ui and all_ui.get(name) is not None:
                        return name
                elif name in all_ui:
                    return name
            except Exception:
                pass
    except Exception:
        pass
    return None


def _store_touch_is_open_event(args):
    if not args:
        return True

    def _phase_is_ended(value, default=None):
        if value is None:
            return default
        try:
            if type(value).__name__ in ('int', 'long'):
                return int(value) == 2
        except Exception:
            pass
        try:
            iv = int(value)
            if iv in (0, 1, 2, 3):
                return iv == 2
        except Exception:
            pass
        try:
            s = "%r %s" % (value, value)
            if 'Ended' in s or 'ENDED' in s:
                return True
            if ('Began' in s or 'BEGAN' in s or 'Moved' in s or 'MOVED' in s or
                    'Cancel' in s or 'CANCEL' in s):
                return False
        except Exception:
            pass
        return default

    try:
        if len(args) >= 2:
            hit = _phase_is_ended(args[1], None)
            if hit is not None:
                return hit
    except Exception:
        pass
    try:
        for arg in args:
            phase = getattr(arg, 'phase', None)
            hit = _phase_is_ended(phase, None)
            if hit is not None:
                return hit
    except Exception:
        pass
    return True


def _enter_store_controller_from_uimain(inst, reason=''):
    try:
        current = _store_ui_active()
        if current is not None:
            _w("[STORE entry skip reason=%s active=%s]" % (reason, current))
            return current
        import Globals
        mgr = getattr(Globals, 'uiMgr', None)
        if mgr is None or not hasattr(mgr, 'enter_ui'):
            _w("[STORE entry no uiMgr reason=%s]" % reason)
            return None
        payloads = ({'parent': inst}, {'args': {'parent': inst}}, [])
        last = None
        for payload in payloads:
            try:
                _w("[STORE entry enter_ui UIMallController reason=%s payload=%r]" % (reason, payload))
                last = mgr.enter_ui('UIMallController', payload)
                break
            except Exception as e:
                _w("[STORE entry payload failed %r: %r]" % (payload, e))
        _w("[STORE entry result=%r active=%s]" % (last, _store_ui_active()))
        return last
    except Exception as e:
        _w("[STORE entry ERR reason=%s: %r]\n%s" % (reason, e, traceback.format_exc()))
    return None


def _patch_uimain_store_entry(UIMain):
    if UIMain is None:
        return
    try:
        orig = getattr(UIMain, 'onMallEvent', None)
        if callable(orig) and not getattr(orig, '_cc_store_entry_safe', False):
            def onMallEvent(self, *a, **k):
                _w("[STORE UIMain.onMallEvent called args=%r active=%s]" %
                   (tuple([type(x).__name__ for x in a]), _store_ui_active()))
                result = None
                try:
                    result = orig(self, *a, **k)
                except Exception as e:
                    _w("[STORE UIMain.onMallEvent original ERR %r]" % e)
                if _store_touch_is_open_event(a) and _store_ui_active() is None:
                    _enter_store_controller_from_uimain(self, 'UIMain.onMallEvent')
                return result
            onMallEvent._cc_store_entry_safe = True
            onMallEvent._tol = True
            try:
                setattr(UIMain, 'onMallEvent', onMallEvent)
                _w("[STORE UIMain.onMallEvent wrapped]")
            except Exception as e:
                _w("[STORE onMallEvent patch set ERR %r]" % e)
        else:
            _w("[STORE UIMain.onMallEvent missing or already wrapped]")
    except Exception as e:
        _w("[STORE onMallEvent patch ERR %r]" % e)


def _force_store_button_binding(UIMain=None, inst=None):
    try:
        if inst is None and UIMain is not None:
            inst = _find_live_instance(UIMain)
        if inst is None:
            _w("[STORE bind skip: UIMain instance not found]")
            return False
        btn = getattr(inst, 'b_mall', None)
        if btn is None:
            for path in ('anchor-middle-left/entry/mall', 'entry/mall'):
                try:
                    getter = getattr(inst, 'get_widget_by_path', None)
                    if callable(getter):
                        btn = getter(path)
                        if btn is not None:
                            break
                except Exception:
                    pass
        if btn is None:
            _w("[STORE bind skip: mall widget not found]")
            return False
        for target in (btn, getattr(btn, 'underlyingCCWidget', None)):
            if target is None:
                continue
            for mn, val in (('setVisible', True), ('setTouchEnabled', True),
                            ('setEnabled', True), ('setBright', True)):
                fn = getattr(target, mn, None)
                if callable(fn):
                    try: fn(val)
                    except Exception: pass
        if not getattr(inst, '_cc_store_button_bound', False):
            def _mall_touch(sender=None, etype=None, *extra):
                try:
                    _w("[STORE direct mall widget touch etype=%r active=%s]" % (etype, _store_ui_active()))
                    if _store_touch_is_open_event((sender, etype) + extra):
                        _enter_store_controller_from_uimain(inst, 'direct mall widget touch')
                except Exception as e:
                    _w("[STORE direct mall widget touch ERR %r]" % e)
            add = getattr(btn, 'addTouchEventListener', None)
            if callable(add):
                try:
                    add(_mall_touch)
                    setattr(inst, '_cc_store_button_bound', True)
                    _w("[STORE direct mall widget listener installed]")
                except Exception as e:
                    _w("[STORE addTouchEventListener fail: %r]" % e)
            else:
                _w("[STORE mall widget has no addTouchEventListener]")
        return True
    except Exception as e:
        _w("[STORE bind ERR %r]\n%s" % (e, traceback.format_exc()))
    return False


_APPEARANCE_UI_NAMES = (
    'UIDtsAppearanceMainController', 'UIDtsAppearanceCostume', 'UIDtsAppearanceRole',
    'UIDtsAppearanceWeapon', 'UIDtsAppearanceVehicle', 'UIDtsAppearanceOthers',
    'UIDtsAppearanceMall', 'UIDtsAppearanceWorkShop', 'UIDtsAppearanceRepertory',
    'UIDtsAppearanceVehicleCultivate', 'UIDtsAppearanceCostumeCultivate',
    'UIDtsAppearanceWeaponCultivate', 'UIDecomposeAppearance', 'UIMoneyExchange',
    'UIAdditionalCurrency',
)


def _ui_instance_active(inst):
    if inst is None:
        return False
    for attr in ('is_enter', 'isEnter', 'isEntered', 'entered', '_is_enter'):
        try:
            val = getattr(inst, attr, None)
        except Exception:
            continue
        if val is None:
            continue
        try:
            if callable(val):
                val = val()
            return bool(val)
        except Exception:
            continue
    return True


def _appearance_ui_active(include_controller=True):
    try:
        import Globals
        mgr = getattr(Globals, 'uiMgr', None)
        all_ui = getattr(mgr, '____all_ui__', None) or {}
        for name in _APPEARANCE_UI_NAMES:
            if not include_controller and name == 'UIDtsAppearanceMainController':
                continue
            try:
                if isinstance(all_ui, dict):
                    if name in all_ui and _ui_instance_active(all_ui.get(name)):
                        return name
                elif name in all_ui:
                    try:
                        inst = all_ui[name]
                    except Exception:
                        inst = None
                    if inst is None or _ui_instance_active(inst):
                        return name
            except Exception:
                pass
    except Exception:
        pass
    return None


def _enter_appearance_controller_from_uimain(inst, reason=''):
    try:
        current = _appearance_ui_active()
        if current is not None:
            _w("[LOOKS entry skip reason=%s active=%s]" % (reason, current))
            return current
        import Globals
        mgr = getattr(Globals, 'uiMgr', None)
        if mgr is None or not hasattr(mgr, 'enter_ui'):
            _w("[LOOKS entry no uiMgr reason=%s]" % reason)
            return None
        payloads = ({'parent': inst}, {'args': {'parent': inst}}, [])
        last = None
        for payload in payloads:
            try:
                _w("[LOOKS entry enter_ui UIDtsAppearanceMainController reason=%s payload=%r]" %
                   (reason, payload))
                last = mgr.enter_ui('UIDtsAppearanceMainController', payload)
                break
            except Exception as e:
                _w("[LOOKS entry payload failed %r: %r]" % (payload, e))
        _w("[LOOKS entry result=%r active=%s]" % (last, _appearance_ui_active()))
        return last
    except Exception as e:
        _w("[LOOKS entry ERR reason=%s: %r]\n%s" % (reason, e, traceback.format_exc()))
    return None


def _patch_uimain_looks_entry(UIMain):
    if UIMain is None:
        return
    try:
        orig = getattr(UIMain, 'onChangeClothesPressEvent', None)
        if callable(orig) and not getattr(orig, '_cc_looks_entry_safe', False):
            def onChangeClothesPressEvent(self, *a, **k):
                _w("[LOOKS UIMain.onChangeClothesPressEvent called args=%r active=%s]" %
                   (tuple([type(x).__name__ for x in a]), _appearance_ui_active()))
                result = None
                try:
                    result = orig(self, *a, **k)
                except Exception as e:
                    _w("[LOOKS UIMain.onChangeClothesPressEvent original ERR %r]" % e)
                if _store_touch_is_open_event(a) and _appearance_ui_active() is None:
                    _enter_appearance_controller_from_uimain(self, 'UIMain.onChangeClothesPressEvent')
                return result
            onChangeClothesPressEvent._cc_looks_entry_safe = True
            onChangeClothesPressEvent._tol = True
            try:
                setattr(UIMain, 'onChangeClothesPressEvent', onChangeClothesPressEvent)
                _w("[LOOKS UIMain.onChangeClothesPressEvent wrapped]")
            except Exception as e:
                _w("[LOOKS onChangeClothesPressEvent patch set ERR %r]" % e)
        else:
            _w("[LOOKS UIMain.onChangeClothesPressEvent missing or already wrapped]")
    except Exception as e:
        _w("[LOOKS onChangeClothesPressEvent patch ERR %r]" % e)


def _force_looks_button_binding(UIMain=None, inst=None):
    try:
        if inst is None and UIMain is not None:
            inst = _find_live_instance(UIMain)
        if inst is None:
            _w("[LOOKS bind skip: UIMain instance not found]")
            return False
        btn = None
        for attr in ('b_change_clothes', 'changeClothesBtn', 'change_clothes'):
            try:
                btn = getattr(inst, attr, None)
                if btn is not None:
                    break
            except Exception:
                pass
        if btn is None:
            for path in ('anchor-middle-left/entry/change_clothes', 'entry/change_clothes'):
                try:
                    getter = getattr(inst, 'get_widget_by_path', None)
                    if callable(getter):
                        btn = getter(path)
                        if btn is not None:
                            break
                except Exception:
                    pass
        if btn is None:
            _w("[LOOKS bind skip: change_clothes widget not found]")
            return False
        for target in (btn, getattr(btn, 'underlyingCCWidget', None)):
            if target is None:
                continue
            for mn, val in (('setVisible', True), ('setTouchEnabled', True),
                            ('setEnabled', True), ('setBright', True)):
                fn = getattr(target, mn, None)
                if callable(fn):
                    try: fn(val)
                    except Exception: pass
        if not getattr(inst, '_cc_looks_button_bound', False):
            def _looks_touch(sender=None, etype=None, *extra):
                try:
                    _w("[LOOKS direct widget touch etype=%r active=%s]" %
                       (etype, _appearance_ui_active()))
                    if _store_touch_is_open_event((sender, etype) + extra):
                        _enter_appearance_controller_from_uimain(inst, 'direct looks widget touch')
                except Exception as e:
                    _w("[LOOKS direct widget touch ERR %r]" % e)
            add = getattr(btn, 'addTouchEventListener', None)
            if callable(add):
                try:
                    add(_looks_touch)
                    setattr(inst, '_cc_looks_button_bound', True)
                    _w("[LOOKS direct widget listener installed]")
                except Exception as e:
                    _w("[LOOKS addTouchEventListener fail: %r]" % e)
            else:
                _w("[LOOKS widget has no addTouchEventListener]")
        return True
    except Exception as e:
        _w("[LOOKS bind ERR %r]\n%s" % (e, traceback.format_exc()))
    return False


def _wire_start_button(stub, g):
    """Offline Start/Ready bridge.

    Keep the genuine UIModes state machine in charge of button visibility, but replace
    the missing server match push with a local MATCHING/NONE push. This avoids the old
    broken forced-both Start+Ready patch while making Start visibly enter matching."""
    try:
        import time
        try: import BigWorld
        except Exception: BigWorld = None

        UIModes = None
        UIMain = None
        UIMainBattleGroundTeam = None
        for mod in list(sys.modules.values()):
            try:
                c = getattr(mod, 'UIModes', None)
                if isinstance(c, type):
                    UIModes = c
                cm = getattr(mod, 'UIMain', None)
                if isinstance(cm, type):
                    UIMain = cm
                ct = getattr(mod, 'UIMainBattleGroundTeam', None)
                if isinstance(ct, type):
                    UIMainBattleGroundTeam = ct
            except Exception:
                pass
        if UIModes is None and UIMainBattleGroundTeam is None:
            _w("[wire_start: Start/Ready UI classes not found yet]")
            return

        def _battle_state(name, fallback):
            try:
                import const
                return getattr(const.BattleMatchState, name)
            except Exception:
                return fallback

        def _wall_now():
            try:
                return float(time.time())
            except Exception:
                return 0.0

        def _match_clock_now():
            """Clock domain used by the genuine match elapsed UI.

            The offline client can have client_utils.getServerSysTime() in Unix
            epoch seconds while BigWorld.serverTime is zero/space-time. The
            matching UI uses BigWorld.serverTime for elapsed display, so seed the
            start value from that clock and use a local wall-clock override below.
            """
            try:
                st = getattr(BigWorld, 'serverTime', None) if BigWorld is not None else None
                if callable(st):
                    st = st()
                st = float(st)
                if st >= 0:
                    return st
            except Exception:
                pass
            return 0.0

        def _player():
            try:
                p = BigWorld.player() if BigWorld is not None else None
            except Exception:
                p = None
            return p if p is not None else stub

        def _live_match_uis():
            um = _find_live_instance(UIMain)
            modes = getattr(um, 'uiModes', None) if um is not None else None
            if modes is None:
                modes = _find_live_instance(UIModes)
            team = _find_live_instance(UIMainBattleGroundTeam)
            seen = set()
            targets = []
            for target in (um, modes, team):
                if target is None:
                    continue
                try:
                    ident = id(target)
                    if ident in seen:
                        continue
                    seen.add(ident)
                except Exception:
                    pass
                targets.append(target)
            return targets

        def _call_matching(target, state, start, is_auto):
            if target is None:
                return
            for args in ((state, start, is_auto), (state,), ()):
                try:
                    fn = getattr(target, 'onMatching', None)
                    if callable(fn):
                        fn(*args)
                        try:
                            if state != _battle_state('NONE', 0):
                                _stop_genuine_match_count(target)
                        except Exception:
                            pass
                        return
                except TypeError:
                    continue
                except Exception as e:
                    _w("[wire_start %s.onMatching%r ERR %r]" %
                       (getattr(getattr(target, '__class__', None), '__name__', '?'), args, e))
                    return

        def _format_match_elapsed(seconds):
            try:
                seconds = int(max(0, seconds))
            except Exception:
                seconds = 0
            try:
                import client_utils
                return client_utils.formatTimeInterval(seconds)
            except Exception:
                return "%dm %02ds" % (seconds // 60, seconds % 60)

        def _timer_instance():
            try:
                timer_cls = None
                for mod in list(sys.modules.values()):
                    c = getattr(mod, 'UIBattleGroundsMatchTimer', None) if mod is not None else None
                    if isinstance(c, type):
                        timer_cls = c
                        break
                return _find_live_instance(timer_cls)
            except Exception:
                return None

        def _match_timer_targets():
            targets = []
            try:
                targets.extend(_live_match_uis())
            except Exception:
                pass
            timer = _timer_instance()
            if timer is not None:
                targets.append(timer)
            seen = set()
            out = []
            for target in targets:
                if target is None:
                    continue
                try:
                    ident = id(target)
                    if ident in seen:
                        continue
                    seen.add(ident)
                except Exception:
                    pass
                out.append(target)
            return out

        def _stop_genuine_match_count(target):
            stopped = 0
            if target is None:
                return 0
            stop = getattr(target, 'StopCoroutine', None)
            if callable(stop):
                keys = []
                for attr in ('_match_count_coroutine', 'match_count_coroutine'):
                    try:
                        val = getattr(target, attr, None)
                        if val is not None:
                            keys.append(val)
                    except Exception:
                        pass
                keys.extend(('_match_count', 'match_count', '_match_count_coroutine'))
                for key in keys:
                    try:
                        stop(key)
                        stopped += 1
                    except Exception:
                        pass
            for attr in ('_match_count_coroutine', 'match_count_coroutine'):
                try: setattr(target, attr, None)
                except Exception: pass
            return stopped

        def _stop_all_genuine_match_counts():
            stopped = 0
            for target in _match_timer_targets():
                try:
                    stopped += _stop_genuine_match_count(target)
                except Exception:
                    pass
            return stopped

        def _matching_elapsed_labels():
            labels = []
            for target in _match_timer_targets():
                label = None
                try:
                    label = getattr(target, 't_matching_time', None)
                except Exception:
                    label = None
                if label is None:
                    getter = getattr(target, 'get_widget_by_path', None)
                    if callable(getter):
                        for path in ('time-elapsed', 'anchor-upper-middle/match/time-elapsed',
                                     'anchor-upper-right/match/time-elapsed'):
                            try:
                                label = getter(path)
                                if label is not None:
                                    break
                            except Exception:
                                pass
                if label is not None and callable(getattr(label, 'setString', None)):
                    labels.append(label)
            return labels

        def _widget_by_paths(target, paths):
            getter = getattr(target, 'get_widget_by_path', None) if target is not None else None
            if callable(getter):
                for path in paths:
                    try:
                        widget = getter(path)
                        if widget is not None:
                            return widget
                    except Exception:
                        pass
            return None

        def _set_widget_visible(widget, visible):
            changed = False
            for target in (widget, getattr(widget, 'underlyingCCWidget', None)):
                if target is None:
                    continue
                for mn in ('setVisible', 'SetVisible', 'setActive'):
                    fn = getattr(target, mn, None)
                    if callable(fn):
                        try:
                            fn(bool(visible))
                            changed = True
                            break
                        except Exception:
                            pass
            return changed

        def _drive_matching_progress(target, cur=23, total=60):
            if target is None:
                return False
            for attr, val in (('_local_current', cur), ('_local_target', total)):
                try: setattr(target, attr, val)
                except Exception: pass
            fn = getattr(target, 'onUpdateMatchingProgress', None)
            if callable(fn):
                for args in ((cur, total, 0.15), (cur, total)):
                    try:
                        fn(*args)
                        return True
                    except TypeError:
                        continue
                    except Exception:
                        break
            amount = _widget_by_paths(target, ('time-predicted/amount',
                                               'anchor-upper-middle/match/time-predicted/amount',
                                               'anchor-upper-right/match/time-predicted/amount'))
            if amount is not None and callable(getattr(amount, 'setString', None)):
                try:
                    amount.setString("%02d/%02d" % (cur, total))
                    return True
                except Exception:
                    pass
            return False

        def _polish_match_timer_widgets():
            progress = 0
            hidden = 0
            try:
                _stop_all_genuine_match_counts()
                for target in _live_match_uis():
                    if _drive_matching_progress(target):
                        progress += 1
                timer = _timer_instance()
                if timer is not None:
                    if _drive_matching_progress(timer):
                        progress += 1
                    # This row tracks a backend ETA offline and was previously hidden.
                    # Keep the player-count amount/progress, but hide the misleading ETA timer.
                    for path in ('time-predicted', 'time-predicted/time',
                                 'time-predicted/predicted'):
                        if _set_widget_visible(_widget_by_paths(timer, (path,)), False):
                            hidden += 1
            except Exception as e:
                _w("[wire_start timer polish ERR %r]" % e)
            return progress, hidden

        def _refresh_match_elapsed_label():
            try:
                _stop_all_genuine_match_counts()
                started = getattr(sys, '_ros_match_wall_start', None)
                if started is None:
                    started = _wall_now()
                    sys._ros_match_wall_start = started
                text = _format_match_elapsed(_wall_now() - float(started))
                count = 0
                for label in _matching_elapsed_labels():
                    try:
                        label.setString(text)
                        count += 1
                    except Exception:
                        pass
                return count
            except Exception as e:
                _w("[wire_start elapsed label ERR %r]" % e)
                return 0

        def _schedule_match_timer_polish():
            try:
                token = getattr(sys, '_ros_match_elapsed_token', None)
                _polish_match_timer_widgets()
                def _tick():
                    try:
                        if getattr(sys, '_ros_match_elapsed_token', None) != token:
                            return
                        pp = _player()
                        if getattr(pp, 'matchingState', _battle_state('NONE', 0)) == _battle_state('NONE', 0):
                            return
                        _polish_match_timer_widgets()
                    except Exception as e:
                        _w("[wire_start timer polish tick ERR %r]" % e)
                if BigWorld is not None:
                    for delay in (0.10, 0.55, 1.25):
                        try: BigWorld.callback(delay, _tick)
                        except Exception: pass
            except Exception as e:
                _w("[wire_start timer polish schedule ERR %r]" % e)

        def _schedule_match_elapsed_label():
            try:
                token = _wall_now()
                sys._ros_match_elapsed_token = token
                _refresh_match_elapsed_label()
                def _tick():
                    try:
                        if getattr(sys, '_ros_match_elapsed_token', None) != token:
                            return
                        pp = _player()
                        if getattr(pp, 'matchingState', _battle_state('NONE', 0)) == _battle_state('NONE', 0):
                            return
                        _refresh_match_elapsed_label()
                        if BigWorld is not None:
                            BigWorld.callback(0.75, _tick)
                    except Exception as e:
                        _w("[wire_start elapsed tick ERR %r]" % e)
                if BigWorld is not None:
                    BigWorld.callback(0.20, _tick)
                    BigWorld.callback(1.05, _tick)
            except Exception as e:
                _w("[wire_start elapsed schedule ERR %r]" % e)

        def _patch_offline_match_display_counter():
            patched = []
            classes = []
            try:
                if UIMainBattleGroundTeam is not None:
                    classes.append((UIMainBattleGroundTeam, 'UIMainBattleGroundTeam'))
            except Exception:
                pass
            try:
                for mod in list(sys.modules.values()):
                    c = getattr(mod, 'UIBattleGroundsMatchTimer', None) if mod is not None else None
                    if isinstance(c, type):
                        classes.append((c, 'UIBattleGroundsMatchTimer'))
                        break
            except Exception:
                pass
            seen = set()
            for cls, label in classes:
                try:
                    ident = id(cls)
                    if ident in seen:
                        continue
                    seen.add(ident)
                    orig = vars(cls).get('_display_matching_info')
                    if not callable(orig) or getattr(orig, '_cc_offline_timer_guard', False):
                        continue
                    def _mk(orig, label):
                        def _display_matching_info(self, *a, **k):
                            try:
                                return orig(self, *a, **k)
                            finally:
                                try: _stop_genuine_match_count(self)
                                except Exception: pass
                                try: _drive_matching_progress(self)
                                except Exception: pass
                                try: _refresh_match_elapsed_label()
                                except Exception: pass
                        _display_matching_info._cc_offline_timer_guard = True
                        _display_matching_info._tol = getattr(orig, '_tol', None) or True
                        return _display_matching_info
                    setattr(cls, '_display_matching_info', _mk(orig, label))
                    patched.append(label)
                except Exception as e:
                    _w("[wire_start display counter guard %s ERR %r]" % (label, e))
            if patched:
                _w("[wire_start display counter guarded: %s]" % ', '.join(patched))
            return patched

        def _enter_timer(state):
            try:
                if state == _battle_state('NONE', 0):
                    try:
                        g.uiMgr.leave_ui('UIBattleGroundsMatchTimer')
                    except Exception:
                        pass
                    return
                try:
                    g.uiMgr.enter_ui('UIBattleGroundsMatchTimer')
                except Exception as e:
                    _w("[wire_start timer enter skip %r]" % e)
                timer = None
                try:
                    timer = _timer_instance()
                except Exception:
                    timer = None
                if timer is not None:
                    _call_matching(timer, state, getattr(_player(), 'matchingStartTime', 0),
                                   getattr(_player(), 'matchingAuto', False))
            except Exception as e:
                _w("[wire_start timer drive ERR %r]" % e)

        def _refresh_ready_buttons():
            for target in _live_match_uis():
                for fnm in ('_refresh_ui_leader', '_refresh_members', '_refresh_auto_match',
                            '_refresh_go', '_refresh_ready'):
                    try:
                        fn = getattr(target, fnm, None)
                        if callable(fn):
                            fn()
                    except Exception as e:
                        _w("[wire_start refresh %s.%s ERR %r]" %
                           (getattr(getattr(target, '__class__', None), '__name__', '?'), fnm, e))

        def drive_cancel(*a, **k):
            try:
                pp = _player()
                state = _battle_state('NONE', 0)
                now = _match_clock_now()
                try:
                    sys._ros_last_drive_match_at = 0
                    sys._ros_match_elapsed_token = None
                    sys._ros_match_wall_start = None
                    sys._cc_match_entry_token = None
                    sys._cc_battle_entry_token = None
                    if not getattr(sys, '_cc_battle_entry_active', False):
                        sys._cc_smooth_loading_active = False
                except Exception:
                    pass
                for nm, val in (('matchingState', state), ('matchingStartTime', 0),
                                ('matchingAuto', True), ('matchTargetTime', 0),
                                ('hallTeamReady', False)):
                    try: setattr(pp, nm, val)
                    except Exception: pass
                for target in _live_match_uis():
                    _call_matching(target, state, now, True)
                _enter_timer(state)
                _refresh_ready_buttons()
                _w("[wire_start cancel OK state=%r]" % getattr(pp, 'matchingState', '?'))
            except Exception as e:
                _w("[wire_start cancel ERR %r]\n%s" % (e, traceback.format_exc()))
            return None

        def drive_entering(token=None):
            try:
                if token is not None and getattr(sys, '_cc_match_entry_token', None) != token:
                    _w("[wire_start entering skipped stale token=%r current=%r]" %
                       (token, getattr(sys, '_cc_match_entry_token', None)))
                    return None
                pp = _player()
                if getattr(pp, 'matchingState', _battle_state('NONE', 0)) == _battle_state('NONE', 0):
                    _w("[wire_start entering skipped: matching canceled]")
                    return None
                reason = _offline_battle_entry_block_reason()
                if reason:
                    _w("[wire_start entering blocked before teardown: %s]" % reason)
                    try:
                        sys._cc_smooth_loading_active = True
                        sys._cc_battle_entry_token = None
                    except Exception:
                        pass
                    _ensure_loading_cover(g, 35.0, True)
                    _set_loading_progress(g, 100.0)
                    def _blocked_done():
                        try:
                            drive_cancel()
                        except Exception as e:
                            _w("[wire_start blocked cancel ERR %r]" % e)
                        try:
                            _leave_loading_cover(g)
                        except Exception:
                            pass
                        try:
                            sys._cc_smooth_loading_active = False
                            sys._cc_battle_entry_active = False
                        except Exception:
                            pass
                        _w("[wire_start entering blocked recovered lobby]")
                    try:
                        if BigWorld is not None:
                            BigWorld.callback(0.75, _blocked_done)
                        else:
                            _blocked_done()
                    except Exception:
                        _blocked_done()
                    return None
                enter_state = _battle_state('ENTERING', 2)
                match_start = getattr(pp, 'matchingStartTime', _match_clock_now())
                try:
                    sys._ros_match_elapsed_token = None
                    sys._cc_smooth_loading_active = True
                except Exception:
                    pass
                for nm, val in (('matchingState', enter_state), ('hallTeamReady', True),
                                ('matchTargetTime', 0)):
                    try: setattr(pp, nm, val)
                    except Exception: pass
                for target in _live_match_uis():
                    _call_matching(target, enter_state, match_start, getattr(pp, 'matchingAuto', False))
                _enter_timer(enter_state)
                _ensure_loading_cover(g, 3.0, True)
                _w("[wire_start entering OK state=%r token=%r]" %
                   (getattr(pp, 'matchingState', '?'), token))
                _start_offline_battle_entry(g, token)
            except Exception as e:
                _w("[wire_start entering ERR %r]\n%s" % (e, traceback.format_exc()))
            return None

        def drive_match(*a, **k):
            try:
                pp = _player()
                wall = _wall_now()
                match_start = _match_clock_now()
                try:
                    last = getattr(sys, '_ros_last_drive_match_at', 0)
                    if last and abs(wall - last) < 0.5:
                        _w("[wire_start match skipped duplicate now=%r last=%r]" % (wall, last))
                        return None
                    sys._ros_last_drive_match_at = wall
                    sys._ros_match_wall_start = wall
                    sys._cc_match_entry_token = wall
                except Exception:
                    pass
                match_state = _battle_state('MATCHING', 1)
                for nm, val in (('matchingState', match_state), ('matchingStartTime', match_start),
                                ('matchingAuto', False), ('matchingRandom', False),
                                ('matchingRandomSize', 1), ('matchTargetTime', match_start + 35),
                                ('hallTeamSize', 1), ('matchingSubMode', 0),
                                ('hallTeamType', getattr(pp, 'hallTeamType', 4)),
                                ('hallTeamMapGroup', getattr(pp, 'hallTeamMapGroup', 1)),
                                ('mapID', getattr(pp, 'matchingMapID', 700)),
                                ('currentMapID', getattr(pp, 'matchingMapID', 700)),
                                ('matchingCommander', False), ('hallTeamReady', True)):
                    try: setattr(pp, nm, val)
                    except Exception: pass
                for target in _live_match_uis():
                    _call_matching(target, match_state, match_start, False)
                _enter_timer(match_state)
                _schedule_match_elapsed_label()
                _schedule_match_timer_polish()
                polish = _polish_match_timer_widgets()
                _w("[wire_start match OK state=%r start=%r wall=%r labels=%r polish=%r]" %
                   (getattr(pp, 'matchingState', '?'), getattr(pp, 'matchingStartTime', '?'),
                    wall, _refresh_match_elapsed_label(), polish))
                if BigWorld is not None:
                    token = getattr(sys, '_cc_match_entry_token', wall)
                    def _entering_tick():
                        drive_entering(token)
                    try: BigWorld.callback(5.0, _entering_tick)
                    except Exception: pass
                else:
                    drive_entering(getattr(sys, '_cc_match_entry_token', wall))
            except Exception as e:
                _w("[wire_start match ERR %r]\n%s" % (e, traceback.format_exc()))
            return None

        try:
            g._ros_drive_match = drive_match
            g._ros_cancel_match = drive_cancel
        except Exception:
            pass
        try:
            pp = _player()
            base = getattr(pp, 'base', None)
            if base is not None:
                for nm in ('createHallTeam', 'getReadyForBattleGround', 'matchBattleGround',
                           'match', 'changeHallTeamMapGroup', 'changeHallTeamMatchingRandom'):
                    try: setattr(base, nm, drive_match)
                    except Exception: pass
                for nm in ('notReadyForBattleGround', 'cancelMatchBattleGround'):
                    try: setattr(base, nm, drive_cancel)
                    except Exception: pass
            for nm in ('getReadyForBattleGround', 'matchBattleGround', 'match'):
                try: setattr(pp, nm, drive_match)
                except Exception: pass
            for nm in ('notReadyForBattleGround', 'cancelMatchBattleGround'):
                try: setattr(pp, nm, drive_cancel)
                except Exception: pass
        except Exception:
            pass

        def _wrap_start_method(cls, class_label, method_name, label, driver):
            if cls is None:
                return
            orig = vars(cls).get(method_name)
            if not callable(orig) or getattr(orig, '_cc_start_wire', False):
                return
            def _wrapped(self, *a, **k):
                should_drive = _store_touch_is_open_event(a)
                try:
                    r = orig(self, *a, **k)
                except Exception as e:
                    _w("[%s.%s orig ERR %r]" % (class_label, method_name, e)); r = None
                if should_drive:
                    _w("[%s.%s %s clicked -> offline driver]" %
                       (class_label, method_name, label))
                    try: driver()
                    except Exception as e: _w("[%s.%s driver ERR %r]" % (class_label, method_name, e))
                return r
            _wrapped._cc_start_wire = True
            _wrapped._tol = getattr(orig, '_tol', None) or True
            try:
                setattr(cls, method_name, _wrapped)
                _w("[wired %s.%s -> offline %s]" % (class_label, method_name, label))
            except Exception as e:
                _w("[wire_start set %s.%s ERR %r]" % (class_label, method_name, e))

        for cls, class_label in ((UIModes, 'UIModes'),
                                 (UIMainBattleGroundTeam, 'UIMainBattleGroundTeam')):
            _wrap_start_method(cls, class_label, 'onGoEvent', 'match', drive_match)
            _wrap_start_method(cls, class_label, 'onReadyEvent', 'ready/match', drive_match)
            _wrap_start_method(cls, class_label, 'onUndoReadyEvent', 'cancel', drive_cancel)
            _wrap_start_method(cls, class_label, 'onMatchCancelEvent', 'cancel', drive_cancel)

        def _widget_from(inst, attrs, paths):
            if inst is None:
                return None
            for attr in attrs:
                try:
                    btn = getattr(inst, attr, None)
                    if btn is not None:
                        return btn
                except Exception:
                    pass
            try:
                getter = getattr(inst, 'get_widget_by_path', None)
                if callable(getter):
                    for path in paths:
                        try:
                            btn = getter(path)
                            if btn is not None:
                                return btn
                        except Exception:
                            pass
            except Exception:
                pass
            return None

        def _enable_click_target(btn):
            for target in (btn, getattr(btn, 'underlyingCCWidget', None)):
                if target is None:
                    continue
                for mn, val in (('setTouchEnabled', True), ('setEnabled', True), ('setBright', True)):
                    fn = getattr(target, mn, None)
                    if callable(fn):
                        try: fn(val)
                        except Exception: pass

        def _bind_direct(btn, label, driver):
            if btn is None:
                return False
            _enable_click_target(btn)
            flag = '_cc_start_direct_' + label.replace('.', '_').replace('/', '_').replace('-', '_')
            for target in (btn, getattr(btn, 'underlyingCCWidget', None)):
                if target is None:
                    continue
                try:
                    if getattr(target, flag, False):
                        return False
                except Exception:
                    pass
                add = getattr(target, 'addTouchEventListener', None)
                if not callable(add):
                    continue
                def _direct_touch(sender=None, etype=None, *extra):
                    try:
                        if _store_touch_is_open_event((sender, etype) + extra):
                            _w("[wire_start direct %s clicked -> offline driver]" % label)
                            driver()
                    except Exception as e:
                        _w("[wire_start direct %s ERR %r]" % (label, e))
                try:
                    add(_direct_touch)
                    try: setattr(target, flag, True)
                    except Exception: pass
                    return True
                except Exception as e:
                    _w("[wire_start direct bind %s ERR %r]" % (label, e))
            return False

        def _bind_live_start_widgets():
            bound = []
            modes = None
            team = None
            try:
                for target in _live_match_uis():
                    if UIModes is not None and isinstance(target, UIModes):
                        modes = target
                    if UIMainBattleGroundTeam is not None and isinstance(target, UIMainBattleGroundTeam):
                        team = target
            except Exception:
                pass
            if modes is not None:
                rows = (
                    (('b_start',), ('start',), 'UIModes.start', drive_match),
                    (('b_ready',), ('ready_panel/ready', 'ready'), 'UIModes.ready', drive_match),
                    (('b_undo_ready',), ('ready_panel/undo-ready', 'undo-ready'), 'UIModes.undo-ready', drive_cancel),
                )
                for attrs, paths, label, driver in rows:
                    if _bind_direct(_widget_from(modes, attrs, paths), label, driver):
                        bound.append(label)
            if team is not None:
                rows = (
                    (('b_go',), ('anchor-bottom-right/go', 'go'), 'UIMainBattleGroundTeam.go', drive_match),
                    (('b_ready',), ('anchor-bottom-right/ready', 'ready'), 'UIMainBattleGroundTeam.ready', drive_match),
                    (('b_undo_ready',), ('anchor-bottom-right/undo-ready', 'undo-ready'), 'UIMainBattleGroundTeam.undo-ready', drive_cancel),
                    (('b_match_cancel',), ('anchor-upper-middle/match/cancel', 'match/cancel'), 'UIMainBattleGroundTeam.cancel', drive_cancel),
                )
                for attrs, paths, label, driver in rows:
                    if _bind_direct(_widget_from(team, attrs, paths), label, driver):
                        bound.append(label)
            if bound:
                _w("[wire_start direct listeners installed: %s]" % ', '.join(bound))
            return bound

        try:
            timer_mod = __import__('ui.UIBattleGroundsMatchTimer',
                                   fromlist=['UIBattleGroundsMatchTimer'])
            timer_cls = getattr(timer_mod, 'UIBattleGroundsMatchTimer', None)
            orig_cancel = getattr(timer_cls, 'onMatchCancelEvent', None) if timer_cls is not None else None
            if callable(orig_cancel) and not getattr(orig_cancel, '_cc_start_wire', False):
                def onMatchCancelEvent(self, *a, **k):
                    should_drive = _store_touch_is_open_event(a)
                    try:
                        r = orig_cancel(self, *a, **k)
                    except Exception as e:
                        _w("[UIBattleGroundsMatchTimer.onMatchCancelEvent orig ERR %r]" % e); r = None
                    if should_drive:
                        drive_cancel()
                    return r
                onMatchCancelEvent._cc_start_wire = True
                onMatchCancelEvent._tol = getattr(orig_cancel, '_tol', None) or True
                try:
                    timer_cls.onMatchCancelEvent = onMatchCancelEvent
                    _w("[wired UIBattleGroundsMatchTimer.onMatchCancelEvent -> offline cancel]")
                except Exception as e:
                    _w("[wire_start timer cancel set ERR %r]" % e)
        except Exception as e:
            _w("[wire_start timer cancel import skip %r]" % e)

        _patch_offline_match_display_counter()
        _bind_live_start_widgets()
        if _live_match_uis():
            try:
                _refresh_ready_buttons()
                _w("[wire_start: refreshed genuine Start/Ready visibility]")
            except Exception as e:
                _w("[wire_start refresh buttons ERR %r]" % e)
    except Exception as e:
        _w("[wire_start ERR %r]\n%s" % (e, traceback.format_exc()))


def _seed_graphics_settings(g):
    """STEP 4 (FIX_02 §2.2/2.3). Globals.graphicsMgr is None offline (PROBE_SETTINGS.txt) -> the graphics tab
       can't read/sync and Settings.__init__ can raise. Seed a minimal GraphicsManager-shaped stub covering every
       documented read, then ensure Globals.settings exists."""
    try:
        if getattr(g, 'graphicsMgr', None) is None:
            class _GfxMgr(object):
                def __init__(s):
                    s.qualityLevel = 2
                    s.frameRateMode = 1
                    s.csmLevel = 1
                    s.useBake = False
                    s.resolution = (1296, 759)
                    s.isMsaaOn = False
                    s.aoiLevel = 0
                    s.aoi8KLevel = 0
                    s.inGame = False
                def applySettings(s, *a, **k):       return None
                def applyLevel(s, *a, **k):          return None
                def updateDefaultParams(s, *a, **k): return None
                def getDefaultLevel(s, *a, **k):     return s.qualityLevel
                def getDefault8KLodLevel(s, *a, **k):return s.aoi8KLevel
            g.graphicsMgr = _GfxMgr()
            _w("[STEP4 seeded Globals.graphicsMgr stub]")
        # ensure the local settings store exists (self-seeds defaults; needs graphicsMgr present)
        if getattr(g, 'settings', None) is None:
            try:
                import helpers.settings as HS
                g.settings = HS.Settings()
                _w("[STEP4 created Globals.settings = helpers.settings.Settings()]")
            except Exception as e:
                _w("[STEP4 Globals.settings create skip %r]" % e)
    except Exception as e:
        _w("[STEP4 graphics seed ERR %r]" % e)


def _patch_events_welfare_inventory():
    """Trace the actual child data sources inside Events and Welfare, not their UIMain parent buttons."""
    for module_name, class_name in (
            ('ui.UIDtsActivity', 'UIDtsActivity'),
            ('ui.UIWelfareController', 'UIWelfareController'),
            ('ui.UILimitWelfareController', 'UILimitWelfareController')):
        try:
            mod = __import__(module_name, fromlist=[class_name])
            cls = getattr(mod, class_name, None)
            if cls is None:
                continue
            try:
                _w('[panel inventory class %s methods=%r]' % (class_name, sorted(vars(cls).keys())))
                for _name, _value in vars(cls).items():
                    _code = getattr(_value, 'func_code', None) or getattr(_value, '__code__', None)
                    if _code is not None:
                        _strings = [c for c in (_code.co_consts or ()) if isinstance(c, str)]
                        if _strings:
                            _w('[panel inventory code %s.%s strings=%r names=%r]' % (
                                class_name, _name, _strings, getattr(_code, 'co_names', ())))
            except Exception as e:
                _w('[panel inventory class scan %s ERR %r]' % (class_name, e))
            orig = vars(cls).get('on_enter')
            if orig is None or getattr(orig, '_cc_inventory', False):
                continue
            def _mk(orig, label, mod):
                def on_enter(self, *a, **k):
                    result = orig(self, *a, **k)
                    try:
                        _w('[panel inventory %s instance=%r]' % (label, vars(self)))
                    except Exception as e:
                        _w('[panel inventory %s instance ERR %r]' % (label, e))
                    try:
                        for key, value in vars(mod).items():
                            low = str(key).lower()
                            if any(t in low for t in ('activity', 'welfare', 'bonus', 'reward', 'quiz', 'offer')):
                                _w('[panel inventory %s module %s=%r]' % (label, key, value))
                    except Exception as e:
                        _w('[panel inventory %s module ERR %r]' % (label, e))
                    return result
                on_enter._cc_inventory = True
                return on_enter
            cls.on_enter = _mk(orig, class_name, mod)
            _w('[panel inventory installed %s]' % class_name)
        except Exception as e:
            _w('[panel inventory install %s ERR %r]' % (class_name, e))


def _patch_activity_autofill():
    """STEP 3b (FIX_04 §1). UIDtsActivity.on_enter zeroes its 4 dicts then calls
       player.base.queryAvailableActivity()/requestActivityLTInfo() (server RPCs that never reply offline) ->
       daily/online/announce tabs stay empty. Pre-import the panel and wrap on_enter to replay the genuine
       callback with an 'all available' dict built from the SHIPPED tables.DtsActivity config, so opening
       ACTIVITY shows the 3 client-fed tabs."""
    try:
        m = __import__('ui.UIDtsActivity', fromlist=['UIDtsActivity'])
        cls = getattr(m, 'UIDtsActivity', None)
        if cls is None:
            _w("[STEP3b UIDtsActivity not found]"); return
        _wrap_swallow(cls)
        orig = vars(cls).get('on_enter')
        if orig is not None and not getattr(orig, '_cc_actfill', False):
            def on_enter(self, *a, **k):
                try:
                    r = orig(self, *a, **k)
                except Exception as e:
                    _w("[STEP3b UIDtsActivity.on_enter orig ERR %r]" % e); r = None
                try:
                    import tables
                    # Mirror the native/server availability contract from a copied view of DtsActivity.
                    # Do not expose every shipped historical record. In 2026 most records are years expired.
                    import time as _time
                    _now = _time.time()
                    avail = {}
                    for _aid, _adata in tables.DtsActivity.items():
                        try:
                            if not bool(_adata.get('isRelease', False)):
                                continue
                            if not bool(_adata.get('isPCShow', False)):
                                continue
                            _online = _adata.get('ONLINE_TIME')
                            _offline = _adata.get('OFFLINE_TIME')
                            if _online:
                                if _now < _time.mktime(_time.strptime(_online, '%Y.%m.%d %H:%M:%S')):
                                    continue
                            if _offline:
                                if _now > _time.mktime(_time.strptime(_offline, '%Y.%m.%d %H:%M:%S')):
                                    _w('[STEP3b skipped expired activity id=%r title=%r offline=%s]' %
                                       (_aid, _adata.get('title'), _offline))
                                    continue
                            avail[_aid] = 1
                        except Exception as _filter_err:
                            _w('[STEP3b activity filter id=%r ERR %r]' % (_aid, _filter_err))
                    fn = getattr(self, 'onQueryAvailableActivity', None)
                    if callable(fn):
                        fn(avail)
                        _w("[STEP3b replayed onQueryAvailableActivity over %d configured activities]" % len(avail))
                except Exception as e:
                    _w("[STEP3b autofill ERR %r]" % e)
                return r
            on_enter._cc_actfill = True
            on_enter._tol = True
            try:
                cls.on_enter = on_enter
                _w("[STEP3b UIDtsActivity.on_enter wrapped for autofill]")
            except Exception as e:
                _w("[STEP3b wrap set ERR %r]" % e)
    except Exception as e:
        _w("[STEP3b activity autofill ERR %r]" % e)


def _wrap_hallscene_init(CS):
    """Make HallScene.__init__ survive offline. Genuine __init__ does GameObject.Find('SfxMgr').GetComponent(..)
    and scene.set_fog(..) AFTER setting the attrs onLoadDressModel needs (scene/model/selfLoader/loaders/
    modelVisible/loadDoneFlag/characterType); offline GameObject.Find returns None -> AttributeError aborts it.
    Wrap to swallow the post-essential crash and guarantee the critical attrs exist. Idempotent."""
    try:
        HS = getattr(CS, 'HallScene', None)
        if HS is None or getattr(HS.__init__, '_cc_tol', False):
            return
        orig_init = HS.__init__
        # the genuine character type the model is dressed as (10002 male default)
        ct_default = 10002
        try:
            import BigWorld
            ct_default = BigWorld.player().getCharacterType()
        except Exception:
            ct_default = 10002

        def _safe_init(self, scene, *a, **k):
            try:
                orig_init(self, scene, *a, **k)
            except Exception as e:
                _w("[STEP2 HallScene.__init__ partial offline (%r) -> ensuring essential attrs]" % e)
            if getattr(self, 'scene', None) is None:
                try: self.scene = scene
                except Exception: pass
            cam = None
            try: cam = getattr(getattr(self, 'scene', None), 'active_camera', None)
            except Exception: cam = None
            cam_pos = None
            try: cam_pos = getattr(cam, 'position', None)
            except Exception: cam_pos = None
            for nm, dv in (('model', None), ('selfLoader', None), ('loaders', []),
                           ('modelVisible', True), ('loadDoneFlag', False),
                           ('characterType', ct_default), ('bg_effect', None),
                           ('bg_motor_visible', False), ('translateCameraTimer', None),
                           ('cameraTranslateParam', None), ('curFlyDecorateID', 0),
                           ('sfx_mgr', None), ('cam_pos', cam_pos),
                           ('camera', cam), ('bkg_camera', cam),
                           ('bkg_camera_pos', cam_pos), ('cameraPhase', 0),
                           ('cameraPhaseTarget', 0), ('cameraOldPhase', 0),
                           ('cameraOldPos', cam_pos)):
                if not hasattr(self, nm) or getattr(self, nm, None) is None:
                    try: setattr(self, nm, dv)
                    except Exception: pass
        _safe_init._cc_tol = True
        try:
            HS.__init__ = _safe_init
            _w("[STEP2 wrapped HallScene.__init__ for offline survival]")
        except Exception as e:
            _w("[STEP2 HallScene.__init__ wrap ERR %r]" % e)
    except Exception as e:
        _w("[STEP2 wrap_hallscene_init ERR %r]" % e)


def _guard_hallscene_camera(CS):
    """STEP-store CRASH FIX (Task 2: opening STORE/SUPPLY killed ros64 on the native render a frame later).
    Both UIMallController.on_enter and UISupplyController.on_enter call
    BigWorld.player().hallScene.enterControllerTranslateCamera() (character_scene.py:739) ->
    init_cam_trans + translateCameraAndPlayer(1) -> a repeating Timer (_moveCameraTimerCallback) that swings
    the showcase CAMERA and the showcase PLAYER MODEL each tick."""
    try:
        HS = getattr(CS, 'HallScene', None)
        if HS is None:
            return
        orig = getattr(HS, 'enterControllerTranslateCamera', None)
        if orig is not None and not getattr(orig, '_cc_camguard', False):
            def _safe(self, *a, **k):
                try:
                    if getattr(self, 'cam_pos', None) is None:
                        cam = getattr(getattr(self, 'scene', None), 'active_camera', None)
                        self.cam_pos = getattr(cam, 'position', None)
                    return orig(self, *a, **k)
                except Exception as e:
                    _w("[enterControllerTranslateCamera swallow %r]" % e)
                    return None
            _safe._cc_camguard = True
            try:
                HS.enterControllerTranslateCamera = _safe
                _w("[STEP-store guarded HallScene.enterControllerTranslateCamera]")
            except Exception as e:
                _w("[STEP-store camera guard set ERR %r]" % e)

        orig_move_cb = getattr(HS, '_moveCameraTimerCallback', None)
        if orig_move_cb is not None and not getattr(orig_move_cb, '_cc_camguard', False):
            def _safe_move_cb(self, *a, **k):
                try:
                    if getattr(self, 'cam_pos', None) is None:
                        cam = getattr(getattr(self, 'scene', None), 'active_camera', None)
                        self.cam_pos = getattr(cam, 'position', None)
                    return orig_move_cb(self, *a, **k)
                except Exception as e:
                    _w("[HallScene._moveCameraTimerCallback safe swallow %r]" % e)
                    return None
            _safe_move_cb._cc_camguard = True
            try:
                HS._moveCameraTimerCallback = _safe_move_cb
            except Exception:
                pass

        orig_trans = getattr(HS, 'translateCameraAndPlayer', None)
        if orig_trans is not None and not getattr(orig_trans, '_cc_camguard', False):
            def _safe_trans(self, *a, **k):
                try:
                    if getattr(self, 'cam_pos', None) is None:
                        cam = getattr(getattr(self, 'scene', None), 'active_camera', None)
                        self.cam_pos = getattr(cam, 'position', None)
                    return orig_trans(self, *a, **k)
                except Exception as e:
                    _w("[HallScene.translateCameraAndPlayer safe swallow %r]" % e)
                    return None
            _safe_trans._cc_camguard = True
            try:
                HS.translateCameraAndPlayer = _safe_trans
            except Exception:
                pass
    except Exception as e:
        _w("[STEP-store guard_hallscene_camera ERR %r]" % e)


def _guard_hallscene_effects(CS):
    """Weapon/Vehicle Looks tabs use HallScene.showBgEffect + fireworks.
    Offline HallScene can have no SfxMgr, which used to abort the tab enter and leave
    the lobby background in a half-switched state. Keep the hall backdrop visible when
    the optional effect rig is unavailable, and make effect toggles idempotent."""
    try:
        HS = getattr(CS, 'HallScene', None)
        if HS is None:
            return

        orig_show_hall = getattr(HS, 'showHallScene', None)
        if callable(orig_show_hall) and not getattr(orig_show_hall, '_cc_looks_hallscene_guard', False):
            def _safe_show_hall(self, visible=True, *a, **k):
                try:
                    return orig_show_hall(self, visible, *a, **k)
                except Exception as e:
                    _w("[LOOKS HallScene.showHallScene fallback visible=%r: %r]" %
                       (visible, e))
                    return None
            _safe_show_hall._cc_looks_hallscene_guard = True
            try:
                HS.showHallScene = _safe_show_hall
            except Exception as e:
                _w("[LOOKS showHallScene guard set ERR %r]" % e)

        orig_bg = getattr(HS, 'showBgEffect', None)
        if callable(orig_bg) and not getattr(orig_bg, '_cc_looks_bgeffect_guard', False):
            def _safe_bg(self, visible=True, *a, **k):
                try:
                    return orig_bg(self, visible, *a, **k)
                except Exception as e:
                    try:
                        effect = getattr(self, 'bg_effect', None)
                        if not visible and effect is not None:
                            stop = getattr(effect, 'Stop', None)
                            if callable(stop):
                                stop()
                            self.bg_effect = None
                    except Exception:
                        pass
                    try:
                        show_hall = getattr(self, 'showHallScene', None)
                        if callable(show_hall):
                            show_hall(True)
                    except Exception:
                        pass
                    _w("[LOOKS HallScene.showBgEffect fallback visible=%r: %r]" %
                       (visible, e))
                    return None
            _safe_bg._cc_looks_bgeffect_guard = True
            try:
                HS.showBgEffect = _safe_bg
            except Exception as e:
                _w("[LOOKS showBgEffect guard set ERR %r]" % e)

        orig_fw = getattr(HS, 'setFireWorksVisible', None)
        if callable(orig_fw) and not getattr(orig_fw, '_cc_looks_fireworks_guard', False):
            def _safe_fw(self, visible=True, *a, **k):
                try:
                    return orig_fw(self, visible, *a, **k)
                except Exception as e:
                    _w("[LOOKS HallScene.setFireWorksVisible fallback visible=%r: %r]" %
                       (visible, e))
                    return None
            _safe_fw._cc_looks_fireworks_guard = True
            try:
                HS.setFireWorksVisible = _safe_fw
            except Exception as e:
                _w("[LOOKS setFireWorksVisible guard set ERR %r]" % e)

        _w("[LOOKS guarded HallScene background/effect toggles]")
    except Exception as e:
        _w("[LOOKS guard_hallscene_effects ERR %r]" % e)


def _disable_hallscene_character(CS):
    """Hidden-character mode: stop UIMain/HallScene from scheduling async dress-model work."""
    if not _hide_fallback_character():
        return
    try:
        HS = getattr(CS, 'HallScene', None)
        if HS is None or getattr(HS, '_ros_char_hidden', False):
            return

        def _noop(self, *a, **k):
            try:
                self.model = None
                self.loadDoneFlag = True
            except Exception:
                pass
            return None

        for nm in ('createDressModelAsync', 'onLoadDressModel', 'initDressInfo',
                   'updateDressInfo', 'resetMainModel'):
            try:
                setattr(HS, nm, _noop)
            except Exception:
                pass
        HS._ros_char_hidden = True
        _w("[STEP2 hidden-character: HallScene dress/model callbacks disabled]")
    except Exception as e:
        _w("[STEP2 disable_hallscene_character ERR %r]" % e)


def _ensure_render_context(g):
    """RENDER-CONTEXT guarantee (DEEP_05 U5 / item 1). A lobby sub-panel paints its 2D frame on the
    self-bootstrapped cocos canvas, but its 3D model-preview slots + camera nudges need a live, ACTIVE NeoX
    world scene. Make sure one is active before any panel opens: prefer the already-loaded create/login
    backdrop (Globals.loginScene = scene/hall2, kept by cc_create), set it active if the engine has no active
    scene; only as a last resort load the genuine default scene (Globals.loadDefaultScene = scene/hall2).
    Returns the active scene (or None). Idempotent + non-destructive (never re-loads when a scene is active,
    so it cannot duplicate the lobby character / backdrop)."""
    try:
        try: import world as W
        except Exception: W = None
        active = None
        if W is not None:
            try: active = W.get_active_scene()
            except Exception: active = None
        if active is not None:
            previous = getattr(g, 'loginScene', None)
            if previous is not active:
                try:
                    g.loginScene = active
                    _w("[render-context: canonicalized Globals.loginScene to active scene active_id=%r previous_id=%r]" %
                       (id(active), id(previous) if previous is not None else None))
                except Exception as e:
                    _w("[render-context canonicalize loginScene ERR %r]" % e)
            _w("[render-context: active scene present %r id=%r -> OK]" % (active, id(active)))
            return active
        login = getattr(g, 'loginScene', None)
        if login is not None and W is not None:
            try:
                W.set_active_scene(login)
                _w("[render-context: no active scene -> set_active_scene(Globals.loginScene)]")
                return login
            except Exception as e:
                _w("[render-context set_active_scene ERR %r]" % e)
        fn = getattr(g, 'loadDefaultScene', None)
        if callable(fn):
            try:
                fn()
                act = None
                if W is not None:
                    try: act = W.get_active_scene()
                    except Exception: act = None
                _w("[render-context: loadDefaultScene() (scene/hall2) -> active=%r]" % (act,))
                return act
            except Exception as e:
                _w("[render-context loadDefaultScene ERR %r]" % e)
        _w("[render-context: NO scene available (loginScene None, loadDefaultScene unavailable)]")
        return None
    except Exception as e:
        _w("[render-context ERR %r]" % e)
        return None


_MISSING = object()


def _obj_value(obj, names, default=None):
    for nm in names:
        try:
            if hasattr(obj, 'get'):
                v = obj.get(nm, None)
                if v is not None:
                    return v
        except Exception:
            pass
        try:
            if hasattr(obj, nm):
                return getattr(obj, nm)
        except Exception:
            pass
    return default


def _is_text_value(value):
    try:
        return isinstance(value, basestring)
    except NameError:
        return isinstance(value, str)


def _looks_like_trans_key(value):
    if not _is_text_value(value):
        return False
    try:
        if len(value) != 32:
            return False
        int(value, 16)
        return True
    except Exception:
        return False


def _runtime_g89na_trans():
    candidates = []
    try:
        import __builtin__ as B
        candidates.append(getattr(B, '_g89na_trans', None))
    except Exception:
        pass
    try:
        import builtins as B
        candidates.append(getattr(B, '_g89na_trans', None))
    except Exception:
        pass
    try:
        candidates.append(globals().get('_g89na_trans', None))
    except Exception:
        pass
    for fn in candidates:
        if callable(fn):
            return fn
    return None


def _translate_text(value, default=None):
    if value is None:
        return default
    if not _looks_like_trans_key(value):
        return value
    fn = _runtime_g89na_trans()
    if callable(fn):
        try:
            translated = fn(value)
            if translated and translated != value:
                return translated
        except Exception:
            pass
    if default is not None:
        return default
    return value


def _raw_table_translator():
    fn = _runtime_g89na_trans()
    if callable(fn):
        return fn

    def _identity_trans(s):
        return s
    _identity_trans._cc_identity_trans = True
    return _identity_trans


def _tools_path(*parts):
    try:
        base = os.path.dirname(os.path.abspath(__file__))
    except Exception:
        try:
            base = os.path.dirname(os.path.abspath(_STUB))
        except Exception:
            base = os.getcwd()
    return os.path.join(base, *parts)


_LOOKS_OLD_DTS_TABLES = {
    'costume': ('_old_dts_costume_raw_cache',
                _tools_path('re', 'list', 'a2f095a2_1416.bin')),
    'weapon': ('_old_dts_weapon_raw_cache',
               _tools_path('re', 'list', '190f0c0a_226.bin')),
    'vehicle': ('_old_dts_vehicle_raw_cache',
                _tools_path('re', 'list', 'b8749560_1597.bin')),
    'others': ('_old_dts_other_raw_cache',
               _tools_path('re', 'list', '8f4932f0_1228.bin')),
}


_DTS_RAW_FILE_CACHE = {}


def _exec_data_table(path, cache_owner=None, cache_name=None, log_tag='LOOKS'):
    try:
        if path in _DTS_RAW_FILE_CACHE:
            return _DTS_RAW_FILE_CACHE[path]
        if cache_owner is not None and cache_name:
            rows = getattr(cache_owner, cache_name, None)
            if rows is not None:
                return rows
        ns = {'_g89na_trans': _raw_table_translator()}
        f = open(path, 'rb')
        try:
            text = f.read()
        finally:
            f.close()
        try:
            # In the embedded Py2 runtime, decompiled files containing non-ASCII
            # string literals must be compiled from unicode source.
            unicode_type = unicode
        except NameError:
            unicode_type = str
        try:
            if not isinstance(text, unicode_type):
                text = text.decode('utf-8', 'replace')
        except Exception:
            pass
        if path.endswith('.py'):
            try:
                import re as _re
                text = '\n'.join([line for line in text.splitlines()
                                  if not _re.match(r'\s*return\b', line)])
            except Exception:
                pass
        eval(compile(text, path, 'exec'), ns)
        rows = ns.get('data') or {}
        _DTS_RAW_FILE_CACHE[path] = rows
        if cache_owner is not None and cache_name:
            try:
                setattr(cache_owner, cache_name, rows)
            except Exception:
                pass
        _w("[%s data table loaded %s rows=%d]" %
           (log_tag, cache_name or path, len(rows)))
        return rows
    except Exception as e:
        _w("[%s data table load failed %s: %r]" % (log_tag, path, e))
        return {}


def _seed_dts_rank_section(uimain_module=None):
    """Restore the shipped DTS rank-section table before UIMain builds the self card.

    Native rank_utils.initLookupTable reads tables.DtsRankSection plus
    tables.getDtsRankSection().  The offline table facade does not expose either,
    so _init_self_ui aborts before it can replace the CSB rank placeholder.  Load
    the decoded shipped table and fail closed unless row 0 matches its source
    contract: ID=0, SPLIT_SCORE=0, SUB_SECTIONS=3, UPGRADE_SCORE=100.
    """
    try:
        rank_modules = []
        uimain_rank = getattr(uimain_module, 'rank_utils', None) if uimain_module is not None else None
        if uimain_rank is not None:
            rank_modules.append(uimain_rank)
        for modname in ('rank_utils', 'common.rank_utils'):
            mod = sys.modules.get(modname)
            if mod is not None and mod not in rank_modules:
                rank_modules.append(mod)
        for modname, mod in list(sys.modules.items()):
            try:
                if mod is not None and modname.endswith('.rank_utils') and mod not in rank_modules:
                    rank_modules.append(mod)
            except Exception:
                pass
        table_modules = []
        candidates = [getattr(uimain_module, 'tables', None) if uimain_module is not None else None]
        candidates.extend([getattr(m, 'tables', None) for m in rank_modules])
        candidates.extend([sys.modules.get('shared.tables'), sys.modules.get('tables')])
        try:
            import tables as top_tables
            candidates.append(top_tables)
        except Exception:
            pass
        for mod in candidates:
            if mod is not None and mod not in table_modules:
                table_modules.append(mod)
        if not table_modules:
            _w("[RANK seed rejected: UIMain/rank_utils exposed no tables facade]")
            return False

        rows = None
        for table_mod in table_modules:
            candidate = getattr(table_mod, 'DtsRankSection', None)
            if isinstance(candidate, dict) and candidate:
                rows = candidate
                break
        source = 'native'
        if not isinstance(rows, dict) or not rows:
            path = _tools_path('re', 'list', '441192d1_596.bin')
            rows = _exec_data_table(path, log_tag='RANK')
            source = path
        lowest = rows.get(0) if isinstance(rows, dict) else None
        expected = (getattr(lowest, 'ID', None),
                    getattr(lowest, 'SPLIT_SCORE', None),
                    getattr(lowest, 'SUB_SECTIONS', None),
                    getattr(lowest, 'UPGRADE_SCORE', None))
        if isinstance(lowest, dict):
            expected = (lowest.get('ID'), lowest.get('SPLIT_SCORE'),
                        lowest.get('SUB_SECTIONS'), lowest.get('UPGRADE_SCORE'))
        if expected != (0, 0, 3, 100):
            _w("[RANK table rejected source=%r row0=%r expected=(0,0,3,100)]" %
               (source, lowest))
            return False

        def _get_dts_rank_section(section_id):
            return rows[section_id]
        _get_dts_rank_section._cc_rank_table = True
        for table_mod in table_modules:
            table_mod.DtsRankSection = rows
            table_mod.getDtsRankSection = _get_dts_rank_section

        # A failed native init leaves these lists allocated but empty.  Reset all
        # three to their source initial state so the next getRankDict(0) rebuilds.
        reset = []
        for mod in rank_modules:
            modname = getattr(mod, '__name__', 'rank_utils')
            for attr in ('rankLookupTable', 'scoreLookupTable', 'splitLookupTable'):
                try:
                    setattr(mod, attr, None)
                    reset.append('%s.%s' % (modname, attr))
                except Exception:
                    pass
        _w("[RANK seeded DtsRankSection rows=%d lowest_section=0 score=0 icon=ui/pvp/pvp_icon_0.png tables=%r reset=%r]" %
           (len(rows), [getattr(mod, '__name__', type(mod).__name__) for mod in table_modules], reset))
        return True
    except Exception as e:
        _w("[RANK seed ERR %r]" % e)
        return False


def _set_exact_widget_visible(widget, visible):
    changed = False
    for target in (widget, getattr(widget, 'underlyingCCWidget', None)):
        if target is None:
            continue
        fn = getattr(target, 'setVisible', None)
        if callable(fn):
            try:
                fn(bool(visible))
                changed = True
            except Exception:
                pass
    return changed


def _normalize_self_nameplate(inst):
    """Keep only the player's name and native rank badge on the live self card."""
    try:
        import BigWorld
        player = BigWorld.player()
        gid = getattr(player, 'gid', None)
        positions = getattr(inst, 'posInTeamUI', None)
        slot = positions.get(gid) if hasattr(positions, 'get') else None
        team = getattr(inst, 'team', None)
        if slot is None and team is not None:
            # _init_self_ui writes the authoritative player nickname before its
            # later rank lookup.  If posInTeamUI is transiently unavailable,
            # identify the one live card whose name exactly matches the player.
            expected_name = getattr(player, 'baseNickname', None) or getattr(player, 'playerName', '')
            matched_slots = []
            for candidate_slot in range(5):
                try:
                    candidate_member = team.getChildByName('member-{}'.format(candidate_slot))
                    candidate_info = candidate_member.getChildByName('player-info') if candidate_member is not None else None
                    candidate_name = candidate_info.getChildByName('name') if candidate_info is not None else None
                    get_string = getattr(candidate_name, 'getString', None)
                    if callable(get_string) and get_string() == expected_name:
                        matched_slots.append(candidate_slot)
                except Exception:
                    pass
            if len(matched_slots) == 1:
                slot = matched_slots[0]
                _w("[NAMETAG self slot recovered by exact player-name match slot=%r name=%r]" %
                   (slot, expected_name))
        if slot is None:
            _w("[NAMETAG normalize skipped: no unique self slot gid=%r positions=%r]" % (gid, positions))
            return False
        member = team.getChildByName('member-{}'.format(slot)) if team is not None else None
        info = member.getChildByName('player-info') if member is not None else None
        if info is None:
            _w("[NAMETAG normalize skipped: self player-info missing slot=%r]" % slot)
            return False

        hidden = []
        for leaf in ('occupation', 'payment_state', 'mark', 'state',
                     'leader_icon', 'flag', 'b-share'):
            try:
                widget = info.getChildByName(leaf)
            except Exception:
                widget = None
            if widget is not None and _set_exact_widget_visible(widget, False):
                hidden.append(leaf)

        try:
            name = info.getChildByName('name')
        except Exception:
            name = None
        if name is not None:
            try:
                name.setString(getattr(player, 'baseNickname', ''))
            except Exception:
                pass
            _set_exact_widget_visible(name, True)
            for leaf in ('name_tag', 'name_tag_2'):
                try:
                    widget = name.getChildByName(leaf)
                except Exception:
                    widget = None
                if widget is not None and _set_exact_widget_visible(widget, False):
                    hidden.append('name/%s' % leaf)

        for leaf in ('dan_bg', 'dan_icon'):
            try:
                _set_exact_widget_visible(info.getChildByName(leaf), True)
            except Exception:
                pass

        section = None
        try:
            rank_utils = sys.modules.get('rank_utils') or sys.modules.get('common.rank_utils')
            if rank_utils is not None:
                section = rank_utils.getRankDict(getattr(player, 'score', 0)).get('section')
        except Exception as e:
            _w("[NAMETAG rank probe ERR %r]" % e)
        _w("[NAMETAG normalized owner=UIMain slot=%r preserved=['name','dan_bg','dan_icon'] hidden=%r score=%r section=%r]" %
           (slot, hidden, getattr(player, 'score', None), section))
        return True
    except Exception as e:
        _w("[NAMETAG normalize ERR %r]" % e)
        return False


def _config_bool(value):
    try:
        if value is _MISSING or value is None:
            return None
        tn = type(value).__name__
        if tn in ('str', 'unicode'):
            return str(value).strip().lower() in ('1', 'true', 'yes', 'y', 'on')
        return bool(value)
    except Exception:
        return None


def _mall_row_value(good_id, raw, names, default=_MISSING):
    value = _obj_value(raw, names, _MISSING)
    if value is not _MISSING:
        return value
    for modname in ('properties', 'legacyProperties'):
        try:
            props = __import__(modname, fromlist=['getMallData'])
            get_data = getattr(props, 'getMallData', None)
            if callable(get_data):
                row = get_data(good_id)
                value = _obj_value(row, names, _MISSING)
                if value is not _MISSING:
                    return value
        except Exception:
            pass
    return default


def _mall_row_flag(good_id, raw, names):
    return _config_bool(_mall_row_value(good_id, raw, names, _MISSING))


def _looks_marker(value):
    try:
        s = str(value).lower()
    except Exception:
        return False
    for marker in ('cloth', 'costume', 'dress', 'fashion', 'appearance', 'wearable'):
        if marker in s:
            return True
    return False


def _is_looks_mall_good(mm, good_id, raw):
    """Best-effort split for UIMallCloth. The client renders cloth mall with the same UIMall class,
    so offline we must feed it only goods whose mall prop resolves to clothing/appearance data."""
    def _call(obj, names, *args):
        for nm in names:
            try:
                fn = getattr(obj, nm, None)
                if callable(fn):
                    return fn(*args)
            except Exception:
                pass
        return None

    flag = _mall_row_flag(good_id, raw, ('IS_DISPLAY_IN_CLOTH_MALL', 'isDisplayInClothMall',
                                         'displayInClothMall'))
    if flag is not None:
        return flag

    try:
        for field in ('MALL_ITEM_TYPE', 'MallItemType', 'mallItemType', 'MALL_TYPE',
                      'mallType', 'ITEM_TYPE', 'itemType', 'TYPE', 'type'):
            value = _obj_value(raw, (field,), None)
            if _looks_marker(value):
                return True
    except Exception:
        pass

    try:
        value = _call(mm, ('getMallGoodItemMallType', 'getMallGoodMallType',
                           'getMallGoodItemType', 'getMallGoodType',
                           'getMallGoodItemCategory', 'getMallGoodCategory'), good_id)
        if _looks_marker(value):
            return True
    except Exception:
        pass

    prop_id = _call(mm, ('getMallGoodItemPropID', 'getMallGoodPropID'), good_id)
    if prop_id is None:
        return False

    try:
        item_section = __import__('item.ItemSection', fromlist=['ItemTypeSelect'])
        its = getattr(item_section, 'ItemTypeSelect', None)
        for fn_name in ('isCloth', 'isCostume', 'isAppearance', 'isDtsAppearance', 'isWearable'):
            try:
                fn = getattr(its, fn_name, None)
                if callable(fn) and fn(prop_id):
                    return True
            except Exception:
                pass
    except Exception:
        pass

    for modname in ('dts_hall_prop_utils', 'common.dts_hall_prop_utils',
                    'dts_appearance_utils', 'common.dts_appearance_utils'):
        try:
            util = __import__(modname, fromlist=['*'])
        except Exception:
            continue
        value = _call(util, ('getDtsHallPropType', 'getDtsHallPropCategory',
                             'getDtsHallPropSubType', 'getDtsAppearanceType',
                             'getDtsAppearanceCategory'), prop_id)
        if _looks_marker(value):
            return True

    return False


def _is_store_mall_good(mm, good_id, raw):
    flag = _mall_row_flag(good_id, raw, ('IS_DISPLAY_IN_MALL', 'isDisplayInMall',
                                         'displayInMall'))
    if flag is not None:
        return flag
    cloth_flag = _mall_row_flag(good_id, raw, ('IS_DISPLAY_IN_CLOTH_MALL',
                                               'isDisplayInClothMall', 'displayInClothMall'))
    if cloth_flag:
        return False
    weapon_flag = _mall_row_flag(good_id, raw, ('IS_DISPLAY_IN_WEAPON_MALL',
                                                'isDisplayInWeaponMall', 'displayInWeaponMall'))
    if weapon_flag:
        return False
    return True


def _local_mall_dict(row_filter=None, source_tag='mall'):
    """The available-mall-goods dict the server would push, computed LOCALLY from the shipped config
    (mall_utils.getAvailableMallGoodsDictByTime, common/mall_utils.py:526 -> properties.iterMallData +
    time/server filter). Empty/raises -> {} (empty shelf, but the panel + background still render)."""
    def _raw_value(obj, names, default=None):
        for nm in names:
            try:
                if hasattr(obj, 'get'):
                    v = obj.get(nm, None)
                    if v is not None:
                        return v
            except Exception:
                pass
            try:
                if hasattr(obj, nm):
                    return getattr(obj, nm)
            except Exception:
                pass
        return default

    def _mall_good_payload(mm, good_id, raw):
        if hasattr(raw, 'get') and not hasattr(raw, '__dict__'):
            try:
                out = dict(raw)
            except Exception:
                out = {}
        else:
            out = {}
            if hasattr(raw, 'get'):
                for k in ('CURRENCY_ID', 'PRICE', 'DISCOUNT', 'BUY_TIMES'):
                    try:
                        v = raw.get(k, None)
                        if v is not None:
                            out[k] = v
                    except Exception:
                        pass
        try: out.setdefault('CURRENCY_ID', mm.getMallGoodItemCurrencyID(good_id))
        except Exception:
            try:
                import const
                out.setdefault('CURRENCY_ID', const.MallCurrencyType.YUANBAO)
            except Exception:
                out.setdefault('CURRENCY_ID', 1)
        try: out.setdefault('PRICE', mm.getMallGoodItemPrice(good_id))
        except Exception:
            out.setdefault('PRICE', _raw_value(raw, ('PRICE', 'price'), 0))
        out.setdefault('DISCOUNT', _raw_value(raw, ('DISCOUNT', 'CURRENT_DISCOUNT', 'discount'), 100))
        out.setdefault('CURRENT_DISCOUNT', out.get('DISCOUNT', 100))
        out.setdefault('BUY_TIMES', _raw_value(raw, ('BUY_TIMES', 'buyTimes', 'buy_times'), 0))
        return out

    for mod in ('mall_utils', 'common.mall_utils'):
        try:
            mm = __import__(mod, fromlist=['getAvailableMallGoodsDictByTime'])
            fn = getattr(mm, 'getAvailableMallGoodsDictByTime', None)
            if callable(fn):
                raw = fn() or {}
                out = {}
                try:
                    items = raw.items()
                except Exception:
                    items = []
                for gid, row in items:
                    if callable(row_filter):
                        try:
                            if not row_filter(mm, gid, row):
                                continue
                        except Exception as e:
                            _w("[%s row filter skip %r: %r]" % (source_tag, gid, e))
                            continue
                    try:
                        out[gid] = _mall_good_payload(mm, gid, row)
                    except Exception as e:
                        _w("[mall row adapt skip %r: %r]" % (gid, e))
                _w("[%s dict via %s adapted %d/%d rows]" % (source_tag, mod, len(out), len(raw)))
                return out
        except Exception as e:
            _w("[%s dict via %s skip %r]" % (source_tag, mod, e))
    return {}


def _local_looks_mall_dict():
    looks = _local_mall_dict(_is_looks_mall_good, 'looks')
    if looks:
        return looks
    _w("[looks dict filter found no rows; falling back to full mall dict]")
    return _local_mall_dict()


def _local_store_mall_dict():
    store = _local_mall_dict(_is_store_mall_good, 'mall')
    if store:
        return store
    _w("[mall dict filter found no rows; falling back to full mall dict]")
    return _local_mall_dict(source_tag='mall-full')


def _local_supply_dict(kinds=None, ids=None, limit=None, tag='SUPPLY'):
    """The available-supplement dict computed LOCALLY (supplement_utils.getAvailableSupplementDictByTime,
    common/supplement_utils.py:552 -> legacyProperties.iterSupplementData + time filter)."""
    wanted = None
    if kinds is not None:
        try:
            wanted = set(kinds)
        except Exception:
            wanted = set([kinds])
    wanted_ids = None
    id_order = {}
    if ids is not None:
        try:
            wanted_ids = [int(x) for x in ids]
        except Exception:
            try:
                wanted_ids = [int(ids)]
            except Exception:
                wanted_ids = []
        for pos, sid in enumerate(wanted_ids):
            id_order[sid] = pos

    def _raw_value(obj, names, default=None):
        def _direct(o, nm, missing):
            try:
                if hasattr(o, 'get'):
                    v = o.get(nm, None)
                    if v is not None:
                        return v
            except Exception:
                pass
            try:
                if hasattr(o, nm):
                    return getattr(o, nm)
            except Exception:
                pass
            return missing

        for nm in names:
            v = _direct(obj, nm, _MISSING)
            if v is not _MISSING:
                return v
        body = _direct(obj, 'value', _MISSING)
        if body is not _MISSING and body is not obj:
            for nm in names:
                v = _direct(body, nm, _MISSING)
                if v is not _MISSING:
                    return v
        return default

    def _kind_ok(raw):
        if wanted_ids is not None:
            try:
                sid = int(_raw_value(raw, ('ID', 'id', '_SUPPLEMENT_ID'), -1))
            except Exception:
                sid = -1
            if sid in id_order:
                return True
            return False
        if wanted is None:
            return True
        kind = _raw_value(raw, ('KIND', 'kind'), None)
        if kind is None:
            return None in wanted
        try:
            kind = int(kind)
        except Exception:
                pass
        return kind in wanted

    def _variant_value(obj):
        val = _raw_value(obj, ('value',), _MISSING)
        if val is not _MISSING:
            return val
        return obj

    def _as_int(v, default=0):
        try:
            return int(v)
        except Exception:
            return default

    def _copy_body(raw):
        body = _variant_value(raw)
        out = {}
        if hasattr(body, 'items'):
            try:
                out.update(dict(body))
            except Exception:
                try:
                    for k, v in body.items():
                        out[k] = v
                except Exception:
                    pass
        if not out and hasattr(raw, 'items'):
            try:
                out.update(dict(raw))
            except Exception:
                pass
        typ = _raw_value(raw, ('type',), None)
        if typ is not None:
            out.setdefault('type', typ)
        return out

    def _apply_currency_fields(out):
        opt = out.get('CURRENCY_OPTION')
        if opt is None:
            return
        opt_type = _raw_value(opt, ('type',), '')
        opt_val = _variant_value(opt)
        if opt_val is None:
            opt_val = opt

        def gv(name, default=0):
            return _raw_value(opt_val, (name,), default)

        if opt_type == 'DoubleCurrencyTypeAndConstPrice':
            cur = [_as_int(gv('CURRENCY_TYPE1', 1), 1), _as_int(gv('CURRENCY_TYPE2', 1), 1)]
            price = [_as_int(gv('PRICE1', 0), 0), _as_int(gv('PRICE2', 0), 0)]
            out.setdefault('CURRENCY_ID', cur)
            out.setdefault('BUY_TIMES_PRICE', price)
            out.setdefault('NEXT_BUY_TIMES_PRICE', price)
        elif opt_type == 'DoubleCurrencyTypeWithMultiBuyPrice':
            cur = [_as_int(gv('CURRENCY_TYPE1', 1), 1), _as_int(gv('CURRENCY_TYPE2', 1), 1)]
            price = [_as_int(gv('PRICE1', 0), 0), _as_int(gv('PRICE2', 0), 0)]
            multi = [_as_int(gv('MULTIPLE_BUY_PRICE1', price[0]), price[0]),
                     _as_int(gv('MULTIPLE_BUY_PRICE2', price[1]), price[1])]
            out.setdefault('CURRENCY_ID', cur)
            out.setdefault('BUY_TIMES_PRICE', price)
            out.setdefault('NEXT_BUY_TIMES_PRICE', price)
            out.setdefault('BUY_MULTIPLE_TIMES_PRICE', multi)
        elif opt_type == 'DoubleCurrencyTypeFloatPrice':
            cur = [_as_int(gv('CURRENCY_TYPE1', 1), 1), _as_int(gv('CURRENCY_TYPE2', 1), 1)]
            price = [gv('BUY_TIMES_PRICE1', []), gv('BUY_TIMES_PRICE2', [])]
            out.setdefault('CURRENCY_ID', cur)
            out.setdefault('BUY_TIMES_PRICE', price)
            out.setdefault('NEXT_BUY_TIMES_PRICE', price)
        else:
            cur = _as_int(gv('CURRENCY_TYPE', gv('CURRENCY_TYPE1', 1)), 1)
            price = gv('PRICE', gv('BUY_TIMES_PRICE', 0))
            multi = gv('MULTIPLE_BUY_PRICE', gv('BUY_MULTIPLE_TIMES_PRICE', price))
            out.setdefault('CURRENCY_ID', cur)
            out.setdefault('BUY_TIMES_PRICE', price)
            out.setdefault('NEXT_BUY_TIMES_PRICE', price)
            out.setdefault('BUY_MULTIPLE_TIMES_PRICE', multi)

    def _call_first(sm, names, sid, default=None):
        for nm in names:
            try:
                fn = getattr(sm, nm, None)
                if callable(fn):
                    return fn(sid)
            except Exception:
                pass
        return default

    def _supply_payload(sm, sid, raw):
        out = _copy_body(raw)
        out['_SUPPLEMENT_ID'] = sid
        out.setdefault('NAME', _raw_value(raw, ('NAME', 'name'), None))
        if out.get('NAME') is None:
            out['NAME'] = _call_first(sm, ('getSupplementName', 'getSupplementItemName'), sid, str(sid))
        _apply_currency_fields(out)
        if 'CURRENCY_ID' not in out:
            out['CURRENCY_ID'] = _call_first(sm, ('getSupplementCurrencyType', 'getSupplementCurrencyID'), sid, 1)
        price = _raw_value(raw, ('BUY_TIMES_PRICE', 'buyTimesPrice', 'PRICE', 'price'), None)
        if price is None:
            price = _call_first(sm, ('getSupplementBuyTimesPrice', 'getSupplementPrice',
                                     'getSupplementCurrencyPrice'), sid, 0)
        if price is not None:
            out.setdefault('BUY_TIMES_PRICE', price)
        out.setdefault('NEXT_BUY_TIMES_PRICE',
                       _raw_value(raw, ('NEXT_BUY_TIMES_PRICE', 'nextBuyTimesPrice'), out.get('BUY_TIMES_PRICE', 0)))
        out.setdefault('BUY_MULTIPLE_TIMES_PRICE',
                       _raw_value(raw, ('BUY_MULTIPLE_TIMES_PRICE', 'buyMultipleTimesPrice'),
                                  out.get('BUY_TIMES_PRICE', 0)))
        out.setdefault('CURRENT_DISCOUNT',
                       _raw_value(raw, ('CURRENT_DISCOUNT', 'DISCOUNT', 'discount'), 100))
        for key in ('KIND', 'IS_LAST_WEEK', 'DISPLAY_SUPPLEMENT_TITLE',
                    'IS_PREVIOUS_BOX', 'DISPLAY_SUPPLEMENT_DESC', 'SUPPLEMENT_LIST',
                    'DISPLAY_IN_MODEL', 'GUARANTEE_LIST', 'CURRENCY_OPTION',
                    'CONTINUE_LOTTERY_TIMES', 'SORT_KEY', 'UI_IMG',
                    'ONLINE_TIME', 'OFFLINE_TIME'):
            val = _raw_value(raw, (key, key.lower()), None)
            if val is not None:
                out.setdefault(key, val)
        for key in ('NAME', 'DISPLAY_SUPPLEMENT_TITLE', 'DISPLAY_SUPPLEMENT_DESC'):
            if out.get(key, None):
                out[key] = _translate_text(out.get(key), out.get(key))
        return out

    def _raw_supply_rows():
        cache = getattr(_local_supply_dict, '_raw_supply_cache', None)
        if cache is not None:
            return cache
        path = r"D:\Game\RosOfflineReborn\tools\re\list\9e1c8652_1364.bin"
        try:
            ns = {'_g89na_trans': _raw_table_translator()}
            try:
                execfile(path, ns)
            except NameError:
                f = open(path, 'rb')
                try:
                    text = f.read()
                finally:
                    f.close()
                eval(compile(text, path, 'exec'), ns)
            rows = ns.get('data') or {}
            setattr(_local_supply_dict, '_raw_supply_cache', rows)
            _w("[SUPPLY raw table exec loaded %d rows]" % len(rows))
            return rows
        except Exception as e:
            _w("[SUPPLY raw fallback read failed: %r]" % e)
        return {}

    def _ordered(items):
        try:
            from collections import OrderedDict
            return OrderedDict(items)
        except Exception:
            return dict(items)

    def _remember_payloads(rows):
        try:
            cache = getattr(_local_supply_dict, '_offline_payload_cache', None)
            if not isinstance(cache, dict):
                cache = {}
            for sid, row in rows.items():
                try:
                    cache[int(sid)] = row
                except Exception:
                    cache[sid] = row
            setattr(_local_supply_dict, '_offline_payload_cache', cache)
        except Exception as e:
            _w("[SUPPLY remember payloads failed: %r]" % e)

    def _row_sort_tuple(item):
        sid, row = item
        try:
            sid_i = int(sid)
        except Exception:
            sid_i = 0
        if sid_i in id_order:
            return (id_order[sid_i], 0, sid_i)
        try:
            sort_key = int(_raw_value(row, ('SORT_KEY',), 999999))
        except Exception:
            sort_key = 999999
        return (sort_key, sid_i)

    def _is_previous(row):
        return bool(_raw_value(row, ('IS_LAST_WEEK', 'IS_PREVIOUS_BOX'), False))

    def _single_wanted_kind():
        if wanted is None:
            return None
        concrete = []
        try:
            for x in wanted:
                if x is not None:
                    concrete.append(int(x))
        except Exception:
            concrete = []
        if len(concrete) == 1:
            return concrete[0]
        return None

    def _select_preferred_pair(items):
        if limit is None:
            return None
        preferred = {
            3: (9546, 9507),  # ADV.Supply costume box: current + last-week
            5: (77, 83),      # Firearms weapon box: current + previous with model/UI art
        }.get(_single_wanted_kind())
        if not preferred:
            return None
        by_id = {}
        for sid, row in items:
            try:
                by_id[int(sid)] = (sid, row)
            except Exception:
                pass
        selected = []
        used = {}
        for sid in preferred:
            item = by_id.get(sid)
            if item is not None:
                selected.append(item)
                used[sid] = True
        if not selected:
            return None
        if len(selected) < limit:
            remaining = []
            for sid, row in items:
                try:
                    if int(sid) in used:
                        continue
                except Exception:
                    pass
                remaining.append((sid, row))
            remaining.sort(key=_row_sort_tuple)
            selected.extend(remaining[:max(0, limit - len(selected))])
        _w("[%s preferred supplement pair ids=%r]" % (tag, [x[0] for x in selected[:limit]]))
        return _ordered(selected[:limit])

    def _select_rows(rows):
        try:
            items = list(rows.items())
        except Exception:
            items = []
        if wanted_ids is not None:
            selected = []
            by_id = {}
            for sid, row in items:
                try:
                    by_id[int(sid)] = row
                except Exception:
                    pass
            for sid in wanted_ids:
                if sid in by_id:
                    selected.append((sid, by_id[sid]))
            return _ordered(selected)
        preferred = _select_preferred_pair(items)
        if preferred is not None:
            return preferred
        items.sort(key=_row_sort_tuple)
        if limit is None or len(items) <= limit:
            return _ordered(items)
        current = []
        previous = []
        for sid, row in items:
            if _is_previous(row):
                previous.append((sid, row))
            else:
                current.append((sid, row))
        selected = list(current[:limit])
        for item in previous:
            if len(selected) >= limit:
                break
            selected.append(item)
        return _ordered(selected)

    for mod in ('supplement_utils', 'common.supplement_utils'):
        try:
            sm = __import__(mod, fromlist=['getAvailableSupplementDictByTime'])
            fn = getattr(sm, 'getAvailableSupplementDictByTime', None)
            if callable(fn):
                raw = fn() or {}
                out = {}
                try:
                    items = raw.items()
                except Exception:
                    items = []
                for sid, row in items:
                    try:
                        payload = _supply_payload(sm, sid, row)
                        if _kind_ok(payload):
                            out[sid] = payload
                    except Exception as e:
                        _w("[supply row adapt skip %r: %r]" % (sid, e))
                if out:
                    out = _select_rows(out)
                    _remember_payloads(out)
                    _w("[%s dict via %s adapted %d/%d rows kinds=%r ids=%r limit=%r]" %
                       (tag, mod, len(out), len(raw), kinds, ids, limit))
                    return out
                _w("[supply dict via %s empty after filter %r; trying raw fallback]" %
                   (mod, kinds))
        except Exception as e:
            _w("[supply dict via %s skip %r]" % (mod, e))
    raw_rows = _raw_supply_rows()
    out = {}
    try:
        items = raw_rows.items()
    except Exception:
        items = []
    for sid, row in items:
        try:
            if _kind_ok(row):
                out[sid] = _supply_payload(None, sid, row)
        except Exception as e:
            _w("[SUPPLY raw row adapt skip %r: %r]" % (sid, e))
    out = _select_rows(out)
    _w("[%s raw fallback adapted %d/%d rows kinds=%r ids=%r limit=%r]" %
       (tag, len(out), len(raw_rows), kinds, ids, limit))
    if out:
        _remember_payloads(out)
        return out
    return {}


def _offline_supply_payload(supplement_id):
    try:
        sid = int(supplement_id)
    except Exception:
        sid = supplement_id
    try:
        cache = getattr(_local_supply_dict, '_offline_payload_cache', None)
        if isinstance(cache, dict) and sid in cache:
            return cache.get(sid)
    except Exception:
        pass
    return None


class _OfflineSupplyData(object):
    def __init__(self, row):
        data = {}
        try:
            if hasattr(row, 'items'):
                data.update(dict(row))
        except Exception:
            try:
                for k, v in row.items():
                    data[k] = v
            except Exception:
                pass
        try:
            body = data.get('value', None)
            if hasattr(body, 'items'):
                data.update(dict(body))
        except Exception:
            pass
        for key in ('NAME', 'DISPLAY_SUPPLEMENT_TITLE', 'DISPLAY_SUPPLEMENT_DESC',
                    'DESC', 'BRIEF_DES', 'TYPE_DES'):
            try:
                if data.get(key, None):
                    data[key] = _translate_text(data.get(key), data.get(key))
            except Exception:
                pass
        self._data = data
        try:
            for k, v in data.items():
                if isinstance(k, str):
                    setattr(self, k, v)
        except Exception:
            pass

    def get(self, key, default=None):
        try:
            return self._data.get(key, default)
        except Exception:
            return default

    def __getitem__(self, key):
        return self._data[key]

    def __contains__(self, key):
        try:
            return key in self._data
        except Exception:
            return False

    def items(self):
        return self._data.items()

    def iteritems(self):
        try:
            return self._data.iteritems()
        except Exception:
            return self._data.items()


def _offline_supply_field(row, key, default=None):
    if row is None:
        return default
    try:
        if hasattr(row, 'get'):
            v = row.get(key, None)
            if v is not None:
                return v
            body = row.get('value', None)
            if body is not None and hasattr(body, 'get'):
                v = body.get(key, None)
                if v is not None:
                    return v
    except Exception:
        pass
    try:
        if hasattr(row, key):
            return getattr(row, key)
    except Exception:
        pass
    return default


def _offline_supply_nested_type(row, key):
    val = _offline_supply_field(row, key, None)
    if val is None:
        return None
    try:
        if hasattr(val, 'get'):
            t = val.get('type', None)
            if t is not None:
                return t
    except Exception:
        pass
    try:
        return getattr(val, 'type')
    except Exception:
        return None


def _supplement_kind_enum(name, default):
    for modname in ('shared_const', 'shared.shared_const'):
        try:
            mod = __import__(modname, fromlist=['SupplementKindEnum'])
            enum = getattr(mod, 'SupplementKindEnum', None)
            val = getattr(enum, name, None) if enum is not None else None
            if val is not None:
                return val
        except Exception:
            pass
    return default


def _offline_supply_kind(row):
    try:
        kind = int(_offline_supply_field(row, 'KIND', 0) or 0)
    except Exception:
        kind = 0
    typ = str(_offline_supply_field(row, 'type', '') or '')
    if kind == 5:
        return _supplement_kind_enum('WEAPON_SUPPLEMENT', 3)
    if kind == 4:
        return _supplement_kind_enum('GUARANTEE_SUPPLEMENT_VEHICLE',
                                     _supplement_kind_enum('GUARANTEE_SUPPLEMENT', 4))
    if kind == 3 or 'Guarantee' in typ:
        return _supplement_kind_enum('GUARANTEE_SUPPLEMENT', 4)
    return _supplement_kind_enum('NORMAL_SUPPLEMENT', 1)


def _prop_id_from_entry(entry):
    try:
        if hasattr(entry, 'get'):
            pid = entry.get('PROP_ID', None)
            if pid is None:
                pid = entry.get('propID', None)
            if pid is None:
                pid = entry.get('id', None)
            if pid is None:
                pid = entry.get('ID', None)
        else:
            pid = getattr(entry, 'PROP_ID', None)
            if pid is None:
                pid = getattr(entry, 'propID', None)
            if pid is None:
                pid = getattr(entry, 'id', None)
            if pid is None:
                pid = getattr(entry, 'ID', None)
    except Exception:
        pid = None
    if pid is None:
        pid = entry
    try:
        return int(pid)
    except Exception:
        return pid


def _prop_ids_from_entries(src):
    out = []
    try:
        iterable = list(src)
    except Exception:
        iterable = []
    for item in iterable:
        try:
            pid = _prop_id_from_entry(item)
            if pid is not None:
                out.append(pid)
        except Exception:
            pass
    return out


def _native_possible_fixed_props(prop_id):
    for modname in ('dts_hall_prop_utils', 'common.dts_hall_prop_utils'):
        try:
            util = __import__(modname, fromlist=['getPossibleFixedProps'])
            fn = getattr(util, 'getPossibleFixedProps', None)
            if callable(fn):
                props = _prop_ids_from_entries(fn(prop_id) or [])
                if props:
                    return props
        except Exception:
            pass
    return []


def _dts_random_child_prop_ids(row):
    try:
        body = _dts_row_body(row)
        prop_type = _obj_value(body, ('PROP_TYPE', 'propType'), None)
        if _obj_value(prop_type, ('type',), '') != 'RandomItem':
            return []
        value = _obj_value(prop_type, ('value', 'VALUE'), prop_type)
        return _prop_ids_from_entries(_obj_value(value, ('PROP_LIST', 'propList'), []) or [])
    except Exception:
        return []


def _dts_prop_type_value(prop_id):
    try:
        body = _dts_row_body(_dts_hall_prop_row(prop_id))
        prop_type = _obj_value(body, ('PROP_TYPE', 'propType'), None)
        typ = _obj_value(prop_type, ('type',), '') or ''
        if typ:
            return typ
    except Exception:
        pass
    try:
        for kind in ('costume', 'weapon', 'vehicle', 'others'):
            rows = _looks_old_rows(kind)
            try:
                row = rows.get(int(prop_id))
            except Exception:
                try:
                    row = rows.get(prop_id)
                except Exception:
                    row = None
            if row is None:
                continue
            body = _dts_row_body(row)
            prop_type = _obj_value(body, ('PROP_TYPE', 'propType'), None)
            typ = _obj_value(prop_type, ('type',), '') or ''
            if typ:
                return typ
    except Exception:
        pass
    return ''


def _is_dts_random_item_prop_id(prop_id):
    return _dts_prop_type_value(prop_id) == 'RandomItem'


def _expand_fixed_prop_ids(prop_id, seen=None, depth=0):
    if seen is None:
        seen = {}
    try:
        key = int(prop_id)
    except Exception:
        key = prop_id
    if key in seen or depth > 8:
        return []
    seen[key] = True

    children = _native_possible_fixed_props(prop_id)
    try:
        same_only = len(children) == 1 and int(children[0]) == int(prop_id)
    except Exception:
        same_only = False
    if not children or same_only:
        children = _dts_random_child_prop_ids(_dts_hall_prop_row(prop_id))

    if not children:
        return [prop_id]

    out = []
    for child in children:
        out.extend(_expand_fixed_prop_ids(child, seen, depth + 1))
    return out or [prop_id]


def _dts_prop_sort_tuple(prop_id, ordinal):
    for modname in ('dts_hall_prop_utils', 'common.dts_hall_prop_utils'):
        try:
            util = __import__(modname, fromlist=['getDtsHallPropSortKey'])
            fn = getattr(util, 'getDtsHallPropSortKey', None)
            if callable(fn):
                sort_key = fn(prop_id)
                if sort_key is not None:
                    return (0, int(sort_key), ordinal)
        except Exception:
            pass
    try:
        row = _dts_row_body(_dts_hall_prop_row(prop_id))
        sort_key = _obj_value(row, ('SORT_KEY', 'sortKey'), None)
        if sort_key is not None:
            return (0, int(sort_key), ordinal)
    except Exception:
        pass
    return (1, ordinal, ordinal)


def _resolve_supply_display_prop_ids(prop_ids):
    out = []
    seen = {}
    for pid in prop_ids:
        for leaf in _expand_fixed_prop_ids(pid):
            try:
                key = int(leaf)
            except Exception:
                key = leaf
            if key in seen:
                continue
            seen[key] = True
            out.append(leaf)
    filtered = []
    for leaf in out:
        if _is_dts_random_item_prop_id(leaf):
            continue
        filtered.append(leaf)
    if filtered:
        out = filtered
    try:
        indexed = list(enumerate(out))
        indexed.sort(key=lambda item: _dts_prop_sort_tuple(item[1], item[0]))
        out = [item[1] for item in indexed]
    except Exception:
        pass
    return out


def _offline_supply_prop_ids(row):
    src = _offline_supply_field(row, 'SUPPLEMENT_LIST', None) or []
    props = _prop_ids_from_entries(src)
    resolved = _resolve_supply_display_prop_ids(props)
    if resolved:
        return resolved
    return props


def _offline_supply_guarantee_list(row):
    return _offline_supply_field(row, 'GUARANTEE_LIST', None) or []


def _patch_supplement_utils_offline():
    def _offline_data(supplement_id):
        row = _offline_supply_payload(supplement_id)
        if row is None:
            return None
        return _OfflineSupplyData(row)

    def _fallback(name, row, sid):
        if name == 'getSupplementData':
            return _offline_data(sid)
        if name in ('getSupplementName', 'getSupplementItemName'):
            value = _offline_supply_field(row, 'NAME', str(sid)) or str(sid)
            return _translate_text(value, value)
        if name == 'getSupplementKind':
            return _offline_supply_kind(row)
        if name == 'getSupplementIsLastWeek':
            return bool(_offline_supply_field(row, 'IS_LAST_WEEK', False) or
                        _offline_supply_field(row, 'IS_PREVIOUS_BOX', False))
        if name == 'getSupplementType':
            return _offline_supply_field(row, 'type', '')
        if name == 'getSupplementCurrencyType':
            return _offline_supply_nested_type(row, 'CURRENCY_OPTION') or ''
        if name == 'getSupplementCurrencyID':
            val = _offline_supply_field(row, 'CURRENCY_ID', None)
            if val is not None:
                return val
            option = _offline_supply_field(row, 'CURRENCY_OPTION', None)
            body = _obj_value(option, ('value', 'VALUE'), option)
            return (_obj_value(body, ('CURRENCY_TYPE1', 'CURRENCY_TYPE', 'currencyType1',
                                      'currencyType'), None) or 1)
        if name in ('getSupplementBuyTimesPrice', 'getSupplementPrice',
                    'getSupplementCurrencyPrice'):
            val = _offline_supply_field(row, 'BUY_TIMES_PRICE', None)
            if val is not None:
                return val
            option = _offline_supply_field(row, 'CURRENCY_OPTION', None)
            body = _obj_value(option, ('value', 'VALUE'), option)
            return (_obj_value(body, ('PRICE1', 'PRICE', 'price1', 'price'), None) or 0)
        if name == 'getSupplementModelDisplayList':
            return _offline_supply_field(row, 'DISPLAY_IN_MODEL', None) or []
        if name == 'generateDisplayTypesAndArgs':
            display_list = _offline_supply_field(row, 'DISPLAY_IN_MODEL', None) or []
            display_types = []
            display_args = []
            try:
                iterable = list(display_list)
            except Exception:
                iterable = []
            for info in iterable:
                display_type = _obj_value(info, ('type',), None)
                display_arg = _obj_value(info, ('value',), {}) or {}
                if display_type is None:
                    continue
                should_show = _obj_value(display_arg, ('SHOULD_SHOW', 'shouldShow'), True)
                if should_show is False:
                    continue
                display_types.append(display_type)
                display_args.append(display_arg)
            return (display_types, display_args)
        if name == 'getSortedSupplementPropIDs':
            return _offline_supply_prop_ids(row)
        if name == 'getSupplementGuaranteeList':
            return _offline_supply_guarantee_list(row)
        if name == 'getSupplementContinueLotteryTimes':
            try:
                return int(_offline_supply_field(row, 'CONTINUE_LOTTERY_TIMES', 10) or 10)
            except Exception:
                return 10
        if name == 'getSupplementBannerNewTagVisible':
            return False
        if name == 'getSupplementOfflineTimeStr':
            return _offline_supply_field(row, 'OFFLINE_TIME', '') or ''
        return None

    names = ('getSupplementData',
             'getSupplementName', 'getSupplementItemName',
             'getSupplementKind', 'getSupplementIsLastWeek', 'getSupplementType',
             'getSupplementCurrencyType', 'getSupplementCurrencyID',
             'getSupplementBuyTimesPrice', 'getSupplementPrice', 'getSupplementCurrencyPrice',
             'getSupplementModelDisplayList',
             'generateDisplayTypesAndArgs',
             'getSortedSupplementPropIDs', 'getSupplementGuaranteeList',
             'getSupplementContinueLotteryTimes',
             'getSupplementBannerNewTagVisible', 'getSupplementOfflineTimeStr')
    patched = []
    for modname in ('supplement_utils', 'common.supplement_utils'):
        try:
            sm = __import__(modname, fromlist=['*'])
        except Exception:
            continue
        for name in names:
            orig = getattr(sm, name, None)
            if not callable(orig):
                def orig_missing(*a, **k):
                    return None
                orig = orig_missing
            if not callable(orig) or getattr(orig, '_cc_offline_supply', False):
                continue

            def _mk(cur, nm, module_name):
                def _wrapped(supplement_id, *a, **k):
                    row = _offline_supply_payload(supplement_id)
                    try:
                        result = cur(supplement_id, *a, **k)
                        if result is not None:
                            return result
                    except Exception as e:
                        if row is None:
                            raise
                        _w("[SUPPLY %s.%s offline fallback for %r: %r]" %
                           (module_name, nm, supplement_id, e))
                    if row is not None:
                        return _fallback(nm, row, supplement_id)
                    return None
                _wrapped._cc_offline_supply = True
                _wrapped._tol = getattr(cur, '_tol', None) or True
                return _wrapped

            try:
                setattr(sm, name, _mk(orig, name, modname))
                patched.append('%s.%s' % (modname, name))
            except Exception as e:
                _w("[SUPPLY helper patch fail %s.%s: %r]" % (modname, name, e))

    for modname in ('legacyProperties', 'shared.legacyProperties', 'properties'):
        try:
            sm = __import__(modname, fromlist=['getSupplementData'])
        except Exception:
            continue
        orig = getattr(sm, 'getSupplementData', None)
        if not callable(orig):
            def orig_missing(*a, **k):
                return None
            orig = orig_missing
        if getattr(orig, '_cc_offline_supply', False):
            continue

        def _mk_data(cur, module_name):
            def _wrapped(supplement_id, *a, **k):
                row = _offline_supply_payload(supplement_id)
                try:
                    result = cur(supplement_id, *a, **k)
                    if result is not None:
                        return result
                except Exception as e:
                    if row is None:
                        raise
                    _w("[SUPPLY %s.getSupplementData offline fallback for %r: %r]" %
                       (module_name, supplement_id, e))
                if row is not None:
                    return _OfflineSupplyData(row)
                return None
            _wrapped._cc_offline_supply = True
            _wrapped._tol = getattr(cur, '_tol', None) or True
            return _wrapped

        try:
            setattr(sm, 'getSupplementData', _mk_data(orig, modname))
            patched.append('%s.getSupplementData' % modname)
        except Exception as e:
            _w("[SUPPLY helper patch fail %s.getSupplementData: %r]" % (modname, e))
    _w("[SUPPLY helper fallbacks patched: %s]" % (patched or []))


def _patch_supply_package_offline_guards():
    try:
        mod = __import__('ui.UISupplyPackage', fromlist=['UISupplyPackage'])
        cls = getattr(mod, 'UISupplyPackage', None)
    except Exception as e:
        _w("[SUPPLY package guard import skip: %r]" % e)
        return
    if cls is None:
        return
    try:
        normal = _supplement_kind_enum('NORMAL_SUPPLEMENT', 1)
        time_limit = _supplement_kind_enum('TIME_LIMIT_SUPPLEMENT', 2)
        weapon = _supplement_kind_enum('WEAPON_SUPPLEMENT', 3)
        guarantee = _supplement_kind_enum('GUARANTEE_SUPPLEMENT', normal)
        vehicle = _supplement_kind_enum('GUARANTEE_SUPPLEMENT_VEHICLE', guarantee)
        kind_keys = (normal, time_limit, weapon, guarantee, vehicle, 1, 2, 3, 4, 5)

        def _first_map_value(mapping, fallback):
            for key in kind_keys:
                try:
                    value = mapping.get(key, None)
                    if value is not None:
                        return value
                except Exception:
                    pass
            try:
                for value in mapping.values():
                    if value is not None:
                        return value
            except Exception:
                pass
            return fallback

        def _guard_mapping(mapping, fallback):
            if not hasattr(mapping, 'setdefault'):
                return
            fallback = _first_map_value(mapping, fallback)
            for key in kind_keys:
                try:
                    mapping.setdefault(key, fallback)
                except Exception:
                    pass
                try:
                    mapping.setdefault((key,), fallback)
                except Exception:
                    pass

        def _guard_supply_module_maps(module, module_name):
            touched = []
            for map_name, mapping in list(vars(module).items()):
                if not hasattr(mapping, 'setdefault'):
                    continue
                lower = str(map_name).lower()
                if not any(token in lower for token in
                           ('kind', 'box', 'subwidget', 'supply', 'supplement', 'img')):
                    continue
                fallback = 'generalBox'
                if 'img' in lower or 'image' in lower:
                    fallback = 'ui_supply_package/xiangzi_1.png'
                try:
                    _guard_mapping(mapping, fallback)
                    touched.append(map_name)
                except Exception as e:
                    _w("[SUPPLY map guard skip %s.%s: %r]" % (module_name, map_name, e))
            if touched:
                _w("[SUPPLY package map guards patched %s: %s]" % (module_name, touched))

        sub = getattr(mod, 'SupplementKind2SubWidget', None)
        if hasattr(sub, 'setdefault'):
            default_box = sub.get(normal, 'generalBox')
            _guard_mapping(sub, default_box)
        img = getattr(mod, 'kind2BoxImg', None)
        if hasattr(img, 'setdefault'):
            default_img = img.get(normal, 'ui_supply_package/xiangzi_1.png')
            _guard_mapping(img, default_img)
        _guard_supply_module_maps(mod, 'ui.UISupplyPackage')
        for extra_modname in ('ui.UIAdvanceSupplyPackage', 'ui.UIAdvanceSupplyPackageVehicle',
                              'ui.UISupplyPackageWeapon'):
            try:
                extra_mod = __import__(extra_modname, fromlist=['*'])
                _guard_supply_module_maps(extra_mod, extra_modname)
            except Exception:
                pass
    except Exception as e:
        _w("[SUPPLY package map guard failed: %r]" % e)

    orig_get = getattr(cls, 'getSubBoxWidgetByName', None)
    if callable(orig_get) and not getattr(orig_get, '_cc_supply_box_guard', False):
        def getSubBoxWidgetByName(self, boxWidgetName, supplementID, *a, **k):
            try:
                return orig_get(self, boxWidgetName, supplementID, *a, **k)
            except Exception as e:
                _w("[SUPPLY getSubBoxWidgetByName fallback %r/%r: %r]" %
                   (boxWidgetName, supplementID, e))
                try:
                    return self.get_widget_by_path('dlg/box_select_panel/%s/generalBox' %
                                                   boxWidgetName)
                except Exception:
                    return None
        getSubBoxWidgetByName._cc_supply_box_guard = True
        getSubBoxWidgetByName._tol = getattr(orig_get, '_tol', None) or True
        try:
            setattr(cls, 'getSubBoxWidgetByName', getSubBoxWidgetByName)
        except Exception as e:
            _w("[SUPPLY getSubBoxWidgetByName guard set failed: %r]" % e)

    orig_init = getattr(cls, '_initBoxWidget', None)
    if callable(orig_init) and not getattr(orig_init, '_cc_supply_init_guard', False):
        def _initBoxWidget(self, boxWidgetName, supplementID=None, supplementInfo=None,
                           bindClickedEvent=True, *a, **k):
            try:
                return orig_init(self, boxWidgetName, supplementID, supplementInfo,
                                 bindClickedEvent, *a, **k)
            except Exception as e:
                _w("[SUPPLY _initBoxWidget fallback %r/%r: %r]" %
                   (boxWidgetName, supplementID, e))
                try:
                    fn = getattr(self, '_initBoxWidget_generalBox', None)
                    if callable(fn):
                        return fn(boxWidgetName, supplementID, supplementInfo)
                except Exception as ee:
                    _w("[SUPPLY _initBoxWidget general fallback failed: %r]" % ee)
                try:
                    return orig_init(self, boxWidgetName, None, None, False)
                except Exception:
                    return None
        _initBoxWidget._cc_supply_init_guard = True
        _initBoxWidget._tol = getattr(orig_init, '_tol', None) or True
        try:
            setattr(cls, '_initBoxWidget', _initBoxWidget)
        except Exception as e:
            _w("[SUPPLY _initBoxWidget guard set failed: %r]" % e)

    def _patch_select_box_guard(target_cls, class_label):
        orig_select = getattr(target_cls, '_selectBox', None)
        if not callable(orig_select) or getattr(orig_select, '_cc_supply_select_guard', False):
            return

        def _selectBox(self, boxWidgetName=None, supplementID=None, supplementInfo=None,
                       *a, **k):
            try:
                return orig_select(self, boxWidgetName, supplementID, supplementInfo, *a, **k)
            except Exception as e:
                _w("[SUPPLY %s._selectBox fallback %r/%r: %r]" %
                   (class_label, boxWidgetName, supplementID, e))
                try:
                    if supplementID is not None:
                        setattr(self, 'currentSelectedSupplementID', supplementID)
                except Exception:
                    pass
                for method_name in ('_hideItemListPanel', '_resetDetailBtn', '_resetBoxBtn'):
                    try:
                        method = getattr(self, method_name, None)
                        if callable(method):
                            method()
                    except Exception:
                        pass
                return None
        _selectBox._cc_supply_select_guard = True
        _selectBox._tol = getattr(orig_select, '_tol', None) or True
        try:
            setattr(target_cls, '_selectBox', _selectBox)
        except Exception as e:
            _w("[SUPPLY %s._selectBox guard set failed: %r]" % (class_label, e))

    _patch_select_box_guard(cls, 'UISupplyPackage')
    for extra_modname, extra_clsname in (('ui.UIAdvanceSupplyPackage', 'UIAdvanceSupplyPackage'),
                                         ('ui.UIAdvanceSupplyPackageVehicle',
                                          'UIAdvanceSupplyPackageVehicle'),
                                         ('ui.UISupplyPackageWeapon', 'UISupplyPackageWeapon')):
        try:
            extra_mod = __import__(extra_modname, fromlist=[extra_clsname])
            extra_cls = getattr(extra_mod, extra_clsname, None)
            if extra_cls is not None:
                _patch_select_box_guard(extra_cls, extra_clsname)
        except Exception:
            pass

    _w("[SUPPLY package offline guards installed]")


def _dts_hall_prop_row(prop_id):
    mods = []
    try:
        from shared import legacyProperties as LP
        mods.append(LP)
    except Exception:
        pass
    try:
        import properties as P
        mods.append(P)
    except Exception:
        pass
    for mod in mods:
        try:
            fn = getattr(mod, 'getDtsHallPropData', None)
            if callable(fn) and not getattr(fn, '_cc_dts_data_fallback', False):
                row = fn(prop_id)
                if row is not None:
                    return row
        except Exception:
            pass
        try:
            fn = getattr(mod, 'getDtsHallPropDatas', None)
            rows = fn() if callable(fn) else None
            if rows is not None:
                try:
                    row = rows.get(prop_id)
                except Exception:
                    row = rows[prop_id]
                if row is not None:
                    return row
        except Exception:
            pass
    raw_sources = (
        ('_old_dts_costume_raw_cache',
         _tools_path('scratchpad', 'assets_dts_extract', 'd255e294.py')),
        ('_old_dts_weapon_raw_cache',
         _tools_path('scratchpad', 'assets_dts_extract', '1e8c7f7c_dec.py')),
        ('_old_dts_vehicle_raw_cache',
         _tools_path('scratchpad', 'assets_dts_extract', 'f72a1573_dec.py')),
        ('_old_dts_other_raw_cache',
         _tools_path('scratchpad', 'assets_dts_extract', '46e312a3_dec.py')),
        ('_dts_vehicle_appearance_raw_cache',
         _tools_path('re', 'list', 'b8749560_1597.bin')),
        ('_hall_prop_raw_cache',
         _tools_path('re', 'list', '5081e268_713.bin')),
        ('_dts_weapon_appearance_raw_cache',
         _tools_path('re', 'list', '190f0c0a_226.bin')),
        ('_dts_appearance_raw_cache',
         _tools_path('re', 'list', 'a2f095a2_1416.bin')),
        ('_hall_common_prop_raw_cache',
         _tools_path('re', 'list', 'c656e064_1729.bin')),
        ('_mall_prop_raw_cache',
         _tools_path('re', 'list', 'f1cd9ce4_2120.bin')),
        ('_dts_item_raw_cache',
         _tools_path('re', 'list', '502032c7_710.bin')),
        ('_dts_parachute_raw_cache',
         _tools_path('re', 'list', '8f4932f0_1228.bin')),
        ('_dts_appearance_extra_raw_cache',
         _tools_path('re', 'list', '207bb152_293.bin')),
        ('_dts_appearance_content_raw_cache',
         _tools_path('re', 'list', '1a1a37bd_236.bin')),
    )
    first_row = None
    for cache_name, path in raw_sources:
        try:
            rows = _exec_data_table(path, _dts_hall_prop_row, cache_name,
                                    'LOOKS raw metadata')
            try:
                row = rows.get(int(prop_id))
            except Exception:
                row = rows.get(prop_id)
            if row is not None:
                if first_row is None:
                    first_row = row
                try:
                    if _dts_row_icon_value(row):
                        return row
                except Exception:
                    pass
        except Exception as e:
            _w("[LOOKS raw metadata table skip %s: %r]" % (path, e))
    return first_row


def _dts_row_body(row):
    if row is None:
        return None
    inner = _obj_value(row, ('value', 'VALUE'), None)
    if inner is not None:
        return inner
    return row


def _dts_row_icon_value(row):
    row = _dts_row_body(row)
    if row is None:
        return ''
    return (_obj_value(row, ('ICON_PATH_DISPLAY', 'iconPathDisplay'), '') or
            _obj_value(row, ('ICON_SMALL', 'iconSmall'), '') or
            _obj_value(row, ('ICON_PATH', 'iconPath'), '') or
            _obj_value(row, ('PICK_UP_ICON_PATH', 'pickUpIconPath'), '') or
            _obj_value(row, ('BIG_ICON_PATH', 'bigIconPath'), '') or
            _obj_value(row, ('ICON', 'icon'), '') or '')


def _dts_row_name_value(row, prop_id=None):
    row = _dts_row_body(row)
    name = _obj_value(row, ('NAME', 'name'), None)
    if name:
        return _translate_text(name, name)
    return 'Item'


def _dts_row_quality_value(row, default=1):
    row = _dts_row_body(row)
    quality = _obj_value(row, ('QUALITY', 'quality', 'GRADE', 'grade'), default)
    try:
        return int(quality)
    except Exception:
        return default


def _first_display_leaf_prop_id(prop_id):
    try:
        leaves = _resolve_supply_display_prop_ids([prop_id])
    except Exception:
        leaves = []
    for leaf in leaves:
        try:
            if int(leaf) == int(prop_id):
                continue
        except Exception:
            if leaf == prop_id:
                continue
        try:
            if _dts_row_icon_value(_dts_hall_prop_row(leaf)):
                return leaf
        except Exception:
            pass
    return None


def _dts_offline_data(prop_id):
    row = _dts_hall_prop_row(prop_id)
    if row is None:
        return None
    data = _OfflineSupplyData(row)
    try:
        name = _dts_row_name_value(row, prop_id)
        icon = _dts_row_icon_value(row)
        quality = _dts_row_quality_value(row)
        if not icon:
            leaf_id = _first_display_leaf_prop_id(prop_id)
            if leaf_id is not None:
                leaf_row = _dts_hall_prop_row(leaf_id)
                leaf_icon = _dts_row_icon_value(leaf_row)
                if leaf_icon:
                    name = _dts_row_name_value(leaf_row, leaf_id)
                    icon = leaf_icon
                    quality = _dts_row_quality_value(leaf_row, quality)
        for key, value in (('NAME', name), ('ICON_PATH', icon),
                           ('ICON_PATH_DISPLAY', icon), ('ICON_SMALL', icon),
                           ('QUALITY', quality)):
            try:
                if getattr(data, key, None) in (None, ''):
                    setattr(data, key, value)
            except Exception:
                pass
            try:
                if hasattr(data, '_data') and data._data.get(key, None) in (None, ''):
                    data._data[key] = value
            except Exception:
                pass
    except Exception:
        pass
    return data


def _patch_dts_hall_prop_icon_fallback():
    patched = []
    for modname in ('properties', 'legacyProperties', 'shared.legacyProperties'):
        try:
            props = __import__(modname, fromlist=['getDtsHallPropData'])
        except Exception:
            continue
        for data_name in ('getDtsHallPropData', 'getDtsAppearanceData'):
            orig = getattr(props, data_name, None)
            if not callable(orig) or getattr(orig, '_cc_dts_data_fallback', False):
                continue

            def _mk_data(cur, module_name, function_name):
                def _safe_data(prop_id, *a, **k):
                    try:
                        row = cur(prop_id, *a, **k)
                        if row is not None:
                            return row
                    except Exception as e:
                        _w("[LOOKS %s.%s fallback for %r: %r]" %
                           (module_name, function_name, prop_id, e))
                    return _dts_offline_data(prop_id)
                _safe_data._cc_dts_data_fallback = True
                _safe_data._tol = getattr(cur, '_tol', None) or True
                return _safe_data

            try:
                setattr(props, data_name, _mk_data(orig, modname, data_name))
                patched.append('%s.%s' % (modname, data_name))
            except Exception as e:
                _w("[LOOKS metadata data patch fail %s.%s: %r]" %
                   (modname, data_name, e))
    for modname in ('dts_hall_prop_utils', 'common.dts_hall_prop_utils'):
        try:
            util = __import__(modname, fromlist=['*'])
        except Exception:
            continue
        for fname in ('getDtsHallPropDisplayIconPath', 'getDtsHallPropIconPath'):
            orig = getattr(util, fname, None)
            if not callable(orig) or getattr(orig, '_cc_icon_fallback', False):
                continue

            def _mk(cur, nm, module_name):
                def _safe_icon(prop_id, *a, **k):
                    try:
                        icon = cur(prop_id, *a, **k)
                        if icon:
                            return icon
                    except Exception as e:
                        _w("[LOOKS %s.%s fallback for %r: %r]" %
                           (module_name, nm, prop_id, e))
                    try:
                        icon = _dts_row_icon_value(_dts_hall_prop_row(prop_id))
                        if icon:
                            return icon
                        data = _dts_offline_data(prop_id)
                        icon = _obj_value(data, ('ICON_SMALL', 'ICON_PATH_DISPLAY', 'ICON_PATH'), '')
                        if icon:
                            return icon
                    except Exception as e:
                        _w("[LOOKS %s.%s row fallback failed for %r: %r]" %
                           (module_name, nm, prop_id, e))
                    return ''
                _safe_icon._cc_icon_fallback = True
                return _safe_icon

            try:
                setattr(util, fname, _mk(orig, fname, modname))
                patched.append('%s.%s' % (modname, fname))
            except Exception as e:
                _w("[LOOKS icon fallback patch fail %s.%s: %r]" %
                   (modname, fname, e))
        for fname in ('getDtsHallPropName', 'getDtsHallPropQuality'):
            orig = getattr(util, fname, None)
            if not callable(orig) or getattr(orig, '_cc_meta_fallback', False):
                continue

            def _mk_meta(cur, nm, module_name):
                def _safe_meta(prop_id, *a, **k):
                    try:
                        value = cur(prop_id, *a, **k)
                        if value is not None:
                            return value
                    except Exception as e:
                        _w("[LOOKS %s.%s metadata fallback for %r: %r]" %
                           (module_name, nm, prop_id, e))
                    row = _dts_hall_prop_row(prop_id)
                    data = _dts_offline_data(prop_id)
                    if 'Quality' in nm:
                        return _obj_value(data, ('QUALITY',), _dts_row_quality_value(row))
                    return _obj_value(data, ('NAME',), _dts_row_name_value(row, prop_id))
                _safe_meta._cc_meta_fallback = True
                return _safe_meta

            try:
                setattr(util, fname, _mk_meta(orig, fname, modname))
                patched.append('%s.%s' % (modname, fname))
            except Exception as e:
                _w("[LOOKS metadata fallback patch fail %s.%s: %r]" %
                   (modname, fname, e))
    for modname in ('dts_appearance_utils', 'common.dts_appearance_utils'):
        try:
            util = __import__(modname, fromlist=['*'])
        except Exception:
            continue
        for fname in ('getDtsAppearanceIconPath', 'getDtsAppearanceDisplayIconPath'):
            orig = getattr(util, fname, None)
            if not callable(orig) or getattr(orig, '_cc_icon_fallback', False):
                continue

            def _mk_app_icon(cur, nm, module_name):
                def _safe_app_icon(prop_id, *a, **k):
                    try:
                        icon = cur(prop_id, *a, **k)
                        if icon:
                            return icon
                    except Exception as e:
                        _w("[LOOKS %s.%s fallback for %r: %r]" %
                           (module_name, nm, prop_id, e))
                    icon = _dts_row_icon_value(_dts_hall_prop_row(prop_id))
                    if icon:
                        return icon
                    data = _dts_offline_data(prop_id)
                    return _obj_value(data, ('ICON_SMALL', 'ICON_PATH_DISPLAY', 'ICON_PATH'), '')
                _safe_app_icon._cc_icon_fallback = True
                return _safe_app_icon

            try:
                setattr(util, fname, _mk_app_icon(orig, fname, modname))
                patched.append('%s.%s' % (modname, fname))
            except Exception as e:
                _w("[LOOKS icon fallback patch fail %s.%s: %r]" %
                   (modname, fname, e))
        for fname in ('getDtsAppearanceName', 'getDtsAppearanceQuality'):
            orig = getattr(util, fname, None)
            if not callable(orig) or getattr(orig, '_cc_meta_fallback', False):
                continue

            def _mk_app_meta(cur, nm, module_name):
                def _safe_app_meta(prop_id, *a, **k):
                    try:
                        value = cur(prop_id, *a, **k)
                        if value is not None:
                            return value
                    except Exception as e:
                        _w("[LOOKS %s.%s metadata fallback for %r: %r]" %
                           (module_name, nm, prop_id, e))
                    row = _dts_hall_prop_row(prop_id)
                    data = _dts_offline_data(prop_id)
                    if 'Quality' in nm:
                        return _obj_value(data, ('QUALITY',), _dts_row_quality_value(row))
                    return _obj_value(data, ('NAME',), _dts_row_name_value(row, prop_id))
                _safe_app_meta._cc_meta_fallback = True
                return _safe_app_meta

            try:
                setattr(util, fname, _mk_app_meta(orig, fname, modname))
                patched.append('%s.%s' % (modname, fname))
            except Exception as e:
                _w("[LOOKS metadata fallback patch fail %s.%s: %r]" %
                   (modname, fname, e))
    _w("[LOOKS dts metadata fallback patched: %s]" % (patched or []))


def _wrap_panel_autofill(modname, clsname, fill_method, dict_fn, tag):
    """Generic content-autofill wrap (same shape as _patch_activity_autofill). Pre-import + swallow-wrap the
    panel, then wrap on_enter so AFTER the genuine build it replays the server's fill callback with a
    locally-built config dict -> the panel opens POPULATED (and with its background) instead of content-less.
    The genuine server->client push is `fill_method`(dict) (the same method the real iMall/iSupplement entity
    routes to). Idempotent."""
    try:
        m = __import__(modname, fromlist=[clsname])
        cls = getattr(m, clsname, None)
        if cls is None:
            _w("[%s autofill: %s not found]" % (tag, clsname)); return
        _wrap_swallow(cls)
        # getattr (MRO-resolving), NOT vars(cls).get -- on_enter may be inherited / not in the runtime
        # class __dict__ (live-confirmed: vars(UIMall).get('on_enter') was None). setattr() below overrides.
        orig = getattr(cls, 'on_enter', None)
        if orig is None or getattr(orig, '_cc_autofill', False):
            return

        def on_enter(self, *a, **k):
            try:
                r = orig(self, *a, **k)
            except Exception as e:
                _w("[%s %s.on_enter orig ERR %r]" % (tag, clsname, e)); r = None
            try:
                d = dict_fn() or {}
                try:
                    if d:
                        first_id = next(iter(d))
                        default_id = getattr(self, 'defaultSelectID', None)
                        current_id = getattr(self, 'currentSelectedSupplementID', None)
                        if default_id not in d:
                            setattr(self, 'defaultSelectID', first_id)
                            _w("[%s seeded defaultSelectID=%r]" % (tag, first_id))
                        if current_id is not None and current_id not in d:
                            setattr(self, 'currentSelectedSupplementID', None)
                            _w("[%s cleared stale currentSelectedSupplementID=%r]" %
                               (tag, current_id))
                        try:
                            setattr(self, 'SupplementID2BoxIndex', {})
                        except Exception:
                            pass
                    elif getattr(self, 'defaultSelectID', None) is not None:
                        setattr(self, 'defaultSelectID', None)
                except Exception as e:
                    _w("[%s defaultSelectID seed skipped: %r]" % (tag, e))
                fn = getattr(self, fill_method, None)
                if callable(fn):
                    fn(d)
                    _w("[%s replayed %s over %d config entries]" % (tag, fill_method, len(d)))
                else:
                    _w("[%s %s.%s not callable]" % (tag, clsname, fill_method))
            except Exception as e:
                _w("[%s autofill ERR %r]" % (tag, e))
            return r
        on_enter._cc_autofill = True
        on_enter._tol = True
        try:
            cls.on_enter = on_enter
            _w("[%s %s.on_enter wrapped for content autofill]" % (tag, clsname))
        except Exception as e:
            _w("[%s autofill wrap set ERR %r]" % (tag, e))
    except Exception as e:
        _w("[%s autofill import ERR %r]" % (tag, e))


def _patch_mall_supply_autofill():
    """STEP-store/supply CONTENT (DEEP_03 U6). The mall/supply default-tab panels query the server
    (player.base.queryAvailableMallGoods / queryAvailableSupplement) which never replies offline -> a
    content-less shelf (and, with the camera-translate, the Task-2 crash). The same available list is
    config-derived, so replay the genuine fill callback from local tables: UIMall.onQueryAvailableMallGoods
    (UIMall.py:243) <- mall_utils.getAvailableMallGoodsDictByTime; UISupplyPackage.onQueryAvailableSupplement
    (UISupplyPackage.py:499) <- supplement_utils.getAvailableSupplementDictByTime. Genuine method + genuine
    local data path; no fabricated UI."""
    _patch_supplement_utils_offline()
    _patch_supply_package_offline_guards()
    _wrap_panel_autofill('ui.UIMall', 'UIMall', 'onQueryAvailableMallGoods',
                         _local_store_mall_dict, 'MALL')
    _wrap_panel_autofill('ui.UIMallCloth', 'UIMallCloth', 'onQueryAvailableMallGoods',
                         _local_looks_mall_dict, 'LOOKS')
    _wrap_panel_autofill('ui.UIDtsAppearanceMall', 'UIDtsAppearanceMall', 'onQueryAvailableMallGoods',
                         _local_looks_mall_dict, 'SUGGESTED')
    _wrap_panel_autofill('ui.UISupplyPackage', 'UISupplyPackage', 'onQueryAvailableSupplement',
                         lambda: _local_supply_dict((None, 1, 2), limit=2, tag='SUPPLY'), 'SUPPLY')
    _wrap_panel_autofill('ui.UIAdvanceSupplyPackage', 'UIAdvanceSupplyPackage', 'onQueryAvailableSupplement',
                         lambda: _local_supply_dict((3,), limit=2, tag='ADV-SUPPLY'), 'ADV-SUPPLY')
    _wrap_panel_autofill('ui.UIAdvanceSupplyPackageVehicle', 'UIAdvanceSupplyPackageVehicle',
                         'onQueryAvailableSupplement',
                         lambda: _local_supply_dict((4,), limit=2, tag='VEHICLE-SUPPLY'), 'VEHICLE-SUPPLY')
    _wrap_panel_autofill('ui.UISupplyPackageWeapon', 'UISupplyPackageWeapon', 'onQueryAvailableSupplement',
                         lambda: _local_supply_dict((5,), limit=2, tag='FIREARMS'), 'FIREARMS')


def _install_panelfix(g):
    """THE no-background / no-popup RENDER FIX (live-traced 2026-06-29). When the user clicks STORE/SUPPLY/etc.
    the on-demand panel enters the registry but DOES NOT PAINT (no popup / transparent box). ROOT CAUSE
    (live trace): the panel's own Awake calls `super().Awake()` = `UIBase.Awake`, which ABORTS before reaching
    `_init` with `'NoneType' object has no attribute 'getChildByName'` (a secondary widget/child lookup that is
    None offline). `_init` is what builds **`self.panel`** -- the WidgetRenderer that holds the `.csb` root node
    (the BACKGROUND + all content). The component-Awake swallow then masks the abort, leaving the panel with NO
    `self.panel` -> `Refresh()`/render see `'object has no attribute panel'` -> nothing paints. PROVEN: opening
    a panel logged `[swallow comp UIMallController.Awake: 'UIMallController' has no attribute 'panel']`.
    FIX: wrap `UIBase.Awake` so that AFTER it runs, if `self.panel` is still missing, call `self._init()` (+
    `_init_listener`) to BUILD the .csb-backed panel/background. Live-verified the mechanism builds the panel
    (UISupplyController.panel -> a real WidgetRenderer). For a panel whose OWN `.csb` genuinely fails to load
    (`cc.CSLoader.createNode` -> None, an absent sub-asset), `_init` raises and is CAUGHT -> `self.panel` stays
    None -> the panel safely does NOT show (no half-built native render, no crash). Idempotent."""
    try:
        UB = __import__('ui.UIBase', fromlist=['UIBase'])
        UIBase = getattr(UB, 'UIBase', None)
        cur = getattr(UIBase, 'Awake', None) if UIBase is not None else None
        if UIBase is None or cur is None or getattr(cur, '_cc_panelfix', False):
            _w("[panelfix skip cur=%r]" % cur); return

        def Awake(self, *a, **k):
            nm = type(self).__name__
            try:
                r = cur(self, *a, **k)
            except Exception as e:
                _w("[panelfix Awake-raised %s: %r]" % (nm, e)); r = None
            if getattr(self, 'panel', None) is None:
                try:
                    self._init()
                    _w("[panelfix BUILT panel for %s -> %r]" % (nm, getattr(self, 'panel', None)))
                except Exception as e:
                    _w("[panelfix _init FAIL %s %r -> panel None (safe no-show)]" % (nm, e))
                try:
                    if getattr(self, 'panel_listener', None) is None:
                        self._init_listener()
                except Exception:
                    pass
            return r
        Awake._cc_panelfix = True
        Awake._tol = True
        setattr(UIBase, 'Awake', Awake)
        _w("[INSTALLED panelfix on UIBase.Awake (builds self.panel/background when Awake aborts)]")
    except Exception as e:
        _w("[panelfix install ERR %r]" % e)


def _disable_assetrisky_tabs():
    """Disable the OPTIONAL mall/supply tab switches whose tab sub-panels reference `.csb`/effect assets that
    are ABSENT in this offline install. Live-traced crash: opening SUPPLY built UISupplyController.panel fine
    but then created `UIMonthlySupplyPackage`, whose `_init` hit `cc.CSLoader.createNode -> None`
    ('NoneType getChildByName' at WidgetRenderer.py:134) -> a frame later the native renderer crashed ros64.
    Keeping ONLY the default tab (UIMall / UISupplyPackage, whose `.csb` IS present) lets the controller show
    its background+shelf SAFELY. EnableMall is left ON (the main mall must show)."""
    sw = _get_switches()
    if sw is None:
        _w("[disable-tabs: switches module not found]"); return
    # NOTE: do NOT disable EnableDtsAppearance -- it gates onMallEvent's OPEN branch (disabling it stops STORE
    # from opening at all). Only disable the per-tab feature switches whose tab sub-panels' .csb are absent.
    off = ('SysEnableSuitMall', 'SysEnableTreasureMall', 'URGENT_SWITCH_ENABLE_SHARE_MALL',
           'SysEnableMonthSupply',
           'SysEnableHeroSupplyPackage', 'EnableKofSupply', 'Enable3rdAnniversarySupply',
           'EnableBlackFriday2020')
    done = []
    for nm in off:
        try: setattr(sw, nm, False); done.append(nm)
        except Exception as e: _w("[disable-tab %s ERR %r]" % (nm, e))
    _w("[disabled %d asset-risky optional mall/supply tabs]" % len(done))


def _configure_store_switches():
    sw = _get_switches()
    if sw is None:
        _w("[STORE switches module not found; store gate unchanged]")
        return
    changed = []
    for name, value in (('EnableDtsAppearance', True), ('EnableMall', True), ('EnablePay', True),
                        ('EnableAdvancedSupplement', True)):
        try:
            if hasattr(sw, name):
                setattr(sw, name, value)
                changed.append("%s=%s" % (name, value))
        except Exception as e:
            _w("[STORE switch set fail %s: %r]" % (name, e))
    _w("[STORE switches configured: %s]" % (changed or []))
    _disable_assetrisky_tabs()


def _install_store_panelfix():
    """Scoped replacement for the old global panelfix.

    Store panels are server-heavy, and the broad UIBase.Awake patch was noted to
    cause a black-screen trap. This only repairs mall/store panels whose Awake
    aborts before assigning self.panel.
    """
    targets = (
        ('ui.UIMallController', 'UIMallController'),
        ('ui.UIMall', 'UIMall'),
        ('ui.UISupplyPackage', 'UISupplyPackage'),
        ('ui.UIPayment', 'UIPayment'),
        ('ui.UIShareMall', 'UIShareMall'),
        ('ui.UIMallCloth', 'UIMallCloth'),
        ('ui.UIAdvanceSupplyPackage', 'UIAdvanceSupplyPackage'),
        ('ui.UIAdvanceSupplyPackageVehicle', 'UIAdvanceSupplyPackageVehicle'),
        ('ui.UISupplyPackageWeapon', 'UISupplyPackageWeapon'),
        ('ui.UIAdditionalCurrency', 'UIAdditionalCurrency'),
    )
    patched = []
    for modname, clsname in targets:
        try:
            mod = __import__(modname, fromlist=[clsname])
            cls = getattr(mod, clsname, None)
        except Exception as e:
            _w("[STORE panelfix import skip %s.%s: %r]" % (modname, clsname, e))
            continue
        orig = getattr(cls, 'Awake', None)
        if not callable(orig) or getattr(orig, '_cc_store_panelfix', False):
            continue

        def _mk_awake(cur, nm):
            def Awake(self, *a, **k):
                result = None
                try:
                    result = cur(self, *a, **k)
                except Exception as e:
                    _w("[STORE panelfix Awake raised %s: %r]" % (nm, e))
                try:
                    panel = getattr(self, 'panel', None)
                except Exception:
                    panel = None
                if panel is None:
                    try:
                        init = getattr(self, '_init', None)
                        if callable(init):
                            init()
                            _w("[STORE panelfix built panel via _init for %s]" % nm)
                    except Exception as e:
                        _w("[STORE panelfix _init fail %s: %r]" % (nm, e))
                    try:
                        init_listener = getattr(self, '_init_listener', None)
                        if callable(init_listener):
                            init_listener()
                    except Exception as e:
                        _w("[STORE panelfix listener fail %s: %r]" % (nm, e))
                return result
            Awake._cc_store_panelfix = True
            Awake._tol = getattr(cur, '_tol', None) or True
            return Awake

        try:
            setattr(cls, 'Awake', _mk_awake(orig, clsname))
            patched.append(clsname)
        except Exception as e:
            _w("[STORE panelfix patch fail %s: %r]" % (clsname, e))
    _w("[STORE panelfix patched: %s]" % (patched or []))


def _patch_store_controller_offline():
    try:
        mod = __import__('ui.UIMallController', fromlist=['UIMallController'])
        cls = getattr(mod, 'UIMallController', None)
    except Exception as e:
        _w("[STORE controller import failed: %r]" % e)
        return
    if cls is None:
        _w("[STORE controller class missing]")
        return

    def _active_store_child():
        try:
            import Globals
            mgr = getattr(Globals, 'uiMgr', None)
            all_ui = getattr(mgr, '____all_ui__', None) or {}
            for name in ('UIMall', 'UIMallCloth', 'UISupplyPackage', 'UISupplyPackageWeapon',
                         'UIAdvanceSupplyPackage', 'UIAdvanceSupplyPackageVehicle',
                         'UIPayment', 'UIShareMall'):
                try:
                    if isinstance(all_ui, dict):
                        if name in all_ui and all_ui.get(name) is not None:
                            return name
                    elif name in all_ui:
                        return name
                except Exception:
                    pass
        except Exception:
            pass
        return None

    def _store_button_index(self, btn_name, child=None):
        btn_index = {
            'btn_pay': 0,
            'btn_supply': 1,
            'btn_mall': 2,
            'btn_mall_cloth': 3,
            'btn_share_mall': 4,
            'btn_advance_supply': 5,
            'btn_advance_supply_vehicle': 6,
            'btn_advance_supply_weapon': 7,
        }
        if btn_name in btn_index:
            return btn_index.get(btn_name)
        try:
            idx_map = getattr(mod, 'MallUIName2BtnIndex', {}) or {}
            if child is not None and hasattr(idx_map, 'get'):
                return idx_map.get(child)
        except Exception:
            pass
        return None

    def _enter_child(self, child, extra_args=None, source_btn=None):
        try:
            import Globals
            mgr = getattr(Globals, 'uiMgr', None)
            if mgr is None or not hasattr(mgr, 'enter_ui'):
                return None
            for old in ('UIMall', 'UIMallCloth', 'UISupplyPackage', 'UISupplyPackageWeapon',
                        'UIAdvanceSupplyPackage', 'UIAdvanceSupplyPackageVehicle',
                        'UIShareMall', 'UIPayment'):
                if old == child:
                    continue
                try:
                    mgr.leave_ui(old)
                except Exception:
                    pass
            args = {}
            if isinstance(extra_args, dict):
                args.update(extra_args)
            args.setdefault('parent', self)
            def _select_source_button():
                idx = _store_button_index(self, source_btn, child)
                try:
                    tab_list = getattr(self, 'tabBtnList', None)
                    select = getattr(tab_list, 'selectBtn', None)
                    if idx is not None and callable(select):
                        select(idx)
                except Exception:
                    pass
                try:
                    child_to_btn = {
                        'UIPayment': 'btn_pay',
                        'UISupplyPackage': 'btn_supply',
                        'UIMall': 'btn_mall',
                        'UIMallCloth': 'btn_mall_cloth',
                        'UIShareMall': 'btn_share_mall',
                        'UIAdvanceSupplyPackage': 'btn_advance_supply',
                        'UIAdvanceSupplyPackageVehicle': 'btn_advance_supply_vehicle',
                        'UISupplyPackageWeapon': 'btn_advance_supply_weapon',
                    }
                    play = getattr(self, '_playAnimAtBtn', None)
                    btn_name = source_btn or child_to_btn.get(child)
                    if btn_name is not None and callable(play):
                        play(btn_name)
                except Exception:
                    pass
            _select_source_button()
            try:
                self.currentUI = child
            except Exception:
                pass
            try:
                result = mgr.enter_ui(child, {'args': args})
            except Exception:
                result = mgr.enter_ui(child, args)
            _select_source_button()
            return result
        except Exception as e:
            _w("[STORE fallback enter %s failed: %r]" % (child, e))
            return None

    def _bind_store_tabs(self):
        if getattr(self, '_cc_store_tabs_bound', False):
            return
        tabs = (
            ('TabBtns/btn_mall', 'Packs', 'UIMall', None),
            ('TabBtns/btn_mall_cloth', 'Looks', 'UIMallCloth', 5),
            ('TabBtns/btn_supply', 'Supply', 'UISupplyPackage', None),
            ('TabBtns/btn_advance_supply', 'AdvSupply', 'UIAdvanceSupplyPackage', 4),
            ('TabBtns/btn_advance_supply_weapon', 'Firearms', 'UISupplyPackageWeapon', 7),
            ('TabBtns/btn_advance_supply_vehicle', 'Classic', 'UIMall', None),
            ('TabBtns/btn_pay', 'TopUp', 'UIPayment', 2),
        )
        bound = []
        for path, label, child, tab in tabs:
            btn = None
            try:
                getter = getattr(self, 'get_widget_by_path', None)
                if callable(getter):
                    btn = getter(path)
            except Exception:
                btn = None
            if btn is None:
                continue
            for target in (btn, getattr(btn, 'underlyingCCWidget', None)):
                if target is None:
                    continue
                for mn, val in (('setVisible', True), ('setTouchEnabled', True),
                                ('setEnabled', True), ('setBright', True)):
                    fn = getattr(target, mn, None)
                    if callable(fn):
                        try: fn(val)
                        except Exception: pass

            btn_name = path.split('/')[-1]

            def _mk(_label, _child, _tab, _btn_name):
                def _tab_touch(sender=None, etype=None, *extra):
                    try:
                        _w("[STORE tab touch %s etype=%r active=%s]" %
                           (_label, etype, _active_store_child()))
                        if _store_touch_is_open_event((sender, etype) + extra):
                            args = {}
                            if _tab is not None:
                                args['tabType'] = _tab
                            _enter_child(self, _child, args, _btn_name)
                            _w("[STORE tab selected %s -> %s active=%s]" %
                               (_label, _child, _active_store_child()))
                    except Exception as e:
                        _w("[STORE tab touch %s ERR %r]" % (_label, e))
                return _tab_touch

            add = getattr(btn, 'addTouchEventListener', None)
            if callable(add):
                try:
                    add(_mk(label, child, tab, btn_name))
                    bound.append(label)
                except Exception as e:
                    _w("[STORE tab bind fail %s/%s: %r]" % (label, path, e))
        try:
            self._cc_store_tabs_bound = True
        except Exception:
            pass
        _w("[STORE tab direct listeners installed: %s]" % (bound or []))

    def _clean_red_badge_safe(red_type):
        try:
            import BigWorld
            player = BigWorld.player()
            base = getattr(player, 'base', None)
            clean = getattr(base, 'cleanRedBadge', None)
            if callable(clean):
                return clean(red_type)
        except Exception as e:
            _w("[STORE cleanRedBadge ignored %r: %r]" % (red_type, e))
        return None

    orig_enter = getattr(cls, 'on_enter', None)
    if callable(orig_enter) and not getattr(orig_enter, '_cc_store_enter_safe', False):
        def on_enter(self, *a, **k):
            result = None
            try:
                result = orig_enter(self, *a, **k)
            except Exception as e:
                _w("[STORE UIMallController.on_enter fallback: %r]" % e)
            try:
                _bind_store_tabs(self)
            except Exception as e:
                _w("[STORE bind tabs from on_enter failed: %r]" % e)
            if _active_store_child() is None:
                try:
                    args = getattr(self, 'args', None)
                    if not isinstance(args, dict):
                        args = {}
                    _w("[STORE on_enter no child active -> fallback UIMall]")
                    _enter_child(self, 'UIMall', args, 'btn_mall')
                except Exception as e:
                    _w("[STORE on_enter child fallback failed: %r]" % e)
            return result
        on_enter._cc_store_enter_safe = True
        on_enter._tol = getattr(orig_enter, '_tol', None) or True
        try: setattr(cls, 'on_enter', on_enter)
        except Exception as e: _w("[STORE on_enter patch fail: %r]" % e)

    orig_do = getattr(cls, 'do_enter', None)
    if callable(orig_do) and not getattr(orig_do, '_cc_store_do_safe', False):
        def do_enter(self, subArgs=None, *a, **k):
            try:
                args = subArgs if isinstance(subArgs, dict) else {}
                tab = args.get('tabType') if isinstance(args, dict) else None
                direct = {4: ('UIAdvanceSupplyPackage', 'btn_advance_supply'),
                          6: ('UIAdvanceSupplyPackageVehicle', 'btn_advance_supply_vehicle'),
                          7: ('UISupplyPackageWeapon', 'btn_advance_supply_weapon')}
                if tab in direct:
                    child, btn_name = direct[tab]
                    _w("[STORE UIMallController.do_enter direct advanced tab %r -> %s]" %
                       (tab, child))
                    _enter_child(self, child, args, btn_name)
                    return None
            except Exception as e:
                _w("[STORE do_enter direct advanced failed: %r]" % e)
            try:
                return orig_do(self, subArgs, *a, **k)
            except Exception as e:
                _w("[STORE UIMallController.do_enter fallback: %r]" % e)
                if _active_store_child() is None:
                    args = subArgs if isinstance(subArgs, dict) else {}
                    tab = args.get('tabType') if isinstance(args, dict) else None
                    child = 'UIMall'
                    if tab == 2:
                        child = 'UIPayment'
                    elif tab == 3:
                        child = 'UIShareMall'
                    elif tab == 4:
                        child = 'UIAdvanceSupplyPackage'
                    elif tab == 5:
                        child = 'UIMallCloth'
                    elif tab == 6:
                        child = 'UIAdvanceSupplyPackageVehicle'
                    elif tab == 7:
                        child = 'UISupplyPackageWeapon'
                    child_btn = {
                        'UIPayment': 'btn_pay',
                        'UIShareMall': 'btn_share_mall',
                        'UIAdvanceSupplyPackage': 'btn_advance_supply',
                        'UIMallCloth': 'btn_mall_cloth',
                        'UIAdvanceSupplyPackageVehicle': 'btn_advance_supply_vehicle',
                        'UISupplyPackageWeapon': 'btn_advance_supply_weapon',
                        'UIMall': 'btn_mall',
                    }.get(child)
                    _enter_child(self, child, args, child_btn)
                return None
        do_enter._cc_store_do_safe = True
        do_enter._tol = getattr(orig_do, '_tol', None) or True
        try: setattr(cls, 'do_enter', do_enter)
        except Exception as e: _w("[STORE do_enter patch fail: %r]" % e)

    advanced_tab_map = (
        ('onTabBtnAdvanceSupplyClicked', 'UIAdvanceSupplyPackage', 4, 'AdvSupply',
         'btn_advance_supply'),
        ('onTabBtnAdvanceSupplyVehicleClicked', 'UIMall', None, 'Classic',
         'btn_advance_supply_vehicle'),
        ('onTabBtnAdvanceSupplyWeaponClicked', 'UISupplyPackageWeapon', 7, 'Firearms',
         'btn_advance_supply_weapon'),
    )
    for method_name, child_name, tab_type, label, source_btn in advanced_tab_map:
        orig = getattr(cls, method_name, None)
        if not callable(orig) or getattr(orig, '_cc_store_advanced_tab_safe', False):
            continue

        def _mk_adv_tab(nm, child, tab, lbl, btn_name):
            def _tab(self, *a, **k):
                try:
                    if _store_touch_is_open_event(a):
                        _w("[STORE %s direct %s -> %s]" % (nm, lbl, child))
                        args = {}
                        if tab is not None:
                            args['tabType'] = tab
                        _enter_child(self, child, args, btn_name)
                        _clean_red_badge_safe(nm)
                        return None
                except Exception as e:
                    _w("[STORE %s direct ERR %r]" % (nm, e))
                return None
            _tab._cc_store_advanced_tab_safe = True
            _tab._tol = True
            return _tab

        try: setattr(cls, method_name, _mk_adv_tab(method_name, child_name, tab_type,
                                                   label, source_btn))
        except Exception as e: _w("[STORE advanced tab patch fail %s: %r]" % (method_name, e))

    select_map = (
        ('_doSelectMallBtn', 'UIMall', None, 'btn_mall'),
        ('_doSelectSupplyBtn', 'UISupplyPackage', None, 'btn_supply'),
        ('_doSelectPayBtn', 'UIPayment', 2, 'btn_pay'),
        ('_doSelectShareMallBtn', 'UIShareMall', 3, 'btn_share_mall'),
        ('_doSelectMallClothBtn', 'UIMallCloth', 5, 'btn_mall_cloth'),
        ('_doSelectAdvanceSupplyBtn', 'UIAdvanceSupplyPackage', 4, 'btn_advance_supply'),
        ('_doSelectAdvanceSupplyVehicleBtn', 'UIMall', None, 'btn_advance_supply_vehicle'),
        ('_doSelectAdvanceSupplyWeaponBtn', 'UISupplyPackageWeapon', 7,
         'btn_advance_supply_weapon'),
    )
    for method_name, child_name, tab_type, source_btn in select_map:
        orig = getattr(cls, method_name, None)
        if not callable(orig) or getattr(orig, '_cc_store_select_safe', False):
            continue

        def _mk_select(cur, nm, child, tab, btn_name):
            def _select(self, *a, **k):
                try:
                    return cur(self, *a, **k)
                except Exception as e:
                    _w("[STORE %s fallback to %s: %r]" % (nm, child, e))
                    args = {}
                    if tab is not None:
                        args['tabType'] = tab
                    _enter_child(self, child, args, btn_name)
                    _clean_red_badge_safe(nm)
                    return None
            _select._cc_store_select_safe = True
            _select._tol = getattr(cur, '_tol', None) or True
            return _select

        try: setattr(cls, method_name, _mk_select(orig, method_name, child_name,
                                                  tab_type, source_btn))
        except Exception as e: _w("[STORE select patch fail %s: %r]" % (method_name, e))

    orig_leave = getattr(cls, 'on_leave', None)
    if callable(orig_leave) and not getattr(orig_leave, '_cc_store_leave_safe', False):
        def on_leave(self, *a, **k):
            result = None
            try:
                result = orig_leave(self, *a, **k)
            except Exception as e:
                _w("[STORE UIMallController.on_leave restore fallback: %r]" % e)
            try:
                parent = getattr(self, 'parent', None)
                _set_uimain_visible_for_overlay(parent, True, 'UIMallController.on_leave')
            except Exception as ee:
                _w("[STORE parent _set_uimain_visible_for_overlay fallback failed: %r]" % ee)
            try:
                import BigWorld
                player = BigWorld.player()
                hall = getattr(player, 'hallScene', None)
                leave_cam = getattr(hall, 'leaveControllerTranslateCamera', None)
                if callable(leave_cam):
                    leave_cam()
            except Exception as ee:
                _w("[STORE leave camera fallback failed: %r]" % ee)
            return result
        on_leave._cc_store_leave_safe = True
        on_leave._tol = getattr(orig_leave, '_tol', None) or True
        try: setattr(cls, 'on_leave', on_leave)
        except Exception as e: _w("[STORE on_leave patch fail: %r]" % e)

    _w("[STORE UIMallController offline guards installed]")


def _import_attr(modname, attr):
    try:
        mod = __import__(modname, fromlist=[attr])
        return getattr(mod, attr, None)
    except Exception:
        return None


def _component_alive(comp):
    if comp is None:
        return False
    try:
        if not comp:
            return False
    except Exception:
        pass
    return True


def _component_key(obj):
    try:
        if isinstance(obj, str):
            return obj
    except Exception:
        pass
    try:
        name = getattr(obj, '__name__', None)
        if name:
            return name
    except Exception:
        pass
    try:
        cls = getattr(obj, '__class__', None)
        name = getattr(cls, '__name__', None)
        if name:
            return name
    except Exception:
        pass
    try:
        return str(obj)
    except Exception:
        return None


def _remember_go_component(go, comp_cls, comp):
    try:
        if go is None or comp is None:
            return
        reg = getattr(go, '_cc_looks_component_registry', None)
        if not isinstance(reg, dict):
            reg = {}
            setattr(go, '_cc_looks_component_registry', reg)
        keys = []
        for obj in (comp_cls, comp, getattr(comp, '__class__', None)):
            key = _component_key(obj)
            if key and key not in keys:
                keys.append(key)
        for key in keys:
            reg[key] = comp
    except Exception:
        pass


def _go_component(go, name):
    key = _component_key(name)
    try:
        reg = getattr(go, '_cc_looks_component_registry', None)
        if isinstance(reg, dict):
            comp = reg.get(key, None)
            if _component_alive(comp):
                return comp
    except Exception:
        pass
    try:
        comps = getattr(go, '____components__', None)
        if comps:
            for comp in list(comps):
                if not _component_alive(comp):
                    continue
                if _component_key(comp) == key or _component_key(getattr(comp, '__class__', None)) == key:
                    _remember_go_component(go, getattr(comp, '__class__', None), comp)
                    return comp
    except Exception:
        pass
    try:
        get_comp = getattr(go, 'GetComponent', None)
        if callable(get_comp):
            comp = get_comp(name)
            if _component_alive(comp):
                _remember_go_component(go, name, comp)
                return comp
    except Exception:
        pass
    return None


def _patch_component_getters(owner, go, parent_inst=None, parent_name=None):
    try:
        if owner is None or getattr(owner, '_cc_looks_getcomponent_safe', False):
            return
        orig_get = getattr(owner, 'GetComponent', None)

        def _cc_get_component(name=None, *a, **k):
            try:
                if parent_inst is not None and parent_name is not None and name == parent_name:
                    return parent_inst
                comp = _go_component(go, name)
                if comp is not None:
                    return comp
            except Exception:
                pass
            if callable(orig_get):
                try:
                    return orig_get(name, *a, **k)
                except Exception:
                    return None
            return None

        try:
            setattr(owner, 'GetComponent', _cc_get_component)
            setattr(owner, '_cc_looks_getcomponent_safe', True)
        except Exception:
            pass
    except Exception:
        pass


def _add_go_component(go, comp_cls, props=None, parent_inst=None):
    if go is None or comp_cls is None:
        return False
    name = getattr(comp_cls, '__name__', str(comp_cls))
    old = _go_component(go, name)
    if old is not None:
        return True
    props = props or {}
    add = getattr(go, 'AddComponent', None)
    if not callable(add):
        return False
    comp = None
    attempts = (
        lambda: add(comp_cls, props),
        lambda: add(comp_cls, **dict([(str(k), v) for k, v in props.items()])),
        lambda: add(comp_cls),
    )
    for fn in attempts:
        try:
            comp = fn()
            if _component_alive(comp):
                break
        except Exception:
            comp = None
    if not _component_alive(comp):
        comp = _go_component(go, name)
    if not _component_alive(comp):
        _w("[LOOKS component add failed %s]" % name)
        return False
    _remember_go_component(go, comp_cls, comp)
    for k, v in props.items():
        try:
            setattr(comp, k, v)
        except Exception:
            pass
    parent_name = props.get('parentUIName') if hasattr(props, 'get') else None
    if parent_inst is not None and parent_name is not None:
        try:
            setattr(comp, 'parentPanel', parent_inst)
        except Exception:
            pass
    _patch_component_getters(comp, go, parent_inst, parent_name)
    try:
        awake = getattr(comp, 'Awake', None)
        if callable(awake):
            awake()
    except Exception as e:
        _w("[LOOKS component Awake retry %s failed: %r]" % (name, e))
    _w("[LOOKS component ready %s]" % name)
    return True


def _ensure_appearance_components(inst, ui_name):
    """The DTS child panels use module-level createGO() to attach list/model/misc components.
    Offline creation can leave only the UIBase shell, so SendMessage('on_enter') has no receiver and the
    panel looks half-built. Attach the same components the shipped createGO() declares, using the original
    callback functions from each module."""
    try:
        go = getattr(inst, 'gameObject', None)
        if go is None:
            return
        _patch_component_getters(inst, go, inst, ui_name)
        ui_mod = __import__('ui.%s' % ui_name, fromlist=['*'])

        def gv(name, default=None):
            try:
                return getattr(ui_mod, name)
            except Exception:
                return default

        specs = []
        Misc = _import_attr('ui.dtsAppearance.DtsAppearanceMiscPanel', 'DtsAppearanceMiscPanel')
        RepMisc = _import_attr('ui.dtsAppearance.DtsRepertoryMiscPanel', 'DtsRepertoryMiscPanel')
        LeftModel = _import_attr('ui.dtsAppearance.DtsAppearanceLeftPanelModel',
                                 'DtsAppearanceLeftPanelModel')
        LeftItemModel = _import_attr('ui.dtsAppearance.DtsAppearanceLeftPanelItemModel',
                                     'DtsAppearanceLeftPanelItemModel')
        RotEnum = _import_attr('ui.dtsAppearance.DtsAppearanceLeftPanelItemModel', 'RotationTypeEnum')
        Pattern1 = _import_attr('ui.dtsAppearance.DtsAppearanceRightPanelPattern1',
                                'DtsAppearanceRightPanelPattern1')
        Pattern2 = _import_attr('ui.dtsAppearance.DtsAppearanceRightPanelPattern2',
                                'DtsAppearanceRightPanelPattern2')
        RepRight = _import_attr('ui.dtsAppearance.DtsRepertoryRightPanel', 'DtsRepertoryRightPanel')
        Remake = _import_attr('ui.dtsAppearance.DtsAppearanceRemake', 'DtsAppearanceRemake')
        RightTabs = _import_attr('ui.dtsAppearance.DtsAppearanceRightTabPanel',
                                 'DtsAppearanceRightTabPanel')
        FilterUtils = _import_attr('ui.dtsAppearance.DtsAppearanceFilterAndSortUtils',
                                   'DtsAppearanceFilterUtils')
        SortUtils = _import_attr('ui.dtsAppearance.DtsAppearanceFilterAndSortUtils',
                                 'DtsAppearanceSortUtils')
        NoFilterUtils = _import_attr('ui.dtsAppearance.DtsAppearanceFilterAndSortUtils',
                                     'DtsAppearanceNoFilterUtils')
        NoSortUtils = _import_attr('ui.dtsAppearance.DtsAppearanceFilterAndSortUtils',
                                   'DtsAppearanceNoSortUtils')

        filter_props = {
            'parentUIName': ui_name,
            'FilterPanelPath': 'Right/filterAndSortPanel/filterPanel',
            'FilterFirstDisplayItemPath': 'Right/filterAndSortPanel/filterPanel/firstDisplayItem',
            'FilterDisplayItemPath': 'Right/filterAndSortPanel/filterPanel/displayItem',
            'FilterListviewPanelPath': 'Right/filterAndSortPanel/filterPanel/listviewPanel',
            'FilterDataList': gv('filterDataList', []),
        }
        sort_props = {
            'parentUIName': ui_name,
            'SortPanelPath': 'Right/filterAndSortPanel/sortPanel',
            'SortFirstDisplayItemPath': 'Right/filterAndSortPanel/sortPanel/firstDisplayItem',
            'SortDisplayItemPath': 'Right/filterAndSortPanel/sortPanel/displayItem',
            'SortListviewPanelPath': 'Right/filterAndSortPanel/sortPanel/listviewPanel',
            'SortDataList': gv('sortDataList', []),
        }
        no_filter_props = {
            'parentUIName': ui_name,
            'FilterPanelPath': 'Right/filterAndSortPanel/filterPanel',
        }
        no_sort_props = {
            'parentUIName': ui_name,
            'SortPanelPath': 'Right/filterAndSortPanel/sortPanel',
        }

        pattern1_props = {
            'parentUIName': ui_name,
            'SubWidgetInitFunc': gv('itemPanelSubWidgetInitFunc'),
            'AppearanceItemClickedCallback': gv('appearanceItemClickEvent', gv('ItemClickEvent')),
            'TabBtnInitFunc': gv('initTabBtnFunc'),
            'CategorySortDict': gv('categorySortDict', {}),
        }
        if ui_name in ('UIDtsAppearanceCostume', 'UIDtsAppearanceRole'):
            specs = [
                (Misc, {'parentUIName': ui_name}),
                (LeftModel, {'parentUIName': ui_name, 'InVisibleWidgetNameList': ['car_tips']}),
                (Pattern1, pattern1_props),
                (FilterUtils, filter_props),
                (SortUtils, sort_props),
            ]
        elif ui_name == 'UIDtsAppearanceOthers':
            specs = [
                (Misc, {'parentUIName': ui_name}),
                (LeftItemModel, {'parentUIName': ui_name, 'InVisibleWidgetNameList': ['car_tips']}),
                (Pattern1, pattern1_props),
                (FilterUtils, filter_props),
                (SortUtils, sort_props),
            ]
        elif ui_name == 'UIDtsAppearanceWeapon':
            rotate = getattr(RotEnum, 'AROUNG_Y_AXIS', None) if RotEnum is not None else None
            specs = [
                (Misc, {'parentUIName': ui_name}),
                (LeftItemModel, {'parentUIName': ui_name, 'rotateType': rotate,
                                 'InVisibleWidgetNameList': ['car_tips']}),
                (Pattern2, {'parentUIName': ui_name,
                            'ItemWidgetInitFunc': gv('itemWidgetInitFunc'),
                            'AppearanceWidgetInitFunc': gv('appearanceWidgetInitFunc'),
                            'AdItemWidgetInitFunc': gv('adItemWidgetInitFunc'),
                            'ItemSelectedEvent': gv('ItemSelectedEvent'),
                            'AppearanceItemClickedCallback': gv('appearanceItemClickEvent'),
                            'AdItemClickedCallback': gv('adItemClickEvent'),
                            'CategorySortDict': gv('categorySortDict', {}),
                            'TabBtnInitFunc': gv('initTabBtnFunc')}),
                (NoFilterUtils, no_filter_props),
                (NoSortUtils, no_sort_props),
            ]
        elif ui_name == 'UIDtsAppearanceVehicle':
            rotate = getattr(RotEnum, 'AROUNG_Y_AXIS', None) if RotEnum is not None else None
            specs = [
                (Misc, {'parentUIName': ui_name}),
                (LeftItemModel, {'parentUIName': ui_name, 'rotateType': rotate,
                                 'InVisibleWidgetNameList': ['car_tips']}),
                (Pattern2, {'parentUIName': ui_name,
                            'ItemWidgetInitFunc': gv('itemWidgetInitFunc'),
                            'ItemWidgetName': 'itemPanel_car',
                            'AppearanceWidgetInitFunc': gv('appearanceWidgetInitFunc'),
                            'ItemSelectedEvent': gv('ItemSelectedEvent'),
                            'AppearanceItemClickedCallback': gv('appearanceItemClickEvent'),
                            'CategorySortDict': gv('categorySortDict', {}),
                            'TabBtnInitFunc': gv('initTabBtnFunc')}),
                (NoFilterUtils, no_filter_props),
                (NoSortUtils, no_sort_props),
            ]
        elif ui_name == 'UIDtsAppearanceRepertory':
            specs = [
                (RepMisc, {'parentUIName': ui_name}),
                (LeftModel, {'parentUIName': ui_name,
                             'InVisibleWidgetNameList': ['car_tips', 'genderSelection']}),
                (RepRight, {'parentUIName': ui_name,
                            'SubWidgetInitFunc': gv('itemPanelSubWidgetInitFunc'),
                            'AppearanceItemClickedCallback': gv('ItemClickEvent'),
                            'TabBtnInitFunc': gv('initTabBtnFunc'),
                            'CategorySortDict': gv('categorySortDict', {}),
                            'CallbackToRefreshSelect': True}),
                (NoFilterUtils, no_filter_props),
                (NoSortUtils, no_sort_props),
            ]
        elif ui_name == 'UIDtsAppearanceWorkShop':
            tab_info = gv('TabBtnInfoList', None)
            if tab_info is None:
                try:
                    ctrl = __import__('ui.UIDtsAppearanceMainController', fromlist=['WorkShopTabBtnInfoList'])
                    tab_info = getattr(ctrl, 'WorkShopTabBtnInfoList', [])
                except Exception:
                    tab_info = []
            specs = [
                (Remake, {'parentUIName': ui_name}),
                (RightTabs, {'parentUIName': ui_name,
                             'tabPanelListViewPath': 'workShopPanel/tabPanel/tabListView',
                             'clonedTabBtn': 'reuseable/tabBtn',
                             'tabBtnInfoList': tab_info}),
            ]
        else:
            return

        added = []
        for comp_cls, props in specs:
            if _add_go_component(go, comp_cls, props, inst):
                added.append(getattr(comp_cls, '__name__', str(comp_cls)))
        if ui_name == 'UIDtsAppearanceWorkShop':
            try:
                tabs = _go_component(go, 'DtsAppearanceRightTabPanel')
                idx = getattr(tabs, 'panelName2Idx', None)
                if isinstance(idx, dict) and ui_name not in idx:
                    idx[ui_name] = 0
                remake = _go_component(go, 'DtsAppearanceRemake')
                display_init = getattr(remake, 'display_init', None)
                if callable(display_init):
                    display_init()
                    _w("[LOOKS workshop remake display_init]")
            except Exception as e:
                _w("[LOOKS workshop display_init failed: %r]" % e)
        if added:
            _w("[LOOKS components ensured %s: %s]" % (ui_name, added))
    except Exception as e:
        _w("[LOOKS components ensure failed %s: %r]\n%s" %
           (ui_name, e, traceback.format_exc()))


def _dict_update_safe(dst, src):
    try:
        if src is None:
            return dst
        try:
            items = src.iteritems()
        except Exception:
            items = src.items()
        for k, v in items:
            dst[k] = v
    except Exception:
        pass
    return dst


def _looks_items(data):
    try:
        return list(data.iteritems())
    except Exception:
        try:
            return list(data.items())
        except Exception:
            return []


def _looks_leaf_count(value):
    if value is None:
        return 0
    if hasattr(value, 'iteritems') or hasattr(value, 'items'):
        total = 0
        for _key, child in _looks_items(value):
            total += _looks_leaf_count(child)
        return total
    if isinstance(value, (list, tuple, set)):
        total = 0
        for child in value:
            total += _looks_leaf_count(child)
        return total
    aid = _looks_int(value, None)
    if aid is None:
        return 0
    typ = _dts_prop_type_value(aid)
    return 1 if ('AppearanceType' in str(typ) or
                 'ApperanceType' in str(typ)) else 0


def _looks_count_data(data):
    cats = 0
    items = 0
    try:
        keys = data.keys()
        cats = len(keys)
        items = len(_looks_collect_leaf_ids(data))
        if not items:
            numeric = _looks_collect_numeric_leaf_ids(data)
            allowed = set()
            for kind in ('costume', 'weapon', 'vehicle', 'others'):
                try:
                    allowed.update(_looks_old_catalog_ids(kind))
                except Exception:
                    pass
            if allowed:
                items = len([aid for aid in numeric if aid in allowed])
    except Exception:
        pass
    return cats, items


def _looks_player():
    try:
        import BigWorld
        return BigWorld.player()
    except Exception:
        return None


def _looks_int(value, default=None):
    try:
        return int(value)
    except Exception:
        return default


def _looks_old_rows(kind):
    spec = _LOOKS_OLD_DTS_TABLES.get(kind)
    if spec:
        cache_name, path = spec
        return _exec_data_table(path, _dts_hall_prop_row, cache_name, 'LOOKS old')
    return {}


def _looks_old_catalog_ids(kind):
    cache_name = '_cc_old_%s_ids' % kind
    try:
        cached = getattr(_looks_old_catalog_ids, cache_name, None)
        if cached is not None and len(cached) > 0:
            return cached
    except Exception:
        pass
    ids = set()
    for key, _row in _looks_items(_looks_old_rows(kind)):
        pid = _looks_int(key, None)
        if pid is not None:
            ids.add(pid)
    try:
        setattr(_looks_old_catalog_ids, cache_name, ids)
    except Exception:
        pass
    return ids


def _looks_id_allowed(appearance_id, kind):
    return True


def _looks_sort_appearance_ids(ids):
    ids = _looks_unique_append([], ids)
    try:
        du = __import__('dts_appearance_utils')
        cmp_fn = getattr(du, 'cmpAppearance', None)
        if callable(cmp_fn):
            try:
                return sorted(ids, cmp=cmp_fn, reverse=True)
            except TypeError:
                try:
                    import functools
                    return sorted(ids, key=functools.cmp_to_key(cmp_fn),
                                  reverse=True)
                except Exception:
                    pass
    except Exception:
        pass
    try:
        return sorted(ids, key=lambda aid: _dts_prop_sort_tuple(aid, 0))
    except Exception:
        return ids


def _looks_old_pattern1_data(kind, body_add_val=100):
    data = {}
    for prop_id, row in _looks_items(_looks_old_rows(kind)):
        aid = _looks_int(prop_id, None)
        if aid is None:
            continue
        body = _dts_row_body(row)
        prop_type = _obj_value(body, ('PROP_TYPE', 'propType'), None)
        typ = _obj_value(prop_type, ('type',), '') or ''
        value = _obj_value(prop_type, ('value', 'VALUE'), prop_type)
        category = _obj_value(value, ('CATEGORY', 'category'), None)
        if kind == 'costume':
            if typ in ('WearableApperanceType', 'WearableAppearanceType'):
                if category is None:
                    category = 1
            elif typ == 'BobyAppearanceType':
                if category is None:
                    category = 1
                try:
                    category = category + body_add_val
                except Exception:
                    category = 'BODY_%r' % (category,)
            elif typ == 'DecorationAppearanceType':
                if category is None:
                    category = 11
            else:
                continue
        elif kind == 'others':
            if typ != 'BattleGroundPropAppearanceType':
                continue
            if category is None:
                category = 1
        if category is None:
            continue
        data.setdefault(category, []).append(aid)
    for key, ids in list(_looks_items(data)):
        data[key] = _looks_sort_appearance_ids(ids)
    return data


def _looks_old_pattern2_data(kind):
    data = {}
    rows = _looks_old_rows(kind)
    for aid, r in _looks_items(rows):
        pid = _looks_int(aid, None)
        if pid is None: continue
        body = _dts_row_body(r)
        pt = _obj_value(body, ('PROP_TYPE', 'propType'), None)
        val = _obj_value(pt, ('value', 'VALUE'), pt)
        if kind == 'weapon':
            gun_id = _obj_value(val, ('BATTLE_GROUND_PROP_ID', 'PROP_ITEM_ID', 'gun_id'), 1010)
            cat = 1
            data.setdefault(cat, {}).setdefault(int(gun_id), []).append(pid)
        elif kind == 'vehicle':
            land_id = _obj_value(val, ('LAND_VEHICLE_ID', 'VEHICLE_ID'), 25000)
            cat = 1 if land_id in (25000, 31002) else 2
            data.setdefault(cat, {}).setdefault(int(land_id), []).append(pid)
    for cat in list(data.keys()):
        for item_id, ids in list(data[cat].items()):
            data[cat][item_id] = _looks_sort_appearance_ids(ids)
    return data


def _looks_collect_allowed_leaf_ids(value, kind=None):
    allowed = _looks_old_catalog_ids(kind) if kind else None
    source = (_looks_collect_numeric_leaf_ids(value)
              if allowed is not None else _looks_collect_leaf_ids(value))
    out = []
    for aid in source:
        if allowed is not None and aid not in allowed:
            continue
        out.append(aid)
    return _looks_unique_append([], out)


def _looks_filter_pattern1_data(data, kind):
    out = {}
    allowed = _looks_old_catalog_ids(kind) if kind else None
    for category, ids in _looks_items(data):
        seq = []
        for aid in _looks_collect_allowed_leaf_ids(ids, kind):
            if allowed is not None and aid not in allowed:
                continue
            seq.append(aid)
        if seq:
            out[category] = _looks_sort_appearance_ids(seq)
    return out


def _looks_filter_pattern2_data(data, kind):
    out = {}
    allowed = _looks_old_catalog_ids(kind) if kind else None
    for category, bucket in _looks_items(data):
        if hasattr(bucket, 'iteritems') or hasattr(bucket, 'items'):
            new_bucket = {}
            for item_id, ids in _looks_items(bucket):
                seq = []
                for aid in _looks_collect_allowed_leaf_ids(ids, kind):
                    if allowed is not None and aid not in allowed:
                        continue
                    seq.append(aid)
                if seq:
                    new_bucket[item_id] = _looks_sort_appearance_ids(seq)
            if new_bucket:
                out[category] = new_bucket
        else:
            seq = []
            for aid in _looks_collect_allowed_leaf_ids(bucket, kind):
                if allowed is not None and aid not in allowed:
                    continue
                seq.append(aid)
            if seq:
                out[category] = _looks_sort_appearance_ids(seq)
    return out


def _looks_call_with_owned_catalog(fn, *args, **kwargs):
    """Run the shipped availability builder while the offline player reports ownership.

    The original builders still decide category grouping, whitelist membership and sort
    order. This only replaces the missing account-server inventory signal that otherwise
    makes the offline wardrobe look incomplete.
    """
    allowed_ids = kwargs.pop('_allowed_ids', None)
    if allowed_ids is not None:
        try:
            allowed_ids = set([_looks_int(v, v) for v in allowed_ids])
        except Exception:
            allowed_ids = None
    player = _looks_player()
    restore = []

    def _set_temp(obj, attr, value):
        if obj is None:
            return
        try:
            old = getattr(obj, attr, _MISSING)
            setattr(obj, attr, value)
            restore.append((obj, attr, old))
        except Exception:
            pass

    def _owned(*_a, **_k):
        if allowed_ids is not None:
            aid = _looks_int(_a[0], None) if _a else None
            return 1 if aid in allowed_ids else 0
        return 1

    try:
        pkg = getattr(player, 'dtsAppearancePackage', None) if player is not None else None
        for attr in ('getItemCnt', 'getPermanentItemCnt'):
            _set_temp(pkg, attr, _owned)
        for attr in ('getDtsAppearanceCnt', 'getDtsAppearanceItemCnt',
                     'getPermanentDtsAppearanceItemCnt',
                     'getDtsAppearanceItemCntWithTimeLimit'):
            _set_temp(player, attr, _owned)
        return fn(*args, **kwargs)
    finally:
        for obj, attr, old in reversed(restore):
            try:
                if old is _MISSING:
                    delattr(obj, attr)
                else:
                    setattr(obj, attr, old)
            except Exception:
                pass


_LOOKS_VEHICLE_PATTERN2_FALLBACK = (
    (25000, (140001, 140002, 140003, 140004, 140006, 140007, 140008, 140009),
     ('LAND_CAR', 'CAR'), 1),
    (25010, (140201, 140202, 140203, 140204, 140205),
     ('LAND_MOTOR', 'LAND_BIKE', 'MOTOR', 'BIKE'), 2),
    (31002, (140401, 140402), ('LAND_CAR', 'CAR'), 1),
    (31003, (140501,), ('LAND_MOTOR', 'LAND_BIKE', 'MOTOR', 'BIKE'), 2),
)


def _looks_sequence(value):
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    try:
        return list(value)
    except Exception:
        return [value]


def _looks_unique_append(seq, values):
    result = []
    seen = set()
    for value in _looks_sequence(seq) + list(values):
        try:
            if value in seen:
                continue
            seen.add(value)
        except Exception:
            pass
        result.append(value)
    return result


def _looks_collect_leaf_ids(value):
    out = []
    for aid in _looks_collect_numeric_leaf_ids(value):
        typ = _dts_prop_type_value(aid)
        try:
            typ_s = str(typ)
        except Exception:
            typ_s = ''
        if 'AppearanceType' in typ_s or 'ApperanceType' in typ_s:
            out.append(aid)
    return _looks_unique_append([], out)


def _looks_collect_numeric_leaf_ids(value):
    out = []

    def _walk(item):
        if item is None:
            return
        if hasattr(item, 'iteritems') or hasattr(item, 'items'):
            for _key, child in _looks_items(item):
                _walk(child)
            return
        if isinstance(item, (list, tuple, set)):
            for child in item:
                _walk(child)
            return
        aid = _looks_int(item, None)
        if aid is not None:
            out.append(aid)

    _walk(value)
    return _looks_unique_append([], out)


def _looks_extend_player_list(player, attr, ids):
    if player is None or not ids:
        return
    try:
        cur = getattr(player, attr, [])
        setattr(player, attr, _looks_unique_append(cur, ids))
    except Exception:
        pass


def _looks_extend_package_owned(player, ids):
    if player is None or not ids:
        return
    try:
        pkg = getattr(player, 'dtsAppearancePackage', None)
    except Exception:
        pkg = None
    if pkg is None:
        return
    existing = []
    existing.extend(_looks_sequence(getattr(pkg, '_owned_ids', [])))
    for getter_name in ('getAllItems', 'getItemList', 'getItems'):
        try:
            getter = getattr(pkg, getter_name, None)
            if callable(getter):
                for entry in getter() or []:
                    pid = _prop_id_from_entry(entry)
                    if pid is not None:
                        existing.append(pid)
        except Exception:
            pass
    try:
        for entry in getattr(pkg, 'itemList', []) or []:
            pid = _prop_id_from_entry(entry)
            if pid is not None:
                existing.append(pid)
    except Exception:
            pass
    merged = []
    for value in _looks_unique_append(existing, ids):
        pid = _looks_int(value, None)
        if pid is not None:
            merged.append(pid)
    merged = _looks_unique_append([], merged)
    try:
        set_owned = getattr(pkg, 'set_owned_ids', None)
        if callable(set_owned):
            set_owned(merged)
            return
    except Exception:
        pass
    try:
        pkg._owned_ids = set(merged)
    except Exception:
        pass


def _looks_seed_catalog_lists(ui_name, data):
    player = _looks_player()
    kind = {'UIDtsAppearanceWeapon': 'weapon',
            'UIDtsAppearanceVehicle': 'vehicle',
            'UIDtsAppearanceOthers': 'others',
            'UIDtsAppearanceRole': 'costume',
            'UIDtsAppearanceCostume': 'costume'}.get(ui_name)
    ids = (_looks_collect_allowed_leaf_ids(data, kind)
           if kind else _looks_collect_leaf_ids(data))
    if player is None or not ids:
        return
    typed = {}
    for aid in ids:
        typ = _dts_prop_type_value(aid)
        typed.setdefault(typ, []).append(aid)
    _looks_extend_package_owned(player, ids)
    if ui_name == 'UIDtsAppearanceWeapon':
        _looks_extend_player_list(player, 'dtsWeaponAppearanceList',
                                  typed.get('WeaponAppearanceType', []) or ids)
    elif ui_name == 'UIDtsAppearanceVehicle':
        _looks_extend_player_list(player, 'dtsVehicleAppearanceList',
                                  typed.get('VehicleAppearanceType', []) or ids)
    elif ui_name == 'UIDtsAppearanceOthers':
        _looks_extend_player_list(player, 'dtsBattlegroundPropAppearanceList',
                                  typed.get('BattleGroundPropAppearanceType', []) or ids)
    elif ui_name == 'UIDtsAppearanceRole':
        _looks_extend_player_list(player, 'dtsBodyAppearanceList',
                                  typed.get('BobyAppearanceType', []) or ids)
    elif ui_name == 'UIDtsAppearanceCostume':
        body = typed.get('BobyAppearanceType', [])
        wearable = []
        for typ in ('WearableApperanceType', 'WearableAppearanceType',
                    'DecorationAppearanceType'):
            wearable.extend(typed.get(typ, []))
        if not body and not wearable:
            body = [aid for aid in ids if aid in _looks_old_catalog_ids('costume')
                    and _dts_prop_type_value(aid) == 'BobyAppearanceType']
            wearable = [aid for aid in ids if aid not in body]
        _looks_extend_player_list(player, 'dtsBodyAppearanceList', body)
        _looks_extend_player_list(player, 'dtsWearableAppearanceList', wearable)


def _looks_mapping_values(mapping):
    values = []
    try:
        keys = list(mapping.keys())
        try:
            keys = sorted(keys)
        except Exception:
            pass
        for key in keys:
            value = mapping.get(key)
            if value:
                values.append(value)
    except Exception:
        pass
    return _looks_unique_append([], values)


def _looks_show_ids(player):
    values = []
    for attr in ('dtsShowWeaponAppearanceList', 'dtsShowVehicleAppearanceList',
                 'dtsShowWearableAppearanceList', 'dtsShowBodyAppearanceList',
                 'dtsShowDyeingAppearanceList',
                 'dtsShowBattlegroundPropAppearanceList',
                 'dtsShowTagAppearanceList'):
        values.extend(_looks_collect_numeric_leaf_ids(getattr(player, attr, [])))
    return set(values)


def _looks_weapon_show_id(player, gun_id):
    gun = _looks_int(gun_id, gun_id)
    try:
        value = getattr(player, '_cc_show_weapon_by_gun', {}).get(gun, 0)
        if value:
            return value
    except Exception:
        pass
    try:
        du = __import__('dts_appearance_utils')
        gun_fn = getattr(du, 'getDtsWeaponAppearanceGunID', None)
        if callable(gun_fn):
            for aid in _looks_sequence(getattr(player, 'dtsShowWeaponAppearanceList', [])):
                try:
                    if _looks_int(gun_fn(aid), None) == _looks_int(gun, None):
                        return aid
                except Exception:
                    pass
    except Exception:
        pass
    return 0


def _looks_vehicle_show_id(player, land_vehicle_id):
    land = _looks_int(land_vehicle_id, land_vehicle_id)
    try:
        value = getattr(player, '_cc_show_vehicle_by_land', {}).get(land, 0)
        if value:
            return value
    except Exception:
        pass
    vehicle_id = None
    try:
        import properties
        row = properties.getLandVehicleData(land)
        vehicle_id = getattr(row, 'vehicle_id', None)
    except Exception:
        pass
    try:
        du = __import__('dts_appearance_utils')
        land_fn = getattr(du, 'getVehicleAppearanceLandVehicleID', None)
        vehicle_fn = getattr(du, 'getVehicleAppearanceVehicleID', None)
        for aid in _looks_sequence(getattr(player, 'dtsShowVehicleAppearanceList', [])):
            try:
                if callable(land_fn) and _looks_int(land_fn(aid), None) == _looks_int(land, None):
                    return aid
            except Exception:
                pass
            try:
                if vehicle_id is not None and callable(vehicle_fn):
                    if _looks_int(vehicle_fn(aid), None) == _looks_int(vehicle_id, None):
                        return aid
            except Exception:
                pass
    except Exception:
        pass
    return 0


def _looks_install_show_accessors(player):
    if player is None or getattr(player, '_cc_looks_show_accessors_installed', False):
        return
    for name in ('getDtsAppearanceChecked', 'isAppearanceEquiped', 'isAppearanceShow',
                 'getShowWeaponAppearanceIDByGunID',
                 'getShowVehicleAppearanceIDByLandVehicleID'):
        try:
            setattr(player, '_cc_orig_' + name, getattr(player, name, None))
        except Exception:
            pass

    def getShowWeaponAppearanceIDByGunID(gun_id, *a, **k):
        return _looks_weapon_show_id(player, gun_id)

    def getShowVehicleAppearanceIDByLandVehicleID(land_vehicle_id, *a, **k):
        return _looks_vehicle_show_id(player, land_vehicle_id)

    def getDtsAppearanceChecked(appearance_id=None, *a, **k):
        aid = _looks_int(appearance_id, appearance_id)
        if aid in _looks_show_ids(player):
            return True
        old = getattr(player, '_cc_orig_getDtsAppearanceChecked', None)
        if callable(old):
            try:
                return old(appearance_id, *a, **k)
            except Exception:
                pass
        return False

    def isAppearanceEquiped(appearance_id=None, *a, **k):
        aid = _looks_int(appearance_id, appearance_id)
        if aid in _looks_show_ids(player):
            return True
        old = getattr(player, '_cc_orig_isAppearanceEquiped', None)
        if callable(old):
            try:
                return old(appearance_id, *a, **k)
            except Exception:
                pass
        return False

    def isAppearanceShow(appearance_id=None, *a, **k):
        aid = _looks_int(appearance_id, appearance_id)
        typ = _dts_prop_type_value(aid)
        if typ == 'WeaponAppearanceType':
            return aid in set(_looks_collect_numeric_leaf_ids(
                getattr(player, 'dtsShowWeaponAppearanceList', [])))
        if typ == 'VehicleAppearanceType':
            return aid in set(_looks_collect_numeric_leaf_ids(
                getattr(player, 'dtsShowVehicleAppearanceList', [])))
        if aid in _looks_show_ids(player):
            return True
        old = getattr(player, '_cc_orig_isAppearanceShow', None)
        if callable(old):
            try:
                return old(appearance_id, *a, **k)
            except Exception:
                pass
        return False

    try:
        player.getShowWeaponAppearanceIDByGunID = getShowWeaponAppearanceIDByGunID
        player.getShowVehicleAppearanceIDByLandVehicleID = getShowVehicleAppearanceIDByLandVehicleID
        player.getDtsAppearanceChecked = getDtsAppearanceChecked
        player.isAppearanceEquiped = isAppearanceEquiped
        player.isAppearanceShow = isAppearanceShow
        player._cc_looks_show_accessors_installed = True
    except Exception:
        pass


def _looks_notify_show_state(player, ui_name):
    if player is None:
        return
    if ui_name == 'UIDtsAppearanceWeapon':
        msg = 'onUpdateDtsShowWeaponAppearanceList'
        payload = list(getattr(player, 'dtsShowWeaponAppearanceList', []))
    elif ui_name == 'UIDtsAppearanceVehicle':
        msg = 'onUpdateDtsShowVehicleAppearanceList'
        payload = list(getattr(player, 'dtsShowVehicleAppearanceList', []))
    else:
        return
    inst = None
    try:
        import Globals
        mgr = getattr(Globals, 'uiMgr', None)
        inst = getattr(mgr, ui_name, None) if mgr is not None else None
    except Exception:
        inst = None
    if inst is None:
        return
    for target in (inst, getattr(inst, 'gameObject', None)):
        if target is None:
            continue
        sm = getattr(target, 'SendMessage', None)
        if callable(sm):
            try:
                sm(msg, payload)
            except TypeError:
                try:
                    sm(msg)
                except Exception:
                    pass
            except Exception:
                pass
    fn = getattr(inst, msg, None)
    if callable(fn):
        try:
            fn(payload)
        except TypeError:
            try:
                fn()
            except Exception:
                pass
        except Exception:
            pass
    comp = _go_component(getattr(inst, 'gameObject', None), 'DtsAppearanceRightPanelPattern2')
    if _component_alive(comp):
        for method in ('_refreshCurrentAppearanceList', '_refreshWidgetVisible'):
            try:
                refresh = getattr(comp, method, None)
                if callable(refresh):
                    refresh()
            except Exception:
                pass


def _looks_sync_show_lists(player):
    try:
        player.dtsShowWeaponAppearanceList = _looks_mapping_values(
            getattr(player, '_cc_show_weapon_by_gun', {}) or {})
    except Exception:
        pass
    try:
        player.dtsShowVehicleAppearanceList = _looks_mapping_values(
            getattr(player, '_cc_show_vehicle_by_land', {}) or {})
    except Exception:
        pass


def _looks_weapon_group_for_appearance(player, appearance_id):
    aid = _looks_int(appearance_id, appearance_id)
    try:
        value = getattr(player, '_cc_weapon_appearance_to_gun', {}).get(aid, None)
        if value is not None:
            return value
    except Exception:
        pass
    try:
        du = __import__('dts_appearance_utils')
        fn = getattr(du, 'getDtsWeaponAppearanceGunID', None)
        if callable(fn):
            return _looks_int(fn(aid), None)
    except Exception:
        pass
    return None


def _looks_vehicle_group_for_appearance(player, appearance_id):
    aid = _looks_int(appearance_id, appearance_id)
    try:
        value = getattr(player, '_cc_vehicle_appearance_to_land', {}).get(aid, None)
        if value is not None:
            return value
    except Exception:
        pass
    try:
        du = __import__('dts_appearance_utils')
        fn = getattr(du, 'getVehicleAppearanceLandVehicleID', None)
        if callable(fn):
            return _looks_int(fn(aid), None)
    except Exception:
        pass
    return None


def _looks_select_appearance(player, appearance_id, remove=False):
    aid = _looks_int(appearance_id, None)
    if player is None or aid is None:
        return False
    typ = _dts_prop_type_value(aid)
    if typ == 'WeaponAppearanceType':
        gun = _looks_weapon_group_for_appearance(player, aid)
        if gun is None:
            return False
        mapping = dict(getattr(player, '_cc_show_weapon_by_gun', {}) or {})
        if remove:
            if mapping.get(gun) == aid:
                try:
                    del mapping[gun]
                except Exception:
                    pass
        else:
            mapping[gun] = aid
            _looks_extend_player_list(player, 'dtsWeaponAppearanceList', [aid])
            _looks_extend_package_owned(player, [aid])
        player._cc_show_weapon_by_gun = mapping
        _looks_sync_show_lists(player)
        _looks_notify_show_state(player, 'UIDtsAppearanceWeapon')
        return True
    if typ == 'VehicleAppearanceType':
        land = _looks_vehicle_group_for_appearance(player, aid)
        if land is None:
            return False
        mapping = dict(getattr(player, '_cc_show_vehicle_by_land', {}) or {})
        if remove:
            if mapping.get(land) == aid:
                try:
                    del mapping[land]
                except Exception:
                    pass
        else:
            mapping[land] = aid
            _looks_extend_player_list(player, 'dtsVehicleAppearanceList', [aid])
            _looks_extend_package_owned(player, [aid])
        player._cc_show_vehicle_by_land = mapping
        _looks_sync_show_lists(player)
        _looks_notify_show_state(player, 'UIDtsAppearanceVehicle')
        return True
    return False


def _looks_install_base_rpc_hooks(player):
    if player is None:
        return
    try:
        base = getattr(player, 'base', None)
    except Exception:
        base = None
    if base is None or getattr(base, '_cc_looks_rpc_hooks_installed', False):
        return

    def _hook(name, remove):
        try:
            old = getattr(base, name, None)
        except Exception:
            old = None

        def _rpc(appearance_id=None, *a, **k):
            try:
                _looks_select_appearance(player, appearance_id, remove=remove)
            except Exception as e:
                _w("[LOOKS %s state hook failed: %r]" % (name, e))
            if callable(old):
                try:
                    return old(appearance_id, *a, **k)
                except Exception:
                    return None
            return None

        try:
            setattr(base, name, _rpc)
        except Exception:
            pass

    for rpc_name, remove in (('equipAppearance', False), ('tryOnAppearance', False),
                             ('unloadAppearance', True), ('tryOffAppearance', True)):
        _hook(rpc_name, remove)
    try:
        base._cc_looks_rpc_hooks_installed = True
    except Exception:
        pass


def _looks_seed_pattern2_show_state(ui_name, data):
    player = _looks_player()
    if player is None:
        return
    _looks_install_show_accessors(player)
    _looks_install_base_rpc_hooks(player)
    _looks_seed_catalog_lists(ui_name, data)

    def _group_pattern2_ids(kind, resolve_group):
        grouped = {}

        def _add(group_hint, value):
            for aid in _looks_collect_allowed_leaf_ids(value, kind):
                try:
                    group = resolve_group(aid)
                except Exception:
                    group = None
                if group is None:
                    group = _looks_int(group_hint, None)
                if group is None:
                    continue
                grouped[group] = _looks_unique_append(grouped.get(group, []),
                                                       [aid])

        for _category, bucket in _looks_items(data):
            if hasattr(bucket, 'iteritems') or hasattr(bucket, 'items'):
                for group_hint, ids in _looks_items(bucket):
                    _add(group_hint, ids)
            else:
                _add(None, bucket)
        return grouped

    if ui_name == 'UIDtsAppearanceWeapon':
        mapping = dict(getattr(player, '_cc_show_weapon_by_gun', {}) or {})
        reverse = dict(getattr(player, '_cc_weapon_appearance_to_gun', {}) or {})
        groups = 0
        grouped = _group_pattern2_ids(
            'weapon',
            lambda aid: _looks_weapon_group_for_appearance(player, aid))
        for gun, seq in _looks_items(grouped):
            for aid in seq:
                reverse[aid] = gun
            if not mapping.get(gun) or mapping.get(gun) not in seq:
                mapping[gun] = seq[0]
            groups += 1
        player._cc_show_weapon_by_gun = mapping
        player._cc_weapon_appearance_to_gun = reverse
        _looks_sync_show_lists(player)
        _w("[LOOKS weapon show state groups=%s selected=%s]" %
           (groups, len(getattr(player, 'dtsShowWeaponAppearanceList', []) or [])))
    elif ui_name == 'UIDtsAppearanceVehicle':
        mapping = dict(getattr(player, '_cc_show_vehicle_by_land', {}) or {})
        reverse = dict(getattr(player, '_cc_vehicle_appearance_to_land', {}) or {})
        groups = 0
        grouped = _group_pattern2_ids(
            'vehicle',
            lambda aid: _looks_vehicle_group_for_appearance(player, aid))
        for land, seq in _looks_items(grouped):
            for aid in seq:
                reverse[aid] = land
            if not mapping.get(land) or mapping.get(land) not in seq:
                mapping[land] = seq[0]
            groups += 1
        player._cc_show_vehicle_by_land = mapping
        player._cc_vehicle_appearance_to_land = reverse
        _looks_sync_show_lists(player)
        _w("[LOOKS vehicle show state groups=%s selected=%s]" %
           (groups, len(getattr(player, 'dtsShowVehicleAppearanceList', []) or [])))


def _looks_vehicle_enum(names, fallback):
    try:
        ui_mod = __import__('ui.UIDtsAppearanceVehicle', fromlist=['VehicleTypeEnum'])
        enum = getattr(ui_mod, 'VehicleTypeEnum', None)
        for name in names:
            for owner in (enum, ui_mod):
                if owner is None:
                    continue
                try:
                    value = getattr(owner, name, None)
                    if value is not None:
                        return value
                except Exception:
                    pass
    except Exception:
        pass
    return fallback


def _looks_find_vehicle_category(data, base_id, appearance_ids):
    try:
        iterator = data.iteritems()
    except Exception:
        try:
            iterator = data.items()
        except Exception:
            iterator = ()
    for category, bucket in iterator:
        try:
            if hasattr(bucket, 'get') and bucket.get(base_id, None) is not None:
                return category
        except Exception:
            pass
        try:
            if hasattr(bucket, 'itervalues'):
                values = bucket.itervalues()
            elif hasattr(bucket, 'values'):
                values = bucket.values()
            else:
                values = ()
            for value in values:
                present = _looks_sequence(value)
                for appearance_id in appearance_ids:
                    if appearance_id in present:
                        return category
        except Exception:
            pass
    return None


def _looks_pattern2_shape_is_nested(data):
    try:
        values = data.values()
    except Exception:
        return True
    for value in values:
        if hasattr(value, 'get') or hasattr(value, 'items') or hasattr(value, 'iteritems'):
            return True
    return not bool(values)


def _merge_vehicle_pattern2_fallback(data):
    """Fill the documented local vehicle skins when the helper returns partial rows.
    Pattern2 is category -> base vehicle -> appearance IDs; old data docs list four
    base vehicles and sixteen skins in data_dts_hall_prop_3."""
    if not _looks_pattern2_shape_is_nested(data):
        return data
    groups_added = 0
    ids_added = 0
    for base_id, appearance_ids, enum_names, fallback in _LOOKS_VEHICLE_PATTERN2_FALLBACK:
        category = _looks_find_vehicle_category(data, base_id, appearance_ids)
        if category is None:
            category = _looks_vehicle_enum(enum_names, fallback)
        try:
            bucket = data.get(category, None)
        except Exception:
            bucket = None
        if not hasattr(bucket, 'get'):
            bucket = {}
            try:
                data[category] = bucket
            except Exception:
                continue
        try:
            before = len(_looks_sequence(bucket.get(base_id, [])))
            bucket[base_id] = _looks_unique_append(bucket.get(base_id, []), appearance_ids)
            after = len(_looks_sequence(bucket.get(base_id, [])))
            if before == 0 and after:
                groups_added += 1
            if after > before:
                ids_added += after - before
        except Exception as e:
            _w("[LOOKS vehicle fallback group %s skipped: %r]" % (base_id, e))
    if groups_added or ids_added:
        _w("[LOOKS vehicle fallback merged groups=%s ids=%s]" %
           (groups_added, ids_added))
    return data


def _call_component_method(comp, method_name, tag, *args):
    if not _component_alive(comp):
        return False
    try:
        fn = getattr(comp, method_name, None)
    except Exception:
        fn = None
    if not callable(fn):
        return False
    try:
        fn(*args)
        return True
    except TypeError as e:
        if args:
            try:
                fn()
                return True
            except Exception as ee:
                _w("[LOOKS direct %s.%s failed: %r / %r]" %
                   (tag, method_name, e, ee))
                return False
        _w("[LOOKS direct %s.%s failed: %r]" % (tag, method_name, e))
        return False
    except Exception as e:
        _w("[LOOKS direct %s.%s failed: %r]" % (tag, method_name, e))
        return False


def _looks_costume_data(ui_name):
    data = {}
    try:
        du = __import__('dts_appearance_utils')
        if ui_name == 'UIDtsAppearanceRole':
            fn = getattr(du, 'getAvailableBobyAppearanceIDs', None)
            if callable(fn):
                _dict_update_safe(data, _looks_call_with_owned_catalog(
                    fn, _allowed_ids=_looks_old_catalog_ids('costume')))
            data = _looks_filter_pattern1_data(data, 'costume')
            if not data:
                data = _looks_old_pattern1_data('costume')
            _looks_seed_catalog_lists(ui_name, data)
            return data
        if ui_name in ('UIDtsAppearanceCostume', 'UIDtsAppearanceOthers'):
            if ui_name == 'UIDtsAppearanceOthers':
                fn = getattr(du, 'getAvailableBattlegroundPropAppearanceIDs', None)
                if callable(fn):
                    _dict_update_safe(data, _looks_call_with_owned_catalog(
                        fn, _allowed_ids=_looks_old_catalog_ids('others')))
                data = _looks_filter_pattern1_data(data, 'others')
                if not data:
                    data = _looks_old_pattern1_data('others')
                _looks_seed_catalog_lists(ui_name, data)
                return data
            fn = getattr(du, 'getAvailableWearableAppearanceIDs', None)
            if callable(fn):
                _dict_update_safe(data, _looks_call_with_owned_catalog(
                    fn, _allowed_ids=_looks_old_catalog_ids('costume')))
            body_fn = getattr(du, 'getAvailableBobyAppearanceIDs', None)
            if callable(body_fn):
                body = _looks_call_with_owned_catalog(
                    body_fn, _allowed_ids=_looks_old_catalog_ids('costume')) or {}
                try:
                    ui_mod = __import__('ui.%s' % ui_name, fromlist=['BODY_ADD_VAL'])
                    add_val = getattr(ui_mod, 'BODY_ADD_VAL', 100)
                except Exception:
                    add_val = 100
                for key, val in _looks_items(body):
                    try:
                        body_key = key + add_val
                    except Exception:
                        body_key = 'BODY_%r' % (key,)
                    try:
                        data[body_key] = val
                    except Exception:
                        data[key] = val
            data = _looks_filter_pattern1_data(data, 'costume')
            if not data:
                try:
                    ui_mod = __import__('ui.%s' % ui_name, fromlist=['BODY_ADD_VAL'])
                    add_val = getattr(ui_mod, 'BODY_ADD_VAL', 100)
                except Exception:
                    add_val = 100
                data = _looks_old_pattern1_data('costume', add_val)
            _looks_seed_catalog_lists(ui_name, data)
    except Exception as e:
        _w("[LOOKS %s data build failed: %r]" % (ui_name, e))
    return data


def _looks_pattern2_data(ui_name):
    data = {}
    try:
        du = __import__('dts_appearance_utils')
        if ui_name == 'UIDtsAppearanceWeapon':
            fn = getattr(du, 'getAvailableWeaponAppearanceIDs', None)
            if callable(fn):
                _dict_update_safe(data, _looks_call_with_owned_catalog(
                    fn, _allowed_ids=_looks_old_catalog_ids('weapon')))
            data = _looks_filter_pattern2_data(data, 'weapon')
            if not data:
                data = _looks_old_pattern2_data('weapon')
            try:
                rec = __import__('dts_appearance_recommand_utils')
                rec_fn = getattr(rec, 'getAvailWeaponAppearanceIDsRecommand', None)
                add_data = (_looks_call_with_owned_catalog(
                    rec_fn, _allowed_ids=_looks_old_catalog_ids('weapon'))
                            if callable(rec_fn) else None)
                ui_mod = __import__('ui.UIDtsAppearanceWeapon', fromlist=['WeaponTypeEnum'])
                enum = getattr(ui_mod, 'WeaponTypeEnum', None)
                rec_key = getattr(enum, 'WEAPON_RECOMMAND', None)
                if rec_key is None:
                    rec_key = getattr(ui_mod, 'WEAPON_RECOMMAND', None)
                if rec_key is not None and add_data is not None:
                    rec_ids = _looks_collect_allowed_leaf_ids(add_data, 'weapon')
                    if rec_ids:
                        data[rec_key] = _looks_sort_appearance_ids(rec_ids)
            except Exception as e:
                _w("[LOOKS weapon recommend data skipped: %r]" % e)
            _looks_seed_pattern2_show_state(ui_name, data)
        elif ui_name == 'UIDtsAppearanceVehicle':
            fn = getattr(du, 'getAvailableVehicleAppearanceIDs', None)
            if callable(fn):
                _dict_update_safe(data, _looks_call_with_owned_catalog(
                    fn, _allowed_ids=_looks_old_catalog_ids('vehicle')))
            data = _looks_filter_pattern2_data(data, 'vehicle')
            _merge_vehicle_pattern2_fallback(data)
            data = _looks_filter_pattern2_data(data, 'vehicle')
            if not data:
                data = _looks_old_pattern2_data('vehicle')
            _looks_seed_pattern2_show_state(ui_name, data)
    except Exception as e:
        _w("[LOOKS %s data build failed: %r]" % (ui_name, e))
    return data


def _looks_hall_scene():
    try:
        import BigWorld
        player = BigWorld.player()
        return getattr(player, 'hallScene', None)
    except Exception:
        return None


def _looks_call_hall(hall, method_name, *args):
    if hall is None:
        return False
    try:
        fn = getattr(hall, method_name, None)
    except Exception:
        fn = None
    if not callable(fn):
        return False
    try:
        fn(*args)
        return True
    except Exception as e:
        _w("[LOOKS hall %s%r failed: %r]" % (method_name, args, e))
        return False


def _set_lobby_scene_character_visible(visible, reason):
    try:
        import Globals as _g
        try: import world as _W
        except Exception: _W = None
        sc = getattr(_g, 'loginScene', None)
        if sc is None and _W is not None:
            try: sc = _W.get_active_scene()
            except Exception: sc = None
        getter = getattr(sc, 'get_models', None) if sc is not None else None
        models = list(getter() or []) if callable(getter) else []
        count = 0
        for model in models:
            if not _is_lobby_character_model(model):
                continue
            try:
                sv = getattr(model, 'setVisible', None)
                if callable(sv):
                    sv(bool(visible))
                else:
                    model.visible = bool(visible)
            except Exception:
                try:
                    model.visible = bool(visible)
                except Exception:
                    continue
            count += 1
        if count:
            _w("[LOOKS lobby scene character visible=%s count=%s reason=%s]" %
               (visible, count, reason))
    except Exception as e:
        _w("[LOOKS lobby scene character visibility failed: %r]" % e)


def _live_uimain_instance():
    try:
        import Globals as _g
        mgr = getattr(_g, 'uiMgr', None)
        inst = getattr(mgr, 'UIMain', None)
        if inst is not None:
            return inst
        for attr in dir(mgr):
            try:
                value = getattr(mgr, attr, None)
            except Exception:
                continue
            if not hasattr(value, 'items'):
                continue
            try:
                for _key, candidate in value.items():
                    if getattr(getattr(candidate, '__class__', None), '__name__', '') == 'UIMain':
                        return candidate
            except Exception:
                pass
    except Exception:
        pass
    return None


def _set_uimain_visible_for_overlay(inst, visible, reason):
    if inst is None:
        inst = _live_uimain_instance()
    if inst is None:
        return
    method_name = 'displayAll' if visible else 'hideAll'
    try:
        fn = getattr(inst, method_name, None)
        if callable(fn):
            fn()
            _w("[LOOKS UIMain.%s reason=%s]" % (method_name, reason))
    except Exception as e:
        _w("[LOOKS UIMain.%s fallback reason=%s: %r]" %
           (method_name, reason, e))
    for attr in ('team', 'upper_right', 'anchorAutoMatch', 'bottom_right',
                 'middle_left', 'middle_right', 'upper_left', 'bottom_middle',
                 'bottom_left'):
        try:
            widget = getattr(inst, attr, None)
            sv = getattr(widget, 'setVisible', None)
            if callable(sv):
                sv(bool(visible))
        except Exception:
            pass
    for path in ('topbar-bg',):
        try:
            getter = getattr(inst, 'get_widget_by_path', None)
            widget = getter(path) if callable(getter) else None
            sv = getattr(widget, 'setVisible', None)
            if callable(sv):
                sv(bool(visible))
        except Exception:
            pass
    if 'UIDtsAppearance' in str(reason) or 'Costume' in str(reason) or 'Role' in str(reason) or 'Looks' in str(reason) or 'Inventory' in str(reason):
        _set_lobby_scene_character_visible(True, reason)
        try:
            inst.modelVisible = True
        except Exception:
            pass
        for method in ('setModelVisible', 'setMainModelVisible'):
            try:
                fn = getattr(inst, method, None)
                if callable(fn): fn(True)
            except Exception:
                pass
    else:
        try:
            inst.modelVisible = bool(visible)
        except Exception:
            pass
        for method in ('setModelVisible', 'setMainModelVisible'):
            try:
                fn = getattr(inst, method, None)
                if callable(fn):
                    fn(bool(visible))
            except Exception as e:
                pass
        _set_lobby_scene_character_visible(bool(visible), reason)
    if visible:
        def _restore_lobby_char():
            try:
                _build_lobby_character(inst)
            except Exception as e:
                _w("[LOOKS/STORE return character restore ERR %r]" % e)
        try:
            import BigWorld
            BigWorld.callback(0.05, _restore_lobby_char)
        except Exception:
            _restore_lobby_char()


def _apply_looks_background(ui_name):
    try:
        hall = _looks_hall_scene()
        if hall is None:
            return
        special = ui_name in ('UIDtsAppearanceWeapon', 'UIDtsAppearanceVehicle')
        if special:
            _looks_call_hall(hall, 'showBgEffect', True)
            _looks_call_hall(hall, 'setFireWorksVisible', True)
        else:
            _looks_call_hall(hall, 'setFireWorksVisible', False)
            _looks_call_hall(hall, 'showBgEffect', False)
            _looks_call_hall(hall, 'showHallScene', True)
            if ui_name != 'UIDtsAppearanceVehicle':
                _looks_call_hall(hall, 'setColorMotorVisible', False)
        _w("[LOOKS background normalized ui=%s special=%s]" % (ui_name, special))
    except Exception as e:
        _w("[LOOKS background normalize failed ui=%s: %r]" % (ui_name, e))


def _prime_component_parent(go, comp, inst, ui_name):
    try:
        setattr(comp, 'parentPanel', inst)
    except Exception:
        pass
    try:
        _patch_component_getters(comp, go, inst, ui_name)
    except Exception:
        pass


def _drive_pattern1_component(inst, ui_name):
    go = getattr(inst, 'gameObject', None)
    comp = _go_component(go, 'DtsAppearanceRightPanelPattern1')
    if not _component_alive(comp):
        return False
    _prime_component_parent(go, comp, inst, ui_name)
    data = _looks_costume_data(ui_name)
    _call_component_method(comp, 'on_enter', ui_name, data)
    _call_component_method(comp, 'updateAppearances', ui_name, data)
    try:
        setattr(comp, 'allAppearances', data)
        setattr(comp, 'hasAllTab', True)
        gen = getattr(comp, '_generateSortedCotegaryAndFill', None)
        if callable(gen):
            gen()
    except Exception as e:
        _w("[LOOKS %s Pattern1 manual fill skipped: %r]" % (ui_name, e))
    cats, items = _looks_count_data(data)
    _w("[LOOKS %s direct Pattern1 data categories=%s items=%s]" %
       (ui_name, cats, items))
    return True


def _drive_pattern2_component(inst, ui_name):
    go = getattr(inst, 'gameObject', None)
    comp = _go_component(go, 'DtsAppearanceRightPanelPattern2')
    if not _component_alive(comp):
        return False
    _prime_component_parent(go, comp, inst, ui_name)
    data = _looks_pattern2_data(ui_name)
    _call_component_method(comp, 'on_enter', ui_name, data)
    try:
        setattr(comp, 'allAppearances', data)
        keys = list(data.keys())
        try:
            category_sort = getattr(comp, 'CategorySortDict', None)
            if isinstance(category_sort, dict):
                keys = sorted(keys, key=lambda k: category_sort.get(k, 0))
            else:
                keys = sorted(keys)
        except Exception:
            pass
        setattr(comp, 'sortedItemTypeKeys', keys)
        fill = getattr(comp, 'fillTabItem', None)
        if callable(fill):
            fill(keys)
        refresh_visible = getattr(comp, '_refreshWidgetVisible', None)
        if callable(refresh_visible):
            refresh_visible()
    except Exception as e:
        _w("[LOOKS %s Pattern2 manual fill skipped: %r]" % (ui_name, e))
    cats, items = _looks_count_data(data)
    _w("[LOOKS %s direct Pattern2 data categories=%s items=%s]" %
       (ui_name, cats, items))
    return True


def _drive_workshop_component(inst):
    ui_name = 'UIDtsAppearanceWorkShop'
    go = getattr(inst, 'gameObject', None)
    if go is None:
        return False
    tabs = _go_component(go, 'DtsAppearanceRightTabPanel')
    if _component_alive(tabs):
        _prime_component_parent(go, tabs, inst, ui_name)
        _call_component_method(tabs, 'selectCurrentUIPanel', ui_name)
    remake = _go_component(go, 'DtsAppearanceRemake')
    if not _component_alive(remake):
        return False
    _prime_component_parent(go, remake, inst, ui_name)
    args = {'idx': 0, 'playAnim': False}
    _call_component_method(remake, 'on_enter', ui_name, args)
    # If the remake flow trips over offline-only model/server state, keep the
    # bench visible in its initial browse state instead of leaving a dead tab.
    _call_component_method(remake, 'reset', ui_name)
    _call_component_method(remake, 'updateCurrency', ui_name)
    _call_component_method(remake, 'initBtnBind', ui_name)
    _call_component_method(remake, 'initDressTipListView', ui_name)
    _w("[LOOKS workshop direct remake driven]")
    return True


def _drive_appearance_child_components(inst, ui_name):
    try:
        go = getattr(inst, 'gameObject', None)
        if go is None:
            return
        _patch_component_getters(inst, go, inst, ui_name)
        for comp_name in ('DtsAppearanceMiscPanel', 'DtsRepertoryMiscPanel',
                          'DtsAppearanceLeftPanelModel', 'DtsAppearanceLeftPanelItemModel',
                          'DtsAppearanceFilterUtils', 'DtsAppearanceSortUtils',
                          'DtsAppearanceNoFilterUtils', 'DtsAppearanceNoSortUtils'):
            comp = _go_component(go, comp_name)
            if _component_alive(comp):
                _prime_component_parent(go, comp, inst, ui_name)
                _call_component_method(comp, 'on_enter', ui_name, {})
        if ui_name in ('UIDtsAppearanceCostume', 'UIDtsAppearanceRole', 'UIDtsAppearanceOthers'):
            _drive_pattern1_component(inst, ui_name)
        elif ui_name in ('UIDtsAppearanceWeapon', 'UIDtsAppearanceVehicle'):
            _drive_pattern2_component(inst, ui_name)
        elif ui_name == 'UIDtsAppearanceWorkShop':
            _drive_workshop_component(inst)
        _apply_looks_background(ui_name)
    except Exception as e:
        _w("[LOOKS direct drive failed %s: %r]\n%s" %
           (ui_name, e, traceback.format_exc()))


def _install_appearance_panelfix():
    targets = (
        ('ui.UIDtsAppearanceMainController', 'UIDtsAppearanceMainController'),
        ('ui.UIDtsAppearanceCostume', 'UIDtsAppearanceCostume'),
        ('ui.UIDtsAppearanceRole', 'UIDtsAppearanceRole'),
        ('ui.UIDtsAppearanceWeapon', 'UIDtsAppearanceWeapon'),
        ('ui.UIDtsAppearanceVehicle', 'UIDtsAppearanceVehicle'),
        ('ui.UIDtsAppearanceOthers', 'UIDtsAppearanceOthers'),
        ('ui.UIDtsAppearanceMall', 'UIDtsAppearanceMall'),
        ('ui.UIDtsAppearanceWorkShop', 'UIDtsAppearanceWorkShop'),
        ('ui.UIDtsAppearanceRepertory', 'UIDtsAppearanceRepertory'),
        ('ui.UIDtsAppearanceVehicleCultivate', 'UIDtsAppearanceVehicleCultivate'),
        ('ui.UIDtsAppearanceCostumeCultivate', 'UIDtsAppearanceCostumeCultivate'),
        ('ui.UIDtsAppearanceWeaponCultivate', 'UIDtsAppearanceWeaponCultivate'),
        ('ui.UIDecomposeAppearance', 'UIDecomposeAppearance'),
        ('ui.UIAdditionalCurrency', 'UIAdditionalCurrency'),
        ('ui.UIMoneyExchange', 'UIMoneyExchange'),
    )
    direct_drive_targets = (
        'UIDtsAppearanceCostume', 'UIDtsAppearanceRole', 'UIDtsAppearanceWeapon',
        'UIDtsAppearanceVehicle', 'UIDtsAppearanceOthers', 'UIDtsAppearanceWorkShop',
        'UIDtsAppearanceRepertory',
    )
    patched = []
    for modname, clsname in targets:
        try:
            mod = __import__(modname, fromlist=[clsname])
            cls = getattr(mod, clsname, None)
        except Exception as e:
            _w("[LOOKS panelfix import skip %s.%s: %r]" % (modname, clsname, e))
            continue
        try:
            if cls is not None:
                _wrap_swallow(cls)
        except Exception:
            pass
        if clsname in direct_drive_targets:
            enter_orig = getattr(cls, 'on_enter', None) if cls is not None else None
            if callable(enter_orig) and not getattr(enter_orig, '_cc_looks_direct_drive', False):
                def _mk_enter(cur, nm):
                    def _run(self, *a, **k):
                        result = None
                        try:
                            result = cur(self, *a, **k)
                        except Exception as e:
                            _w("[LOOKS child on_enter raised %s: %r]" % (nm, e))
                        try:
                            _ensure_appearance_components(self, nm)
                            _drive_appearance_child_components(self, nm)
                        except Exception as e:
                            _w("[LOOKS child direct drive fail %s: %r]" % (nm, e))
                        return result
                    argc = _callable_argcount(cur)
                    if argc == 1:
                        def on_enter(self):
                            return _run(self)
                    elif argc == 2:
                        def on_enter(self, arg=None):
                            return _run(self, arg)
                    elif argc == 3:
                        def on_enter(self, arg=None, arg2=None):
                            return _run(self, arg, arg2)
                    elif argc == 4:
                        def on_enter(self, arg=None, arg2=None, arg3=None):
                            return _run(self, arg, arg2, arg3)
                    else:
                        def on_enter(self, *a, **k):
                            return _run(self, *a, **k)
                    on_enter._cc_looks_direct_drive = True
                    on_enter._tol = True
                    _copy_message_metadata(cur, on_enter)
                    return on_enter
                try:
                    setattr(cls, 'on_enter', _mk_enter(enter_orig, clsname))
                except Exception as e:
                    _w("[LOOKS on_enter direct-drive patch fail %s: %r]" % (clsname, e))
        orig = getattr(cls, 'Awake', None) if cls is not None else None
        if not callable(orig) or getattr(orig, '_cc_looks_panelfix', False):
            continue

        def _mk_awake(cur, nm):
            def Awake(self, *a, **k):
                result = None
                try:
                    result = cur(self, *a, **k)
                except Exception as e:
                    _w("[LOOKS panelfix Awake raised %s: %r]" % (nm, e))
                try:
                    panel = getattr(self, 'panel', None)
                except Exception:
                    panel = None
                if panel is None:
                    try:
                        init = getattr(self, '_init', None)
                        if callable(init):
                            init()
                            _w("[LOOKS panelfix built panel via _init for %s]" % nm)
                    except Exception as e:
                        _w("[LOOKS panelfix _init fail %s: %r]" % (nm, e))
                    try:
                        init_listener = getattr(self, '_init_listener', None)
                        if callable(init_listener):
                            init_listener()
                    except Exception as e:
                        _w("[LOOKS panelfix listener fail %s: %r]" % (nm, e))
                try:
                    _ensure_appearance_components(self, nm)
                except Exception as e:
                    _w("[LOOKS panelfix component ensure fail %s: %r]" % (nm, e))
                return result
            Awake._cc_looks_panelfix = True
            Awake._tol = getattr(cur, '_tol', None) or True
            return Awake

        try:
            setattr(cls, 'Awake', _mk_awake(orig, clsname))
            patched.append(clsname)
        except Exception as e:
            _w("[LOOKS panelfix patch fail %s: %r]" % (clsname, e))
    _w("[LOOKS panelfix patched: %s]" % (patched or []))


def _patch_appearance_controller_offline():
    try:
        mod = __import__('ui.UIDtsAppearanceMainController', fromlist=['UIDtsAppearanceMainController'])
        cls = getattr(mod, 'UIDtsAppearanceMainController', None)
    except Exception as e:
        _w("[LOOKS controller import failed: %r]" % e)
        return
    if cls is None:
        _w("[LOOKS controller class missing]")
        return

    def _active_child():
        return _appearance_ui_active(False)

    def _enter_child(self, child, extra_args=None):
        try:
            import Globals
            mgr = getattr(Globals, 'uiMgr', None)
            if mgr is None or not hasattr(mgr, 'enter_ui'):
                return None
            for old in _APPEARANCE_UI_NAMES:
                if old in ('UIDtsAppearanceMainController', child):
                    continue
                for method_name in ('leave_ui', 'destroy_ui'):
                    try:
                        method = getattr(mgr, method_name, None)
                        if callable(method):
                            method(old)
                    except Exception:
                        pass
            args = {}
            if isinstance(extra_args, dict):
                args.update(extra_args)
            args.setdefault('parent', self)
            try:
                idx_map = getattr(mod, 'AppearanceUIName2BtnIndex', {}) or {}
                idx = idx_map.get(child) if hasattr(idx_map, 'get') else None
                tab_list = getattr(self, 'cultivateBtnList', None)
                select = getattr(tab_list, 'selectBtn', None)
                if idx is not None and callable(select):
                    select(idx)
            except Exception:
                pass
            try:
                child_to_btn = {
                    'UIDtsAppearanceCostume': 'costumBtn',
                    'UIDtsAppearanceRole': 'playerBtn',
                    'UIDtsAppearanceWeapon': 'weaponBtn',
                    'UIDtsAppearanceVehicle': 'vehicleBtn',
                    'UIDtsAppearanceOthers': 'otherBtn',
                    'UIDtsAppearanceMall': 'recommandBtn',
                    'UIDtsAppearanceWorkShop': 'workShopBtn',
                    'UIDtsAppearanceRepertory': 'repertoryBtn',
                    'UIDtsAppearanceVehicleCultivate': 'workShopBtn',
                    'UIDtsAppearanceCostumeCultivate': 'workShopBtn',
                    'UIDtsAppearanceWeaponCultivate': 'workShopBtn',
                }
                play = getattr(self, '_playAnimAtBtn', None)
                btn_name = child_to_btn.get(child)
                if btn_name is not None and callable(play):
                    play(btn_name)
            except Exception:
                pass
            try:
                self.currentUI = child
            except Exception:
                pass
            result = None
            try:
                result = mgr.enter_ui(child, {'args': args})
            except Exception:
                result = mgr.enter_ui(child, args)
            try:
                _apply_looks_background(child)
            except Exception:
                pass
            return result
        except Exception as e:
            _w("[LOOKS fallback enter %s failed: %r]" % (child, e))
            return None

    def _bind_appearance_tabs(self):
        if getattr(self, '_cc_looks_tabs_bound', False):
            return
        tabs = (
            ('anchor-left/MainControlLayer/recommandBtn', 'Suggested', 'UIDtsAppearanceMall', 5),
            ('anchor-left/MainControlLayer/workShopBtn', 'Workshop', 'UIDtsAppearanceWorkShop', 3),
            ('anchor-left/MainControlLayer/playerBtn', 'Clothes', 'UIDtsAppearanceCostume', None),
            ('anchor-left/MainControlLayer/costumBtn', 'Clothes', 'UIDtsAppearanceCostume', None),
            ('anchor-left/MainControlLayer/weaponBtn', 'Firearms', 'UIDtsAppearanceWeapon', None),
            ('anchor-left/MainControlLayer/otherBtn', 'Items', 'UIDtsAppearanceOthers', None),
            ('anchor-left/MainControlLayer/vehicleBtn', 'Vehicles', 'UIDtsAppearanceVehicle', None),
            ('anchor-left/MainControlLayer/repertoryBtn', 'Inventory', 'UIDtsAppearanceRepertory', 10),
        )
        bound = []
        for path, label, child, tab in tabs:
            btn = None
            try:
                getter = getattr(self, 'get_widget_by_path', None)
                if callable(getter):
                    btn = getter(path)
            except Exception:
                btn = None
            if btn is None:
                continue
            for target in (btn, getattr(btn, 'underlyingCCWidget', None)):
                if target is None:
                    continue
                for mn, val in (('setVisible', True), ('setTouchEnabled', True),
                                ('setEnabled', True), ('setBright', True)):
                    fn = getattr(target, mn, None)
                    if callable(fn):
                        try: fn(val)
                        except Exception: pass

            def _mk(_label, _child, _tab):
                def _tab_touch(sender=None, etype=None, *extra):
                    try:
                        _w("[LOOKS tab touch %s etype=%r active=%s]" %
                           (_label, etype, _active_child()))
                        if _store_touch_is_open_event((sender, etype) + extra):
                            args = {}
                            if _tab is not None:
                                args['tabType'] = _tab
                            _enter_child(self, _child, args)
                            _w("[LOOKS tab selected %s -> %s active=%s]" %
                               (_label, _child, _active_child()))
                    except Exception as e:
                        _w("[LOOKS tab touch %s ERR %r]" % (_label, e))
                return _tab_touch

            add = getattr(btn, 'addTouchEventListener', None)
            if callable(add):
                try:
                    add(_mk(label, child, tab))
                    bound.append(label)
                except Exception as e:
                    _w("[LOOKS tab bind fail %s/%s: %r]" % (label, path, e))
        try:
            self._cc_looks_tabs_bound = True
        except Exception:
            pass
        _w("[LOOKS tab direct listeners installed: %s]" % (bound or []))

    def _child_from_args(args):
        if not isinstance(args, dict):
            return None
        tab = args.get('tabType', args.get('id', None))
        mapping = {
            2: 'UIDtsAppearanceWeapon',
            3: 'UIDtsAppearanceWorkShop',
            5: 'UIDtsAppearanceMall',
            6: 'UIDtsAppearanceVehicleCultivate',
            7: 'UIDtsAppearanceCostumeCultivate',
            8: 'UIDtsAppearanceOthers',
            9: 'UIDtsAppearanceWeaponCultivate',
            10: 'UIDtsAppearanceRepertory',
            12: 'UIDtsAppearanceCostume',
        }
        try:
            return mapping.get(int(tab), None)
        except Exception:
            return None

    orig_enter = getattr(cls, 'on_enter', None)
    if callable(orig_enter) and not getattr(orig_enter, '_cc_looks_enter_safe', False):
        def on_enter(self, *a, **k):
            result = None
            try:
                result = orig_enter(self, *a, **k)
            except Exception as e:
                _w("[LOOKS UIDtsAppearanceMainController.on_enter fallback: %r]" % e)
            try:
                _set_uimain_visible_for_overlay(getattr(self, 'parent', None), False,
                                                'UIDtsAppearanceMainController.on_enter')
            except Exception as e:
                _w("[LOOKS UIMain hide fallback failed: %r]" % e)
            try:
                _bind_appearance_tabs(self)
            except Exception as e:
                _w("[LOOKS bind tabs from on_enter failed: %r]" % e)
            if _active_child() is None:
                try:
                    args = getattr(self, 'args', None)
                    if not isinstance(args, dict):
                        args = {}
                    child = _child_from_args(args) or 'UIDtsAppearanceCostume'
                    _w("[LOOKS on_enter no child active -> fallback %s]" % child)
                    _enter_child(self, child, args)
                except Exception as e:
                    _w("[LOOKS on_enter child fallback failed: %r]" % e)
            return result
        on_enter._cc_looks_enter_safe = True
        on_enter._tol = getattr(orig_enter, '_tol', None) or True
        try: setattr(cls, 'on_enter', on_enter)
        except Exception as e: _w("[LOOKS on_enter patch fail: %r]" % e)

    orig_do = getattr(cls, 'do_enter', None)
    if callable(orig_do) and not getattr(orig_do, '_cc_looks_do_safe', False):
        def do_enter(self, subArgs=None, *a, **k):
            result = None
            try:
                result = orig_do(self, subArgs, *a, **k)
            except Exception as e:
                _w("[LOOKS UIDtsAppearanceMainController.do_enter fallback: %r]" % e)
            if _active_child() is None:
                args = subArgs if isinstance(subArgs, dict) else {}
                child = _child_from_args(args) or 'UIDtsAppearanceCostume'
                _enter_child(self, child, args)
            return result
        do_enter._cc_looks_do_safe = True
        do_enter._tol = getattr(orig_do, '_tol', None) or True
        try: setattr(cls, 'do_enter', do_enter)
        except Exception as e: _w("[LOOKS do_enter patch fail: %r]" % e)

    tab_map = (
        ('onCostumBtnEvent', 'UIDtsAppearanceCostume', None, 'Clothes'),
        ('onRoleBtnEvent', 'UIDtsAppearanceCostume', None, 'Clothes'),
        ('onWeaponBtnEvent', 'UIDtsAppearanceWeapon', None, 'Firearms'),
        ('onVehicleBtnEvent', 'UIDtsAppearanceVehicle', None, 'Vehicles'),
        ('onOtherBtnEvent', 'UIDtsAppearanceOthers', None, 'Items'),
        ('onWorkShopBtnEvent', 'UIDtsAppearanceWorkShop', 3, 'Workshop'),
        ('onMallBtnEvent', 'UIDtsAppearanceMall', 5, 'Suggested'),
        ('onRepertoryBtnEvent', 'UIDtsAppearanceRepertory', 10, 'Inventory'),
    )
    for method_name, child_name, tab_type, label in tab_map:
        orig = getattr(cls, method_name, None)
        if not callable(orig) or getattr(orig, '_cc_looks_tab_safe', False):
            continue

        def _mk_tab(nm, child, tab, lbl):
            def _tab(self, *a, **k):
                try:
                    if _store_touch_is_open_event(a):
                        _w("[LOOKS %s direct %s -> %s]" % (nm, lbl, child))
                        args = {}
                        if tab is not None:
                            args['tabType'] = tab
                        _enter_child(self, child, args)
                        return None
                except Exception as e:
                    _w("[LOOKS %s direct ERR %r]" % (nm, e))
                return None
            _tab._cc_looks_tab_safe = True
            _tab._tol = True
            return _tab

        try: setattr(cls, method_name, _mk_tab(method_name, child_name, tab_type, label))
        except Exception as e: _w("[LOOKS tab patch fail %s: %r]" % (method_name, e))

    orig_leave = getattr(cls, 'on_leave', None)
    if callable(orig_leave) and not getattr(orig_leave, '_cc_looks_leave_safe', False):
        def on_leave(self, *a, **k):
            result = None
            try:
                result = orig_leave(self, *a, **k)
            except Exception as e:
                _w("[LOOKS UIDtsAppearanceMainController.on_leave restore fallback: %r]" % e)
            try:
                parent = getattr(self, 'parent', None)
                _set_uimain_visible_for_overlay(parent, True,
                                                'UIDtsAppearanceMainController.on_leave')
            except Exception as ee:
                _w("[LOOKS parent displayAll fallback failed: %r]" % ee)
            try:
                _apply_looks_background(None)
            except Exception:
                pass
            try:
                import BigWorld
                player = BigWorld.player()
                hall = getattr(player, 'hallScene', None)
                leave_cam = getattr(hall, 'leaveControllerTranslateCamera', None)
                if callable(leave_cam):
                    leave_cam()
            except Exception as ee:
                _w("[LOOKS leave camera fallback failed: %r]" % ee)
            return result
        on_leave._cc_looks_leave_safe = True
        on_leave._tol = getattr(orig_leave, '_tol', None) or True
        try: setattr(cls, 'on_leave', on_leave)
        except Exception as e: _w("[LOOKS on_leave patch fail: %r]" % e)

    _w("[LOOKS UIDtsAppearanceMainController offline guards installed]")


def _seed_hallscene(stub, g, carried_model=None):
    """STEP 2 (FIX_06 Part B, Fix 1). UIMain.scene returns player.hallScene; the stub resolves it to _NULL so
       _display_self -> createDressModelAsync no-ops. Give the stub a REAL helpers.character_scene.HallScene over
       the active offline scene so the genuine self-avatar pipeline runs."""
    try:
        import helpers.character_scene as CS
        try: import world as W
        except Exception: W = None
        _wrap_hallscene_init(CS)
        _guard_hallscene_camera(CS)   # STEP-store: stop the offline camera-swing native crash (mall/supply)
        _guard_hallscene_effects(CS)  # STEP-looks: keep wardrobe background sane when SfxMgr is absent
        _disable_hallscene_character(CS)
        # Globals.loginScene can survive as a deleted-space wrapper after the
        # Create transition.  Native HallScene must own the current active scene.
        sc = None
        if W is not None:
            try: sc = W.get_active_scene()
            except Exception: sc = None
        if sc is None:
            sc = getattr(g, 'loginScene', None)
        if sc is None:
            _w("[STEP2 no active scene -> cannot seed hallScene]"); return
        hs = CS.HallScene(sc)
        if carried_model is not None:
            # The Create flow already built and visibly proved this exact model.
            # Feed it through UIMain._display_self's original callback so native
            # _init_self_model/_init_model_state apply the hall transform, idle,
            # models[gid] state, dress loader, and onModelClick drag contract.
            original_create = getattr(hs, 'createDressModelAsync', None)
            used = [False]
            try:
                hs._cc_carried_callback_used = False
                hs._cc_carried_display_attempted = False
                hs._cc_carried_callback_returned = False
                hs._cc_carried_original_create = original_create
            except Exception:
                pass

            def _use_carried_model(model_path, dress_info, callback, *a, **k):
                if not used[0]:
                    try: hs._cc_carried_display_attempted = True
                    except Exception: pass
                    try:
                        carried_model.visible = True
                    except Exception:
                        pass
                    try:
                        callback(carried_model)
                    except Exception as e:
                        # Keep the bridge armed so the post-enter verifier can
                        # retry the complete native _display_self path.
                        _w("[STEP2 native creation-preview callback ERR %r; bridge remains armed]" % e)
                        raise
                    try: hs._cc_carried_callback_returned = True
                    except Exception: pass
                    callback_owner = (getattr(callback, 'im_self', None) or
                                      getattr(callback, '__self__', None))
                    callback_gid = None
                    try:
                        import BigWorld
                        callback_gid = getattr(BigWorld.player(), 'gid', None)
                    except Exception:
                        pass
                    callback_valid, callback_entry = _uimain_model_entry_valid(
                        callback_owner, callback_gid, carried_model)
                    if not callback_valid:
                        _w("[STEP2 native creation-preview callback incomplete gid=%r entry=%r; bridge remains armed]" %
                           (callback_gid, callback_entry))
                        return carried_model
                    used[0] = True
                    try:
                        hs.model = carried_model
                        hs.modelVisible = True
                        hs._cc_carried_callback_used = True
                    except Exception:
                        pass
                    if original_create is not None:
                        try: hs.createDressModelAsync = original_create
                        except Exception: pass
                    _w("[STEP2 native UIMain adopted exact creation preview path=%r dress=%r]" %
                       (model_path, dress_info))
                    return carried_model
                if callable(original_create):
                    return original_create(model_path, dress_info, callback, *a, **k)
                return None
            hs.createDressModelAsync = _use_carried_model
        stub.hallScene = hs
        _w("[STEP2 seeded stub.hallScene = HallScene(%r) model=%r loaders=%r carried=%r]"
           % (sc, getattr(hs, 'model', '?'), getattr(hs, 'loaders', '?'), carried_model is not None))
        return hs
    except Exception as e:
        _w("[STEP2 hallScene seed ERR %r]" % e)
    return None


def _seed_chat_loopback(stub, g):
    """STEP 5c (FIX_03 3c). Override the stub's _NULL 'chat' with a local loopback so a typed line echoes back
       through the genuine receive/render path (Globals.UIChat.receiveMsg). Real multiplayer send stays blocked."""
    try:
        def _chat(channel, msg, info=None, *a, **k):
            try:
                ui = getattr(g, 'UIChat', None)
                if ui is not None and hasattr(ui, 'receiveMsg'):
                    ui.receiveMsg(channel, stub.gid, stub.playerName, stub.getNationalFlag(), msg, {'info': info or {}})
            except Exception as e:
                _w("[STEP5 chat loopback ERR %r]" % e)
            return None
        stub.chat = _chat
        _w("[STEP5 installed chat loopback on stub]")
    except Exception as e:
        _w("[STEP5 chat loopback install ERR %r]" % e)


def _patch_application_getscene():
    """NAMETAG fix (solo self nameplate position). UIMain.updateMemberInfoPosition projects the self 3D
    position (getSelectcharacterData(1).CHARACTER_POS = (1,-11,-30)) to the nameplate's screen slot via
    CanvasManager.WorldToCanvasPoint, which does Application.GetScene().active_camera.world_to_screen(pos).
    Offline Application.GetScene() is None (the create/login scene isn't registered as Application's main
    scene) -> AttributeError -> the projection is swallowed and the self nameplate keeps its csb DEFAULT, which
    is the TEAM-layout 'member-1' slot (x=-112, left-of-center) -- exactly the "nametag on the left / team
    position" symptom in SOLO. Patch GetScene to fall back to the active scene first, then Globals.loginScene,
    so the genuine projection uses the same live camera as the adopted character. Read-only
    getter override -> no scene side-effects. Idempotent."""
    try:
        cm = sys.modules.get('libclaudia.Settings.CanvasManager')
        if cm is None:
            try:
                import libclaudia.Settings.CanvasManager as cm
            except Exception:
                cm = None
        App = getattr(cm, 'Application', None) if cm is not None else None
        if App is None:
            _w("[getscene patch: Application not found]"); return
        if getattr(App, '_cc_getscene', False):
            return
        orig = App.GetScene
        import Globals as g

        def _gs(*a, **k):
            s = None
            try: s = orig(*a, **k)
            except Exception: s = None
            if s is None:
                try:
                    import world as W
                    s = W.get_active_scene()
                except Exception:
                    s = None
            if s is None:
                s = getattr(g, 'loginScene', None)
            return s
        try:
            App.GetScene = _gs
            App._cc_getscene = True
            _w("[patched Application.GetScene -> active-scene/loginScene fallback (solo nameplate projects under character)]")
        except Exception as e:
            _w("[getscene instance patch ERR %r]" % e)
    except Exception as e:
        _w("[getscene patch ERR %r]" % e)


def _enter_companions(uiMgr, g):
    """Explicitly bring up the resident hall add-on panels that UIMain.on_enter would normally enter but skips
    offline (it aborts mid-on_enter). UIDtsChat is THE chat panel (sets Globals.UIChat in its on_enter);
    its own _get_ui pulls UIVoiceTip + UIChatMsgTemplates. Idempotent: skip any already active."""
    entered = []
    try:
        active = set(_active_ui(g))
    except Exception:
        active = set()
    for nm in ('UIChatMsgTemplates', 'UIVoiceTip', 'UIDtsChat', 'UIAnnounce', 'UIMainActionAndEmoji'):
        if nm in active:
            continue
        try:
            uiMgr.enter_ui(nm); entered.append(nm)
        except Exception as e:
            try: uiMgr.enter_ui(nm, [])
            except Exception as e2:
                _w("[companion enter %s ERR %r / %r]" % (nm, e, e2))
    _w("[entered companion UIs: %s -> active=%s]" % (entered, _active_ui(g)))


def render(_wrap=True):
    """Render the genuine classic UIMain lobby with the unified stub. Returns the active-ui list after entering."""
    import Globals as g
    try: import BigWorld
    except Exception: BigWorld = None
    uiMgr = g.uiMgr
    try: sys._ros_lobby_char_done = False
    except Exception: pass

    # 1) ros1 variant + unified stub (passes isinstance(PlayerAthlete) -> the genuine `player` gates return it)
    _force_ros1()
    stub = install_stub_player()

    # 2) keep hall state valid (so nothing bounces us back to login)
    try: g.MAP_ID = 20
    except Exception: pass

    # 2b) PUNCH-LIST seeds that must be in place BEFORE on_enter runs:
    _seed_userinput(g)          # STEP 0 KEYSTONE -> on_enter runs past 1583 (currency value-set + entrance bind)
    _patch_meethttp()           # STEP 0b -> on_enter runs past 1733 (httpMeetMyInfo) to completion (L1932)
    _force_chat_switches()      # STEP 5b  chat text ON / voice OFF
    _seed_entrance_switches()   # STEP 3a  open the activity-entrance gate switches
    _seed_open_activities(g)    # STEP 3a  seed Globals.MainEntranceOpenActivities (fired into UIMain post-enter)
    _patch_application_getscene()  # NAMETAG: Application.GetScene()->loginScene so updateMemberInfoPosition's
                                   #          CanvasManager.WorldToCanvasPoint projects the solo self nameplate
                                   #          UNDER the character (else it stays at the team-layout left slot)

    # 3) import ui.UIMain (engine decrypts the .pyc at import -> registers the class with uiMgr)
    UIMain = None
    uimain_module = None
    try:
        m = __import__('ui.UIMain', fromlist=['UIMain'])
        uimain_module = m
        UIMain = getattr(m, 'UIMain', None)
        _w("[ui.UIMain imported: %r]" % (UIMain,))
    except Exception as e:
        _w("[import ui.UIMain ERR %r]\n%s" % (e, traceback.format_exc()))
    if UIMain is not None:
        _patch_uimain_missing_handlers(UIMain)
        _patch_uimain_store_entry(UIMain)
        _patch_uimain_looks_entry(UIMain)
    _seed_dts_rank_section(uimain_module)
    _wire_start_button(stub, g)

    # 3a) STEP 6 -- OLD lobby hall-state mirror. This package's WidgetTouchesBinder has no touch-filter API;
    #     the important fix here is keeping Globals.isInHall/hallSceneReady true for lobby-side branches. The
    #     legacy _strip_leftnav_filters fallback is harmless and usually strips 0 rows in this OLD build.
    _enable_hall_touch_filters(g)
    if UIMain is not None:
        _strip_leftnav_filters(UIMain)

    # 3b) force-import the lazily-loaded hall component modules so their classes exist before createGO
    _preimport_hall_components()
    # 3c) STEP 4 (settings) + STEP 3b (activity autofill): pre-import + wrap the on-demand panels so they build
    #     complete when opened (settings) / show shipped content (activity).
    _preimport_settings()
    _patch_events_welfare_inventory()
    _patch_activity_autofill()
    _preimport_controllers()   # STEP 7 -- left-nav target panels open (chrome) instead of aborting
    _configure_store_switches()     # STEP-store -- keep the Store entry enabled, disable unsafe optional tabs
    _install_store_panelfix()       # STEP-store -- scoped panel repair for mall/store only
    _patch_store_controller_offline()  # STEP-store -- controller tab/red-badge/offline restore guards
    _patch_mall_supply_autofill()  # STEP-store/supply -- STORE+SUPPLY open POPULATED from local config (U6)
    _patch_dts_hall_prop_icon_fallback()  # STEP-looks -- missing Workshop suggestion/result rows do not abort
    _install_appearance_panelfix()  # STEP-looks -- scoped panel repair for DTS wardrobe only
    _patch_appearance_controller_offline()  # STEP-looks -- controller tab/red-badge/offline guards
    _patch_chat_cache()        # chat Send button: seed recentMsg history skipped by fallback Athlete
    _patch_new_recharge()      # first-recharge popup: skip invalid 3D reward preview offline

    # 4) native-Awake + widget-setter coercion + UIMain swallow wrappers (offline-crash guards; NOT card hacks).
    #    NOTE: we deliberately do NOT hand-patch the 6 `player` gates -- the stub passes isinstance so they
    #    return it naturally (Phase-1-correct). The genuine _refresh_members does the member-card layout.
    _patch_widget_setters()
    _wrap_component_awakes()
    # NOTE: _install_panelfix(g) is DELIBERATELY NOT called. Live-verified 2026-06-29: forcing _init globally
    # makes full-screen sub-panels prone to a black-screen trap. Store now uses a scoped panelfix above, after
    # its content autofill and risky-tab guards are installed.
    if _wrap and UIMain is not None:
        _wrap_swallow(UIMain)

    # 4b) STEP 2 (CHARACTER) + STEP 4 (SETTINGS data): give the stub a real HallScene so _display_self can build
    #     the self avatar, and seed the graphics-settings stub so the gear panel renders.
    #     RENDER-CONTEXT first (item 1): guarantee a live ACTIVE NeoX scene+camera so sub-panels have a render
    #     context and don't crash the native renderer; the HallScene is then seeded OVER that active scene.
    _ensure_render_context(g)
    carried_model = _capture_creation_preview()
    # Remove any residual creation UI, then clear stale character objects while preserving the one exact
    # preview selected above so native UIMain can adopt it through _init_self_model.
    _drop_select_character_ui(uiMgr)
    _clear_character(preserve_model=carried_model)
    hall_scene = None
    if stub is not None:
        hall_scene = _seed_hallscene(stub, g, carried_model=carried_model)
    _seed_graphics_settings(g)

    # 4c) CHARACTER item (3): normal mode shows the table-driven OLD character. Hidden mode is still available
    #     for A/B tests with ROS_HIDE_FALLBACK_CHARACTER=1.
    if _hide_fallback_character():
        _drop_select_character_ui(uiMgr)
        _clear_character()

    # 5) enter the classic lobby DIRECTLY (NOT enterHallUI -- avoids the ~30 popup sub-UIs)
    _drop_select_character_ui(uiMgr)
    _drop_login_ui(uiMgr)
    _w("[enter_ui('UIMain') ...] active-before=%s" % _active_ui(g))
    r = None
    try:
        r = uiMgr.enter_ui('UIMain', [])
    except Exception as e:
        _w("[enter_ui('UIMain',[]) RAISED %r]\n%s" % (e, traceback.format_exc()))
        try: r = uiMgr.enter_ui('UIMain')
        except Exception as e2:
            _w("[enter_ui('UIMain') RAISED %r]\n%s" % (e2, traceback.format_exc()))
    act = _active_ui(g)
    _w("[enter_ui('UIMain') -> %r] active-after=%s MAP_ID=%s" % (r, act, getattr(g, 'MAP_ID', '?')))
    if carried_model is not None:
        # The HallScene bridge normally routes this model through the native
        # callback during _display_self.  Verify that registration happened;
        # if on_enter aborted just before it, drive the same native callback now.
        try:
            carried_inst = None
            for a in dir(uiMgr):
                vv = getattr(uiMgr, a, None)
                if hasattr(vv, 'items'):
                    try:
                        for kk, v2 in vv.items():
                            if getattr(getattr(v2, '__class__', None), '__name__', '') == 'UIMain':
                                carried_inst = v2; break
                    except Exception:
                        pass
                if carried_inst is not None:
                    break
            player_gid = getattr(stub, 'gid', None) if stub is not None else None
            callback_returned = bool(getattr(hall_scene, '_cc_carried_callback_returned', False)) \
                if hall_scene is not None else False
            if not callback_returned and carried_inst is not None:
                display_self = getattr(carried_inst, '_display_self', None)
                if callable(display_self):
                    try:
                        display_self()
                        _w("[STEP2 post-enter retried native _display_self for carried preview]")
                    except Exception as e:
                        _w("[STEP2 post-enter _display_self retry ERR %r]" % e)
                callback_returned = bool(getattr(hall_scene, '_cc_carried_callback_returned', False)) \
                    if hall_scene is not None else False
            registered, entry = _uimain_model_entry_valid(carried_inst, player_gid, carried_model)
            if not registered and carried_inst is not None:
                init_self_model = getattr(carried_inst, '_init_self_model', None)
                if callable(init_self_model):
                    init_self_model(carried_model)
                    registered, entry = _uimain_model_entry_valid(
                        carried_inst, player_gid, carried_model)
                    _w("[STEP2 post-enter native _init_self_model retry registered=%r entry=%r]" %
                       (registered, entry))
            drag_path_armed = bool(registered and callback_returned)
            if registered and hall_scene is not None:
                hall_scene.model = carried_model
                hall_scene.modelVisible = True
                # A callback may have returned before the swallowed native
                # initializer finished.  Once the full record is proven, retire
                # the one-shot bridge to prevent a later duplicate callback.
                original_create = getattr(hall_scene, '_cc_carried_original_create', None)
                if callable(original_create):
                    try: hall_scene.createDressModelAsync = original_create
                    except Exception: pass
                try: hall_scene._cc_carried_callback_used = True
                except Exception: pass
            if drag_path_armed:
                sys._ros_lobby_char_done = True
                _w("[STEP2 carried creation preview native-ready gid=%r keys=%r; _display_self drag path armed]" %
                   (player_gid, sorted(entry.keys()) if hasattr(entry, 'keys') else None))
            else:
                _w("[STEP2 carried creation preview NOT complete registered=%r callback_returned=%r entry=%r]" %
                   (registered, callback_returned, entry))
        except Exception as e:
            _w("[STEP2 carried creation preview adoption ERR %r]" % e)
    if UIMain is not None:
        try: _force_store_button_binding(UIMain)
        except Exception as e: _w("[STORE immediate bind ERR %r]" % e)
        try: _force_looks_button_binding(UIMain)
        except Exception as e: _w("[LOOKS immediate bind ERR %r]" % e)
    _hide_named_uimain_paths(uiMgr, g)
    _drop_lobby_overlays(uiMgr, 'post-enter')
    _dump_uimain_inventory('post-enter')
    if BigWorld is not None:
        try: BigWorld.callback(1.0, lambda: _dump_uimain_inventory('post-enter+1s'))
        except Exception as e: _w('[inventory +1s schedule ERR %r]' % e)
        try: BigWorld.callback(3.0, lambda: _dump_uimain_inventory('post-enter+3s'))
        except Exception as e: _w('[inventory +3s schedule ERR %r]' % e)
    act = _active_ui(g)
    try:
        _w("[stub attrs accessed during build: %r]" % (getattr(sys, '_ros_stub_acc', []),))
    except Exception:
        pass

    # 5a0) CHAT FIX (user: "chat ui disappear"): cc_mainlobby enters UIMain DIRECTLY (not enterHallUI), and
    #      UIMain.on_enter aborts offline (UIMain.py:1475 -> HallTheme.groupState 'blank') BEFORE it brings up the
    #      resident add-on panels -> the chat panel UIDtsChat (+ companions) never enter -> chat is gone and
    #      Globals.UIChat stays None. Explicitly enter them so the chat box exists.
    # Do not inject chat/announcement/action companions here. They are optional overlays,
    # and the verified offline UIMain baseline must remain limited to the native UIMain UI.
    _w("[companions skipped: chat/voice/announce/action overlays are not part of baseline UIMain]")

    # 5a) STEP 5c -- chat loopback (Globals.UIChat is set in UIDtsChat.on_enter once it is entered above).
    if stub is not None:
        _seed_chat_loopback(stub, g)
    _wire_start_button(stub, g)

    # 5b) explicit GENUINE member-cull on the live UIMain instance. on_enter already runs _init_ui_widgets +
    #     _refresh_members, but a residual swallow (or an async re-show) can leave the raw .csb member-0..4
    #     player-info visible (= the overlapping 'in a team' look). Re-running the GAME'S OWN cull
    #     (_init_ui_widgets blanket-hide + _refresh_members -> _init_self_ui shows only the self slot) is
    #     idempotent and proven to leave exactly one centered self card. NOT a manual hide -- it calls the
    #     genuine methods.
    def _genuine_cull():
        try:
            if _battle_flow_owns_screen():
                _w("[genuine_cull skipped during battle flow]")
                return
            overlay = _lobby_overlay_active()
            if overlay:
                _w("[genuine_cull skipped while overlay active: %s]" % overlay)
                return
            inst = None
            for a in dir(uiMgr):
                vv = getattr(uiMgr, a, None)
                if hasattr(vv, 'items'):
                    try:
                        for kk, v2 in vv.items():
                            if getattr(getattr(v2, '__class__', None), '__name__', '') == 'UIMain':
                                inst = v2; break
                    except Exception: pass
                if inst is not None: break
            if inst is None:
                return
            # STEP 6 re-assert (after UIMain is up): keep hall-state flags true for lobby-side branches.
            _enable_hall_touch_filters(g)
            _drop_lobby_overlays(uiMgr, 'cull')
            for nm in ('_init_ui_widgets', '_refresh_members'):
                if nm == '_refresh_members' and getattr(sys, '_ros_lobby_char_done', False):
                    _w("[genuine_cull _refresh_members skipped after lobby character build]")
                    continue
                fn = getattr(inst, nm, None)
                if callable(fn):
                    try: fn()
                    except Exception as e: _w("[genuine_cull %s: %r]" % (nm, e))
            # RANK/LEVEL fix (LOBBY_06 §5): drive the GAME'S OWN profile/level/rank refreshers on the live
            # instance so they overwrite the MainScene.csb "23 / 战地之神" placeholder with the seeded
            # dtsLevel=1 / score=0 (-> Lv.1 / pvp_icon_0 lowest tier). on_enter may have aborted before
            # _init_profile ran, so re-drive here (idempotent; same pattern as the member-cull above).
            # NOTE: all three take ONLY self (co_argcount=1) -- player is a LOCAL read from BigWorld.player()
            # inside each -- so call them with NO args (passing player raises 'takes exactly 1 argument').
            for nm in ('_init_profile', 'updateLevel', '_init_self_ui'):
                fn = getattr(inst, nm, None)
                if callable(fn):
                    try: fn()
                    except Exception as e: _w("[genuine_cull %s: %r]" % (nm, e))
            # The native self-card owns the correct name and rank badge.  After
            # its refresh, hide only the exact non-requested sibling leaves so
            # asynchronous UIMain passes cannot re-show payment/team/tag clutter.
            _normalize_self_nameplate(inst)
            # STEP 1 (COIN + DIAMOND, FIX_06 A.4): drive the GAME'S OWN currency refresher so panelCoin (GP) and
            # panelDiamond (YUANBAO) overwrite the MainScene.csb "283283" placeholder with the real value 0.
            # Belt-and-suspenders: drive onCurrencyChanged AND the two widgets directly (the stub now has a real
            # getCurrencyAmount -> 0/yuanbao, so setCurrencyWithOwned writes a clean '0').
            try:
                import const
                if not isinstance(getattr(inst, 'curExchangeCoin', None), int):
                    try: inst.curExchangeCoin = const.MallCurrencyType.GP
                    except Exception: pass
                fn = getattr(inst, 'onCurrencyChanged', None)
                if callable(fn):
                    fn(-1)
                pc = getattr(inst, 'panelCoin', None)
                pd = getattr(inst, 'panelDiamond', None)
                if pc is not None and hasattr(pc, 'setCurrencyWithOwned'):
                    pc.setCurrencyWithOwned(getattr(inst, 'curExchangeCoin', const.MallCurrencyType.GP))
                if pd is not None and hasattr(pd, 'setCurrencyWithOwned'):
                    pd.setCurrencyWithOwned(const.MallCurrencyType.YUANBAO)
                for _pw in (pc, pd):
                    if _pw is not None:
                        _uv = getattr(_pw, 'uiValue', None)
                        if _uv is not None and hasattr(_uv, 'setString'):
                            try: _uv.setString('999999')
                            except Exception: pass
                cv = '?'
                try: cv = pc.uiValue.getString()
                except Exception: pass
                _w("[STEP1 drove currency -> coin label now=%r]" % (cv,))
            except Exception as e:
                _w("[STEP1 currency: %r]" % e)
            # STEP 1b (CURRENCY, user: "another 1 added instead of diamond and coins only"): hide the THIRD
            # currency slot -- the axeso5/Latin publisher channel-balance panel (anchor-upper-left/profile/
            # panel_latin -> PanelCoinLatin, refreshAxeso5ChannelBalance). It is a region-publisher currency,
            # irrelevant offline, and shows its MainScene.csb placeholder '283283'. Genuine top bar = diamond +
            # coin only; hide panel_latin so exactly those two remain.
            try:
                for _p in ('anchor-upper-left/profile/panel_latin',):
                    w = None
                    for _g in ('get_widget_by_path', 'getChildByName'):
                        try:
                            _fn = getattr(inst, _g, None)
                            if callable(_fn):
                                w = _fn(_p)
                                if w is not None: break
                        except Exception: pass
                    if w is not None:
                        try: w.setVisible(False); _w("[STEP1b hid third currency panel_latin]")
                        except Exception as e: _w("[STEP1b panel_latin setVisible ERR %r]" % e)
            except Exception as e:
                _w("[STEP1b currency hide ERR %r]" % e)
            # STEP 2 (CHARACTER): show the table-driven OLD survivor by default. Hidden mode remains available
            # for comparing the lobby without any character model.
            if _hide_fallback_character():
                sys._ros_lobby_char_done = True
                try:
                    _drop_select_character_ui(uiMgr)
                    _clear_character()
                except Exception as e: _w("[STEP2 clear_character ERR %r]" % e)
            elif not getattr(sys, '_ros_lobby_char_done', False):
                sys._ros_lobby_char_done = True
                try: _build_lobby_character(inst)
                except Exception as e: _w("[STEP2 build_lobby_character ERR %r]" % e)
            # STEP 3a (ACTIVITY ENTRANCES, FIX_04 §6b): fire the GENUINE entrance re-list now that the open-state
            # dict is seeded -> Monthly/Carnival/Recruit/Return bind instead of setTouchEnabled(False).
            try:
                sm = getattr(inst, 'SendMessage', None)
                if callable(sm):
                    sm('onMainEntranceOpenStateChange')
                    _w("[STEP3a fired onMainEntranceOpenStateChange]")
            except Exception as e:
                _w("[STEP3a entrance fire: %r]" % e)
            # UIG89MainScene can refresh visibility after native entrance-state callbacks.
            # Re-hide only the three proven obsolete leaves after each scheduled pass.
            try:
                _hide_named_uimain_paths(uiMgr, g)
            except Exception as e:
                _w('[targeted promotion re-hide ERR %r]' % e)
            try:
                _force_store_button_binding(UIMain, inst)
            except Exception as e:
                _w("[STORE cull bind ERR %r]" % e)
            try:
                _force_looks_button_binding(UIMain, inst)
            except Exception as e:
                _w("[LOOKS cull bind ERR %r]" % e)
            # STEP 8 (NAMETAG, user: "fix nametag position"): re-project the self nameplate onto the character.
            # The genuine updateMemberInfoPosition (UIMain.py:1267) projects the SAME getSelectcharacterData
            # CHARACTER_POS through the camera (CanvasManager.WorldToCanvasPoint) and moves the member-{} widget
            # there -- so the nameplate sits under the character. on_enter's call was swallowed (active_camera),
            # leaving the tag at the csb default. Re-drive it (idempotent, swallow-safe) now the scene/camera and
            # the character are up so the tag tracks the character.
            if _hide_fallback_character():
                _w("[STEP8 skipped: fallback character hidden]")
            else:
                for nm in ('initMemberInfoPosition', 'updateMemberInfoPosition'):
                    fn = getattr(inst, nm, None)
                    if callable(fn):
                        try: fn(); _w("[STEP8 drove %s (nameplate re-projected to character)]" % nm); break
                        except Exception as e: _w("[STEP8 %s: %r]" % (nm, e))
            # STEP 5c2 (CHAT): re-ensure the chat companion panels are up (the first enter may have raced the
            # UIMain build); UIDtsChat sets Globals.UIChat in its on_enter so STEP5d can re-assert its genuine
            # collapsed default on it.
            # Optional chat companions are intentionally not entered in the baseline UIMain route.
            # STEP 5d (CHAT, user 2026-06-29: "when I join, the chat popup appears -- I did not even click it
            # yet"): the GENUINE on-entry chat state is COLLAPSED, NOT a popped-up box. UIDtsChat.on_enter
            # (UIDtsChat.dump.txt FUNC L138) ends its co_names with initHideChatBox; initHideChatBox (dump L747)
            # sets _chatBoxVisible=False + timeLine.play('out_2') -> the full ChatBox collapses to the resident
            # miniChatBox strip. The full box opens ONLY when the player clicks the mini strip
            # (btn_func_list 'miniChatBox/ChatHistory'->onMiniBoxClick, dump L304 -> showChatBox, dump L727).
            # The previous build FORCE-CALLED showChatBox here (mis-reading the collapsed strip as "chat
            # disappeared", per CORRECTION_NOTES #16) -> the box auto-popped on entry == the user's bug. We do
            # NOT auto-expand. We only (a) repoint Globals.UIChat at the live instance (set by on_enter; the chat
            # loopback needs it) and (b) re-assert the GENUINE collapsed default by driving the SAME genuine call
            # on_enter makes last -- initHideChatBox() -- in case on_enter aborted before reaching it OR a late
            # re-enter left the box open. The box now stays collapsed until the user clicks the chat (genuine
            # onMiniBoxClick->showChatBox still works). NOTE: _enter_companions (STEP5c2 above) still enters
            # UIDtsChat so the chat is PRESENT -- that is the real fix for the earlier "chat gone" bug, distinct
            # from the spurious auto-expand removed here.
            try:
                import Globals as _gg
                # Globals.UIChat is the most reliable handle (set by UIDtsChat.on_enter); fall back to a uiMgr
                # scan only if it's None.
                chatinst = getattr(_gg, 'UIChat', None)
                if chatinst is None:
                    for a in dir(uiMgr):
                        try: vv = getattr(uiMgr, a, None)
                        except Exception: continue
                        if hasattr(vv, 'items'):
                            try:
                                for kk, v2 in vv.items():
                                    if getattr(getattr(v2, '__class__', None), '__name__', '') == 'UIDtsChat':
                                        chatinst = v2; break
                            except Exception: pass
                        if chatinst is not None: break
                    if chatinst is not None:
                        try: _gg.UIChat = chatinst
                        except Exception: pass
                fn = getattr(chatinst, 'initHideChatBox', None) if chatinst is not None else None
                if callable(fn):
                    try:
                        fn()
                        _w("[STEP5d chat at GENUINE collapsed default (initHideChatBox); full box opens on click]")
                    except Exception as e:
                        _w("[STEP5d initHideChatBox ERR %r]" % e)
                else:
                    _w("[STEP5d UIDtsChat instance not found yet -> chat stays at csb/on_enter default]")
            except Exception as e:
                _w("[STEP5d chat collapse ERR %r]" % e)
            _w("[genuine_cull ran on UIMain]")
        except Exception as e:
            _w("[genuine_cull ERR %r]" % e)
    # NOTE: include LATER times (6.5/9.0s). The nameplate projection (STEP8 updateMemberInfoPosition) needs the
    # scene camera ready (camera_0); it is NOT ready during the first ~4s (the 'active_camera' None swallows), so
    # re-driving the cull late lands the nameplate UNDER the character. STEP5d now re-asserts the GENUINE
    # COLLAPSED chat default on each pass (idempotent initHideChatBox), so a late on_enter/re-enter can never
    # leave the box auto-popped -- it stays collapsed until the user clicks the chat.
    if BigWorld is not None:
        for _t in (0.5, 1.2, 2.5, 4.0, 6.5, 9.0):
            try: BigWorld.callback(_t, _genuine_cull)
            except Exception: pass

    # 6) re-assert + re-clear the backdrop character a few times (enter + model creation are async)
    def _reassert():
        try:
            if _battle_flow_owns_screen():
                _w("[reassert skipped during battle flow]")
                return
            a = _active_ui(g)
            if 'UIMain' not in a:
                _w("[reassert: UIMain not active (%s) -> re-enter]" % a)
                try: uiMgr.enter_ui('UIMain', [])
                except Exception as e: _w("[reassert enter ERR %r]" % e)
            else:
                _w("[reassert: UIMain present, active=%s]" % a)
            _drop_lobby_overlays(uiMgr, 'reassert')
        except Exception as e:
            _w("[reassert ERR %r]" % e)
    # CHARACTER item (3) re-ensure: if the scene later loses the survivor (a late swallow/Awake swept it), rebuild
    # it. Genuine-first with the resolved-parts fallback, at the cited getSelectcharacterData(1) transform.
    def _ensure_char():
        try:
            if _battle_flow_owns_screen():
                _w("[ensure_char skipped during battle flow]")
                return
            overlay = _lobby_overlay_active()
            if overlay:
                _w("[ensure_char skipped while overlay active: %s]" % overlay)
                return
            if _hide_fallback_character():
                _clear_character()
                return
            import Globals as _g2
            try: import world as _W2
            except Exception: _W2 = None
            sc = None
            if _W2 is not None:
                try: sc = _W2.get_active_scene()
                except Exception: sc = None
            if sc is None:
                sc = getattr(_g2, 'loginScene', None)
            if sc is None:
                return
            inst = None
            for a in dir(uiMgr):
                vv = getattr(uiMgr, a, None)
                if hasattr(vv, 'items'):
                    try:
                        for kk, v2 in vv.items():
                            if getattr(getattr(v2, '__class__', None), '__name__', '') == 'UIMain':
                                inst = v2; break
                    except Exception: pass
                if inst is not None: break
            bases = _scene_character_base_candidates()
            if len(bases) == 1:
                try:
                    gid = getattr(BigWorld.player(), 'gid', None)
                    valid, entry = _uimain_model_entry_valid(inst, gid, bases[0][1])
                    if valid:
                        return
                    _w("[ensure_char: visible base lacks complete native state entry=%r -> repair]" % entry)
                except Exception:
                    pass
            elif len(bases) > 1:
                _w("[ensure_char: duplicate visible bases=%d -> repair]" % len(bases))
            else:
                _w("[ensure_char: no dataosha base on active scene -> rebuild survivor]")
            _build_lobby_character(inst)
        except Exception as e:
            _w("[ensure_char ERR %r]" % e)
    if BigWorld is not None:
        try:
            BigWorld.callback(0.6, _reassert)
            BigWorld.callback(2.0, _reassert)
            BigWorld.callback(8.0, _ensure_char)
            BigWorld.callback(12.0, _ensure_char)
        except Exception:
            pass
    return act


# module-level: run once on execfile (idempotent across re-execfile / churn)
_w("[BUILD-STAMP PROBLEM-004 uimain-character-handoff-rank-card-20260720-C]")
_w("\n================ cc_mainlobby render (Phase 1: unified stub) ================")
try:
    if not getattr(sys, '_ros_mainlobby_done', False):
        sys._ros_mainlobby_done = True
        render()
    else:
        _w("[render skipped: already done -> re-assert]")
        if _hide_fallback_character():
            try: _clear_character()
            except Exception: pass
        try:
            import Globals as _g
            try: _drop_select_character_ui(_g.uiMgr)
            except Exception: pass
            if _battle_flow_owns_screen():
                _w("[render re-assert skipped during battle flow]")
            elif 'UIMain' not in _active_ui(_g):
                render()
        except Exception:
            pass
except Exception as e:
    _w("[FATAL %r]\n%s" % (e, traceback.format_exc()))
_w("================ cc_mainlobby SETUP-RETURNED ================")
