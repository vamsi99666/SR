"""Doodle scenes for the FirstBell story reel (scripts/firstbell_story.json).

Hand-drawn look: every ink line is resampled and jittered, drawn in two passes,
and re-jittered 8 times a second ("line boil"), so it reads as drawn by hand
rather than generated. The phone shows the real FirstBell build (screens from
firstbell/capture/capture.mjs); highlighter swipes and pen circles mark the
parts the caption talks about, using the recorded tap boxes and page anchors.
"""
import json
import math
import os
import random
import unicodedata

import numpy as np
from PIL import Image, ImageChops, ImageDraw

import engine
from engine import S, W, H, seg, ease_out, ease_back, ease_in_out, lerp, mix, fade, clamp

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "firstbell", "shots")

PAGE = (251, 250, 245)
RULE = (214, 226, 240)
INK = (36, 36, 44)
SOFT = (150, 146, 140)
TEAL = (0, 121, 107)
BLUE = (119, 166, 247)
RED = (214, 52, 48)
YELLOW = (255, 222, 89)
SKIN = (238, 196, 160)
WA_GREEN = (217, 253, 211)
WA_GREY = (240, 240, 240)
SHIRTS = [(120, 170, 230), (240, 150, 120), (150, 205, 150), (230, 190, 90), (190, 150, 220)]

# On-screen handwriting language. A Telugu cut sets LANG = "te" (see
# scenes_fbdoodle_te.py): titles and notes switch to Telugu in Gurajada, a
# handwritten Telugu face, instead of Kalam, which has no Telugu glyphs.
LANG = "en"
TE = {
    "3 minutes": "మూడు నిమిషాలు", "Rough is fine": "సుమారుగా చాలు", "Where do you stand?": "మీ ఫీజు ఎక్కడ?",
    "Compare schools": "స్కూల్స్ వెతకండి", "More than the fee": "ఫీజు ఒక్కటే కాదు",
    "WhatsApp updates": "వాట్సాప్ అప్‌డేట్స్", "you vs.": "మీరు vs", "your class": "మీ క్లాస్",
    "school's": "స్కూల్", "own fees": "ఫీజులు", "your number": "మీ నంబర్", "stays hidden": "కనిపించదు",
    "Anonymous · no name, phone or login": "పేరు, ఫోన్ నంబర్ అడగదు · పూర్తిగా గోప్యం",
}


def T(s):
    return TE.get(s, s) if LANG == "te" else s


def hand(s):
    """Handwriting font for s: Gurajada for Telugu text, Kalam otherwise."""
    return "hand" if any("\u0c00" <= ch <= "\u0c7f" for ch in s) else "kalam"


# Phone screen in design space (720x1280); 372/390 == 805/844.
SX0, SY0, SW, SH = 174, 300, 372, 805
K = SW / 390


# ---------- page ----------

def make_bg():
    w, h = W * S, H * S
    rng = np.random.default_rng(11)
    base = np.empty((h, w, 3), np.float32)
    base[:] = PAGE
    base -= rng.normal(0, 1.4, (h, w))[..., None]
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for y in range(64, H, 44):                     # faint notebook rules
        d.line([(0, y * S), (w, y * S)], fill=RULE, width=S)
    return img


# ---------- hand-drawn primitives ----------

def boil(t, seed=0):
    return int(t * 8) * 7919 + seed


def _resample(pts, step=7.0):
    out = [pts[0]]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        out += [(lerp(x0, x1, i / n), lerp(y0, y1, i / n)) for i in range(1, n + 1)]
    return out


def _cut(pts, k):
    if k >= 1:
        return pts
    d = [0.0]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d.append(d[-1] + math.hypot(x1 - x0, y1 - y0))
    lim = d[-1] * k
    out = [pts[0]]
    for i in range(1, len(pts)):
        if d[i] <= lim:
            out.append(pts[i])
        else:
            a = (lim - d[i - 1]) / max(1e-6, d[i] - d[i - 1])
            out.append((lerp(pts[i - 1][0], pts[i][0], a), lerp(pts[i - 1][1], pts[i][1], a)))
            break
    return out


def pen(c, pts, k=1.0, col=INK, w=3.0, seed=0, wob=1.3, passes=2):
    """A wobbly ink stroke through pts, drawn up to fraction k of its length."""
    if k <= 0 or len(pts) < 2:
        return
    base = _cut(_resample(pts), clamp(k))
    if len(base) < 2:
        return
    for ps in range(passes):
        r = random.Random(seed * 31 + ps)
        # smooth noise: random walk, so the line bends rather than fizzes
        ox = oy = 0.0
        q = []
        for x, y in base:
            ox = ox * 0.7 + r.gauss(0, wob)
            oy = oy * 0.7 + r.gauss(0, wob)
            q.append((x + ox, y + oy))
        c.line(q, col, w if ps == 0 else w * 0.55)


def ellipse_pts(x, y, rx, ry, turns=1.0, a0=-2.2, n=60):
    return [(x + rx * math.cos(a0 + 2 * math.pi * turns * i / n),
             y + ry * math.sin(a0 + 2 * math.pi * turns * i / n)) for i in range(n + 1)]


def pen_circle(c, x, y, rx, ry, k, t, col=RED, w=3.4, seed=1):
    """A quick pen loop around something, overshooting like a real one."""
    pen(c, ellipse_pts(x, y, rx, ry, 1.12), k, col, w, boil(t, seed), wob=1.0, passes=1)


def rrect_pts(x0, y0, x1, y1, r):
    pts = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        pts += [(cx + r * math.cos(math.radians(a + i * 15)), cy + r * math.sin(math.radians(a + i * 15)))
                for i in range(7)]
    return pts + [pts[0]]


def pen_box(c, x0, y0, x1, y1, k, t, col=INK, w=3.0, r=14, seed=2, fill=None):
    if k <= 0:
        return
    if fill is not None:
        c.rrect(x0, y0, x1, y1, r, fill, shadow=False)
    pen(c, rrect_pts(x0, y0, x1, y1, r), k, col, w, boil(t, seed))


def arrow(c, p0, p1, k, t, col=INK, w=3.0, bend=0.25, seed=3):
    if k <= 0:
        return
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2 - (y1 - y0) * bend, (y0 + y1) / 2 + (x1 - x0) * bend
    pts = [((1 - u) ** 2 * x0 + 2 * (1 - u) * u * mx + u * u * x1,
            (1 - u) ** 2 * y0 + 2 * (1 - u) * u * my + u * u * y1) for u in [i / 24 for i in range(25)]]
    pen(c, pts, k / 0.8 if k < 0.8 else 1, col, w, boil(t, seed))
    if k > 0.8:
        a = math.atan2(y1 - pts[-3][1], x1 - pts[-3][0])
        hk = (k - 0.8) / 0.2
        for s in (2.6, -2.6):
            pen(c, [(x1, y1), (x1 + 16 * hk * math.cos(a + s), y1 + 16 * hk * math.sin(a + s))], 1, col, w,
                boil(t, seed + 5), passes=1)


def write(c, x, y, s, size, k=1.0, col=INK, font=None, anchor="mm"):
    """Handwriting appears letter by letter."""
    if k <= 0:
        return
    s = T(s)
    if font is None:
        font = hand(s)
        if font == "hand":
            size *= 1.3
    n = max(1, int(round(len(s) * clamp(k))))
    # never cut a Telugu syllable in half: extend over vowel signs, and over
    # the consonant that follows a virama (conjuncts)
    while n < len(s) and (unicodedata.category(s[n]).startswith("M") or s[n - 1] == "\u0c4d"
                          or s[n] == "\u200c"):
        n += 1
    if anchor == "mm" and n < len(s):            # keep the line where it will end up
        full = c.text_w(s, size, font)
        c.text(x - full / 2, y, s[:n], size, col, font, anchor="lm")
    else:
        c.text(x, y, s[:n], size, col, font, anchor=anchor)


def title(c, s, t, size=46, y=190):
    k = seg(t, 0.0, 0.6)
    write(c, W / 2, y, s, size, k)
    s = T(s)
    tw = c.text_w(s, size * (1.3 if hand(s) == "hand" else 1), hand(s))
    pen(c, [(W / 2 - tw / 2, y + 34), (W / 2 + tw / 2, y + 30)], seg(t, 0.4, 0.9), RED, 3.2, boil(t, 9), passes=1)


def marker(c, x0, y0, x1, y1, k, col=YELLOW):
    """Highlighter swipe that multiplies over whatever is under it."""
    if k <= 0:
        return
    x1 = lerp(x0, x1, ease_out(clamp(k)))
    box = (int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S))
    if box[2] - box[0] < 2:
        return
    region = c.img.crop(box)
    c.img.paste(ImageChops.multiply(region, Image.new("RGB", region.size, col)), box[:2])


def bubble(c, x, y, w, h, s, k, t, size=30, tail=None, fill=(255, 255, 255), thought=False, seed=4,
           col=INK):
    """Speech (or thought) bubble centred at x, y that pops in, then is written into."""
    if k <= 0:
        return
    e = ease_back(clamp(k / 0.45))
    hw, hh = w / 2 * e, h / 2 * e
    if thought and tail:
        tx, ty = tail
        for i, r in enumerate((6, 10)):
            u = (i + 1) / 3
            c.circle(lerp(tx, x, u), lerp(ty, y + hh * 0.6, u), r * e, fill, shadow=False)
            pen(c, ellipse_pts(lerp(tx, x, u), lerp(ty, y + hh * 0.6, u), r * e, r * e), 1, INK, 2.2,
                boil(t, seed + i), passes=1)
    c.rrect(x - hw, y - hh, x + hw, y + hh, 26 * e, fill, shadow=False)
    if tail and not thought:
        tx, ty = tail
        bx = x + (12 if tx > x else -12)
        pts = [(bx - 14, y + hh - 4), (tx, ty), (bx + 14, y + hh - 4)]
        c.poly(pts, fill, shadow=False)
        pen(c, pts, 1, INK, 2.6, boil(t, seed + 7), passes=1)
    pen(c, rrect_pts(x - hw, y - hh, x + hw, y + hh, 26 * e), 1, INK, 2.8, boil(t, seed))
    if k > 0.45:
        lines = s.split("\n")
        for i, ln in enumerate(lines):
            write(c, x, y + (i - (len(lines) - 1) / 2) * size * 1.15, ln, size, (k - 0.45) / 0.45, col)


def parent(c, x, y, s, t, mood="worried", shirt=SHIRTS[0], hair="short", seed=0, arm=None, look=0.0):
    """Doodle parent, feet at (x, y). mood: worried | happy | think. arm: None | 'phone' | 'up' | 'head'."""
    b = boil(t, seed)
    hx, hy, hr = x, y - 200 * s, 34 * s
    # legs
    for side in (-1, 1):
        pen(c, [(x + side * 14 * s, y - 70 * s), (x + side * 18 * s, y)], 1, INK, 3.2, b + side)
    # body
    body = [(x - 34 * s, y - 158 * s), (x + 34 * s, y - 158 * s), (x + 40 * s, y - 66 * s), (x - 40 * s, y - 66 * s)]
    c.poly(body, shirt, shadow=False)
    pen(c, body + [body[0]], 1, INK, 3.0, b + 3)
    # arms
    lx, rx_, sy = x - 34 * s, x + 34 * s, y - 150 * s
    pen(c, [(lx, sy), (lx - 22 * s, sy + 50 * s), (lx - 14 * s, sy + 86 * s)], 1, INK, 3.0, b + 4)
    if arm == "phone":
        pen(c, [(rx_, sy), (rx_ + 20 * s, sy + 44 * s), (x + 8 * s, sy + 40 * s)], 1, INK, 3.0, b + 5)
        c.rrect(x - 6 * s, sy + 6 * s, x + 18 * s, sy + 48 * s, 4 * s, INK, shadow=False)
    elif arm == "up":
        pen(c, [(rx_, sy), (rx_ + 30 * s, sy - 40 * s), (rx_ + 40 * s, sy - 86 * s)], 1, INK, 3.0, b + 5)
    elif arm == "head":
        pen(c, [(rx_, sy), (rx_ + 30 * s, sy - 50 * s), (hx + 24 * s, hy - 24 * s)], 1, INK, 3.0, b + 5)
    else:
        pen(c, [(rx_, sy), (rx_ + 22 * s, sy + 50 * s), (rx_ + 14 * s, sy + 86 * s)], 1, INK, 3.0, b + 5)
    # head
    if hair == "long":
        c.rrect(hx - hr * 1.12, hy - hr * 1.05, hx + hr * 1.12, hy + hr * 1.25, hr, INK, shadow=False)
    c.circle(hx, hy, hr, SKIN, shadow=False)
    pen(c, ellipse_pts(hx, hy, hr, hr), 1, INK, 3.0, b + 6, wob=0.8)
    if hair == "short":
        pen(c, ellipse_pts(hx, hy - 4 * s, hr * 0.98, hr * 0.9, 0.5, a0=math.pi * 1.0, n=20), 1, INK, 7 * s, b + 7)
    elif hair == "long":
        pen(c, ellipse_pts(hx, hy - 6 * s, hr * 0.98, hr * 0.85, 0.5, a0=math.pi * 1.0, n=20), 1, INK, 6 * s, b + 7)
    # face
    ex = 12 * s
    lk = look * 4 * s
    blink = (int(t * 10 + seed) % 37) == 0
    for sx in (-1, 1):
        if blink:
            c.line([(hx + sx * ex - 4 * s, hy - 4 * s), (hx + sx * ex + 4 * s, hy - 4 * s)], INK, 2.2)
        else:
            c.circle(hx + sx * ex + lk, hy - 4 * s, 3.4 * s, INK, shadow=False)
    if mood == "worried":
        for sx in (-1, 1):
            c.line([(hx + sx * (ex - 7 * s), hy - 15 * s), (hx + sx * (ex + 7 * s), hy - 20 * s)], INK, 2.2)
        pen(c, [(hx - 11 * s, hy + 15 * s), (hx - 4 * s, hy + 11 * s), (hx + 4 * s, hy + 15 * s), (hx + 11 * s, hy + 11 * s)],
            1, INK, 2.4, b + 8, wob=0.4, passes=1)
        dy = (t * 40 + seed * 13) % 26                       # sweat drop sliding down
        c.circle(hx + hr + 6 * s, hy - 16 * s + dy * s, 5 * s, (110, 170, 240), shadow=False)
    elif mood == "happy":
        pen(c, ellipse_pts(hx, hy + 6 * s, 12 * s, 9 * s, 0.5, a0=0.15, n=16), 1, INK, 2.6, b + 8, wob=0.3,
            passes=1)
    else:
        c.line([(hx - 8 * s, hy + 14 * s), (hx + 8 * s, hy + 13 * s)], INK, 2.4)


def ground(c, y, t, x0=40, x1=680):
    pen(c, [(x0, y), (x1, y)], 1, (190, 186, 178), 2.4, boil(t, 21), passes=1)


# ---------- the real screens ----------

_shot, _full, _mask, _boxes, _anchors = {}, {}, None, None, None


def _json(name):
    with open(os.path.join(SHOTS, name)) as f:
        return json.load(f)


def boxes(key):
    global _boxes
    _boxes = _boxes or _json("boxes.json")
    return _boxes[key]


def anchor(name):
    global _anchors
    _anchors = _anchors or _json("anchors.json")
    return _anchors[name]


def shot(key):
    if key not in _shot:
        im = Image.open(os.path.join(SHOTS, key + ".png")).convert("RGB")
        _shot[key] = im.resize((SW * S, SH * S), Image.LANCZOS)
    return _shot[key]


def full(name):
    if name not in _full:
        im = Image.open(os.path.join(SHOTS, name + ".png")).convert("RGB")
        _full[name] = im.resize((SW * S, int(im.height * SW * S / im.width)), Image.LANCZOS)
    return _full[name]


def mask():
    global _mask
    if _mask is None:
        _mask = Image.new("L", (SW * S, SH * S), 0)
        ImageDraw.Draw(_mask).rounded_rectangle([0, 0, SW * S - 1, SH * S - 1], 30 * S, fill=255)
    return _mask


def phone(c, img, t, dy=0.0, seed=0):
    """Real screen in a doodled phone."""
    x0, y0, x1, y1 = SX0 - 14, SY0 - 14 + dy, SX0 + SW + 14, SY0 + SH + 14 + dy
    c.rrect(x0, y0, x1, y1, 44, (255, 255, 255), shadow=False)
    c.img.paste(img, (int(SX0 * S), int((SY0 + dy) * S)), mask())
    pen(c, rrect_pts(x0, y0, x1, y1, 44), 1, INK, 3.4, boil(t, seed + 40))
    pen(c, rrect_pts(x0 + 5, y0 + 5, x1 - 5, y1 - 5, 40), 1, INK, 1.6, boil(t, seed + 41), passes=1)
    c.rrect(W / 2 - 30, SY0 + 6 + dy, W / 2 + 30, SY0 + 22 + dy, 8, INK, shadow=False)


def screen(key, prev=None, k=1.0):
    img = shot(key)
    if prev and k < 1:
        img = Image.blend(shot(prev), img, ease_in_out(k))
    return img


def scrolled(name, y_css):
    img = full(name)
    top = int(clamp(y_css * K * S, 0, img.height - SH * S))
    return img.crop((0, top, SW * S, top + SH * S)), top / (K * S)


def at(xc, yc, scroll=0.0, dy=0.0):
    """CSS px on the captured page -> design px on the canvas."""
    return SX0 + xc * K, SY0 + dy + (yc - scroll) * K


def box_design(key, i):
    b = boxes(key)[i]
    x0, y0 = at(b["x"], b["y"])
    return x0, y0, x0 + b["w"] * K, y0 + b["h"] * K


def circle_box(c, key, i, k, t, pad=12, seed=1):
    x0, y0, x1, y1 = box_design(key, i)
    pen_circle(c, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + pad, (y1 - y0) / 2 + pad * 0.9, k, t, seed=seed)


def mark_box(c, key, i, k):
    x0, y0, x1, y1 = box_design(key, i)
    marker(c, x0 - 4, y0 - 2, x1 + 4, y1 + 2, k)


def scroll_path(p, stops):
    """stops: [(p, y_css)] -> eased scroll position."""
    if p <= stops[0][0]:
        return stops[0][1]
    for (pa, ya), (pb, yb) in zip(stops, stops[1:]):
        if p <= pb:
            return lerp(ya, yb, ease_in_out(seg(p, pa, pb)))
    return stops[-1][1]


# ---------- scenes ----------

def worry(c, t, dur, p):
    ground(c, 1010, t)
    parent(c, 260, 1010, 1.25, t, "worried", SHIRTS[1], "long", seed=1, arm="head", look=0.5)
    parent(c, 470, 1010, 1.35, t, "worried", SHIRTS[0], "short", seed=2, look=-0.5)
    thoughts = [(190, 330, 280, 100, "Fee up again?!", 0.10, (245, 690)),
                (530, 330, 280, 110, "Is ₹2 lakh\nnormal?", 0.30, (480, 665)),
                (360, 520, 300, 110, "Which school\nnear us?", 0.50, (365, 690))]
    for x, y, w, h, s, a, tail in thoughts:
        bubble(c, x, y, w, h, s, seg(p, a, a + 0.22), t, 32, tail, thought=True, seed=int(a * 100))


def guessing(c, t, dur, p):
    # A doodled WhatsApp chat
    x0, y0, x1, y1 = 150, 250, 570, 1000
    c.rrect(x0, y0, x1, y1, 40, (255, 255, 255), shadow=False)
    c.rrect(x0 + 10, y0 + 10, x1 - 10, y0 + 90, 30, (7, 94, 84), shadow=False)
    pen(c, rrect_pts(x0, y0, x1, y1, 40), 1, INK, 3.4, boil(t, 50))
    write(c, x0 + 40, y0 + 50, "Class 3B Parents", 30, 1, (255, 255, 255), anchor="lm")
    msgs = [(False, "Anyone know the\nClass 4 fee?", 0.05),
            (True, "My friend pays\n3 lakh, I think", 0.22),
            (False, "Ours went up\n15%?? Normal?", 0.40),
            (True, "No idea...", 0.58)]
    y = y0 + 170
    for right, s, a in msgs:
        k = seg(p, a, a + 0.16)
        lines = s.count("\n") + 1
        h = 40 + lines * 34
        x = x1 - 150 if right else x0 + 150
        bubble(c, x, y + h / 2, 250, h, s, k, t, 28, (x + (100 if right else -100), y + h + 10),
               fill=WA_GREEN if right else WA_GREY, seed=int(a * 100) + 7)
        y += h + 30
    k = ease_back(seg(p, 0.7, 0.8))
    if k > 0:
        c.text(600, 300 + math.sin(t * 4) * 6, "?", 110 * k, RED, "kalam")
        c.text(110, 420 + math.sin(t * 4 + 1) * 6, "?", 80 * k, RED, "kalam")


def intro(c, t, dur, p):
    title(c, "firstbell.page", t)
    dy = lerp(980, 0, ease_out(seg(t, 0.2, 1.0)))
    phone(c, shot("01_home"), t, dy)
    if dy == 0:
        # the headline: "What Hyderabad parents actually pay for school"
        x0, y0 = at(12, 92)
        x1, y1 = at(260, 168)
        marker(c, x0, y0, x1, y0 + (y1 - y0) / 2 - 2, seg(p, 0.35, 0.5))
        marker(c, x0, y0 + (y1 - y0) / 2 + 2, x1 - 40, y1, seg(p, 0.5, 0.62))
        circle_box(c, "01_home", 0, seg(p, 0.72, 0.9), t, pad=10)


def fill_one(c, t, dur, p):
    title(c, "3 minutes", t)
    segs = [("02_form_start", 0.0), ("03_school_search", 0.30), ("05_year_class_board", 0.58)]
    cur = max(i for i, (_, a) in enumerate(segs) if p >= a)
    key, a = segs[cur]
    phone(c, screen(key, segs[cur - 1][0] if cur else None, seg(t, a * dur, a * dur + 0.3)), t)
    if key == "02_form_start":
        circle_box(c, key, 0, seg(p, 0.08, 0.24), t)
    elif key == "03_school_search":
        circle_box(c, key, 1, seg(p, 0.36, 0.52), t)
    else:
        circle_box(c, key, 1, seg(p, 0.64, 0.78), t, seed=3)
        circle_box(c, key, 2, seg(p, 0.80, 0.94), t, pad=16, seed=4)


def fill_two(c, t, dur, p):
    title(c, "Rough is fine", t)
    segs = [("07_fee_amount", 0.0), ("08_fee_sure", 0.38), ("09_review", 0.68)]
    cur = max(i for i, (_, a) in enumerate(segs) if p >= a)
    key, a = segs[cur]
    phone(c, screen(key, segs[cur - 1][0] if cur else None, seg(t, a * dur, a * dur + 0.3)), t)
    if key == "07_fee_amount":
        circle_box(c, key, 0, seg(p, 0.06, 0.22), t)
    elif key == "08_fee_sure":
        circle_box(c, key, 0, seg(p, 0.44, 0.58), t, pad=14)
    else:
        circle_box(c, key, 0, seg(p, 0.76, 0.92), t)


def result(c, t, dur, p):
    title(c, "Where do you stand?", t)
    phone(c, screen("10_thanks", "09_review", seg(t, 0, 0.3)), t)
    mark_box(c, "10_thanks", 0, seg(p, 0.30, 0.48))
    x0, y0 = at(40, 212)
    x1, y1 = at(354, 270)
    pen_circle(c, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + 8, (y1 - y0) / 2 + 10, seg(p, 0.55, 0.72), t,
               col=TEAL, seed=6)
    write(c, 84, 600, "you vs.", 26, seg(p, 0.72, 0.8), RED)
    write(c, 84, 630, "your class", 26, seg(p, 0.76, 0.86), RED)
    arrow(c, (90, 660), (178, 560), seg(p, 0.84, 0.96), t, RED, bend=0.3)


def compare(c, t, dur, p):
    title(c, "Compare schools", t)
    stops = [(0.0, 0.0), (0.22, 0.0), (0.48, anchor("sch_chirec") - 40), (0.70, anchor("sch_chirec") - 40),
             (0.86, anchor("sch_report") - 420)]
    y = scroll_path(p, stops)
    img, y = scrolled("full_schools", y)
    phone(c, img, t)
    # the search box with "kondapur"
    if p < 0.22:
        _, sy0 = at(14, anchor("sch_search"), y)
        pen_circle(c, SX0 + 195 * K, sy0 + 25 * K, 196 * K, 36 * K, seg(p, 0.04, 0.16), t)
    a = anchor("sch_chirec")
    if 0.48 <= p < 0.70:
        x0, y0 = at(14, a - 4, y)
        marker(c, x0, y0, x0 + 186 * K, y0 + 30 * K, seg(p, 0.50, 0.58))
        # bracket the published fee list
        bx, by0 = at(110, a + 80, y)
        _, by1 = at(110, a + 640, y)
        pen(c, [(bx - 6, by0), (bx - 16, by0 + 8), (bx - 16, by1 - 8), (bx - 6, by1)], seg(p, 0.58, 0.68), RED, 3,
            boil(t, 12))
        write(c, 92, (by0 + by1) / 2, "school's", 22, seg(p, 0.62, 0.7), RED)
        write(c, 92, (by0 + by1) / 2 + 26, "own fees", 22, seg(p, 0.64, 0.72), RED)
    if p > 0.86:
        r = anchor("sch_report")
        x0, y0 = at(10, r - 6, y)
        marker(c, x0, y0, x0 + 360 * K, y0 + 64 * K, seg(p, 0.88, 0.96))


def more_info(c, t, dur, p):
    title(c, "More than the fee", t)
    b, n, bus = anchor("res_beyond"), anchor("res_9in10"), anchor("res_bus")
    stops = [(0.0, b - 60), (0.30, b - 60), (0.42, n - 260), (0.62, n - 260), (0.74, bus - 330)]
    y = scroll_path(p, stops)
    img, y = scrolled("full_results_open", y)
    phone(c, img, t)
    if p < 0.38:
        x0, y0 = at(12, b - 4, y)
        marker(c, x0, y0, x0 + 150 * K, y0 + 34 * K, seg(p, 0.04, 0.12))
        # the bus and books tiles
        bx0, by0 = at(16, b + 70, y)
        bx1, by1 = at(374, b + 250, y)
        pen_circle(c, (bx0 + bx1) / 2, (by0 + by1) / 2, (bx1 - bx0) / 2 + 6, (by1 - by0) / 2 + 12,
                   seg(p, 0.14, 0.3), t)
    elif p < 0.70:
        x0, y0 = at(10, n - 18, y)
        pen_circle(c, x0 + 186 * K, y0 + 40 * K, 196 * K, 50 * K, seg(p, 0.46, 0.62), t, col=RED)
    else:
        x0, y0 = at(178, bus - 50, y)
        x1, y1 = at(372, bus + 80, y)
        pen_circle(c, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + 10, (y1 - y0) / 2 + 8, seg(p, 0.80, 0.95), t)


def bell(c, x, y, s, t, k):
    """Ringing doodle bell."""
    if k <= 0:
        return
    s *= ease_back(k)
    sw = math.sin(t * 14) * 0.18 * (0.5 + 0.5 * math.sin(t * 2))
    pts = [(-28, 20), (-24, -6), (-16, -26), (0, -34), (16, -26), (24, -6), (28, 20), (-28, 20)]
    ca, sa = math.cos(sw), math.sin(sw)
    rot = [(x + (px * ca - (py + 34) * sa) * s, y + (px * sa + (py + 34) * ca - 34) * s) for px, py in pts]
    c.poly(rot, YELLOW, shadow=False)
    pen(c, rot, 1, INK, 3, boil(t, 30))
    c.circle(x + math.sin(sw) * -24 * s, y + 26 * s, 6 * s, INK, shadow=False)
    for side in (-1, 1):
        for r in (44, 58):
            a0 = -0.5 if side > 0 else math.pi - 0.5
            pen(c, ellipse_pts(x, y, r * s, r * s, 0.08, a0=a0 + (0.9 if side < 0 else 0), n=6), 1, INK, 2.4,
                boil(t, 31 + r), passes=1)


def channel(c, t, dur, p):
    title(c, "WhatsApp updates", t)
    phone(c, shot("11_thanks_channel"), t)
    circle_box(c, "11_thanks_channel", 0, seg(p, 0.15, 0.32), t, pad=10)
    bell(c, 625, 360, 1.0, t, seg(p, 0.32, 0.42))
    k = seg(p, 0.45, 0.62)
    if k > 0:
        arrow(c, (622, 440), (560, 760), k, t, RED, bend=0.25)
    write(c, 92, 470, "your number", 22, seg(p, 0.66, 0.76), TEAL)
    write(c, 92, 496, "stays hidden", 22, seg(p, 0.7, 0.8), TEAL)


def socialize(c, t, dur, p):
    title(c, "Share with your class", t)
    # one parent sends to the class group
    ground(c, 640, t, 60, 330)
    parent(c, 160, 640, 0.95, t, "happy", SHIRTS[2], "long", seed=5, arm="phone")
    k = seg(p, 0.05, 0.2)
    if k > 0:
        x0, y0, x1, y1 = 290, 330, 660, 400
        c.rrect(x0, y0, x0 + (x1 - x0) * ease_out(k), y1, 14, TEAL, shadow=False)
        if k > 0.6:
            write(c, (x0 + x1) / 2, (y0 + y1) / 2, "Send to your class group", 28, (k - 0.6) / 0.4, (255, 255, 255))
        pen(c, rrect_pts(x0, y0, x1, y1, 14), k, INK, 2.6, boil(t, 60))
    arrow(c, (470, 410), (470, 520), seg(p, 0.2, 0.3), t, INK, bend=0.0)
    bubble(c, 520, 580, 300, 90, "Our class needs\n3 more answers!", seg(p, 0.26, 0.4), t, 24,
           (430, 640), fill=WA_GREEN, seed=61)
    # parents join, one by one
    ground(c, 1080, t)
    xs = [110, 235, 360, 485, 610]
    for i, x in enumerate(xs):
        a = 0.40 + i * 0.07
        kk = seg(p, a, a + 0.06)
        if kk <= 0:
            pen(c, ellipse_pts(x, 1080 - 128, 22, 22), 1, (205, 200, 192), 2, boil(t, 70 + i), passes=1)
            continue
        parent(c, x, 1080, 0.62 * ease_back(kk), t, "happy", SHIRTS[i % 5], "long" if i % 2 else "short",
               seed=10 + i)
        write(c, x, 1112, str(i + 1), 26, 1, SOFT)
    k3 = seg(p, 0.56, 0.66)
    if k3 > 0:
        pen_box(c, 60, 740, 420, 820, k3, t, TEAL, 3, seed=80)
        write(c, 240, 780, "3 parents: class shows", 28, k3, TEAL)
        engine.check(c, 395, 760, 30, TEAL, k3)
    k5 = seg(p, 0.76, 0.86)
    if k5 > 0:
        pen_box(c, 300, 840, 680, 920, k5, t, RED, 3, seed=81)
        write(c, 490, 880, "5 parents: typical fee", 28, k5, RED)


def checklist(c, t, dur, p):
    title(c, "Your 4 steps", t)
    items = ["Fill it once (3 min)", "Share in your class group", "Ask 2 parents to add theirs",
             "Follow the WhatsApp channel"]
    pen_box(c, 80, 290, 640, 920, seg(t, 0, 0.6), t, INK, 3, r=18, seed=90, fill=(255, 255, 255))
    for i, s in enumerate(items):
        y = 380 + i * 140
        a = 0.08 + i * 0.2
        pen_box(c, 130, y - 28, 186, y + 28, seg(p, a, a + 0.05), t, INK, 3, r=8, seed=91 + i)
        write(c, 210, y, s, 31, seg(p, a + 0.02, a + 0.12), anchor="lm")
        engine.check(c, 160, y - 4, 52, TEAL, seg(p, a + 0.12, a + 0.18))
    parent(c, 600, 1120, 0.72, t, "happy", SHIRTS[3], "short", seed=7, arm="up")


def cta(c, t, dur, p):
    bars = [(4, 28, 12), (12, 20, 20), (20, 10, 30), (28, 20, 20), (36, 28, 12)]
    sc, ox, oy = 6.5, W / 2 - 24 * 6.5, 260
    for i, (x, y, h) in enumerate(bars):
        k = ease_back(seg(p, 0.02 + i * 0.05, 0.14 + i * 0.05))
        if k <= 0:
            continue
        hh = h * sc * k
        y1 = oy + 40 * sc
        x0 = ox + x * sc
        c.rrect(x0, y1 - hh, x0 + 6 * sc, y1, 6, TEAL if i == 2 else BLUE, shadow=False)
        pen(c, rrect_pts(x0, y1 - hh, x0 + 6 * sc, y1, 6), 1, INK, 2.6, boil(t, 100 + i))
    write(c, W / 2, 610, "FirstBell", 92, seg(p, 0.28, 0.42))
    k = seg(p, 0.42, 0.52)
    if k > 0:
        tw = c.text_w("firstbell.page", 54, "kalam")
        marker(c, W / 2 - tw / 2 - 10, 680, W / 2 + tw / 2 + 10, 744, k)
        write(c, W / 2, 712, "firstbell.page", 54, 1)
    write(c, W / 2, 790, "Anonymous · no name, phone or login", 28, seg(p, 0.52, 0.64), SOFT)
    ground(c, 1100, t)
    for i, (x, sh, hair) in enumerate([(200, SHIRTS[1], "long"), (360, SHIRTS[0], "short"), (520, SHIRTS[2], "long")]):
        k = seg(p, 0.6 + i * 0.05, 0.68 + i * 0.05)
        if k > 0:
            parent(c, x, 1100, 0.8 * ease_back(k), t, "happy", sh, hair, seed=20 + i, arm="up" if i == 1 else None)


SCENES = {f.__name__: f for f in [worry, guessing, intro, fill_one, fill_two, result, compare, more_info,
                                  channel, socialize, checklist, cta]}
