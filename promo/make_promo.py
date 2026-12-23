"""Instagram carousel (1080x1350) for Footage Workshop, in Chinese and English.

    python promo/make_promo.py
Writes PNGs + captions to  C:\\Users\\tankh\\专门for Claude\\素材工坊 宣传\\
"""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = r"C:\Users\tankh\专门for Claude\素材工坊 宣传"
EDGE = next(p for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe") if os.path.exists(p))
A = "file:///" + os.path.join(ROOT, "docs", "assets").replace("\\", "/")
SITE = "mshrimp675.github.io/sucai-gongfang"

ICONS = {
    "video": '<rect x="2.5" y="6" width="13.5" height="12" rx="3"/><path d="m16 10.5 5.5-3v9l-5.5-3"/>',
    "note": '<path d="M9 18V5.5l11-2V16"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/>',
    "shrink": '<path d="M4 14h6v6M20 10h-6V4M14 10l6.5-6.5M3.5 20.5 10 14"/>',
    "scissors": '<circle cx="6" cy="6.5" r="2.8"/><circle cx="6" cy="17.5" r="2.8"/><path d="M8.3 8.2 20 18M8.3 15.8 20 6"/>',
    "loop": '<path d="m17 2.5 3.5 3.5-3.5 3.5"/><path d="M3.5 11.5V10a4 4 0 0 1 4-4h13"/><path d="m7 21.5-3.5-3.5L7 14.5"/><path d="M20.5 12.5V14a4 4 0 0 1-4 4h-13"/>',
    "clap": '<path d="M3.5 10h17v8.5a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/><path d="m3.5 10-.6-3.2a1.5 1.5 0 0 1 1.2-1.7L17.6 2.6a1.5 1.5 0 0 1 1.7 1.2L20 7"/>',
    "photo": '<rect x="3" y="4.5" width="18" height="15" rx="3"/><circle cx="9" cy="10" r="1.8"/><path d="m21 15.5-5-5-9.5 9"/>',
    "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
}

T = {
    "zh": {
        "s1_kicker": "受够了满屏广告的转换网站？",
        "s1_h": "YouTube 转<br>MP4、MP3",
        "s1_sub": "免费，没有广告，没有弹窗",
        "s1_name": "素材工坊",
        "s2_h": "一个 App，十个工具",
        "tools": [("video", "#2457C5", "YouTube 转 MP4", "最高 4K"), ("note", "#E0607E", "YouTube 转 MP3", "320k 附封面"),
                  ("link", "#3D7BE0", "TikTok、IG 下载", "Bilibili 也行"), ("video", "#5B8DEF", "转成 MP4", "MOV、MKV、AVI"),
                  ("note", "#C46BD8", "视频转 MP3", "WAV、FLAC 也行"), ("shrink", "#2E9C93", "压缩视频", "发 WhatsApp"),
                  ("scissors", "#E8913A", "剪一段", "不损画质"), ("loop", "#8A6BE8", "做 GIF", "没有水印"),
                  ("clap", "#1B44A0", "转 ProRes", "DaVinci 更顺"), ("photo", "#3FA36B", "HEIC 转 JPG", "iPhone 照片")],
        "s3_h": "三步就好",
        "steps": ["复制 YouTube 链接", "打开素材工坊", "选 MP4 或 MP3，按下载"],
        "s3_note": "文件都在你的电脑上处理，不会上传",
        "s4_kicker": "我们的剪辑师受够了广告，就自己做了一个",
        "s4_h": "免费下载",
        "s4_sub": "Windows 10 / 11",
        "s4_bio": "链接在主页简介",
        "made": "由 COOL COOL BIRD PRODUCTION 出品",
        "swipe": "往左滑",
    },
    "en": {
        "s1_kicker": "Tired of converter sites full of ads?",
        "s1_h": "YouTube to<br>MP4 &amp; MP3",
        "s1_sub": "Free. No ads. No pop-ups.",
        "s1_name": "Footage Workshop",
        "s2_h": "One app, ten tools",
        "tools": [("video", "#2457C5", "YouTube to MP4", "Up to 4K"), ("note", "#E0607E", "YouTube to MP3", "320k + cover"),
                  ("link", "#3D7BE0", "TikTok &amp; IG", "Bilibili too"), ("video", "#5B8DEF", "Convert to MP4", "MOV, MKV, AVI"),
                  ("note", "#C46BD8", "Video to MP3", "WAV, FLAC too"), ("shrink", "#2E9C93", "Compress", "For WhatsApp"),
                  ("scissors", "#E8913A", "Trim", "Lossless"), ("loop", "#8A6BE8", "Make a GIF", "No watermark"),
                  ("clap", "#1B44A0", "ProRes MOV", "For DaVinci"), ("photo", "#3FA36B", "HEIC to JPG", "iPhone photos")],
        "s3_h": "Three steps",
        "steps": ["Copy the YouTube link", "Open Footage Workshop", "Pick MP4 or MP3, press Download"],
        "s3_note": "Everything runs on your computer. Nothing is uploaded.",
        "s4_kicker": "Our editor got tired of the ads, so we built our own",
        "s4_h": "Download free",
        "s4_sub": "Windows 10 / 11",
        "s4_bio": "Link in bio",
        "made": "Made by COOL COOL BIRD PRODUCTION",
        "swipe": "Swipe",
    },
}

CSS = f"""
@font-face{{font-family:Fredoka;src:url("{A}/fonts/Fredoka.ttf")}}
*{{box-sizing:border-box;margin:0}}
html,body{{width:1080px;height:1350px;overflow:hidden}}
body{{font-family:Fredoka,"Microsoft YaHei UI","Microsoft YaHei",sans-serif;color:#14264A;
  background:radial-gradient(900px 700px at 100% 0%,rgba(169,220,215,.7),transparent 70%),radial-gradient(800px 700px at 0% 100%,rgba(36,87,197,.12),transparent 70%),#F3F7FC}}
.s{{display:none;position:absolute;inset:0;padding:90px 84px}}
.s.on{{display:flex;flex-direction:column}}
.brand{{position:absolute;left:84px;bottom:60px;display:flex;align-items:center;gap:14px;font-size:24px;color:#5A6A86;letter-spacing:.04em}}
.brand img{{width:46px;height:46px;border-radius:12px}}
.page{{position:absolute;right:84px;bottom:66px;font-size:24px;color:#93A1B8}}
.kicker{{font-size:40px;color:#5A6A86;font-weight:500}}
h1{{font-size:150px;line-height:1.02;color:#2457C5;font-weight:700;margin-top:24px}}
.sub{{font-size:52px;margin-top:30px;font-weight:600}}
.emb{{width:820px;margin:auto auto 70px}}
.name{{display:inline-block;margin-top:34px;padding:12px 28px;border-radius:999px;background:#2457C5;color:#fff;font-size:38px;font-weight:600;align-self:flex-start}}
h2{{font-size:92px;color:#2457C5;line-height:1.05}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:50px}}
.t{{background:#fff;border-radius:30px;padding:24px 26px;display:flex;gap:22px;align-items:center;box-shadow:inset 0 0 0 2px rgba(36,87,197,.1)}}
.t i{{flex:none;width:76px;height:76px;border-radius:22px;display:grid;place-items:center;color:var(--c);background:color-mix(in srgb,var(--c) 14%,#fff)}}
.t svg{{width:42px;height:42px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}}
.t b{{display:block;font-size:36px;line-height:1.15}}
.t span{{font-size:26px;color:#5A6A86}}
.shot{{margin:40px -20px 0;max-height:560px;border-radius:28px;overflow:hidden;box-shadow:0 0 0 2px rgba(36,87,197,.12),0 50px 90px -40px rgba(20,38,74,.5)}}
ol{{list-style:none;padding:0;margin-top:56px;counter-reset:n}}
ol li{{counter-increment:n;display:flex;align-items:center;gap:28px;font-size:46px;font-weight:600;margin-bottom:26px}}
ol li::before{{content:counter(n);flex:none;width:82px;height:82px;border-radius:50%;background:#2457C5;color:#fff;display:grid;place-items:center;font-size:44px}}
.note{{font-size:32px;color:#2E9C93;margin-top:12px}}
.big{{font-size:130px;color:#2457C5;font-weight:700;line-height:1;margin-top:40px}}
.url{{margin-top:34px;font-size:40px;font-weight:600;background:#fff;border-radius:24px;padding:22px 30px;box-shadow:inset 0 0 0 2px rgba(36,87,197,.15);align-self:flex-start}}
.bio{{margin-top:22px;font-size:36px;color:#E0607E;font-weight:600}}
.made{{margin-top:auto;display:flex;align-items:center;gap:26px;margin-bottom:90px}}
.made img{{height:190px}}
.made b{{font-size:34px;color:#2457C5;display:block;width:520px;line-height:1.3}}
.made span{{font-size:28px;color:#5A6A86}}
"""


def page(lang):
    t = T[lang]
    tools = "".join(f'<div class="t" style="--c:{c}"><i><svg viewBox="0 0 24 24">{ICONS[k]}</svg></i><div><b>{a}</b><span>{b}</span></div></div>'
                    for k, c, a, b in t["tools"])
    steps = "".join(f"<li>{s}</li>" for s in t["steps"])
    brand = f'<div class="brand"><img src="{A}/icon.png">@coolcoolbird_production</div>'
    return f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<section class="s" id="s1"><p class="kicker">{t['s1_kicker']}</p><h1>{t['s1_h']}</h1><p class="sub">{t['s1_sub']}</p><span class="name">{t['s1_name']}</span>
  <img class="emb" src="{A}/ccb-emblem.png">{brand}<div class="page">1/4 · {t['swipe']} →</div></section>
<section class="s" id="s2"><h2>{t['s2_h']}</h2><div class="grid">{tools}</div>{brand}<div class="page">2/4</div></section>
<section class="s" id="s3"><h2>{t['s3_h']}</h2><ol>{steps}</ol><p class="note">{t['s3_note']}</p>
  <div class="shot"><img src="{A}/shot-home.webp" style="width:100%;display:block"></div>{brand}<div class="page">3/4</div></section>
<section class="s" id="s4"><p class="kicker">{t['s4_kicker']}</p><p class="big">{t['s4_h']}</p><p class="sub" style="margin-top:14px">{t['s4_sub']}</p>
  <p class="url">{SITE}</p><p class="bio">{t['s4_bio']}</p>
  <div class="made"><img src="{A}/ccb-emblem.png"><div><b>{t['made']}</b><span>Instagram @coolcoolbird_production</span></div></div>{brand}<div class="page">4/4</div></section>
<script>const id=location.hash.slice(1)||'s1';document.getElementById(id).classList.add('on')</script>
</body></html>"""


CAPTIONS = {
    "zh": """每次下载 YouTube 都要关十几个广告、按到假下载按钮？😩
我们 COOL COOL BIRD 的剪辑师受够了，就自己做了一个：素材工坊 🐦🧊

✅ YouTube 转 MP4（最高 4K）、转 MP3（320k）
✅ TikTok、IG、Bilibili 也能下载
✅ 转格式、压缩给 WhatsApp、剪一段、做 GIF、HEIC 转 JPG
✅ 完全免费，没有广告，没有弹窗
✅ 文件都在你的电脑上处理，不会上传

📥 免费下载（Windows）：链接在主页简介
👉 mshrimp675.github.io/sucai-gongfang

觉得好用就分享给剪片的朋友吧！

#素材工坊 #YouTube转MP3 #YouTube下载 #免费软件 #剪辑工具 #视频剪辑 #马来西亚 #coolcoolbirdproduction""",
    "en": """Tired of closing ten pop-ups just to save one YouTube video? 😩
Our editor at COOL COOL BIRD got fed up, so we built our own: Footage Workshop 🐦🧊

✅ YouTube to MP4 (up to 4K) and MP3 (320k)
✅ TikTok, Instagram and Bilibili too
✅ Convert, compress for WhatsApp, trim, make GIFs, HEIC to JPG
✅ Completely free. No ads. No pop-ups.
✅ Runs on your computer; nothing is uploaded

📥 Free download for Windows: link in bio
👉 mshrimp675.github.io/sucai-gongfang

Know someone who edits video? Send this to them!

#youtubetomp3 #youtubedownloader #freesoftware #videoediting #videoeditor #editingtools #malaysia #coolcoolbirdproduction""",
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for lang in ("zh", "en"):
        html = os.path.join(HERE, f"_promo_{lang}.html")
        with open(html, "w", encoding="utf-8") as f:
            f.write(page(lang))
        for i in range(1, 5):
            png = os.path.join(OUT, f"IG_{lang}_{i}.png")
            subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                            "--allow-file-access-from-files", "--virtual-time-budget=4000", "--window-size=1080,1350",
                            f"--screenshot={png}", "file:///" + html.replace("\\", "/") + f"#s{i}"], check=True, capture_output=True)
            print("wrote", png)
        os.remove(html)
        with open(os.path.join(OUT, f"IG_caption_{lang}.txt"), "w", encoding="utf-8") as f:
            f.write(CAPTIONS[lang])


if __name__ == "__main__":
    main()
