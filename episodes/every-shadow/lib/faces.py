"""faces.py - Roblox-style face decals for every character, drawn with signed distance fields (numpy only) into one
PNG atlas per character (5 x 5 cells, 512 px each).

Face space: 0..1 across the front of the head, origin bottom-left; eyes around y = 0.555, mouth around y = 0.335.
The head shader picks a cell by index (r6.py), so changing an expression = changing one number, exactly like
swapping a face sticker in Roblox. Every character knows its skin colour, so eyelids can cover the eyes.

Usage (any python with numpy, e.g. Blender's): python -I lib/faces.py [--sheet]
  -> assets/faces/<character>.png (+ faces.json with the cell names); --sheet also writes design/out/faces_<char>.png
     previews on the skin colour.
"""
import json
import math as m
import os
import struct
import sys
import zlib

import numpy as np

N = 512        # pixels per cell
GRID = 5       # cells per row / column
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'assets', 'faces')

INK, WHITE, MOUTH, TONGUE, TEETH = '#18110e', '#ffffff', '#3d1117', '#e2697f', '#fbf8f2'
TEAR, BLUSH = '#6ccaff', '#ff8e9b'
EY, EX, MY = 0.555, 0.365, 0.335      # eye height, screen-left eye x, mouth height

_ys, _xs = np.mgrid[0:N, 0:N].astype(np.float32)
X = (_xs + 0.5) / N
Y = 1.0 - (_ys + 0.5) / N
AA = 1.3 / N


def rgb(h):
    if not isinstance(h, str):
        return np.asarray(h, np.float32)
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def shade(h, k):
    return np.clip(rgb(h) * k, 0, 1)


def cov(d, soft=1.0):
    return np.clip(0.5 - d / (AA * soft), 0.0, 1.0)


# ---------------------------------------------------------------- signed distances (negative = inside)
# Every shape is computed only inside its own bounding box (+ margin) and pasted into a full-size field that is
# "far outside" everywhere else - 20x faster than evaluating every segment over the whole cell.
def _window(x0, y0, x1, y1, pad=0.03):
    c0 = max(0, int((x0 - pad) * N))
    c1 = min(N, int((x1 + pad) * N) + 1)
    r0 = max(0, int((1 - (y1 + pad)) * N))
    r1 = min(N, int((1 - (y0 - pad)) * N) + 1)
    return slice(r0, r1), slice(c0, c1)


def _full(win, sub):
    d = np.full(X.shape, 1.0, np.float32)
    d[win] = sub
    return d


def sd_ellipse(cx, cy, rx, ry, rot=0.0):
    r = max(rx, ry)
    win = _window(cx - r, cy - r, cx + r, cy + r)
    px, py = X[win] - cx, Y[win] - cy
    if rot:
        c, s = m.cos(rot), m.sin(rot)
        px, py = c * px + s * py, -s * px + c * py
    k = np.sqrt((px / rx) ** 2 + (py / ry) ** 2) + 1e-9
    g = np.sqrt((px / rx ** 2) ** 2 + (py / ry ** 2) ** 2) / k + 1e-9
    return _full(win, (k - 1.0) / g)


def sd_stroke(pts, w, taper=(1.0, 1.0)):
    """Polyline of width w; taper = width factor at the start / end (brush look), full width in the middle."""
    pts = np.asarray(pts, np.float32)
    win = _window(pts[:, 0].min() - w, pts[:, 1].min() - w, pts[:, 0].max() + w, pts[:, 1].max() + w)
    Xw, Yw = X[win], Y[win]
    seg = np.diff(pts, axis=0)
    L = np.linalg.norm(seg, axis=1)
    cum = np.concatenate([[0.0], np.cumsum(L)])
    tot = max(cum[-1], 1e-9)
    best = np.full(Xw.shape, 1e9, np.float32)
    for i in range(len(seg)):
        ax, ay = pts[i]
        bx, by = seg[i]
        px, py = Xw - ax, Yw - ay
        h = np.clip((px * bx + py * by) / max(bx * bx + by * by, 1e-12), 0, 1)
        t = (cum[i] + h * L[i]) / tot
        f = np.minimum(1.0, np.minimum(taper[0] + (1 - taper[0]) * t * 3.0, taper[1] + (1 - taper[1]) * (1 - t) * 3.0))
        d = np.hypot(px - bx * h, py - by * h) - w * f / 2
        best = np.minimum(best, d)
    return _full(win, best)


def sd_polygon(pts):
    pts = np.asarray(pts, np.float32)
    win = _window(pts[:, 0].min(), pts[:, 1].min(), pts[:, 0].max(), pts[:, 1].max())
    Xw, Yw = X[win], Y[win]
    n = len(pts)
    inside = np.zeros(Xw.shape, bool)
    d = np.full(Xw.shape, 1e9, np.float32)
    for i in range(n):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % n]
        ex, ey = bx - ax, by - ay
        px, py = Xw - ax, Yw - ay
        h = np.clip((px * ex + py * ey) / max(ex * ex + ey * ey, 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(px - ex * h, py - ey * h))
        if ay != by:
            cond = ((ay > Yw) != (by > Yw)) & (Xw < ex * (Yw - ay) / ey + ax)
            inside ^= cond
    return _full(win, np.where(inside, -d, d))


def quad(p0, p1, p2, n=24):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2 = (np.asarray(p, np.float32) for p in (p0, p1, p2))
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2


# ---------------------------------------------------------------- canvas
class Face:
    """One cell. Colour is premultiplied by alpha while painting."""

    def __init__(self, ch):
        self.ch = ch
        self.c = np.zeros((N, N, 3), np.float32)
        self.a = np.zeros((N, N), np.float32)

    def put(self, d, color, alpha=1.0, mask=None, soft=1.0):
        k = cov(d, soft) * alpha
        if mask is not None:
            k = k * mask
        col = rgb(color)
        self.c = self.c * (1 - k[..., None]) + col * k[..., None]
        self.a = self.a * (1 - k) + k
        return cov(d, soft)

    def rgba(self):
        a = self.a[..., None]
        col = np.where(a > 1e-4, self.c / np.maximum(a, 1e-4), 0)
        return np.concatenate([col, a], -1)


# ---------------------------------------------------------------- features
def eye(f, side, kind='dot', look=(0.0, 0.0), s=1.0, lid=0.0, lid_tilt=0.0, low=0.0):
    """side -1 = screen-left eye, +1 = screen-right eye. lid 0..1 closes the upper lid (skin colour),
    lid_tilt > 0 lowers the outer end (sad), < 0 the inner end (angry). low 0..1 raises the lower lid (squint)."""
    ch = f.ch
    cx = 0.5 + side * (0.5 - EX) * ch.get('eye_gap', 1.0)
    lx, ly = look
    if kind == 'dot':
        rx, ry = 0.046 * s * ch.get('eye_s', 1.0), 0.074 * s * ch.get('eye_s', 1.0)
        f.put(sd_ellipse(cx + lx * 0.012, EY + ly * 0.012, rx, ry), INK)
        f.put(sd_ellipse(cx + lx * 0.012 + 0.015, EY + ly * 0.012 + 0.03, 0.014 * s, 0.018 * s), WHITE)
        top = EY + ry
    elif kind in ('wide', 'tiny'):
        rx, ry = 0.074 * s, 0.088 * s
        f.put(sd_ellipse(cx, EY, rx + 0.012, ry + 0.012), INK)
        f.put(sd_ellipse(cx, EY, rx, ry), WHITE)
        pr = 0.031 if kind == 'wide' else 0.015
        px, py = cx + lx * 0.03, EY + ly * 0.03
        f.put(sd_ellipse(px, py, pr * s, pr * 1.15 * s), INK)
        if kind == 'wide':
            f.put(sd_ellipse(px + 0.011, py + 0.014, 0.009, 0.011), WHITE)
        top = EY + ry + 0.012
    elif kind == 'happy':                     # closed, curved up  ^
        f.put(sd_stroke(quad((cx - 0.055, EY - 0.012), (cx, EY + 0.06), (cx + 0.055, EY - 0.012)), 0.024, (0.6, 0.6)), INK)
        return
    elif kind == 'closed':                    # closed, relaxed  u
        f.put(sd_stroke(quad((cx - 0.052, EY + 0.004), (cx, EY - 0.03), (cx + 0.052, EY + 0.004)), 0.02, (0.6, 0.6)), INK)
        return
    elif kind == 'squeeze':                   # > <  pinched shut
        tip = cx + side * -0.035
        back = cx + side * 0.05
        f.put(sd_stroke([(back, EY + 0.04), (tip, EY), (back, EY - 0.04)], 0.024, (0.6, 0.6)), INK)
        return
    else:
        raise ValueError(kind)
    if ch.get('lashes'):
        ox = cx + side * 0.04
        for k in (0, 1):
            f.put(sd_stroke([(ox + side * 0.004 * k, top - 0.012 - 0.012 * k),
                             (ox + side * (0.03 + 0.008 * k), top + 0.012 - 0.012 * k)], 0.011, (1.0, 0.4)), INK)
    if lid > 0 or lid_tilt:
        h = (top - EY) * 2
        yc = top - h * lid
        yo, yi = yc - lid_tilt * 0.03, yc + lid_tilt * 0.03       # outer / inner end of the lid line
        xo, xi = cx + side * 0.11, cx - side * 0.11
        f.put(sd_polygon([(xo, yo), (xi, yi), (xi, EY + 0.25), (xo, EY + 0.25)]), ch['skin'])
        if lid > 0.15:
            f.put(sd_stroke([(cx + side * 0.06, yo + (yi - yo) * 0.23), (cx - side * 0.06, yi - (yi - yo) * 0.23)], 0.012), INK, 0.8)
    if low > 0:
        yb = EY - (top - EY) + (top - EY) * 1.4 * low
        f.put(sd_polygon([(cx - 0.11, yb), (cx + 0.11, yb), (cx + 0.11, EY - 0.2), (cx - 0.11, EY - 0.2)]), ch['skin'])


def brow(f, side, ang=0.0, dy=0.0, arch=0.0, th=None, ln=0.105):
    """ang in degrees, + = inner end up (worried / sad), - = inner end down (angry)."""
    ch = f.ch
    cx = 0.5 + side * (0.5 - EX) * ch.get('eye_gap', 1.0)
    y = EY + 0.125 + dy + ch.get('brow_dy', 0.0)
    th = th or 0.028 * ch.get('brow_th', 1.0)
    t = m.tan(m.radians(ang)) * ln / 2
    inner = (cx - side * ln / 2, y + t)
    outer = (cx + side * ln / 2, y - t)
    mid = ((inner[0] + outer[0]) / 2, (inner[1] + outer[1]) / 2 + arch + 0.012)
    f.put(sd_stroke(quad(outer, mid, inner), th, (0.45, 1.0)), ch.get('brow', INK))


def brows(f, ang=0.0, dy=0.0, arch=0.0, th=None):
    for s in (-1, 1):
        brow(f, s, ang, dy, arch, th)


def mouth_line(f, w=0.13, curve=0.05, dy=0.0, th=0.021, wobble=0.0, tilt=0.0):
    """curve > 0 = smile, < 0 = frown. wobble = wavy scared line. tilt = one corner higher (smirk / twitch)."""
    y = MY + dy
    if wobble:
        n = 9
        pts = [(0.5 - w / 2 + w * i / (n - 1), y + (wobble if i % 2 else -wobble) * 0.5) for i in range(n)]
    else:
        pts = quad((0.5 - w / 2, y + curve * 0.5 - tilt), (0.5, y - curve), (0.5 + w / 2, y + curve * 0.5 + tilt))
    f.put(sd_stroke(pts, th, (0.55, 0.55)), f.ch.get('lips', INK))


def mouth_open(f, w=0.12, top=0.02, bot=0.07, dy=0.0, teeth=0.0, tongue=True, smile=0.0):
    """Open mouth from two curves: top lip and bottom lip between the corners. smile lifts the corners."""
    y = MY + dy
    l, r = (0.5 - w / 2, y + smile), (0.5 + w / 2, y + smile)
    up = quad(l, (0.5, y + top * 2), r, 20)
    dn = quad(r, (0.5, y - bot * 2), l, 20)
    poly = np.concatenate([up, dn[1:-1]])
    d = sd_polygon(poly)
    inside = f.put(d, MOUTH)
    if teeth:
        f.put(sd_polygon([(l[0], y + top * 2), (r[0], y + top * 2), (r[0], y + top - teeth), (l[0], y + top - teeth)]), TEETH, mask=inside)
    if tongue:
        f.put(sd_ellipse(0.5, y - bot * 1.35, w * 0.28, bot * 0.62), TONGUE, mask=inside)
    f.put(np.abs(d) - 0.009, f.ch.get('lips', INK))


def mouth_o(f, r=0.035, dy=0.0, h=1.25):
    f.put(sd_ellipse(0.5, MY + dy, r + 0.011, r * h + 0.011), f.ch.get('lips', INK))
    f.put(sd_ellipse(0.5, MY + dy, r, r * h), MOUTH)


def tears(f, flow=1.0):
    for s in (-1, 1):
        cx = 0.5 + s * (0.5 - EX) * f.ch.get('eye_gap', 1.0)
        f.put(sd_stroke([(cx + s * 0.02, EY - 0.06), (cx + s * 0.028, EY - 0.06 - 0.2 * flow)], 0.034, (1.0, 0.8)), TEAR, 0.9)
        f.put(sd_ellipse(cx + s * 0.03, EY - 0.075 - 0.2 * flow, 0.022, 0.03), TEAR, 0.9)


def sweat(f):
    f.put(sd_polygon([(0.80, 0.80), (0.776, 0.72), (0.824, 0.72)]), TEAR)
    f.put(sd_ellipse(0.80, 0.715, 0.026, 0.03), TEAR)
    f.put(sd_ellipse(0.792, 0.722, 0.007, 0.01), WHITE, 0.8)


def blush(f, a=0.35):
    for s in (-1, 1):
        f.put(sd_ellipse(0.5 + s * 0.215, 0.425, 0.068, 0.036), BLUSH, a, soft=6)


# ---------------------------------------------------------------- per-character marks (drawn under every face)
def marks(f):
    ch = f.ch
    if ch.get('stubble'):
        jaw = list(quad((0.17, 0.47), (0.2, 0.12), (0.5, 0.11))) + list(quad((0.5, 0.11), (0.8, 0.12), (0.83, 0.47)))[1:]
        jaw += [(0.74, 0.47), (0.69, 0.30), (0.5, 0.27), (0.31, 0.30), (0.26, 0.47)]
        f.put(sd_polygon(jaw), ch['stubble'], 0.5, soft=10)
        f.put(sd_polygon([(0.37, 0.405), (0.5, 0.43), (0.63, 0.405), (0.61, 0.38), (0.39, 0.38)]), ch['stubble'], 0.7, soft=4)
    if ch.get('moustache'):
        for s in (-1, 1):
            f.put(sd_polygon([(0.5, 0.41), (0.5 + s * 0.05, 0.43), (0.5 + s * 0.15, 0.41), (0.5 + s * 0.19, 0.36),
                              (0.5 + s * 0.13, 0.385), (0.5 + s * 0.06, 0.37), (0.5, 0.385)]), ch['moustache'])
    if ch.get('freckles'):
        rng = np.random.default_rng(3)
        for s in (-1, 1):
            for _ in range(5):
                f.put(sd_ellipse(0.5 + s * (0.17 + rng.random() * 0.1), 0.43 + rng.random() * 0.05, 0.0075, 0.0075), ch['freckles'], 0.7)
    if ch.get('wrinkles'):
        wc = shade(ch['skin'], 0.72)
        for s in (-1, 1):
            cx = 0.5 + s * (0.5 - EX)
            for k in (-1, 0, 1):
                f.put(sd_stroke([(cx + s * 0.085, EY + k * 0.022), (cx + s * 0.13, EY + k * 0.035)], 0.008), wc, 0.8)
            f.put(sd_stroke(quad((0.5 + s * 0.17, 0.42), (0.5 + s * 0.19, 0.36), (0.5 + s * 0.16, 0.30)), 0.009), wc, 0.7)
    if ch.get('blush'):
        blush(f, ch['blush'])


# ---------------------------------------------------------------- expressions (index = atlas cell)
def x_neutral(f):
    eye(f, -1); eye(f, 1); brows(f); mouth_line(f, 0.1, 0.02)


def x_smile(f):
    eye(f, -1); eye(f, 1); brows(f, 4, 0.01); mouth_line(f, 0.14, 0.055)


def x_happy(f):
    eye(f, -1, 'happy'); eye(f, 1, 'happy'); brows(f, 6, 0.02); mouth_open(f, 0.15, 0.0, 0.07, teeth=0.02, smile=0.025)


def x_worried(f):
    eye(f, -1, lid=0.15, lid_tilt=0.5); eye(f, 1, lid=0.15, lid_tilt=0.5); brows(f, 22, 0.005, -0.006); mouth_line(f, 0.09, -0.02)


def x_scared(f):
    eye(f, -1, 'wide', s=0.9); eye(f, 1, 'wide', s=0.9); brows(f, 26, 0.03); mouth_line(f, 0.12, 0.0, -0.01, wobble=0.022)


def x_terror(f):
    eye(f, -1, 'tiny'); eye(f, 1, 'tiny'); brows(f, 30, 0.045, th=0.03); mouth_open(f, 0.12, 0.03, 0.10, dy=-0.03, tongue=True)


def x_shocked(f):
    eye(f, -1, 'wide'); eye(f, 1, 'wide'); brows(f, 8, 0.05); mouth_o(f, 0.04, -0.02)


def x_determined(f):
    eye(f, -1, lid=0.2, lid_tilt=-0.6); eye(f, 1, lid=0.2, lid_tilt=-0.6); brows(f, -16, -0.01, th=0.032); mouth_line(f, 0.11, -0.005, th=0.024)


def x_sad(f):
    eye(f, -1, lid=0.32, lid_tilt=0.8, look=(0, -0.6)); eye(f, 1, lid=0.32, lid_tilt=0.8, look=(0, -0.6)); brows(f, 24, 0.0)
    mouth_line(f, 0.1, -0.035)


def x_cry(f):
    eye(f, -1, 'squeeze'); eye(f, 1, 'squeeze'); brows(f, 28, 0.02); mouth_open(f, 0.13, -0.005, 0.06, smile=-0.025, tongue=False); tears(f, 1.0)


def x_cry_smile(f):
    eye(f, -1, lid=0.38, lid_tilt=0.6, low=0.25); eye(f, 1, lid=0.38, lid_tilt=0.6, low=0.25); brows(f, 20, 0.0)
    mouth_line(f, 0.13, 0.045); tears(f, 0.8)


def x_blink(f):
    eye(f, -1, 'closed'); eye(f, 1, 'closed'); brows(f, 0, -0.008); mouth_line(f, 0.1, 0.02)


def x_wink_l(f):        # screen-left eye closed (Mia: one eye at a time)
    eye(f, -1, 'closed'); eye(f, 1, 'wide', s=0.95); brow(f, -1, -4, -0.01); brow(f, 1, 10, 0.03); mouth_line(f, 0.1, 0.0, tilt=0.012)


def x_wink_r(f):
    eye(f, -1, 'wide', s=0.95); eye(f, 1, 'closed'); brow(f, -1, 10, 0.03); brow(f, 1, -4, -0.01); mouth_line(f, 0.1, 0.0, tilt=-0.012)


def x_whisper(f):
    eye(f, -1, lid=0.3, lid_tilt=0.3); eye(f, 1, lid=0.3, lid_tilt=0.3); brows(f, 12, 0.0); mouth_o(f, 0.024, -0.005, 0.9)


def x_fake_smile(f):    # Grandma's frozen smile, one eye twitching
    eye(f, -1, 'wide', s=0.85); eye(f, 1, 'dot', s=0.8, lid=0.25, lid_tilt=-0.4); brow(f, -1, 6, 0.04); brow(f, 1, -8, -0.01)
    mouth_open(f, 0.2, -0.005, 0.045, teeth=0.05, tongue=False, smile=0.03); sweat(f)


def x_angry(f):
    eye(f, -1, lid=0.25, lid_tilt=-0.9); eye(f, 1, lid=0.25, lid_tilt=-0.9); brows(f, -24, -0.02, th=0.034)
    mouth_open(f, 0.12, 0.01, 0.035, teeth=0.03, tongue=False, smile=-0.02)


def x_talk(f):
    eye(f, -1); eye(f, 1); brows(f, 4, 0.01); mouth_open(f, 0.09, 0.006, 0.035, tongue=True)


def x_sleep(f):
    eye(f, -1, 'closed'); eye(f, 1, 'closed'); brows(f, 4, -0.012); mouth_o(f, 0.016, -0.01, 0.8)


def x_listen(f):        # awake in the dark, eyes open, holding breath
    eye(f, -1, 'wide', s=0.85, look=(0.6, 0.2)); eye(f, 1, 'wide', s=0.85, look=(0.6, 0.2)); brows(f, 14, 0.025); mouth_line(f, 0.07, 0.0, th=0.018)


def x_scream(f):
    eye(f, -1, 'squeeze'); eye(f, 1, 'squeeze'); brows(f, 26, 0.03, th=0.032); mouth_open(f, 0.16, 0.04, 0.13, dy=-0.03, teeth=0.025)


def x_relief(f):
    eye(f, -1, lid=0.45, lid_tilt=0.2); eye(f, 1, lid=0.45, lid_tilt=0.2); brows(f, 10, 0.0); mouth_line(f, 0.12, 0.035)


def x_cry_scared(f):
    """Afraid and crying: wide eyes looking up, worried brows, a small round mouth, tears."""
    eye(f, -1, 'wide', look=(0, 0.25)); eye(f, 1, 'wide', look=(0, 0.25)); brows(f, 30, 0.045, th=0.03)
    mouth_o(f, 0.032, -0.03); tears(f, 0.9)


EXPR = [('neutral', x_neutral), ('smile', x_smile), ('happy', x_happy), ('worried', x_worried), ('scared', x_scared),
        ('terror', x_terror), ('shocked', x_shocked), ('determined', x_determined), ('sad', x_sad), ('cry', x_cry),
        ('cry_smile', x_cry_smile), ('blink', x_blink), ('wink_l', x_wink_l), ('wink_r', x_wink_r), ('whisper', x_whisper),
        ('fake_smile', x_fake_smile), ('angry', x_angry), ('talk', x_talk), ('sleep', x_sleep), ('listen', x_listen),
        ('scream', x_scream), ('relief', x_relief), ('cry_scared', x_cry_scared)]
INDEX = {n: i for i, (n, _) in enumerate(EXPR)}

# characters: skin + marks. eye_gap/eye_s/brow_* tweak the same drawing per person.
CHARS = {   # the cast of "Every Shadow"
    'nova':        dict(skin='#e9bd94', brow='#1d1716', lashes=True, blush=0.22, eye_s=1.05),
    'little_nova': dict(skin='#e9bd94', brow='#1d1716', lashes=True, blush=0.34, eye_s=1.12),
    'luna':        dict(skin='#e9bd94', brow='#1d1716', lashes=True, freckles='#b07a52'),
    'finn':        dict(skin='#ead9cf', brow='#8a6a3c', brow_th=0.9, freckles='#c29a80'),
    'theo':        dict(skin='#8f5d3f', brow='#1a100c', brow_th=1.15),
    'mom':         dict(skin='#e2b48c', brow='#1d1716', brow_th=0.85, lashes=True, lips='#a84a58'),
    'teacher':     dict(skin='#d9a57c', brow='#6b625b', brow_th=1.3, wrinkles=True),
    'plumber':     dict(skin='#e8b594', brow='#8f3f1c', brow_th=1.7, moustache='#a84a20'),
}


# ---------------------------------------------------------------- monster faces (own images, one cell each)
def scp173_face():
    """Our own SCP-173: crude spray paint on concrete (no skin, transparent background)."""
    f = Face(dict(skin='#9a968e'))
    rng = np.random.default_rng(173)
    grain = (rng.random(X.shape) * 0.35 + 0.65).astype(np.float32)
    for s in (-1, 1):                                    # green eye rings, red pupils
        f.put(sd_ellipse(0.5 + s * 0.15, 0.6, 0.085, 0.11, s * 0.2), '#3f8a3a', 0.9, soft=5)
        f.put(sd_ellipse(0.5 + s * 0.15, 0.6, 0.045, 0.06, s * 0.2), '#9a968e', 1.0, soft=4)
        f.put(sd_ellipse(0.5 + s * 0.15, 0.59, 0.03, 0.04), '#b3231c', 0.95, soft=4)
    f.put(sd_stroke([(0.33, 0.33), (0.40, 0.29), (0.46, 0.33), (0.52, 0.28), (0.58, 0.33), (0.66, 0.30)], 0.045), '#b3231c', 0.9, soft=5)
    for _ in range(26):                                  # drips and overspray
        x0, y0 = 0.3 + rng.random() * 0.4, 0.25 + rng.random() * 0.45
        col = '#b3231c' if rng.random() < 0.6 else '#3f8a3a'
        f.put(sd_stroke([(x0, y0), (x0 + rng.normal(0, 0.004), y0 - 0.02 - rng.random() * 0.09)], 0.008 + rng.random() * 0.01, (1, 0.3)), col, 0.75, soft=2)
    f.a *= grain
    f.c *= grain[..., None]
    return f


def krampus_faces():
    """Funny Krampus: yellow goat eyes with slit pupils, big toothy grin (tongue is 3D)."""
    out = []
    ch = dict(skin='#3a2a22', brow='#120c09', brow_th=1.6)
    for k in ('grin', 'blink', 'roar'):
        f = Face(ch)
        for s in (-1, 1):
            cx = 0.5 + s * 0.15
            if k == 'blink':
                f.put(sd_stroke(quad((cx - 0.06, EY), (cx, EY - 0.03), (cx + 0.06, EY)), 0.024), '#120c09')
            else:
                f.put(sd_ellipse(cx, EY, 0.075, 0.07), '#120c09')
                f.put(sd_ellipse(cx, EY, 0.063, 0.058), '#f2c232')
                f.put(sd_ellipse(cx + 0.008 * s, EY, 0.012, 0.05), '#120c09')
            brow(f, s, -26, 0.0, th=0.04)
        if k == 'roar':
            mouth_open(f, 0.26, 0.04, 0.12, teeth=0.04, tongue=False)
        else:
            mouth_open(f, 0.3, -0.01, 0.07, teeth=0.06, tongue=False, smile=0.05)
            for i in range(6):                           # pointed teeth
                x0 = 0.4 + i * 0.04
                f.put(sd_polygon([(x0 - 0.016, MY + 0.03), (x0 + 0.016, MY + 0.03), (x0, MY - 0.02)]), TEETH)
        out.append(f)
    return out


# ---------------------------------------------------------------- output
def write_png(path, rgba):
    h, w = rgba.shape[:2]
    data = (np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8)
    raw = b''.join(b'\x00' + data[y].tobytes() for y in range(h))

    def chunk(t, d):
        c = struct.pack('>I', len(d)) + t + d
        return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as fh:
        fh.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
                 + chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b''))


def atlas(cells):
    img = np.zeros((GRID * N, GRID * N, 4), np.float32)
    for i, f in enumerate(cells):
        r, c = divmod(i, GRID)
        img[r * N:(r + 1) * N, c * N:(c + 1) * N] = f.rgba()
    return img


def preview(img, skin, path, scale=4):
    """Atlas on the skin colour, shrunk, for a quick look (design/out/faces_<char>.png)."""
    a = img[..., 3:4]
    flat = img[..., :3] * a + rgb(skin) * (1 - a)
    small = flat.reshape(flat.shape[0] // scale, scale, flat.shape[1] // scale, scale, 3).mean((1, 3))
    write_png(path, np.concatenate([small, np.ones(small.shape[:2] + (1,), np.float32)], -1))


def main():
    sheet = '--sheet' in sys.argv
    for name, ch in CHARS.items():
        cells = []
        for _, fn in EXPR:
            f = Face(ch)
            marks(f)
            fn(f)
            cells.append(f)
        img = atlas(cells)
        write_png(os.path.join(OUT, name + '.png'), img)
        if sheet:
            preview(img, ch['skin'], os.path.join(ROOT, 'design', 'out', f'faces_{name}.png'))
        print('faces', name)
    write_png(os.path.join(OUT, 'scp173.png'), atlas([scp173_face()]))
    write_png(os.path.join(OUT, 'krampus.png'), atlas(krampus_faces()))
    json.dump({'grid': GRID, 'cell': N, 'faces': [n for n, _ in EXPR], 'krampus': ['grin', 'blink', 'roar']},
              open(os.path.join(OUT, 'faces.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
