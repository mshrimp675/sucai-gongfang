"""素材工坊 Footage Workshop: free download + convert toolbox that runs on your own computer.
pywebview UI + yt-dlp + ffmpeg + Pillow. Bilingual (English default, 中文).
"""
import json
import os
import re
import subprocess
import threading
import time
import urllib.request
import uuid
import webbrowser
from concurrent.futures import ThreadPoolExecutor

import updater
from paths import CONFIG, DATA, RES, find_deno, find_ffmpeg

updater.activate()  # must run before yt_dlp is imported

import webview  # noqa: E402
import yt_dlp  # noqa: E402
from webview.dom import DOMEventHandler  # noqa: E402

from licensing import License  # noqa: E402
import i18n  # noqa: E402
from i18n import t  # noqa: E402

SETTINGS_FILE = os.path.join(DATA, "settings.json")
HOME_DL = os.path.join(os.path.expanduser("~"), "Downloads")
_OLD_DL = os.path.join(HOME_DL, "YouTube下载")  # 1.x default, kept if it already exists
DEFAULTS = {
    "download_dir": _OLD_DL if os.path.isdir(_OLD_DL) else os.path.join(HOME_DL, "Footage Workshop"),
    "convert_mode": "beside",  # beside | folder
    "convert_dir": os.path.join(HOME_DL, "Footage Workshop", "Converted"),
    "lang": "en",  # en | zh
}
NOWIN = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".mts", ".m2ts", ".mxf", ".flv", ".wmv", ".3gp", ".mpg", ".mpeg", ".ts"}
AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus", ".wma", ".aiff", ".aif"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".bmp", ".tif", ".tiff", ".gif", ".avif"}

WINDOW = None


FFMPEG = find_ffmpeg()
DENO = find_deno()
if DENO and os.path.dirname(DENO) not in os.environ.get("PATH", ""):
    os.environ["PATH"] = os.path.dirname(DENO) + os.pathsep + os.environ.get("PATH", "")


def installer_lang():
    """Language picked in the installer (HKCU\Software\SucaiGongfang lang), or None."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\SucaiGongfang") as k:
            v = winreg.QueryValueEx(k, "lang")[0]
            return v if v in ("en", "zh") else None
    except OSError:
        return None


def load_settings():
    s = dict(DEFAULTS)
    saved = {}
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            saved = json.load(f)
    except (OSError, ValueError):
        pass
    s.update(saved)
    if "lang" not in saved:
        s["lang"] = installer_lang() or "en"
    return s


def parse_time(t_):
    """'90' / '1:30' / '00:01:30.5' -> seconds (float) or None."""
    t_ = (t_ or "").strip().replace("：", ":")
    if not t_:
        return None
    try:
        parts = [float(p) for p in t_.split(":")]
    except ValueError:
        raise ValueError(t(f"看不懂的时间：{t_}（例：1:30 或 90）", f"Can't read the time \"{t_}\" (try 1:30 or 90)"))
    sec = 0.0
    for p in parts:
        sec = sec * 60 + p
    return sec


def unique_path(path):
    if not os.path.exists(path):
        return path
    base, ext = os.path.splitext(path)
    i = 2
    while os.path.exists(f"{base} ({i}){ext}"):
        i += 1
    return f"{base} ({i}){ext}"


def probe(path):
    """Duration / resolution / codecs, read from `ffmpeg -i` (no ffprobe needed)."""
    try:
        r = subprocess.run([FFMPEG, "-hide_banner", "-i", path], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", creationflags=NOWIN, timeout=30)
    except Exception:  # noqa: BLE001
        return {}
    s = r.stderr or ""
    info = {"duration": 0.0}
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", s)
    if m:
        info["duration"] = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
    for line in s.splitlines():
        if "Stream #" not in line:
            continue
        if "Video:" in line and "width" not in info and "attached pic" not in line:
            vm = re.search(r"Video:\s*(\w+)", line)
            rm = re.search(r"[ ,](\d{2,5})x(\d{2,5})[ ,\[]", line + " ")
            if rm:
                info.update(width=int(rm[1]), height=int(rm[2]), vcodec=vm[1] if vm else None)
        elif "Audio:" in line and "acodec" not in info:
            am = re.search(r"Audio:\s*(\w+)", line)
            info["acodec"] = am[1] if am else None
    return info


CARDS_FILE = os.path.join(DATA, "cards.json")
CARD_FIELDS = ("tag", "title", "text", "cta")
BUILTIN_CARDS = [
    {"id": "ccb-ig", "kind": "link", "url": "https://www.instagram.com/coolcoolbird_production/",
     "tag": "COOL COOL BIRD PRODUCTION", "tag_en": "COOL COOL BIRD PRODUCTION",
     "title": "关注我们的 IG：@coolcoolbird_production", "title_en": "Follow us on IG: @coolcoolbird_production",
     "text": "做这个 App 的影视团队，看看我们的幕后和新作品。", "text_en": "The film crew behind this app. Behind the scenes and new work.",
     "cta": "去看看", "cta_en": "Follow"},
    {"id": "tip-1", "kind": "pro",
     "tag": "支持一下", "tag_en": "Support",
     "title": "素材工坊对所有人免费", "title_en": "Footage Workshop is free for everyone",
     "text": "帮你省了时间的话，打赏一杯咖啡，让它继续更新。", "text_en": "If it saved you time, a small tip keeps it updated.",
     "cta": "打赏", "cta_en": "Leave a tip"},
    {"id": "star-1", "kind": "link", "url": "https://github.com/mshrimp675/sucai-gongfang",
     "tag": "支持一下", "tag_en": "Support",
     "title": "觉得好用？到 GitHub 点一颗星", "title_en": "Like it? Give it a star on GitHub",
     "text": "让更多剪辑人找到这个没有弹窗的工具。", "text_en": "Help other editors find a tool without pop-ups.",
     "cta": "去点星", "cta_en": "Star it"},
]


def clean_cards(raw):
    """Keep only well-formed cards; non-Pro cards must link to https."""
    out = []
    for c in raw if isinstance(raw, list) else []:
        if not isinstance(c, dict) or not c.get("id") or not c.get("title"):
            continue
        kind = c.get("kind", "link")
        if kind != "pro" and not str(c.get("url", "")).startswith("https://"):
            continue
        keys = ("id", "kind", "url", *CARD_FIELDS, *(f + "_en" for f in CARD_FIELDS))
        out.append({k: str(c.get(k) or "")[:200] for k in keys} | {"kind": kind})
    return out[:12]


def load_cards():
    try:
        with open(CARDS_FILE, encoding="utf-8") as f:
            saved = json.load(f)
            if saved.get("v") != 2:  # cache from 1.x had paid-Pro cards
                return BUILTIN_CARDS
            cards = clean_cards(saved.get("cards", []))
            if cards:
                return cards
    except (OSError, ValueError, AttributeError):
        pass
    return BUILTIN_CARDS


class Cancelled(Exception):
    pass


class Job:
    def __init__(self, kind, title):
        self.id = uuid.uuid4().hex[:8]
        self.kind = kind
        self.title = title
        self.status = "queued"  # queued running done error cancelled
        self.progress = 0.0
        self.detail = t("排队中", "Waiting")
        self.output = None
        self.cancel = False
        self.proc = None
        self.created = time.time()

    def view(self):
        return {k: getattr(self, k) for k in ("id", "kind", "title", "status", "progress", "detail", "output")}


class Api:
    def __init__(self):
        self._settings = load_settings()
        i18n.set_lang(self._settings.get("lang"))
        self._jobs = {}
        self._order = []
        self._lock = threading.Lock()
        self._dl_pool = ThreadPoolExecutor(max_workers=2)
        self._cv_pool = ThreadPoolExecutor(max_workers=1)
        self._license = License()
        self._license.recheck_async()
        self._app_update = {}
        self._cards = load_cards()
        updater.check_async()
        threading.Thread(target=self._check_app_update, daemon=True).start()
        threading.Thread(target=self._refresh_cards, daemon=True).start()

    # ---------- settings / dialogs ----------
    def get_settings(self):
        return {**self._settings, "ffmpeg": bool(FFMPEG), "deno": bool(DENO)}

    def set_setting(self, key, value):
        if key in DEFAULTS:
            self._settings[key] = value
            if key == "lang":
                i18n.set_lang(value)
                if WINDOW:
                    WINDOW.title = t("素材工坊", "Footage Workshop")
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(self._settings, f, ensure_ascii=False, indent=2)
        return self.get_settings()

    # ---------- supporter key / about ----------
    def license_status(self):
        return self._license.status()

    def activate_license(self, key):
        r = self._license.activate(key)
        return {**r, "status": self._license.status()}

    def deactivate_license(self):
        return self._license.deactivate()

    def cards(self):
        """Recommendation cards, in the current language (none for supporters)."""
        if self._license.licensed:
            return []
        return [{"id": c["id"], "kind": c.get("kind", ""), **{k: i18n.pick(c, k) for k in CARD_FIELDS}} for c in self._cards]

    def open_card(self, card_id):
        for c in self._cards:
            if c.get("id") == card_id:
                if c.get("kind") == "pro":
                    return self.open_url("buy")
                url = c.get("url", "")
                if url.startswith("https://"):
                    webbrowser.open(url)
                    return True
        return False

    def _refresh_cards(self):
        site = CONFIG.get("website")
        if not site:
            return
        try:
            req = urllib.request.Request(site.rstrip("/") + "/cards.json", headers={"User-Agent": "SucaiGongfang"})
            with urllib.request.urlopen(req, timeout=15) as r:
                data = json.load(r)
            cards = clean_cards(data.get("cards_v2") or data.get("cards", []))
            if cards:
                self._cards = cards
            with open(CARDS_FILE, "w", encoding="utf-8") as f:
                json.dump({"v": 2, "cards": self._cards}, f, ensure_ascii=False, indent=2)
        except Exception:  # noqa: BLE001  offline: keep cached/built-in cards
            pass

    def open_url(self, which):
        url = {"buy": self._license.status().get("buy_url"), "website": CONFIG.get("website"),
               "repo": f"https://github.com/{CONFIG['repo']}" if CONFIG.get("repo") else "",
               "release": self._app_update.get("url", ""),
               "instagram": CONFIG.get("instagram", ""),
               "instagram_dm": "https://ig.me/m/" + CONFIG.get("instagram", "").rstrip("/").rsplit("/", 1)[-1] if CONFIG.get("instagram") else ""}.get(which)
        if url and url.startswith("https://"):
            webbrowser.open(url)
            return True
        return False

    def about(self):
        return {"version": CONFIG.get("app_version"), "yt_dlp": yt_dlp.version.__version__,
                "updater": dict(updater.state), "app_update": self._app_update,
                "website": CONFIG.get("website"), "repo": CONFIG.get("repo")}

    def _check_app_update(self):
        repo = CONFIG.get("repo")
        if not repo:
            return
        try:
            req = urllib.request.Request(f"https://api.github.com/repos/{repo}/releases/latest",
                                         headers={"User-Agent": "SucaiGongfang", "Accept": "application/vnd.github+json"})
            with urllib.request.urlopen(req, timeout=15) as r:
                rel = json.load(r)
            latest = (rel.get("tag_name") or "").lstrip("v")
            if latest and updater._ver(latest) > updater._ver(CONFIG.get("app_version", "0")):
                self._app_update = {"version": latest, "url": rel.get("html_url", "")}
        except Exception:  # noqa: BLE001
            pass

    def pick_folder(self, key):
        r = WINDOW.create_file_dialog(webview.FileDialog.FOLDER, directory=self._settings.get(key, HOME_DL))
        if r:
            return self.set_setting(key, r[0])
        return self.get_settings()

    def pick_files(self, kind):
        allf = t("所有文件", "All files") + " (*.*)"
        types = {
            "any": (t("视频、音频、图片", "Video, audio, images") + " (*.mp4;*.mov;*.mkv;*.avi;*.webm;*.m4v;*.mts;*.mxf;*.flv;*.wmv;*.mp3;*.wav;*.m4a;*.aac;*.flac;*.ogg;*.opus;*.jpg;*.jpeg;*.png;*.webp;*.heic;*.heif;*.bmp;*.tif;*.tiff;*.avif)", allf),
            "media": (t("视频和音频", "Video and audio") + " (*.mp4;*.mov;*.mkv;*.avi;*.webm;*.m4v;*.mts;*.mxf;*.mp3;*.wav;*.m4a;*.aac;*.flac;*.ogg;*.opus)", allf),
            "video": (t("视频", "Video") + " (*.mp4;*.mov;*.mkv;*.avi;*.webm;*.m4v;*.mts;*.mxf;*.flv;*.wmv)", allf),
            "image": (t("图片", "Images") + " (*.jpg;*.jpeg;*.png;*.webp;*.heic;*.heif;*.bmp;*.tif;*.tiff;*.avif)", allf),
        }[kind]
        r = WINDOW.create_file_dialog(webview.FileDialog.OPEN, allow_multiple=True, file_types=types)
        return self.describe_files(list(r or []))

    def describe_files(self, paths):
        out = []
        for p in paths:
            ext = os.path.splitext(p)[1].lower()
            kind = "video" if ext in VIDEO_EXT else "audio" if ext in AUDIO_EXT else "image" if ext in IMAGE_EXT else "other"
            item = {"path": p, "name": os.path.basename(p), "kind": kind,
                    "size": os.path.getsize(p) if os.path.exists(p) else 0}
            if kind in ("video", "audio"):
                item.update(probe(p))
            elif kind == "image":
                try:
                    from PIL import Image
                    import pillow_heif
                    pillow_heif.register_heif_opener()
                    with Image.open(p) as im:
                        item.update(width=im.width, height=im.height)
                except Exception:  # noqa: BLE001
                    pass
            out.append(item)
        return out

    def open_path(self, path):
        if path and os.path.exists(path):
            if os.path.isdir(path):
                os.startfile(path)
            else:
                subprocess.Popen(["explorer", "/select,", os.path.normpath(path)])

    def open_file(self, path):
        if path and os.path.exists(path):
            os.startfile(path)

    def open_folder(self, key):
        d = self._settings.get(key)
        os.makedirs(d, exist_ok=True)
        os.startfile(d)

    # ---------- jobs ----------
    def list_jobs(self):
        with self._lock:
            return [self._jobs[i].view() for i in reversed(self._order)]

    def cancel_job(self, jid):
        j = self._jobs.get(jid)
        if j and j.status in ("queued", "running"):
            j.cancel = True
            if j.proc:
                try:
                    j.proc.kill()
                except OSError:
                    pass
            if j.status == "queued":
                j.status, j.detail = "cancelled", t("已取消", "Cancelled")
        return True

    def clear_finished(self):
        with self._lock:
            self._order = [i for i in self._order if self._jobs[i].status in ("queued", "running")]
            self._jobs = {i: self._jobs[i] for i in self._order}
        return True

    def _new_job(self, kind, title):
        j = Job(kind, title)
        with self._lock:
            self._jobs[j.id] = j
            self._order.append(j.id)
        return j

    def _run(self, j, fn):
        if j.cancel:
            return
        j.status, j.detail = "running", t("开始…", "Starting…")
        try:
            fn(j)
            if j.cancel:
                raise Cancelled
            j.status, j.progress = "done", 100
            j.detail = t("完成", "Done")
        except (Cancelled, yt_dlp.utils.DownloadCancelled):
            j.status, j.detail = "cancelled", t("已取消", "Cancelled")
            if j.output and os.path.exists(j.output) and j.kind != "download":
                try:
                    os.remove(j.output)
                except OSError:
                    pass
            j.output = None
        except Exception as e:  # noqa: BLE001
            msg = re.sub(r"\x1b\[[0-9;]*m", "", str(e)).replace("ERROR: ", "")
            j.status, j.detail = "error", friendly_error(msg)

    # ---------- online download ----------
    def fetch_info(self, url):
        opts = {"quiet": True, "no_warnings": True, "noplaylist": True, "skip_download": True,
                "extract_flat": "in_playlist"}
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url.strip(), download=False)
        except Exception as e:  # noqa: BLE001
            return {"error": friendly_error(re.sub(r"\x1b\[[0-9;]*m", "", str(e)).replace("ERROR: ", ""))}
        heights = sorted({f.get("height") for f in info.get("formats") or [] if f.get("height")}, reverse=True)
        thumb = info.get("thumbnail")
        if not thumb and info.get("thumbnails"):
            thumb = info["thumbnails"][-1].get("url")
        return {
            "title": info.get("title"), "uploader": info.get("uploader") or info.get("channel"),
            "duration": info.get("duration"), "thumbnail": thumb, "site": info.get("extractor_key"),
            "heights": heights[:8], "is_playlist": info.get("_type") == "playlist",
            "count": len(info.get("entries") or []) if info.get("_type") == "playlist" else 1,
        }

    def add_downloads(self, urls, o):
        jobs = []
        for url in urls:
            j = self._new_job("download", url)
            self._dl_pool.submit(self._run, j, lambda job, u=url: self._download(job, u, o))
            jobs.append(j.id)
        return jobs

    def _download(self, j, url, o):
        out = self._settings["download_dir"]
        os.makedirs(out, exist_ok=True)

        def hook(d):
            if j.cancel:
                raise yt_dlp.utils.DownloadCancelled()
            info = d.get("info_dict") or {}
            if info.get("title"):
                j.title = info["title"]
            if d["status"] == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                done = d.get("downloaded_bytes", 0)
                j.progress = done / total * 100 if total else j.progress
                vid_only = info.get("vcodec") not in (None, "none") and info.get("acodec") in (None, "none")
                aud_only = info.get("vcodec") in (None, "none")
                part = t("画面", " video") if vid_only else t("声音", " audio") if aud_only else ""
                speed = (d.get("speed") or 0) / 1e6
                n = info.get("playlist_index")
                pre = t(f"第 {n} 个，", f"#{n}, ") if n and o.get("playlist") else ""
                j.detail = t(f"{pre}下载{part} {j.progress:.0f}%，{speed:.1f} MB/s",
                             f"{pre}downloading{part} {j.progress:.0f}%, {speed:.1f} MB/s")
            elif d["status"] == "finished":
                j.detail = t("处理中…", "Processing…")
                j.output = d.get("filename") or j.output

        def pp_hook(d):
            if j.cancel:
                raise yt_dlp.utils.DownloadCancelled()
            if d.get("status") == "started":
                j.detail = {"FFmpegExtractAudio": t("转成音频…", "Extracting audio…"),
                            "Merger": t("合并画面和声音…", "Merging video and audio…"),
                            "FFmpegVideoConvertor": t("转成 H.264…", "Converting to H.264…"),
                            "EmbedThumbnail": t("加封面…", "Adding cover art…")}.get(d.get("postprocessor"), t("处理中…", "Processing…"))
            if d.get("status") == "finished":
                fp = (d.get("info_dict") or {}).get("filepath")
                if fp:
                    j.output = fp

        opts = {
            "outtmpl": os.path.join(out, "%(title).150B.%(ext)s"),
            "noplaylist": not o.get("playlist"),
            "progress_hooks": [hook], "postprocessor_hooks": [pp_hook],
            "windowsfilenames": True, "quiet": True, "no_warnings": True, "noprogress": True,
            "ffmpeg_location": FFMPEG, "postprocessors": [],
        }
        if o.get("playlist"):
            opts["outtmpl"] = os.path.join(out, "%(playlist_title).80B", "%(playlist_index)03d %(title).120B.%(ext)s")

        fmt = o.get("format", "mp4")
        if fmt in ("mp3", "wav", "m4a"):
            opts["format"] = "ba[ext=m4a]/ba/b" if fmt == "m4a" else "ba/b"
            pp = {"key": "FFmpegExtractAudio", "preferredcodec": fmt}
            if fmt == "mp3":
                pp["preferredquality"] = "320"
            opts["postprocessors"].append(pp)
            if fmt in ("mp3", "m4a"):
                opts["writethumbnail"] = True
                opts["postprocessors"] += [{"key": "FFmpegMetadata"}, {"key": "EmbedThumbnail"}]
        else:
            h = o.get("height", "1080")
            hf = "" if h == "best" else f"[height<={h}]"
            if o.get("h264", True):
                opts["format"] = f"bv*{hf}[vcodec^=avc1]+ba[ext=m4a]/b{hf}[vcodec^=avc1]/bv*{hf}+ba/b{hf}/b"
            else:
                opts["format"] = f"bv*{hf}+ba/b{hf}/b"
            opts["merge_output_format"] = "mp4" if o.get("h264", True) else "mp4/mkv"
            opts["postprocessors"].append({"key": "FFmpegMetadata"})

        start, end = parse_time(o.get("start")), parse_time(o.get("end"))
        if start is not None or end is not None:
            opts["download_ranges"] = yt_dlp.utils.download_range_func(None, [(start or 0, end or float("inf"))])
            opts["force_keyframes_at_cuts"] = True

        if o.get("subs"):
            sub_opts = dict(opts, writesubtitles=True, writeautomaticsub=True,
                            subtitleslangs=["zh-Hans", "zh-Hant", "zh-CN", "zh-TW", "zh", "en", "en-US"],
                            subtitlesformat="srt/vtt/best",
                            postprocessors=[{"key": "FFmpegSubtitlesConvertor", "format": "srt"}, *opts["postprocessors"]])
            try:
                with yt_dlp.YoutubeDL(sub_opts) as ydl:
                    if not ydl.download([url]):
                        return
            except yt_dlp.utils.DownloadCancelled:
                raise
            except Exception as e:  # noqa: BLE001
                if "subtitle" not in str(e).lower():
                    raise
            j.detail = t("字幕下载失败，只下载视频…", "Subtitles failed, downloading the video only…")

        with yt_dlp.YoutubeDL(opts) as ydl:
            if ydl.download([url]):
                raise RuntimeError(t("下载失败", "Download failed"))
        if o.get("subs"):
            j.title += t("（字幕没下载到）", " (no subtitles)")
        if o.get("playlist") and j.output:
            j.output = os.path.dirname(j.output)

    # ---------- local conversions ----------
    def _out_path(self, src, suffix, ext):
        if self._settings["convert_mode"] == "folder":
            d = self._settings["convert_dir"]
        else:
            d = os.path.dirname(src)
        os.makedirs(d, exist_ok=True)
        base = os.path.splitext(os.path.basename(src))[0]
        return unique_path(os.path.join(d, f"{base}{suffix}.{ext}"))

    def add_local(self, tool, files, o):
        ids = []
        for f in files:
            j = self._new_job(tool, os.path.basename(f["path"]))
            fn = {"convert": self._convert, "compress": self._compress, "trim": self._trim,
                  "gif": self._gif, "image": self._image}[tool]
            pool = self._dl_pool if tool == "image" else self._cv_pool
            pool.submit(self._run, j, lambda job, f=f: fn(job, f, o))
            ids.append(j.id)
        return ids

    def _ffmpeg(self, j, args, out, duration, label):
        j.output = out
        cmd = [FFMPEG, "-hide_banner", "-y", *args, "-progress", "pipe:1", "-nostats", out]
        j.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                  encoding="utf-8", errors="replace", creationflags=NOWIN)
        err_tail = []
        errt = threading.Thread(target=lambda: err_tail.extend(j.proc.stderr.readlines()[-6:]), daemon=True)
        errt.start()
        started = time.time()
        for line in j.proc.stdout:
            if j.cancel:
                break
            if line.startswith("out_time_us=") and duration:
                try:
                    cur = int(line.split("=")[1]) / 1e6
                except ValueError:
                    continue
                j.progress = max(0, min(99.5, cur / duration * 100))
                el = time.time() - started
                eta = el / (j.progress / 100) - el if j.progress > 2 else None
                j.detail = f"{label} {j.progress:.0f}%" + (t(f"，还要约 {fmt_secs(eta)}", f", about {fmt_secs(eta)} left") if eta else "")
        j.proc.wait()
        errt.join(timeout=2)
        if j.cancel:
            raise Cancelled
        if j.proc.returncode != 0:
            raise RuntimeError(("".join(err_tail).strip().splitlines() or [t("ffmpeg 出错", "ffmpeg error")])[-1])

    def _convert(self, j, f, o):
        target = o["target"]
        src = f["path"]
        dur = f.get("duration") or probe(src).get("duration")
        presets = {
            "mp4": ("_H264", "mp4", ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                                     "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart"]),
            "mov": ("_ProRes", "mov", ["-c:v", "prores_ks", "-profile:v", "2", "-pix_fmt", "yuv422p10le",
                                       "-c:a", "pcm_s16le"]),
            "webm": ("", "webm", ["-c:v", "libvpx-vp9", "-crf", "32", "-b:v", "0", "-row-mt", "1",
                                  "-c:a", "libopus", "-b:a", "160k"]),
            "mp3": ("", "mp3", ["-vn", "-c:a", "libmp3lame", "-b:a", "320k"]),
            "wav": ("", "wav", ["-vn", "-c:a", "pcm_s16le", "-ar", "48000"]),
            "m4a": ("", "m4a", ["-vn", "-c:a", "aac", "-b:a", "256k"]),
            "flac": ("", "flac", ["-vn", "-c:a", "flac"]),
        }
        suffix, ext, args = presets[target]
        if target in ("mp4", "mov", "webm") and f.get("kind") == "audio":
            raise RuntimeError(t("这是音频文件，没有画面，不能转成视频格式", "This is an audio file with no picture, so it can't become a video"))
        out = self._out_path(src, suffix, ext)
        if os.path.splitext(src)[1].lower() == "." + ext and not suffix:
            out = self._out_path(src, t("_转换", "_converted"), ext)
        self._ffmpeg(j, ["-i", src, "-map", "0:v:0?", "-map", "0:a:0?", *args] if ext in ("mp4", "mov", "webm")
                     else ["-i", src, *args], out, dur, t("转换中", "Converting"))

    def _compress(self, j, f, o):
        src = f["path"]
        info = probe(src)
        dur = info.get("duration") or 0
        vf = []
        h = o.get("height")
        if h and h != "keep" and info.get("height") and info["height"] > int(h):
            vf = ["-vf", f"scale=-2:{h}"]
        args = ["-i", src, *vf, "-c:v", "libx264", "-preset", "medium", "-pix_fmt", "yuv420p"]
        if o.get("mode") == "size":
            mb = float(o.get("size_mb") or 25)
            if not dur:
                raise RuntimeError(t("读不到视频长度，没法按大小压缩", "Can't read the video length, so it can't be compressed to a size"))
            audio_k = 96 if mb < 30 else 128
            total_k = mb * 8 * 1024 / dur * 0.94
            vk = int(total_k - audio_k)
            if vk < 80:
                need = int((80 + audio_k) * dur / 8 / 1024 / 0.94) + 1
                raise RuntimeError(t(f"{mb:g} MB 太小了，这个视频至少要 {need} MB", f"{mb:g} MB is too small; this video needs at least {need} MB"))
            args += ["-b:v", f"{vk}k", "-maxrate", f"{int(vk * 1.4)}k", "-bufsize", f"{vk * 2}k",
                     "-c:a", "aac", "-b:a", f"{audio_k}k"]
        else:
            crf = {"high": "21", "medium": "25", "small": "29"}[o.get("quality", "medium")]
            args += ["-crf", crf, "-c:a", "aac", "-b:a", "128k"]
        args += ["-movflags", "+faststart"]
        self._ffmpeg(j, args, self._out_path(src, t("_压缩", "_compressed"), "mp4"), dur, t("压缩中", "Compressing"))
        if os.path.exists(j.output):
            before, after = os.path.getsize(src), os.path.getsize(j.output)
            if after >= before:
                os.remove(j.output)
                j.output = None
                raise RuntimeError(t(f"原文件已经很小（{human(before)}），压缩后反而更大，已放弃。试试降低分辨率",
                                     f"The file is already small ({human(before)}) and came out bigger, so it was skipped. Try a lower resolution"))
            j.title = f"{os.path.basename(src)}  ({human(before)} → {human(after)})"

    def _trim(self, j, f, o):
        src = f["path"]
        dur = f.get("duration") or probe(src).get("duration") or 0
        start = parse_time(o.get("start")) or 0
        end = parse_time(o.get("end"))
        end = min(end, dur) if end and dur else (end or dur)
        if end and end <= start:
            raise RuntimeError(t("结束时间要比开始时间晚", "The end time must be after the start time"))
        seg = (end - start) if end else max(dur - start, 0)
        ext = os.path.splitext(src)[1].lstrip(".").lower() or "mp4"
        if o.get("precise"):
            if f.get("kind") == "audio":
                args = ["-ss", str(start), "-i", src, "-t", str(seg)]
            else:
                ext = "mp4"
                args = ["-ss", str(start), "-i", src, "-t", str(seg), "-c:v", "libx264", "-crf", "18",
                        "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k"]
        else:
            args = ["-ss", str(start), "-i", src, "-t", str(seg), "-map", "0", "-c", "copy",
                    "-avoid_negative_ts", "make_zero"]
        tag = f"_{fmt_tc(start)}-{fmt_tc(start + seg)}".replace(":", ".")
        self._ffmpeg(j, args, self._out_path(src, tag, ext), seg, t("剪切中", "Trimming"))

    def _gif(self, j, f, o):
        src = f["path"]
        dur = f.get("duration") or probe(src).get("duration") or 0
        start = parse_time(o.get("start")) or 0
        end = parse_time(o.get("end"))
        seg = (min(end, dur) if dur else end) - start if end else max(dur - start, 0)
        if seg <= 0:
            raise RuntimeError(t("时间段不对", "That time range doesn't work"))
        fps, width = int(o.get("fps", 15)), int(o.get("width", 480))
        vf = (f"fps={fps},scale={width}:-1:flags=lanczos,split[a][b];"
              f"[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle")
        args = ["-ss", str(start), "-t", str(seg), "-i", src, "-filter_complex", vf, "-loop", "0"]
        self._ffmpeg(j, args, self._out_path(src, "", "gif"), seg, t("生成中", "Making GIF"))
        if os.path.exists(j.output):
            j.title = f"{os.path.basename(j.output)}  ({human(os.path.getsize(j.output))})"

    def _image(self, j, f, o):
        from PIL import Image, ImageOps
        import pillow_heif
        pillow_heif.register_heif_opener()
        src = f["path"]
        target = o.get("target", "jpg")
        out = self._out_path(src, "" if not src.lower().endswith("." + target) else t("_转换", "_converted"), target)
        j.output = out
        with Image.open(src) as im:
            im = ImageOps.exif_transpose(im)
            mw = int(o.get("max_width") or 0)
            if mw and im.width > mw:
                im = im.resize((mw, round(im.height * mw / im.width)), Image.LANCZOS)
            q = int(o.get("quality", 90))
            if target == "jpg":
                if im.mode in ("RGBA", "LA", "P"):
                    im = im.convert("RGBA")
                    bg = Image.new("RGB", im.size, (255, 255, 255))
                    bg.paste(im, mask=im.split()[-1])
                    im = bg
                im.convert("RGB").save(out, "JPEG", quality=q, optimize=True, progressive=True)
            elif target == "png":
                im.save(out, "PNG", optimize=True)
            elif target == "webp":
                im.save(out, "WEBP", quality=q, method=5)
        j.title = f"{os.path.basename(out)}  ({human(os.path.getsize(out))})"


def friendly_error(msg):
    m = msg.lower()
    if "private" in m:
        return t("这是私人视频，下载不了", "This video is private and can't be downloaded")
    if "sign in to confirm your age" in m or "age" in m and "confirm" in m:
        return t("这个视频有年龄限制，需要登录才能看，下载不了", "This video is age-restricted and needs a sign-in, so it can't be downloaded")
    if "not available" in m or "unavailable" in m:
        return t("视频不存在或在你所在地区看不了", "The video doesn't exist or isn't available in your region")
    if "unsupported url" in m:
        return t("不支持这个网址，请贴视频页面的链接", "This link isn't supported. Paste the link of the video page")
    if "getaddrinfo" in m or "timed out" in m or "connection" in m:
        return t("网络连不上，检查一下网络再试", "Can't connect. Check your internet and try again")
    if "sign in to confirm you" in m or "bot" in m:
        return t("YouTube 要求验证身份，过一阵子再试；App 会自动更新下载组件",
                 "YouTube asked to confirm you're not a bot. Try again later; the app updates its downloader automatically")
    if "http error 403" in m:
        return t("被网站拒绝（403）。App 会自动更新下载组件，重新打开 App 后再试",
                 "The site refused the request (403). The app updates its downloader automatically; reopen it and try again")
    return msg[:220]


def human(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024 or u == "GB":
            return f"{n:.0f} {u}" if u in ("B", "KB") else f"{n:.1f} {u}"
        n /= 1024


def fmt_secs(s):
    s = int(s)
    if s >= 60:
        return t(f"{s // 60} 分 {s % 60} 秒", f"{s // 60} min {s % 60} s")
    return t(f"{s} 秒", f"{s} s")


def fmt_tc(s):
    s = int(s)
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60:02d}:{s % 60:02d}"


def set_window_icon():
    try:
        from System import Action
        from System.Drawing import Icon
        form = WINDOW.native
        ico = os.path.join(RES, "icon.ico")
        form.Invoke(Action(lambda: setattr(form, "Icon", Icon(ico))))
    except Exception:  # noqa: BLE001
        pass


def on_loaded():
    set_window_icon()

    def on_drop(e):
        files = (e.get("dataTransfer") or {}).get("files") or []
        paths = [x.get("pywebviewFullPath") for x in files if x.get("pywebviewFullPath")]
        if paths:
            WINDOW.evaluate_js(f"window.onDropFiles && window.onDropFiles({json.dumps(paths)})")

    doc = WINDOW.dom.document
    doc.events.dragover += DOMEventHandler(lambda e: None, True, True)
    doc.events.drop += DOMEventHandler(on_drop, True, True)


def selftest(out_path):
    """Headless check of the packaged app: `SucaiGongfang.exe --selftest out.json`."""
    import sys
    import tempfile
    res = {"ffmpeg": FFMPEG, "deno": DENO, "yt_dlp": yt_dlp.version.__version__, "yt_dlp_file": yt_dlp.__file__,
           "sys_path_head": sys.path[:3]}
    tmp = tempfile.mkdtemp()
    try:
        src = os.path.join(tmp, "t.mp4")
        subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=25", "-f", "lavfi",
                        "-i", "sine", "-t", "3", "-c:v", "libx264", "-c:a", "aac", src], creationflags=NOWIN, check=True)
        res["probe"] = probe(src)
        api = Api()
        api._settings.update(download_dir=tmp, convert_mode="beside")
        ids = api.add_local("convert", api.describe_files([src]), {"target": "mp3"})
        ids += api.add_downloads(["https://www.youtube.com/watch?v=jNQXAC9IVRw"], {"format": "mp4", "height": "360"})
        t0 = time.time()
        while time.time() - t0 < 180 and any(api._jobs[i].status in ("queued", "running") for i in ids):
            time.sleep(0.5)
        res["jobs"] = [api._jobs[i].view() for i in ids]
        t0 = time.time()
        while time.time() - t0 < 60 and updater.state["status"] in ("idle", "checking"):
            time.sleep(0.5)
        res["updater"] = dict(updater.state)
        res["license"] = api.license_status()["on_sale"]
        res["cards"] = [c["title"] for c in api.cards()]
    except Exception as e:  # noqa: BLE001
        res["error"] = repr(e)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "--selftest":
        selftest(sys.argv[2])
        sys.exit(0)
    try:  # own taskbar entry (not grouped under Python)
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("SucaiGongfang.App")
    except Exception:  # noqa: BLE001
        pass
    api = Api()
    WINDOW = webview.create_window(t("素材工坊", "Footage Workshop"), os.path.join(RES, "ui", "index.html"), js_api=api,
                                   width=1040, height=820, min_size=(780, 620), background_color="#F3F7FC")
    WINDOW.events.loaded += on_loaded
    webview.start(debug=os.environ.get("MB_DEBUG") == "1",
                  storage_path=os.path.join(DATA, "webview"), private_mode=False)
