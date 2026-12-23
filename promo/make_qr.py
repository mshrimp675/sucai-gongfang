"""Share card with a QR code to the website. Output: 素材工坊 宣传\下载二维码.png (+ plain QR)."""
import os

import qrcode
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BRAND = os.path.join(HERE, "..", "ui", "brand")
OUT = r"C:\Users\tankh\专门for Claude\素材工坊 宣传"
URL = "https://mshrimp675.github.io/sucai-gongfang/"
BLUE, INK, BG = (36, 87, 197), (20, 38, 74), (243, 247, 252)


def font(size, bold=False):
    for f in (os.path.join(HERE, "..", "ui", "fonts", "Fredoka.ttf"), r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def zh(size, bold=True):
    return ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc", size)


def make_qr(px):
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=20, border=2)
    q.add_data(URL)
    q.make(fit=True)
    img = q.make_image(fill_color=INK, back_color="white").convert("RGB").resize((px, px), Image.NEAREST)
    bird = Image.open(os.path.join(HERE, "..", "ui", "icon.png")).convert("RGBA")
    s = px // 5
    bird = bird.resize((s, s), Image.LANCZOS)
    pad = Image.new("RGBA", (s + 24, s + 24), (255, 255, 255, 255))
    img.paste(pad, ((px - s - 24) // 2, (px - s - 24) // 2))
    img.paste(bird, ((px - s) // 2, (px - s) // 2), bird)
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    make_qr(1000).save(os.path.join(OUT, "下载二维码_纯码.png"))

    W, H = 1080, 1350
    card = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(card)
    emb = Image.open(os.path.join(BRAND, "emblem.png")).convert("RGBA")
    k = 260 / emb.height
    emb = emb.resize((int(emb.width * k), 260), Image.LANCZOS)
    card.paste(emb, ((W - emb.width) // 2, 50), emb)

    def center(y, text, f, fill):
        w = d.textlength(text, font=f)
        d.text(((W - w) / 2, y), text, font=f, fill=fill)

    center(330, "素材工坊 Footage Workshop", zh(54), BLUE)
    center(410, "YouTube 转 MP4、MP3 · 免费 · 没有广告", zh(36, False), INK)
    qr = make_qr(560)
    box = Image.new("RGB", (620, 620), "white")
    card.paste(box, ((W - 620) // 2, 490))
    card.paste(qr, ((W - 560) // 2, 520))
    center(1140, "扫码打开官网，在 Windows 电脑上安装", zh(32, False), INK)
    center(1192, "mshrimp675.github.io/sucai-gongfang", zh(34), BLUE)
    center(1264, "由 COOL COOL BIRD PRODUCTION 出品", zh(26, False), (90, 106, 134))
    card.save(os.path.join(OUT, "下载二维码.png"), optimize=True)
    print("ok")


if __name__ == "__main__":
    main()
