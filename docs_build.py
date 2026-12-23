"""Build the search-friendly extras of the website from docs/index.html (English source).

    python docs_build.py
Writes docs/zh.html (Chinese pre-rendered, so search engines index the Chinese text),
docs/sitemap.xml, docs/robots.txt and docs/assets/og.png (link preview image).
Run it after every change to docs/index.html.
"""
import datetime
import html
import io
import os
import re

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "docs")
SITE = "https://mshrimp675.github.io/sucai-gongfang/"
DL = "https://github.com/mshrimp675/sucai-gongfang/releases/latest/download/SucaiGongfang-Setup.exe"

ZH_HEAD = {
    "title": "YouTube 转 MP4、MP3 免费无广告下载器｜素材工坊 Footage Workshop",
    "description": "免费的 Windows 小工具：YouTube 视频下载成 MP4 或 MP3，没有广告、没有弹窗。还能转格式、压缩视频给 WhatsApp、剪片、做 GIF、HEIC 转 JPG。由 COOL COOL BIRD PRODUCTION 出品。",
    "og": "素材工坊：免费 YouTube 转 MP4、MP3，没有广告",
}

ELEM = re.compile(r'<(\w+)((?:(?!>)[^>])*?)\sdata-zh="([^"]*)"(\s+data-en="[^"]*")([^>]*)>(.*?)</\1>', re.S)


def to_zh(src):
    out = src
    for _ in range(3):  # a few passes for nested spans
        out = ELEM.sub(lambda m: f'<{m[1]}{m[2]} data-zh="{m[3]}"{m[4]}{m[5]}>{m[3]}</{m[1]}>', out)
    out = out.replace('<html lang="en">', '<html lang="zh-CN">')
    out = re.sub(r"<title>.*?</title>", f"<title>{html.escape(ZH_HEAD['title'])}</title>", out, 1, re.S)
    out = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(ZH_HEAD["description"])}">', out, 1)
    out = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{html.escape(ZH_HEAD["og"])}">', out, 1)
    out = out.replace(f'<link rel="canonical" href="{SITE}">', f'<link rel="canonical" href="{SITE}zh.html">')
    out = out.replace(f'<meta property="og:url" content="{SITE}">', f'<meta property="og:url" content="{SITE}zh.html">')
    out = out.replace("<script>\nconst SITE", "<script>\nwindow.PAGE_LANG='zh';\nconst SITE", 1)
    return out


def main():
    src_path = os.path.join(DOCS, "index.html")
    src = io.open(src_path, encoding="utf-8").read()
    # crawlers don't run JS: give download buttons the real link in the HTML
    src2 = re.sub(r'(<a class="[^"]*js-download[^"]*") href="[^"]*"', rf'\1 href="{DL}"', src)
    if src2 != src:
        io.open(src_path, "w", encoding="utf-8", newline="\n").write(src2)
        src = src2
    io.open(os.path.join(DOCS, "zh.html"), "w", encoding="utf-8", newline="\n").write(to_zh(src))

    today = datetime.date.today().isoformat()
    io.open(os.path.join(DOCS, "sitemap.xml"), "w", encoding="utf-8", newline="\n").write(f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
  <url><loc>{SITE}</loc><lastmod>{today}</lastmod><priority>1.0</priority>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE}"/><xhtml:link rel="alternate" hreflang="zh" href="{SITE}zh.html"/></url>
  <url><loc>{SITE}zh.html</loc><lastmod>{today}</lastmod><priority>0.9</priority>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE}"/><xhtml:link rel="alternate" hreflang="zh" href="{SITE}zh.html"/></url>
</urlset>
""")
    io.open(os.path.join(DOCS, "robots.txt"), "w", encoding="utf-8", newline="\n").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")

    # 1200x630 link-preview card: app screenshot on white with the emblem
    shot = Image.open(os.path.join(DOCS, "assets", "shot-home.webp")).convert("RGB")
    card = Image.new("RGB", (1200, 630), (243, 247, 252))
    k = 600 / shot.height
    sh = shot.resize((int(shot.width * k), 600), Image.LANCZOS)
    card.paste(sh, ((1200 - sh.width) // 2, 30))
    card.save(os.path.join(DOCS, "assets", "og.png"), optimize=True)
    print("zh.html, sitemap.xml, robots.txt, og.png written")


if __name__ == "__main__":
    main()
