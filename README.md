# Footage Workshop 素材工坊

A free Windows toolbox for people who edit video: download video and music from the web, then convert, compress, trim, make GIFs and convert images. Every feature is free for everyone. No pop-ups, no jumpy ads. English and 中文.

给剪辑人的免费 Windows 素材工具：下载网上的视频和音乐，转格式、压缩、剪一段、做 GIF、转图片。所有功能对所有人免费，没有弹窗。中英双语。

![Footage Workshop](docs/assets/shot-home.webp)

## Download 下载

Get `SucaiGongfang-Setup.exe` from [Releases](../../releases/latest) and run it.
到 [Releases](../../releases/latest) 下载 `SucaiGongfang-Setup.exe`，双击安装。

On first launch Windows may say "Windows protected your PC": choose More info, then Run anyway.
第一次打开时 Windows 可能显示「Windows 已保护你的电脑」，按「更多信息」再按「仍要运行」。

## Features 功能

- Download video (MP4 up to 4K) and music (MP3, WAV, M4A), parts of videos, subtitles and playlists
- Convert to MP4, MP3, ProRes MOV, WAV, FLAC, M4A
- Compress for WhatsApp (16 MB) or email (25 MB)
- Trim, fast or frame-accurate; make GIFs
- HEIC / PNG / WebP / JPG conversion and batch resizing
- Many files at once

## Support 打赏

Everything is free. If it helps you, [leave a tip of any amount](https://shrimpster18.gumroad.com/l/sucai-pro). You get a supporter key that hides the small recommendation cards in the app.
所有功能免费。觉得好用的话可以[打赏任意金额](https://shrimpster18.gumroad.com/l/sucai-pro)，会收到支持者序号，App 里的推荐卡片就会消失。

## Build 自己构建

Needs Python 3.11, [uv](https://github.com/astral-sh/uv), [Deno](https://deno.com) and [Inno Setup 6](https://jrsoftware.org/isinfo.php).

```powershell
uv venv --python 3.11 .venv
uv pip install --python .venv\Scripts\python.exe "yt-dlp[default]" pywebview pillow pillow-heif imageio-ffmpeg pyinstaller
.venv\Scripts\python.exe app.py                     # dev mode
powershell -ExecutionPolicy Bypass -File packaging\build.ps1   # installer
python packaging\make_shots.py en                   # website screenshots
```

## Files 文件说明

- `app.py`: main program, all download and convert jobs
- `ui/index.html`: the interface (bilingual, `data-en` / `data-zh` and `T(zh, en)`)
- `i18n.py`: language helper for messages from Python
- `licensing.py`: supporter key check (Gumroad)
- `updater.py`: keeps yt-dlp up to date
- `docs/`: website (GitHub Pages); `docs/cards.json` holds the in-app cards and can be changed without a release
- `packaging/`: PyInstaller, Inno Setup (English + 简体中文), screenshot script

## Please note 使用须知

Only download what you have the right to use, and follow each site's terms.
请只下载你有权使用的内容，并遵守各网站的使用条款。

## License 授权

GPL-3.0. Includes [FFmpeg](https://ffmpeg.org) (GPL), [yt-dlp](https://github.com/yt-dlp/yt-dlp) (Unlicense), [Deno](https://deno.com) (MIT), [pywebview](https://pywebview.flowrl.com) (BSD).
