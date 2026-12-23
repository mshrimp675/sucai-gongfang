"""Keep yt-dlp fresh without reinstalling the app.

YouTube changes often, so the installed app downloads new yt-dlp / yt-dlp-ejs wheels from PyPI
into DATA/pylib and puts the newest one ahead of the bundled copy on the next launch.
Call activate() BEFORE importing yt_dlp.
"""
import hashlib
import json
import os
import shutil
import sys
import threading
import urllib.request
import zipfile

from i18n import t
from paths import DATA, FROZEN, RES

LIB = os.path.join(DATA, "pylib")
PKGS = {"yt-dlp": "yt_dlp", "yt-dlp-ejs": "yt_dlp_ejs"}
ENABLED = FROZEN or os.environ.get("MB_UPDATER") == "1"
state = {"status": "idle", "message": ""}


def _ver(v):
    out = []
    for p in str(v).replace("-", ".").split("."):
        out.append(int(p) if p.isdigit() else 0)
    return tuple(out)


def _installed(module):
    """Downloaded copies: list of (version, folder)."""
    res = []
    if os.path.isdir(LIB):
        for name in os.listdir(LIB):
            if name.startswith(module + "-") and os.path.isdir(os.path.join(LIB, name)):
                res.append((_ver(name[len(module) + 1:]), os.path.join(LIB, name)))
    return sorted(res, reverse=True)


def activate():
    if FROZEN:  # bundled pure-python copies live outside the frozen archive so they can be overridden
        bundled = os.path.join(RES, "pylib")
        if os.path.isdir(bundled):
            sys.path.insert(0, bundled)
    if not ENABLED:
        return
    for module in PKGS.values():
        found = _installed(module)
        for _v, old in found[1:]:
            shutil.rmtree(old, ignore_errors=True)
        if found:
            sys.path.insert(0, found[0][1])


def _current_version(module):
    try:
        if module == "yt_dlp":
            from yt_dlp.version import __version__
            return __version__
        import importlib
        m = importlib.import_module(module)
        return getattr(m, "__version__", None) or getattr(getattr(m, "_version", None), "version", "0")
    except Exception:  # noqa: BLE001
        return "0"


def _fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "SucaiGongfang-updater"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def _update_one(pkg, module):
    meta = _fetch_json(f"https://pypi.org/pypi/{pkg}/json")
    latest = meta["info"]["version"]
    if _ver(latest) <= _ver(_current_version(module)):
        return False
    if _installed(module) and _installed(module)[0][0] >= _ver(latest):
        return True  # already downloaded, waiting for restart
    wheel = next(f for f in meta["urls"] if f["packagetype"] == "bdist_wheel")
    os.makedirs(LIB, exist_ok=True)
    tmp = os.path.join(LIB, f"_{module}.whl")
    req = urllib.request.Request(wheel["url"], headers={"User-Agent": "SucaiGongfang-updater"})
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
        shutil.copyfileobj(r, f)
    with open(tmp, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != wheel["digests"]["sha256"]:
            os.remove(tmp)
            raise RuntimeError(t("下载的更新文件校验失败", "The downloaded update failed its check"))
    dest = os.path.join(LIB, f"{module}-{latest}")
    staging = dest + ".part"
    shutil.rmtree(staging, ignore_errors=True)
    with zipfile.ZipFile(tmp) as z:
        z.extractall(staging)
    os.remove(tmp)
    shutil.rmtree(dest, ignore_errors=True)
    os.rename(staging, dest)
    return True


def check_async():
    if not ENABLED:
        return

    def run():
        state["status"] = "checking"
        try:
            changed = [pkg for pkg, mod in PKGS.items() if _update_one(pkg, mod)]
            if changed:
                state.update(status="ready", message=t("下载组件已更新，下次打开时生效", "Downloader updated; takes effect next time you open the app"))
            else:
                state.update(status="latest", message=t("下载组件已是最新", "Downloader is up to date"))
        except Exception as e:  # noqa: BLE001
            state.update(status="error", message=t(f"检查更新失败：{e}", f"Update check failed: {e}"))

    threading.Thread(target=run, daemon=True).start()
