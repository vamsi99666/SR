"""Scenes for the FirstBell how-to reel (scripts/firstbell_howto.json).

The phone shows the real FirstBell build, captured by firstbell/capture/capture.mjs
on an iPhone 13 screen (390x844 CSS px). firstbell/shots/boxes.json holds where each
tap target sits on its screenshot, so every tap lands on the real button.
"""
import json
import math
import os

from PIL import Image, ImageDraw

import engine
from engine import (S, W, INK, RED, CARD, WHITE, GREY, seg, ease_out, ease_back, ease_in_out,
                    lerp, mix, fade, person, check, cross)

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "firstbell", "shots")
FB_TEAL = (0, 121, 107)
FB_BLUE = (119, 166, 247)

# Phone screen in design space (720x1280). 372/390 == 805/844, so one scale.
SX0, SY0, SW, SH = 174, 300, 372, 805
K = SW / 390
BEZEL = 12

_img, _mask, _boxes = {}, None, None


def boxes():
    global _boxes
    if _boxes is None:
        with open(os.path.join(SHOTS, "boxes.json")) as f:
            _boxes = json.load(f)
    return _boxes


def shot(key):
    if key not in _img:
        im = Image.open(os.path.join(SHOTS, key + ".png")).convert("RGB")
        _img[key] = im.resize((SW * S, SH * S), Image.LANCZOS)
    return _img[key]


def mask():
    global _mask
    if _mask is None:
        _mask = Image.new("L", (SW * S, SH * S), 0)
        ImageDraw.Draw(_mask).rounded_rectangle([0, 0, SW * S - 1, SH * S - 1], 34 * S, fill=255)
    return _mask


def target(key, i, dy=0):
    b = boxes()[key][i]
    return (SX0 + (b["x"] + b["w"] / 2) * K, SY0 + dy + (b["y"] + b["h"] / 2) * K,
            b["w"] * K, b["h"] * K)


def phone(c, key, prev=None, k=1.0, dy=0.0):
    c.rrect(SX0 - BEZEL, SY0 - BEZEL + dy, SX0 + SW + BEZEL, SY0 + SH + BEZEL + dy, 46, INK)
    img = shot(key)
    if prev and k < 1:
        img = Image.blend(shot(prev), img, ease_in_out(k))
    c.img.paste(img, (int(SX0 * S), int((SY0 + dy) * S)), mask())
    c.rrect(W / 2 - 34, SY0 + 7 + dy, W / 2 + 34, SY0 + 25 + dy, 9, INK, shadow=False)


def highlight(c, x, y, w, h, k):
    if k <= 0:
        return
    g = 5 + 4 * (1 - ease_out(k))
    c.rrect(x - w / 2 - g, y - h / 2 - g, x + w / 2 + g, y + h / 2 + g, 12, None, shadow=False,
            outline=RED, width=3.5)


def tap(c, x, y, k):
    """Finger dot glides in, presses, and leaves a ripple. k runs 0..1."""
    if k <= 0 or k >= 1:
        return
    if k < 0.45:
        q = ease_out(k / 0.45)
        fx, fy, r = lerp(x + 70, x, q), lerp(y + 110, y, q), 17
    else:
        fx, fy = x, y
        r = 17 - 5 * math.sin(min(1, (k - 0.45) / 0.2) * math.pi)
    if k > 0.45:
        q = (k - 0.45) / 0.55
        rr = lerp(16, 52, ease_out(q))
        c.circle(x, y, rr, None, shadow=False, outline=mix(RED, WHITE, q), width=lerp(5, 1, q))
    if k < 0.85:
        a = 1 - seg(k, 0.7, 0.85)
        c.circle(fx, fy, r, mix(WHITE, RED, a), shadow=False, outline=WHITE, width=3)


def phone_scene(segments, enter=False):
    """segments: [(shot_key, start_p, [(box_index, tap_p), ...]), ...]."""
    def scene(c, t, dur, p):
        dy = lerp(980, 0, ease_out(seg(t, 0, 0.8))) if enter else 0.0
        cur = 0
        for i, (_, a, _) in enumerate(segments):
            if p >= a:
                cur = i
        key, a, taps = segments[cur]
        prev = segments[cur - 1][0] if cur else None
        phone(c, key, prev, seg(t, a * dur, a * dur + 0.3), dy)
        for idx, tp in taps:
            x, y, w, h = target(key, idx, dy)
            t0 = tp * dur
            highlight(c, x, y, w, h, seg(t, t0 + 0.3, t0 + 0.6))
            tap(c, x, y, seg(t, t0 - 0.05, t0 + 0.8))
    return scene


# ---------- paper scenes ----------

def fee_card(c, x, y, text, k, col=CARD, ink=INK, w=150):
    if k <= 0:
        return
    s = ease_back(k)
    hw, hh = w / 2 * s, 34 * s
    c.line([(x, y + hh), (x, y + hh + 40 * s)], INK, 3)
    c.rrect(x - hw, y - hh, x + hw, y + hh, 6, col)
    c.text(x, y, text, 34 * s, ink, "te")


def hook(c, t, dur, p):
    k0 = ease_out(seg(t, 0, 0.5))
    c.text(W / 2, 250 - 20 * (1 - k0), "Class 1  ·  CBSE  ·  Hyderabad", 30, fade(INK, k0), "mono")
    engine.ground(c, 960)
    ppl = [(170, (74, 79, 85), "₹1.95 L", 0.10), (550, (74, 79, 85), "₹2.5 L", 0.22), (360, RED, "₹ ?", 0.36)]
    for x, col, fee, a in ppl:
        k = seg(p, a - 0.08, a + 0.04)
        if k <= 0:
            continue
        person(c, x, 960, 250, col, scale=ease_back(k), arm="up" if fee != "₹ ?" else None)
        bob = math.sin(t * 2.4 + x) * 4
        you = fee == "₹ ?"
        fee_card(c, x, 560 + bob, fee, seg(p, a, a + 0.08), RED if you else CARD, WHITE if you else INK)
    k = ease_back(seg(p, 0.5, 0.62))
    if k > 0:
        c.text(360, 1030, "you", 34 * k, RED, "hand")
        engine.question_mark(c, 470, 470 + math.sin(t * 3) * 6, 110 * k)
    k = seg(p, 0.6, 0.72)
    if k > 0:
        c.text(360, 1080, "Half of Class 1 CBSE parents pay between these two.", 20,
               fade((120, 112, 100), k), "te")


step_intro = phone_scene([("01_home", 0, [])], enter=True)
step_open = phone_scene([("01_home", 0, [(0, 0.55)])])
step_school = phone_scene([("02_form_start", 0, [(0, 0.12)]),
                           ("03_school_search", 0.30, [(1, 0.42)]),
                           ("04_area", 0.62, [(1, 0.74)])])
step_class = phone_scene([("05_year_class_board", 0, [(0, 0.15), (1, 0.42), (2, 0.68)])])
step_relation = phone_scene([("06_relationship", 0, [(0, 0.15), (1, 0.42), (2, 0.72)])])
step_fee = phone_scene([("07_fee_amount", 0, [(0, 0.12)]),
                        ("08_fee_sure", 0.48, [(0, 0.55), (1, 0.80)])])
step_send = phone_scene([("09_review", 0, [(0, 0.6)])])


def payoff(c, t, dur, p):
    key = "10_thanks"
    phone(c, key, "09_review", seg(t, 0, 0.35))
    # Pop the comparison box out of the phone, enlarged, on a paper card.
    k = ease_back(seg(p, 0.30, 0.48))
    if k <= 0:
        return
    b = boxes()[key][0]
    css0, css1 = 122, 300                      # the blue comparison panel, CSS px
    src = shot(key).crop((int(10 * K * S), int(css0 * K * S), int((390 - 10) * K * S), int(css1 * K * S)))
    cw = 660 * (0.6 + 0.4 * k)
    ch = cw * src.height / src.width
    cx, cy = W / 2, lerp(SY0 + (css0 + css1) / 2 * K, 770, ease_out(seg(p, 0.30, 0.48)))
    c.rrect(cx - cw / 2 - 10, cy - ch / 2 - 10, cx + cw / 2 + 10, cy + ch / 2 + 10, 14, CARD)
    c.img.paste(src.resize((int(cw * S), int(ch * S)), Image.LANCZOS),
                (int((cx - cw / 2) * S), int((cy - ch / 2) * S)))
    kk = seg(p, 0.58, 0.70)
    if kk > 0:                                 # underline "That is about the middle."
        sc = cw / (390 - 20)
        x0 = cx - cw / 2 + (b["x"] - 10) * sc
        y = cy - ch / 2 + (b["y"] + b["h"] - css0 + 4) * sc
        c.line([(x0, y), (x0 + b["w"] * sc * ease_out(kk), y)], RED, 4)


def privacy(c, t, dur, p):
    items = [("Name", 150), ("Phone", 360), ("Login", 570)]
    for i, (lab, x) in enumerate(items):
        a = 0.04 + i * 0.12
        k = ease_back(seg(p, a, a + 0.08))
        if k <= 0:
            continue
        c.rrect(x - 85 * k, 370 - 60 * k, x + 85 * k, 370 + 60 * k, 8, CARD)
        c.text(x, 370, lab, 36 * k, INK, "te")
        cross(c, x, 370, 120, RED, seg(p, a + 0.06, a + 0.14), width=8)
    engine.ground(c, 1000)
    g = seg(p, 0.50, 0.62)
    cols = [(74, 79, 85), RED, (74, 79, 85)]
    for i, x in enumerate((250, 360, 470)):
        k = seg(p, 0.48 + i * 0.04, 0.56 + i * 0.04)
        if k > 0:
            person(c, x, 1000, 210, cols[i], scale=ease_back(k))
    if g > 0:
        c.rrect(170, 700, 550, 1015, 30, None, shadow=False, outline=fade(FB_TEAL, g), width=4)
        c.text(360, 650, "only ever shown in groups of 3+", 30, fade(FB_TEAL, g), "hand")
    k = seg(p, 0.7, 0.8)
    if k > 0:
        check(c, 600, 690, 70, FB_TEAL, k)


def cta(c, t, dur, p):
    bars = [(4, 28, 12), (12, 20, 20), (20, 10, 30), (28, 20, 20), (36, 28, 12)]
    sc, ox, oy = 7.5, W / 2 - 24 * 7.5, 330
    for i, (x, y, h) in enumerate(bars):
        k = ease_back(seg(p, 0.02 + i * 0.05, 0.14 + i * 0.05))
        if k <= 0:
            continue
        hh = h * sc * k
        y1 = oy + 40 * sc
        c.rrect(ox + x * sc, y1 - hh, ox + (x + 6) * sc, y1, 6, FB_TEAL if i == 2 else FB_BLUE)
    k = ease_out(seg(p, 0.30, 0.45))
    if k > 0:
        c.text(W / 2, 700 + 20 * (1 - k), "FirstBell", 96, fade(INK, k), "hand")
        c.text(W / 2, 790, "What Hyderabad parents actually pay", 26, fade((110, 104, 94), k), "te")
    k = ease_back(seg(p, 0.45, 0.58))
    if k > 0:
        w = 250 * k
        c.rrect(W / 2 - w, 870 - 46 * k, W / 2 + w, 870 + 46 * k, 14, FB_TEAL)
        c.text(W / 2, 870, "Add your school's fee · 3 min", 30 * k, WHITE, "te")
    k = seg(p, 0.62, 0.74)
    if k > 0:
        c.text(W / 2, 990, "Anonymous · no name, phone or login", 24, fade(INK, k), "te")


SCENES = {"hook": hook, "intro": step_intro, "step_open": step_open, "step_school": step_school,
          "step_class": step_class, "step_relation": step_relation, "step_fee": step_fee,
          "step_send": step_send, "payoff": payoff, "privacy": privacy, "cta": cta}
