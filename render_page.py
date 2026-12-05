"""Saturday 5 December 2026 - eleven pictures of the day, one poster.

A lead story carries the page, ten cards follow it, every card names its region,
its field and when in the day the news broke.  All marks are geometry drawn from
the reporting listed at the foot; no network, no clock, no randomness, so two
runs write the same bytes.  The page is drawn at twice its final size and
sampled down, which is what keeps the shapes clean at the 1024 px the gate reads.
"""

import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

SIDE = 1024
SS = 2
W = SIDE * SS

BG = "#0b1120"
CARD = "#141d2f"
HERO = "#18233a"
EDGE = "#26324a"
CREAM = "#f4ecdc"
MUTED = "#98a5bd"
DIM = "#6f7c94"
RED = "#e4574c"
AMBER = "#f0a83c"
CYAN = "#56b8cc"
GREEN = "#6ec07e"
WHITE = "#ffffff"

FACES = {
    "bold": "/usr/share/fonts/opentype/urw-base35/NimbusSans-Bold.otf",
    "sans": "/usr/share/fonts/opentype/urw-base35/NimbusSans-Regular.otf",
    "narrow": "/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-Bold.otf",
    "dejavu": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
}

_FONTS = {}


def face(kind, px):
    px = max(6, int(round(px * SS)))
    key = (kind, px)
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(FACES[kind], px)
    return _FONTS[key]


canvas = Image.new("RGB", (W, W), BG)
pen = ImageDraw.Draw(canvas)
MAIN_PEN = pen


def paint_clipped(x0, y0, x1, y1, fn, acc):
    """Draw one pictogram on its own layer and keep only what falls inside the card."""
    global pen
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    pen = ImageDraw.Draw(layer)
    fn(x0, y0, x1, y1, acc)
    pen = MAIN_PEN
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).rounded_rectangle(box(x0, y0, x1, y1), radius=14 * SS, fill=255)
    canvas.paste(layer, (0, 0), ImageChops.multiply(mask, layer.split()[3]))


def P(x, y):
    return (x * SS, y * SS)


def box(x0, y0, x1, y1):
    return [x0 * SS, y0 * SS, x1 * SS, y1 * SS]


def text(x, y, s, kind="sans", px=20, fill=CREAM, anchor="la", track=0.0):
    f = face(kind, px)
    if not track:
        pen.text(P(x, y), s, font=f, fill=fill, anchor=anchor)
        return pen.textlength(s, font=f) / SS
    total = sum(pen.textlength(ch, font=f) + track * SS for ch in s) - track * SS
    cx = x * SS
    if anchor == "ra":
        cx -= total
    elif anchor == "ma":
        cx -= total / 2
    for ch in s:
        pen.text((cx, y * SS), ch, font=f, fill=fill, anchor="la")
        cx += pen.textlength(ch, font=f) + track * SS
    return total / SS


def measure(s, kind, px, track=0.0):
    f = face(kind, px)
    if not track:
        return pen.textlength(s, font=f) / SS
    return sum(pen.textlength(ch, font=f) for ch in s) / SS + track * (len(s) - 1)


def wrap(s, kind, px, maxw, track=0.0):
    words, lines, cur = s.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if measure(trial, kind, px, track) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def panel(x0, y0, x1, y1, fill=CARD, hero=False):
    pen.rounded_rectangle(box(x0, y0, x1, y1), radius=14 * SS, fill=fill,
                          outline=EDGE, width=2 * SS)


def star(cx, cy, r_out, r_in, points, fill, rot=0.0):
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = rot + i * math.pi / points
        pts.append(((cx + r * math.cos(a)) * SS, (cy + r * math.sin(a)) * SS))
    pen.polygon(pts, fill=fill)


def burst(cx, cy, r, fill, spikes=9, inner=0.42):
    star(cx, cy, r, r * inner, spikes, fill, rot=-1.5708)


def sun(cx, cy, r, fill, rays=12, ray_len=1.5, w=3.0):
    for i in range(rays):
        a = i * 2 * math.pi / rays
        pen.line([P(cx + r * 1.16 * math.cos(a), cy + r * 1.16 * math.sin(a)),
                  P(cx + r * ray_len * math.cos(a), cy + r * ray_len * math.sin(a))],
                 fill=fill, width=int(w * SS))
    pen.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=fill)


def arrow(x0, y0, x1, y1, fill, w=4.0, head=9.0):
    pen.line([P(x0, y0), P(x1, y1)], fill=fill, width=int(w * SS))
    a = math.atan2(y1 - y0, x1 - x0)
    for s in (2.6, -2.6):
        pen.line([P(x1, y1), P(x1 - head * math.cos(a + s / 6), y1 - head * math.sin(a + s / 6))],
                 fill=fill, width=int(w * SS))


def skyline(x0, base, w, h, towers, col="#1d2740", win=AMBER):
    for fx, fh, fw in towers:
        bx = x0 + w * fx
        pen.rectangle(box(bx, base - h * fh, bx + w * fw, base), fill=col)
    if win:
        for fx, fh, fw in towers:
            bx = x0 + w * fx
            rows = max(1, int(fh * h // 26))
            for r in range(rows):
                for c in range(2):
                    yy = base - h * fh + 8 + r * 18
                    if yy > base - 8:
                        break
                    pen.rectangle(box(bx + 5 + c * 12, yy, bx + 11 + c * 12, yy + 6), fill=win)


# ---------------------------------------------------------------- pictograms

def p_kyiv(x0, y0, x1, y1, acc):
    """Missiles over a city: trails in from the top right, one block cut open."""
    w, h = x1 - x0, y1 - y0
    base = y1 - 8
    pen.rectangle(box(x0, base, x1, y1), fill="#101a2b")
    skyline(x0, base, w, h,
            [(0.02, 0.34, 0.09), (0.13, 0.52, 0.08), (0.23, 0.30, 0.10),
             (0.35, 0.66, 0.09), (0.46, 0.44, 0.08), (0.56, 0.72, 0.09),
             (0.67, 0.38, 0.08), (0.77, 0.58, 0.09), (0.88, 0.42, 0.09)])
    # the block that took the hit: cut, burning
    pen.polygon([P(x0 + w * 0.35, base), P(x0 + w * 0.35, base - h * 0.66),
                 P(x0 + w * 0.40, base - h * 0.50), P(x0 + w * 0.44, base - h * 0.72),
                 P(x0 + w * 0.44, base)], fill="#0b1120")
    burst(x0 + w * 0.40, base - h * 0.60, w * 0.055, acc, spikes=8, inner=0.35)
    # trails
    for k, (sx, sy, ex, ey) in enumerate(((0.98, 0.00, 0.47, 0.36), (0.86, 0.02, 0.44, 0.30),
                                          (0.74, 0.06, 0.30, 0.40))):
        pen.line([P(x0 + w * sx, y0 + h * sy), P(x0 + w * ex, y0 + h * ey)],
                 fill=acc if k == 0 else "#8c332c", width=int(2.4 * SS))
        # the nose of the missile
        ang = math.atan2((0.36 - sy), (ex - sx))
        tipx, tipy = x0 + w * ex, y0 + h * ey
        pen.polygon([P(tipx, tipy),
                     P(tipx - 9 * math.cos(ang - 0.35), tipy - 9 * math.sin(ang - 0.35)),
                     P(tipx - 9 * math.cos(ang + 0.35), tipy - 9 * math.sin(ang + 0.35))],
                    fill=acc if k == 0 else "#8c332c")
    # smoke
    for k in range(3):
        pen.ellipse(box(x0 + w * (0.36 + 0.05 * k), base - h * (0.70 + 0.05 * k),
                        x0 + w * (0.44 + 0.05 * k), base - h * (0.58 + 0.05 * k)),
                    fill="#33405c")


def p_riyadh(x0, y0, x1, y1, acc):
    """A capital at night: a flash low on the horizon, shock rings above it."""
    w, h = x1 - x0, y1 - y0
    base = y1 - 8
    pen.rectangle(box(x0, base, x1, y1), fill="#101a2b")
    skyline(x0, base, w, h,
            [(0.02, 0.26, 0.08), (0.12, 0.40, 0.07), (0.62, 0.34, 0.08),
             (0.72, 0.24, 0.07), (0.83, 0.44, 0.08), (0.93, 0.30, 0.07)],
            win=None)
    # the pointed tower, intact, to one side
    pen.polygon([P(x0 + w * 0.33, base), P(x0 + w * 0.40, base - h * 0.86),
                 P(x0 + w * 0.47, base)], fill="#233050")
    pen.ellipse(box(x0 + w * 0.372, base - h * 0.74, x0 + w * 0.428, base - h * 0.64), fill=acc)
    # flash on the horizon
    burst(x0 + w * 0.72, base - h * 0.14, w * 0.16, acc, spikes=7, inner=0.30)
    pen.ellipse(box(x0 + w * 0.56, base - h * 0.18, x0 + w * 0.88, base + h * 0.04), fill="#3a2a26")
    for r in (0.20, 0.30, 0.40):
        pen.arc(box(x0 + w * 0.72 - w * r, base - h * 0.14 - w * r * 0.75,
                    x0 + w * 0.72 + w * r, base - h * 0.14 + w * r * 0.75),
                180, 360, fill="#43516f", width=int(1.6 * SS))


def p_hormuz(x0, y0, x1, y1, acc):
    """A tanker burning in a narrow strait; ships turning away from it."""
    w, h = x1 - x0, y1 - y0
    pen.polygon([P(x0, y0 + h * 0.06), P(x0 + w * 0.26, y0 + h * 0.30),
                 P(x0 + w * 0.30, y0 + h * 0.52), P(x0, y0 + h * 0.62)], fill="#1b2540")
    pen.polygon([P(x1, y1 - h * 0.04), P(x1 - w * 0.24, y0 + h * 0.78),
                 P(x1 - w * 0.30, y0 + h * 0.50), P(x1, y0 + h * 0.38)], fill="#1b2540")
    for k in range(3):
        yy = y0 + h * (0.46 + 0.10 * k)
        pen.line([P(x0 + w * 0.36, yy), P(x0 + w * 0.62, yy)], fill=EDGE, width=int(1.2 * SS))
    hx, hy = x0 + w * 0.50, y0 + h * 0.62
    pen.polygon([P(hx - w * 0.22, hy - h * 0.03), P(hx + w * 0.20, hy - h * 0.03),
                 P(hx + w * 0.15, hy + h * 0.08), P(hx - w * 0.18, hy + h * 0.08)], fill=CREAM)
    pen.rectangle(box(hx + w * 0.07, hy - h * 0.14, hx + w * 0.14, hy - h * 0.03), fill=CREAM)
    burst(hx + w * 0.01, hy - h * 0.13, w * 0.10, acc, spikes=9, inner=0.36)
    for k in range(2):
        pen.line([P(hx + w * 0.01, hy - h * 0.13), P(hx + w * (0.0 + 0.02 * k), hy - h * 0.24)],
                 fill="#43516f", width=int(2 * SS))
    for sx, sy in ((0.10, 0.82), (0.22, 0.90), (0.84, 0.86), (0.92, 0.74)):
        arrow(x0 + w * sx, y0 + h * sy, x0 + w * (sx - 0.05), y0 + h * (sy + 0.10), MUTED, w=1.6, head=5)


def p_nuclear(x0, y0, x1, y1, acc):
    """Two cooling towers, fire at their foot, the trefoil on the stack."""
    w, h = x1 - x0, y1 - y0
    base = y1 - 8

    def tower(cx, scale):
        top_w, waist_w, bot_w = w * 0.15 * scale, w * 0.11 * scale, w * 0.24 * scale
        left = []
        for i in range(11):
            t = i / 10
            y = base - h * 0.74 * scale * t
            half = (bot_w + (top_w - bot_w) * t + (waist_w - bot_w) * 0.6 * math.sin(math.pi * t)) / 2
            left.append((cx - half, y))
        right = [(2 * cx - px, py) for px, py in left]
        pen.polygon([(px * SS, py * SS) for px, py in left + right[::-1]], fill="#1d2740")

    tower(x0 + w * 0.36, 1.0)
    tower(x0 + w * 0.66, 0.78)
    for k, (fx, fh) in enumerate(((0.26, 0.34), (0.40, 0.52), (0.52, 0.38), (0.66, 0.46), (0.80, 0.28))):
        bx = x0 + w * fx
        pen.polygon([P(bx - w * 0.05, base), P(bx, base - h * fh), P(bx + w * 0.05, base)],
                    fill=acc if k % 2 == 0 else "#c8452f")
    tx, ty, r = x0 + w * 0.86, y0 + h * 0.17, w * 0.09
    pen.ellipse(box(tx - r * 0.3, ty - r * 0.3, tx + r * 0.3, ty + r * 0.3), fill=acc)
    for a in (90, 210, 330):
        pen.pieslice(box(tx - r, ty - r, tx + r, ty + r), a - 28, a + 28, fill=acc)


def p_selloff(x0, y0, x1, y1, acc):
    """A chip and the line it dragged down."""
    w, h = x1 - x0, y1 - y0
    cx, cy, s = x0 + w * 0.26, y0 + h * 0.34, w * 0.13
    pen.rectangle(box(cx - s, cy - s, cx + s, cy + s), outline="#3a4763", width=int(2.2 * SS))
    pen.rectangle(box(cx - s * 0.42, cy - s * 0.42, cx + s * 0.42, cy + s * 0.42), fill="#3a4763")
    for k in range(3):
        yy = cy - s * 0.6 + k * s * 0.6
        pen.line([P(cx - s * 1.35, yy), P(cx - s, yy)], fill="#3a4763", width=int(1.8 * SS))
        pen.line([P(cx + s, yy), P(cx + s * 1.35, yy)], fill="#3a4763", width=int(1.8 * SS))
    pts = [(0.06, 0.30), (0.24, 0.44), (0.36, 0.36), (0.52, 0.56), (0.64, 0.50), (0.78, 0.70), (0.92, 0.64)]
    path = [(x0 + w * px, y0 + h * py) for px, py in pts]
    pen.line([(px * SS, py * SS) for px, py in path], fill=acc, width=int(4.2 * SS), joint="curve")
    for px, py in path:
        pen.ellipse(box(px - 3.4, py - 3.4, px + 3.4, py + 3.4), fill=acc)


def p_jobs(x0, y0, x1, y1, acc):
    """A bar chart that steps down and crosses zero."""
    w, h = x1 - x0, y1 - y0
    base = y0 + h * 0.50
    pen.line([P(x0 + w * 0.06, base), P(x1 - w * 0.06, base)], fill=MUTED, width=int(1.8 * SS))
    bars = [(0.10, 0.34, "#3a4763"), (0.26, 0.42, "#3a4763"), (0.42, 0.30, "#3a4763"),
            (0.58, 0.14, "#3a4763"), (0.74, -0.30, acc)]
    for fx, fh, col in bars:
        bx = x0 + w * fx
        pen.rectangle(box(bx, min(base, base - h * fh), bx + w * 0.11, max(base, base - h * fh)), fill=col)
    text(x0 + w * 0.06, base + h * 0.05, "0", "bold", 12, MUTED)


def p_elnino(x0, y0, x1, y1, acc):
    """The Pacific: a warm band on the equator, the sun to one side."""
    w, h = x1 - x0, y1 - y0
    cx, cy, r = x0 + w * 0.44, y0 + h * 0.52, w * 0.30
    pen.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill="#1b2540", outline="#33405c", width=int(2 * SS))
    # the warm band sits on the equator, east of the dateline
    pen.chord(box(cx - r, cy - r * 0.42, cx + r, cy + r * 0.42), 0, 360, fill=acc)
    pen.ellipse(box(cx - r, cy - r, cx + r, cy + r), outline="#33405c", width=int(2 * SS))
    pen.ellipse(box(cx - r, cy - r * 0.42, cx + r, cy + r * 0.42), outline=acc, width=int(2 * SS))
    for k in (-0.55, 0.55):
        pen.line([P(cx - r * 0.92, cy + r * k), P(cx + r * 0.92, cy + r * k)], fill="#2c3a56", width=int(1.4 * SS))
    pen.ellipse(box(cx - r * 0.30, cy - r, cx + r * 0.30, cy + r), outline="#2c3a56", width=int(1.4 * SS))
    sun(x0 + w * 0.86, y0 + h * 0.24, w * 0.075, acc, rays=10, ray_len=1.9, w=2.4)
    for k in range(3):
        yy = y0 + h * (0.80 + 0.05 * k)
        pen.arc(box(x0 + w * (0.32 - 0.04 * k), yy - 5, x0 + w * (0.94 + 0.02 * k), yy + 9),
                190, 350, fill=acc, width=int(1.8 * SS))


def p_heat(x0, y0, x1, y1, acc):
    """A thermometer past 40 and heat coming off the streets."""
    w, h = x1 - x0, y1 - y0
    base = y1 - 8
    skyline(x0, base, w, h * 0.8,
            [(0.02, 0.22, 0.12), (0.16, 0.34, 0.10), (0.28, 0.26, 0.12), (0.42, 0.40, 0.10)],
            win=None)
    for k in range(3):
        pen.arc(box(x0 + w * 0.04, base - h * (0.30 + 0.09 * k), x0 + w * 0.58, base - h * (0.20 + 0.09 * k)),
                195, 345, fill=acc, width=int(1.6 * SS))
    tx, ty = x0 + w * 0.78, y0 + h * 0.52
    pen.rounded_rectangle(box(tx - 9, ty - h * 0.36, tx + 9, ty + h * 0.10), radius=9 * SS,
                          fill="#1b2540", outline=CREAM, width=int(2 * SS))
    pen.ellipse(box(tx - 15, ty + 2, tx + 15, ty + 32), fill=acc)
    pen.rectangle(box(tx - 5, ty - h * 0.16, tx + 5, ty + 10), fill=acc)
    for k in range(5):
        yy = ty - h * 0.30 + k * h * 0.09
        pen.line([P(tx + 12, yy), P(tx + 20, yy)], fill=CREAM, width=int(1.4 * SS))
    text(tx + 12, ty - h * 0.38, "41.7", "bold", 15, acc)


def p_landslide(x0, y0, x1, y1, acc):
    """A hillside giving way above two houses, in rain."""
    w, h = x1 - x0, y1 - y0
    pen.polygon([P(x0 + w * 0.02, y1 - h * 0.06), P(x0 + w * 0.36, y0 + h * 0.14),
                 P(x0 + w * 0.66, y1 - h * 0.06)], fill="#1b2540")
    pen.polygon([P(x0 + w * 0.30, y0 + h * 0.22), P(x0 + w * 0.54, y0 + h * 0.50),
                 P(x0 + w * 0.64, y1 - h * 0.06), P(x0 + w * 0.40, y1 - h * 0.06)], fill=acc)
    pen.polygon([P(x0 + w * 0.30, y0 + h * 0.22), P(x0 + w * 0.40, y0 + h * 0.30),
                 P(x0 + w * 0.34, y0 + h * 0.38)], fill="#f6c98a")
    for hx, hy, tilt in ((0.72, 0.86, 0), (0.86, 0.94, 10)):
        a = math.radians(tilt)
        bw, bh = w * 0.075, h * 0.11
        for poly, col in (([(-bw, 0), (bw, 0), (bw, -bh), (-bw, -bh)], CREAM),
                          ([(-bw - 4, -bh), (0, -bh - 9), (bw + 4, -bh)], "#8c332c")):
            pts = [(hx * w + px * math.cos(a) - py * math.sin(a),
                    hy * h + px * math.sin(a) + py * math.cos(a)) for px, py in poly]
            pen.polygon([((x0 + px) * SS, (y0 + py) * SS) for px, py in pts], fill=col)
    for k in range(6):
        rx = x0 + w * (0.06 + 0.05 * k)
        pen.line([P(rx, y0 + h * 0.02), P(rx - 4, y0 + h * 0.14)], fill="#43516f", width=int(1.4 * SS))


def p_india(x0, y0, x1, y1, acc):
    """A roadside blast beside a convoy on a mountain road."""
    w, h = x1 - x0, y1 - y0
    pen.polygon([P(x0 + w * 0.06, y1 - h * 0.04), P(x0 + w * 0.40, y0 + h * 0.34),
                 P(x0 + w * 0.60, y0 + h * 0.34), P(x0 + w * 0.94, y1 - h * 0.04)], fill="#1b2540")
    for k in range(3):
        yy = y0 + h * (0.46 + 0.16 * k)
        half = w * (0.045 + 0.018 * k)
        pen.line([P(x0 + w * 0.50 - half, yy), P(x0 + w * 0.50 + half, yy)], fill=MUTED, width=int(1.4 * SS))
    burst(x0 + w * 0.30, y0 + h * 0.54, w * 0.13, acc, spikes=10, inner=0.34)
    # a truck, stopped short of it
    bx, by = x0 + w * 0.64, y0 + h * 0.74
    pen.rectangle(box(bx, by - h * 0.10, bx + w * 0.16, by), fill=CREAM)
    pen.rectangle(box(bx + w * 0.11, by - h * 0.17, bx + w * 0.18, by - h * 0.10), fill=CREAM)
    for k in (0.03, 0.12):
        pen.ellipse(box(bx + w * k, by, bx + w * (k + 0.045), by + h * 0.05), fill="#0b1120")


def rot_rect(cx, cy, w, h, deg):
    a = math.radians(deg)
    pts = []
    for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        pts.append((cx + dx * math.cos(a) - dy * math.sin(a),
                    cy + dx * math.sin(a) + dy * math.cos(a)))
    return [P(x, y) for x, y in pts]


def p_bitcoin(x0, y0, x1, y1, acc):
    """A coin going under the line it used to hold."""
    w, h = x1 - x0, y1 - y0
    cx, cy, r = x0 + w * 0.24, y0 + h * 0.38, w * 0.13
    pen.ellipse(box(cx - r, cy - r, cx + r, cy + r), outline=acc, width=int(3 * SS))
    text(cx, cy + 1, "B", "bold", r * 1.15, acc, anchor="mm")
    pts = [(0.06, 0.34), (0.22, 0.30), (0.38, 0.52), (0.52, 0.46), (0.66, 0.72), (0.82, 0.66), (0.94, 0.86)]
    path = [(x0 + w * px, y0 + h * py) for px, py in pts]
    pen.line([P(px, py) for px, py in path], fill=acc, width=int(4 * SS), joint="curve")
    for px, py in path:
        pen.ellipse(box(px - 3.2, py - 3.2, px + 3.2, py + 3.2), fill=acc)


def p_gavel(x0, y0, x1, y1, acc):
    """Prison bars: five uprights behind two crossbars."""
    w, h = x1 - x0, y1 - y0
    left, right = x0 + w * 0.22, x0 + w * 0.78
    top, base = y0 + h * 0.12, y1 - h * 0.10
    for k in range(5):
        bx = left + (right - left) * k / 4.0
        pen.rectangle(box(bx - w * 0.022, top, bx + w * 0.022, base), fill=acc)
    for k in (0.22, 0.72):
        yy = top + (base - top) * k
        pen.rectangle(box(left - w * 0.03, yy - h * 0.035, right + w * 0.03, yy + h * 0.035),
                      fill="#4a5878")


def p_oecd(x0, y0, x1, y1, acc):
    """A bar chart stepping up, with the globe behind it."""
    w, h = x1 - x0, y1 - y0
    cx, cy, r = x0 + w * 0.52, y0 + h * 0.48, w * 0.34
    pen.ellipse(box(cx - r, cy - r, cx + r, cy + r), outline="#2c3a56", width=int(2 * SS))
    pen.ellipse(box(cx - r * 0.5, cy - r, cx + r * 0.5, cy + r), outline="#2c3a56", width=int(1.4 * SS))
    pen.line([P(cx - r, cy), P(cx + r, cy)], fill="#2c3a56", width=int(1.4 * SS))
    arrow(x0 + w * 0.14, y1 - h * 0.16, x0 + w * 0.60, y0 + h * 0.30, acc, w=3.4, head=9)


STORIES = [
    # region, field, when, headline lines, accent, painter, seconds
    ("MIDDLE EAST", "CONFLICT", "OVERNIGHT", ["BLASTS HEARD", "IN RIYADH"], RED, p_riyadh),
    ("MIDDLE EAST", "ENERGY", "OVERNIGHT", ["TANKER BLAST;", "163 SHIPS", "TURNED BACK"], AMBER, p_hormuz),
    ("RUSSIA", "SAFETY", "SAT AM", ["NUCLEAR CENTRE", "FIRE KILLS 5"], AMBER, p_nuclear),
    ("UNITED STATES", "MARKETS", "FRI 18:35Z", ["BITCOIN BREAKS", "$50,000"], RED, p_bitcoin),
    ("UNITED STATES", "ECONOMY", "FRI 13:30Z", ["PAYROLLS FALL", "BY 6,000"], CYAN, p_jobs),
    ("OECD", "ECONOMY", "SAT AM", ["2026 GROWTH", "FORECAST: 3.2%"], GREEN, p_oecd),
    ("PACIFIC", "CLIMATE", "SAT AM", ["STRONGEST", "EL NI\u00d1O", "ON RECORD"], AMBER, p_elnino),
    ("AUSTRALIA", "HEAT", "SAT AM", ["SYDNEY PAST", "41.7\u00b0C"], AMBER, p_heat),
    ("EAST AFRICA", "DISASTER", "THIS WEEK", ["LANDSLIDES KILL", "40 AND COUNTING"], RED, p_landslide),
    ("UNITED STATES", "COURTS", "FRI PM", ["BOLTON JAILED", "SIX MONTHS"], CYAN, p_gavel),
]

LEAD = ("UKRAINE", "WAR", "OVERNIGHT",
        "KYIV BOMBED ON A THIRD NIGHT",
        "Four districts hit by ballistic missiles; one killed, twelve hurt",
        RED, p_kyiv)

# ------------------------------------------------------------------- masthead
text(30, 24, "THE WORLD IN ONE PICTURE", "bold", 15, MUTED, track=1.8)
text(SIDE - 30, 24, "5 DECEMBER 2026  \u00b7  ALL TIMES UTC", "bold", 12, DIM, anchor="ra", track=0.9)

text(28, 42, "SATURDAY", "bold", 19, MUTED, track=2.4)
text(26, 60, "5 DECEMBER 2026", "bold", 66, CREAM, track=-1.2)
text(30, 138, "Eleven stories that made the day, from the overnight strikes to the closing bell",
     "sans", 16.5, MUTED)
pen.line([P(28, 164), P(SIDE - 28, 164)], fill=EDGE, width=int(2 * SS))

# ---------------------------------------------------------------------- grid
M, GAP = 28, 10
GW = SIDE - 2 * M
TOP, BOT = 172, 966
cw = (GW - 2 * GAP) / 3
ROWH = [190, 160, 160, 160]
ROWY = [TOP]
for i in range(3):
    ROWY.append(ROWY[-1] + ROWH[i] + GAP)


def x1_of(c):
    return M + c * (cw + GAP) + cw


def tile(x0, y0, x1, y1, story):
    region, field, when, lines, acc, painter = story
    panel(x0, y0, x1, y1)
    ph = (y1 - y0) * 0.42
    paint_clipped(x0 + 2, y0 + 2, x1 - 2, y0 + ph, painter, acc)
    text(x0 + 12, y0 + ph + 5, when, "bold", 10, DIM, track=1.0)
    top = y0 + ph + 19
    floor = y1 - 21
    px = 28.0
    while px > 12:
        if (len(lines) * px * 1.04 <= floor - top and
                all(measure(ln, "bold", px) <= x1 - x0 - 24 for ln in lines)):
            break
        px -= 0.5
    ty = top
    for line in lines:
        text(x0 + 12, ty, line, "bold", px, CREAM)
        ty += px * 1.04
    text(x0 + 12, y1 - 15, f"{region}  \u00b7  {field}", "bold", 10, acc, track=0.6)


# hero: the first two columns of the tall first row
hx0, hy0 = M, ROWY[0]
hx1, hy1 = M + 2 * cw + GAP, ROWY[0] + ROWH[0]
region, field, when, head, sub, acc, painter = LEAD
panel(hx0, hy0, hx1, hy1, HERO)
paint_clipped(hx0 + 2, hy0 + 2, hx1 - 2, hy0 + (hy1 - hy0) * 0.50, painter, acc)
text(hx0 + 14, hy0 + (hy1 - hy0) * 0.52, f"LEAD STORY  \u00b7  {region}  \u00b7  {field}  \u00b7  {when}",
     "bold", 10.5, acc, track=1.2)
ty = hy0 + (hy1 - hy0) * 0.52 + 17
px = 36
while px > 20 and len(wrap(head, "bold", px, hx1 - hx0 - 28)) > 2:
    px -= 1
for line in wrap(head, "bold", px, hx1 - hx0 - 28):
    text(hx0 + 14, ty, line, "bold", px, CREAM)
    ty += px * 1.02
sub_lines = wrap(sub, "sans", 12.5, hx1 - hx0 - 28)
room = hy1 - 8 - ty
if sub_lines and room >= 14:
    text(hx0 + 14, ty + 1, sub_lines[0], "sans", 12.5, MUTED)

# the tile that shares the first row
tile(M + 2 * (cw + GAP), ROWY[0], M + 2 * (cw + GAP) + cw, ROWY[0] + ROWH[0], STORIES[0])

# rows two to four
for i, story in enumerate(STORIES[1:]):
    r, c = divmod(i, 3)
    x0 = M + c * (cw + GAP)
    y0 = ROWY[r + 1]
    tile(x0, y0, x0 + cw, y0 + ROWH[r + 1], story)

# -------------------------------------------------------------------- briefs
BRIEFS = [
    ("RUSSIA", "Summons UK and French envoys over a fake call transcript", CYAN),
    ("UNITED NATIONS", "Marks the day against unilateral sanctions", CYAN),
    ("JAPAN", "Plans to revise its three security documents this year", AMBER),
    ("PHILIPPINES", "Vice-president denies the impeachment charges against her", CYAN),
    ("CAMBODIA", "To spend $300m on arms amid tension with Thailand", AMBER),
    ("VENEZUELA", "Gonz\u00e1lez comes home after 27 months in exile", GREEN),
    ("BOLIVIA", "Inflation near 20%; Fitch warns of a default risk", AMBER),
    ("BRAZIL", "Stolen Matisse works recovered near S\u00e3o Paulo", GREEN),
    ("INDIA", "Bus and truck collide in the north: nine dead", RED),
]

by = 882
pen.line([P(28, by - 6), P(SIDE - 28, by - 6)], fill=EDGE, width=int(2 * SS))
text(30, by + 1, "ALSO ON 5 DECEMBER", "bold", 10.5, MUTED, track=1.6)
for i, (region, line, acc) in enumerate(BRIEFS):
    r, c = divmod(i, 3)
    x0 = M + c * (cw + GAP)
    ty = by + 18 + r * 22
    text(x0, ty, region, "bold", 9.5, acc, track=0.5)
    wtag = measure(region, "bold", 9.5) + len(region) * 0.5 + 7
    px = 10.5
    while px > 8.5 and measure(line, "bold", px) > x1_of(c) - x0 - wtag:
        px -= 0.25
    if measure(line, "bold", px) > x1_of(c) - x0 - wtag:
        print(f"BRIEF TOO LONG: {region} at {px:.2f}px")
    text(x0 + wtag, ty, line, "bold", px, MUTED)

# -------------------------------------------------------------------- footer
pen.line([P(28, 974), P(SIDE - 28, 974)], fill=EDGE, width=int(2 * SS))
text(30, 983, "Drawn from reporting first published on 5 December 2026: Reuters \u00b7 AP \u00b7 AFP \u00b7 BBC \u00b7 Bloomberg \u00b7 CCTV \u00b7 Xinhua",
     "sans", 12, DIM)
text(SIDE - 30, 983, "PICTURES: DRAWN IN THIS REPOSITORY", "bold", 10.5, DIM, anchor="ra", track=0.6)

out = Path(__file__).resolve().parent / "entry.png"
canvas.resize((SIDE, SIDE), Image.LANCZOS).save(out, format="PNG", optimize=True)
print(f"wrote {out} {out.stat().st_size} bytes")
