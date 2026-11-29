"""Parent Pathshala brand kit: logo, profile picture, highlight covers, reel covers, carousels.

    python brand_pp.py            # writes everything to out/parentpathshala/

Palette and type are defined once here; every asset reads them.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "parentpathshala")
FONTS = os.path.join(HERE, "fonts")

# ---- palette: chalkboard slate, chalk cream, marigold, brick ----
SLATE = (30, 58, 52)        # #1E3A34  ground for the mark and covers
SLATE_L = (44, 82, 73)      # #2C5249  card on slate
CREAM = (251, 246, 236)     # #FBF6EC  paper ground, chalk on slate
MARIGOLD = (243, 164, 59)   # #F3A43B  the one accent: highlights, CTAs
BRICK = (200, 85, 61)       # #C8553D  sparingly: "watch out" points
INK = (30, 33, 36)          # #1E2124  text on cream
MUTED = (110, 104, 94)

HEAD = "Kalam-Bold.ttf"           # headlines: chalk handwriting, same hand as the reels
BODY = "NotoSansTelugu-Regular.ttf"   # body Latin + Telugu
BODY_B = "NotoSansTelugu-Bold.ttf"
TE_HAND = "Gurajada.ttf"          # Telugu headlines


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
    d.rounded_rectangle([x0, y0, x1, y1], radius=(y1 - y0) // 3, fill=MARIGOLD)


# ---- the mark: an open book whose top forms a schoolhouse roof, with a marigold spark ----

def mark(d, cx, cy, s, ink=CREAM, accent=MARIGOLD):
    """s ~ half-width of the mark."""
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
    # roof above the book
    apex = (cx, cy - s * 0.78)
    d.line([(cx - s * 0.78, cy - s * 0.16), apex, (cx + s * 0.78, cy - s * 0.16)], fill=ink, width=w,
           joint="curve")
    for p in ((cx - s * 0.78, cy - s * 0.16), apex, (cx + s * 0.78, cy - s * 0.16)):
        d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=ink)
    # spark: the child's idea, sitting in the gable
    r = s * 0.15
    d.ellipse([cx - r, cy - s * 0.42 - r, cx + r, cy - s * 0.42 + r], fill=accent)


def chalk_texture(img, amount=10, seed=7):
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


def slate(w, h):
    return chalk_texture(Image.new("RGB", (w, h), SLATE))


def paper(w, h):
    return chalk_texture(Image.new("RGB", (w, h), CREAM), 5)


def wordmark(d, x, y, size, ink=CREAM, anchor="ma"):
    f = font(HEAD, size)
    d.text((x, y), "Parent Pathshala", font=f, fill=ink, anchor=anchor)


# ---------------- assets ----------------

def profile_picture():
    S = 1080
    im = slate(S, S)
    d = ImageDraw.Draw(im)
    mark(d, S / 2, S / 2 + 40, 300)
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
    mark(d, 640, 270, 110, ink=SLATE)
    d.text((820, 210), "Parent Pathshala", font=font(HEAD, 92), fill=SLATE)
    d.text((824, 330), "Raising kids in the AI age", font=font(BODY, 34), fill=MUTED)
    sw = [(SLATE, "Slate #1E3A34"), (CREAM, "Chalk #FBF6EC"), (MARIGOLD, "Marigold #F3A43B"),
          (BRICK, "Brick #C8553D"), (INK, "Ink #1E2124")]
    for i, (c, lab) in enumerate(sw):
        x = 90 + i * 290
        d.rounded_rectangle([x, 560, x + 250, 700], 18, fill=c, outline=(220, 212, 198), width=2)
        d.text((x, 720), lab, font=font(BODY, 24), fill=INK)
    d.text((90, 790), "Headlines: Kalam Bold  ·  Body: Noto Sans  ·  తెలుగు: Gurajada / Noto Sans Telugu",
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
        d.rectangle([cx - s * 0.18, cy + s * 0.3, cx + s * 0.18, cy + s * 0.85], fill=SLATE)


def highlight(kind):
    S = 1080
    im = slate(S, S)
    d = ImageDraw.Draw(im)
    icon(d, kind, S / 2, S / 2, 230, MARIGOLD if kind == "★" else CREAM)
    return im


def reel_cover(title, sub=None, tag=None, te=None):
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
    top = 880 - hgt / 2
    if tag:
        f = font(BODY_B, 34)
        tw = d.textlength(tag, font=f)
        d.rounded_rectangle([W / 2 - tw / 2 - 28, top, W / 2 + tw / 2 + 28, top + 64], 32, fill=MARIGOLD)
        d.text((W / 2, top + 32), tag, font=f, fill=SLATE, anchor="mm")
    y = block(d, W / 2, top + 140, title, font(HEAD, 112), CREAM, 900, 1.12, "ma")
    if te:
        y = block(d, W / 2, y + 20, te, font(TE_HAND, 96), MARIGOLD, 900, 1.15, "ma")
    if sub:
        block(d, W / 2, y + 40, sub, font(BODY, 40), (200, 214, 206), 860, 1.3, "ma")
    mark(d, W / 2, 1520, 46)
    d.text((W / 2, 1600), "@parentpathshala", font=font(BODY, 34), fill=(200, 214, 206), anchor="ma")
    return im


# ---- carousel 1080x1350 ----

def slide(n, total, head, body=None, items=None, ground="paper", foot=None, big=None):
    W, H = 1080, 1350
    dark = ground == "slate"
    im = slate(W, H) if dark else paper(W, H)
    d = ImageDraw.Draw(im)
    fg = CREAM if dark else INK
    hc = CREAM if dark else SLATE
    sub = (200, 214, 206) if dark else MUTED
    # header strip
    mark(d, 110, 112, 30, ink=hc, accent=MARIGOLD)
    d.text((160, 96), "Parent Pathshala", font=font(HEAD, 34), fill=hc)
    d.text((W - 90, 100), f"{n}/{total}", font=font(BODY, 28), fill=sub, anchor="ra")
    y = 300
    if big:
        y = block(d, 90, y, big, font(HEAD, 150), MARIGOLD, 900, 1.0)
        y += 10
    y = block(d, 90, y, head, font(HEAD, 96 if n > 1 else 120), hc, 900, 1.1)
    y += 50
    if body:
        y = block(d, 90, y, body, font(BODY, 50), fg, 900, 1.4) + 30
    if items:
        f = font(BODY, 48)
        for it in items:
            d.ellipse([90, y + 26, 112, y + 48], fill=MARIGOLD)
            y = block(d, 145, y, it, f, fg, 845, 1.35) + 22
    if foot:
        block(d, 90, H - 240, foot, font(BODY_B, 44), BRICK if not dark else MARIGOLD, 900, 1.3)
    if n < total:
        d.text((W - 150, H - 90), "swipe", font=font(HEAD, 40), fill=sub, anchor="rs")
        ax, ay = W - 130, H - 104
        d.line([(ax, ay), (ax + 40, ay)], fill=sub, width=5)
        d.line([(ax + 24, ay - 14), (ax + 40, ay), (ax + 24, ay + 14)], fill=sub, width=5, joint="curve")
    else:
        d.text((W - 90, H - 90), "save · share", font=font(HEAD, 40), fill=sub, anchor="rs")
    return im


def carousel_firstbell():
    s = [
        dict(head="What do parents actually pay for school?",
             body="Nobody tells you. So let's find out, together.", ground="slate"),
        dict(head="The fee on the website is only the start.",
             items=["Admission and one-time fees", "Term fees, every term", "Books and uniform",
                    "School bus", "Activities and trips"]),
        dict(head="Asking other parents is awkward.",
             body="And one family's number tells you very little. You need many, from the same "
                  "school, class and board."),
        dict(head="So I built FirstBell.",
             body="A free, anonymous survey for Hyderabad parents. Tell us what you really pay at "
                  "your child's school. Takes about 3 minutes.", foot="firstbell.page"),
        dict(head="Your name never enters it.",
             items=["No name, no phone, no login", "Figures stay hidden until enough parents of the "
                    "same school, class and board have answered", "A typical figure shows only "
                    "from 5 parents up"]),
        dict(head="Not just fees.",
             body="Bus time, what the school arranges for safety, food, homework, the school day.",
             foot="No ratings. No rankings. Only what parents reported."),
        dict(head="Hyderabad parent? Add your school.",
             body="Not in Hyderabad? Send this to someone who is. Every answer helps the next "
                  "family decide with real numbers.", foot="Link in bio · firstbell.page",
             ground="slate"),
    ]
    return [slide(i + 1, len(s), **kw) for i, kw in enumerate(s)]


def main():
    os.makedirs(OUT, exist_ok=True)
    profile_picture().save(os.path.join(OUT, "profile_picture.png"))
    logo_sheet().save(os.path.join(OUT, "brand_sheet.png"))
    for key, label, kind in HIGHLIGHTS:
        highlight(kind).save(os.path.join(OUT, f"highlight_{key}.png"))
    covers = {
        "cover_01_welcome": dict(title="Raising kids in the AI age", tag="Start here",
                                 te="మన పిల్లల కోసం", sub="Parenting · Child mind · Schools · AI"),
        "cover_02_firstbell_reel": dict(title="What do Hyderabad parents really pay?", tag="FirstBell",
                                        te="మనకోసం, మీకోసం"),
        "cover_04_firstbell_ad": dict(title="Fees are only half the story", tag="FirstBell",
                                      te="మార్పు కోసం, మొదటి బెల్"),
        "cover_08_firstbell_full": dict(title="Fill FirstBell with me, every section", tag="FirstBell",
                                        sub="Full walkthrough · Telugu"),
    }
    for name, kw in covers.items():
        reel_cover(**kw).save(os.path.join(OUT, name + ".png"))
    for i, im in enumerate(carousel_firstbell(), 1):
        im.save(os.path.join(OUT, f"post03_firstbell_{i:02d}.png"))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
