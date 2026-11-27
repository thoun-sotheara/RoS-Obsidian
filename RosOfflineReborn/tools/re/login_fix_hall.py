# -*- coding: utf-8 -*-
# login_fix_hall.py -- Unified Master Client Hook & PLAY Handler for Offline RoS.
# Runs in-game (embedded Python 2.7) inside ros.exe.

import os
import sys
import gc
import json
import time
import types
import hashlib
import traceback

def _get_tools_dir():
    target = r"D:\Game\RosOfflineReborn\tools"
    if os.path.exists(target):
        return target
    if '__file__' in globals() and __file__:
        d = os.path.dirname(os.path.abspath(__file__))
        if os.path.basename(d).lower() in ('re', 'servers'):
            return os.path.dirname(d)
        return d
    return target

_TOOLS_DIR = _get_tools_dir()
if _TOOLS_DIR not in sys.path:
    sys.path.insert(0, _TOOLS_DIR)
_LOG = os.path.join(_TOOLS_DIR, 'servers', 'logs', 'LOGIN_FIX_OLD.txt')
_SERVER_DIR = os.environ.get('ROS_SERVER_DIR')
_SESSION_FILE = os.path.join(_SERVER_DIR, 'data', 'current_session.json') if _SERVER_DIR else None

def _load_login_bridge():
    bridge = getattr(sys, '_ros_login_bridge', None)
    if bridge is None:
        path = os.path.join(_TOOLS_DIR, 'login_bridge.py')
        bridge = {'__file__': path}
        execfile(path, bridge)
        sys._ros_login_bridge = bridge
    return bridge

def _wlog(m):
    try:
        with open(_LOG, 'a') as f:
            f.write('[hall-master] ' + str(m) + '\n')
    except Exception:
        pass

_wlog('=================================================================')
_wlog('=== UNIFIED LOGIN_FIX_HALL (DIAGNOSTIC & PLAY HOOK) RUNNING ===')
_wlog('=================================================================')

# ============================================================================
# 0. RESOLVE ACTIVE USERNAME & NICKNAME
# ============================================================================
def _get_user_info():
    username = 'Embege'
    nickname = 'Embege'
    
    # 1. Try current_session.json
    try:
        if _SESSION_FILE and os.path.exists(_SESSION_FILE):
            with open(_SESSION_FILE, 'r') as sf:
                sdata = json.loads(sf.read().strip() or '{}')
                if sdata.get('nickname'):
                    nickname = sdata['nickname']
                elif sdata.get('username'):
                    nickname = sdata['username']
                if sdata.get('username'):
                    username = sdata['username']
    except Exception:
        pass

    # 2. Try environment variables
    env_u = os.environ.get('ROS_USERNAME', '').strip()
    if env_u:
        username = env_u
        if nickname == 'Embege':
            nickname = env_u

    # 3. Try user_info.txt
    for p in (r"D:\Game\RosOfflineReborn\Documents\user_info.txt",
              r"D:\Game\RosOfflineReborn\ros\Documents\user_info.txt"):
        if os.path.exists(p):
            try:
                with open(p, 'r') as uf:
                    udata = json.loads(uf.read().strip() or '{}')
                    if udata.get('playerNickname'):
                        nickname = udata['playerNickname']
                    if udata.get('playerAccount'):
                        username = udata['playerAccount']
                    break
            except Exception:
                pass

    return username, nickname

_USERNAME, _NICKNAME = _get_user_info()
_wlog('[user-info] Resolved active user: username=%s, nickname=%s' % (_USERNAME, _NICKNAME))

# ============================================================================
# 1. OFFLINE CHANNEL STUB & ENGINE SETTINGS
# ============================================================================
try:
    import Globals
    Globals.useQuickLogin = True
    Globals.loginConfirmed = True
    _ch = getattr(Globals, 'channel', None)
    if _ch is None or getattr(_ch, '_ros_offline_stub', False):
        class _OfflineChannelStub(object):
            _ros_offline_stub = True
            name = 'local'
            distribution_channel = 'local'
            sdk_version = '1.0'

            def get_prop_str(self, *a, **k):
                return ''

            def get_prop_int(self, *a, **k):
                return 0

            def has_feature(self, *a, **k):
                return False

            def has_permission(self, *a, **k):
                return False

            def get_auth_type(self, *a, **k):
                return 0

            def set_prop_str(self, *a, **k):
                return None

            def set_prop_int(self, *a, **k):
                return None

            def set_user_info(self, *a, **k):
                return None

            def game_login_success(self, *a, **k):
                return None

            def __getattr__(self, k):
                return lambda *a, **k: ''

        Globals.channel = _OfflineChannelStub()
        _wlog('Installed Globals.channel offline stub')
except Exception:
    _wlog('channel-stub error:\n' + traceback.format_exc())

# ============================================================================
# 2. NEUTRALIZE CHANNELHELPER UID WATCHDOG & SYSTEMJUMPTIP
# ============================================================================
try:
    for _chn in ("helpers.channel.channel_helper", "channel_helper"):
        _chm = sys.modules.get(_chn)
        if _chm is not None and hasattr(_chm, "ChannelHelper"):
            _CH = _chm.ChannelHelper
            _CH.onCheckPlayerUID = classmethod(lambda cls, *a, **k: None)
            _wlog('Neutralized ChannelHelper.onCheckPlayerUID')
            break
except Exception:
    pass

try:
    import Globals
    if getattr(Globals, 'uiMgr', None):
        Globals.uiMgr.systemJumpTip = lambda *a, **k: None
        Globals.uiMgr.__class__.systemJumpTip = lambda *a, **k: None
        _wlog('Suppressed uiMgr.systemJumpTip')
except Exception:
    pass

# ============================================================================
# 3. ENGINE ASSET HOTFIXES
# ============================================================================
try:
    import helpers.character_scene as cs
    if hasattr(cs, 'HallScene'):
        cs.HallScene.cameraPhase = 0
        cs.HallScene.cameraPhaseTarget = 0
        _orig_initDress = getattr(cs.HallScene, 'initDressInfo', None)
        if _orig_initDress and not getattr(_orig_initDress, '_safe_wrapped', False):
            def _safe_initDressInfo(self, *a, **k):
                try:
                    return _orig_initDress(self, *a, **k)
                except Exception:
                    return None
            _safe_initDressInfo._safe_wrapped = True
            cs.HallScene.initDressInfo = _safe_initDressInfo
        _wlog('HallScene cameraPhase + initDressInfo patched')
except Exception as e:
    _wlog('HallScene patch err: %r' % e)

try:
    import ui.UISelectCharacter as usc_mod
    if hasattr(usc_mod, 'UISelectCharacter'):
        if not hasattr(usc_mod.UISelectCharacter, 'normal_idle'):
            usc_mod.UISelectCharacter.normal_idle = 'login_idle_sp_01'
        _wlog('UISelectCharacter normal_idle patched')
except Exception as e:
    _wlog('UISelectCharacter patch err: %r' % e)

try:
    import ui.UIMain as uimain_mod
    if hasattr(uimain_mod, 'UIMain'):
        _orig_owd = getattr(uimain_mod.UIMain, '_on_widget_destroy', None)
        if _orig_owd and not getattr(_orig_owd, '_safe_wrapped', False):
            def _safe_on_widget_destroy(self, *a, **k):
                try:
                    return _orig_owd(self, *a, **k)
                except Exception:
                    return None
            _safe_on_widget_destroy._safe_wrapped = True
            uimain_mod.UIMain._on_widget_destroy = _safe_on_widget_destroy
        _wlog('UIMain._on_widget_destroy wrapped')
except Exception as e:
    _wlog('UIMain patch err: %r' % e)

# ============================================================================
# 4. DISMISS LOGIN UI OVERLAYS
# ============================================================================
def _dismiss_all_login_uis():
    _wlog('[cleanup] Dismissing all login UI overlays...')
    try:
        import Globals
        mgr = getattr(Globals, 'uiMgr', None)
        if mgr is not None:
            login_uis = (
                'UILogin', 'UILoginLoop', 'UIServerList',
                'UIFollowonFacebook', 'UILanguageBtn', 'UIFxOpenGeneralTypeTwo',
                'UILoading', 'UILoadingPanel', 'UIMsgBox'
            )
            for nm in login_uis:
                try:
                    if hasattr(mgr, 'leave_ui'):
                        mgr.leave_ui(nm)
                except Exception:
                    pass
                try:
                    if hasattr(mgr, 'destroy_ui'):
                        mgr.destroy_ui(nm)
                except Exception:
                    pass
    except Exception:
        pass

    try:
        ui = sys.modules.get('ui.UILogin')
        UIL = getattr(ui, 'UILogin', None) if ui else None
        if UIL is not None:
            for obj in gc.get_objects():
                try:
                    if isinstance(obj, UIL):
                        if hasattr(obj, 'close') and callable(obj.close):
                            obj.close()
                        if hasattr(obj, 'setVisible') and callable(obj.setVisible):
                            obj.setVisible(False)
                        p = getattr(obj, 'panel', None)
                        if p is not None and hasattr(p, 'setVisible'):
                            p.setVisible(False)
                except Exception:
                    pass
    except Exception:
        pass
    _wlog('[cleanup] Login UIs dismissed')

# ============================================================================
# 5. PLAY ACTION TRIGGER & SEAMLESS TRANSITION TO LOBBY
# ============================================================================
def _do_play_action(source='unknown'):
    if getattr(sys, '_ros_play_triggered', False):
        return
    sys._ros_play_triggered = True

    _wlog('***************************************************************')
    _wlog('>>> [PLAY BUTTON TRIGGERED] via [%s] <<<' % source)
    _wlog('***************************************************************')

    target_mode = os.environ.get('ROS_CLIENT_FALLBACK', '').strip().lower()
    if not target_mode and _SESSION_FILE and os.path.exists(_SESSION_FILE):
        try:
            with open(_SESSION_FILE, 'r') as sf:
                sdata = json.loads(sf.read().strip() or '{}')
            target_mode = sdata.get('fallback_mode', '').strip().lower()
        except Exception:
            pass

    if not target_mode:
        for p in (r"D:\Game\RosOfflineReborn\Documents\user_info.txt",
                  r"D:\Game\RosOfflineReborn\ros\Documents\user_info.txt"):
            if os.path.exists(p):
                try:
                    with open(p, 'r') as uf:
                        udata = json.loads(uf.read().strip() or '{}')
                    if udata.get('playerNickname', '').strip():
                        target_mode = 'uimain'
                        break
                except Exception:
                    pass

    if not target_mode:
        target_mode = 'uimain'

    _wlog('[play-trigger] Target Mode = %s' % target_mode)

    state = {
        'target_mode': target_mode,
        'attempts': 0,
        'started_at': time.time(),
        'next_connect_at': 0.0,
        'connect_monitor': None,
    }
    sys._ros_play_state = state

    def _clear_connect_guard():
        cm = state.get('connect_monitor')
        if cm is not None:
            try:
                _load_login_bridge()['clear_local_connect'](cm)
            except Exception:
                _wlog('[play-trigger] Could not clear LoginApp connect guard:\n%s'
                      % traceback.format_exc())

    def _fail(reason):
        _wlog('[play-trigger] Login transition failed: %s' % reason)
        _clear_connect_guard()
        sys._ros_play_triggered = False
        try:
            del sys._ros_play_state
        except Exception:
            pass

    def _server_player():
        try:
            import BigWorld
            player = BigWorld.player()
        except Exception:
            return None
        try:
            from Athlete import PlayerAthlete
        except Exception:
            PlayerAthlete = None
        try:
            bridge = _load_login_bridge()
            return player if bridge['is_server_player'](player, PlayerAthlete) else None
        except Exception:
            _wlog('[play-trigger] Could not verify BaseApp player:\n%s'
                  % traceback.format_exc())
            return None

    def _enter_lobby(player):
        dest_name = 'cc_athlete_hall.py' if target_mode == 'uimain' else 'cc_show.py'
        dest_file = os.path.join(_TOOLS_DIR, dest_name)
        _wlog('[play-trigger] BaseApp player ready: %s; target script: %s'
              % (type(player).__name__, dest_file))
        try:
            _dismiss_all_login_uis()
            execfile(dest_file, {})
            _wlog('[play-trigger] %s successfully executed!' % dest_file)
        except Exception as e:
            _wlog('[play-trigger] Script execution failed: %r\n%s'
                  % (e, traceback.format_exc()))
            _fail('lobby script failed')

    def _progress():
        if getattr(sys, '_ros_play_state', None) is not state:
            return

        player = _server_player()
        if player is not None:
            _clear_connect_guard()
            _enter_lobby(player)
            return

        now = time.time()
        if now >= state['next_connect_at']:
            try:
                import helpers.ConnectMonitor as CM
                cm = CM.ConnectMonitor.getInstance()
                state['connect_monitor'] = cm
                started, _ = _load_login_bridge()['connect_local_server'](
                    cm,
                    _USERNAME,
                    host='127.0.0.1',
                    port=20013,
                    server_name=os.environ.get('ROS_SERVER_NAME', 'local'),
                    group_id='10001',
                )
                if started:
                    state['attempts'] += 1
                    _wlog('[play-trigger] Local LoginApp dial initiated (attempt %d, %s:20013)'
                          % (state['attempts'], '127.0.0.1'))
                else:
                    _wlog('[play-trigger] LoginApp dial suppressed; connection attempt is still pending')
            except Exception:
                state['attempts'] += 1
                _wlog('[play-trigger] LoginApp dial attempt %d failed:\n%s'
                      % (state['attempts'], traceback.format_exc()))
            state['next_connect_at'] = now + 2.5

        if now - state['started_at'] >= 40.0:
            _fail('no server PlayerAvatar/PlayerAthlete after 40s waiting for LoginApp')
            return

        try:
            import BigWorld
            BigWorld.callback(0.5, _progress)
        except Exception:
            _wlog('[play-trigger] Could not schedule login/player monitor:\n%s'
                  % traceback.format_exc())
            _fail('BigWorld callback unavailable')

    try:
        import BigWorld
        BigWorld.callback(0.0, _progress)
    except Exception:
        _wlog('[play-trigger] Could not start LoginApp transition:\n%s'
              % traceback.format_exc())
        _fail('BigWorld callback unavailable')

# ============================================================================
# 6. DIRECT HOOKING & USERNAME DISPLAY ON UILOGIN
# ============================================================================
def _bind_widget_events(widget, widget_name):
    if widget is None:
        return
    try:
        if hasattr(widget, 'setTouchEnabled'):
            widget.setTouchEnabled(True)
        if hasattr(widget, 'setEnabled'):
            widget.setEnabled(True)
        if hasattr(widget, 'setBright'):
            widget.setBright(True)
        if hasattr(widget, 'setVisible'):
            widget.setVisible(True)

        def _on_touch(sender, event=2):
            _wlog('[TOUCH-EVENT] Widget %s touched: sender=%r event=%r' % (widget_name, sender, event))
            # 0=BEGAN, 1=MOVED, 2=ENDED, 3=CANCELED
            if event in (2, 0, None) or str(event) in ('2', '0'):
                _do_play_action('widget-touch.' + widget_name)

        def _on_click(sender=None):
            _wlog('[CLICK-EVENT] Widget %s clicked: sender=%r' % (widget_name, sender))
            _do_play_action('widget-click.' + widget_name)

        if hasattr(widget, 'addTouchEventListener'):
            widget.addTouchEventListener(_on_touch)
            _wlog('Bound addTouchEventListener to %s' % widget_name)
        if hasattr(widget, 'addClickEventListener'):
            widget.addClickEventListener(_on_click)
            _wlog('Bound addClickEventListener to %s' % widget_name)
    except Exception as e:
        _wlog('Failed to bind widget %s: %r' % (widget_name, e))

def _patch_uilogin():
    ui = sys.modules.get('ui.UILogin')
    UIL = getattr(ui, 'UILogin', None) if ui else None
    if UIL is None:
        return

    # 1. Hook UILogin class methods
    def _hooked_onLoginBtnTouch(self, *a, **k):
        _wlog('[PLAY-TOUCH] UILogin.onLoginBtnTouch invoked! args=%r' % (a,))
        _do_play_action('UILogin.onLoginBtnTouch')
        return None
    UIL.onLoginBtnTouch = _hooked_onLoginBtnTouch

    def _hooked_startLogin(self, *a, **k):
        _wlog('[PLAY-TOUCH] UILogin.startLogin invoked! args=%r' % (a,))
        _do_play_action('UILogin.startLogin')
        return None
    UIL.startLogin = _hooked_startLogin

    def _hooked_doLoginGame(self, *a, **k):
        _wlog('[PLAY-TOUCH] UILogin.doLoginGame invoked! args=%r' % (a,))
        _do_play_action('UILogin.doLoginGame')
        return None
    UIL.doLoginGame = _hooked_doLoginGame

    # 2. Iterate instances
    u_name, n_name = _get_user_info()

    for obj in gc.get_objects():
        try:
            if isinstance(obj, UIL):
                # Set account data
                setattr(obj, 'playerAccount', u_name)
                setattr(obj, 'playerNickname', n_name)
                setattr(obj, 'defaultServerName', 'local')
                setattr(obj, 'defaultZoneName', 'local')
                setattr(obj, 'isLogin', True)

                # Set server text with username: e.g. "local  (Embege)"
                display_label = "local  (%s)" % n_name
                txt = getattr(obj, 'server_name_txt', None)
                if txt is not None and hasattr(txt, 'setString'):
                    try:
                        txt.setString(display_label)
                    except Exception:
                        pass

                # Set username input widget if present
                uinput = getattr(obj, 'username_input', None)
                if uinput is not None:
                    try:
                        if hasattr(uinput, 'setString'):
                            uinput.setString(n_name)
                        if hasattr(uinput, 'setText'):
                            uinput.setText(n_name)
                        if hasattr(uinput, 'setVisible'):
                            uinput.setVisible(True)
                    except Exception:
                        pass

                # Bind direct methods on the instance
                def _inst_lbt(*a, **k):
                    _wlog('[PLAY-TOUCH] inst.onLoginBtnTouch invoked! args=%r' % (a,))
                    _do_play_action('inst.onLoginBtnTouch')
                    return None
                obj.onLoginBtnTouch = _inst_lbt

                def _inst_sl(*a, **k):
                    _wlog('[PLAY-TOUCH] inst.startLogin invoked! args=%r' % (a,))
                    _do_play_action('inst.startLogin')
                    return None
                obj.startLogin = _inst_sl

                def _inst_dlg(*a, **k):
                    _wlog('[PLAY-TOUCH] inst.doLoginGame invoked! args=%r' % (a,))
                    _do_play_action('inst.doLoginGame')
                    return None
                obj.doLoginGame = _inst_dlg

                # Direct binding to inst.login_btn
                if hasattr(obj, 'login_btn') and obj.login_btn is not None:
                    _bind_widget_events(obj.login_btn, 'inst.login_btn')

                # Bind to any other potential login/play widgets on obj
                for attr_name in ('login_btn', 'btn_login', 'play_btn', 'btn_play', 'start_btn', 'btn_start'):
                    w = getattr(obj, attr_name, None)
                    if w is not None and w is not getattr(obj, 'login_btn', None):
                        _bind_widget_events(w, 'inst.' + attr_name)

                # Bind on panel attributes if present
                p = getattr(obj, 'panel', None)
                if p is not None:
                    for attr_name in dir(p):
                        if any(k in attr_name.lower() for k in ('login', 'play', 'start')):
                            w = getattr(p, attr_name, None)
                            if w is not None and hasattr(w, 'setTouchEnabled'):
                                _bind_widget_events(w, 'panel.' + attr_name)

                # Rebuild WidgetTouchBinding
                add = getattr(obj, '_add_btn_binder', None)
                if callable(add):
                    try: add()
                    except Exception: pass
        except Exception:
            pass

_patch_uilogin()

# ============================================================================
# 7. ACTIVE MONITOR (PERIODIC HOOK & SERVER NAME SYNC)
# ============================================================================
def _maintain_login_state(tick=0):
    if getattr(sys, '_ros_play_triggered', False):
        return

    try:
        _patch_uilogin()
    except Exception:
        pass

    if tick < 200:
        try:
            import BigWorld
            BigWorld.callback(0.5, lambda: _maintain_login_state(tick + 1))
        except Exception:
            pass

try:
    import BigWorld
    BigWorld.callback(0.5, lambda: _maintain_login_state(1))
    _wlog('Active login monitor loop scheduled')
except Exception as e:
    _wlog('Failed to schedule monitor loop: %r' % e)

_wlog('=== UNIFIED LOGIN_FIX_HALL SETUP FINISHED ===')
