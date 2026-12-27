#!/usr/bin/env python3
"""Hamster vs Croissant: wordless rescue. Pure-stdlib PNG renderer.

A tiny hamster in a red scarf hauls a giant croissant across a kitchen
counter toward a tiny arched door that is obviously too small for it.
No words anywhere: strain, scale and the too-small door carry the joke.
"""
import math, os, struct, zlib

W = H = 1024
SS = 2                      # supersample, downsampled for clean edges
w, h = W * SS, H * SS
px = bytearray(w * h * 3)

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

# palette
CREAM=C("f7e8c8"); PEACH=C("f3d9ae"); TILE=C("a8c3a0"); TILE2=C("97b48e")
WOOD=C("b5793f"); WOOD2=C("9c6330"); WOOD3=C("c98d4e")
INK=C("4a2c17"); GOLD=C("e09a35"); GOLD2=C("c97a22"); GOLD3=C("f2bc5e")
GOLD4=C("a85e18"); FUR=C("e8a34c"); FUR2=C("d98a33"); BELLY=C("fff1d6")
PINK=C("f49ac1"); RED=C("d63a2f"); RED2=C("b02a20"); WHITE=C("ffffff")
BLUE=C("7ec8e3"); DOOR=C("6b4226"); GLOW=C("ffd97a")

def blend(x, y, col, a=1.0):
    if 0 <= x < w and 0 <= y < h:
        i = (y * w + x) * 3
        if a >= 1.0:
            px[i], px[i+1], px[i+2] = col
        else:
            px[i]   = int(px[i]   * (1-a) + col[0]*a)
            px[i+1] = int(px[i+1] * (1-a) + col[1]*a)
            px[i+2] = int(px[i+2] * (1-a) + col[2]*a)

def poly(pts, col, a=1.0):
    """Scanline polygon fill. pts in final-image coords."""
    P = [(x*SS, y*SS) for x, y in pts]
    ys = [p[1] for p in P]
    y0, y1 = max(0, int(min(ys))), min(h-1, int(max(ys)))
    n = len(P)
    for y in range(y0, y1+1):
        xs = []
        for i in range(n):
            x1, yy1 = P[i]; x2, yy2 = P[(i+1) % n]
            if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                xs.append(x1 + (y-yy1) * (x2-x1) / (yy2-yy1))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            xa, xb = max(0, int(xs[i])), min(w-1, int(xs[i+1]))
            if xb < xa: continue
            if a >= 1.0:
                base = (y*w + xa) * 3
                px[base:base+(xb-xa+1)*3] = bytes(col) * (xb-xa+1)
            else:
                for x in range(xa, xb+1):
                    blend(x, y, col, a)

def ellipse(cx, cy, rx, ry, col, a=1.0, rot=0.0, a0=0.0, a1=2*math.pi):
    pts = []
    steps = 72
    for i in range(steps+1):
        t = a0 + (a1-a0) * i / steps
        ex, ey = rx*math.cos(t), ry*math.sin(t)
        pts.append((cx + ex*math.cos(rot) - ey*math.sin(rot),
                    cy + ex*math.sin(rot) + ey*math.cos(rot)))
    poly(pts, col, a)

def circle(cx, cy, r, col, a=1.0):
    ellipse(cx, cy, r, r, col, a)

def capsule(x1, y1, x2, y2, r, col, a=1.0):
    steps = max(2, int(math.hypot(x2-x1, y2-y1) / max(1.0, r*0.35)))
    for i in range(steps+1):
        t = i / steps
        circle(x1+(x2-x1)*t, y1+(y2-y1)*t, r, col, a)

def stroke(pts, r, col, a=1.0, close=False):
    seq = list(pts) + ([pts[0]] if close else [])
    for i in range(len(seq)-1):
        capsule(seq[i][0], seq[i][1], seq[i+1][0], seq[i+1][1], r, col, a)

def arc_pts(cx, cy, rx, ry, a0, a1, rot=0.0, steps=40):
    out = []
    for i in range(steps+1):
        t = a0 + (a1-a0) * i / steps
        ex, ey = rx*math.cos(t), ry*math.sin(t)
        out.append((cx + ex*math.cos(rot) - ey*math.sin(rot),
                    cy + ex*math.sin(rot) + ey*math.cos(rot)))
    return out

def bez(p0, p1, p2, p3, steps=36):
    out = []
    for i in range(steps+1):
        t = i/steps; u = 1-t
        out.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0],
                    u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
    return out

def rrect(x, y, rw, rh, r, col, a=1.0):
    pts = []
    for cx, cy, a0 in [(x+r,y+r,math.pi),(x+rw-r,y+r,-math.pi/2),
                       (x+rw-r,y+rh-r,0),(x+r,y+rh-r,math.pi/2)]:
        pts += arc_pts(cx, cy, r, r, a0, a0+math.pi/2, steps=10)
    poly(pts, col, a)

def grad(y_top, y_bot, c_top, c_bot):
    for yy in range(int(y_top*SS), int(y_bot*SS)):
        t = (yy/SS - y_top) / max(1, (y_bot-y_top))
        col = tuple(int(c_top[i]*(1-t)+c_bot[i]*t) for i in range(3))
        base = yy * w * 3
        row = bytes(col) * w
        px[base:base+w*3] = row

# ---------------------------------------------------------------- scene
def draw():
    # wall + counter
    grad(0, 655, CREAM, PEACH)
    grad(655, 1024, WOOD3, WOOD2)
    # sage tiles (subtle, cozy kitchen)
    for row in range(2):
        for col_i in range(7):
            x = 28 + col_i*146 + (73 if row % 2 else 0)
            y = 428 + row*118
            if x > 1000: continue
            rrect(x, y, 128, 100, 16, TILE if (row+col_i) % 2 else TILE2, 0.42)
            rrect(x+8, y+8, 112, 34, 12, WHITE, 0.10)
    # morning window glow, top right
    ellipse(900, 120, 320, 220, GLOW, 0.16)
    ellipse(900, 120, 200, 140, GLOW, 0.16)
    for lx in (300, 724):
        capsule(lx, 0, lx, 96, 4, INK, 0.7)
        ellipse(lx, 168, 120, 62, GLOW, 0.28)
        poly([(lx-58,150),(lx+58,150),(lx+30,92),(lx-30,92)], TILE2)
        poly([(lx-58,150),(lx+58,150),(lx+52,164),(lx-52,164)], C("7d9a74"))
        circle(lx, 162, 17, C("fff3c4")); circle(lx, 162, 10, GLOW)
    # counter planks + front edge
    poly([(0,655),(1024,655),(1024,678),(0,678)], C("e0aa63"))
    for y in (760, 855, 950):
        capsule(0, y, 1024, y, 3, WOOD2, 0.55)
    for x, y in [(180,712),(620,712),(420,808),(860,808),(240,905),(700,905)]:
        capsule(x, y-52, x, y+52, 3, WOOD2, 0.45)
    for cx in (70, 380, 690):
        rrect(cx, 820, 264, 168, 18, WOOD2, 0.45)
        rrect(cx+16, 836, 232, 136, 14, WOOD, 0.55)
        circle(cx+132, 852, 9, C("e8c98a"))
    # soft light pool on counter
    ellipse(620, 760, 460, 120, GLOW, 0.18)

    # tiny arched door (the goal) - far too small for the croissant
    ellipse(78, 700, 76, 18, INK, 0.22)
    door = arc_pts(78, 560, 50, 50, math.pi, 2*math.pi) + [(128,700),(28,700)]
    poly(door, DOOR)
    inner = arc_pts(78, 568, 36, 36, math.pi, 2*math.pi) + [(114,700),(42,700)]
    poly(inner, C("3a2412"))
    poly(arc_pts(78, 572, 29, 29, math.pi, 2*math.pi) + [(107,700),(49,700)], GLOW, 0.9)
    poly(arc_pts(78, 580, 22, 22, math.pi, 2*math.pi) + [(100,700),(56,700)], C("fff3c4"))
    stroke(door, 5, INK, 0.85, close=True)
    circle(116, 632, 6, GOLD3); stroke([(116,632)], 1, INK)  # knob
    # welcome mat
    poly([(16,700),(140,700),(162,736),(-6,736)], RED, 0.9)
    poly([(32,706),(124,706),(138,730),(18,730)], C("e8b04b"), 0.9)

    # empty plate the croissant came from
    ellipse(858, 706, 168, 42, INK, 0.20)
    ellipse(858, 692, 168, 44, WHITE)
    ellipse(858, 690, 132, 32, C("dcebf2"))
    ellipse(858, 688, 96, 22, WHITE)
    stroke(arc_pts(858, 692, 168, 44, 0, 2*math.pi), 4, C("b9cdd6"), 0.9, close=True)

    # shadows
    ellipse(640, 724, 330, 46, INK, 0.20)
    ellipse(300, 742, 150, 30, INK, 0.22)

    # crumb + drag trail from plate to croissant
    for x, y, r in [(905,726,9),(852,738,7),(800,730,10),(748,744,6),
                    (700,736,8),(652,748,6),(610,740,7),(565,752,5)]:
        circle(x, y, r, GOLD2); circle(x-r*0.3, y-r*0.3, r*0.45, GOLD3)
    for i in range(5):  # drag skid marks
        capsule(520+i*70, 736+i*3, 585+i*70, 730+i*3, 4, WOOD2, 0.5)

    # ---------------- giant croissant (segmented crescent) ----------------
    # Overlapping rolled segments, bottoms aligned ON the counter,
    # fat middle tapering to curled horn tips at both ends.
    segs = [  # cx, cy, rx, ry, rot  (cy+ry ~= 665 for every segment)
        (420, 602, 54, 63,  0.55),
        (490, 568, 80, 97,  0.32),
        (578, 548, 99, 117, 0.14),
        (676, 540, 109, 127, 0.0),
        (774, 548, 99, 117, -0.14),
        (862, 568, 80, 97, -0.32),
        (930, 602, 54, 63, -0.55),
    ]
    segs = [(676+(cx-676)*0.92+58, cy, rx*0.92, ry, rot) for cx, cy, rx, ry, rot in segs]
    for cx, cy, rx, ry, rot in segs:      # outline pass = segment ridges
        ellipse(cx, cy, rx+6, ry+6, INK, 0.92, rot)
    for i, (cx, cy, rx, ry, rot) in enumerate(segs):
        ellipse(cx, cy, rx, ry, GOLD3 if i % 2 else GOLD, 1.0, rot)
        ellipse(cx, cy+ry*0.58, rx*0.74, ry*0.34, GOLD2, 0.30, rot)
        ellipse(cx-rx*0.20, cy-ry*0.55, rx*0.40, ry*0.20, C("ffe3a1"), 0.40, rot)
    # curled horn tips
    ellipse(462, 642, 44, 25, INK, 0.92, 0.75); ellipse(462, 642, 38, 20, GOLD3, 1.0, 0.75)
    ellipse(992, 642, 40, 23, INK, 0.92, -0.75); ellipse(992, 642, 34, 18, GOLD3, 1.0, -0.75)
    # flaky crumbs shaken off the left horn
    circle(438, 560, 14, GOLD3); circle(432, 554, 6, C("ffe3a1"))
    circle(420, 610, 9, GOLD2)

    # rope: from hamster hands to a knot round the left horn
    rope = bez((330, 594), (392, 596), (432, 620), (460, 640))
    stroke(rope, 9, C("8a5a2b"))
    stroke(rope, 4, C("c99a58"))
    for t in (0.15, 0.38, 0.62, 0.85):    # rope twist ticks
        i = int(t*(len(rope)-1)); x, y = rope[i]
        capsule(x-7, y-8, x+7, y+8, 3.5, C("8a5a2b"), 0.9)
    ellipse(462, 642, 20, 15, C("8a5a2b"), 1.0, 0.8)   # knot wrap
    ellipse(462, 642, 20, 15, C("c99a58"), 0.0, 0.8)
    stroke(arc_pts(462, 642, 20, 15, 0, 2*math.pi, 0.8), 5, C("8a5a2b"), 1.0, close=True)
    circle(448, 626, 11, C("a9743a")); circle(444, 621, 4, C("d9b075"))

    # ---------------- tiny hamster, leaning into the pull ----------------
    # hero headband tails fluttering behind his head
    for pts in [bez((288,488),(330,464),(358,482),(380,464)) +
                bez((380,464),(362,502),(326,508),(294,514))[::-1],
                bez((294,514),(334,508),(356,528),(378,520)) +
                bez((378,520),(352,548),(322,544),(298,540))[::-1]]:
        poly(pts, RED); stroke(pts, 5, RED2, 0.85, close=True)
    circle(380, 464, 10, RED); circle(378, 520, 9, RED)
    # tail puff
    circle(392, 648, 26, BELLY); stroke(arc_pts(392,648,26,26,0,2*math.pi), 4, INK, 0.7, close=True)
    # body, tilted back against the load
    ellipse(308, 632, 104, 88, INK, 0.9, -0.38)
    ellipse(308, 632, 97, 81, FUR, 1.0, -0.38)
    ellipse(282, 662, 62, 54, BELLY, 1.0, -0.38)       # belly
    ellipse(352, 586, 52, 40, FUR2, 0.8, -0.5)         # back patch
    # slipping feet + skid lines
    for x, y, r in [(238,726,34),(330,738,36)]:
        ellipse(x, y, r, 20, INK, 0.9, -0.15)
        ellipse(x, y, r-6, 15, FUR2, 1.0, -0.15)
        ellipse(x-8, y-2, 12, 7, PINK, 0.8, -0.15)
    for i in range(3):
        capsule(196, 752+i*13, 268, 752+i*13, 4, WOOD2, 0.55)
        capsule(300, 764+i*13, 372, 764+i*13, 4, WOOD2, 0.55)
    # legs
    capsule(272, 692, 246, 720, 20, FUR2); capsule(336, 700, 332, 730, 20, FUR2)
    # head
    circle(222, 540, 78, INK, 0.9); circle(222, 540, 71, FUR)
    # ears flattened back with effort
    circle(264, 470, 27, INK, 0.9); circle(264, 470, 21, FUR2); circle(264, 470, 11, PINK)
    circle(198, 462, 26, INK, 0.9); circle(198, 462, 20, FUR2); circle(198, 462, 10, PINK)
    # huge puffed cheek + muzzle
    ellipse(176, 578, 52, 42, BELLY)
    ellipse(232, 586, 40, 32, BELLY, 0.95)
    circle(140, 556, 13, PINK)                          # nose
    circle(136, 551, 5, WHITE, 0.9)
    # squeezed-shut determined eye ( > shape ) + brow
    stroke([(198,514),(220,528),(198,542)], 6.5, INK)
    stroke([(192,494),(226,501)], 6.5, INK)
    # gritted mouth
    stroke(bez((152,592),(172,602),(192,600),(206,590)), 6, INK)
    for x in (166, 180, 194):
        capsule(x, 594, x, 604, 3.5, INK)
    # blush of effort
    ellipse(238, 562, 20, 12, PINK, 0.65, -0.3)
    # headband across the forehead + knot
    stroke(arc_pts(222, 540, 70, 70, -2.55, -0.45), 17, RED)
    stroke(arc_pts(222, 540, 70, 70, -2.55, -0.45), 17, RED2, 0.25)
    circle(288, 498, 15, RED); circle(288, 498, 15, RED2, 0.0)
    stroke(arc_pts(288,498,15,15,0,2*math.pi), 4, RED2, 0.9, close=True)
    rope2 = bez((332, 594), (394, 596), (434, 620), (460, 640))
    stroke(rope2, 10, C("8a5a2b")); stroke(rope2, 4.5, C("d9b075"))
    for t in (0.2, 0.45, 0.7, 0.9):
        i = int(t*(len(rope2)-1)); x, y = rope2[i]
        capsule(x-7, y-9, x+7, y+9, 3.5, C("8a5a2b"), 0.95)
    circle(448, 626, 11, C("a9743a")); circle(444, 621, 4, C("d9b075"))
    # arms hauling the rope over his shoulder
    capsule(306, 620, 344, 600, 18, FUR2)
    capsule(292, 644, 336, 614, 18, FUR)
    circle(348, 598, 17, FUR2); circle(340, 614, 15, FUR)
    circle(348, 600, 8, PINK); circle(340, 615, 7, PINK)
    # sweat drops flying
    for x, y, r, dx in [(150,452,15,-16),(214,420,18,-8),(292,442,14,10),(112,512,12,-20)]:
        poly([(x+dx, y-r*1.7)] + arc_pts(x, y, r, r, -0.4, math.pi+0.4), BLUE)
        circle(x-r*0.3, y-r*0.2, r*0.32, WHITE, 0.9)

def write_png(path):
    # box downsample SSxSS
    out = bytearray(W*H*3)
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y*SS+dy)*w + x*SS) * 3
                for dx in range(SS):
                    i = base + dx*3
                    r += px[i]; g += px[i+1]; b += px[i+2]
            n = SS*SS; o = (y*W+x)*3
            out[o], out[o+1], out[o+2] = r//n, g//n, b//n
    raw = b"".join(b"\x00" + bytes(out[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

if __name__ == "__main__":
    draw()
    dest = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    print(dest, write_png(dest), "bytes")
