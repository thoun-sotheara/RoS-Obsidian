# UIMain Runtime Ownership and Source-Chain Audit

Read-only runtime-source audit. This artifact documents findings only. No runtime source files were changed.

## Source-chain table

| Visual entry/item | Widget/container to controller/method | Data, RPC, callback, and runtime mutation | Exact evidence and safe filtering point |
|---|---|---|---|
| Events / Activity | `anchor-middle-left/entry/activities` -> native `UIMain.btn_func_list` -> `UIMain.onActivitiesPressEvent` -> `UIDtsActivity` | Native `on_enter` calls `player.base.queryAvailableActivity()` and `requestActivityLTInfo()`. The offline wrapper builds `avail` from `tables.DtsActivity`, requiring `isRelease=True`, `isPCShow=True`, `ONLINE_TIME <= now`, and `OFFLINE_TIME >= now`, then invokes genuine `onQueryAvailableActivity(avail)`. | Binding: `tools/servers/logs/CC_MAINLOBBY.txt:14742`. Wrapper/filter/callback: `tools/cc_mainlobby.py:3024-3080`, especially `3044-3072`. RPC: `tools/re/entities_out_OLD/803fa808.xml:20-25,46-48`. LT RPC/callback: `tools/re/entities_out_OLD/d2439da7.xml:35-40,58-65`. Native module hash `d30263cb`: `SCRIPT_NPK_FILEMAP.txt:2384`. **Safe filter:** copied availability dictionary at `cc_mainlobby.py:3050-3066`, before the genuine callback. Do not mutate the shipped table. |
| Welfare | `anchor-upper-right/common-entry/welfare` -> `UIMain.onWelfareBtnClicked` -> `UIWelfareController` | UI configuration opens the controller with integer `tabType=5`. Server contract: `queryAvailableWelfare` -> `onQueryAvailableWelfare(data, purchased)`, plus receive, bought, and update callbacks. Runtime only wraps `on_enter` for inventory logging. It does not fabricate a welfare response. | Binding: `CC_MAINLOBBY.txt:14757`. UI target/default: `tools/re/list/f4a270aa_2141.bin:134-152`. RPCs: `tools/re/entities_out_OLD/db847881.xml:17-46`. Wrapper: `tools/cc_mainlobby.py:2976-3019`. Native hash `45079ecb`: `SCRIPT_NPK_FILEMAP.txt:809`. **Safe filter:** controller callback result, not `UIMain.btn_func_list`. Current code intentionally preserves native Welfare. |
| Limited Welfare | `anchor-upper-right/common-entry/limit-welfare` -> `UIMain.onLimitWelfareBtnClicked` -> `UILimitWelfareController` | UI configuration opens the controller with string `tabType="100"`. Runtime only inventory-wraps `on_enter`; there is no local content replacement. | Binding: `CC_MAINLOBBY.txt:14758`. Config: `tools/re/list/f4a270aa_2141.bin:154-172`. Wrapper: `tools/cc_mainlobby.py:2976-3019`. Native hash `809fe110`: `SCRIPT_NPK_FILEMAP.txt:1484`. **Safe filter:** controller content/callback layer. Do not hide the common-entry parent. |
| Common-entry Share | `anchor-upper-right/common-entry/share/b-share` -> `UIMain.onMainShareEvent` | Enabled by `URGENT_SWITCH_ENABLE_SHARE=True`. | Binding: `CC_MAINLOBBY.txt:14759`. Switch: `tools/cc_mainlobby.py:1179-1191`. |
| Common-entry Valentine | `anchor-upper-right/common-entry/activity_valentine_full` -> `UIMain.onClickActivityValentine` | Native specialized activity panels. No project-side cloned UIMain widget or data replacement was found. | Binding: `CC_MAINLOBBY.txt:14763`. Native mappings: `UIDtsActivityValentineChina`, `SCRIPT_NPK_FILEMAP.txt:557`; `UIDtsActivityValentine`, `SCRIPT_NPK_FILEMAP.txt:2845`. |
| Main activity entrance state | Native right-top/function-entrance panels, relisted by the live UIMain instance | `_seed_entrance_switches()` forces `URGENT_SWITCH_ENABLE_NEW_PLAYER_TASK`, `URGENT_SWITCH_ENABLE_TIME_LIMIT_ACTIVITY_MAIN`, `URGENT_SWITCH_ENABLE_DAILY_ACTIVITY`, `EnableWelfare`, `EnableLimitPackage`, `URGENT_SWITCH_ENABLE_FREE_TREASURE_CHEST`, `EnableDtsAppearance`, `SysEnableProfile`, `PCEnableMode`, `EnableNewPCSetting`, and `URGENT_SWITCH_ENABLE_SHARE`. `_seed_open_activities()` seeds `Globals.MainEntranceOpenActivities` with `JUMP_MONTHLY_BENEFIT`, `JUMP_CARNIVAL_MISSION`, `JUMP_LUCKY_CARNIVAL`, and `JUMP_NEW_PLAYER_TASK`; fallback IDs are `992`, `8`, `301`, `408`, with expiry `now + 30 days`. The live UIMain then receives `SendMessage('onMainEntranceOpenStateChange')`. | Switches: `tools/cc_mainlobby.py:1173-1192`. Open-state seed: `1220-1232`. Installed before UIMain: `8022-8027`. Genuine relist callback: `8245-8251`. **Safe filter:** select IDs in the copied `MainEntranceOpenActivities` dictionary before callback. Avoid broad widget hiding. |
| Store | `anchor-middle-left/entry/mall` -> `UIMain.onMallEvent` -> `UIMallController` | Button and underlying widget are forced visible, touch-enabled, enabled, and bright. A direct listener is installed. Fallback enters `UIMallController` through `uiMgr.enter_ui`. | Binding: `CC_MAINLOBBY.txt:14745`. Controller fallback/wrapper: `tools/cc_mainlobby.py:1875-1923`. Direct mutation/listener: `1932-1979`. |
| Appearance | `anchor-middle-left/entry/change_clothes` -> `UIMain.onChangeClothesPressEvent` -> `UIDtsAppearanceMainController` | Button and underlying widget receive the same visible/touch/enabled/bright repair and a direct listener. Controller fallback uses `uiMgr.enter_ui`. | Binding: `CC_MAINLOBBY.txt:14743`. Controller fallback/wrapper: `tools/cc_mainlobby.py:2041-2090`. Widget mutation: `2099-2136`. |
| Commander | `anchor-middle-left/commander/commander_btn` -> missing `UIMain.onCommanderBtnEvent` delegated to `self.uiModes.onCommanderBtnEvent` | Despite the delegate repair, this widget is explicitly hidden and disabled. This is the only named UIMain entrance currently removed. | Binding: `CC_MAINLOBBY.txt:14767`. Delegate: `tools/cc_mainlobby.py:1780-1801`. Hide/disable: `1282-1315`. |
| Announcement | Optional `UIAnnounce` | `_enter_companions()` contains a possible `uiMgr.enter_ui('UIAnnounce')` route, but the baseline does not invoke that helper. Any active `UIAnnounce` is removed with both `leave_ui` and `destroy_ui`. | Possible enter list: `tools/cc_mainlobby.py:7986-8004`. Baseline skip: `8127-8133`. Removal list/operations: `686-704`. Post-enter removal: `8119-8120`. Repeated removal: `8167-8169,8351`. Native hash `6d2077f9`: `SCRIPT_NPK_FILEMAP.txt:1264`. |
| Member, profile, level, rank | Native UIMain member/profile widgets | Runtime replays `_init_ui_widgets`, `_refresh_members`, `_init_profile`, `updateLevel`, and `_init_self_ui`. | `tools/cc_mainlobby.py:8146-8188`. |
| Coin, diamond, third currency | `panelCoin`, `panelDiamond`, `anchor-upper-left/profile/panel_latin` | Calls `onCurrencyChanged(-1)`, sets GP/YUANBAO using `setCurrencyWithOwned`, and hides the Latin publisher balance panel. | `tools/cc_mainlobby.py:8189-8232`. |
| Nameplate | Native member player-info position | Replays `initMemberInfoPosition` or `updateMemberInfoPosition` after scene/camera readiness. | `tools/cc_mainlobby.py:8262-8275`. |
| Hall-state-driven entries | Global hall gate state consumed by native lobby branches | Uses genuine setters where available, otherwise directly sets `Globals.hallSceneReady=True` and `Globals.isInHall=True`. This OLD build does not expose the newer touch-filter API. | `tools/cc_mainlobby.py:1319-1359`. Runtime confirmation: `CC_MAINLOBBY.txt:14735`. |
| Generated/cloned widgets | No new UIMain-root lobby button is cloned. Native CSB widgets are mutated or rebuilt. The only explicit clone found is beneath Appearance Workshop: `DtsAppearanceRightTabPanel`, `tabPanelListViewPath='workShopPanel/tabPanel/tabListView'`, `clonedTabBtn='reuseable/tabBtn'`. | Components are dynamically attached through `gameObject.AddComponent`; callbacks come from each native panel module. Evidence: `tools/cc_mainlobby.py:5880-5928,5975-6108`; explicit cloned tab: `6072-6086`. |

## Scheduled and asynchronous ownership

- `_genuine_cull` runs at **0.5, 1.2, 2.5, 4.0, 6.5, and 9.0 seconds**. Each pass can reassert hall flags, remove overlays, replay member/profile/currency state, hide `panel_latin`, fire `onMainEntranceOpenStateChange`, rebind Store and Appearance, and reposition the nameplate. Evidence: `tools/cc_mainlobby.py:8146-8336`.
- `_reassert` runs at **0.6 and 2.0 seconds**. It re-enters UIMain if absent and removes lobby overlays. Evidence: `tools/cc_mainlobby.py:8338-8353,8400-8403`.
- `_ensure_char` runs at **8.0 and 12.0 seconds** and rebuilds the lobby survivor when its visible model is missing. Evidence: `tools/cc_mainlobby.py:8354-8405`.
- Re-execution is idempotent through `sys._ros_mainlobby_done`; it rerenders only when UIMain is absent and battle flow does not own the screen. Evidence: `tools/cc_mainlobby.py:8411-8430`.

## Native ownership boundary and complete observed binding catalog

Native `ui.UIMain` remains encrypted in this tree and maps to script hash `45840296` at `SCRIPT_NPK_FILEMAP.txt:814`. Its runtime `btn_func_list` was introspected successfully. The complete observed catalog is contiguous at `tools/servers/logs/CC_MAINLOBBY.txt:14736-14767` and contains:

- Return
- Friend
- Auto-match on/off
- Random-match on/off
- Activities
- Change Clothes
- Rank
- Mall
- Competition
- CC Live
- Settings
- Spirit
- Gift Exchange
- Survey
- Assistant
- Invite Friend
- Voice, voice-listen, and quick-message controls
- Welfare
- Limited Welfare
- Main Share
- Group Share
- Quest
- Profile
- Valentine activity
- Personal costume share
- Occupation selection
- FPS DLC download
- Commander

No additional project-side creation of a UIMain-root widget was found. Runtime project ownership consists of switch/open-state seeding, callback replay, targeted widget state/listener repair, targeted hiding/removal, native refresher replay, and scheduled reassertion described above.
