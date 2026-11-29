"""FirstBell ad, ~45 s. Telugu (scripts/firstbell_ad_te.json); English cut via scenes_fbad_en.py.

Doodle + real app screens in FirstBell's own palette (teal, periwinkle,
peach, pale blue). Big hand-lettered keywords carry the story with the sound
off. Everything sits between y=110 and y=1100: Instagram covers the bottom.
"""
import math

from PIL import Image, ImageDraw

import engine
import scenes_fbdoodle as d
import scenes_fbdoodle_te as te
import scenes_fbreel as rl
from engine import S
from scenes_fbdoodle import (W, INK, SOFT, RED, YELLOW, seg, ease_out, ease_back, ease_in_out, lerp, clamp, boil,
                             pen, pen_box, pen_circle, rrect_pts, ellipse_pts, arrow, write, bubble, parent,
                             ground, marker)

d.LANG = "te"
make_bg = d.make_bg

# On-screen words for the English cut (scenes_fbad_en.py sets d.LANG = "en").
EN = {'ఫీజు రసీదు': 'Fee receipt',
      'ట్యూషన్': 'Tuition',
      'బస్సు': 'Bus',
      'పుస్తకాలు': 'Books',
      'భోజనం': 'Meals',
      'ప్రాజెక్టులు': 'Projects',
      'మొత్తం': 'Total',
      'పోల్చండి': 'Compare',
      'హైదరాబాద్': 'Across',
      'అంతటా': 'Hyderabad',
      'హోంవర్క్': 'Homework',
      'సెక్యూరిటీ': 'Safety',
      'ఆటలు': 'Sports',
      'సౌకర్యాలు': 'Facilities',
      'ఫీజు ఒక్కటే కాదు': 'Not just fees',
      'ఎంచుకోండి': 'Choose',
      'మీ': 'Your',
      'నిర్ణయం': 'choice',
      'చేతిలో': 'call',
      'ఈ సమాధానాలు': 'Where do these',
      'ఎక్కడి నుండి?': 'answers come from?',
      'మనలాంటి తల్లిదండ్రులే!': 'Parents like us!',
      'మీ ఒక్క సమాధానం': 'Your one answer',
      'ఎంత మంది చెప్తే, అంత స్పష్టం': 'The more who share, the clearer it gets',
      'పూర్తిగా గోప్యం': 'Fully private',
      'పేరు': 'Name',
      'నంబర్': 'Number',
      'తల్లిదండ్రుల కోసం,': 'For parents,',
      'తల్లిదండ్రులే': 'by parents',
      'మార్పు కోసం, మొదటి బెల్': 'The first bell for change',
      'మనమే మోగిద్దాం': "Let's ring it together"}


def L(s):
    return EN.get(s, s) if d.LANG == "en" else s

TEAL = (0, 120, 108)
TEAL_D = (0, 136, 122)
PERI = (119, 166, 247)
PEACH = (255, 186, 150)
PALE = (221, 233, 255)
BRAND = [PERI, PEACH, (120, 196, 180), (255, 214, 120), (186, 170, 240)]
GROUND = 960


def big(c, s, t, y=170, size=64, col=INK, under=TEAL, a=0.0, b=0.5):
    """Hand-lettered keyword with a brush underline."""
    k = seg(t, a, b)
    if k <= 0:
        return
    write(c, W / 2, y, s, size, k, col)
    tw = c.text_w(s, size * 1.3, "hand")
    pen(c, [(W / 2 - tw / 2, y + size * 0.62), (W / 2 + tw / 2, y + size * 0.55)], seg(t, b - 0.1, b + 0.35),
        under, 6, boil(t, 3), passes=1)


def bell(c, x, y, s, t, ring=1.0):
    """Doodled school bell; ring 0..1 sets how hard it swings."""
    sw = math.sin(t * 16) * 0.28 * ring
    ca, sa = math.cos(sw), math.sin(sw)

    def R(px, py):
        return x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s
    body = [R(-34, 46), R(-30, 10), R(-22, -16), R(0, -26), R(22, -16), R(30, 10), R(34, 46), R(-34, 46)]
    c.poly(body, YELLOW, shadow=False)
    pen(c, body, 1, INK, 3.2, boil(t, 31))
    c.rrect(*R(-40, 44), *R(40, 54), 4 * s, YELLOW, shadow=False)
    pen(c, [R(-42, 50), R(42, 50)], 1, INK, 3, boil(t, 32), passes=1)
    c.circle(*R(-sw * 60, 58), 7 * s, INK, shadow=False)
    pen(c, [R(0, -26), R(0, -40)], 1, INK, 4, boil(t, 33), passes=1)
    if ring > 0.2:
        for side in (-1, 1):
            for r in (62, 80):
                a0 = -0.6 if side > 0 else math.pi - 0.3
                pen(c, ellipse_pts(x, y + 10 * s, r * s, r * s, 0.07, a0=a0, n=6), 1, INK, 2.4,
                    boil(t, 40 + r + side), passes=1)


# ---------- scenes ----------

def a_hook(c, t, dur, p):
    # the receipt
    k = ease_out(seg(t, 0.0, 0.5))
    x0, y0, x1, y1 = 150, 150 + (1 - k) * -400, 570, 640 + (1 - k) * -400
    c.rrect(x0, y0, x1, y1, 8, (255, 255, 255), shadow=False)
    zig = [(x0 + i * 21, y1 + (8 if i % 2 else 0)) for i in range(21)]
    pen(c, [(x0, y0), (x1, y0), (x1, y1)] + zig[::-1] + [(x0, y0)], 1, INK, 3, boil(t, 101))
    write(c, 360, y0 + 55, L("ఫీజు రసీదు"), 34, seg(t, 0.3, 0.8), TEAL)
    rows = [L("ట్యూషన్"), L("బస్సు"), L("పుస్తకాలు"), L("భోజనం"), L("ప్రాజెక్టులు")]
    for i, r in enumerate(rows):
        yy = y0 + 125 + i * 56
        a = 0.06 + i * 0.05
        write(c, x0 + 40, yy, r, 28, seg(p, a, a + 0.06), INK, anchor="lm")
        write(c, x1 - 40, yy, "₹ ? ? ?", 28, seg(p, a + 0.02, a + 0.08), SOFT, font="te", anchor="rm")
    pen(c, [(x0 + 30, y1 - 70), (x1 - 30, y1 - 72)], seg(p, 0.33, 0.4), INK, 2.4, boil(t, 102), passes=1)
    write(c, x0 + 40, y1 - 40, L("మొత్తం"), 32, seg(p, 0.38, 0.45), INK, anchor="lm")
    write(c, x1 - 40, y1 - 40, "₹ ?", 40, seg(p, 0.4, 0.46), RED, font="te", anchor="rm")
    pen_circle(c, x1 - 75, y1 - 40, 70, 34, seg(p, 0.46, 0.58), t, col=RED, seed=7)
    bell(c, 620, 170, 0.8, t, ring=max(0.0, 1 - t / 1.6))
    parent(c, 360, GROUND, 0.9, t, "worried", PERI, "long", seed=2, arm="head", look=0.4)
    ground(c, GROUND, t)
    k = ease_back(seg(p, 0.62, 0.74))
    if k > 0:
        c.text(560, 780 + math.sin(t * 3) * 5, "?", 110 * k, RED, "kalam")


def _phone(c, img, t, seed=0):
    x0, y0, x1, y1 = rl.PX0 - 12, rl.PY0 - 12, rl.PX0 + rl.PW + 12, rl.PY0 + rl.PH + 12
    c.rrect(x0, y0, x1, y1, 38, (255, 255, 255), shadow=False)
    c.img.paste(img, (int(rl.PX0 * S), int(rl.PY0 * S)), rl._mask())
    pen(c, rrect_pts(x0, y0, x1, y1, 38), 1, INK, 3.4, boil(t, 960 + seed))
    c.rrect(W / 2 - 26, rl.PY0 + 6, W / 2 + 26, rl.PY0 + 20, 7, INK, shadow=False)


def _css_y(css):
    return rl.PY0 + css * rl.PH / 844


def a_compare(c, t, dur, p):
    big(c, L("పోల్చండి"), t, y=165, size=66)
    img = rl._crop("s10_thanks", 0, False)
    _phone(c, img, t)
    # "That is about the middle." and the class figures
    y = _css_y(210)
    marker(c, rl.PX0 + 14, y - 14, rl.PX0 + 14 + rl.PW * 0.8, y + 14, seg(p, 0.35, 0.55), col=(180, 230, 220))
    pen_circle(c, W / 2, _css_y(215), rl.PW / 2 + 14, 95 * rl.PH / 844, seg(p, 0.55, 0.75), t, col=TEAL, seed=11)
    write(c, 92, 560, L("హైదరాబాద్"), 26, seg(p, 0.6, 0.72), TEAL)
    write(c, 92, 592, L("అంతటా"), 26, seg(p, 0.65, 0.78), TEAL)


BEYOND = [("బస్సు", "s3_getting_there", "morning ride"), ("హోంవర్క్", "s4_page", "homework"),
          ("సెక్యూరిటీ", "s4_page", "for safety"), ("ఆటలు", "s4_page", "PE periods"),
          ("సౌకర్యాలు", "s4_page", "facilities")]


def a_beyond(c, t, dur, p):
    big(c, L("ఫీజు ఒక్కటే కాదు"), t, y=165, size=58, under=PEACH)
    q = clamp((p - 0.12) / 0.86)
    n = len(BEYOND)
    i = min(n - 1, int(q * n))
    local = q * n - i
    lab, name, needle = BEYOND[i]
    cur = rl._crop(name, rl._y(name, needle, 40), True)
    if i and local < 0.22:
        prev = BEYOND[i - 1]
        old = rl._crop(prev[1], rl._y(prev[1], prev[2], 40), True)
        k = ease_in_out(local / 0.22)
        frame = Image.new("RGB", cur.size, (255, 255, 255))
        off = int(cur.width * k)
        frame.paste(old.crop((off, 0, cur.width, cur.height)), (0, 0))
        frame.paste(cur.crop((0, 0, off, cur.height)), (cur.width - off, 0))
        cur = frame
    _phone(c, cur, t, 1)
    y = _css_y(40)
    marker(c, rl.PX0 + 10, y - 10, rl.PX0 + 10 + rl.PW * 0.85, y + 18, seg(local, 0.25, 0.5),
           col=(255, 222, 160))
    # the topic as a sticky note beside the phone
    kk = ease_back(seg(local, 0.05, 0.3))
    if kk > 0 and p > 0.12:
        side = 92 if i % 2 == 0 else 628
        pen_box(c, side - 72 * kk, 520 - 34 * kk, side + 72 * kk, 520 + 34 * kk, 1, t, INK, 2.6, r=8,
                seed=200 + i, fill=PEACH if i % 2 else PALE)
        write(c, side, 520, L(lab), 28 * kk, 1)


def a_choose(c, t, dur, p):
    big(c, L("ఎంచుకోండి"), t, y=165, size=66, under=PERI)
    full = d.full("full_schools")
    ystops = [(0.0, 0.0), (0.3, 0.0), (0.75, d.anchor("sch_chirec") - 60), (1.0, d.anchor("sch_chirec") - 60)]
    y = d.scroll_path(p, ystops)
    top = int(clamp(y * d.K * S, 0, full.height - d.SH * S))
    img = full.crop((0, top, d.SW * S, top + d.SH * S)).resize((int(rl.PW * S), int(rl.PH * S)), Image.LANCZOS)
    _phone(c, img, t, 2)
    if p < 0.3:
        pen_circle(c, W / 2, _css_y(d.anchor("sch_search") + 25), rl.PW / 2, 34, seg(p, 0.08, 0.25), t,
                   col=RED, seed=12)
    write(c, 100, 560, L("మీ"), 28, seg(p, 0.7, 0.8), TEAL)
    write(c, 100, 594, L("నిర్ణయం"), 28, seg(p, 0.72, 0.84), TEAL)
    write(c, 620, 560, L("మీ"), 28, seg(p, 0.76, 0.86), TEAL)
    write(c, 620, 594, L("చేతిలో"), 28, seg(p, 0.78, 0.9), TEAL)


def a_turn(c, t, dur, p):
    write(c, W / 2, 170, L("ఈ సమాధానాలు"), 46, seg(p, 0.0, 0.15))
    write(c, W / 2, 236, L("ఎక్కడి నుండి?"), 46, seg(p, 0.08, 0.25))
    if p > 0.45:
        big(c, L("మనలాంటి తల్లిదండ్రులే!"), (p - 0.45) * dur, y=360, size=50, col=TEAL, under=PEACH)
    ground(c, GROUND, t)
    order = [3, 2, 4, 1, 5, 0, 6]
    for j, i in enumerate(order):
        a = 0.45 + j * 0.06
        k = seg(p, a, a + 0.08)
        if k > 0:
            parent(c, 80 + i * 93, GROUND - (i % 2) * 8, 0.62 * ease_back(k), t, "happy", BRAND[i % 5],
                   "long" if i % 2 else "short", seed=70 + i, arm="up" if i == 3 else None)
    k = seg(p, 0.15, 0.4)
    if k > 0 and p < 0.5:
        engine.question_mark(c, 360, 600 + math.sin(t * 3) * 6, 140 * ease_back(k), RED)


def a_impact(c, t, dur, p):
    big(c, L("మీ ఒక్క సమాధానం"), t, y=165, size=56, under=TEAL)
    ground(c, 620, t, 260, 460)
    parent(c, 360, 620, 0.9, t, "happy", TEAL_D, "long", seed=5, arm="phone")
    xs = [110, 235, 485, 610]
    for i, x in enumerate(xs):
        a = 0.12 + i * 0.09
        arrow(c, (360, 640), (x, 830), seg(p, a, a + 0.08), t, TEAL, bend=0.12 * (1 if x > 360 else -1),
              seed=410 + i)
        kk = seg(p, a + 0.06, a + 0.14)
        parent(c, x, GROUND, 0.55, t, "happy" if kk > 0.5 else "worried", BRAND[(i + 1) % 5],
               "long" if i % 2 else "short", seed=20 + i)
        if kk > 0.5:
            engine.check(c, x + 36, 860, 30, TEAL, (kk - 0.5) * 2)
    ground(c, GROUND, t)
    # the more who share, the clearer it gets
    k = seg(p, 0.6, 0.95)
    if k > 0:
        for j in range(5):
            on = k * 5 > j
            c.circle(230 + j * 65, 285, 20, TEAL if on else (225, 225, 225), shadow=False)
            pen(c, ellipse_pts(230 + j * 65, 285, 20, 20), 1, INK, 2.2, boil(t, 500 + j), passes=1)
        write(c, W / 2, 340, L("ఎంత మంది చెప్తే, అంత స్పష్టం"), 30, seg(p, 0.7, 0.9), TEAL)


def a_trust(c, t, dur, p):
    big(c, L("పూర్తిగా గోప్యం"), t, y=165, size=58, under=PERI)
    for i, (lab, x) in enumerate([(L("పేరు"), 220), (L("నంబర్"), 500)]):
        a = 0.04 + i * 0.18
        k = ease_back(seg(p, a, a + 0.08))
        if k <= 0:
            continue
        pen_box(c, x - 100 * k, 330 - 60 * k, x + 100 * k, 330 + 60 * k, 1, t, INK, 3, r=10, seed=600 + i,
                fill=PALE)
        write(c, x, 330, lab, 36 * k, 1)
        engine.cross(c, x, 330, 130, RED, seg(p, a + 0.06, a + 0.16), width=8)
    k = ease_back(seg(p, 0.42, 0.56))
    if k > 0:
        cx, cy, s = 360, 610, 1.25 * k
        pen(c, ellipse_pts(cx, cy - 60 * s, 55 * s, 60 * s, 0.5, a0=math.pi, n=20), 1, INK, 9 * s, boil(t, 620))
        c.rrect(cx - 90 * s, cy - 60 * s, cx + 90 * s, cy + 70 * s, 16 * s, PEACH, shadow=False)
        pen(c, rrect_pts(cx - 90 * s, cy - 60 * s, cx + 90 * s, cy + 70 * s, 16 * s), 1, INK, 3.4, boil(t, 621))
        c.circle(cx, cy, 14 * s, INK, shadow=False)
    write(c, W / 2, 800, L("తల్లిదండ్రుల కోసం,"), 38, seg(p, 0.6, 0.75), TEAL)
    write(c, W / 2, 856, L("తల్లిదండ్రులే"), 44, seg(p, 0.7, 0.85), TEAL)


def a_tagline(c, t, dur, p):
    bell(c, W / 2, 230, 1.7, t, ring=1.0 if p < 0.5 else max(0.0, 1 - (p - 0.5) * 3))
    k = seg(p, 0.05, 0.3)
    write(c, W / 2, 420, L("మార్పు కోసం, మొదటి బెల్"), 50, k, INK)
    write(c, W / 2, 490, L("మనమే మోగిద్దాం"), 52, seg(p, 0.2, 0.42), TEAL)
    bars = [(4, 28, 12), (12, 20, 20), (20, 10, 30), (28, 20, 20), (36, 28, 12)]
    sc, ox, oy = 3.4, W / 2 - 24 * 3.4, 560
    for i, (x, y, h) in enumerate(bars):
        kk = ease_back(seg(p, 0.45 + i * 0.03, 0.55 + i * 0.03))
        if kk <= 0:
            continue
        hh = h * sc * kk
        y1 = oy + 40 * sc
        x0 = ox + x * sc
        c.rrect(x0, y1 - hh, x0 + 6 * sc, y1, 4, TEAL_D if i == 2 else PERI, shadow=False)
        pen(c, rrect_pts(x0, y1 - hh, x0 + 6 * sc, y1, 4), 1, INK, 2.2, boil(t, 980 + i))
    write(c, W / 2, 760, "FirstBell", 72, seg(p, 0.55, 0.68))
    kk = seg(p, 0.65, 0.75)
    if kk > 0:
        tw = c.text_w("firstbell.page", 54, "kalam")
        marker(c, W / 2 - tw / 2 - 12, 812, W / 2 + tw / 2 + 12, 878, kk)
        write(c, W / 2, 846, "firstbell.page", 54, 1)
    ground(c, 1010, t)
    for i, (x, sh, hair) in enumerate([(150, PERI, "long"), (260, PEACH, "short"), (460, BRAND[2], "long"),
                                       (570, BRAND[3], "short")]):
        kk = seg(p, 0.7 + i * 0.04, 0.78 + i * 0.04)
        if kk > 0:
            parent(c, x, 1010, 0.42 * ease_back(kk), t, "happy", sh, hair, seed=80 + i, arm="up" if i in (1, 2) else None)


SCENES = {f.__name__: f for f in [a_hook, a_compare, a_beyond, a_choose, a_turn, a_impact, a_trust, a_tagline]}
