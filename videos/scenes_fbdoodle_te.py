"""Telugu doodle story (scripts/firstbell_story_te2.json).

Reuses the doodle kit and the real-screen scenes from scenes_fbdoodle, with
on-screen handwriting switched to Telugu, plus the scenes this script adds:
the costs that pile up beyond the fee, the questions parents have, helping
other parents, sharing with friends, privacy, and everyone together.
"""
import math

import engine
import scenes_fbdoodle as d
from scenes_fbdoodle import (W, INK, SOFT, TEAL, BLUE, RED, YELLOW, SHIRTS, WA_GREEN, seg, ease_out, ease_back,
                             lerp, clamp, boil, pen, pen_box, pen_circle, rrect_pts, ellipse_pts, arrow, write,
                             title, bubble, parent, ground, marker)

# An English cut (scenes_fbdoodle_en.py) sets d.EN_CUT before importing this module.
d.LANG = "en" if getattr(d, "EN_CUT", False) else "te"
make_bg = d.make_bg

EN = {
    "స్కూల్ కి\nఎంత అవుతుంది?": "What does\nschool cost?",
    "మనం ఎంత\nకడుతున్నాం?": "What do\nwe pay?",
    "వేరే స్కూల్ లో\nఎంత?": "And at other\nschools?",
    "ఫీజు ఒక్కటేనా?": "Just the fee?",
    "ఫీజు": "Fee",
    "బస్సు": "Bus",
    "యూనిఫామ్": "Uniform",
    "పుస్తకాలు": "Books",
    "మొత్తం": "Total",
    "చాలా ఎక్కువ!": "way more!",
    "బస్సులో\nఎంతసేపు?": "How long\non the bus?",
    "సెక్యూరిటీ\nఎలా ఉంది?": "What about\nsafety?",
    "భోజనం\nఎలా ఉంది?": "What food is\nprovided?",
    "క్లాస్ కి\nఆయా ఉన్నారా?": "Is there\nan ayah?",
    "హోంవర్క్ కి\nఎంతసేపు?": "How much\nhomework?",
    "టీచర్లు\nఎలా ఉన్నారు?": "Teacher\nchanges?",
    "ఇంకా ఎన్నో ప్రశ్నలు": "So many questions",
    "ఇతరులకి సహాయం": "Helping others",
    "మీ సమాధానం": "Your answer",
    "అందరితో పంచుకోండి": "Share with everyone",
    "స్నేహితులు": "Friends",
    "బంధువులు": "Family",
    "క్లాస్ గ్రూప్": "Class group",
    "మనకోసం · మీకోసం": "For us · for you",
    "పూర్తిగా గోప్యం": "Fully private",
    "పేరు": "Name",
    "ఫోన్": "Phone",
    "వివరాలు": "Details",
    "అంతా గోప్యంగా": "Completely private",
    "అందరం కలిసి": "All of us, together",
    "హైదరాబాద్ స్కూల్ ఫీజులు": "Hyderabad school fees",
    "సౌకర్యాలు · పూర్తి అవగాహన": "facilities · the full picture",
    "1/4 · మీ స్కూల్": "1/4 · Your school",
    "2/4 · ఖర్చులు": "2/4 · Costs",
    "3/4 · ప్రయాణం": "3/4 · Getting there",
    "4/4 · స్కూల్ ఎలా ఉంది": "4/4 · The school",
    "చెక్ చేసి సెండ్": "Check and send",
    "ఒక్కో ఖర్చు పోలిక": "Cost by cost",
}


def L(s):
    return EN.get(s, s) if d.LANG == "en" else s


def worry_te(c, t, dur, p):
    ground(c, 1010, t)
    parent(c, 260, 1010, 1.25, t, "worried", SHIRTS[1], "long", seed=1, arm="head", look=0.5)
    parent(c, 470, 1010, 1.35, t, "worried", SHIRTS[0], "short", seed=2, look=-0.5)
    thoughts = [(200, 330, 300, 110, L("స్కూల్ కి\nఎంత అవుతుంది?"), 0.04, (245, 690)),
                (530, 330, 280, 110, L("మనం ఎంత\nకడుతున్నాం?"), 0.30, (480, 665)),
                (360, 530, 330, 110, L("వేరే స్కూల్ లో\nఎంత?"), 0.58, (365, 690))]
    for x, y, w, h, s, a, tail in thoughts:
        bubble(c, x, y, w, h, s, seg(p, a, a + 0.2), t, 30, tail, thought=True, seed=int(a * 100))


def costs_pile(c, t, dur, p):
    title(c, L("ఫీజు ఒక్కటేనా?"), t)
    items = [(L("ఫీజు"), (255, 222, 89)), (L("బస్సు"), (150, 205, 150)), (L("యూనిఫామ్"), (120, 170, 230)),
             (L("పుస్తకాలు"), (240, 150, 120))]
    base = 900
    for i, (lab, col) in enumerate(items):
        a = 0.05 + i * 0.12
        k = ease_back(seg(p, a, a + 0.1))
        if k <= 0:
            continue
        y = base - i * 120
        drop = (1 - ease_out(seg(p, a, a + 0.1))) * -300
        x0, x1 = 170 + i * 6, 470 - i * 4
        pen_box(c, x0, y - 50 + drop, x1, y + 50 + drop, 1, t, INK, 3, r=12, seed=200 + i, fill=col)
        write(c, (x0 + x1) / 2, y + drop, lab, 34, 1)
        if i:
            write(c, x0 - 40, y + drop, "+", 46, 1, RED)
    # the total grows taller than you expected
    k = seg(p, 0.55, 0.7)
    if k > 0:
        pen(c, [(520, 950), (520, 950 - 520 * ease_out(k))], 1, RED, 4, boil(t, 210))
        arrow(c, (520, 960 - 520 * ease_out(k) + 40), (520, 950 - 520 * ease_out(k)), 1, t, RED)
        write(c, 610, 600, L("మొత్తం"), 34, seg(p, 0.62, 0.72), RED)
        write(c, 610, 650, L("చాలా ఎక్కువ!"), 30, seg(p, 0.66, 0.78), RED)
    k = seg(p, 0.78, 0.9)
    if k > 0:
        parent(c, 600, 1010, 0.7, t, "think", SHIRTS[4], "long", seed=9, arm="head")
        engine.question_mark(c, 650, 760 + math.sin(t * 3) * 5, 70 * ease_back(k))
    ground(c, 1010, t, 120, 680)


QUESTIONS = [L("బస్సులో\nఎంతసేపు?"), L("సెక్యూరిటీ\nఎలా ఉంది?"), L("భోజనం\nఎలా ఉంది?"),
             L("క్లాస్ కి\nఆయా ఉన్నారా?"), L("హోంవర్క్ కి\nఎంతసేపు?"), L("టీచర్లు\nఎలా ఉన్నారు?")]


def questions(c, t, dur, p):
    title(c, L("ఇంకా ఎన్నో ప్రశ్నలు"), t)
    parent(c, 360, 1060, 0.95, t, "worried", SHIRTS[0], "short", seed=3, look=math.sin(t * 1.5))
    ground(c, 1060, t)
    pos = [(170, 330), (550, 330), (170, 560), (550, 560), (170, 790), (550, 790)]
    for i, ((x, y), q) in enumerate(zip(pos, QUESTIONS)):
        a = 0.03 + i * 0.15
        bubble(c, x, y, 270, 120, q, seg(p, a, a + 0.12), t, 28, (360 + (x - 360) * 0.35, 880),
               thought=True, seed=300 + i)


def helping(c, t, dur, p):
    title(c, L("ఇతరులకి సహాయం"), t)
    ground(c, 1050, t)
    # you, in the middle, send your answer out
    parent(c, 360, 640, 0.95, t, "happy", SHIRTS[2], "long", seed=5, arm="phone")
    ground(c, 640, t, 260, 460)
    k = seg(p, 0.08, 0.2)
    if k > 0:
        pen_box(c, 410, 360, 600, 430, k, t, TEAL, 3, r=14, seed=400, fill=(225, 245, 240))
        write(c, 505, 395, L("మీ సమాధానం"), 26, k)
    xs = [110, 235, 485, 610]
    for i, x in enumerate(xs):
        a = 0.25 + i * 0.1
        arrow(c, (360, 660), (x, 860), seg(p, a, a + 0.08), t, TEAL, bend=0.1 * (1 if x > 360 else -1),
              seed=410 + i)
        kk = seg(p, a + 0.06, a + 0.14)
        mood = "happy" if kk > 0.5 else "worried"
        parent(c, x, 1050, 0.6, t, mood, SHIRTS[(i + 1) % 5], "long" if i % 2 else "short", seed=20 + i)
        if kk > 0.5:
            engine.check(c, x + 40, 880, 34, TEAL, (kk - 0.5) * 2)


def share_friends(c, t, dur, p):
    title(c, L("అందరితో పంచుకోండి"), t)
    parent(c, 150, 760, 0.95, t, "happy", SHIRTS[1], "long", seed=6, arm="phone")
    ground(c, 760, t, 50, 260)
    targets = [(500, 360, L("స్నేహితులు")), (500, 560, L("బంధువులు")), (500, 760, L("క్లాస్ గ్రూప్"))]
    for i, (x, y, lab) in enumerate(targets):
        a = 0.1 + i * 0.18
        arrow(c, (220, 560), (x - 150, y), seg(p, a, a + 0.08), t, INK, bend=0.15, seed=500 + i)
        bubble(c, x, y, 260, 90, lab, seg(p, a + 0.05, a + 0.18), t, 32, None, fill=WA_GREEN, seed=510 + i)
    k = seg(p, 0.72, 0.86)
    if k > 0:
        marker(c, 150, 940, 570, 1010, k)
        write(c, 360, 975, L("మనకోసం · మీకోసం"), 40, 1)


def anonymous(c, t, dur, p):
    title(c, L("పూర్తిగా గోప్యం"), t)
    items = [(L("పేరు"), 150), (L("ఫోన్"), 360), (L("వివరాలు"), 570)]
    for i, (lab, x) in enumerate(items):
        a = 0.05 + i * 0.16
        k = ease_back(seg(p, a, a + 0.08))
        if k <= 0:
            continue
        pen_box(c, x - 90 * k, 330 - 60 * k, x + 90 * k, 330 + 60 * k, 1, t, INK, 3, r=10, seed=600 + i,
                fill=(255, 255, 255))
        write(c, x, 330, lab, 32 * k, 1)
        engine.cross(c, x, 330, 120, RED, seg(p, a + 0.06, a + 0.14), width=7)
    # a padlock
    k = ease_back(seg(p, 0.55, 0.68))
    if k > 0:
        cx, cy, s = 360, 700, 1.4 * k
        pen(c, ellipse_pts(cx, cy - 60 * s, 55 * s, 60 * s, 0.5, a0=math.pi, n=20), 1, INK, 9 * s, boil(t, 620))
        c.rrect(cx - 90 * s, cy - 60 * s, cx + 90 * s, cy + 70 * s, 16 * s, YELLOW, shadow=False)
        pen(c, rrect_pts(cx - 90 * s, cy - 60 * s, cx + 90 * s, cy + 70 * s, 16 * s), 1, INK, 3.4, boil(t, 621))
        c.circle(cx, cy, 14 * s, INK, shadow=False)
        pen(c, [(cx, cy), (cx, cy + 34 * s)], 1, INK, 7 * s, boil(t, 622), passes=1)
    write(c, 360, 930, L("అంతా గోప్యంగా"), 40, seg(p, 0.72, 0.86), TEAL)


def together(c, t, dur, p):
    title(c, L("అందరం కలిసి"), t)
    ground(c, 1080, t)
    n = 7
    for i in range(n):
        a = 0.05 + i * 0.07
        k = seg(p, a, a + 0.08)
        if k <= 0:
            continue
        x = 80 + i * 93
        parent(c, x, 1080 - (i % 2) * 10, 0.62 * ease_back(k), t, "happy", SHIRTS[i % 5],
               "long" if i % 2 else "short", seed=40 + i, arm="up" if i == 3 else None)
    # a little city skyline doodle: Hyderabad
    k = seg(p, 0.5, 0.75)
    if k > 0:
        pts = [(110, 620), (110, 520), (170, 520), (170, 470), (230, 470), (230, 560), (300, 560), (300, 430),
               (330, 400), (360, 380), (390, 400), (420, 430), (420, 560), (480, 560), (480, 490), (550, 490),
               (550, 540), (610, 540), (610, 620)]
        pen(c, pts, k, SOFT, 3, boil(t, 700))
        # Charminar-ish minarets
        for mx in (318, 402):
            pen(c, [(mx, 430), (mx, 330)], k, SOFT, 4, boil(t, 701 + mx), passes=1)
            c.circle(mx, 322, 8 * k, SOFT, shadow=False)
    write(c, 360, 700, L("హైదరాబాద్ స్కూల్ ఫీజులు"), 36, seg(p, 0.62, 0.74))
    write(c, 360, 760, L("సౌకర్యాలు · పూర్తి అవగాహన"), 32, seg(p, 0.7, 0.84), TEAL)


def cta(c, t, dur, p):
    d.cta(c, t, dur, min(1.0, p * 1.15))


SCENES = {
    "worry_te": worry_te, "costs_pile": costs_pile, "questions": questions, "intro": d.intro,
    "fill_one": d.fill_one, "result": d.result, "helping": helping, "more_info": d.more_info,
    "compare": d.compare, "share_friends": share_friends, "anonymous": anonymous, "together": together,
    "cta": cta,
}


# ---------- the full survey, section by section (firstbell/full/) ----------

import json as _json
import os as _os

from PIL import Image as _Image

from engine import S as _S

_FULL = _os.path.join(d.HERE, "firstbell", "full")
_fimg, _vp = {}, {}
_anch = None


def _full(name):
    if name not in _fimg:
        im = _Image.open(_os.path.join(_FULL, f"full_{name}.png")).convert("RGB")
        _fimg[name] = im.resize((d.SW * _S, int(im.height * d.SW * _S / im.width)), _Image.LANCZOS)
    return _fimg[name]


def _bar(name):
    """The sticky bottom bar (Back / Review my answers), cut from the viewport shot."""
    if name not in _vp:
        im = _Image.open(_os.path.join(_FULL, f"vp_{name}.png")).convert("RGB")
        im = im.resize((d.SW * _S, d.SH * _S), _Image.LANCZOS)
        cut = int(d.SH * _S * (744 / 844))
        _vp[name] = im.crop((0, cut, d.SW * _S, d.SH * _S))
    return _vp[name]


def _anchors(name):
    global _anch
    if _anch is None:
        with open(_os.path.join(_FULL, "full_anchors.json")) as f:
            _anch = _json.load(f)
    return _anch[name]


def _find(name, needle):
    for a in _anchors(name):
        if needle.lower() in a["t"].lower():
            return a
    raise KeyError(f"{needle!r} not on {name}")


def section(name, label, needles, bar=True, lead=150):
    """Scroll the real filled-in page from question to question, highlighting
    each one in turn. needles: substrings of the question legends, in order."""
    def scene(c, t, dur, p):
        title(c, label, t)
        qs = [_find(name, n) for n in needles]
        n = len(qs)
        slots = [0.06 + i * (0.9 / n) for i in range(n)]
        stops = [(0.0, 0.0)]
        for a, q in zip(slots, qs):
            stops += [(a, max(0.0, q["y"] - lead)), (a + 0.9 / n * 0.85, max(0.0, q["y"] - lead))]
        y = d.scroll_path(p, stops)
        img = _full(name)
        top = int(clamp(y * d.K * _S, 0, img.height - d.SH * _S))
        y = top / (d.K * _S)
        screen = img.crop((0, top, d.SW * _S, top + d.SH * _S))
        if bar:
            b = _bar(name)
            screen = screen.copy()
            screen.paste(b, (0, d.SH * _S - b.height))
        d.phone(c, screen, t)
        for i, (a, q) in enumerate(zip(slots, qs)):
            if not (a <= p < a + 0.9 / n):
                continue
            x0, y0 = d.at(12, q["y"] - 6, y)
            k = seg(p, a + 0.9 / n * 0.15, a + 0.9 / n * 0.4)
            d.marker(c, x0, y0, x0 + 300 * d.K, y0 + 34 * d.K, k)
            # circle the whole question with its chosen answer
            hh = min(q["h"], 520)
            x1, y1 = d.at(378, q["y"] + hh - 10, y)
            bottom = min(y1, d.SY0 + d.SH - (90 if bar else 10))
            pen_circle(c, (x0 + x1) / 2, (y0 + bottom) / 2, (x1 - x0) / 2 + 8, (bottom - y0) / 2 + 10,
                       seg(p, a + 0.9 / n * 0.35, a + 0.9 / n * 0.7), t, col=RED, seed=800 + i)
    return scene


SCENES.update({
    "s1_school": section("s1_school", L("1/4 · మీ స్కూల్"), ["Which school?", "Which area", "Which class?", "Which board"],
                         bar=True),
    "s2_costs_a": section("s2_costs", L("2/4 · ఖర్చులు"), ["pay in total", "tuition", "one time", "Books and uniform"]),
    "s2_costs_b": section("s2_costs", L("2/4 · ఖర్చులు"), ["fee go up", "School bus fee", "Food cost", "projects",
                                                        "Activities"]),
    "s3_travel": section("s3_getting_there", L("3/4 · ప్రయాణం"), ["pick your child up", "drop your child", "morning ride",
                                                              "attendant", "track the bus"]),
    "s4_school_a": section("s4_page", L("4/4 · స్కూల్ ఎలా ఉంది"), ["How is the food", "homework", "children are in",
                                                                "PE periods", "facilities"]),
    "s4_school_b": section("s4_page", L("4/4 · స్కూల్ ఎలా ఉంది"), ["class teacher change", "ayah", "parent-teacher",
                                                                "for safety", "emergency", "who got a seat"]),
    "review": section("s9_review", L("చెక్ చేసి సెండ్"), ["Check and send"], bar=True, lead=40),
    "thanks_more": section("s10_thanks", L("ఒక్కో ఖర్చు పోలిక"), ["Thank you", "Your year in numbers",
                                                                 "You and other parents"], bar=False, lead=60),
})
