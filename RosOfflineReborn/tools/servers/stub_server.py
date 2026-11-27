# RoS Revival — network stub server (replicates the reference C:\ros\stub_server.py approach).
#
# The version gate is passed by serving the CORRECT response, NOT by memory injection.
# The reference served a text/plain resource manifest of "<md5>_<size>,<relpath>" lines for
# /pl/h45na_hc and /pl/npk_version_na_pc.plist; the client parsed it, found nothing to update
# (needUpdate=0), reported errcode=200 to listerr, and proceeded. capture.js failed because it
# returned an Apple-XML plist with the wrong keys -> parser failed -> 41006.
#
# We don't have the real cached manifest (servers are dead), so we GENERATE one from the client's
# own local files: md5+size of each resource. Any per-file hash check then matches local exactly
# (-> no download), and a parseable manifest satisfies a version check too.
#
# Requires the hosts redirect already active (start_capture.bat) so the gate hostnames resolve to
# 127.0.0.1. TLS terminates with tools/tls (CA already in the client's rootcert.pem). Run elevated.
#
#   python stub_server.py            # serve (build manifest once, then cache)
#   python stub_server.py --rebuild  # force-regenerate the manifest cache
#   python stub_server.py --selftest # print routing without binding

import os
import sys
import ssl
import json
import time
import zlib
import gzip
import base64
import pickle
import struct
import hashlib
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

try:
    from Crypto.Cipher import DES as _DES
    from Crypto.Util.Padding import pad as _pkcs7
    _HAS_DES = True
except Exception:
    _HAS_DES = False

DNS_RESPONSE_KEY = b"H%t).Dn@"   # patch.config DNS_RESPONSE_KEY; HTTPDNS 'wsdns:' response is DES-ECB-PKCS5
PUBLIC_HOST = os.environ.get("ROS_PUBLIC_HOST", "127.0.0.1")
HOSTS_TARGET = os.environ.get("ROS_HOSTS_TARGET", "127.0.0.1")


def des_wsdns(ip="127.0.0.1"):
    """Build a NetEase anti-hijack HTTPDNS response: 'wsdns:' + base64(DES-ECB-PKCS5(ip_list))."""
    if not _HAS_DES:
        return ("wsdns:" + ip).encode()
    enc = _DES.new(DNS_RESPONSE_KEY, _DES.MODE_ECB).encrypt(_pkcs7(ip.encode(), 8))
    return ("wsdns:" + base64.b64encode(enc).decode()).encode()


# ---- Frida connect-hook: redirect EVERY ros.exe outbound connection to 127.0.0.1 (catches the
#      hard-coded anti-hijack HTTPDNS IPs 52.192.189.28/59.111.137.162/106.2.69.141 that a hosts
#      file cannot touch — the real reason a hosts-only stub never gets the requests). ----
CONNECT_HOOK_JS = r"""
(function () {
  var HI = [127,0,0,1], seen = {};
  function oct(p,o){ return p.add(o).readU8(); }
  function onConn(name,args){ try{
    var sa=args[1]; if(sa.isNull()) return; if(sa.readU16()!==2) return;   // AF_INET
    var ip=oct(sa,4)+'.'+oct(sa,5)+'.'+oct(sa,6)+'.'+oct(sa,7);
    var port=(oct(sa,2)<<8)|oct(sa,3);
    if(ip==='127.0.0.1'||ip==='0.0.0.0') return;
    var k=ip+':'+port, neu=!seen[k]; seen[k]=true;
    for(var i=0;i<4;i++) sa.add(4+i).writeU8(HI[i]);                       // rewrite dest -> 127.0.0.1
    send({t:'conn', fn:name, ip:ip, port:port, neu:neu});
  }catch(e){ send({t:'err', m:''+e}); } }
  function resolveIn(mod,n){
    try{ var m=Process.findModuleByName(mod); if(m&&m.findExportByName){ var a=m.findExportByName(n); if(a) return a; } }catch(e){}
    try{ if(Module.findExportByName){ var a2=Module.findExportByName(mod,n); if(a2) return a2; } }catch(e){}
    return null; }
  function hookIn(mod,n){ try{ var a=resolveIn(mod,n); if(!a) return false; Interceptor.attach(a,{onEnter:function(args){ onConn(n,args); }}); return true; }catch(e){ return false; } }
  // connect/WSAConnect (ws2_32) + ConnectEx (mswsock, curl's async connect — was being missed)
  function install(){ var a=hookIn('ws2_32.dll','connect'), b=hookIn('ws2_32.dll','WSAConnect'), c=hookIn('mswsock.dll','ConnectEx');
    if(a||b||c){ send({t:'ready', connect:a, wsa:b, connectex:c}); return true; } return false; }
  if(!install()){ var iv=setInterval(function(){ if(install()) clearInterval(iv); }, 50); }
})();
"""

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(BASE, "..", ".."))
APP = os.path.join(ROOT, "client_full", "app")
if "--app" in sys.argv:                      # point the manifest at a different client (e.g. the final build)
    APP = sys.argv[sys.argv.index("--app") + 1]
TLS = os.path.join(ROOT, "tools", "tls")
if not os.path.isdir(TLS):
    _tls_alt = os.path.join(ROOT, "tools", "re", "tls")
    if os.path.isdir(_tls_alt):
        TLS = _tls_alt
CACHE = os.path.join(BASE, "cache")
MANIFEST_CACHE = os.path.join(CACHE, "npk_version_na_pc.plist")
LIVE_LOG = os.path.join(BASE, "live.log")

# Manifest line format. Reference screenshot shows all-underscore: <md5>_<size>_<path>.
MANIFEST_LINE = "{md5}_{size}_{path}"

# App-level archives (bare names) + everything under res/ (res/-prefixed), matching the reference set.
APP_FILES = ["assets.npk", "neox.xml", "script.npk"]


def file_md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def manifest_targets():
    # Walk the WHOLE install tree (root, res/, x64/, cclive_bin/, ...) so the manifest matches the patcher's
    # expected file set (its npk_version lists x64/*.dll, its file_list lists cclive_bin/*). Skip user-data /
    # transient dirs and our own logs.
    targets = []
    EXCLUDE_DIRS = {"documents", "tmp", "crashdump", "cache", "logs", "log"}
    EXCLUDE_EXT = (".log",)
    for dp, dirs, fns in os.walk(APP):
        dirs[:] = [d for d in dirs if d.lower() not in EXCLUDE_DIRS]
        for fn in fns:
            if fn.lower().endswith(EXCLUDE_EXT):
                continue
            p = os.path.join(dp, fn)
            rel = os.path.relpath(p, APP).replace("\\", "/")
            targets.append((rel, p))
    return targets


def build_manifest(rebuild=False):
    if os.path.isfile(MANIFEST_CACHE) and not rebuild:
        data = open(MANIFEST_CACHE, "rb").read()
        n = sum(1 for ln in data.splitlines() if ln.strip())
        return data, n
    targets = manifest_targets()
    print("[*] building manifest from %d local files (one-time, then cached)..." % len(targets), flush=True)
    lines = []
    for i, (rel, p) in enumerate(targets):
        try:
            size = os.path.getsize(p)
            md5 = file_md5(p)
            lines.append(MANIFEST_LINE.format(md5=md5, size=size, path=rel))
        except Exception as e:
            print("  skip %s (%s)" % (rel, e), flush=True)
        if i % 25 == 0:
            print("  hashing %d/%d ..." % (i, len(targets)), flush=True)
    data = ("\n".join(lines) + "\n").encode()
    os.makedirs(CACHE, exist_ok=True)
    with open(MANIFEST_CACHE, "wb") as f:
        f.write(data)
    print("[*] manifest cached -> %s" % MANIFEST_CACHE, flush=True)
    return data, len(lines)


# ---------------- logging ----------------
_log_lock = threading.Lock()


def clog(line):
    with _log_lock:
        print(line, flush=True)
        try:
            with open(LIVE_LOG, "a", encoding="utf-8", errors="replace") as f:
                f.write(line + "\n")
        except Exception:
            pass


# ---------------- routing ----------------
def classify(host, path):
    p = (path or "").lower()
    h = (host or "").lower()
    if p.endswith(".crl") or "rosrevival.crl" in p:
        return "crl"               # Schannel fetching our CRL to complete its revocation check
    if "hotfix" in p and p.endswith(".plist"):
        return "hotfixplist"       # ros_launcher.exe: /pl/hotfix_version_na_pc_launcher.plist -> valid XML "no hotfix"
    if "domain=" in p or "/v3/" in p or "httpdns" in h or "hdserver" in p or h.startswith("dns.update"):
        return "httpdns"           # incl. easebar SDK HTTPDNS (dns.update.easebar.com/hdserver) -> 127.0.0.1
    if "h45na_hc" in p or p.endswith("_hc"):
        return "hotfix"
    if "npk_version" in p or "res_version" in p or "version_na_pc" in p or p.endswith(".plist"):
        return "version"
    if p.startswith("/query") or "listerr" in h or "errcode=" in p:
        return "listerr"
    if "total_list" in p:
        return "totallist"         # gph master manifest: zlib(cPickle({res/<cat>:{rel:(md5,flag)}})) served verbatim
    if "hash_list" in p or "hashlist" in p:
        return "hashlist"          # download_hash_list: same format as total_list (res/hash_list verbatim)
    if "full_indices" in p or "file_list" in p or "filelist" in p or "res_list" in p or "/list" in p:
        return "filelist"          # ResourcePatcher: per-category resource file list + full_indices_* (same shape)
    # RAW FILE DOWNLOAD: gph .../<patchver>_pc/<relpath> where <relpath> is an actual local file
    # (the ~19 binaries ros.exe/ros64.exe/fmod*.dll that the patcher decided to re-download). Serve the
    # local bytes so the download "succeeds" (md5 == local == what we declared) -> ResourceFinish.
    if ("gph.netease" in h or "gph.easebar" in h) and "_pc/" in p \
       and not any(t in p for t in ("_list", "_indices", "/total", "hash")):
        return "rawfile"
    if "gph.netease" in h or "gph.easebar" in h or "/total" in p:
        return "filelist"
    if "common_config" in p or "/feature2/" in p or "gsf.eas" in h:
        return "commonconfig" # g0.gsf.easbar.com /feature2/<gid>.common_config.json -- gsf feature/config
                              # service. Host is "easBAR" (not "easebar") so it slipped past the sdk route ->
                              # returned bare {} -> game fails the server-version check -> "Error retrieving
                              # server version" (errcode 41001). Return a proper success envelope instead.
    if "server_list" in p or "serverlist" in p:
        return "serverlist"   # ui.UILogin.updateServerList: server_list_pc.txt = newline-delimited, space-
                              # separated TEXT (NOT json) -> parseOneServerInfo per line. Populates the
                              # select-server screen. Serve a real server line pointing at our loginapp.
    if "keypoint" in h or "gas3" in h or "gas_login" in p or "/sdk/login" in p:
        return "login"        # UniSDK GAS/keypoint login callback ONLY (sigma-keypoint*/gas3 .../sdk/login).
                              # NOT drpf-*.proxima (that's StartPatch/JumpBirthStage telemetry -> falls through to sdk ack).
    if "whoami" in h:
        return "whoami"       # NATProxy WhoamiPolicy: needs {"sig","payload"} BOTH present or its nested
                              # _check() raises KeyError:'sig' -> crashes enterGame at 50% loading.
    if "easebar" in h or "acsdk" in p or "initbox" in p or "mpsdk" in h or "unisdk" in h:
        return "sdk"          # NetEase anti-cheat / UniSDK init
    if p.startswith("/pl/"):
        return "pl"
    return "default"


MANIFEST = b""          # filled in main()
MANIFEST_N = 0
VERSION_PLIST = b""     # full descriptor (version + file_list + per-file md5/size/updated=False)
NPK_VERSION_JSON = b"{}"  # npk_version: JSON {"<relpath>_size":N,"<relpath>_md5":H} (calcNpkPatchInfoPro)
NPK_FILELIST_JSON = b"{}"  # gph file_list / total_list: JSON {"file_list":[...],"<relpath>_updated":false}


def _manifest_items():
    for ln in MANIFEST.decode("utf-8", "replace").splitlines():
        if not ln.strip():
            continue
        parts = ln.split("_", 2)           # MANIFEST line = "<md5>_<size>_<relpath>"
        if len(parts) != 3:
            continue
        md5, size, relpath = parts
        yield md5, size, relpath.replace("\\", "/")


def _sz(size):
    try:
        return int(size)
    except ValueError:
        return size


# ============================================================================
# SHAPE SWEEP: calcNpkPatchInfoPro (ResourcePatcher.py:2070, x64) crashes on every JSON shape tried
# so far with "string indices must be integers". We can't read :2070 (rotor-encrypted, prior session
# never cracked the key). So sweep candidate shapes EMPIRICALLY: env var ROS_SHAPE=0..N picks the shape
# for both npk_version and file_list_*; the harness (Tools/run_ros2.py --sweep) runs each, captures the
# memscan, and records which shape clears the crash. _shape_entry(md5,size) returns the per-file VALUE;
# _shape_dict assembles the dict (some shapes are flat, some nested, some add a 'file_list' list, etc.).
# ============================================================================
import os as _os
def _current_shape():
    try:
        return int(_os.environ.get("ROS_SHAPE", "1"))
    except ValueError:
        return 1

# Each shape is (name, builder(items)->dict). items yields (md5, size, relpath).
def _shape_dict(items, shape):
    d = {}
    it = list(items)
    if shape == 0:        # FLAT: {rel_md5:H, rel_size:N}
        for md5, size, rel in it:
            d[rel + "_md5"] = md5; d[rel + "_size"] = _sz(size)
    elif shape == 1:      # NESTED: {rel:{md5,size}}
        for md5, size, rel in it:
            d[rel] = {"md5": md5, "size": _sz(size)}
    elif shape == 2:      # NESTED + file_list list of relpaths
        files = []
        for md5, size, rel in it:
            d[rel] = {"md5": md5, "size": _sz(size)}; files.append(rel)
        d["file_list"] = files
    elif shape == 3:      # NESTED + file_list list of DICTS (name/md5/size)
        files = []
        for md5, size, rel in it:
            d[rel] = {"md5": md5, "size": _sz(size)}
            files.append({"name": rel, "md5": md5, "size": _sz(size)})
        d["file_list"] = files
    elif shape == 4:      # FLAT but size as STRING (some patchers str() sizes)
        for md5, size, rel in it:
            d[rel + "_md5"] = md5; d[rel + "_size"] = str(size)
    elif shape == 5:      # NESTED with extra keys (updated/version) per entry
        for md5, size, rel in it:
            d[rel] = {"md5": md5, "size": _sz(size), "updated": False, "version": ""}
    elif shape == 6:      # NESTED but size as STRING
        for md5, size, rel in it:
            d[rel] = {"md5": md5, "size": str(size)}
    elif shape == 7:      # top-level descriptor {version, file_list:{rel:{md5,size}}}
        inner = {}
        for md5, size, rel in it:
            inner[rel] = {"md5": md5, "size": _sz(size)}
        d = {"version": "220329223258_pc", "res_version": "220329223258_pc",
             "needUpdate": 0, "file_list": inner}
    elif shape == 8:      # list of dicts at top level (no dict keying)
        return [{"name": rel, "md5": md5, "size": _sz(size)} for md5, size, rel in it]
    elif shape == 9:      # LIST of dicts keyed 'file_name' (BREAKTHROUGH: shape 8 -> KeyError 'file_name')
        return [{"file_name": rel, "file_md5": md5, "file_size": _sz(size),
                 "md5": md5, "size": _sz(size)} for md5, size, rel in it]
    elif shape == 10:     # LIST of dicts, file_name + md5/size only (minimal, in case extra keys break it)
        return [{"file_name": rel, "md5": md5, "size": _sz(size)} for md5, size, rel in it]
    elif shape == 11:     # LIST file_name + file_md5/file_size only (the exact KeyError field family)
        return [{"file_name": rel, "file_md5": md5, "file_size": _sz(size)} for md5, size, rel in it]
    elif shape == 12:     # +compress_size (KeyError #2). Full field set, compress_size = size (nothing to patch).
        return [{"file_name": rel, "md5": md5, "size": _sz(size),
                 "file_md5": md5, "file_size": _sz(size),
                 "compress_size": _sz(size), "compress_md5": md5} for md5, size, rel in it]
    elif shape == 13:     # +compress_size=0 (since 0 to patch, the download size is 0)
        return [{"file_name": rel, "md5": md5, "size": _sz(size),
                 "file_md5": md5, "file_size": _sz(size),
                 "compress_size": 0, "compress_md5": md5} for md5, size, rel in it]
    elif shape == 14:     # minimal: file_name + size + compress_size only (the two KeyError fields + name)
        return [{"file_name": rel, "size": _sz(size), "compress_size": _sz(size),
                 "md5": md5} for md5, size, rel in it]
    else:                 # default nested
        for md5, size, rel in it:
            d[rel] = {"md5": md5, "size": _sz(size)}
    return d


def build_npk_version_json():
    """npk_version body in the REAL wire format the firstPack parser expects.

    DECODED LIVE (2026-06-26) by running FirstResourcePatcher._parse_npk_version_string on our own
    output in-game: it raised "ValueError: need more than 1 value to unpack" @line 298 on the part
    BEFORE '##########'. So the format is:  <file lines>##########<json metadata>  where each line
    before the sep is 'name,size,md5' (unpacked into 3) -> {name_size,name_md5}, and the part AFTER
    is json.loads'd + .update()'d in (the version metadata: min_*_version etc.).
    Serving LOCAL md5 for every file => _validate_root_file finds served==local => root files OK;
    min_*_version=0 => local engine/client/patch versions (610637/614222) all pass => needPatch=False
    => DIRECT TO LOADING (no 'retrieving patch lists'). ROS_NPKVER_JSON=1 reverts to the old JSON.
    """
    import json
    if _os.environ.get("ROS_NPKVER_JSON") == "1":
        return json.dumps(_shape_dict(_manifest_items(), _current_shape())).encode("utf-8")
    lines = []
    for md5, size, relpath in _manifest_items():
        lines.append("%s,%s,%s" % (relpath, size, md5))
    meta = {
        "version": "220329223258_pc",
        "res_version": "220329223258_pc",
        "min_engine_version": 0,
        "min_client_version": 0,
        "min_patch_engine_version": 0,
        "min_patch_client_version": 0,
        "file_list": [],
        "useDLCClothes": 0,
        "use_dlc_clothes": 0,
        "versionChange": 0,
    }
    body = "\n".join(lines) + "##########" + json.dumps(meta)
    return body.encode("utf-8")


def build_filelist_json():
    """gph file_list / total_list: {"file_list": [<relpaths>], "<relpath>": {"md5": H, "size": N, "updated": false}}.
    The patcher iterates file_list and does d[relpath]["md5"]/["updated"] -> NESTED per-file dicts (flat keys
    make d[relpath] a string -> TypeError). _updated/updated=false everywhere -> nothing to download."""
    import json
    files = []
    d = {}
    for md5, size, relpath in _manifest_items():
        files.append(relpath)
        d[relpath] = {"md5": md5, "size": _sz(size), "updated": False, "_updated": False}
    d["file_list"] = files
    return json.dumps(d).encode("utf-8")


# The patcher zlib.decompress()es the gph total_list/file_list bodies (ResourcePatcher.py:610 downloadTotalList).
# Plaintext gives 'Error -3 incorrect header check' -> garbage -> calcNpkPatchInfoPro TypeError -> 100% spin.
# So serve the JSON COMPRESSED. "zlib" first (header 0x78); fall back to "gzip" (1f 8b) or "none" if needed.
# CONFIRMED (5-agent dump analysis): downloadTotalList (ResourcePatcher.py:610) zlib.decompress()es the body,
# and calcNpkPatchInfoPro (:2070) splits each decompressed TEXT line "<md5>_<size>_<relpath>" into a dict
# (a JSON body makes d[relpath] a string -> 'TypeError: string indices must be integers'). So total_list/
# file_list must be ZLIB(text manifest), NOT JSON. (We'd tried zlib(JSON) and plaintext(text) but never this.)
FILELIST_COMPRESS = "zlib_text"   # PROVEN by dump: downloadTotalList (ResourcePatcher.py:610) zlib.decompress()es
                                   # the body -> plaintext throws "Error -3 incorrect header check" -> patch thread
                                   # dies -> stuck at "Retrieving patch lists" 100%. zlib(<md5>_<size>_<relpath> text).
                                   # If it then TypeErrors at :2070, the decompressed CONTENT shape is next -> try zlib_json.
NPK_FILELIST_BODY = b"{}"
FILELIST_CT = "application/octet-stream"


def compress_filelist():
    global NPK_FILELIST_BODY, FILELIST_CT
    if FILELIST_COMPRESS == "zlib_text":
        NPK_FILELIST_BODY = zlib.compress(MANIFEST, 9)            # zlib of the <md5>_<size>_<relpath> TEXT manifest
        FILELIST_CT = "application/octet-stream"
    elif FILELIST_COMPRESS == "gzip_text":
        NPK_FILELIST_BODY = gzip.compress(MANIFEST, 9)
        FILELIST_CT = "application/octet-stream"
    elif FILELIST_COMPRESS == "zlib_json":
        NPK_FILELIST_BODY = zlib.compress(NPK_FILELIST_JSON, 9)
        FILELIST_CT = "application/octet-stream"
    else:
        NPK_FILELIST_BODY = NPK_FILELIST_JSON
        FILELIST_CT = "application/json"


# ============================================================================
# gph patch lists -- the REAL wire format (proven via <APP>/res/md5_list on disk):
#   zlib( cPickle( { 'res/<cat>': { '<relpath>': ('<md5_32hex>', flag) } } ) )   [Python-2 str keys]
# The client SHIPS its own master manifest at <APP>/res/md5_list (+ res/hash_list), already in this
# exact format with the LOCAL md5s. We serve those bytes back so server md5 == local md5 for every
# entry -> calcNpkPatchInfoPro computes 0 files-to-patch and the patch step completes.
#   total_list / hash_list   -> the master file VERBATIM (byte-perfect py2 pickle; zero re-encode risk)
#   file_list_res/<cat>      -> a one-category slice, hand-emitted as py2 pickle (SHORT_BINSTRING opcodes,
#                               because py3 pickle.dumps(bytes) emits GLOBAL/REDUCE that py2 mis-handles)
#   file_list_assets/script  -> empty-but-valid category (md5_list has no assets/script keys) = nothing to patch
PATCH_MASTER = {}          # {b'res/<cat>': {b'<rel>': (b'<md5>', flag)}}
PATCH_TOTAL_RAW = b""      # raw bytes of <APP>/res/md5_list, served verbatim for total_list
PATCH_HASH_RAW = b""       # raw bytes of <APP>/res/hash_list (falls back to md5_list)
_PATCH_SLICE_CACHE = {}
# Top-level packages (assets.npk / script.npk / neox.xml) are NOT in res/md5_list -- they live in the
# npk_version plist (build_manifest APP_FILES). The patcher asks /file_list_assets and /file_list_script
# for them separately. We must answer NON-EMPTY with the SAME md5 the plist already advertises, else the
# patcher sees "plist says assets.npk exists" vs "file_list_assets empty" -> reject -> refetch total_list ->
# "failed to retrieve patches" loop. md5 here is plain hashlib.md5(file_bytes), identical to file_md5().
_TOP_NPK = {}              # {b'assets.npk': (b'<md5>', 0), b'script.npk': (...), b'neox.xml': (...)}
# firstPack stage parses file_list_* as JSON (first_patch_mgr.py:104 json.loads(npk_filelist) -- captured
# live: "[PrePatchStage.FAIL]104:json.loads(npk_filelist)" on /file_list_assets when we served zlib+pickle).
# download_file_list is a DIFFERENT code path from downloadTotalList: total_list is zlib+pickle (client
# zlib.decompress + pickle.loads), but file_list_* the client json.loads DIRECTLY (no zlib.decompress) --
# proven empirically: serving zlib(JSON) still loops (json.loads on `78 9c` zlib bytes fails). So serve
# RAW JSON. Shape: {"file_list":[<rel>...], "<rel>":{"md5","size","updated":false,"_updated":false}}.
FILELIST_JSON_RAW = b""     # build_filelist_json() verbatim -- filled in main()
FILELIST_JSON_ZLIB = b""    # zlib.compress(build_filelist_json()) -- kept as a fallback toggle


def _py2_str(b):
    if not isinstance(b, bytes):
        b = str(b).encode("utf-8", "replace")
    if len(b) < 256:
        return b"U" + bytes([len(b)]) + b            # SHORT_BINSTRING
    return b"T" + struct.pack("<I", len(b)) + b      # BINSTRING


def _py2_pickle_catdict(d):
    """Hand-emit a Python-2 cPickle (no memo) of {bytes:{bytes:(bytes,int)}} -> py2 cPickle.loads-able."""
    out = bytearray(b"}(")                            # EMPTY_DICT, MARK
    for cat, inner in d.items():
        out += _py2_str(cat)
        out += b"}("                                  # inner EMPTY_DICT, MARK
        for rel, val in inner.items():
            md5 = val[0] if isinstance(val, (tuple, list)) else val
            flag = (val[1] if isinstance(val, (tuple, list)) and len(val) > 1 else 0) & 0xFF
            out += _py2_str(rel)
            out += b"(" + _py2_str(md5) + b"K" + bytes([flag]) + b"t"   # tuple (md5, flag)
        out += b"u"                                   # SETITEMS (inner dict)
    out += b"u."                                      # SETITEMS (outer dict), STOP
    return bytes(out)


def load_patch_lists():
    """Load the client's own res/md5_list so we serve back its exact LOCAL hashes (-> nothing to patch)."""
    global PATCH_MASTER, PATCH_TOTAL_RAW, PATCH_HASH_RAW
    md5p = os.path.join(APP, "res", "md5_list")
    try:
        PATCH_TOTAL_RAW = open(md5p, "rb").read()
        PATCH_MASTER = pickle.loads(zlib.decompress(PATCH_TOTAL_RAW), encoding="bytes")
        clog("[*] patch lists: loaded %s (%d cats, %d files)"
             % (md5p, len(PATCH_MASTER), sum(len(v) for v in PATCH_MASTER.values())))
    except Exception as e:
        PATCH_MASTER, PATCH_TOTAL_RAW = {}, b""
        clog("[*] patch lists: local res/md5_list not present (%s) -> using FILELIST_COMPRESS fallback (0 files to update)" % e)
    try:
        PATCH_HASH_RAW = open(os.path.join(APP, "res", "hash_list"), "rb").read()
    except Exception:
        PATCH_HASH_RAW = PATCH_TOTAL_RAW
    # Top-level packages: compute LOCAL md5 (same algorithm as build_manifest/file_md5) so file_list_*
    # agrees with the npk_version plist -> patcher reconciles -> nothing to patch -> proceeds past the loop.
    try:
        for name in APP_FILES:                       # ["assets.npk", "neox.xml", "script.npk"]
            p = os.path.join(APP, name)
            if os.path.exists(p):
                _TOP_NPK[name.encode()] = (file_md5(p).encode(), 0)
        clog("[*] patch lists: top-level npks -> %s" % ", ".join("%s=%s" % (k.decode(), v[0].decode())
              for k, v in _TOP_NPK.items()))
    except Exception as e:
        clog("[!] patch lists: top-level npk md5 failed (%s) -> file_list_assets/script stay EMPTY" % e)


def patch_filelist_body(path):
    """Per-category file_list_* body for the CURRENT sweep shape (ROS_SHAPE). Same _shape_dict() as
    npk_version, so the harness sweeps both endpoints in lockstep."""
    import json
    p = (path or "").lower()
    cache_key = (p, _current_shape())
    if cache_key in _PATCH_SLICE_CACHE:
        return _PATCH_SLICE_CACHE[cache_key]
    # gather (md5, size, relpath) items for the requested category, then run through _shape_dict.
    # Handles both /file_list_res/<cat> and /full_indices_res/<cat> (same per-category slice).
    items = []
    marker = "/file_list_res/" if "/file_list_res/" in p else ("/full_indices_res/" if "/full_indices_res/" in p else None)
    if marker:
        sub = p.split(marker, 1)[1].split("?", 1)[0].strip("/")
        cat = ("res/" + sub).encode()
        for rel, val in PATCH_MASTER.get(cat, {}).items():
            md5 = (val[0] if isinstance(val, (tuple, list)) else val).decode("utf-8", "replace")
            items.append((md5, 0, rel.decode("utf-8", "replace")))
    elif "file_list_assets" in p:
        a = _TOP_NPK.get(b"assets.npk")
        if a:
            items.append((a[0].decode(), 0, "assets.npk"))
    elif "file_list_script" in p or "full_indices_script" in p:
        s = _TOP_NPK.get(b"script.npk")
        if s:
            items.append((s[0].decode(), 0, "script.npk"))
    else:
        items = list(_manifest_items())
    body = json.dumps(_shape_dict(items, _current_shape())).encode("utf-8")
    _PATCH_SLICE_CACHE[cache_key] = body
    return body


VERSION_AS_XML = False  # legacy fallbacks; default is JSON (the confirmed format)
VERSION_AS_TEXT = False

# ROS_EMPTY_PATCH=1 -> serve EMPTY total_list/file_list/hash_list so the patcher's calcNpkPatchInfoPro
# finds 0 categories / 0 files -> filesToPatch=[] -> needPatch nothing -> proceeds to login with NO Frida.
# PROVEN ROOT CAUSE (runtime dump): serving the real md5_list makes the patcher flag ALL 96 npks
# needPatch=True (type:1 npk -> it descends into NeoX npk-INTERNAL delta compare, which needs per-file
# 'pos'/offset metadata we don't have -> patch_file_npk_pro KeyError 'pos' -> "Failed to retrieve patches").
# An EMPTY manifest removes every file from consideration so the descend/KeyError never happens.
EMPTY_PATCH = _os.environ.get("ROS_EMPTY_PATCH") == "1"
EMPTY_TOTAL = zlib.compress(b"}.")   # zlib( py2-cPickle of {} ) -> client zlib.decompress+pickle.loads -> {}


def build_version_plist():
    """The npk_version descriptor, set to 'NO UPDATE NEEDED'. Fields are the ones the client's parsed
    object exposes (needUpdate/forceUpdate/patchList/...). needUpdate=0 + empty patchList = run as-is."""
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">',
           '<plist version="1.0"><dict>',
           '<key>version</key><string>220329223258_pc</string>',
           '<key>res_version</key><string>220329223258_pc</string>',
           '<key>min_engine_version</key><integer>104057</integer>',
           '<key>min_client_version</key><integer>0</integer>',
           '<key>min_patch_engine_version</key><integer>0</integer>',
           '<key>needUpdate</key><integer>0</integer>',
           '<key>forceUpdate</key><integer>0</integer>',
           '<key>updateType</key><integer>0</integer>',
           '<key>patchUrl</key><string></string>',
           '<key>patchMd5</key><string></string>',
           '<key>patchSize</key><integer>0</integer>',
           '<key>resUrl</key><string></string>',
           '<key>resMd5</key><string></string>',
           '<key>resSize</key><integer>0</integer>',
           '<key>patchList</key><array/>',
           '<key>file_list</key><array/>',
           '<key>notice</key><string></string>',
           '<key>noticeType</key><integer>0</integer>',
           '</dict></plist>']
    return "\n".join(out).encode("utf-8")


def build_response(host, method, path, body=b""):
    kind = classify(host, path)
    if kind == "crl":
        crl = build_crl()
        return 200, "application/pkix-crl", crl, "[application/pkix-crl] CRL (%d B, revocation-OK)" % len(crl)
    if kind == "hotfixplist":
        # valid Apple plist meaning "no launcher hotfix needed" -> launcher proceeds to launch the game
        body = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n'
                '<plist version="1.0"><dict>\n'
                '<key>version</key><string>1.610637.614222</string>\n'
                '<key>res_version</key><string>220329223258_pc</string>\n'
                '<key>needUpdate</key><false/>\n'
                '<key>forceUpdate</key><false/>\n'
                '<key>files</key><array/>\n'
                '<key>patchList</key><array/>\n'
                '</dict></plist>\n').encode("utf-8")
        return 200, "text/xml", body, "[text/xml] hotfix plist (no update needed)"
    if kind == "version":
        # REAL wire format = '<hdr>##########<name>,<size>,<md5>\n...' (decoded from the live
        # FirstResourcePatcher._parse_npk_version_string). Served with LOCAL sizes/md5 -> patcher sees
        # served==local for all -> UPDATED_NONE -> needPatch=False -> DIRECT TO LOADING (skips patch).
        ct = "application/json" if _os.environ.get("ROS_NPKVER_JSON") == "1" else "text/plain"
        return 200, ct, NPK_VERSION_JSON, "[%s] npk_version (%d B, ########## text format, all local-match)" % (ct, len(NPK_VERSION_JSON))
    if kind == "hotfix":
        # MATCH THE REFERENCE: h45na_hc returns "ok" (this is what passes the hotfix -> errcode 200)
        return 200, "text/plain", b"ok", "[text/plain] hotfix 'ok'"
    if kind == "pl":
        return 200, "text/plain", MANIFEST, "[text/plain] manifest %d entries" % MANIFEST_N
    if kind == "httpdns":
        # JSON with addrs (the /v3/domain= and easebar /hdserver?host= queries).
        # Local mode returns 127.0.0.1; private-online mode sets ROS_PUBLIC_HOST
        # so redirected clients resolve every name to the emulator host.
        domain = ""
        for key in ("domain=", "host=", "dn="):
            if key in path:
                domain = path.split(key, 1)[1].split("&", 1)[0]
                break
        body = json.dumps({"clientip": PUBLIC_HOST, "code": 0, "ttl": 60, "addrs": [PUBLIC_HOST],
                           "dns": [{"host": domain, "ips": [PUBLIC_HOST], "ttl": 60}],
                           domain or "host": [PUBLIC_HOST]})
        return 200, "application/json", body.encode(), "[application/json] httpdns %s -> %s" % (domain or "?", PUBLIC_HOST)
    if kind == "listerr":
        return 200, "application/json", b'{"code":0,"msg":"ok","data":{}}', "[application/json] listerr ok"
    if kind == "whoami":
        # NATProxy.WhoamiPolicy._init_whoami: on HTTP 200 it runs a nested _check(ipdata) that reads
        # ipdata['sig'] AND md5(ipdata['payload']) -> BOTH keys must be present or KeyError crashes
        # enterGame (50% loading). _check recomputes new_sig=md5(','.join([sig[:4],payload_md5,time_step,
        # PRIKEY])) and returns new_sig==sig (True/False) -- it does NOT raise on a bad sig. So a present-
        # but-invalid sig => _check returns False => the ipinfo block is skipped gracefully => no crash,
        # ipinfo stays {} (the normal "whoami unavailable" state). payload is base64 of "{}" so the
        # md5(payload) call succeeds. This unblocks loading past the NAT init.
        import base64 as _b64
        _payload = _b64.b64encode(b"{}").decode()
        body = ('{"sig":"00000000000000000000000000000000","payload":"%s",'
                '"code":0,"retcode":0,"result":0,"reason":""}' % _payload).encode()
        return 200, "application/json", body, "[application/json] whoami (sig+payload present -> _check False, graceful)"
    if kind == "commonconfig":
        # gsf common_config.json -- was UNHANDLED ({}) because host is "easbar" not "easebar", so the game
        # failed the server-version check -> "Error retrieving server version" (errcode 41001). Return a
        # success envelope. NOTE: if the game needs ACTUAL keys here (server-version URL/value), this empty
        # data may be insufficient -- next step would be to hook the gsf parse to read the required keys.
        return 200, "application/json", b'{"code":0,"result":0,"retcode":0,"reason":"","data":{}}', "[commonconfig] success envelope (was UNHANDLED bare {} -> server-version error)"
    if kind == "serverlist":
        # GET http://h45na.update.easebar.com/server_list_pc.txt  (extconfigs.SERVER_LIST='/server_list_pc.txt')
        # Body = newline-delimited, SPACE-separated TEXT, one server per line. FORMAT CONFIRMED LIVE
        # (2026-06-28) by disassembling + calling ui.UILogin.parseOneServerInfo in the running client
        # (Tools/attach_run.py + scratchpad probes). parseOneServerInfo reads FIXED indices:
        #   [0] zone     (str group/zone id; also the saServerList key)
        #   [1] numberSt (int, 0..2 -- server "number" status spot; setServerStateSpotAndText keys on it)
        #   [2] net      (int network/ISP status)
        #   [3] serverSt (int, 0..2 -- server status; 2 = normal/online, what real servers use)
        #   [4] <unused by the parser; keep a placeholder token, e.g. 0>
        #   [5] name     (str display name -> name & oriName; name=self.getServerName(server[5]))
        #   [6] tel      "ip:port"  <-- the PRIMARY ip:port; updateServerList splits it into ip/port for
        #                              the default network type -> ConnectMonitor.setLoginHostInfo(ip,port)
        #   [7] cnc      "ip:port"   [8] edu "ip:port"   (per-ISP alternates)
        #   [9] groupid  (str; real servers use '10001'; passed to setLoginHostInfo as groupId)
        #   [10] udp     "ip:port"  -> udpIP/udpPort via ServerLatencyTest.getUdpInfo (latency probe)
        # NOTE: numberSt/serverSt MUST be ints in {0,1,2} (non-digit -> int() -> parseOneServerInfo returns
        # (None,None) -> the server is silently DROPPED -> empty select-server screen). The OLD default line
        # "1 0 0 LocalServer LocalServer ..." put the name at index 3 -> int('LocalServer') -> dropped ->
        # that was the empty-list bug. Flow: requestServerList -> initServerInfo -> updateServerList ->
        # saServerList -> initServerList -> serverInfoList (what UIServerList renders). The shared.switches.
        # EnableLocalServerList flag (default False) only controls whether the client's BAKED dev/QA server
        # table (iterServerData) is ALSO merged in; our downloaded line is included either way, so with the
        # default False the select-server screen shows ONLY the local fake server. The old-client line below
        # yields serverInfoList={'YumaLocal':[{'name':'YumaLocal','ip':'127.0.0.1','port':'20013',
        # 'groupid':'10001',...}]} with no exception.
        # with no exception. Override with ROS_SERVERLINE to serve a different/multi-line list (blank=empty).
        import os as _os
        line = _os.environ.get("ROS_SERVERLINE")
        if line is None:
            line = "RosOfflineReborn 2 1 2 0 RosOfflineReborn {0}:20013 {0}:20013 {0}:20013 10001 {0}:9999".format(PUBLIC_HOST)
        if not line.strip():
            return 200, "application/json", b'{"code":0,"reason":"","retcode":0,"result":0,"data":{}}', "[serverlist] EMPTY (ROS_SERVERLINE blank) -- select-server will be empty"
        body = (line + "\n").encode()
        return 200, "text/plain", body, "[serverlist] served %d server line(s) -> select-server shows 'RosOfflineReborn' (%dB)" % (line.count(chr(10)) + 1, len(body))
    if kind == "sdk":
        # NetEase anti-cheat / UniSDK init -> success shape so the client doesn't block on it.
        return 200, "application/json", b'{"code":0,"reason":"","retcode":0,"result":0,"data":{}}', "[application/json] sdk-init ok"
    if kind == "login":
        # UniSDK GAS/keypoint login reply. SCHEMA PROVEN by decompiling NtUniSdkMpayOversea.dll:
        # FUN_10013f40 (HTTP-resp parser) -> FUN_100113d0 (UNISDK_LOGIN_JSON decoder) -> FUN_10011880
        # (ntGameLoginSuccess). Success is STRUCTURAL -- NO code/result/reason/signature is checked.
        # The TWO load-bearing keys: top-level "status" (presence-gated, selects the login branch; value
        # unchecked) and "unisdk_login_json" (base64 of the identity JSON, stored verbatim into prop
        # UNISDK_LOGIN_JSON then base64-decoded + JSON-parsed for aid/sdkuid/gas_token/username/chl_sdk_json).
        # OMIT "dashen"/"adult_as_minor" so the minor / face-recognition detour is skipped. Identity must
        # match login_inject.py's LOGIN_OBJ (both routes converge on FUN_100113d0).
        # The POSTed SAUTH body is URL-encoded form data (NOT JSON) -> parse leniently only to ECHO identity.
        import urllib.parse as _ul

        def _pick(d, *keys):
            for k in keys:
                v = d.get(k)
                if isinstance(v, (list, tuple)):
                    v = v[0] if v else ""
                if v:
                    return str(v)
            return ""

        raw = (body or b"").decode("utf-8", "replace")
        fields = {}
        try:
            j = json.loads(raw or "{}")
            if isinstance(j, list) and j:
                j = j[0]
            if isinstance(j, dict):
                fields = j
        except Exception:
            try:
                fields = {k: v for k, v in _ul.parse_qsl(raw, keep_blank_values=True)}
            except Exception:
                fields = {}

        aid = _pick(fields, "aid", "sdkuid") or "900000001"
        sdkuid = _pick(fields, "sdkuid", "aid") or aid
        uname = _pick(fields, "username") or "RoSPreserve"
        gtoken = _pick(fields, "gas_token") or "OFFLINE_GAS_TOKEN_PLACEHOLDER"

        # INNER object: EXACTLY what FUN_100113d0 decodes; all-string values; aid/sdkuid non-empty; no "dashen".
        # chl_sdk_json is itself a JSON *string* (stringified), matching login_inject.py.
        inner = {"aid": aid, "sdkuid": sdkuid, "gas_token": gtoken, "username": uname,
                 "chl_sdk_json": json.dumps({"channel": "netease_global"}, separators=(",", ":"))}
        b64 = base64.b64encode(json.dumps(inner, separators=(",", ":")).encode("utf-8")).decode("ascii")

        # TOP-LEVEL: ONLY the keys a login parser actually reads (status REQUIRED-present,
        # unisdk_login_json REQUIRED-base64; aid/username optional echoes for USERINFO_AID/sdkuid).
        out = {"status": "ok",
               "aid": int(aid) if aid.isdigit() else aid,
               "username": uname,
               "unisdk_login_json": b64}
        b = json.dumps(out).encode("utf-8")
        return (200, "application/json", b,
                "[application/json] *** LOGIN/GAS keypoint -> ntGameLoginSuccess (aid=%s sdkuid=%s, unisdk_login_json %dB b64) ***" % (aid, sdkuid, len(b64)))
    if kind == "totallist":
        if EMPTY_PATCH:
            return 200, "application/octet-stream", EMPTY_TOTAL, "[octet] total_list EMPTY (zlib(pickle({})) -> 0 categories, 0 to patch)"
        # REAL format: serve the client's own res/md5_list VERBATIM (zlib+cPickle, local md5s -> 0 to patch).
        if PATCH_TOTAL_RAW:
            return 200, "application/octet-stream", PATCH_TOTAL_RAW, "[octet] total_list = res/md5_list verbatim (%d B, %d cats)" % (len(PATCH_TOTAL_RAW), len(PATCH_MASTER))
        return 200, FILELIST_CT, NPK_FILELIST_BODY, "[%s] total_list %s (%d B) [FALLBACK: md5_list not loaded]" % (FILELIST_CT, FILELIST_COMPRESS, len(NPK_FILELIST_BODY))
    if kind == "hashlist":
        if EMPTY_PATCH:
            return 200, "application/octet-stream", EMPTY_TOTAL, "[octet] hash_list EMPTY (zlib(pickle({})))"
        # Two kinds: the bare /total_list-style hash_list (master verbatim) vs a PER-FILE
        # /<relpath>_hash_list (e.g. x64/ros64.exe_hash_list) emitted during BeginDownloadPatch.
        # For per-file, return THAT file's own local md5 in the list[file_name] shape -> server==local
        # -> the file verifies -> ResourceFinish (not ResourceFailWithInfo).
        plo = (path or "")
        if "_hash_list" in plo and "/total" not in plo:
            rel = plo.split("/220329223258_pc/", 1)[-1].split("?", 1)[0]
            rel = rel[:-len("_hash_list")] if rel.endswith("_hash_list") else rel
            fp = os.path.join(APP, rel.replace("/", os.sep))
            if os.path.exists(fp):
                md5 = file_md5(fp); sz = os.path.getsize(fp)
                # ROS_HASHSHAPE sweeps the per-file hash_list shape (the 19 binaries fail with the default).
                hs = 0
                try: hs = int(_os.environ.get("ROS_HASHSHAPE", "0"))
                except ValueError: hs = 0
                full = {"file_name": rel, "md5": md5, "size": sz, "file_md5": md5, "file_size": sz,
                        "compress_size": 0, "compress_md5": md5}
                if hs == 0:    # list of one full dict (current)
                    b = json.dumps([full]).encode()
                elif hs == 1:  # single dict (not a list)
                    b = json.dumps(full).encode()
                elif hs == 2:  # bare md5 string (text/plain)
                    return 200, "text/plain", md5.encode(), "[text] per-file hash_list %s = bare md5" % rel
                elif hs == 3:  # {relpath: {md5,size}} nested (calcNpk-style)
                    b = json.dumps({rel: {"md5": md5, "size": sz}}).encode()
                elif hs == 4:  # {relpath: md5} flat
                    b = json.dumps({rel: md5}).encode()
                elif hs == 5:  # list of one [name, md5, size]
                    b = json.dumps([[rel, md5, sz]]).encode()
                elif hs == 6:  # {file_name:..., md5:..., size:...} with compress_size = sz (not 0)
                    b = json.dumps([{**full, "compress_size": sz}]).encode()
                else:
                    b = json.dumps([full]).encode()
                return 200, "application/json", b, "[json] per-file hash_list %s (hs=%d, local md5)" % (rel, hs)
            # unknown file -> empty list (nothing to verify)
            return 200, "application/json", b"[]", "[json] per-file hash_list %s -> [] (not local)" % rel
        body = PATCH_HASH_RAW or PATCH_TOTAL_RAW
        if body:
            return 200, "application/octet-stream", body, "[octet] hash_list verbatim (%d B)" % len(body)
        return 200, FILELIST_CT, NPK_FILELIST_BODY, "[%s] hash_list %s [FALLBACK]" % (FILELIST_CT, FILELIST_COMPRESS)
    if kind == "rawfile":
        # The patcher decided this file differs and is downloading its content. Serve the LOCAL bytes
        # (we declared the file's md5 == local md5, so the downloaded content verifies -> ResourceFinish).
        rel = path.split("_pc/", 1)[-1].split("?", 1)[0].lstrip("/")
        fp = os.path.join(APP, rel.replace("/", os.sep))
        if os.path.exists(fp) and os.path.isfile(fp):
            data = open(fp, "rb").read()
            return 200, "application/octet-stream", data, "[octet] RAW FILE %s (%d B local bytes)" % (rel, len(data))
        return 404, "text/plain", b"", "[404] raw file %s not on disk" % rel
    if kind == "filelist":
        if EMPTY_PATCH:
            return 200, "application/json", b"[]", "[application/json] file_list EMPTY [] (0 files in category -> nothing to patch)"
        # file_list_* = RAW JSON (first_pack_mgr.py:104 json.loads the body DIRECTLY -- no zlib.decompress).
        body = patch_filelist_body(path)
        return 200, "application/json", body, "[application/json] file_list json %s (%d B)" % (path.rsplit("/", 1)[-1].split("?", 1)[0], len(body))
    return 200, "application/json", b"{}", ">>> UNHANDLED (maybe the PATCH endpoint!): %s %s  -> returned {} <<<" % (host or "?", path)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _serve(self, method):
        length = int(self.headers.get("Content-Length", 0) or 0)
        body = self.rfile.read(length) if length else b""
        host = self.headers.get("Host", "")
        status, ctype, payload, summary = build_response(host, method, self.path, body)
        clog("[HIT] %s %s %s  from=%s" % (host or "?", method, self.path, self.client_address[0]))
        if "UNHANDLED" in summary:                       # collect unknown endpoints (incl. the patch one)
            try:
                with open(os.path.join(BASE, "UNHANDLED.txt"), "a", encoding="utf-8") as f:
                    f.write("%s %s %s    body=%s\n" % (host or "?", method, self.path, body[:300].decode("latin1")))
            except Exception:
                pass
        if ("appdump" in (host or "").lower() and "/upload" in self.path) or "crash" in self.path.lower():
            # SAVE the full crash minidump so we can read what faulted (module/exception)
            try:
                fn = os.path.join(BASE, "CRASH_%d.bin" % len(body))
                with open(fn, "wb") as f:
                    f.write(body)
                clog("  [*] CRASH DUMP saved -> %s (%d bytes)" % (fn, len(body)))
            except Exception as e:
                clog("  [!] crash save failed: %s" % e)
        if body:
            clog("      body(%d): %s" % (len(body), body[:200].decode("latin1")))
        clog("  -> %s" % summary)
        try:
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(payload)
        except Exception as e:
            clog("  -> send failed: %s" % e)

    def do_GET(self):
        self._serve("GET")

    def do_POST(self):
        self._serve("POST")

    def do_HEAD(self):
        self._serve("HEAD")


# ---- per-SNI cert generation: mint a cert for ANY hostname the client asks for, signed by our CA.
#      The final build validates certs against the Windows Root store, so we also install the CA there. ----
_PSNI = {}
_CA_C = None
_CA_K = None
_CRL_DER = None
# Schannel (the TLS stack the final build's curl uses) does a revocation check and FAILS CLOSED with
# CRYPT_E_NO_REVOCATION_CHECK when a leaf cert has no reachable CRL/OCSP. So every minted leaf carries a
# CRL Distribution Point pointing here, and we serve a valid (empty) CRL -> revocation check passes.
CRL_URL = "http://127.0.0.1/rosrevival.crl"


def _load_ca():
    global _CA_C, _CA_K
    if _CA_C is not None:
        return
    from cryptography import x509
    from cryptography.hazmat.primitives import serialization
    _CA_C = x509.load_pem_x509_certificate(open(os.path.join(TLS, "ca.crt"), "rb").read())
    _CA_K = serialization.load_pem_private_key(open(os.path.join(TLS, "ca.key"), "rb").read(), password=None)


def build_crl():
    """An empty CRL signed by our CA (no certs revoked). Lets Schannel's revocation check COMPLETE
    instead of failing with CRYPT_E_NO_REVOCATION_CHECK. DER-encoded (what CryptoAPI expects)."""
    global _CRL_DER
    if _CRL_DER is not None:
        return _CRL_DER
    import datetime
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    _load_ca()
    crl = (x509.CertificateRevocationListBuilder()
           .issuer_name(_CA_C.subject)
           .last_update(datetime.datetime(2020, 1, 1))
           .next_update(datetime.datetime(2035, 1, 1))
           .sign(private_key=_CA_K, algorithm=hashes.SHA256()))
    _CRL_DER = crl.public_bytes(serialization.Encoding.DER)
    return _CRL_DER


def cert_for_sni(sni):
    sni = (sni or "localhost").lower()
    if sni in _PSNI:
        return _PSNI[sni]
    clog("[TLS-SNI] client connected for host: %s" % sni)   # reveals the hotfix/update host
    import datetime
    import tempfile
    from cryptography import x509
    from cryptography.x509.oid import NameOID
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    _load_ca()
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    cert = (x509.CertificateBuilder()
            .subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, sni[:60])]))
            .issuer_name(_CA_C.subject)
            .public_key(key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(datetime.datetime(2020, 1, 1))
            .not_valid_after(datetime.datetime(2031, 1, 1))
            .add_extension(x509.SubjectAlternativeName([x509.DNSName(sni)]), critical=False)
            .add_extension(x509.CRLDistributionPoints([
                x509.DistributionPoint(
                    full_name=[x509.UniformResourceIdentifier(CRL_URL)],
                    relative_name=None, reasons=None, crl_issuer=None)]), critical=False)
            .sign(_CA_K, hashes.SHA256()))
    cf = tempfile.NamedTemporaryFile(delete=False, suffix=".crt")
    cf.write(cert.public_bytes(serialization.Encoding.PEM)); cf.close()
    kf = tempfile.NamedTemporaryFile(delete=False, suffix=".key")
    kf.write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL,
                               serialization.NoEncryption())); kf.close()
    _PSNI[sni] = (cf.name, kf.name)
    return _PSNI[sni]


def _sni_callback(sock, sni, ctx):
    if not sni:
        return
    try:
        cf, kf = cert_for_sni(sni)
        nctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        nctx.load_cert_chain(cf, kf)
        try:
            nctx.minimum_version = ssl.TLSVersion.TLSv1
        except Exception:
            pass
        try:
            nctx.set_ciphers("ALL:@SECLEVEL=0")
        except Exception:
            pass
        sock.context = nctx
    except Exception as e:
        clog("[!] sni cert for %s failed: %s" % (sni, e))


def install_ca():
    r = os.system('certutil -addstore -f Root "%s" >nul 2>&1' % os.path.join(TLS, "ca.crt"))
    if r == 0:
        clog("[*] installed CA into Windows Root store -> client now trusts our certs (any host)")
    else:
        clog("[!] certutil CA install FAILED (run as admin) -- strict-TLS hosts (the patch server) will reject")


def remove_ca():
    os.system('certutil -delstore Root "ROS-Revival-Local-CA" >nul 2>&1')


def make_tls_context():
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(certfile=os.path.join(TLS, "server.crt"), keyfile=os.path.join(TLS, "server.key"))
    ctx.check_hostname = False
    ctx.sni_callback = _sni_callback          # mint a matching cert for whatever host the client asks for
    try:
        ctx.minimum_version = ssl.TLSVersion.TLSv1
    except Exception:
        pass
    try:
        ctx.set_ciphers("ALL:@SECLEVEL=0")
    except Exception:
        pass
    return ctx


def start_http(port, scheme, tls_ctx=None):
    try:
        httpd = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    except OSError as e:
        clog("[!] %s :%d bind failed: %s" % (scheme, port, e))
        return
    httpd.daemon_threads = True
    if tls_ctx is not None:
        httpd.socket = tls_ctx.wrap_socket(httpd.socket, server_side=True)
    clog("[server] 0.0.0.0:%d %s OK" % (port, "TLS" if tls_ctx else "plain"))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()


HOSTS_PATH = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "drivers", "etc", "hosts")
HOSTS_MARKER = "# ROS-STUB"

# NetEase anti-hijack HTTPDNS talks to HARD-CODED IPs (bypassing the hosts file). The game hangs at 0%
# in SYN_SENT to these dead IPs. We can't hook ros64.exe (anti-cheat), so redirect at the IP level:
# assign each IP to the loopback interface -> the connection stays local and our stub (0.0.0.0:443) answers.
HARDCODED_IPS = [
    "59.111.137.162", "52.192.189.28", "106.2.69.141",          # observed/known anti-hijack HTTPDNS
    "220.181.30.195", "123.125.48.147", "123.58.173.219",
    "8.221.190.190", "34.102.237.119", "23.208.31.21",          # observed mpay/cdn endpoints
]
LOOPBACK_IF = "Loopback Pseudo-Interface 1"


def add_loopback_ips():
    ok = 0
    for ip in HARDCODED_IPS:
        r = os.system('netsh interface ipv4 add address "%s" %s 255.255.255.255 >nul 2>&1' % (LOOPBACK_IF, ip))
        if r == 0:
            ok += 1
    os.system("ipconfig /flushdns >nul 2>&1")
    if ok:
        clog("[*] loopback-redirected %d/%d hard-coded anti-hijack IPs -> stub (these bypass the hosts file)" % (ok, len(HARDCODED_IPS)))
    else:
        clog("[!] loopback IP redirect FAILED (need admin, or '%s' interface name differs)" % LOOPBACK_IF)
    return ok


def remove_loopback_ips():
    for ip in HARDCODED_IPS:
        os.system('netsh interface ipv4 delete address "%s" %s >nul 2>&1' % (LOOPBACK_IF, ip))
HOSTS_NAMES = [
    "httpdns.nie.netease.com", "listerr.nie.netease.com", "listsvr.x.netease.com",
    "g61.update.netease.com", "g18.update.netease.com", "g61.gph.netease.com", "g18.gph.netease.com",
    "gph.netease.com", "h45na.update.netease.com", "h45.update.netease.com", "update.netease.com",
    "unisdk.update.netease.com", "mbdl.update.netease.com", "impression.update.netease.com",
    "nsh-gph.necdn.leihuo.netease.com", "nsh-gdl.necdn.leihuo.netease.com",
    "matrix.netease.com", "applogsg.matrix.netease.com", "nie.netease.com",
    "optsdk.gameyw.easebar.com", "sdk-os.mpsdk.easebar.com", "qrcode-service.webapp.easebar.com",
    "whoami.nie.easebar.com",
    # --- FINAL build (1.610637, game-id g89na) hosts ---
    "h45na.update.easebar.com", "dns.update.easebar.com", "who.easebar.com", "appdump.nie.easebar.com",
    "acsdk.gameyw.easebar.com", "g89.update.netease.com", "g89.gph.netease.com", "g89na.update.easebar.com",
    "update.easebar.com", "gph.easebar.com", "listerr.nie.easebar.com", "listsvr.x.easebar.com",
    "mpay-os-server.webapp.easebar.com", "service.easebar.com",
    # --- from the final build's netease_global.data ---
    "mgbsdknaeast.matrix.easebar.com", "unisdk.update.easebar.com", "applog.matrix.easebar.com",
    "allysdk.matrix.easebar.com", "matrix.easebar.com", "mpsdk.easebar.com", "webapp.easebar.com",
    "gas3.matrix.easebar.com", "applogsg.matrix.easebar.com", "config.gph.netease.com",
    "g89na.update.netease.com", "g89na.gph.netease.com", "h45naxx1gb.update.netease.com",
    "nss.update.easebar.com", "nss.gph.easebar.com", "cdn.gph.netease.com",
    # --- GAS / keypoint login callback hosts (post-login; from the working lobby capture) ---
    "sigma-keypoint-h41na.proxima.nie.easebar.com", "drpf-h45na.proxima.nie.easebar.com",
    "proxima.nie.easebar.com", "sigma-keypoint.proxima.nie.easebar.com",
]


def add_hosts():
    """Redirect ALL the NetEase update/gph/httpdns/sdk hosts to HOSTS_TARGET. ALWAYS refresh the block:
    a stale block (from before newer easebar hosts were added) was being SKIPPED, so the patch-list
    host h45na.update.easebar.com never got redirected and the game stalled at 'Retrieving patch lists'."""
    try:
        import re
        with open(HOSTS_PATH, "r", encoding="utf-8", errors="replace") as f:
            cur = f.read()
        # strip any previous ROS-STUB block, then (re)write the CURRENT full list
        cur = re.sub(r"\n?%s START\n.*?%s END\n?" % (re.escape(HOSTS_MARKER), re.escape(HOSTS_MARKER)),
                     "\n", cur, flags=re.S)
        if not cur.endswith("\n"):
            cur += "\n"
        block = "%s START\n" % HOSTS_MARKER + "".join("%s %s\n" % (HOSTS_TARGET, n) for n in HOSTS_NAMES) + "%s END\n" % HOSTS_MARKER
        with open(HOSTS_PATH, "w", encoding="utf-8") as f:
            f.write(cur + block)
        os.system("ipconfig /flushdns >nul 2>&1")
        clog("[*] hosts redirect REFRESHED: %d hosts -> %s (incl. h45na.update.easebar.com)" % (len(HOSTS_NAMES), HOSTS_TARGET))
        return True
    except Exception as e:
        clog("[!] COULD NOT edit hosts (RUN AS ADMINISTRATOR): %s" % e)
        return False


def remove_hosts():
    try:
        import re
        with open(HOSTS_PATH, "r", encoding="utf-8", errors="replace") as f:
            cur = f.read()
        new = re.sub(r"\n?%s START\n.*?%s END\n?" % (re.escape(HOSTS_MARKER), re.escape(HOSTS_MARKER)), "\n", cur, flags=re.S)
        if new != cur:
            with open(HOSTS_PATH, "w", encoding="utf-8") as f:
                f.write(new)
            os.system("ipconfig /flushdns >nul 2>&1")
    except Exception:
        pass


def connect_hook_loop(process_name="ros.exe"):
    """Attach the ws2_32 connect-hook to the game so EVERY outbound connection (incl. hard-coded IPs)
    is redirected to 127.0.0.1 -> our servers. This is what a hosts file cannot do."""
    try:
        import frida
    except ImportError:
        clog("[!] frida not installed -> NO connect-hook. Hard-coded HTTPDNS IPs will NOT be caught.")
        return
    device = frida.get_local_device()
    attached = {}

    def on_message(msg, data):
        if msg.get("type") != "send":
            return
        p = msg.get("payload", {})
        if p.get("t") == "ready":
            clog("[hook] ws2_32 connect/WSAConnect hooked -> all connections -> 127.0.0.1")
        elif p.get("t") == "conn":
            clog("[%s] %s -> %s:%d [redirected]" % (process_name, p.get("fn"), p.get("ip"), p.get("port")))

    clog("[*] connect-hook: waiting for the LAUNCHER (ros.exe / ros_launcher.exe) ...")
    while True:
        try:
            # ONLY the launcher -- NEVER ros64.exe (the game has NeacSafe anti-cheat; Frida on it = instant
            # close). The game's own traffic reaches us via the hosts redirect instead.
            procs = [pr for pr in device.enumerate_processes()
                     if pr.name.lower() in ("ros.exe", "ros_launcher.exe", "ros_copy.exe")]
        except Exception:
            time.sleep(1.0)
            continue
        for pr in procs:
            if pr.pid in attached:
                continue
            try:
                session = device.attach(pr.pid)
                script = session.create_script(CONNECT_HOOK_JS)
                script.on("message", on_message)
                script.load()
                attached[pr.pid] = (session, script)
                clog("[*] connect-hook attached to %s pid=%d" % (process_name, pr.pid))
            except Exception as e:
                clog("[!] attach %d failed: %s" % (pr.pid, e))
        for pid in list(attached):
            if pid not in (pr.pid for pr in procs):
                attached.pop(pid, None)
        time.sleep(0.6)


def main():
    global MANIFEST, MANIFEST_N, VERSION_PLIST, NPK_VERSION_JSON, NPK_FILELIST_JSON, FILELIST_JSON_ZLIB, FILELIST_JSON_RAW

    if "--refresh-hosts" in sys.argv:
        ok = add_hosts()
        print("[*] hosts refresh %s. The looping game should now resolve the patch host -> the stub."
              % ("DONE" if ok else "FAILED (run as administrator)"), flush=True)
        return

    rebuild = "--rebuild" in sys.argv
    MANIFEST, MANIFEST_N = build_manifest(rebuild=rebuild)
    VERSION_PLIST = build_version_plist()
    NPK_VERSION_JSON = build_npk_version_json()
    NPK_FILELIST_JSON = build_filelist_json()
    FILELIST_JSON_RAW = NPK_FILELIST_JSON                         # RAW JSON -- client json.loads directly
    FILELIST_JSON_ZLIB = zlib.compress(NPK_FILELIST_JSON, 9)      # fallback (unused; kept for --zlib toggle)
    clog("[*] file_list_* body: RAW JSON %d B (client json.loads directly -- no zlib.decompress; "
         "zlib(JSON) loops because json.loads on `78 9c` fails)" % len(FILELIST_JSON_RAW))
    compress_filelist()   # legacy fallback body (used only if res/md5_list can't be loaded below)
    load_patch_lists()    # REAL gph total_list/file_list bodies = client's own res/md5_list (verbatim + slices)

    if "--selftest" in sys.argv:
        for host, path in [("g61.update.netease.com", "/pl/h45na_hc"),
                           ("g61.update.netease.com", "/pl/npk_version_na_pc.plist"),
                           ("httpdns.nie.netease.com", "/v3/d?domain=g61.gph.netease.com"),
                           ("listerr.nie.netease.com", "/query?errcode=41006")]:
            st, ct, b, s = build_response(host, "GET", path)
            print("%-26s %-34s -> %d %s" % (host, path, st, s))
        print("manifest first line:", MANIFEST.splitlines()[0].decode() if MANIFEST else "(empty)")
        return

    try:
        open(LIVE_LOG, "w").close()
    except Exception:
        pass

    clog("[*] RUN-MARKER %s" % os.environ.get("ROS_RUN_MARKER", "UNMARKED"))
    clog("[*] RoS stub server. manifest = %d entries (%d B)" % (MANIFEST_N, len(MANIFEST)))
    _SHAPE_NAMES = {0:"FLAT", 1:"NESTED", 2:"NESTED+file_list[str]", 3:"NESTED+file_list[dict]",
                    4:"FLAT size=str", 5:"NESTED+extra", 6:"NESTED size=str", 7:"descriptor",
                    8:"list[name]", 9:"list[file_name+all]", 10:"list[file_name+md5/size]",
                    11:"list[file_name+file_md5/size]", 12:"list+compress_size",
                    13:"list+compress_size=0", 14:"list min+compress_size"}
    clog("[*] >>> SHAPE SWEEP: ROS_SHAPE=%d (%s) <<<  (npk_version + file_list_* use this shape)"
         % (_current_shape(), _SHAPE_NAMES.get(_current_shape(), "?")))
    if "--no-hosts" not in sys.argv:
        add_hosts()   # the fix: make g61.update/httpdns/gph actually resolve to us, like listerr did
        install_ca()  # so the final build (validates against Windows Root store) trusts our TLS certs
        if "--no-ip-redirect" not in sys.argv:
            add_loopback_ips()   # catch the hard-coded anti-hijack IPs that hang the patcher at 0%
    tls_ctx = None
    try:
        tls_ctx = make_tls_context()
    except Exception as e:
        clog("[!] TLS cert load failed (%s)" % e)
    clog("[*] DES HTTPDNS: %s" % ("ENABLED (wsdns DES-ECB-PKCS5)" if _HAS_DES else "DISABLED (pip install pycryptodome)"))
    http_port, https_port = 80, 443
    if "--alt-ports" in sys.argv:        # for isolated verification when 80/443 are squatted
        global CRL_URL
        http_port, https_port = 8080, 8443
        CRL_URL = "http://127.0.0.1:8080/rosrevival.crl"
    clog("[*] CRL distribution point baked into certs: %s" % CRL_URL)
    start_http(http_port, "HTTP")
    start_http(https_port, "HTTPS", tls_ctx)
    if "--no-hook" not in sys.argv:
        threading.Thread(target=connect_hook_loop, daemon=True).start()  # catch hard-coded IPs
    clog("[*] serving. Launch the game now (the connect-hook attaches automatically). Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        print("\n[*] stopped.", flush=True)
        if "--no-hosts" not in sys.argv:
            remove_hosts()
            remove_ca()
            if "--no-ip-redirect" not in sys.argv:
                remove_loopback_ips()
        try:
            open(LIVE_LOG, "w").close()
        except Exception:
            pass


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[*] stopped.", flush=True)
