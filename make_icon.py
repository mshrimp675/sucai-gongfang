"""Draw the 素材工坊 app icon: iOS-style squircle, blue gradient, white download arrow over a film frame."""
import os
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
S = 1024


def squircle_mask(size, n=5.0):
    m = Image.new("L", (size, size), 0)
    px = m.load()
    r = size / 2
    for y in range(size):
        dy = abs((y + 0.5 - r) / r)
        for x in range(size):
            dx = abs((x + 0.5 - r) / r)
            if dx ** n + dy ** n <= 1:
                px[x, y] = 255
    return m


def gradient(size, top, bottom):
    g = Image.new("RGB", (size, size))
    d = ImageDraw.Draw(g)
    for y in range(size):
        t = y / (size - 1)
        d.line([(0, y), (size, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return g


def thick(d, pts, w, fill):
    d.line(pts, fill=fill, width=w, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=fill)


big = S * 2
bg = gradient(big, (36, 42, 58), (9, 11, 16)).convert("RGBA")
# projector beam glow from the top
beam = Image.new("L", (big, big), 0)
ImageDraw.Draw(beam).ellipse([big * 0.05, -big * 0.55, big * 0.95, big * 0.30], fill=62)
beam = beam.filter(ImageFilter.GaussianBlur(big * 0.12))
warm = Image.new("RGBA", (big, big), (243, 181, 98, 0))
warm.putalpha(beam)
bg.alpha_composite(warm)
glyph = Image.new("RGBA", (big, big), (0, 0, 0, 0))
d = ImageDraw.Draw(glyph)
W = (255, 255, 255, 255)
# film frame (rounded rect outline) with sprocket dots
fx0, fy0, fx1, fy1 = 0.25 * big, 0.55 * big, 0.75 * big, 0.80 * big
d.rounded_rectangle([fx0, fy0, fx1, fy1], radius=0.055 * big, fill=W)
# sprocket holes punched out of the white strip
for i in range(6):
    cx = fx0 + (fx1 - fx0) * (0.12 + i * 0.152)
    for cy in (fy0 + 0.035 * big, fy1 - 0.035 * big):
        r = 0.013 * big
        d.rounded_rectangle([cx - r, cy - r, cx + r, cy + r], radius=r * 0.4, fill=(0, 0, 0, 0))
# play triangle punched out in the middle
cx, cy, t = big * 0.5, (fy0 + fy1) / 2, 0.05 * big
d.polygon([(cx - t * 0.8, cy - t), (cx - t * 0.8, cy + t), (cx + t * 1.0, cy)], fill=(0, 0, 0, 0))
# arrow
lw = int(0.07 * big)
thick(d, [(big * 0.5, big * 0.18), (big * 0.5, big * 0.44)], lw, W)
thick(d, [(big * 0.385, big * 0.335), (big * 0.5, big * 0.45), (big * 0.615, big * 0.335)], lw, W)
mask = glyph.split()[-1]
glow = Image.new("RGBA", (big, big), (243, 170, 80, 0))
glow.putalpha(mask.filter(ImageFilter.GaussianBlur(big * 0.035)).point(lambda a: a * 0.55))
bg.alpha_composite(glow)
amber = gradient(big, (255, 214, 150), (226, 140, 46)).convert("RGBA")
amber.putalpha(mask)
bg.alpha_composite(amber)
# hairline rim like a lens edge
rim = Image.new("RGBA", (big, big), (0, 0, 0, 0))
ImageDraw.Draw(rim).rounded_rectangle([6, 6, big - 6, big - 6], radius=big * 0.22, outline=(255, 230, 190, 40), width=8)
bg.alpha_composite(rim)
inner = int(S * 0.9)
body = bg.resize((inner, inner), Image.LANCZOS)
body.putalpha(squircle_mask(inner))
icon = Image.new("RGBA", (S, S), (0, 0, 0, 0))
icon.alpha_composite(body, ((S - inner) // 2, (S - inner) // 2))

icon.save(os.path.join(HERE, "ui", "icon.png"))
icon.save(os.path.join(HERE, "icon.ico"), sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
print("ok")
