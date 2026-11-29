"""Parent Pathshala brand kit: logo, profile picture, highlight covers, reel covers, carousels.

    python brand_pp.py            # writes everything to out/parentpathshala/

Palette and type are defined once here; every asset reads them.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

import characters_pp as cast_mod
from characters_pp import SUN, RASPBERRY, LEAF, COBALT

# bold full-bleed grounds: (ground, text, accent)
BOLD = {"raspberry": ((232, 40, 110), (255, 255, 255), SUN),
        "sun": (SUN, (18, 38, 82), (232, 40, 110)),
        "cobalt": (COBALT, (255, 255, 255), SUN),
        "leaf": ((22, 160, 90), (255, 255, 255), SUN)}


def put_cast(im, cast, base):
    """cast: [(name, expr, pose, height, x_centre, flip)], feet on y=base."""
    for name, expr, pose, h, x, flip in cast:
        c = cast_mod.char(name, expr, pose, h)
        if flip:
            c = ImageOps.mirror(c)
        im.paste(c, (int(x - c.width / 2), int(base - c.height)), c)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "parentpathshala")
FONTS = os.path.join(HERE, "fonts")

# ---- palettes. Semantic tokens; set_theme() swaps them. ----
# DARK: the brand ground (covers, profile, highlights)   LIGHT: plain slides
# ON_DARK: text on DARK   ACCENT: the one pop colour on DARK   ACCENT_L: accent that reads on LIGHT
THEMES = {
    "primary": dict(DARK=(23, 64, 255), LIGHT=(255, 255, 255), ON_DARK=(255, 255, 255),
                    ACCENT=(255, 214, 10), ACCENT_L=(23, 64, 255), INK=(14, 17, 22),
                    MUTED=(88, 94, 108), SUB=(196, 208, 255),
                    names=["Cobalt #1740FF", "Sun #FFD60A", "White #FFFFFF", "Ink #0E1116"]),
    "neon": dict(DARK=(17, 17, 19), LIGHT=(255, 255, 255), ON_DARK=(255, 255, 255),
                 ACCENT=(198, 244, 50), ACCENT_L=(17, 17, 19), INK=(17, 17, 19),
                 MUTED=(96, 96, 104), SUB=(170, 170, 178),
                 names=["Black #111113", "Lime #C6F432", "White #FFFFFF", "Grey #606068"]),
    "pop": dict(DARK=(18, 24, 64), LIGHT=(255, 255, 255), ON_DARK=(255, 255, 255),
                ACCENT=(255, 61, 127), ACCENT_L=(222, 28, 98), INK=(18, 24, 64),
                MUTED=(92, 98, 128), SUB=(190, 196, 232),
                names=["Navy #121840", "Hot pink #FF3D7F", "White #FFFFFF", "Grey #5C6280"]),
    "violet": dict(DARK=(75, 31, 209), LIGHT=(255, 255, 255), ON_DARK=(255, 255, 255),
                   ACCENT=(61, 255, 184), ACCENT_L=(75, 31, 209), INK=(20, 14, 48),
                   MUTED=(96, 90, 120), SUB=(206, 196, 255),
                   names=["Violet #4B1FD1", "Mint #3DFFB8", "White #FFFFFF", "Ink #140E30"]),
    "caution": dict(DARK=(10, 10, 10), LIGHT=(255, 230, 0), ON_DARK=(255, 255, 255),
                    ACCENT=(255, 230, 0), ACCENT_L=(10, 10, 10), INK=(10, 10, 10),
                    MUTED=(60, 56, 20), SUB=(170, 170, 170),
                    names=["Black #0A0A0A", "Yellow #FFE600", "White #FFFFFF", "Ink #0A0A0A"]),
    "cherry": dict(DARK=(214, 40, 57), LIGHT=(255, 255, 255), ON_DARK=(255, 255, 255),
                   ACCENT=(127, 216, 255), ACCENT_L=(214, 40, 57), INK=(22, 22, 34),
                   MUTED=(100, 96, 106), SUB=(255, 206, 210),
                   names=["Cherry #D62839", "Sky #7FD8FF", "White #FFFFFF", "Ink #161622"]),
    "forest": dict(DARK=(11, 110, 79), LIGHT=(255, 255, 255), ON_DARK=(255, 255, 255),
                   ACCENT=(247, 231, 51), ACCENT_L=(11, 110, 79), INK=(12, 30, 24),
                   MUTED=(84, 104, 96), SUB=(190, 230, 214),
                   names=["Forest #0B6E4F", "Lemon #F7E733", "White #FFFFFF", "Ink #0C1E18"]),
    # ---- anime-inspired: soft sky gradients, clouds, rounded type ----
    "sky": dict(DARK=(90, 170, 255), SKY=((88, 166, 255), (196, 232, 255)), LIGHT=(255, 255, 255),
                ON_DARK=(18, 38, 82), ACCENT=(255, 214, 72), ACC_TXT=(190, 34, 92),
                ACCENT_L=(36, 116, 230), INK=(18, 38, 82), MUTED=(84, 100, 132), SUB=(40, 70, 130),
                rounded=True, names=["Sky #58A6FF", "Sun #FFD648", "Cloud #FFFFFF", "Navy #122652"]),
    "sakura": dict(DARK=(255, 190, 205), SKY=((255, 176, 196), (255, 232, 240)), LIGHT=(255, 255, 255),
                   ON_DARK=(40, 30, 78), ACCENT=(84, 166, 255), ACC_TXT=(30, 92, 196),
                   ACCENT_L=(214, 51, 108), INK=(40, 30, 78), MUTED=(110, 96, 128), SUB=(90, 60, 110),
                   rounded=True, names=["Sakura #FFB0C4", "Sky #54A6FF", "Cloud #FFFFFF", "Ink #281E4E"]),
    "dusk": dict(DARK=(190, 160, 250), SKY=((160, 136, 250), (255, 200, 176)), LIGHT=(255, 255, 255),
                 ON_DARK=(34, 22, 74), ACCENT=(255, 228, 110), ACC_TXT=(88, 34, 170),
                 ACCENT_L=(108, 70, 210), INK=(34, 22, 74), MUTED=(104, 92, 128), SUB=(70, 50, 120),
                 rounded=True, names=["Lavender #A088FA", "Peach #FFC8B0", "Star #FFE46E", "Ink #22164A"]),
}
THEME = "sky"
DARK = LIGHT = ON_DARK = ACCENT = ACCENT_L = INK = MUTED = SUB = ACC_TXT = SKY = None
ROUNDED = False
HEAD = BODY = BODY_B = TE_HAND = None


def set_theme(name):
    global THEME, DARK, LIGHT, ON_DARK, ACCENT, ACCENT_L, INK, MUTED, SUB, ACC_TXT, SKY, ROUNDED
    global HEAD, BODY, BODY_B, TE_HAND
    THEME = name
    t = THEMES[name]
    ACC_TXT = t.get("ACC_TXT", t["ACCENT"])
    SKY = t.get("SKY")
    ROUNDED = t.get("rounded", False)
    if ROUNDED:   # friendly rounded type, Telugu in the same family
        HEAD, BODY, BODY_B, TE_HAND = ("Baloo2-ExtraBold.ttf", "Baloo2-Medium.ttf", "Baloo2-Bold.ttf",
                                       "BalooTammudu2-ExtraBold.ttf")
    else:
        HEAD, BODY, BODY_B, TE_HAND = ("BricolageGrotesque-ExtraBold.ttf", "BricolageGrotesque-Regular.ttf",
                                       "BricolageGrotesque-Bold.ttf", "NotoSansTelugu-Bold.ttf")
    DARK, LIGHT, ON_DARK, ACCENT = t["DARK"], t["LIGHT"], t["ON_DARK"], t["ACCENT"]
    ACCENT_L, INK, MUTED, SUB = t["ACCENT_L"], t["INK"], t["MUTED"], t["SUB"]


set_theme(THEME)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), int(size))


def wrap(d, text, f, max_w):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split(" "):
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= max_w or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def block(d, x, y, text, f, fill, max_w, lh=1.25, anchor="la"):
    """Draw wrapped text; returns y after the block. anchor 'ma' centres on x."""
    for ln in wrap(d, text, f, max_w):
        d.text((x, y), ln, font=f, fill=fill, anchor=anchor)
        y += f.size * lh
    return y


def marker(d, x0, y0, x1, y1):
    d.rounded_rectangle([x0, y0, x1, y1], radius=(y1 - y0) // 3, fill=ACCENT)


# ---- the mark: an open book whose top forms a schoolhouse roof, with a marigold spark ----

def mark(d, cx, cy, s, ink=None, accent=None):
    """s ~ half-width of the mark."""
    ink = ink or ON_DARK
    accent = accent or ACCENT
    w = max(3, int(s * 0.085))
    # book: two pages meeting at the spine
    spine_top, spine_bot = (cx, cy - s * 0.05), (cx, cy + s * 0.62)
    lp = [(cx - s, cy + s * 0.08), (cx - s, cy + s * 0.70)]
    rp = [(cx + s, cy + s * 0.08), (cx + s, cy + s * 0.70)]
    d.line([lp[0], spine_top, rp[0]], fill=ink, width=w, joint="curve")
    d.line([lp[1], spine_bot, rp[1]], fill=ink, width=w, joint="curve")
    d.line([lp[0], lp[1]], fill=ink, width=w)
    d.line([rp[0], rp[1]], fill=ink, width=w)
    d.line([spine_top, spine_bot], fill=ink, width=w)
    for q in (lp[0], lp[1], rp[0], rp[1], spine_top, spine_bot):     # round the corners
        d.ellipse([q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2], fill=ink)
    # roof above the book
    apex = (cx, cy - s * 0.78)
    d.line([(cx - s * 0.78, cy - s * 0.16), apex, (cx + s * 0.78, cy - s * 0.16)], fill=ink, width=w,
           joint="curve")
    for p in ((cx - s * 0.78, cy - s * 0.16), apex, (cx + s * 0.78, cy - s * 0.16)):
        d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=ink)
    # spark: the child's idea, sitting in the gable
    r = s * 0.15
    d.ellipse([cx - r, cy - s * 0.42 - r, cx + r, cy - s * 0.42 + r], fill=accent)


def chalk_texture(img, amount=0, seed=7):
    if not amount:
        return img
    import random
    rnd = random.Random(seed)
    px = img.load()
    W, H = img.size
    for _ in range(W * H // 60):
        x, y = rnd.randrange(W), rnd.randrange(H)
        r, g, b = px[x, y][:3]
        k = rnd.randint(-amount, amount)
        px[x, y] = (max(0, min(255, r + k)), max(0, min(255, g + k)), max(0, min(255, b + k)))
    return img


def clouds(im, spots):
    """Soft anime clouds: clusters of white ellipses, slightly blurred."""
    W, H = im.size
    layer = Image.new("RGBA", im.size, (255, 255, 255, 0))
    d = ImageDraw.Draw(layer)
    for fx, fy, k in spots:
        cx, cy, r = fx * W, fy * H, k * W
        for dx, dy, rr in ((-1.1, 0.25, 0.62), (-0.45, -0.2, 0.85), (0.35, -0.05, 0.78),
                           (1.0, 0.3, 0.6), (0, 0.42, 0.7)):
            R = rr * r
            d.ellipse([cx + dx * r - R, cy + dy * r - R, cx + dx * r + R, cy + dy * r + R],
                      fill=(255, 255, 255, 235))
    layer = layer.filter(ImageFilter.GaussianBlur(W / 400))
    im.paste(layer, (0, 0), layer)
    return im


def slate(w, h, cloud=True):
    if not SKY:
        return Image.new("RGB", (w, h), DARK)
    (r0, g0, b0), (r1, g1, b1) = SKY
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / (h - 1)
        d.line([(0, y), (w, y)], fill=(int(r0 + (r1 - r0) * k), int(g0 + (g1 - g0) * k),
                                       int(b0 + (b1 - b0) * k)))
    if cloud:
        clouds(im, [(0.86, 0.06, 0.09), (0.18, 1.0, 0.12)] if h > w else [(0.82, 0.1, 0.1),
                                                                          (0.15, 0.98, 0.12)])
    return im


def paper(w, h):
    return Image.new("RGB", (w, h), LIGHT)


def wordmark(d, x, y, size, ink=None, anchor="ma"):
    ink = ink or ON_DARK
    f = font(HEAD, size)
    d.text((x, y), "Parent Pathshala", font=f, fill=ink, anchor=anchor)


# ---------------- assets ----------------

def profile_picture():
    S = 1080
    im = slate(S, S, cloud=False)
    d = ImageDraw.Draw(im)
    mark(d, S / 2, S / 2 + 40, 300)     # neutral: the mark only, no characters
    return im


def logo_sheet():
    W, H = 1600, 900
    im = paper(W, H)
    d = ImageDraw.Draw(im)
    tile = slate(360, 360)
    td = ImageDraw.Draw(tile)
    mark(td, 180, 195, 110)
    m = Image.new("L", (360, 360), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 359, 359], fill=255)
    im.paste(tile, (90, 90), m)
    mark(d, 640, 270, 110, ink=DARK, accent=ACCENT if THEME != "neon" else DARK)
    d.text((820, 210), "Parent Pathshala", font=font(HEAD, 84), fill=DARK)
    d.text((824, 330), "Raising kids in the AI age", font=font(BODY, 34), fill=MUTED)
    t = THEMES[THEME]
    sw = list(zip([DARK, ACCENT, LIGHT, t["MUTED"] if THEME != "primary" else INK], t["names"]))
    for i, (c, lab) in enumerate(sw):
        x = 90 + i * 290
        d.rounded_rectangle([x, 560, x + 250, 700], 18, fill=c, outline=(220, 212, 198), width=2)
        d.text((x, 720), lab, font=font(BODY, 24), fill=INK)
    d.text((90, 790), "Headlines: Bricolage Grotesque ExtraBold  ·  Body: Bricolage Grotesque  ·  తెలుగు: Noto Sans Telugu",
           font=font(BODY, 26), fill=INK)
    return im


HIGHLIGHTS = [
    ("start", "Start", "★"),
    ("firstbell", "FirstBell", "bell"),
    ("schools", "Schools", "book"),
    ("mind", "Child Mind", "heart"),
    ("ai", "AI & Screens", "screen"),
    ("parents", "Parent Life", "home"),
]


def icon(d, kind, cx, cy, s, col):
    w = max(6, int(s * 0.12))
    if kind == "★":
        pts = []
        for i in range(10):
            r = s if i % 2 == 0 else s * 0.45
            a = -math.pi / 2 + i * math.pi / 5
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d.polygon(pts, fill=col)
    elif kind == "bell":
        d.chord([cx - s * 0.8, cy - s, cx + s * 0.8, cy + s * 0.9], 180, 360, fill=col)
        d.rectangle([cx - s * 0.8, cy - s * 0.05, cx + s * 0.8, cy + s * 0.45], fill=col)
        d.rounded_rectangle([cx - s, cy + s * 0.4, cx + s, cy + s * 0.62], 8, fill=col)
        d.ellipse([cx - s * 0.2, cy + s * 0.62, cx + s * 0.2, cy + s * 1.0], fill=col)
    elif kind == "book":
        mark(d, cx, cy + s * 0.1, s, ink=col, accent=col)
    elif kind == "heart":
        r = s * 0.52
        d.ellipse([cx - 2 * r + s * 0.08, cy - s * 0.7, cx + s * 0.08, cy - s * 0.7 + 2 * r], fill=col)
        d.ellipse([cx - s * 0.08, cy - s * 0.7, cx + 2 * r - s * 0.08, cy - s * 0.7 + 2 * r], fill=col)
        d.polygon([(cx - s * 0.955, cy - s * 0.22), (cx + s * 0.955, cy - s * 0.22), (cx, cy + s)], fill=col)
    elif kind == "screen":
        d.rounded_rectangle([cx - s, cy - s * 0.7, cx + s, cy + s * 0.5], 14, outline=col, width=w)
        d.line([(cx, cy + s * 0.5), (cx, cy + s * 0.8)], fill=col, width=w)
        d.line([(cx - s * 0.45, cy + s * 0.85), (cx + s * 0.45, cy + s * 0.85)], fill=col, width=w)
        d.text((cx, cy - s * 0.1), "AI", font=font(HEAD, s * 0.75), fill=col, anchor="mm")
    elif kind == "home":
        d.polygon([(cx - s, cy - s * 0.05), (cx, cy - s), (cx + s, cy - s * 0.05)], fill=col)
        d.rectangle([cx - s * 0.72, cy - s * 0.1, cx + s * 0.72, cy + s * 0.85], fill=col)
        d.rectangle([cx - s * 0.18, cy + s * 0.3, cx + s * 0.18, cy + s * 0.85], fill=DARK)


def highlight(kind):
    S = 1080
    im = slate(S, S, cloud=False)
    d = ImageDraw.Draw(im)
    disc = {"★": SUN, "bell": BOLD["raspberry"][0], "book": COBALT, "heart": BOLD["raspberry"][0],
            "screen": COBALT, "home": BOLD["leaf"][0]}[kind] if ROUNDED else None
    if disc:
        d.ellipse([S / 2 - 400, S / 2 - 400, S / 2 + 400, S / 2 + 400], fill=disc, outline=(255, 255, 255),
                  width=24)
        col = (18, 38, 82) if disc == SUN else (255, 255, 255)
        icon(d, kind, S / 2, S / 2, 230, col)
        return im
    icon(d, kind, S / 2, S / 2, 230, ACCENT if kind in ("★", "bell") else ON_DARK)
    return im


def reel_cover(title, sub=None, tag=None, te=None, cast=None):
    """1080x1920. Text sits inside the centre 1080x1440 so the 3:4 grid crop keeps it."""
    W, H = 1080, 1920
    im = slate(W, H)
    d = ImageDraw.Draw(im)
    probe = ImageDraw.Draw(Image.new("RGB", (W, H)))
    hgt = 140 + len(wrap(probe, title, font(HEAD, 112), 900)) * 112 * 1.12
    if te:
        hgt += 20 + len(wrap(probe, te, font(TE_HAND, 96), 900)) * 96 * 1.15
    if sub:
        hgt += 40 + len(wrap(probe, sub, font(BODY, 40), 860)) * 52
    top = (640 if cast else 880) - hgt / 2
    if cast:
        put_cast(im, cast, 1470)
        d = ImageDraw.Draw(im)
    if tag:
        f = font(BODY_B, 34)
        tw = d.textlength(tag, font=f)
        tcol = BOLD["raspberry"][0] if ROUNDED else ACCENT
        d.rounded_rectangle([W / 2 - tw / 2 - 28, top, W / 2 + tw / 2 + 28, top + 64], 32, fill=tcol)
        d.text((W / 2, top + 32), tag, font=f, fill=(255, 255, 255) if ROUNDED else DARK, anchor="mm")
    y = block(d, W / 2, top + 140, title, font(HEAD, 104), ON_DARK, 900, 1.12, "ma")
    if te:
        y = block(d, W / 2, y + 20, te, font(TE_HAND, 72), ACC_TXT, 900, 1.3, "ma")
    if sub:
        block(d, W / 2, y + 40, sub, font(BODY, 40), SUB, 860, 1.3, "ma")
    if not cast:
        mark(d, W / 2, 1520, 46)
    d.text((W / 2, 1530 if cast else 1600), "@parentpathshala", font=font(BODY, 34), fill=SUB, anchor="ma")
    return im


# ---- carousel 1080x1350 ----

def slide(n, total, head, body=None, items=None, ground="paper", foot=None, big=None, cast=None):
    W, H = 1080, 1350
    dark = ground == "slate"
    if ground in BOLD:
        g, txt, acc = BOLD[ground]
        im = Image.new("RGB", (W, H), g)
    else:
        im = slate(W, H) if dark else paper(W, H)
    if cast:
        put_cast(im, cast, H - 120)
    d = ImageDraw.Draw(im)
    fg = ON_DARK if dark else INK
    hc = ON_DARK if dark else INK
    sub = SUB if dark else MUTED
    if ground in BOLD:
        fg = hc = sub = txt
    bar = acc if ground in BOLD else (ACCENT if dark else ACCENT_L)
    # header strip
    mark(d, 150, 112, 30, ink=hc, accent=bar)
    d.text((200, 96), "Parent Pathshala", font=font(HEAD, 34), fill=hc)
    d.text((W - 130, 100), f"{n}/{total}", font=font(BODY, 28), fill=sub, anchor="ra")
    d.rounded_rectangle([130, 166, 270, 182], 8 if ROUNDED else 0, fill=bar)
    y = 300
    if big:
        y = block(d, 130, y, big, font(HEAD, 150), ACC_TXT if dark else ACCENT_L, 820, 1.0)
        y += 10
    y = block(d, 130, y, head, font(HEAD, 92 if n > 1 else 112), hc, 820, 1.1)
    y += 50
    if body:
        y = block(d, 130, y, body, font(BODY, 48), fg, 820, 1.4) + 30
    if items:
        f = font(BODY, 48)
        for it in items:
            (d.ellipse if ROUNDED else d.rectangle)([130, y + 26, 152, y + 48], fill=bar)
            y = block(d, 180, y, it, f, fg, 770, 1.35) + 22
    if foot:
        fc = bar if ground in BOLD else (ACCENT_L if not dark else ACC_TXT)
        block(d, 130, H - 240, foot, font(BODY_B, 44), fc, 450 if cast else 820, 1.3)
    if n < total:
        d.text((W - 190, H - 90), "swipe", font=font(HEAD, 40), fill=sub, anchor="rs")
        ax, ay = W - 170, H - 104
        d.line([(ax, ay), (ax + 40, ay)], fill=sub, width=5)
        d.line([(ax + 24, ay - 14), (ax + 40, ay), (ax + 24, ay + 14)], fill=sub, width=5, joint="curve")
    else:
        d.text((W - 130, H - 90), "save · share", font=font(HEAD, 40), fill=sub, anchor="rs")
    return im


def carousel_firstbell():
    s = [
        dict(head="What do parents actually pay for school?",
             body="Nobody tells you. So let's find out, together.", ground="slate",
             cast=[("amma", "worried", "chin", 350, 720, False), ("chinni", "wow", "stand", 260, 890, True)]),
        dict(head="The fee on the website is only the start.",
             items=["Admission and one-time fees", "Term fees, every term", "Books and uniform",
                    "School bus", "Activities and trips"]),
        dict(head="Asking other parents is awkward.",
             body="And one family's number tells you very little. You need many, from the same "
                  "school, class and board.", ground="sun",
             cast=[("amma", "think", "chin", 400, 820, True)]),
        dict(head="So I built FirstBell.",
             body="A free, anonymous survey for Hyderabad parents. Tell us what you really pay at "
                  "your child's school. Takes about 3 minutes.", foot="firstbell.page", ground="slate",
             cast=[("nanna", "smile", "point", 400, 830, True)]),
        dict(head="Your name never enters it.", ground="raspberry",
             items=["No name, no phone, no login", "Figures stay hidden until enough parents of the "
                    "same school, class and board have answered", "A typical figure shows only "
                    "from 5 parents up"]),
        dict(head="Not just fees.",
             body="Bus time, what the school arranges for safety, food, homework, the school day.",
             foot="No ratings. No rankings. Only what parents reported.",
             cast=[("chinni", "happy", "wave", 320, 840, False)]),
        dict(head="Hyderabad parent? Add your school.",
             body="Not in Hyderabad? Send this to someone who is.", foot="Link in bio · firstbell.page",
             ground="cobalt",
             cast=[("amma", "happy", "wave", 400, 570, True), ("chinni", "happy", "stand", 290, 735, False),
                   ("nanna", "happy", "wave", 400, 900, False)]),
    ]
    return [slide(i + 1, len(s), **kw) for i, kw in enumerate(s)]


def compare(names=None):
    """One row per theme: profile, cover, cover slide, list slide, CTA slide."""
    rows = []
    for name in names or THEMES:
        set_theme(name)
        slides = carousel_firstbell()
        ims = [profile_picture(), reel_cover(title="What do Hyderabad parents really pay?", tag="FirstBell",
                                             te="మనకోసం  మీకోసం"), slides[0], slides[1], slides[6]]
        h = 640
        th = [im.resize((int(im.width * h / im.height), h), Image.LANCZOS) for im in ims]
        row = Image.new("RGB", (sum(t.width for t in th) + 20 * len(th) + 200, h), (236, 236, 236))
        d = ImageDraw.Draw(row)
        d.text((20, h / 2), name, font=font(HEAD, 44), fill=(20, 20, 20), anchor="lm")
        x = 200
        for t in th:
            row.paste(t, (x, 0))
            x += t.width + 20
        rows.append(row)
    W = max(r.width for r in rows)
    sheet = Image.new("RGB", (W, sum(r.height + 30 for r in rows)), (236, 236, 236))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height + 30
    os.makedirs(OUT, exist_ok=True)
    sheet.save(os.path.join(OUT, "palette_compare%s.jpg" % ("" if not names else "_2")), quality=88)
    print("wrote palette_compare.jpg")


def main(theme=None):
    if theme:
        set_theme(theme)
    os.makedirs(OUT, exist_ok=True)
    profile_picture().save(os.path.join(OUT, "profile_picture.png"))
    logo_sheet().save(os.path.join(OUT, "brand_sheet.png"))
    cast_mod.cast_sheet(os.path.join(OUT, "cast_sheet.png"))
    for key, label, kind in HIGHLIGHTS:
        highlight(kind).save(os.path.join(OUT, f"highlight_{key}.png"))
    covers = {
        "cover_01_welcome": dict(title="Raising kids in the AI age", tag="Start here",
                                 te="మన పిల్లల కోసం", sub="Parenting · Child mind · Schools · AI",
                                 cast=[("amma", "happy", "wave", 470, 330, False), ("chinni", "happy", "stand", 340, 540, False),
                                       ("nanna", "smile", "wave", 470, 750, True)]),
        "cover_02_firstbell_reel": dict(title="What do Hyderabad parents really pay?", tag="FirstBell",
                                        te="మనకోసం  మీకోసం",
                                        cast=[("amma", "think", "chin", 470, 440, False),
                                              ("chinni", "wow", "stand", 340, 660, True)]),
        "cover_04_firstbell_ad": dict(title="Fees are only half the story", tag="FirstBell",
                                      te="మార్పు కోసం  మొదటి బెల్",
                                      cast=[("nanna", "smile", "point", 470, 470, False),
                                            ("chinni", "happy", "wave", 340, 700, True)]),
        "cover_08_firstbell_full": dict(title="Fill FirstBell with me, every section", tag="FirstBell",
                                        sub="Full walkthrough · Telugu",
                                        cast=[("amma", "smile", "point", 470, 470, False),
                                              ("chinni", "smile", "stand", 340, 690, True)]),
    }
    for name, kw in covers.items():
        reel_cover(**kw).save(os.path.join(OUT, name + ".png"))
    for i, im in enumerate(carousel_firstbell(), 1):
        im.save(os.path.join(OUT, f"post03_firstbell_{i:02d}.png"))
    print("wrote", OUT)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "compare":
        compare(sys.argv[2].split(",") if len(sys.argv) > 2 else None)
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else None)
