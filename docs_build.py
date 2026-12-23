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


FAQ_ITEM = re.compile(r'<details><summary><span data-zh="([^"]*)" data-en="([^"]*)">.*?</span></summary><p><span data-zh="([^"]*)" data-en="([^"]*)">', re.S)


def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s))


def faq_ld(pairs):
    import json
    return json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}, ensure_ascii=False)


def set_block(src, name, content, before):
    """Replace <!--name-->...<!--/name--> or insert it before `before`."""
    block = f"<!--{name}-->{content}<!--/{name}-->"
    pat = re.compile(rf"<!--{name}-->.*?<!--/{name}-->", re.S)
    if pat.search(src):
        return pat.sub(lambda m: block, src, 1)
    return src.replace(before, block + "\n" + before, 1)


GUIDE_CSS = """@font-face{font-family:"Fredoka";src:url("../assets/fonts/Fredoka.ttf") format("truetype");font-weight:300 700}
:root{--bg:#F3F7FC;--ink:#14264A;--dim:#5A6A86;--blue:#2457C5;--mint:#A9DCD7;--line:rgba(36,87,197,.12);--disp:"Fredoka","Microsoft YaHei UI","PingFang SC",sans-serif;--f:"Segoe UI","PingFang SC","Microsoft YaHei UI",system-ui,sans-serif}
*{box-sizing:border-box}body{margin:0;font-family:var(--f);color:var(--ink);line-height:1.7;background:radial-gradient(900px 500px at 90% -160px,rgba(169,220,215,.55),transparent 70%),var(--bg)}
a{color:var(--blue)}img{max-width:100%;display:block}
.wrap{max-width:760px;margin:0 auto;padding:0 24px}
nav{background:rgba(255,255,255,.85);border-bottom:1px solid var(--line)}nav .wrap{display:flex;align-items:center;gap:12px;height:60px}
nav a.home{display:flex;align-items:center;gap:10px;text-decoration:none;font-family:var(--disp);font-weight:600;font-size:17px;margin-right:auto}
nav a.home img{width:28px;height:28px;border-radius:8px}
nav .lang{font-size:14px;color:var(--dim)}
.btn{display:inline-flex;align-items:center;gap:8px;text-decoration:none;border-radius:999px;font-weight:700;padding:12px 24px;background:var(--blue);color:#fff;box-shadow:0 12px 30px -12px rgba(36,87,197,.6)}
.btn.sm{padding:8px 16px;font-size:14px}
header{padding:54px 0 10px}h1{font-family:var(--disp);font-size:clamp(32px,5vw,46px);line-height:1.15;margin:0 0 14px;color:var(--blue)}
.intro{font-size:18px;color:var(--dim);margin:0 0 24px}
h2{font-family:var(--disp);font-size:24px;margin:40px 0 12px}
ol.steps{counter-reset:s;list-style:none;padding:0;margin:0}
ol.steps li{counter-increment:s;position:relative;background:#fff;border-radius:16px;padding:14px 18px 14px 62px;margin-bottom:10px;box-shadow:inset 0 0 0 1px var(--line)}
ol.steps li::before{content:counter(s);position:absolute;left:16px;top:12px;width:32px;height:32px;border-radius:50%;background:var(--blue);color:#fff;font-family:var(--disp);font-weight:700;display:grid;place-items:center}
ul.tips{padding-left:20px}ul.tips li{margin:6px 0}
.shot{margin:26px 0;border-radius:16px;overflow:hidden;box-shadow:0 0 0 1px var(--line),0 30px 60px -30px rgba(20,38,74,.4)}
dl{margin:0}dt{font-weight:700;margin-top:14px}dd{margin:4px 0 0;color:var(--dim)}
.cta{margin:44px 0;padding:24px;border-radius:20px;background:#fff;box-shadow:inset 0 0 0 1px var(--line);display:flex;gap:18px;align-items:center;flex-wrap:wrap}
.cta img{height:70px}.cta div{flex:1;min-width:220px}.cta b{font-family:var(--disp);font-size:19px;display:block}.cta span{color:var(--dim);font-size:14px}
.more{display:flex;flex-wrap:wrap;gap:8px;padding:0;list-style:none}.more a{display:inline-block;padding:6px 14px;border-radius:999px;background:#fff;box-shadow:inset 0 0 0 1px var(--line);text-decoration:none;font-size:14px}
footer{padding:30px 0 50px;color:var(--dim);font-size:13.5px}
"""

UI = {
    "en": {"steps": "Steps", "tips": "Tips", "faq": "Questions", "dl": "Download free for Windows", "home": "Footage Workshop",
           "cta": "Footage Workshop is free, with no ads", "cta2": "Windows 10 and 11. YouTube to MP4 and MP3, convert, compress, trim, GIF, HEIC to JPG.",
           "more": "More guides", "other": "中文", "by": "Made by COOL COOL BIRD PRODUCTION"},
    "zh": {"steps": "步骤", "tips": "小技巧", "faq": "常见问题", "dl": "免费下载 Windows 版", "home": "素材工坊",
           "cta": "素材工坊免费，没有广告", "cta2": "适用于 Windows 10 和 11。YouTube 转 MP4、MP3，转格式、压缩、剪片、GIF、HEIC 转 JPG。",
           "more": "更多教程", "other": "English", "by": "由 COOL COOL BIRD PRODUCTION 出品"},
    "ms": {"steps": "Langkah", "tips": "Petua", "faq": "Soalan lazim", "dl": "Muat turun percuma untuk Windows", "home": "Footage Workshop",
           "cta": "Footage Workshop percuma, tanpa iklan", "cta2": "Windows 10 dan 11. YouTube ke MP4 dan MP3, tukar format, mampat, potong, GIF, HEIC ke JPG.",
           "more": "Panduan lain", "other": "Bahasa Melayu", "by": "Dihasilkan oleh COOL COOL BIRD PRODUCTION"},
}
LANGS = ("en", "zh", "ms")
LANG_NAME = {"en": "English", "zh": "中文", "ms": "Bahasa Melayu"}
HTML_LANG = {"en": "en", "zh": "zh-CN", "ms": "ms"}


def guide_url(slug, lang):
    return f"guides/{slug}{'' if lang == 'en' else '-' + lang}.html"


def glangs(g):
    return [l for l in LANGS if l in g]


def render_guide(g, lang, all_guides):
    from html import escape as e
    d, u = g[lang], UI[lang]
    url = SITE + guide_url(g["slug"], lang)
    home = "../zh.html" if lang == "zh" else "../"
    steps = "".join(f"<li>{e(s)}</li>" for s in d["steps"])
    tips = "".join(f"<li>{e(s)}</li>" for s in d["tips"])
    faq = "".join(f"<dt>{e(q)}</dt><dd>{e(a)}</dd>" for q, a in d["faq"])
    def link_lang(x):
        return lang if lang in x else "en"
    more = "".join(f'<li><a href="{guide_url(x["slug"], link_lang(x))[7:]}">{e(x[link_lang(x)]["h1"])}</a></li>' for x in all_guides if x is not g)
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE + guide_url(g["slug"], l)}">\n' for l in glangs(g))
    alts += f'<link rel="alternate" hreflang="x-default" href="{SITE + guide_url(g["slug"], "en")}">'
    langlinks = "".join(f'<a class="lang" href="{guide_url(g["slug"], l)[7:]}">{LANG_NAME[l]}</a>' for l in glangs(g) if l != lang)
    import json
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d["faq"]]}, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="{HTML_LANG[lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(d['title'])} | {e(u['home'])}</title>
<meta name="description" content="{e(d['desc'])}">
<link rel="canonical" href="{url}">
{alts}
<meta property="og:title" content="{e(d['title'])}">
<meta property="og:description" content="{e(d['desc'])}">
<meta property="og:image" content="{SITE}assets/og.png">
<meta property="og:url" content="{url}">
<link rel="icon" href="../assets/favicon.png">
<script type="application/ld+json">{ld}</script>
<style>{GUIDE_CSS}</style>
</head>
<body>
<nav><div class="wrap"><a class="home" href="{home}"><img src="../assets/icon.png" alt="">{e(u['home'])}</a>
{langlinks}
<a class="btn sm" href="{DL}">{e(u['dl'])}</a></div></nav>
<main class="wrap">
<header><h1>{e(d['h1'])}</h1><p class="intro">{e(d['intro'])}</p><a class="btn" href="{DL}">{e(u['dl'])}</a></header>
<div class="shot"><img src="../assets/shot-home.webp" alt="{e(u['home'])}" loading="lazy"></div>
<h2>{u['steps']}</h2><ol class="steps">{steps}</ol>
<h2>{u['tips']}</h2><ul class="tips">{tips}</ul>
<h2>{u['faq']}</h2><dl>{faq}</dl>
<div class="cta"><img src="../assets/ccb-emblem.png" alt="COOL COOL BIRD"><div><b>{e(u['cta'])}</b><span>{e(u['cta2'])}</span></div><a class="btn" href="{DL}">{e(u['dl'])}</a></div>
<h2>{u['more']}</h2><ul class="more">{more}</ul>
</main>
<footer><div class="wrap">{e(u['by'])} · <a href="https://www.instagram.com/coolcoolbird_production/">Instagram</a> · <a href="{home}">{e(u['home'])}</a></div></footer>
</body>
</html>
"""


def main():
    from guides import GUIDES
    src_path = os.path.join(DOCS, "index.html")
    src = io.open(src_path, encoding="utf-8").read()
    # footer column linking the guides (bilingual spans; zh.html gets -zh links below)
    links = "".join(f'<p><a href="{guide_url(g["slug"], "en")}"><span data-zh="{html.escape(g["zh"]["h1"])}" data-en="{html.escape(g["en"]["h1"])}">{html.escape(g["en"]["h1"])}</span></a></p>' for g in GUIDES)
    links += "".join(f'<p><a href="{guide_url(g["slug"], "ms")}" lang="ms">{html.escape(g["ms"]["h1"])}</a></p>' for g in GUIDES if "ms" in g)
    src = set_block(src, "guides", f'<div><h4><span data-zh="教程" data-en="Guides">Guides</span></h4>{links}</div>', "</div></footer>")
    pairs = [(plain(m[2]), plain(m[4])) for m in FAQ_ITEM.finditer(src)]
    src = set_block(src, "faq-ld", f'<script type="application/ld+json">{faq_ld(pairs)}</script>', "<style>")
    # crawlers don't run JS: give download buttons the real link in the HTML
    src = re.sub(r'(<a class="[^"]*js-download[^"]*") href="[^"]*"', rf'\1 href="{DL}"', src)
    if src != io.open(src_path, encoding="utf-8").read():
        io.open(src_path, "w", encoding="utf-8", newline="\n").write(src)
    zh = to_zh(src)
    zh_pairs = [(plain(m[1]), plain(m[3])) for m in FAQ_ITEM.finditer(src)]
    zh = set_block(zh, "faq-ld", f'<script type="application/ld+json">{faq_ld(zh_pairs)}</script>', "<style>")
    zh = re.sub(r'href="guides/([\w-]+?)(?<!-ms)\.html"', r'href="guides/\1-zh.html"', zh)
    io.open(os.path.join(DOCS, "zh.html"), "w", encoding="utf-8", newline="\n").write(zh)

    os.makedirs(os.path.join(DOCS, "guides"), exist_ok=True)
    for g in GUIDES:
        for lang in glangs(g):
            io.open(os.path.join(DOCS, guide_url(g["slug"], lang)), "w", encoding="utf-8", newline="\n").write(render_guide(g, lang, GUIDES))

    today = datetime.date.today().isoformat()
    groups = [({"en": "", "zh": "zh.html"}, "1.0")] + [({l: guide_url(g["slug"], l) for l in glangs(g)}, "0.8") for g in GUIDES]
    rows = []
    for urls, pr in groups:
        alt = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{p}"/>' for l, p in urls.items())
        for u_ in urls.values():
            rows.append(f"  <url><loc>{SITE}{u_}</loc><lastmod>{today}</lastmod><priority>{pr}</priority>{alt}</url>")
    io.open(os.path.join(DOCS, "sitemap.xml"), "w", encoding="utf-8", newline="\n").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(rows) + "\n</urlset>\n")
    io.open(os.path.join(DOCS, "robots.txt"), "w", encoding="utf-8", newline="\n").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")

    # 1200x630 link-preview card: app screenshot on white with the emblem
    shot = Image.open(os.path.join(DOCS, "assets", "shot-home.webp")).convert("RGB")
    card = Image.new("RGB", (1200, 630), (243, 247, 252))
    k = 600 / shot.height
    sh = shot.resize((int(shot.width * k), 600), Image.LANCZOS)
    card.paste(sh, ((1200 - sh.width) // 2, 30))
    card.save(os.path.join(DOCS, "assets", "og.png"), optimize=True)
    print("zh.html, guides, sitemap.xml, robots.txt, og.png written")


if __name__ == "__main__":
    main()
