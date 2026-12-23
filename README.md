# 素材工坊

给剪辑人的 Windows 素材工具：下载网上的视频和音乐，转格式、压缩、剪一段、做 GIF、转图片。没有广告，没有弹窗。

![素材工坊](docs/assets/shot-home.webp)

## 下载

到 [Releases](../../releases/latest) 下载 `SucaiGongfang-Setup.exe`，双击安装。

第一次打开时，Windows 可能显示「Windows 已保护你的电脑」。按「更多信息」，再按「仍要运行」。

## 功能

| 免费 | Pro |
|---|---|
| 下载视频（MP4，最高 4K）和音乐（MP3） | 一次处理很多个文件 |
| 转 MP4、MP3 | 做 GIF 动图 |
| 压缩给 WhatsApp、Email | 剪辑用 ProRes MOV |
| 快速剪一段 | 无损音频 WAV、FLAC、M4A |
| 图片转 JPG、PNG、WebP | 精确到每一帧剪切、图片批量缩小 |

Pro 在 Gumroad 购买，一次买断，最多 3 台电脑。

## 自己构建

需要 Python 3.11、[uv](https://github.com/astral-sh/uv)、[Deno](https://deno.com) 和 [Inno Setup 6](https://jrsoftware.org/isinfo.php)。

```powershell
uv venv --python 3.11 .venv
uv pip install --python .venv\Scripts\python.exe "yt-dlp[default]" pywebview pillow pillow-heif imageio-ffmpeg pyinstaller
.venv\Scripts\python.exe app.py                     # 开发模式
powershell -ExecutionPolicy Bypass -File packaging\build.ps1   # 打包安装程序
```

## 文件说明

- `app.py`：主程序和全部下载、转换任务
- `ui/index.html`：界面
- `licensing.py`：Pro 序号验证（Gumroad）
- `updater.py`：自动更新下载组件 yt-dlp
- `paths.py`：找 ffmpeg、deno 和资料文件夹
- `config.json`：版本号、Gumroad 商品、官网和仓库地址
- `docs/`：官网（GitHub Pages）
- `packaging/`：PyInstaller 和 Inno Setup 设置

## 使用须知

请只下载你有权使用的内容，并遵守各网站的使用条款。

## 授权

GPL-3.0。内含 [FFmpeg](https://ffmpeg.org)（GPL）、[yt-dlp](https://github.com/yt-dlp/yt-dlp)（Unlicense）、[Deno](https://deno.com)（MIT）、[pywebview](https://pywebview.flowrl.com)（BSD）。
