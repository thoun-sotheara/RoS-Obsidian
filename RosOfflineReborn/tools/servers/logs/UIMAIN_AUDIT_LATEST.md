# Historical UIMain Runtime Audit (Superseded)

> **Status: superseded by the completed live-owner trace.** This file records the earlier `2026-07-20 22:52`
> run and its stale/hot-patched-state diagnosis. It is not the canonical ownership map. The later source/runtime
> audit proved that the live promotion owner is attached `UIMain.g89na_main` (`UIG89MainScene`), with exact leaves
> `anchor-upper-left/ui_spring_offer`, `anchor-upper-left/ui_holiday`, and `anchor-upper-left/ui_quest`.
> `uiMgr.UIMainLiveIcon=None` proves the similarly named live-icon route was dormant in this build. Use
> `docs/maps/UIMAIN_INVENTORY.md`, the 2026-07-20 entries in `docs/DECISIONS.md`, and `docs/VERIFY_QUEUE.md`
> VQ-005 for the current conclusion and remaining fresh-run acceptance check.

Latest relevant timestamps, local system time: launcher/inject `2026-07-20 22:52`; `CC_MAINLOBBY.txt` and `CC_SHOW.txt` `22:54`.

## Filter execution verdicts

| Filter | Executed? | Evidence |
|---|---:|---|
| `UIDtsActivity` release/PC/time availability filter | **No** | Wrapper installation is logged at `CC_MAINLOBBY.txt:18037`, but the latest run contains no `skipped expired activity`, `activity filter ... ERR`, or `replayed onQueryAvailableActivity` marker. Those markers can only occur inside the wrapped `UIDtsActivity.on_enter`, `tools/cc_mainlobby.py:3038-3074`. |
| UIMain named/common-entry `btn_func_list` filter | **Yes, repeatedly, with stale/hot-patched state** | One pass changed only Commander at `CC_MAINLOBBY.txt:18020-18022`. Later passes disabled Welfare and Limited Welfare plus Commander and reported three changes at `19147-19149`, `19494-19508`. |
| Lobby overlay cull | **Yes** | `UILoading` and other overlays are explicitly culled at `CC_MAINLOBBY.txt:18605`; `CC_SHOW.txt:47` reports final `active=['UIMain']`. |

## Historical named-activity hypothesis (later disproven)

Before the attached G89 component and its bytecode were traced, this run tentatively associated **Limited Holiday
Bonus** and **Million Reward Quiz** with UIMain common-entry state. The later owner trace disproved that tentative
classification. They are not `UIDtsActivity` records, Welfare tabs, or Limited Welfare content records. Their live
owner is `UIMain.g89na_main` (`UIG89MainScene`), and the exact leaves are recorded in the canonical inventory.

- UIMain common-entry Welfare widget: `anchor-upper-right/common-entry/welfare`, `CC_MAINLOBBY.txt:19494-19495`.
- UIMain common-entry Limited Welfare widget: `anchor-upper-right/common-entry/limit-welfare`, `CC_MAINLOBBY.txt:19496-19497`.
- The source names both labels in the UIMain `btn_func_list` unwanted-entry filter: `tools/cc_mainlobby.py:1245-1257`.
- Actual Welfare tabs inventoried at `CC_MAINLOBBY.txt:19172-19188` are activity, welfare, monthly package, weekly package, item exchange, pay rebate, and return-task. Neither named label appears.
- Actual Limited Welfare tabs inventoried at `CC_MAINLOBBY.txt:19190-19192` are time-limit activity, pay rebate, mall, activity, and item exchange. Neither named label appears.
- `UIDtsActivity` inventory at `CC_MAINLOBBY.txt:19160-19170` identifies daily, online-gift, game-announcement, and limited-activity dictionaries/callbacks, but contains neither named label and never entered far enough to capture records.

## `UIDtsActivity` population sources

- `onQueryAvailableActivity` routes shipped `tables.DtsActivity` data through `filterPanelData` into `dailyActivityDict`, `onlineGiftDict`, and `gameAnnounceDict`: `CC_MAINLOBBY.txt:19160-19167`; offline replay implementation `tools/cc_mainlobby.py:3044-3072`.
- `onGetActivityLTInfo` populates `limitActivityDict` from `tables.DtsLimitActivity`: `CC_MAINLOBBY.txt:19168`.
- No latest-run dictionary contents were captured because `UIDtsActivity.on_enter` did not execute.

## Stale hot-patch evidence

The runtime behavior does not match one clean pass of the currently inspected source:

1. Current source name-matches `limited holiday bonus` and `million reward quiz`, while its only explicit unwanted path is Commander: `tools/cc_mainlobby.py:1245-1269`.
2. Runtime later disables the bare Welfare and Limited Welfare candidate dictionaries even though their logged `repr` contains neither named phrase: `CC_MAINLOBBY.txt:19494-19497`.
3. Mutation count changes from one (`18020-18022`) to three (`19147-19149`, `19506-19508`) across repeated setup passes in the same accumulated log.

This strongly indicates retained/mutated class-level `UIMain.btn_func_list` state, or different hot payloads executing during repeated in-process setup runs. The log lacks a payload hash/build stamp for `cc_mainlobby.py`, so the two cases cannot be separated conclusively.

## Instrumentation gaps

- No `cc_mainlobby.py` payload hash/build stamp.
- No `UIDtsActivity.on_enter` entry marker before calling the original method.
- No direct wrappers logging arguments and before/after dictionary keys for `onQueryAvailableActivity` and `onGetActivityLTInfo`.
- Panel inventory is logged only after successful `orig()` return, so exceptions suppress instance state (`tools/cc_mainlobby.py:3002-3015`).
- No final post-cull active-UI snapshot in `CC_MAINLOBBY.txt`.
- UIMain candidate logs omit widget text/name/resource metadata, preventing an exact label-to-path proof.
