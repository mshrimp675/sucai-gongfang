"""Where things live, in development and in the installed (PyInstaller) app."""
import json
import os
import shutil
import sys

FROZEN = getattr(sys, "frozen", False)
HERE = os.path.dirname(os.path.abspath(__file__))
RES = getattr(sys, "_MEIPASS", HERE)  # read-only resources (ui/, bin/, config.json)
if FROZEN:
    DATA = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "SucaiGongfang")
else:
    DATA = os.path.join(HERE, ".data")
os.makedirs(DATA, exist_ok=True)


def _winget_find(name):
    base = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages")
    for root, _d, files in os.walk(base):
        if name + ".exe" in files:
            return os.path.join(root, name + ".exe")
    return None


def _bundled(name):
    p = os.path.join(RES, "bin", name + ".exe")
    return p if os.path.exists(p) else None


def find_ffmpeg():
    p = _bundled("ffmpeg")
    if p:
        return p
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:  # noqa: BLE001
        return shutil.which("ffmpeg") or _winget_find("ffmpeg")


def find_deno():
    return _bundled("deno") or shutil.which("deno") or _winget_find("deno")


def load_config():
    cfg = {"app_version": "1.0.0", "gumroad_product_id": "", "gumroad_url": "", "website": "", "repo": ""}
    try:
        with open(os.path.join(RES, "config.json"), encoding="utf-8") as f:
            cfg.update(json.load(f))
    except (OSError, ValueError):
        pass
    return cfg


CONFIG = load_config()
