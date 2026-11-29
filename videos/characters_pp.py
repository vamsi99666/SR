"""Parent Pathshala cast: original chibi-style characters drawn in code, so every post and reel
shows the exact same faces and they can be animated by the video engine.

    Chinni  - the kid (yellow tee, raspberry backpack)
    Amma    - parent (raspberry kurta, bun)
    Nanna   - parent (green shirt, glasses)

char(name, expr, pose, height) -> RGBA image with a white sticker outline.
expr: smile | happy | wow | think | worried     pose: stand | wave | point | chin
"""
import math

from PIL import Image, ImageDraw, ImageFilter

SS = 3                      # supersample, then downscale for clean edges
LINE = (46, 32, 60)         # line art: warm dark plum, softer than black
WHITE = (255, 255, 255)
BLUSH = (255, 120, 140, 110)
MOUTH = (150, 40, 60)
TONGUE = (255, 120, 130)

# bold pops (also used by the brand kit)
SUN = (255, 214, 72)
RASPBERRY = (255, 61, 127)
LEAF = (34, 197, 110)
COBALT = (40, 84, 230)
NAVY = (30, 40, 90)

CAST = {
    "chinni": dict(adult=False, skin=(222, 168, 128), hair=(36, 28, 44), top=SUN, bottom=COBALT,
                   shoes=RASPBERRY, bag=RASPBERRY),
    "amma": dict(adult=True, skin=(206, 150, 112), hair=(30, 24, 38), top=RASPBERRY, bottom=NAVY,
                 shoes=(120, 70, 50), bun=True, lashes=True),
    "nanna": dict(adult=True, skin=(186, 130, 94), hair=(26, 22, 32), top=LEAF, bottom=NAVY,
                  shoes=(60, 44, 40), glasses=True),
}


class Pen:
    def __init__(self, d, ox, oy, u):
        self.d, self.ox, self.oy, self.u = d, ox, oy, u
        self.w = max(2, int(u * 0.045))

    def P(self, x, y):
        return (self.ox + x * self.u, self.oy + y * self.u)

    def box(self, x0, y0, x1, y1):
        a, b = self.P(x0, y0), self.P(x1, y1)
        return [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]

    def ellipse(self, cx, cy, rx, ry, fill, line=True, width=None):
        self.d.ellipse(self.box(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill,
                       outline=LINE if line else None, width=width or self.w)

    def rrect(self, x0, y0, x1, y1, r, fill, line=True):
        self.d.rounded_rectangle(self.box(x0, y0, x1, y1), radius=r * self.u, fill=fill,
                                 outline=LINE if line else None, width=self.w)

    def poly(self, pts, fill, line=True):
        self.d.polygon([self.P(*p) for p in pts], fill=fill, outline=LINE if line else None,
                       width=self.w if line else 0)

    def line(self, pts, col=LINE, width=None):
        self.d.line([self.P(*p) for p in pts], fill=col, width=int((width or 0.045) * self.u),
                    joint="curve")

    def arc(self, cx, cy, rx, ry, a0, a1, col=LINE, width=0.05):
        self.d.arc(self.box(cx - rx, cy - ry, cx + rx, cy + ry), a0, a1, fill=col,
                   width=int(width * self.u))

    def limb(self, a, b, fill, thick):
        """Outlined rounded limb from a to b."""
        self.line([a, b], LINE, thick + 0.09)
        for p in (a, b):
            self.ellipse(p[0], p[1], (thick + 0.09) / 2, (thick + 0.09) / 2, LINE, line=False)
        self.line([a, b], fill, thick)
        for p in (a, b):
            self.ellipse(p[0], p[1], thick / 2, thick / 2, fill, line=False)


def face(p, c, hx, hy, R, expr):
    # blush
    for s in (-1, 1):
        p.ellipse(hx + s * 0.55 * R, hy + 0.36 * R, 0.17 * R, 0.09 * R, BLUSH, line=False)
    ey = hy + 0.16 * R
    ex = 0.38 * R
    look = -0.04 * R if expr == "think" else 0
    for s in (-1, 1):
        x = hx + s * ex
        if expr == "happy":
            p.arc(x, ey + 0.06 * R, 0.16 * R, 0.13 * R, 200, 340, width=0.07 * R)
            continue
        rw, rh = 0.17 * R, 0.25 * R
        if expr == "wow":
            rw, rh = 0.15 * R, 0.24 * R
        p.ellipse(x, ey, rw, rh, (44, 26, 34), line=False)
        p.ellipse(x, ey + 0.06 * R, rw * 0.72, rh * 0.55, (120, 72, 52), line=False)   # iris glow
        p.ellipse(x + 0.055 * R, ey - 0.09 * R + look, 0.085 * R, 0.09 * R, WHITE, line=False)
        p.ellipse(x - 0.07 * R, ey + 0.1 * R, 0.04 * R, 0.04 * R, WHITE, line=False)
        p.arc(x, ey + 0.03 * R, rw * 1.25, rh * 1.08, 195, 345, width=0.085 * R)        # upper lash line
        if c.get("lashes"):
            p.line([(x + s * rw * 1.0, ey - rh * 0.55), (x + s * rw * 1.45, ey - rh * 0.85)],
                   width=0.045 * R)
        if c.get("glasses"):
            p.ellipse(x, ey, 0.27 * R, 0.25 * R, None, width=int(0.05 * R * p.u))
    if c.get("glasses"):
        p.line([(hx - ex + 0.27 * R, ey), (hx + ex - 0.27 * R, ey)], width=0.05 * R)
    # brows
    by = ey - 0.42 * R
    tilt = {"worried": 0.07, "think": -0.03}.get(expr, 0) * R
    for s in (-1, 1):
        x = hx + s * ex
        p.line([(x - 0.11 * R, by + (tilt if s < 0 else -tilt) * 0 + (-tilt if s < 0 else tilt) * -1 * 0),
                (x + 0.11 * R, by)], width=0.045 * R) if False else None
        p.line([(x - s * 0.12 * R, by - (tilt if True else 0) * 0), (x + s * 0.12 * R, by + tilt)],
               width=0.045 * R)
    # mouth
    my = hy + 0.52 * R
    if expr in ("smile", "happy"):
        w = (0.13 if expr == "smile" else 0.19) * R
        h = (0.11 if expr == "smile" else 0.17) * R
        p.d.chord(p.box(hx - w, my - h, hx + w, my + h), 0, 180, fill=MOUTH, outline=LINE,
                  width=p.w)
        p.d.chord(p.box(hx - w * 0.55, my + h * 0.2, hx + w * 0.55, my + h * 0.95), 0, 180,
                  fill=TONGUE)
    elif expr == "wow":
        p.ellipse(hx, my + 0.04 * R, 0.08 * R, 0.1 * R, MOUTH)
    elif expr == "think":
        p.line([(hx - 0.07 * R, my + 0.02 * R), (hx + 0.08 * R, my - 0.01 * R)], width=0.045 * R)
    elif expr == "worried":
        p.arc(hx, my + 0.08 * R, 0.1 * R, 0.07 * R, 200, 340, width=0.045 * R)


def head(p, c, hx, hy, R, expr):
    hair = c["hair"]
    if c.get("bun"):
        p.ellipse(hx + 0.25 * R, hy - 1.02 * R, 0.36 * R, 0.33 * R, hair)
    # back hair
    if c.get("bun"):
        p.ellipse(hx, hy - 0.05 * R, 1.06 * R, 1.04 * R, hair)
    elif c["adult"]:
        p.ellipse(hx, hy - 0.1 * R, 1.03 * R, 1.0 * R, hair)
    else:
        p.ellipse(hx, hy - 0.04 * R, 1.08 * R, 1.06 * R, hair)
        p.rrect(hx - 1.08 * R, hy - 0.1 * R, hx + 1.08 * R, hy + 0.55 * R, 0.25 * R, hair)
    # ears + face
    for s in (-1, 1):
        p.ellipse(hx + s * 0.93 * R, hy + 0.12 * R, 0.14 * R, 0.18 * R, c["skin"])
    p.ellipse(hx, hy + 0.06 * R, 0.94 * R, 0.9 * R, c["skin"])
    # fringe: anime bangs as a row of points along the hairline
    top = hy - 0.92 * R
    if c.get("bun"):
        pts = [(hx - 0.98 * R, hy + 0.05 * R), (hx - 0.9 * R, top + 0.2 * R), (hx - 0.2 * R, top - 0.05 * R),
               (hx + 0.7 * R, top + 0.12 * R), (hx + 0.97 * R, hy - 0.05 * R), (hx + 0.55 * R, hy - 0.42 * R),
               (hx + 0.2 * R, hy - 0.5 * R), (hx - 0.35 * R, hy - 0.28 * R), (hx - 0.62 * R, hy - 0.46 * R),
               (hx - 0.82 * R, hy - 0.18 * R)]
    elif c["adult"]:
        pts = [(hx - 0.98 * R, hy - 0.05 * R), (hx - 0.85 * R, top + 0.12 * R), (hx, top - 0.1 * R),
               (hx + 0.85 * R, top + 0.12 * R), (hx + 0.98 * R, hy - 0.05 * R), (hx + 0.72 * R, hy - 0.4 * R),
               (hx + 0.45 * R, hy - 0.5 * R), (hx + 0.2 * R, hy - 0.38 * R), (hx - 0.05 * R, hy - 0.55 * R),
               (hx - 0.32 * R, hy - 0.42 * R), (hx - 0.6 * R, hy - 0.52 * R), (hx - 0.8 * R, hy - 0.3 * R)]
    else:
        pts = [(hx - 1.0 * R, hy + 0.1 * R), (hx - 0.9 * R, top + 0.15 * R), (hx, top - 0.12 * R),
               (hx + 0.9 * R, top + 0.15 * R), (hx + 1.0 * R, hy + 0.1 * R), (hx + 0.78 * R, hy - 0.22 * R),
               (hx + 0.55 * R, hy - 0.3 * R), (hx + 0.35 * R, hy - 0.2 * R), (hx + 0.12 * R, hy - 0.34 * R),
               (hx - 0.12 * R, hy - 0.22 * R), (hx - 0.38 * R, hy - 0.34 * R), (hx - 0.6 * R, hy - 0.22 * R),
               (hx - 0.8 * R, hy - 0.3 * R)]
    p.poly(pts, hair)
    if not c["adult"]:      # the tuft that makes Chinni Chinni
        p.poly([(hx - 0.1 * R, top + 0.02 * R), (hx + 0.05 * R, top - 0.42 * R), (hx + 0.22 * R, top + 0.04 * R)],
               hair)
    # hair shine
    p.arc(hx - 0.25 * R, top + 0.35 * R, 0.3 * R, 0.12 * R, 200, 320, col=(110, 100, 130), width=0.06 * R)
    face(p, c, hx, hy, R, expr)


def body(p, c, pose):
    a = c["adult"]
    if a:
        R, hy = 1.0, -3.42
        sh_y, tor0, tor1, hipw, legy = -2.36, -2.44, -1.02, 0.55, -1.08
        sw = 0.55
    else:
        R, hy = 0.98, -2.12
        sh_y, tor0, tor1, hipw, legy = -1.12, -1.18, -0.5, 0.5, -0.52
        sw = 0.5
    skin = c["skin"]
    # backpack behind
    if c.get("bag"):
        p.rrect(-0.62, tor0 + 0.02, 0.62, tor1 - 0.05, 0.2, c["bag"])
    # legs + shoes
    for s in (-1, 1):
        x = s * (0.2 if a else 0.2)
        p.limb((x, legy), (x, -0.16), c["bottom"] if a else skin, 0.24 if a else 0.2)
        p.ellipse(x + s * 0.06, -0.08, 0.22 if a else 0.2, 0.1, c["shoes"])
    # torso (kurta/shirt), shorts for kid
    if not a:
        p.rrect(-hipw, tor1 - 0.12, hipw, tor1 + 0.06, 0.08, c["bottom"])
    p.rrect(-sw, tor0, sw, tor1, 0.28 if a else 0.24, c["top"])
    if c.get("bag"):
        for s in (-1, 1):
            p.line([(s * 0.32, tor0 + 0.02), (s * 0.3, tor1 - 0.15)], LINE, 0.12)
            p.line([(s * 0.32, tor0 + 0.02), (s * 0.3, tor1 - 0.15)], c["bag"], 0.06)
    if c.get("glasses"):     # collar
        p.poly([(-0.2, tor0 + 0.02), (0, tor0 + 0.28), (0.2, tor0 + 0.02)], WHITE)
    if c.get("bun"):         # kurta neckline
        p.d.chord(p.box(-0.22, tor0 - 0.12, 0.22, tor0 + 0.22), 0, 180, fill=skin, outline=LINE, width=p.w)
    # arms
    hand = {"stand": [(-0.78, tor1 + 0.05), (0.78, tor1 + 0.05)] if a else [(-0.68, tor1 + 0.02), (0.68, tor1 + 0.02)],
            "wave": [(-0.78, tor1 + 0.05) if a else (-0.68, tor1 + 0.02), (1.2, hy + 0.5) if a else (1.0, hy + 0.55)],
            "point": [(-0.78, tor1 + 0.05) if a else (-0.68, tor1 + 0.02), (1.3, sh_y - 0.15) if a else (1.15, sh_y - 0.1)],
            "chin": [(-0.78, tor1 + 0.05) if a else (-0.68, tor1 + 0.02), (0.32, hy + R * 0.85)]}[pose]
    for s, h in zip((-1, 1), hand):
        sh = (s * (sw - 0.08), sh_y)
        th = 0.2 if a else 0.18
        p.limb(sh, h, skin, th)
        k = 0.62 if a else 0.45            # adults: elbow-length sleeve; kid: short tee sleeve
        mid = (sh[0] + (h[0] - sh[0]) * k, sh[1] + (h[1] - sh[1]) * k)
        p.limb(sh, mid, c["top"], th + 0.06)
        p.ellipse(h[0], h[1], 0.14 if a else 0.13, 0.14 if a else 0.13, skin)
    return R, hy


def char(name, expr="smile", pose="stand", height=600, sticker=True):
    c = CAST[name]
    total = 4.8 if c["adult"] else 3.35
    u = height * SS / (total + 0.35)
    W = int(3.4 * u)
    H = int(height * SS)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = Pen(d, W / 2, H - 0.18 * u, u)
    # head drawn after body so it overlaps the neck; chin pose hand goes over the face
    R, hy = (1.0, -3.42) if c["adult"] else (0.98, -2.12)
    body_layer_pose = pose
    body(p, c, body_layer_pose)
    head(p, c, 0, hy, R, expr)
    if pose == "chin":
        p.ellipse(0.32, hy + R * 0.85, 0.14, 0.14, c["skin"])
    im = im.resize((W // SS, H // SS), Image.LANCZOS)
    if sticker:
        a = im.split()[3].point(lambda v: 255 if v > 40 else 0)
        rad = max(3, height // 60)
        a = a.filter(ImageFilter.MaxFilter(rad * 2 + 1)).filter(ImageFilter.GaussianBlur(1))
        base = Image.new("RGBA", im.size, (255, 255, 255, 0))
        base.putalpha(a)
        shadow = Image.new("RGBA", im.size, (30, 40, 90, 0))
        shadow.putalpha(a.point(lambda v: v * 40 // 255))
        out = Image.new("RGBA", (im.width + 20, im.height + 20), (0, 0, 0, 0))
        out.paste(shadow, (14, 18), shadow)
        out.paste(base, (10, 10), base)
        out.paste(im, (10, 10), im)
        im = out
    return im


def cast_sheet(path):
    bg = Image.new("RGB", (2100, 1500), (196, 232, 255))
    x = 40
    row = [("amma", "smile", "wave"), ("chinni", "happy", "stand"), ("nanna", "smile", "point")]
    for n, e, po in row:
        im = char(n, e, po, 700 if n != "chinni" else 520)
        bg.paste(im, (x, 720 - im.height + 20 + (0 if n != "chinni" else 0)), im)
        x += im.width + 20
    x = 40
    for e in ("smile", "happy", "wow", "think", "worried"):
        im = char("chinni", e, "chin" if e == "think" else "stand", 380)
        bg.paste(im, (x, 1460 - im.height), im)
        x += im.width + 10
    bg.save(path)


if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "parentpathshala")
    os.makedirs(out, exist_ok=True)
    cast_sheet(os.path.join(out, "cast_sheet.png"))
    print("ok")
