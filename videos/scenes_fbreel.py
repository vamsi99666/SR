"""FirstBell Instagram reel, 20-30 s, Telugu (scripts/firstbell_reel_te.json).

Everything sits between y=120 and y=1100 of the 720x1280 design space:
Instagram lays its caption, username and buttons over the bottom ~15% and
the right edge, so nothing that matters goes there.
"""
import math

from PIL import Image, ImageDraw

import engine
import scenes_fbdoodle as d
import scenes_fbdoodle_te as te
from engine import S
from scenes_fbdoodle import (W, INK, SOFT, TEAL, RED, YELLOW, SHIRTS, WA_GREEN, seg, ease_out, ease_back,
                             ease_in_out, lerp, clamp, boil, pen, rrect_pts, write, title, bubble, parent,
                             ground, marker)

d.LANG = "te"
make_bg = d.make_bg
GROUND = 960


def r_hook(c, t, dur, p):
    title(c, "మీకూ ఈ ప్రశ్నలు ఉన్నాయా?", t, size=42, y=150)
    parent(c, 360, GROUND, 0.95, t, "worried", SHIRTS[0], "short", seed=3, look=math.sin(t * 2))
    ground(c, GROUND, t)
    qs = ["ఫీజు\nఎంత?", "బస్సులో\nఎంతసేపు?", "సెక్యూరిటీ\nఎలా ఉంది?", "హోంవర్క్\nఎంతసేపు?",
          "భోజనం\nఎలా ఉంది?", "టీచర్లు\nఎలా?"]
    pos = [(170, 300), (550, 300), (170, 500), (550, 500), (170, 700), (550, 700)]
    for i, ((x, y), q) in enumerate(zip(pos, qs)):
        a = 0.02 + i * 0.12
        bubble(c, x, y, 250, 112, q, seg(p, a, a + 0.12), t, 28, (360 + (x - 360) * 0.3, 780),
               thought=True, seed=900 + i)


def r_parents(c, t, dur, p):
    title(c, "మనలాంటి తల్లిదండ్రులే", t, size=44, y=150)
    ground(c, GROUND, t)
    words = ["ఫీజు", "బస్సు", "సేఫ్టీ", "హోంవర్క్", "భోజనం"]
    xs = [100, 230, 360, 490, 620]
    for i, (x, w) in enumerate(zip(xs, words)):
        a = 0.02 + i * 0.1
        k = seg(p, a, a + 0.1)
        if k <= 0:
            continue
        parent(c, x, GROUND, 0.75 * ease_back(k), t, "happy", SHIRTS[i % 5], "long" if i % 2 else "short",
               seed=30 + i, arm="up" if i == 2 else None)
        y = 520 if i % 2 else 380
        bubble(c, x, y, 150, 80, w, seg(p, a + 0.08, a + 0.22), t, 28, (x + 14, y + 74), fill=WA_GREEN, seed=920 + i)


# The fast montage: a smaller phone, flicking through real screens.
PW, PH = 300, 650                 # phone screen size on the canvas
PX0, PY0 = W / 2 - PW / 2, 280
_shots = {}


def _crop(name, y_css, bar):
    key = (name, y_css, bar)
    if key not in _shots:
        full = te._full(name)                 # already at the big phone's scale
        top = int(clamp(y_css * d.K * S, 0, full.height - d.SH * S))
        im = full.crop((0, top, d.SW * S, top + d.SH * S)).copy()
        if bar:
            b = te._bar(name)
            im.paste(b, (0, d.SH * S - b.height))
        _shots[key] = im.resize((int(PW * S), int(PH * S)), Image.LANCZOS)
    return _shots[key]


_m = None


def _mask():
    global _m
    if _m is None:
        _m = Image.new("L", (int(PW * S), int(PH * S)), 0)
        ImageDraw.Draw(_m).rounded_rectangle([0, 0, int(PW * S) - 1, int(PH * S) - 1], 26 * S, fill=255)
    return _m


def _y(name, needle, lead=60):
    return max(0, te._find(name, needle)["y"] - lead)


MONTAGE = [
    ("2/4 · ఖర్చులు", "s2_costs", "pay in total", True),
    ("3/4 · బస్సు టైమింగ్స్", "s3_getting_there", "pick your child up", True),
    ("4/4 · హోంవర్క్", "s4_page", "homework", True),
    ("4/4 · సేఫ్టీ", "s4_page", "for safety", True),
    ("మీ ఖర్చు vs ఇతరులు", "s10_thanks", "You and other parents", False),
]


def r_montage(c, t, dur, p):
    n = len(MONTAGE)
    i = min(n - 1, int(p * n))
    local = p * n - i
    lab, name, needle, bar = MONTAGE[i]
    title(c, lab, (local * dur / n), size=42, y=150)
    x0, y0, x1, y1 = PX0 - 12, PY0 - 12, PX0 + PW + 12, PY0 + PH + 12
    c.rrect(x0, y0, x1, y1, 38, (255, 255, 255), shadow=False)
    cur = _crop(name, _y(name, needle), bar)
    if i and local < 0.18:                     # quick slide in from the right
        prev = MONTAGE[i - 1]
        old = _crop(prev[1], _y(prev[1], prev[2]), prev[3])
        k = ease_in_out(local / 0.18)
        frame = Image.new("RGB", cur.size, (255, 255, 255))
        off = int(cur.width * k)
        frame.paste(old.crop((off, 0, cur.width, cur.height)), (0, 0))
        frame.paste(cur.crop((0, 0, off, cur.height)), (cur.width - off, 0))
        cur = frame
    c.img.paste(cur, (int(PX0 * S), int(PY0 * S)), _mask())
    pen(c, rrect_pts(x0, y0, x1, y1, 38), 1, INK, 3.4, boil(t, 960))
    c.rrect(W / 2 - 26, PY0 + 6, W / 2 + 26, PY0 + 20, 7, INK, shadow=False)
    # highlight the named question on the current screen
    k = seg(local, 0.3, 0.55)
    if k > 0:
        hy = PY0 + 60 * PH / 844 - 6
        marker(c, PX0 + 8, hy, PX0 + 8 + PW * 0.8 * k, hy + 26, 1)


def r_together(c, t, dur, p):
    title(c, "మనకోసం · మీకోసం", t, size=48, y=150)
    k = seg(p, 0.1, 0.35)
    if k > 0:
        pts = [(110, 560), (110, 470), (170, 470), (170, 420), (230, 420), (230, 500), (300, 500), (300, 380),
               (330, 350), (360, 330), (390, 350), (420, 380), (420, 500), (480, 500), (480, 440), (550, 440),
               (550, 490), (610, 490), (610, 560)]
        pen(c, pts, k, SOFT, 3, boil(t, 970))
        for mx in (318, 402):
            pen(c, [(mx, 380), (mx, 290)], k, SOFT, 4, boil(t, 971 + mx), passes=1)
            c.circle(mx, 282, 8 * k, SOFT, shadow=False)
    write(c, 360, 640, "మనమే కట్టుకుంటున్న ప్లాట్‌ఫామ్", 34, seg(p, 0.25, 0.45))
    write(c, 360, 700, "పేరు అడగదు · పూర్తిగా గోప్యం", 30, seg(p, 0.45, 0.62), TEAL)
    ground(c, GROUND, t)
    for i in range(7):
        a = 0.05 + i * 0.06
        kk = seg(p, a, a + 0.08)
        if kk > 0:
            parent(c, 80 + i * 93, GROUND - (i % 2) * 8, 0.55 * ease_back(kk), t, "happy", SHIRTS[i % 5],
                   "long" if i % 2 else "short", seed=50 + i, arm="up" if i in (1, 5) else None)


def r_cta(c, t, dur, p):
    bars = [(4, 28, 12), (12, 20, 20), (20, 10, 30), (28, 20, 20), (36, 28, 12)]
    sc, ox, oy = 6.0, W / 2 - 24 * 6.0, 220
    for i, (x, y, h) in enumerate(bars):
        k = ease_back(seg(p, 0.02 + i * 0.05, 0.14 + i * 0.05))
        if k <= 0:
            continue
        hh = h * sc * k
        y1 = oy + 40 * sc
        x0 = ox + x * sc
        c.rrect(x0, y1 - hh, x0 + 6 * sc, y1, 6, TEAL if i == 2 else d.BLUE, shadow=False)
        pen(c, rrect_pts(x0, y1 - hh, x0 + 6 * sc, y1, 6), 1, INK, 2.6, boil(t, 980 + i))
    write(c, W / 2, 540, "FirstBell", 88, seg(p, 0.25, 0.4))
    k = seg(p, 0.4, 0.5)
    if k > 0:
        tw = c.text_w("firstbell.page", 56, "kalam")
        marker(c, W / 2 - tw / 2 - 12, 606, W / 2 + tw / 2 + 12, 672, k)
        write(c, W / 2, 640, "firstbell.page", 56, 1)
    write(c, W / 2, 730, "మీ సమాధానం · ఇంకొకరికి సహాయం", 32, seg(p, 0.5, 0.65))
    write(c, W / 2, 790, "3 నిమిషాలు · పేరు అడగదు", 28, seg(p, 0.6, 0.72), SOFT)
    ground(c, GROUND, t)
    for i, (x, sh, hair) in enumerate([(220, SHIRTS[1], "long"), (360, SHIRTS[0], "short"), (500, SHIRTS[2], "long")]):
        kk = seg(p, 0.55 + i * 0.05, 0.63 + i * 0.05)
        if kk > 0:
            parent(c, x, GROUND, 0.65 * ease_back(kk), t, "happy", sh, hair, seed=60 + i, arm="up" if i == 1 else None)


SCENES = {f.__name__: f for f in [r_hook, r_parents, r_montage, r_together, r_cta]}
