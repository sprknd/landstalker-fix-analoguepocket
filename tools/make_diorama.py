#!/usr/bin/env python3
"""Generate docs/img/diorama.svg: an isometric room floating in a black void."""
import random

random.seed(7)
TW, TH, TZ = 48, 24, 24          # tile width/height, height of one z unit
OX, OY = 300, 150                # screen origin

BB = [1e9, 1e9, -1e9, -1e9]
def P(x, y, z=0):
    sx, sy = OX + (x - y) * TW / 2, OY + (x + y) * TH / 2 - z * TZ
    BB[0], BB[1], BB[2], BB[3] = min(BB[0], sx), min(BB[1], sy), max(BB[2], sx), max(BB[3], sy)
    return (sx, sy)

def poly(pts, fill, stroke=None, sw=1, extra=""):
    d = " ".join("%.1f,%.1f" % p for p in pts)
    s = ' stroke="%s" stroke-width="%s" stroke-linejoin="round"' % (stroke, sw) if stroke else ""
    return '<polygon points="%s" fill="%s"%s%s/>' % (d, fill, s, extra)

def shade(hex_, k):
    r, g, b = (int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    f = lambda c: max(0, min(255, int(c * k)))
    return "#%02x%02x%02x" % (f(r), f(g), f(b))

def box(x, y, z, w, d, h, top, cls="", line="#14100a"):
    """Axis-aligned box with its min corner at (x,y,z); returns the 3 visible faces."""
    t = [P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h)]
    left = [P(x, y + d, z + h), P(x + w, y + d, z + h), P(x + w, y + d, z), P(x, y + d, z)]
    right = [P(x + w, y, z + h), P(x + w, y + d, z + h), P(x + w, y + d, z), P(x + w, y, z)]
    g = '<g class="%s">' % cls if cls else "<g>"
    g += poly(left, shade(top, .72), line) + poly(right, shade(top, .52), line) + poly(t, top, line)
    return g + "</g>"

out = []
N = 8           # room is N x N tiles
WALL = 4        # wall height in z units
STONE = "#9c8a5c"

# ---- floor slab (thick base, floating) ----
out.append(box(0, 0, -1.4, N, N, 1.4, "#6b5a3a", line="#0d0a05"))
# rough soil underside strata
for i, k in enumerate((.9, 1.05, .85)):
    zz = -0.45 * (i + 1)
    out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="1.5" opacity=".55"/>' % (
        " ".join("%.1f,%.1f" % p for p in (P(0, N, zz), P(N, N, zz), P(N, 0, zz))), shade("#6b5a3a", .55 * k)))

# ---- floor tiles ----
for gx in range(N):
    for gy in range(N):
        k = random.uniform(.9, 1.08)
        base = STONE if (gx + gy) % 2 == 0 else "#8f7e52"
        c = shade(base, k)
        out.append(poly([P(gx, gy), P(gx + 1, gy), P(gx + 1, gy + 1), P(gx, gy + 1)], c, "#4a3d22", 1))
        # inner bevel highlight
        m = .12
        out.append(poly([P(gx + m, gy + m), P(gx + 1 - m, gy + m), P(gx + 1 - m, gy + 1 - m), P(gx + m, gy + 1 - m)],
                        "none", shade(c, 1.18), .8, ' opacity=".5"'))
        if random.random() < .18:  # cracks / pebbles
            a, b = gx + random.uniform(.3, .7), gy + random.uniform(.3, .7)
            out.append('<path d="M%.1f %.1fl%.1f %.1fl%.1f %.1f" stroke="%s" stroke-width=".8" fill="none" opacity=".6"/>' % (
                *P(a, b), random.uniform(-4, 4), random.uniform(1, 3), random.uniform(-4, 4), random.uniform(1, 3), shade(c, .55)))

# ---- back walls (bricks) ----
def wall_left_brick(y0, y1, z0, z1, c):   # plane x = 0, faces +x (right side shading)
    return poly([P(0, y0, z1), P(0, y1, z1), P(0, y1, z0), P(0, y0, z0)], c, "#2a2418", 1)

def wall_right_brick(x0, x1, z0, z1, c):  # plane y = 0, faces +y (left side shading)
    return poly([P(x0, 0, z1), P(x1, 0, z1), P(x1, 0, z0), P(x0, 0, z0)], c, "#2a2418", 1)

BRICK = "#7d7f8f"
rows = WALL * 2
for r in range(rows):
    z0, z1 = r * .5, (r + 1) * .5
    off = .5 if r % 2 else 0
    y = -off
    while y < N:
        a, b = max(0, y), min(N, y + 1)
        out.append(wall_left_brick(a, b, z0, z1, shade(BRICK, random.uniform(.62, .74))))
        y += 1
    x = -off
    while x < N:
        a, b = max(0, x), min(N, x + 1)
        out.append(wall_right_brick(a, b, z0, z1, shade(BRICK, random.uniform(.86, 1.0))))
        x += 1

# wall top caps
out.append(box(-.35, -.35, WALL, .35, N + .35, .3, "#b9b7c4"))
out.append(box(0, -.35, WALL, N, .35, .3, "#b9b7c4"))

# doorway in the right-hand wall
dx0, dx1 = 3.3, 4.5
out.append(poly([P(dx0, 0, 0), P(dx0, 0, 1.7), P((dx0 + dx1) / 2, 0, 2.15), P(dx1, 0, 1.7), P(dx1, 0, 0)], "#050407", "#2a2418", 1.5))
out.append(poly([P(dx0 - .12, 0, 0), P(dx0 - .12, 0, 1.75), P(dx0, 0, 1.75), P(dx0, 0, 0)], "#c9c6d4"))
out.append(poly([P(dx1, 0, 0), P(dx1, 0, 1.75), P(dx1 + .12, 0, 1.75), P(dx1 + .12, 0, 0)], "#c9c6d4"))

# torches on the left wall
def torch(y, z):
    x0, y0 = P(0, y, z)
    s = '<g class="torch" transform="translate(%.1f %.1f)">' % (x0, y0)
    s += '<rect x="-2" y="0" width="4" height="12" fill="#5a3a1a" stroke="#1a0f05"/>'
    s += '<ellipse class="glow" cx="0" cy="-6" rx="22" ry="22" fill="url(#torchglow)"/>'
    s += '<path class="flame" d="M0 -12 C5 -6 4 -1 0 1 C-4 -1 -5 -6 0 -12Z" fill="#ffb12e"/>'
    s += '<path class="flame" d="M0 -8 C2.5 -4 2 -1 0 0 C-2 -1 -2.5 -4 0 -8Z" fill="#fff2a0"/>'
    return s + "</g>"

out.append(torch(2.2, 2.2))
out.append(torch(6.2, 2.2))

# ---- objects, painter order ----
objs = []
# staircase rising toward the back-right
for x, h in ((4, .5), (5, 1), (6, 1.5)):
    for y in (4, 5):
        objs.append(((x + y, h), box(x, y, 0, 1, 1, h, "#a99e7a")))
for y in (2, 3, 4, 5):
    objs.append(((7 + y, 1.5), box(7, y, 0, 1, 1, 1.5, "#b3a984")))
objs.append(((7 + 1, 1.5), box(7, 1, 0, 1, 1, 1.5, "#b3a984")))
# a pillar
objs.append(((1 + 1, 0), box(1, 1, 0, 1, 1, 3, "#c4bea7")))
objs.append(((1 + 1, 3), box(.85, .85, 3, 1.3, 1.3, .35, "#d8d2bb")))
objs.append(((1 + 4, 0), box(1, 4, 0, 1, 1, 3, "#c4bea7")))
objs.append(((1 + 4, 3), box(.85, 3.85, 3, 1.3, 1.3, .35, "#d8d2bb")))
def plant(x, y):
    g = box(x + .3, y + .3, 0, .4, .4, .4, "#8a4a2a", line="#1a0c04")
    cx, cy = P(x + .5, y + .5, .55)
    for dx, dy, r, c in ((-5, -2, 7, "#2f6b3a"), (5, -3, 6, "#3d8048"), (0, -9, 7, "#4a9654"), (-2, -5, 5, "#5aa862")):
        g += '<circle cx="%.1f" cy="%.1f" r="%d" fill="%s" stroke="#0e2412" stroke-width=".8"/>' % (cx + dx, cy + dy, r, c)
    return g
objs.append(((3 + 1, 0), plant(3, 1)))
objs.append(((0 + 7, 0), plant(0, 7)))
# low crate stack
objs.append(((2 + 6, 0), box(2, 6, 0, 1, 1, 1, "#9a6a34")))
objs.append(((1 + 6, 0), box(1, 6, 0, 1, 1, 1, "#8c5f2e")))
objs.append(((1 + 6, 1), box(1, 6, 1, 1, 1, 1, "#9a6a34")))

def chest_on(x, y, z0):
    g = box(x + .15, y + .2, z0, .7, .6, .45, "#b4521e", line="#2b1004")
    g += box(x + .12, y + .17, z0 + .45, .76, .66, .22, "#d8722e", line="#2b1004")
    cx, cy = P(x + .5, y + .83, z0 + .42)
    g += '<rect x="%.1f" y="%.1f" width="5" height="6" fill="#f4d64a" stroke="#2b1004" stroke-width=".8"/>' % (cx - 2.5, cy - 3)
    sx, sy = P(x + .5, y + .5, z0 + 1.3)
    g += '<path class="spark" d="M%.1f %.1fl2 6 6 2-6 2-2 6-2-6-6-2 6-2z" fill="#fff6b0"/>' % (sx, sy - 8)
    return g

objs.append(((7 + 2, 2), chest_on(7, 2, 1.5)))
objs.sort(key=lambda o: o[0])
out += [o[1] for o in objs]

# ---- floating jump blocks in the void (in front of the room) ----
float_blocks = [(11.6, 1.2, 3.0, "#a99e7a", 0), (12.8, 3.4, 4.4, "#a99e7a", 1), (1.2, 11.6, 3.0, "#a99e7a", 2), (3.4, 12.8, 4.4, "#a99e7a", 3)]
for x, y, z, c, i in float_blocks:
    sx, sy = P(x + .5, y + .5, -2.2)
    out.append('<ellipse cx="%.1f" cy="%.1f" rx="16" ry="6" fill="#000" opacity="0"/>' % (sx, sy))
    out.append(box(x, y, z, 1, 1, .7, c, cls="bob b%d" % i))

defs = '''<defs>
<radialGradient id="torchglow"><stop offset="0" stop-color="#ffcf5a" stop-opacity=".55"/><stop offset="1" stop-color="#ffcf5a" stop-opacity="0"/></radialGradient>
<style>
.flame{transform-box:fill-box;transform-origin:50% 100%;animation:flick .35s ease-in-out infinite alternate}
.glow{animation:glow 1.2s ease-in-out infinite alternate}
.spark{transform-box:fill-box;transform-origin:center;animation:spark 1.6s ease-in-out infinite}
.bob{animation:bob 3s ease-in-out infinite}
.b1{animation-delay:-.8s}.b2{animation-delay:-1.6s}.b3{animation-delay:-2.3s}
@keyframes flick{from{transform:scale(1,1)}to{transform:scale(.85,1.12)}}
@keyframes glow{from{opacity:.6}to{opacity:1}}
@keyframes spark{0%,100%{opacity:0;transform:scale(.4)}50%{opacity:1;transform:scale(1)}}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>
</defs>'''

pad = 14
vb = "%d %d %d %d" % (BB[0] - pad, BB[1] - pad - 12, BB[2] - BB[0] + 2 * pad, BB[3] - BB[1] + 2 * pad + 12)
svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="' + vb + '" role="img" '
       'aria-label="검은 허공에 떠 있는 아이소메트릭 돌방: 벽돌 벽, 횃불, 계단, 보물상자, 떠 있는 점프 블록">'
       + defs + "".join(out) + "</svg>")
open("docs/img/diorama.svg", "w").write(svg)
print("ok", len(svg))
