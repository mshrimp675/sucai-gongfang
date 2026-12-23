"""COOL COOL BIRD PRODUCTION brand assets for Footage Workshop.

    python make_brand.py
Reads the final logo frame of the COOL COOL BIRD intro and writes:
  ui/brand/emblem.png      birds + fridge (transparent)
  ui/brand/bird.png        one bird (transparent), for the mascot
  ui/brand/wordmark.png    COOL COOL BIRD PRODUCTION lettering (transparent)
  ui/brand/intro.mp4       the intro film, 720p, small
  ui/icon.png, icon.ico    app icon
  docs/assets/*            the same files for the website
"""
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = r"C:\Users\tankh\专门for Claude\COOL COOL BIRD 片头"
PICTURE = os.path.join(SRC_DIR, "COOL_COOL_BIRD_片头_v9_黑边版_画面.mp4")
SOUND = os.path.join(SRC_DIR, "COOL_COOL_BIRD_片头_v8_黑边版_含声音.mp4")
FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
UI = os.path.join(HERE, "ui", "brand")
DOCS = os.path.join(HERE, "docs", "assets")


def run(*a):
    subprocess.run([FFMPEG, "-v", "error", "-y", *a], check=True)


def white_to_alpha(im, lo=232, hi=250):
    """Near-white background becomes transparent; soft edge between lo and hi."""
    im = im.convert("RGB")
    g = im.convert("L")
    # distance from white uses the darkest channel so pale blue fur keeps its alpha
    mn = ImageChops.darker(ImageChops.darker(im.getchannel(0), im.getchannel(1)), im.getchannel(2))
    soft = mn.point(lambda v: 255 if v <= lo else 0 if v >= hi else int(255 * (hi - v) / (hi - lo)))
    # only near-white connected to the border is background (eye highlights stay opaque)
    reg = mn.point(lambda v: 255 if v >= lo - 6 else 0)
    for xy in ((0, 0), (reg.width - 1, 0), (0, reg.height - 1), (reg.width - 1, reg.height - 1)):
        if reg.getpixel(xy) == 255:
            ImageDraw.floodfill(reg, xy, 128)
    bg = reg.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.MaxFilter(3))
    a = ImageChops.lighter(soft, ImageChops.invert(bg))
    a = a.filter(ImageFilter.GaussianBlur(0.6))
    out = im.convert("RGBA")
    out.putalpha(a)
    return out


def trim(im, pad=8):
    box = im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
    l, t, r, b = box
    return im.crop((max(l - pad, 0), max(t - pad, 0), min(r + pad, im.width), min(b + pad, im.height)))


def squircle(size, r):
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), r, fill=255)
    return m


def main():
    os.makedirs(UI, exist_ok=True)
    os.makedirs(DOCS, exist_ok=True)
    tmp = os.path.join(UI, "_logo.png")
    run("-ss", "23.5", "-i", PICTURE, "-frames:v", "1", tmp)
    frame = Image.open(tmp).convert("RGB")
    os.remove(tmp)

    emblem = trim(white_to_alpha(frame.crop((640, 300, 1280, 625))))
    emblem.save(os.path.join(UI, "emblem.png"))
    bird = trim(white_to_alpha(frame.crop((1004, 196, 1262, 625))))
    bird.save(os.path.join(UI, "bird.png"))
    word = trim(white_to_alpha(frame.crop((380, 680, 1540, 900)), lo=200, hi=245))
    word.save(os.path.join(UI, "wordmark.png"))

    # app icon: close-up portrait of one bird (reads at 16-32 px), soft sky wash behind
    S = 1024
    face = frame.crop((1036, 318, 1250, 532)).resize((S, S), Image.LANCZOS).convert("RGBA")
    wash = Image.new("RGBA", (S, S))
    for y in range(S):
        k = y / (S - 1)
        ImageDraw.Draw(wash).line([(0, y), (S, y)], fill=(int(255 - 36 * k), int(255 - 20 * k), int(255 - 6 * k), 255))
    bg = Image.alpha_composite(wash, white_to_alpha(face.convert("RGB")))
    rim = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(rim).rounded_rectangle((6, 6, S - 7, S - 7), 220, outline=(36, 87, 197, 110), width=12)
    bg.alpha_composite(rim)
    icon = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    icon.paste(bg, (0, 0), squircle(S, 226))
    icon.resize((256, 256), Image.LANCZOS).save(os.path.join(HERE, "ui", "icon.png"))
    icon.save(os.path.join(HERE, "icon.ico"), sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    icon.resize((256, 256), Image.LANCZOS).save(os.path.join(DOCS, "icon.png"))
    icon.resize((64, 64), Image.LANCZOS).save(os.path.join(DOCS, "favicon.png"))

    # intro film: v9 picture + approved v8 sound, bars cropped, 720p
    run("-i", PICTURE, "-i", SOUND, "-map", "0:v:0", "-map", "1:a:0", "-vf", "crop=1920:800:0:140,scale=1280:-2",
        "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", "-shortest", os.path.join(UI, "intro.mp4"))
    run("-ss", "23.5", "-i", os.path.join(UI, "intro.mp4"), "-frames:v", "1", "-q:v", "3", os.path.join(UI, "intro-poster.jpg"))

    # installer artwork (Inno Setup: 164x314 wizard image, 55x55 small image)
    wiz = Image.new("RGB", (164 * 2, 314 * 2), (255, 255, 255))
    for y in range(wiz.height):
        k = y / (wiz.height - 1)
        ImageDraw.Draw(wiz).line([(0, y), (wiz.width, y)], fill=(int(255 - 41 * k), int(255 - 22 * k), int(255 - 7 * k)))
    e2 = emblem.resize((300, int(emblem.height * 300 / emblem.width)), Image.LANCZOS)
    wiz.paste(e2, ((wiz.width - e2.width) // 2, 150), e2)
    w2 = word.resize((280, int(word.height * 280 / word.width)), Image.LANCZOS)
    wiz.paste(w2, ((wiz.width - w2.width) // 2, 150 + e2.height + 40), w2)
    os.makedirs(os.path.join(HERE, "packaging"), exist_ok=True)
    wiz.resize((164, 314), Image.LANCZOS).save(os.path.join(HERE, "packaging", "wizard.bmp"))
    small = Image.new("RGB", (110, 110), (255, 255, 255))
    b2 = bird.resize((96, int(bird.height * 96 / bird.width)), Image.LANCZOS)
    small.paste(b2, ((110 - b2.width) // 2, (110 - b2.height) // 2), b2)
    small.resize((55, 55), Image.LANCZOS).save(os.path.join(HERE, "packaging", "wizard-small.bmp"))

    for f in ("emblem.png", "bird.png", "wordmark.png", "intro.mp4", "intro-poster.jpg"):
        shutil.copy(os.path.join(UI, f), os.path.join(DOCS, "ccb-" + f))
    for f in os.listdir(UI):
        print(f, os.path.getsize(os.path.join(UI, f)) // 1024, "KB")


if __name__ == "__main__":
    sys.exit(main())
