# -*- coding: utf-8 -*-
"""Install the read-only OLD weapon visibility probe into a live ros.exe."""
import os
import Globals


path = os.path.join(
    r"D:\Game\RosOfflineReborn\tools",
    "probe_old_native_weapon_visibility.py")
namespace = {
    "__name__": "old_native_weapon_visibility_runtime_live",
    "__file__": path,
}
execfile(path, namespace)
namespace["install"](Globals)
Globals._wj_old_weapon_visibility_snapshot = namespace["snapshot"]
namespace["snapshot"]("live-install-smoke")
