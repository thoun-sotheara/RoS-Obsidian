# Static UIMain Inventory

Read-only audit of decoded scripts, runtime logs, `btn_func_list`, UI metadata, and widget paths. This report distinguishes widgets/components beneath the classic `UIMain` root from independently managed UI residents. No game or runtime source was modified.

## Classification

- **ROOT**: widget/component beneath `ui.UIMain.UIMain` and its `MainScene.csb` hierarchy.
- **MANAGER**: independently registered and entered by name through `uiMgr`.
- **OPENED**: separate controller launched from a root button, not resident by default.
- Unless noted otherwise, root handlers below are owned by `ui.UIMain.UIMain`.

Classic lobby resource: `ui/out_game/ui_main_v2/csd/MainScene.csb`, over hall map 20 / `scene/hall`; evidence `docs/MASTER_SPEC.md:50-57`.

## Native UIMain `btn_func_list` entries

Primary evidence for every row: `tools/servers/logs/CC_MAINLOBBY.txt`.

| Line | Exact root widget path | Handler | Opened target / note |
|---:|---|---|---|
| 14736 | `anchor-upper-right/return` | `onReturnEvent` | Destination unresolved |
| 14737 | `anchor-middle-left/entry/friend` | `onFriendEvent` | `UIFriendship`; inventory line 14830 |
| 14738 | `anchor-auto-match/auto-match/state-on` | `onAutoMatchStateChange` | `turn-on=False` |
| 14739 | `anchor-auto-match/auto-match/state-off` | `onAutoMatchStateChange` | `turn-on=True` |
| 14740 | `anchor-auto-match/random-match/state-on` | `onRandomMatchStateChange` | `turn-on=False` |
| 14741 | `anchor-auto-match/random-match/state-off` | `onRandomMatchStateChange` | `turn-on=True` |
| 14742 | `anchor-middle-left/entry/activities` | `onActivitiesPressEvent` | `UIDtsActivity`; lines 14780, 14830 |
| 14743 | `anchor-middle-left/entry/change_clothes` | `onChangeClothesPressEvent` | `UIDtsAppearanceMainController`; line 14830; badge metadata `tools/re/list/10765a80_137.bin:77-80` |
| 14744 | `anchor-middle-left/entry/rank` | `onRankEvent` | `UIRankList` / `UINationalRank`; line 14830 |
| 14745 | `anchor-middle-left/entry/mall` | `onMallEvent` | `UIMallController`; line 14830; badge metadata `tools/re/list/10765a80_137.bin:67-70` |
| 14746 | `anchor-middle-left/entry/competition` | `onCompetitionEvent` | Destination unresolved |
| 14747 | `anchor-upper-right/top-navigator/btn_cclive` | `onBtnCCLiveTouch` | `UICCLive`; line 14830 |
| 14748 | `anchor-upper-right/top-navigator/setting` | `onSettingClick` | `UISettingForPC` / `UISettings`; lines 14777-14778 |
| 14749 | `anchor-upper-right/top-navigator/spirit` | `onSpiritClick` | Destination unresolved |
| 14750 | `anchor-upper-right/top-navigator/gift` | `onGiftExchangeEvent` | `UIGift`; line 14830 |
| 14751 | `anchor-upper-right/top-navigator/survey` | `onDtsSurveyBtnEvent` | Destination unresolved |
| 14752 | `anchor-upper-right/top-navigator/assistant` | `onAssistantBtnEvent` | `UIAssistant`; line 14830 |
| 14753 | `anchor-upper-right/invite` | `onInviteFriendEvent` | Likely `UIMainBattleGroundInvite`; class present line 14830, direct target not captured |
| 14754 | `anchor-bottom-left/chat/btn_ccvoice` | `onBtnCCVoice` | Voice control |
| 14755 | `anchor-bottom-left/chat/btn_ccvoice_lis` | `onBtnCCVoiceLis` | Voice-listen control |
| 14756 | `anchor-bottom-left/chat/btn_quick_message` | `onBtnQuickMessage` | Quick-message UI |
| 14757 | `anchor-upper-right/common-entry/welfare` | `onWelfareBtnClicked` | `UIWelfareController`; line 14830 |
| 14758 | `anchor-upper-right/common-entry/limit-welfare` | `onLimitWelfareBtnClicked` | `UILimitWelfareController`; line 14830 |
| 14759 | `anchor-upper-right/common-entry/share/b-share` | `onMainShareEvent` | Share flow; `UIMainBattleGroundShare` archive module `SCRIPT_NPK_FILEMAP.txt:414` |
| 14760 | `anchor-upper-left/groupphoto_share/share` | `onGroupShareEvent` | Group-photo share |
| 14761 | `anchor-upper-left/btn_quest` | `onEnterQuest` | Quest flow |
| 14762 | `anchor-upper-left/profile` | `onProfileEvent` | Profile flow |
| 14763 | `anchor-upper-right/common-entry/activity_valentine_full` | `onClickActivityValentine` | Conditional event |
| 14764 | `anchor-center/member-1/player-info/b-share` | `onPersonalCostumeShare` | Self-card costume share |
| 14765 | `anchor-center/member-1/player-info/occupation` | `onChooseCareer` | `UIDtsOccupationController`; line 14830 |
| 14766 | `anchor-upper-left/fpsDLC/bg` | `onFPSDLCDownloadBtnEvent` | Conditional DLC flow |
| 14767 | `anchor-middle-left/commander/commander_btn` | `onCommanderBtnEvent` | Binding names UIMain; missing implementation delegated to resident `UIModes` by `tools/cc_mainlobby.py:1780-1801`; patch confirmed `CC_MAINLOBBY.txt:14727` |

These rows prove bindings, not simultaneous visibility. Activity, team, publisher, voice, DLC, and feature-switch state may hide individual entries.

## Additional visible ROOT controls outside the 32-row block

| Exact root path | Handler owner / purpose | Evidence |
|---|---|---|
| `anchor-bottom-right/go` | `UIMainBattleGroundTeam` / `UIModes.onGoEvent` | `tools/cc_mainlobby.py:2889-2892`; runtime `CC_MAINLOBBY.txt:14730` |
| `anchor-bottom-right/ready` | `UIMainBattleGroundTeam` / `UIModes.onReadyEvent` | `tools/cc_mainlobby.py:2892`; runtime line 14731 |
| `anchor-bottom-right/undo-ready` | `UIMainBattleGroundTeam` / `UIModes.onUndoReadyEvent` | `tools/cc_mainlobby.py:2893`; runtime line 14732 |
| `anchor-upper-middle/match/cancel` | `UIBattleGroundsMatchTimer.onMatchCancelEvent` | `tools/cc_mainlobby.py:2894`; runtime line 14733 |
| `anchor-upper-middle/match/time-elapsed` | Match-time display | `tools/cc_mainlobby.py:2365-2369` |
| `anchor-upper-middle/match/time-predicted/amount` | Predicted-time display | `tools/cc_mainlobby.py:2421-2425` |
| `miniChatBox/ChatHistory` | `UIMain.onMiniBoxClick` -> `showChatBox` | `tools/cc_mainlobby.py:8283-8286` |
| `anchor-upper-left/profile/panel_latin` | Publisher balance display | `tools/cc_mainlobby.py:8214-8221` |

## ROOT resident children/components

These belong to the UIMain hierarchy or its component graph. They are not proven separate `uiMgr` residents.

| Component | Function | Evidence |
|---|---|---|
| `UIModes` | Mode/member state, Start/Ready and Commander behavior | `CC_MAINLOBBY.txt:14730-14732`; `tools/cc_mainlobby.py:1780-1801` |
| `UIMainBattleGroundTeam` | Owns Go/Ready/Undo-ready widgets | `tools/cc_mainlobby.py:2889-2894` |
| `UIBattleGroundsMatchTimer` | Match display and cancel component | `CC_MAINLOBBY.txt:14718-14719,14733-14734`; class inventory line 14830 |
| `UIMainDailyActivity` | Embedded daily activity lifecycle | Executes during UIMain creation at `CC_MAINLOBBY.txt:14897-14908`; module `SCRIPT_NPK_FILEMAP.txt:395` |
| `UIMainFunctionEntrance` | Dynamically builds top navigation | `tools/cc_athlete_hall.py:602-633`; `tools/cc_fix_settings.py:3-61` |
| Member/self-card hierarchy | Self profile, occupation, sharing, team slots under `anchor-center/member-1/player-info` | `CC_MAINLOBBY.txt:14764-14765`; layout/cull `tools/cc_mainlobby.py:8140-8144` |
| Mini-chat child | Collapsed resident chat surface beneath `miniChatBox` | `tools/cc_mainlobby.py:8283-8286` |
| `UIMainBattleGroundShare` | UIMain-related share module/component | `SCRIPT_NPK_FILEMAP.txt:414` |
| `UIMainInGameWildRemindPanel` | Archived UIMain reminder component | `SCRIPT_NPK_FILEMAP.txt:524`; normal-lobby instantiation unproven |

Regression evidence confirms that retaining only the manager-level `UIMain` object while destroying other child state breaks initialization, input, profile/member state, and rendering: `docs/DECISIONS.md`, **Preserve required UIMain resident components; clean only identified overlays**.

## Separate UI-MANAGER residents and companions

`tools/cc_mainlobby.py:7986-8004` explicitly enters these by name through `uiMgr`, proving they are separate manager residents rather than UIMain-root children:

| Manager UI | Relationship/status |
|---|---|
| `UIDtsChat` | Full hall chat panel; sets `Globals.UIChat`. Its `_get_ui` pulls VoiceTip and Templates; `tools/cc_mainlobby.py:7987-7989`. |
| `UIChatMsgTemplates` | Chat template companion. |
| `UIVoiceTip` | Voice-tip companion. |
| `UIAnnounce` | Announcement overlay; separately removable. |
| `UIMainActionAndEmoji` | Hall action/emote companion. |
| `UIHallActive` | Named as a separate hall resident in teardown lists; `tools/battle_hybrid.py:71-72`; clean baseline activation unproven. |
| `UIHallLeftDownButton` | Named as a separate hall resident in teardown lists; same evidence and limitation. |

The audited baseline deliberately skipped chat, voice, announcement, and action companions: `tools/cc_mainlobby.py:8127-8133`; runtime `CC_MAINLOBBY.txt:14915`. `UIAnnounce` was explicitly removed as an overlay at runtime line 14913.

## OPENED controllers, not baseline residents

The controller inventory at `CC_MAINLOBBY.txt:14777-14780,14830` includes:

`UIMallController`, `UIDtsAppearanceMainController`, `UIDtsActivity`, `UIFriendship`, `UIRankList`, `UINationalRank`, `UIWelfareController`, `UILimitWelfareController`, `UIGift`, `UIAssistant`, `UICCLive`, `UIDtsOccupationController`, `UISettingForPC`, and `UISettings`.

These are separate screens/controllers opened from UIMain entries. Their presence in imports or class inventories does not make them resident before activation.

## Separate overlays, not UIMain children

`UILoading`, `UILoadingPanel`, `UILoadingScene`, `UIAdvertisementCenter`, `UIFirstPayEntrance`, `UIAnnounce`, `UIDialog`, `UICommonConfirm`, `UIMessageBox`, `UISelectCharacter`, and `UILogin` are separate route UIs or overlays. Cleanup policy: `tools/re/cleanup_lobby_overlays.py:19-37`; runtime removal: `CC_MAINLOBBY.txt:14913,14956-14969`.

## Candidates not proven native entries

Tooling contains the following candidate paths in `tools/cc_verify_leftnav.py:115-120`, but none appears in the native runtime `btn_func_list` block:

- `anchor-middle-left/entry/supply`
- `anchor-middle-left/entry/brave_book`
- `anchor-middle-left/entry/top_up`
- `anchor-middle-left/entry/team`

Brave Book is explicitly documented as absent from the OLD `UIMain.btn_func_list`: `tools/cc_mainlobby.py:1415`.

## Runtime topology and remaining uncertainty

- Proven activation: `UIMain` was entered with manager list `['UILoading', 'UIMain']`: `CC_MAINLOBBY.txt:14896-14910`.
- Loading was subsequently removed: `CC_MAINLOBBY.txt:14969`.
- Therefore UIMain root activation is proven, but optional manager companions were not active in that baseline.
- Exact destinations remain unresolved for Return, Competition, Spirit, Survey, Valentine activity, and some share flows.
- A full readable recovered `ui/UIMain.py` is not present. `docs/BLOCKED.md:46-55` records script decompilation as incomplete.
- No clean native `enterHallUI` active-manager census establishes every independent resident.
- Archived module presence alone does not prove visible normal-lobby instantiation.
