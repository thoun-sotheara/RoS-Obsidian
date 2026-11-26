# -*- coding: utf-8 -*-
"""Flush one bounded read-only native weapon snapshot in a live OLD client."""
import Globals


snapshot = getattr(Globals, "_wj_old_weapon_visibility_snapshot", None)
if callable(snapshot):
    snapshot("manual-bounded-snapshot")
