#!/usr/bin/env python3
"""Draw the AI study plan as a spirit tree, in dark and light SVGs.

Reads progress.json and writes, in dark and light versions:
  assets/skill-tree-*.svg   the full tree, shown at the top of this repo
  assets/quest-card-*.svg   the main-quest box on my GitHub profile, which
                            links here and blooms as points are earned
Both are styled to match my profile banner: night sky, teal tree, network
roots, fireflies, a moon or sun, and purple portals.

The tree is drawn like a real Japanese maple or flowering cherry: a short
trunk with flared roots, limbs that rise and then spread in layered tiers,
and one full crown of maple leaves wrapped around them, about as wide as
the tree is tall.

How to read the tree:
  - The trunk is the learning order, in pairs: I and II lowest, then III and
    IV side by side, then V and VI. The Roman numerals give the exact order.
  - Related chapters share a limb: their strands twist together where they
    leave the trunk, then split so each strand becomes that chapter's tier.
    Foundations (I, II), Trust & safety (III, VI) and Building & running
    (IV, V) are grouped; Networking (VII) runs alongside on its own limb.
  - Each bud is a knowledge point, numbered outward in the order to learn it,
    with a WoW-style rank such as 0/3 (grey not open, green open, gold done).
  - A bud opens into a glowing wisp-blue blossom only when all its steps are passed in a
    quiz or test. Blossoms fill the crown and petals fall as points are earned.
  - Small portal tags name related projects I have built or am building with AI
    help. They show what I am working on, never progress: only tests count.

Standard library only, so it runs anywhere without installing packages.
Usage: python3 tools/skill_tree.py [--data FILE] [--out DIR]
"""
import argparse
import json
import math
from collections import defaultdict
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "progress.json"
OUT = ROOT / "assets"

W, H = 960, 1400
SERIF = "Georgia, 'Times New Roman', serif"
MONO = "'Courier New', monospace"
TRUNK_BASE, TRUNK_TOP = 1110, 470
CROWN = (480, 640, 438, 435)  # centre x, height of its widest point, half width, height of the dome above that
MOON = (868, 70)

# Related chapters share a limb: (group name, side, height where the limb leaves the trunk,
# where it forks, chapters on it as [upper tier, lower tier]). A one-chapter group is a plain limb.
GROUPS = [
    ("FOUNDATIONS", "L", 904, (398, 868), [2, 1]),
    ("TRUST & SAFETY", "L", 644, (396, 584), [6, 3]),
    ("BUILDING & RUNNING", "R", 626, (562, 580), [5, 4]),
    ("", "R", 846, None, [8]),
]
# Each chapter's tier: its height, the x of its first and last knowledge point, and the x of its tip.
TIERS = {
    1: (862, 336, 66, 44), 2: (712, 330, 58, 38), 3: (574, 330, 92, 64), 6: (396, 326, 104, 82),
    8: (792, 600, 886, 910), 4: (552, 604, 888, 912), 5: (410, 616, 856, 880),
}
TITLE_X = {"L": 348, "R": 598}

THEMES = {
    "dark": {
        "sky": [("0", "#061127"), ("0.55", "#0c2443"), ("1", "#16395a")],
        "hills": ["#12304d", "#0d2640", "#081b30"],
        "title": "#f3e3b0", "shadow": "#000000", "sub": "#9fe1cb", "muted": "#a3b9d3", "label": "#d6e8f3",
        "chapter": "#f3e3b0", "bark": "#3f8796", "bark_hi": "#62b0b8", "bark_dark": "#2a6472", "chev": "#9fe1cb",
        "rank_max": "#f3cf6b", "rank_open": "#7fe39a", "rank_off": "#8ea4c0", "pill": "#061127",
        "strands": ["#4593a0", "#2f7a6c"],
        "crown": "#0a3842", "crown_lit": "#0d424c", "leaves": ["#17766f", "#2a9e90", "#4cc7b2", "#8ff0dc"], "vein": "#0a4a48",
        "halo": "#06162c", "blossom": "#a8ecff", "blossom_edge": "#3fb6e8", "stamen": "#ffffff",
        "root": "#58d6c0", "node": "#ffffff", "firefly": "#fff2b8",
        "bud_off": "#0c2443", "bud_off_stroke": "#6fb7bd", "num_off": "#a9bfd8",
        "bud_part": "#58d6c0", "bud_on": "#8ff0dc", "bud_on_stroke": "#e1f5ee", "num_on": "#062018",
        "next": "#f3cf6b", "glow_next": "#e9c46a", "glow_on": "#59cfff",
        "xp_on": "#f3cf6b", "xp_off": "#6d83a0",
        "portal": "#7f77dd", "portal_inner": "#58d6c0", "portal_core": "#ffffff", "proj_text": "#d3cfff",
        "sky_body": "#d9eeff", "sky_glow": "#9fd3ff", "stars": True,
    },
    "light": {
        "sky": [("0", "#8fb8de"), ("0.55", "#cfdcea"), ("1", "#e3eef3")],
        "hills": ["#c6d6e4", "#b6cadb", "#a9c0d4"],
        "title": "#4a2f0c", "shadow": None, "sub": "#0f5c4c", "muted": "#2f5273", "label": "#0e2944",
        "chapter": "#4a2f0c", "bark": "#3f8796", "bark_hi": "#6aaeb6", "bark_dark": "#2f6876", "chev": "#0f5c4c",
        "rank_max": "#8a5f0c", "rank_open": "#23793c", "rank_off": "#4f6a86", "pill": "#f4f7fb",
        "strands": ["#418c99", "#2f7468"],
        "crown": "#4f9d93", "crown_lit": "#5aa69b", "crown_small": ("#3b9a8e", "#45a497"), "leaves": ["#2a8f84", "#3fae9f", "#62c7b6", "#a4e6d7"], "vein": "#17675f",
        "halo": "#eef4f8", "blossom": "#6fcdf0", "blossom_edge": "#1c7fb0", "stamen": "#effbff",
        "root": "#1f8f86", "node": "#ffffff", "firefly": "#fff2b8",
        "bud_off": "#eef4f9", "bud_off_stroke": "#3f8796", "num_off": "#2f5273",
        "bud_part": "#1f8f86", "bud_on": "#1f8f86", "bud_on_stroke": "#0f5c4c", "num_on": "#ffffff",
        "next": "#b8891f", "glow_next": "#ffd38a", "glow_on": "#8fdcf7",
        "xp_on": "#b8891f", "xp_off": "#7d95ad",
        "portal": "#5f57c4", "portal_inner": "#1f8f86", "portal_core": "#ffffff", "proj_text": "#3a3296",
        "sky_body": "#fff2b8", "sky_glow": "#ffd38a", "stars": False,
    },
}


# ---------- small helpers ----------

def lcg(seed):
    """Tiny deterministic random generator, so the picture is the same every run."""
    while True:
        seed = (seed * 1103515245 + 12345) % 2**31
        yield seed / 2**31


def txt(x, y, s, size, fill, font=SERIF, anchor="start", extra="", halo=None):
    """A line of text. A halo is a soft outline in the background colour, painted under the
    letters, so words stay readable where they sit over leaves."""
    if halo:
        extra += (f' stroke="{halo}" stroke-width="{3.2 if size < 14 else 4}" stroke-opacity="0.92" '
                  f'stroke-linejoin="round" paint-order="stroke"')
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}"{extra}>{escape(s)}</text>')


def text_box(x, y, s, size, font, anchor):
    """Rough bounding box of a line of text, used to keep leaves and sparkles off the words."""
    w = len(s) * size * (0.6 if font == MONO else 0.55)
    x0 = x - w if anchor == "end" else x - w / 2 if anchor == "middle" else x
    return (x0 - 4, y - size - 2, x0 + w + 4, y + 4)


def inside(boxes, x, y, pad=0):
    return any(x0 - pad <= x <= x1 + pad and y0 - pad <= y <= y1 + pad for x0, y0, x1, y1 in boxes)


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * d for a, b, c, d in zip(p0, p1, p2, p3))


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def project_tag(x, y, name, t):
    """A related project, drawn as a small tag with a portal mark, in the portal colours so it
    can't be mistaken for progress (gold, green and pink). Returns the drawing and its width."""
    w = 17 + len(name) * 6.3 + 7
    return (f'<rect x="{x:.1f}" y="{y - 11:.1f}" width="{w:.1f}" height="15" rx="7.5" fill="{t["pill"]}" '
            f'fill-opacity="0.9" stroke="{t["portal"]}" stroke-width="1.1"/>'
            f'<circle cx="{x + 9:.1f}" cy="{y - 3.5:.1f}" r="3.7" fill="none" stroke="{t["portal"]}" stroke-width="1.2" '
            f'stroke-dasharray="3 1.6"/><circle cx="{x + 9:.1f}" cy="{y - 3.5:.1f}" r="1.3" fill="{t["proj_text"]}"/>'
            + txt(x + 17, y, name, 10.5, t["proj_text"], MONO), w)


def soft_edges(uid, w, h, inset, blur):
    """A mask whose edges fade out, so the scene melts into the page around it instead of
    sitting in a hard-edged box. It fades to transparent, so it suits any page colour."""
    return (f'<filter id="{uid}-feather" x="-20%" y="-20%" width="140%" height="140%">'
            f'<feGaussianBlur stdDeviation="{blur}"/></filter>'
            f'<mask id="{uid}-fade" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">'
            f'<rect x="{inset}" y="{inset}" width="{w - 2 * inset}" height="{h - 2 * inset}" fill="#fff" '
            f'filter="url(#{uid}-feather)"/></mask>')


def environment(t, uid, w, h, ground_top, centre, seed=1):
    """The world around a scene, drawn on a see-through background so the page itself is the
    sky: no box, no edges. At night: a deep-blue wash that thins out into the page, aurora
    veils and stars. By day: a pale sky wash and soft clouds. The ground fades into mist at
    both ends and at the bottom, so it settles into the page instead of stopping at an edge."""
    night = t["stars"]
    cx, cy = centre
    rnd = lcg(seed)
    defs = [f'<filter id="{uid}-blur" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="{h * 0.035:.1f}"/></filter>',
            f'<radialGradient id="{uid}-wash"><stop offset="0" stop-color="{t["sky"][1][1] if night else "#d3e4f1"}" stop-opacity="0.95"/>'
            f'<stop offset="0.55" stop-color="{t["sky"][1][1] if night else "#dde9f3"}" stop-opacity="0.55"/>'
            f'<stop offset="1" stop-color="{t["sky"][1][1] if night else "#e8f0f6"}" stop-opacity="0"/></radialGradient>',
            # ground: fade out towards both ends, and downward into mist
            f'<linearGradient id="{uid}-gx"><stop offset="0" stop-color="#000"/><stop offset="0.16" stop-color="#fff"/>'
            f'<stop offset="0.84" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>',
            f'<linearGradient id="{uid}-gy" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/>'
            f'<stop offset="0.6" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>',
            f'<mask id="{uid}-mx" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="url(#{uid}-gx)"/></mask>',
            f'<mask id="{uid}-my" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">'
            f'<rect y="{ground_top}" width="{w}" height="{h - ground_top}" fill="url(#{uid}-gy)"/></mask>']
    sky = [f'<ellipse cx="{cx}" cy="{cy}" rx="{w * 0.56:.0f}" ry="{h * 0.62:.0f}" fill="url(#{uid}-wash)"/>']
    if night:  # aurora veils: soft ribbons that taper to nothing at both ends
        for i, (col, op) in enumerate(((t["leaves"][2], 0.24), (t["portal"], 0.2))):
            defs.append(f'<linearGradient id="{uid}-au{i}"><stop offset="0" stop-color="{col}" stop-opacity="0"/>'
                        f'<stop offset="0.5" stop-color="{col}" stop-opacity="{op}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>')
            y0 = h * (0.42 + 0.1 * i)
            amp = h * (0.22 + 0.06 * next(rnd))
            x0, x1 = w * (0.06 + 0.08 * next(rnd)), w * (0.84 + 0.1 * next(rnd))
            d = (f"M{x0:.0f} {y0:.0f} C{x0 + (x1 - x0) * 0.3:.0f} {y0 - amp * 1.4:.0f} {x0 + (x1 - x0) * 0.62:.0f} {y0 - amp * 0.2:.0f} "
                 f"{x1:.0f} {y0 - amp * 1.25:.0f}")
            sky.append(f'<path d="{d}" fill="none" stroke="url(#{uid}-au{i})" stroke-width="{h * 0.09:.0f}" '
                       f'stroke-linecap="round" filter="url(#{uid}-blur)"/>')
            # faint vertical rays hanging from the arc, like the curtain of a real aurora
            for k in range(14):
                u = (k + 0.5) / 14
                px = x0 + (x1 - x0) * u
                py = y0 - amp * (1.4 * 3 * u * (1 - u) ** 2 + 0.2 * 3 * u * u * (1 - u) + 1.25 * u ** 3)
                ray_op = op * 0.5 * math.sin(math.pi * u)
                sky.append(f'<line x1="{px:.0f}" y1="{py - h * 0.04:.0f}" x2="{px + 6:.0f}" y2="{py + h * 0.16:.0f}" stroke="{col}" '
                           f'stroke-opacity="{ray_op:.2f}" stroke-width="{w * 0.006:.1f}" filter="url(#{uid}-blur)"/>')
    else:  # soft clouds, pale blue so they read on a white page
        for _ in range(7):
            x, y = w * (0.1 + 0.8 * next(rnd)), h * (0.08 + 0.3 * next(rnd))
            sky.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{w * (0.07 + 0.08 * next(rnd)):.0f}" ry="{h * (0.03 + 0.03 * next(rnd)):.0f}" '
                       f'fill="#c9dbea" opacity="0.6" filter="url(#{uid}-blur)"/>')

    def ground(inner):
        mist = "#0f2a44" if night else "#ffffff"
        return (f'<g mask="url(#{uid}-mx)"><g mask="url(#{uid}-my)">{inner}</g></g>'
                f'<ellipse cx="{w / 2:.0f}" cy="{h - (h - ground_top) * 0.15:.0f}" rx="{w * 0.5:.0f}" ry="{(h - ground_top) * 0.22:.0f}" '
                f'fill="{mist}" opacity="{0.35 if night else 0.55}" filter="url(#{uid}-blur)"/>')

    return {"defs": "".join(defs), "sky": "\n".join(sky), "ground": ground}


# ---------- shapes: a Japanese maple leaf and a glowing wisp-blue blossom ----------

def maple_leaf():
    """A five-lobed palmate leaf pointing up, palm at (0, 0), stalk below. Japanese maple lobes
    are pointed and cut deep towards the centre; at this size five broad lobes read best."""
    lobes = [(-72, 8.6), (-36, 11.2), (0, 12.6), (36, 11.2), (72, 8.6)]

    def pol(a, r):
        return r * math.sin(math.radians(a)), -r * math.cos(math.radians(a))

    x, y = pol(-108, 2.8)
    d = [f"M{x:.2f} {y:.2f}"]
    for i, (a, length) in enumerate(lobes):
        half = 0.19 * length  # half the lobe's width, at a bit past halfway out
        spread = math.degrees(math.atan2(half, 0.55 * length))
        reach = math.hypot(half, 0.55 * length)
        c1, tip, c2 = pol(a - spread, reach), pol(a, length), pol(a + spread, reach)
        sinus = pol((a + lobes[i + 1][0]) / 2, 4.2) if i < len(lobes) - 1 else pol(108, 2.8)
        d.append(f"Q{c1[0]:.2f} {c1[1]:.2f} {tip[0]:.2f} {tip[1]:.2f}")
        d.append(f"Q{c2[0]:.2f} {c2[1]:.2f} {sinus[0]:.2f} {sinus[1]:.2f}")
    d.append("L0.6 1.2L0.4 5.5L-0.4 5.5L-0.6 1.2Z")
    veins = "".join("M0 0L{:.2f} {:.2f}".format(*pol(a, length * 0.8)) for a, length in lobes)
    return "".join(d), veins


PETAL = "M0 0C-2.5 -1.4 -4.1 -4.7 -2.5 -7.3L0 -6.3L2.5 -7.3C4.1 -4.7 2.5 -1.4 0 0Z"


def defs_shapes(t, k=1.0):
    leaf_d, veins = maple_leaf()
    petals = "".join(f'<path d="{PETAL}" transform="rotate({k * 72})"/>' for k in range(5))
    return (f'<g id="m"><path d="{leaf_d}"/><path d="{veins}" fill="none" stroke="{t["vein"]}" '
            f'stroke-width="0.55" stroke-opacity="0.55"/></g>'
            f'<radialGradient id="blg"><stop offset="0" stop-color="{t["glow_on"]}" stop-opacity="0.75"/>'
            f'<stop offset="0.45" stop-color="{t["glow_on"]}" stop-opacity="0.28"/><stop offset="1" stop-color="{t["glow_on"]}" stop-opacity="0"/></radialGradient>'
            f'<g id="bl"><circle r="13" fill="url(#blg)"/><g fill="{t["blossom"]}" stroke="{t["blossom_edge"]}" stroke-width="0.45">{petals}</g>'
            f'<circle r="1.5" fill="{t["stamen"]}"/></g>'
            f'<path id="pt" d="{PETAL}" fill="{t["blossom"]}"/>'
            + "".join(f'<g id="m{r}{size}"><use href="#m" transform="rotate({r * 30}) scale({scale})"/></g>'
                      for r in range(12) for size, scale in (("a", round(0.95 * k, 2)), ("b", round(1.25 * k, 2)))))


def leaf(x, y, rot, big):
    """One maple leaf, turned to the nearest 30 degrees, in one of two sizes."""
    return f'<use href="#m{round(rot / 30) % 12}{"b" if big else "a"}" x="{x:.0f}" y="{y:.0f}"/>'


def use(ref, x, y, rot=0, scale=1.0):
    return f'<use href="#{ref}" transform="translate({x:.0f} {y:.0f}) rotate({rot:.0f}) scale({scale:.2f})"/>'


# ---------- the tree's skeleton: trunk, limbs, tiers ----------

def trunk_x(y):
    return 480 + 9 * math.sin((y - 300) / 170)


def trunk_w(y):
    """Trunk width at a height. It narrows each time a limb leaves it, roughly keeping the
    total cross-section of wood the same, as real trees do (Leonardo's rule)."""
    table = [(1110, 50), (904, 42), (846, 39), (644, 33), (626, 29), (470, 17)]
    for (y0, w0), (y1, w1) in zip(table, table[1:]):
        if y1 <= y <= y0:
            return w0 + (w1 - w0) * (y0 - y) / (y0 - y1)
    return 17


class Bough:
    """A branch made of cubic curves, sampled finely, with a gentle natural wave and a taper."""

    def __init__(self, cubics, w0, w1, seed=1, amp=2.5, color=None):
        pts = []
        for k, c in enumerate(cubics):
            n = 70
            for i in range(n + (1 if k == len(cubics) - 1 else 0)):
                pts.append(bez(*c, i / n))
        self.h0 = 70 if len(cubics) > 1 else 0  # where the tier (flat part) starts
        ang = [math.atan2(pts[min(i + 1, len(pts) - 1)][1] - pts[max(i - 1, 0)][1],
                          pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]) for i in range(len(pts))]
        r = lcg(seed)
        phase, waves = next(r) * 2 * math.pi, 1.5 + next(r)
        m = len(pts) - 1
        self.pts = []
        for i, ((x, y), a) in enumerate(zip(pts, ang)):
            u = i / m
            off = amp * math.sin(u * math.pi * 2 * waves + phase) * min(1.0, u * 4)
            self.pts.append((x - math.sin(a) * off, y + math.cos(a) * off))
        self.ang = [math.atan2(self.pts[min(i + 1, m)][1] - self.pts[max(i - 1, 0)][1],
                               self.pts[min(i + 1, m)][0] - self.pts[max(i - 1, 0)][0]) for i in range(m + 1)]
        self.dist = [0.0]
        for a, b in zip(self.pts, self.pts[1:]):
            self.dist.append(self.dist[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        self.w0, self.w1, self.color = w0, w1, color

    def width(self, i):
        return self.w0 + (self.w1 - self.w0) * self.dist[i] / self.dist[-1]

    def at_x(self, x):
        i = min(range(self.h0, len(self.pts)), key=lambda k: abs(self.pts[k][0] - x))
        return self.pts[i], self.ang[i]

    def svg(self, t):
        seg = [(x, y, self.width(i), a) for i, ((x, y), a) in enumerate(zip(self.pts, self.ang))][::2]
        out = [ribbon_path(seg, self.color or t["bark"])]
        dd = "M" + " L".join(f"{x - math.sin(a) * w * 0.22:.1f} {y - math.cos(a) * w * 0.22 - 0.3:.1f}"
                             for x, y, w, a in seg[::3])
        out.append(f'<path d="{dd}" fill="none" stroke="{t["bark_hi"]}" stroke-width="0.9" stroke-opacity="0.5"/>')
        return "\n".join(out)


def ribbon_path(seg, fill):
    """A filled ribbon through (x, y, width, angle) samples."""
    left = [(x - math.sin(a) * w / 2, y + math.cos(a) * w / 2) for x, y, w, a in seg]
    right = [(x + math.sin(a) * w / 2, y - math.cos(a) * w / 2) for x, y, w, a in reversed(seg)]
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in left + right) + " Z"
    return f'<path d="{d}" fill="{fill}"/>'


def limb(start, end, colors, t, w=8.5):
    """The shared limb of a group: one strand per chapter, twisting over and under each other
    from the trunk to the fork, where they part into separate tiers. Returns the drawing and
    the limb's centreline."""
    (sx, sy), (ex, ey) = start, end
    dx, dy = ex - sx, ey - sy
    curve = (start, (sx + dx * 0.35, sy + dy * 0.35 - 10), (sx + dx * 0.72, sy + dy * 0.72 - 6), end)
    n, twists = 48, 1.25
    strands, phases, centre = [[] for _ in colors], [], []
    for i in range(n + 1):
        u = i / n
        x, y = bez(*curve, u)
        x2, y2 = bez(*curve, min(1, u + 0.01)) if u < 1 else (x + (x - bez(*curve, 0.99)[0]), y + (y - bez(*curve, 0.99)[1]))
        a = math.atan2(y2 - y, x2 - x)
        amp = 0.62 * w * math.sin(math.pi * u) ** 0.7
        theta = u * twists * 2 * math.pi
        phases.append(theta)
        centre.append((x, y))
        for k in range(len(colors)):
            off = amp * math.sin(theta + k * math.pi)
            strands[k].append((x - math.sin(a) * off, y + math.cos(a) * off, w - 1.2 * u, a))
    out = [ribbon_path(strands[0], colors[0]), ribbon_path(strands[1], colors[1])]
    run = []  # redraw strand 0 on top wherever it passes in front of strand 1
    for i, theta in enumerate(phases):
        if math.cos(theta) > 0:
            run.append(strands[0][i])
        else:
            if len(run) > 1:
                out.append(ribbon_path(run, colors[0]))
            run = []
    if len(run) > 1:
        out.append(ribbon_path(run, colors[0]))
    for k in range(2):  # a faint highlight along each strand
        dd = "M" + " L".join(f"{x:.1f} {y - 1.2:.1f}" for x, y, ww, a in strands[k][::4])
        out.append(f'<path d="{dd}" fill="none" stroke="{t["bark_hi"]}" stroke-width="0.9" stroke-opacity="0.45"/>')
    return "\n".join(out), centre


def tier_paths(side, fork, upper, lower, colors):
    """From a fork, the lower chapter's tier runs straight out; the upper one rises first,
    then turns out along its own tier, like the layered limbs of a Japanese maple."""
    d = -1 if side == "L" else 1
    fx, fy = fork
    paths = {}
    ty, _, _, tip = TIERS[lower]
    paths[lower] = Bough([(fork, (fx + d * 45, ty + 2), (tip - d * 110, ty + 7), (tip, ty - 5))], 7.5, 2.2,
                        seed=lower * 7 + 3, color=colors[1])
    ty, _, _, tip = TIERS[upper]
    rise = (fx + d * 38, ty)
    paths[upper] = Bough([(fork, (fx, fy - 0.5 * (fy - ty)), (rise[0] - d * 20, ty), rise),
                         (rise, (rise[0] + d * 80, ty - 2), (tip - d * 110, ty + 7), (tip, ty - 5))], 7.5, 2.2,
                        seed=upper * 7 + 3, color=colors[0])
    return paths


def trunk(t):
    """A tapered trunk with a flared base and bark lines, rising into the crown."""
    ys = [TRUNK_TOP + i * (TRUNK_BASE - TRUNK_TOP) / 48 for i in range(49)]
    left = [(trunk_x(y) - trunk_w(y) / 2, y) for y in ys]
    right = [(trunk_x(y) + trunk_w(y) / 2, y) for y in reversed(ys)]
    bx = trunk_x(TRUNK_BASE)
    flare = [(bx - 40, TRUNK_BASE + 10), (bx + 40, TRUNK_BASE + 10)]
    pts = left[:-4] + [(left[-2][0] - 4, left[-2][1] + 2), flare[0], flare[1], (right[1][0] + 4, right[1][1] + 2)] + right[4:]
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"
    out = [f'<path d="{d}" fill="{t["bark"]}"/>']
    for off, y0, y1, color, op in ((-0.28, 560, 1100, "bark_hi", 0.5), (0.2, 500, 1060, "bark_hi", 0.4),
                                   (0.05, 620, 1104, "bark_dark", 0.6), (-0.1, 760, 1090, "bark_dark", 0.45)):
        d = "M" + " L".join(f"{trunk_x(y) + off * trunk_w(y) + 1.5 * math.sin(y / 37):.1f} {y:.0f}"
                            for y in range(y0, y1, 12))
        out.append(f'<path d="{d}" fill="none" stroke="{t[color]}" stroke-width="1.2" stroke-opacity="{op}"/>')
    return "\n".join(out)


def chevron(x, y, ang, t):
    """A small arrow on the branch pointing outward: the direction to learn in."""
    tr = f'translate({x:.1f} {y:.1f}) rotate({math.degrees(ang):.0f})'
    return (f'<path d="M-3 -4 L2 0 L-3 4" transform="{tr}" fill="none" stroke="{t["chev"]}" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')


def bud(x, y, num, state, t, rank=None, glow=True):
    """A knowledge point: an orb with its order number, plus a talent-style rank like 0/3.
    An earned point opens into a glowing wisp-blue blossom. Rank colours follow WoW: grey = not open yet,
    green = open to learn, gold = complete."""
    out = []
    if glow and state in ("next", "earned"):
        g = "next" if state == "next" else "on"
        cls = ' class="pulse"' if state == "next" else ""
        out.append(f'<circle{cls} cx="{x:.1f}" cy="{y:.1f}" r="24" fill="url(#glow-{g})"/>')
    if state == "earned":
        out.append(use("bl", x, y, (num * 23) % 72, 2.55))
    fill, stroke, num_fill, sw = {
        "earned": (t["bud_on"], t["bud_on_stroke"], t["num_on"], 1.8),
        "partial": (t["bud_off"], t["bud_part"], t["bud_part"], 2.4),
        "next": (t["bud_off"], t["next"], t["next"], 2.6),
    }.get(state, (t["bud_off"], t["bud_off_stroke"], t["num_off"], 1.5))
    out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10.5" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    out.append(txt(x, y + 3.6, str(num), 10.5, num_fill, MONO, "middle", ' font-weight="bold"'))
    if rank:
        done, total = rank
        color = t["rank_max"] if state == "earned" else t["rank_open"] if state in ("next", "partial") else t["rank_off"]
        label = f"{done}/{total}"
        w = 8 + len(label) * 6
        px, py = x + 6, y + 3
        out.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{w}" height="12" rx="6" fill="{t["pill"]}" '
                   f'fill-opacity="0.92" stroke="{color}" stroke-width="1"/>')
        out.append(txt(px + w / 2, py + 9, label, 9.5, color, MONO, "middle", ' font-weight="bold"'))
    return "\n".join(out)


# ---------- the crown: one mass of maple leaves around the limbs ----------

def crown_bottom(x):
    """The underside of the crown: low on the left where the long lower tiers droop, higher in
    the middle so the trunk shows, and in between on the right."""
    if x < CROWN[0]:
        return 858 + 80 * smooth((CROWN[0] - x - 70) / 90)
    return 858 + 28 * smooth((x - CROWN[0] - 70) / 70)


def lump(x, y):
    a = math.atan2(y - CROWN[1], x - CROWN[0])
    return 1 + 0.05 * math.sin(a * 7 + 1.3) + 0.035 * math.sin(a * 13 + 0.4) + 0.02 * math.sin(a * 23 + 2)


def crown_r(x, y):
    """How far out a point is in the crown's outline: 1 = on the edge. The dome is a
    superellipse, rounder than a box and fuller than an ellipse, like a maple's crown."""
    cx, cy, rx, ry = CROWN
    dx, dy = abs(x - cx) / rx, max(0.0, cy - y) / ry
    return (dx ** 2.6 + dy ** 2.6) ** (1 / 2.6)


def in_crown(x, y):
    return crown_r(x, y) <= lump(x, y) and y <= crown_bottom(x) + 7 * math.sin(x / 19)


def clump_centres():
    """Real crowns are made of clumps of foliage, each lit on top and shaded underneath."""
    rnd, out = lcg(77), []
    y = 190
    while y < 960:
        x = 20 + (55 if int(y / 100) % 2 else 0)
        while x < 950:
            cx, cy = x + (next(rnd) - 0.5) * 60, y + (next(rnd) - 0.5) * 50
            if crown_r(cx, cy) < 1.15 and cy < crown_bottom(cx) + 30:
                out.append((cx, cy))
            x += 112
        y += 96
    return out


CLUMPS = []


def light_at(x, y):
    """Moonlight from the upper right. Each clump is brighter on its moonlit side and darker
    where it meets its neighbours; the whole crown is also brighter towards the moon and top."""
    if not CLUMPS:
        CLUMPS.extend(clump_centres())
    mx, my = MOON[0] - 480, MOON[1] - 560
    md = math.hypot(mx, my)
    (d1, c1), (d2, _) = sorted((math.hypot(x - cx, y - cy), (cx, cy)) for cx, cy in CLUMPS)[:2]
    ux, uy = x - c1[0], y - c1[1]
    local = (ux * mx + uy * my) / ((d1 or 1) * md) * min(1.0, d1 / 50)
    gx, gy = x - 480, y - 560
    gd = math.hypot(gx, gy) or 1
    face = (gx * mx + gy * my) / (gd * md) * min(1.0, gd / 420)
    level = 0.48 + 0.26 * local + 0.2 * face + 0.14 * (1 - (y - 200) / 720)
    crevice = smooth((d2 - d1) / 34)
    return min(1.0, max(0.0, level * (0.62 + 0.38 * crevice)))


class Grid:
    """A coarse grid of points, to find nearby branches quickly."""

    def __init__(self, cell=40):
        self.cell, self.cells = cell, defaultdict(list)

    def add(self, x, y, r=0.0):
        self.cells[(int(x // self.cell), int(y // self.cell))].append((x, y, r))

    def near(self, x, y, reach):
        k = int(reach // self.cell) + 1
        cx, cy = int(x // self.cell), int(y // self.cell)
        for i in range(cx - k, cx + k + 1):
            for j in range(cy - k, cy + k + 1):
                yield from self.cells.get((i, j), ())


def foliage(t, boxes, wood, corridor, rnd, k=1.0):
    """Leaf clusters on a jittered grid inside the crown's outline. Each cluster is a dark mass,
    then mid-tone leaves, then a few bright leaves on its moonlit side. Thin twigs join each
    cluster to the nearest branch. Leaves stay off the words and off the main branches.
    k scales clusters and leaves up, for small copies of the tree (the quest box, the banner)."""
    back, back_lit, back_edge, twigs = [], [], [], []
    layers = defaultdict(list)  # (layer, colour) -> leaves

    def clear(x, y):
        if inside(boxes, x, y, 5):
            return False
        return all(math.hypot(x - px, y - py) > r for px, py, r in corridor.near(x, y, 20 * k))

    step = 36 * k
    gy = 192
    while gy < 950:
        gx = 14 + (step / 2 if int(gy / step) % 2 else 0)
        while gx < 950:
            x = gx + (next(rnd) - 0.5) * step * 0.7
            y = gy + (next(rnd) - 0.5) * step * 0.7
            gx += step
            if not in_crown(x, y):
                continue
            lit = light_at(x, y)
            edge = crown_r(x, y) / lump(x, y)
            near_edge = edge > 0.9 or y > crown_bottom(x) - 18 * k
            r_blob = ((12 + next(rnd) * 4) if near_edge else (21 + next(rnd) * 7)) * k
            (back_edge if near_edge else back_lit if lit > 0.5 else back).append(
                f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r_blob:.0f}"/>')
            # dark leaves for texture inside the mass
            for _ in range(2):
                layers[(0, t["leaves"][0])].append(leaf(x + (next(rnd) - 0.5) * 26 * k, y + (next(rnd) - 0.5) * 24 * k,
                                                        next(rnd) * 360, next(rnd) > 0.4))
            # mid-tone leaves, facing up and out
            for _ in range(5):
                th = next(rnd) * 2 * math.pi
                r = (4 + next(rnd) * 14) * k
                lx, ly = x + math.cos(th) * r, y + math.sin(th) * r * 0.85
                if not clear(lx, ly):
                    continue
                face = math.degrees(math.atan2(math.cos(th), -math.sin(th) * 0.6 - 0.8)) + (next(rnd) - 0.5) * 60
                color = t["leaves"][1] if lit + (next(rnd) - 0.5) * 0.2 > 0.48 else t["leaves"][0]
                layers[(1, color)].append(leaf(lx, ly, face, next(rnd) > 0.45))
            # a leafy, scalloped edge: leaves pointing outward round the outline
            if edge > 0.86 or y > crown_bottom(x) - 22 * k:
                out_a = math.atan2(y - CROWN[1] if y < CROWN[1] else 1.2 * (y - 600), x - CROWN[0])
                for _ in range(3):
                    th = out_a + (next(rnd) - 0.5) * 1.8
                    dist = (13 + next(rnd) * 7) * k
                    lx, ly = x + math.cos(th) * dist, y + math.sin(th) * dist
                    if clear(lx, ly):
                        color = t["leaves"][1] if lit > 0.45 else t["leaves"][0]
                        layers[(1, color)].append(leaf(lx, ly, math.degrees(th) + 90, next(rnd) > 0.5))
            # bright leaves on the moonlit side
            if lit > 0.3:
                for _ in range(1 + (lit > 0.5) + (lit > 0.7)):
                    lx, ly = x + (1 + next(rnd) * 13) * k, y - (1 + next(rnd) * 13) * k
                    if not clear(lx, ly):
                        continue
                    color = t["leaves"][3] if lit + (next(rnd) - 0.5) * 0.15 > 0.78 else t["leaves"][2]
                    layers[(2, color)].append(leaf(lx, ly, (next(rnd) - 0.5) * 140, next(rnd) > 0.5))
            # a twig from the nearest branch, unless the cluster already sits on one
            best = min(((math.hypot(x - px, y - py), px, py) for px, py, _ in wood.near(x, y, 140 * k)), default=None)
            if best and 16 * k < best[0] < 140 * k and next(rnd) < 0.75:
                dd, px, py = best
                mx, my = (px + x) / 2, (py + y) / 2 - 0.15 * dd
                if not any(inside(boxes, *bez((px, py), (mx, my), (mx, my), (x, y), u), 2) for u in (0.3, 0.5, 0.7, 0.9)):
                    twigs.append(f'<path d="M{px:.0f} {py:.0f} Q{mx:.0f} {my:.0f} {x:.0f} {y:.0f}"/>')
        gy += step * 0.88

    def group(layer):
        out = []
        for (lay, color), items in sorted(layers.items()):
            if lay == layer:
                op = {0: 0.55, 1: 0.95, 2: 0.95}[lay]
                out.append(f'<g fill="{color}" opacity="{op}">' + "".join(items) + "</g>")
        return "\n".join(out)

    mass = (f'<g fill="{t["crown"]}" opacity="0.35">' + "".join(back_edge) + "</g>"
            f'<g fill="{t["crown"]}" opacity="0.94">' + "".join(back) + "</g>"
            f'<g fill="{t["crown_lit"]}" opacity="0.94">' + "".join(back_lit) + "</g>")
    twig_svg = (f'<g fill="none" stroke="{t["bark_dark"]}" stroke-width="{1.4 * k:.1f}" stroke-linecap="round">'
                + "".join(twigs) + "</g>")
    return {"mass": mass + "\n" + group(0), "twigs": twig_svg, "mid": group(1), "front": group(2)}


def blossoms_near(x, y, count, t, rnd, boxes):
    """Glowing wisp-blue blossoms in the leaves above an earned point."""
    out = []
    for _ in range(count * 4):
        if len(out) == count:
            break
        bx, by = x + (next(rnd) - 0.5) * 100, y - 12 - next(rnd) * 48
        if inside(boxes, bx, by, 6) or not in_crown(bx, by):
            continue
        out.append(use("bl", bx, by, next(rnd) * 72, 0.95 + next(rnd) * 0.45))
    return out


# ---------- roots and portals ----------

def portal(c, x, y, t):
    open_ = c["state"] == "done"
    out = [f'<g opacity="{"1" if open_ else "0.6"}">']
    if open_:
        out.append(f'<circle cx="{x}" cy="{y}" r="30" fill="url(#glow-portal)"/>')
    out.append(f'<circle class="spin" cx="{x}" cy="{y}" r="20" fill="none" stroke="{t["portal"]}" stroke-width="2.5" stroke-dasharray="9 5"/>')
    out.append(f'<circle class="spinr" cx="{x}" cy="{y}" r="13" fill="none" stroke="{t["portal_inner"]}" stroke-width="2" stroke-dasharray="5 4"/>')
    out.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{t["portal_core"]}"/>')
    out.append('</g>')
    out.append(txt(x + 34, y - 4, f'Capstone: {c["name"]}', 15, t["chapter"], SERIF))
    out.append(txt(x + 34, y + 15, f'opens after chapter {c["after"]}', 11, t["muted"], MONO))
    return "\n".join(out)


def roots(t, frac):
    """Roots sized to the tree, in the banner's style. Each main root starts as a tapered bark
    flare at the trunk, then continues as a thin teal line with white nodes at its joints,
    sinking a little as it spreads. Side rootlets leave from most joints."""
    rnd = lcg(33)
    bx, by = trunk_x(TRUNK_BASE), TRUNK_BASE + 2
    bark, lines, nodes = [], [], []

    def clamp(x, y):
        return min(915.0, max(45.0, x)), min(1258.0, max(by, y))

    def taper(p0, p1, w0, w1):
        a = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        nx, ny = -math.sin(a), math.cos(a)
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + 2
        wm = (w0 + w1) / 2
        return (f'<path d="M{p0[0] + nx * w0 / 2:.1f} {p0[1] + ny * w0 / 2:.1f} '
                f'Q{mx + nx * wm / 2:.1f} {my + ny * wm / 2:.1f} {p1[0] + nx * w1 / 2:.1f} {p1[1] + ny * w1 / 2:.1f} '
                f'L{p1[0] - nx * w1 / 2:.1f} {p1[1] - ny * w1 / 2:.1f} '
                f'Q{mx - nx * wm / 2:.1f} {my - ny * wm / 2:.1f} {p0[0] - nx * w0 / 2:.1f} {p0[1] - ny * w0 / 2:.1f} Z" '
                f'fill="{t["bark"]}"/>')

    def line(a, b, width):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        bend = (next(rnd) - 0.5) * 10
        cx, cy = mx - math.sin(ang) * bend, my + math.cos(ang) * bend
        lines.append(f'<path d="M{a[0]:.1f} {a[1]:.1f} Q{cx:.1f} {cy:.1f} {b[0]:.1f} {b[1]:.1f}" fill="none" '
                     f'stroke="{t["root"]}" stroke-width="{width:.1f}" stroke-opacity="0.85" stroke-linecap="round"/>')

    def step(p, ang, length, sink):
        rad = math.radians(ang)
        return clamp(p[0] + math.cos(rad) * length, p[1] + math.sin(rad) * length * 0.45 + sink)

    def rootlet(p, ang, depth):
        """A side rootlet of one or two segments, sometimes with a tiny fork of its own."""
        q = step(p, ang, 34 + next(rnd) * 34, 4 + next(rnd) * 6)
        line(p, q, 1.15 if depth == 0 else 0.95)
        if depth == 0 and next(rnd) > 0.45:
            nodes.append((q[0], q[1], 2.4))
            down = 1 if math.cos(math.radians(ang)) >= 0 else -1
            rootlet(q, ang + down * (18 + next(rnd) * 18), 1)
            if next(rnd) > 0.8:
                rootlet(q, ang - down * (22 + next(rnd) * 16), 1)
        else:
            nodes.append((q[0], q[1], 2.1 if depth else 2.4))

    # main roots: direction (0 = right, 90 = straight down), total length, joints, flare width
    mains = [(174, 370, 5, 17), (151, 300, 4, 17), (126, 205, 3, 13), (96, 120, 3, 11),
             (55, 205, 3, 13), (30, 300, 4, 17), (7, 370, 5, 17)]
    for ang, total, joints, w in mains:
        start = (bx + math.cos(math.radians(ang)) * 10, by + 1)
        seg = total / joints
        flare_end = step(start, ang, seg * 0.8, 3)
        bark.append(taper(start, flare_end, w, 3.4))
        p, a = flare_end, ang
        nodes.append((p[0], p[1], 3.4))
        for j in range(1, joints + 1):
            sinking = 90 - a  # bend gently downward as the root spreads
            a += sinking * 0.08 + (next(rnd) - 0.5) * 14
            q = step(p, a, seg * (0.85 + next(rnd) * 0.3), 3 + next(rnd) * 5)
            line(p, q, max(1.2, 1.9 - j * 0.15))
            inner = 60 < ang < 130  # roots near the middle start close together, so skip their first rootlet
            if j < joints and next(rnd) > 0.25 and not (inner and j == 1):  # most joints send out a rootlet, angled down
                side = 1 if math.cos(math.radians(a)) >= 0 else -1
                rootlet(q, a + side * (32 + next(rnd) * 26), 0)
            p = q
            nodes.append((p[0], p[1], 3.4 if j < joints else 2.9))

    out = bark + lines
    for x, y, r in nodes:
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{t["node"]}"/>')
    return "\n".join(out)


def skeleton(t, wood, corridor, pad=6.0):
    """The tree's wood: the trunk, three leaders that hold up the crown's dome, the group limbs
    and the chapter tiers. Fills `wood` with branch points (for twigs to grow from) and
    `corridor` with the branches that leaves must not hide."""
    layers = defaultdict(list)

    def add_wood(path, keep_clear):
        for i, (x, y) in enumerate(path.pts):
            if i % 3 == 0:
                wood.add(x, y)
            if keep_clear:
                corridor.add(x, y, path.width(i) / 2 + pad)

    for y in range(TRUNK_TOP, 900, 6):
        wood.add(trunk_x(y), y)
    tx = trunk_x(TRUNK_TOP)
    extra = [
        Bough([((tx - 4, TRUNK_TOP + 6), (440, 380), (412, 300), (392, 222))], 12, 2.5, seed=91, amp=3),
        Bough([((tx + 4, TRUNK_TOP + 6), (528, 380), (552, 300), (572, 218))], 11, 2.5, seed=92, amp=3),
        Bough([((tx, TRUNK_TOP + 4), (476, 390), (490, 300), (480, 204))], 8, 2.2, seed=93, amp=3),
        Bough([((412, 300), (370, 286), (330, 270), (282, 250))], 5, 1.8, seed=94, amp=2),
        Bough([((552, 300), (600, 284), (650, 268), (706, 252))], 5, 1.8, seed=95, amp=2),
        Bough([((396, 250), (360, 232), (330, 226), (300, 226))], 3.5, 1.5, seed=96, amp=1.5),
        Bough([((566, 248), (610, 230), (650, 224), (690, 226))], 3.5, 1.5, seed=97, amp=1.5),
        # a limb filling the gap on the right between Building and Networking
        Bough([((trunk_x(690) + 6, 690), (620, 676), (740, 662), (868, 672))], 9, 2.2, seed=98, amp=3),
        Bough([((trunk_x(760) - 6, 760), (440, 752), (426, 742), (412, 738))], 5, 2, seed=99, amp=1),
    ]
    for p in extra:
        layers["branches"].append(p.svg(t))
        add_wood(p, keep_clear=False)

    chapter_paths = {}
    for name, side, y0, fork, members in GROUPS:
        d = -1 if side == "L" else 1
        start = (trunk_x(y0) + d * (trunk_w(y0) / 2 - 6), y0)
        if fork:
            drawing, centre = limb(start, fork, t["strands"], t)
            layers["limbs"].append(drawing)
            for x, y in centre:
                wood.add(x, y)
                corridor.add(x, y, 8 + pad)
            chapter_paths.update(tier_paths(side, fork, members[0], members[1], t["strands"]))
        else:
            gid = members[0]
            ty, _, _, tip = TIERS[gid]
            rise = (start[0] + d * 92, ty)
            chapter_paths[gid] = Bough([(start, (start[0] + d * 40, y0 - 4), (rise[0] - d * 34, ty + 1), rise),
                                       (rise, (rise[0] + d * 80, ty - 2), (tip - d * 110, ty + 7), (tip, ty - 5))],
                                      11, 2.2, seed=gid * 7 + 3)
    for gid, path in chapter_paths.items():
        layers["branches" if path.color is None else "tiers"].append(path.svg(t))
        add_wood(path, keep_clear=True)
    layers["paths"] = chapter_paths
    return layers


def bare_tree(t, k=2.4, seed=5, blooms=0, pad=2.0):
    """The same tree with no chapters on it, for small copies (the quest box and the banner).
    k makes the leaves larger so they still read as maple leaves when the tree is shrunk.
    blooms scatters that many glowing wisp-blue blossoms through the crown."""
    if "crown_small" in t:  # a small tree needs a deeper shade inside its crown to look solid
        t = dict(t, crown=t["crown_small"][0], crown_lit=t["crown_small"][1])
    wood, corridor = Grid(), Grid()
    layers = skeleton(t, wood, corridor, pad=pad)
    leaves = foliage(t, [], wood, corridor, lcg(seed), k)
    rnd, flowers = lcg(seed + 16), []
    for _ in range(blooms * 6):
        if len(flowers) == blooms:
            break
        x, y = 60 + next(rnd) * 840, 210 + next(rnd) * 700
        if in_crown(x, y) and crown_r(x, y) < 0.95:
            flowers.append(use("bl", x, y, next(rnd) * 72, 1.5 * k + next(rnd) * 0.8))
    # soften the mass of the crown so its clumps read as foliage, not as separate discs
    fid = f"mb{seed}{int(k * 10)}"
    mass = (f'<defs><filter id="{fid}" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="{k * 5:.1f}"/></filter></defs>'
            f'<g filter="url(#{fid})">{leaves["mass"]}</g>')
    parts = [mass, trunk(t), *layers["branches"], *layers["limbs"], *layers["tiers"],
             leaves["twigs"], leaves["mid"], leaves["front"], "".join(flowers)]
    return "\n".join(parts)


# ---------- the whole picture ----------

def render(theme, data_path=DATA):
    t = THEMES[theme]
    data = json.loads(Path(data_path).read_text())
    chapters = {c["plan_goal"]: c for c in data["chapters"]}
    points = [p for c in data["chapters"] for p in c["points"]]
    steps_done = sum(p["done"] for p in points)
    earned = sum(1 for p in points if p["done"] >= p["total"])
    frac = steps_done / max(1, sum(p["total"] for p in points))

    # the next knowledge point to learn: first unearned point of the active chapter
    nxt = None
    for c in data["chapters"]:
        if c["state"] == "active":
            for i, p in enumerate(c["points"]):
                if p["done"] < p["total"]:
                    nxt = (c["plan_goal"], i)
                    break
            break
    next_words = " ".join(chapters[nxt[0]]["points"][nxt[1]]["label"]) if nxt else "all points earned"

    boxes = []  # areas of words, kept clear of leaves and sparkles
    rnd = lcg(11)
    wood, corridor = Grid(), Grid()  # every branch point; the branches leaves must not hide
    layers = defaultdict(list)

    def header(c, x, y_title, side):
        """Chapter title, then on the line below: steps passed, and tags for related projects."""
        c_done = sum(q["done"] for q in c["points"])
        c_total = sum(q["total"] for q in c["points"])
        anchor = "end" if side == "L" else "start"
        title = f'{c["numeral"]} \u00b7 {c["name"]}'
        out = [txt(x, y_title, title, 18, t["chapter"], SERIF, anchor, halo=t["halo"])]
        boxes.append(text_box(x, y_title, title, 18, SERIF, anchor))
        y2 = y_title + 18
        steps = f'{c_done}/{c_total} steps \u00b7'
        names = c.get("projects", [])
        widths = [17 + len(n) * 6.3 + 7 for n in names]
        tags_w = sum(widths) + 6 * max(0, len(names) - 1)
        if not names:
            line = f'{steps} no related projects yet'
            out.append(txt(x, y2, line, 11, t["muted"], MONO, anchor, halo=t["halo"]))
            boxes.append(text_box(x, y2, line, 11, MONO, anchor))
            return out
        steps_w = len(steps) * 6.6
        x0 = x - tags_w if side == "L" else x + steps_w + 8
        out.append(txt(x0 - 8 if side == "L" else x, y2, steps, 11, t["muted"], MONO, anchor if side == "R" else "end",
                       halo=t["halo"]))
        for name, w in zip(names, widths):
            drawing, _ = project_tag(x0, y2, name, t)
            out.append(drawing)
            x0 += w + 6
        left = x - tags_w - 8 - steps_w if side == "L" else x
        boxes.append((left - 4, y2 - 14, left + steps_w + 8 + tags_w + 4, y2 + 6))
        return out

    layers.update(skeleton(t, wood, corridor))
    chapter_paths = layers.pop("paths")
    for name, side, y0, fork, members in GROUPS:
        if fork:  # the group's name heads the group, just above its upper chapter's title
            d = -1 if side == "L" else 1
            tag_x, tag_y = TITLE_X[side], TIERS[members[0]][0] - 70
            layers["labels"].append(txt(tag_x, tag_y, f"\u2766 {name}" if d > 0 else f"{name} \u2766", 11.5, t["sub"],
                                        MONO, "end" if d < 0 else "start", ' letter-spacing="2"', halo=t["halo"]))
            boxes.append(text_box(tag_x, tag_y, name + "    ", 11.5, MONO, "end" if d < 0 else "start"))

    for gid, path in chapter_paths.items():
        c = chapters[gid]
        side = "L" if path.pts[-1][0] < 480 else "R"
        ty, x_first, x_last, _ = TIERS[gid]
        layers["labels"].extend(header(c, TITLE_X[side], ty - 48, side))
        pts = c["points"]
        n = len(pts)
        xs = [x_first + (x_last - x_first) * i / max(1, n - 1) for i in range(n)]
        spots = [path.at_x(x) for x in xs]
        for i, (q, ((bx, by), _)) in enumerate(zip(pts, spots)):
            if q["done"] >= q["total"]:
                state = "earned"
            elif nxt == (gid, i):
                state = "next"
            elif q["done"] > 0:
                state = "partial"
            else:
                state = "off"
            layers["buds"].append(bud(bx, by, i + 1, state, t, (q["done"], q["total"])))
            layers["bloom_at"].append((bx, by, state))
            boxes.append((bx - 13, by - 13, bx + 13 + 30, by + 16))
            for j, line in enumerate(q["label"]):
                ly = by + 27 + j * 13
                layers["labels"].append(txt(bx, ly, line, 11.5, t["label"], MONO, "middle", halo=t["halo"]))
                boxes.append(text_box(bx, ly, line, 11.5, MONO, "middle"))
        for a, b in zip(xs, xs[1:]):  # arrows between points show the order
            (cx_, cy_), ca = path.at_x((a + b) / 2)
            layers["arrows"].append(chevron(cx_, cy_, ca, t))

    leaves = foliage(t, boxes, wood, corridor, lcg(5))

    # blossoms in the crown above earned points, a closed bud above points in progress
    brnd = lcg(21)
    blossoms = []
    for bx, by, state in layers["bloom_at"]:
        if state == "earned":
            blossoms += blossoms_near(bx, by, 5, t, brnd, boxes)
        elif state in ("partial",):
            blossoms += [f'<circle cx="{bx + (next(brnd) - 0.5) * 40:.0f}" cy="{by - 22 - next(brnd) * 20:.0f}" '
                         f'r="2.6" fill="{t["blossom"]}"/>']

    p = []
    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in t["sky"])
    p.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="st-t st-d">')
    p.append('<title id="st-t">Main quest: my AI study plan</title>')
    desc = "; ".join(f'{c["numeral"]}. {c["name"]}: ' + ", ".join(" ".join(x["label"]) for x in c["points"])
                     for c in data["chapters"])
    p.append(f'<desc id="st-d">A spirit tree shaped like a Japanese maple. Each tier of branches is a chapter and '
             f'each bud a knowledge point, learned from the trunk outward; earned points open into glowing wisp-blue blossoms. '
             f'Purple portal tags name related projects, which do not count as progress. '
             f'{earned} of {len(points)} points earned. {escape(desc)}.</desc>')
    p.append('<defs>')
    p.append(f'<linearGradient id="st-sky" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>')
    for key, color in (("next", t["glow_next"]), ("on", t["glow_on"]), ("portal", t["portal"]), ("body", t["sky_glow"])):
        p.append(f'<radialGradient id="glow-{key}"><stop offset="0" stop-color="{color}" stop-opacity="0.65"/>'
                 f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')
    p.append(defs_shapes(t))
    env = environment(t, "st", W, H, 860, (480, 640), seed=4)
    p.append(env["defs"])
    p.append('</defs>')
    p.append('<style>.pulse{animation:pu 3s ease-in-out infinite}.tw{animation:tw 4s ease-in-out infinite}'
             '.spin{animation:sp 24s linear infinite;transform-box:fill-box;transform-origin:center}'
             '.spinr{animation:sp 36s linear infinite reverse;transform-box:fill-box;transform-origin:center}'
             '@keyframes pu{0%,100%{opacity:.45}50%{opacity:1}}@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}'
             '@keyframes sp{to{transform:rotate(360deg)}}'
             '@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>')
    p.append('<g>')
    p.append(env["sky"])

    # header: title, subtitle, legend
    head = []
    title = "Main quest: my AI study plan"
    if t["shadow"]:
        head.append(txt(481.5, 61.5, title, 32, t["shadow"], SERIF, "middle", ' opacity="0.25"'))
    head.append(txt(480, 60, title, 32, t["title"], SERIF, "middle", ' letter-spacing="0.5"'))
    sub = f'the tree blooms as I learn · {earned} of {len(points)} points earned · next: {next_words}'
    head.append(txt(480, 89, sub, 14, t["sub"], MONO, "middle", ' letter-spacing="0.5"'))
    lx, ly = 196, 122
    head.append(bud(lx, ly - 4, 1, "earned", t, glow=False))
    head.append(txt(lx + 22, ly, "point earned", 12, t["muted"], MONO))
    lx += 146
    head.append(f'<circle cx="{lx}" cy="{ly - 4}" r="10.5" fill="{t["bud_off"]}" stroke="{t["next"]}" stroke-width="2.6"/>')
    head.append(txt(lx + 16, ly, "next to learn", 12, t["muted"], MONO))
    lx += 150
    head.append(bud(lx, ly - 4, 1, "off", t))
    head.append(txt(lx + 16, ly, "not yet", 12, t["muted"], MONO))
    lx += 100
    tag, w = project_tag(lx - 10, ly, "project", t)
    head.append(tag)
    head.append(txt(lx - 10 + w + 8, ly, "related work", 12, t["muted"], MONO))
    head.append(txt(480, 148, "learn each branch from the trunk out · 0/3 = steps passed in tests · projects never count as progress",
                    12, t["muted"], MONO, "middle"))
    boxes += [(80, 66, 880, 156)]

    # sky
    if t["stars"]:
        srnd = lcg(3)
        for i in range(70):
            x, y = next(srnd) * W, 160 + next(srnd) * 760
            r = 0.6 + next(srnd)
            if inside(boxes, x, y) or in_crown(x, y) or crown_r(x, y) < 1.12:
                continue
            p.append(f'<circle class="tw" style="animation-delay:-{i * 0.29 % 4:.2f}s" cx="{x:.0f}" cy="{y:.0f}" '
                     f'r="{r:.1f}" fill="#ffffff"/>')
    p.append(f'<circle cx="{MOON[0]}" cy="{MOON[1]}" r="70" fill="url(#glow-body)"/>')
    p.append(f'<circle cx="{MOON[0]}" cy="{MOON[1]}" r="24" fill="{t["sky_body"]}"/>')
    p.extend(head)

    # hills
    hills = [h.replace("{H}", str(H)) for h in [
        "M0 900 C160 872 300 892 450 880 C620 864 760 892 920 876 L960 872 L960 {H} L0 {H} Z",
        "M0 1000 C140 978 290 998 430 986 C600 968 760 996 900 980 L960 976 L960 {H} L0 {H} Z",
        "M0 1125 C180 1108 340 1124 520 1116 C700 1106 860 1124 960 1118 L960 {H} L0 {H} Z",
    ]]
    p.append(env["ground"]("".join(f'<path d="{d}" fill="{color}"/>' for d, color in zip(hills, t["hills"]))))

    # tree, back to front: roots, the dark mass of the crown, wood, twigs, leaves, blossoms
    p.append(roots(t, frac))
    p.append('<defs><filter id="st-mass" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="5"/></filter></defs>'
             f'<g filter="url(#st-mass)">{leaves["mass"]}</g>')
    p.append(trunk(t))
    p.extend(layers["branches"])
    p.extend(layers["limbs"])
    p.extend(layers["tiers"])
    p.append(leaves["twigs"])
    p.append(leaves["mid"])
    p.append(leaves["front"])
    if blossoms:
        p.append("<g>" + "".join(blossoms) + "</g>")

    # falling petals, one pair for each point earned; fireflies, more as steps are earned
    frnd = lcg(42)
    petals, made = min(40, 2 * earned), 0
    for i in range(petals * 8):
        if made == petals:
            break
        x, y = 70 + next(frnd) * 820, 900 + next(frnd) * 200
        if abs(x - 480) < 40 or inside(boxes, x, y, 6):
            continue
        made += 1
        p.append(f'<g opacity="0.85">{use("pt", x, y, next(frnd) * 360, 0.9 + next(frnd) * 0.5)}</g>')
    count, made = min(50, 12 + steps_done // 2), 0
    for i in range(count * 6):
        if made == count:
            break
        x, y = 40 + next(frnd) * 880, 170 + next(frnd) * 930
        if inside(boxes, x, y, 4):
            continue
        made += 1
        p.append(f'<circle class="tw" style="animation-delay:-{i * 0.37 % 5:.2f}s" cx="{x:.0f}" cy="{y:.0f}" '
                 f'r="{1.2 + next(frnd) * 1.5:.1f}" fill="{t["firefly"]}"/>')

    p.extend(layers["arrows"])
    p.extend(layers["labels"])
    p.extend(layers["buds"])

    # portals
    p.append(txt(480, 1302, "PORTALS · capstone projects, each opened by finishing a chapter", 12, t["sub"], MONO,
                 "middle", ' letter-spacing="1.5"'))
    for c, x in zip(data["capstones"], (176, 520)):
        p.append(portal(c, x, 1332, t))

    p.append('</g></svg>')
    return "\n".join(p) + "\n"


# ---------- the main-quest box for my profile ----------

CARD_W, CARD_H = 960, 258


def render_card(theme, data_path=DATA):
    """A wide quest box for my GitHub profile: the same tree in miniature (it blooms as points
    are earned), the plan's seven chapters as buds along a branch, overall progress, the next
    point to learn, and a pointer to the full tree in this repo."""
    t = THEMES[theme]
    data = json.loads(Path(data_path).read_text())
    points = [p for c in data["chapters"] for p in c["points"]]
    earned = sum(1 for p in points if p["done"] >= p["total"])
    steps_done = sum(p["done"] for p in points)
    nxt = None
    for c in data["chapters"]:
        if c["state"] == "active":
            nxt = next((p for p in c["points"] if p["done"] < p["total"]), None)
            break
    next_words = " ".join(nxt["label"]) if nxt else "all points earned"
    boxes = []

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CARD_W} {CARD_H}" width="{CARD_W}" '
           f'height="{CARD_H}" role="img" aria-labelledby="qc-t qc-d">',
           '<title id="qc-t">Main quest: my AI study plan</title>',
           f'<desc id="qc-d">A quest box with a small maple tree that blossoms as knowledge points are earned. '
           f'{earned} of {len(points)} points earned; next: {escape(next_words)}. Seven chapters: '
           + escape("; ".join(f'{c["numeral"]}. {c["name"]}' for c in data["chapters"])) + '.</desc>',
           '<defs>',
           '<linearGradient id="qc-sky" x1="0" y1="0" x2="0" y2="1">'
           + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in t["sky"]) + '</linearGradient>']
    for key, color in (("next", t["glow_next"]), ("on", t["glow_on"]), ("body", t["sky_glow"])):
        out.append(f'<radialGradient id="glow-{key}"><stop offset="0" stop-color="{color}" stop-opacity="0.65"/>'
                   f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')
    out.append(defs_shapes(t, k=2.4))
    env = environment(t, "qc", CARD_W, CARD_H, 188, (480, 120), seed=6)
    out.append(env["defs"])
    out.append('</defs>')
    out.append('<style>.pulse{animation:pu 3s ease-in-out infinite}.tw{animation:tw 4s ease-in-out infinite}'
               '@keyframes pu{0%,100%{opacity:.45}50%{opacity:1}}@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}'
               '@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>')
    out.append('<g>')
    out.append(env["sky"])

    # words first, so stars and leaves can keep off them
    words = []
    words.append(txt(40, 44, "\u2766 MAIN QUEST", 12.5, t["sub"], MONO, extra=' letter-spacing="3"', halo=t["halo"]))
    words.append(txt(40, 84, "My AI study plan", 34, t["title"], SERIF, extra=' letter-spacing="0.5"', halo=t["halo"]))
    words.append(txt(40, 111, "7 chapters \u00b7 30 knowledge points \u00b7 each one earned by passing a test with Claude",
                     13, t["muted"], MONO, halo=t["halo"]))
    boxes += [(30, 26, 640, 118)]
    progress = f"{earned} of {len(points)} points earned \u00b7 next: {next_words}"
    words.append(txt(40, 222, progress, 13, t["label"], MONO, halo=t["halo"]))
    boxes.append(text_box(40, 222, progress, 13, MONO, "start"))
    cta = "open the skill tree \u2192"
    words.append(f'<rect x="534" y="204" width="186" height="26" rx="13" fill="{t["pill"]}" fill-opacity="0.85" '
                 f'stroke="{t["sub"]}" stroke-width="1.2"/>')
    words.append(txt(627, 222, cta, 13, t["sub"], MONO, "middle"))
    boxes.append((530, 200, 724, 234))

    # sky: stars or nothing, the moon or sun, two low hills
    if t["stars"]:
        srnd = lcg(8)
        for i in range(40):
            x, y = next(srnd) * CARD_W, next(srnd) * 190
            if inside(boxes, x, y, 6) or 740 < x < 950:
                continue
            out.append(f'<circle class="tw" style="animation-delay:-{i * 0.31 % 4:.2f}s" cx="{x:.0f}" cy="{y:.0f}" '
                       f'r="{0.6 + next(srnd) * 0.9:.1f}" fill="#ffffff"/>')
    out.append('<circle cx="708" cy="44" r="38" fill="url(#glow-body)"/>')
    out.append(f'<circle cx="708" cy="44" r="11" fill="{t["sky_body"]}"/>')
    out.append(env["ground"](
        f'<path d="M0 212 C160 198 300 210 460 203 C640 195 800 210 960 198 L960 {CARD_H} L0 {CARD_H} Z" fill="{t["hills"][0]}"/>'
        f'<path d="M0 230 C200 222 380 232 560 226 C720 221 860 230 960 224 L960 {CARD_H} L0 {CARD_H} Z" fill="{t["hills"][2]}"/>'))

    # the tree in miniature, standing on the hill at the right; it blooms as points are earned
    sc = 0.186
    tx, ty = 838 - trunk_x(TRUNK_BASE) * sc, 228 - TRUNK_BASE * sc
    out.append(f'<g transform="translate({tx:.1f} {ty:.1f}) scale({sc})">'
               + bare_tree(t, k=2.4, seed=5, blooms=min(60, earned * 2)) + '</g>')

    # the seven chapters as buds along a leafy branch, in learning order
    branch = Bough([((30, 164), (260, 156), (520, 168), (742, 158))], 6, 2.4, seed=4, amp=2.2)
    out.append(branch.svg(t))
    lrnd = lcg(19)
    leaves = []
    xs = [74 + i * 103 for i in range(len(data["chapters"]))]
    for a, b in zip(xs, xs[1:]):
        for side in (-1, 1):
            (lx, ly), ang = branch.at_x((a + b) / 2 + side * 18)
            rot = math.degrees(ang) + 90 + side * 35 + (next(lrnd) - 0.5) * 20
            color = t["leaves"][2] if side < 0 else t["leaves"][1]
            leaves.append(f'<g fill="{color}">{use("m", lx + side * 4, ly - 9, rot - 180 if side < 0 else rot, 0.95)}</g>')
    (tipx, tipy), ang = branch.at_x(736)
    for rot, color in ((30, 2), (75, 1), (115, 3)):
        leaves.append(f'<g fill="{t["leaves"][color]}">{use("m", tipx + 4, tipy - 2, rot, 1.05)}</g>')
    out.extend(leaves)
    for a, b in zip(xs, xs[1:]):
        (cx_, cy_), ca = branch.at_x((a + b) / 2)
        out.append(chevron(cx_, cy_, ca, t))
    for c, x in zip(data["chapters"], xs):
        (bx, by), _ = branch.at_x(x)
        pts = c["points"]
        got = sum(1 for p in pts if p["done"] >= p["total"])
        state = ("earned" if got == len(pts) else "next" if c["state"] == "active"
                 else "partial" if got or any(p["done"] for p in pts) else "off")
        if state in ("next", "earned"):
            cls = ' class="pulse"' if state == "next" else ""
            out.append(f'<circle{cls} cx="{bx:.1f}" cy="{by:.1f}" r="26" fill="url(#glow-{"next" if state == "next" else "on"})"/>')
        if state == "earned":
            out.append(use("bl", bx, by, 20, 2.9))
        fill, stroke, num_fill, sw = {
            "earned": (t["bud_on"], t["bud_on_stroke"], t["num_on"], 1.8),
            "partial": (t["bud_off"], t["bud_part"], t["bud_part"], 2.4),
            "next": (t["bud_off"], t["next"], t["next"], 2.6),
        }.get(state, (t["bud_off"], t["bud_off_stroke"], t["num_off"], 1.5))
        out.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="14" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        out.append(txt(bx, by + 4, c["numeral"], 11.5 if len(c["numeral"]) < 3 else 10, num_fill, SERIF, "middle",
                       ' font-weight="bold"'))
        label = f"{got}/{len(pts)}"
        color = t["rank_max"] if state == "earned" else t["rank_open"] if state in ("next", "partial") else t["rank_off"]
        w = 8 + len(label) * 6
        out.append(f'<rect x="{bx - w / 2:.1f}" y="{by + 19:.1f}" width="{w}" height="13" rx="6.5" fill="{t["pill"]}" '
                   f'fill-opacity="0.92" stroke="{color}" stroke-width="1"/>')
        out.append(txt(bx, by + 29, label, 9.5, color, MONO, "middle", ' font-weight="bold"'))

    # fireflies, more as steps are earned
    frnd = lcg(44)
    count, made = min(24, 6 + steps_done // 3), 0
    for i in range(count * 8):
        if made == count:
            break
        x, y = 20 + next(frnd) * 720, 20 + next(frnd) * 200
        if inside(boxes, x, y, 6) or 130 < y < 200:
            continue
        made += 1
        out.append(f'<circle class="tw" style="animation-delay:-{i * 0.37 % 5:.2f}s" cx="{x:.0f}" cy="{y:.0f}" '
                   f'r="{1.1 + next(frnd) * 1.2:.1f}" fill="{t["firefly"]}"/>')
    out.extend(words)
    out.append('</g></svg>')
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", type=Path, default=DATA, help="progress JSON to read")
    ap.add_argument("--out", type=Path, default=OUT, help="folder to write the SVGs into")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        for name, draw in (("skill-tree", render), ("quest-card", render_card)):
            path = args.out / f"{name}-{theme}.svg"
            path.write_text(draw(theme, args.data))
            print(f"wrote {path}")


if __name__ == "__main__":
    main()
