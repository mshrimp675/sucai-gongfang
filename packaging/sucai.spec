# PyInstaller spec for 素材工坊 (onedir, windowed).
# Build with packaging\build.ps1 — it copies ffmpeg/deno into packaging\bin first.
import os
import yt_dlp
import yt_dlp_ejs
from PyInstaller.utils.hooks import collect_all

ROOT = os.path.abspath(os.path.join(SPECPATH, ".."))
BIN = os.path.join(SPECPATH, "bin")

datas = [(os.path.join(ROOT, "ui"), "ui"), (os.path.join(ROOT, "config.json"), "."), (os.path.join(ROOT, "icon.ico"), ".")]
binaries = [(os.path.join(BIN, "ffmpeg.exe"), "bin"), (os.path.join(BIN, "deno.exe"), "bin")]
hiddenimports = []
for pkg in ("webview", "pillow_heif", "clr_loader", "pythonnet"):
    d, b, h = collect_all(pkg)
    datas += d; binaries += b; hiddenimports += h

a = Analysis([os.path.join(ROOT, "app.py")], pathex=[ROOT], binaries=binaries, datas=datas,
             hiddenimports=hiddenimports + ["yt_dlp", "yt_dlp_ejs"], excludes=["tkinter", "matplotlib", "numpy", "torch"],
             noarchive=False)

# Ship yt-dlp as plain source under pylib/ (not inside the frozen archive) so the in-app updater can override it.
a.pure = [m for m in a.pure if not (m[0] == "yt_dlp" or m[0].startswith("yt_dlp.") or m[0].startswith("yt_dlp_ejs"))]
extra = Tree(os.path.dirname(yt_dlp.__file__), prefix="pylib/yt_dlp", excludes=["__pycache__", "*.pyc"])
extra += Tree(os.path.dirname(yt_dlp_ejs.__file__), prefix="pylib/yt_dlp_ejs", excludes=["__pycache__", "*.pyc"])

pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="SucaiGongfang", console=False,
          icon=os.path.join(ROOT, "icon.ico"), version=os.path.join(SPECPATH, "version.txt"))
coll = COLLECT(exe, a.binaries, a.datas, extra, name="SucaiGongfang", upx=False)
