#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot's first sourdough.

Draws one warm, readable illustration with Pillow at 3x supersampling,
then downscales to exactly 1024x1024 for smooth, film-like edges.
Deterministic: all randomness is seeded.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 3                 # supersampling factor
W = 1024              # final size
rng = random.Random(20261214)


def sc(v):
    return v * S


def box(b):
    return tuple(v * S for v in b)


def pts(p):
    return [(x * S, y * S) for x, y in p]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vertical_gradient(top, bottom):
    strip = Image.new("RGB", (1, W))
    px = strip.load()
    for y in range(W):
        px[0, y] = lerp(top, bottom, y / (W - 1))
    return strip.resize((W * S, W * S))


def overlay(img, draw_fn, blur=0):
    """Draw on a transparent layer, optionally blur it, composite back."""
    # White RGB under zero alpha: blurring must not mix black into edges.
    layer = Image.new("RGBA", img.size, (255, 252, 245, 0))
    d = ImageDraw.Draw(layer)
    draw_fn(d)
    if blur:
        layer = layer.filter(ImageFilter.GaussianBlur(sc(blur)))
    img.alpha_composite(layer)


def ellipse(d, b, **kw):
    d.ellipse(box(b), **kw)


def rrect(d, b, radius, **kw):
    d.rounded_rectangle(box(b), radius=sc(radius), **kw)


def line(d, p, width, **kw):
    d.line(pts(p), width=int(sc(width)), joint="curve", **kw)


def circle(d, cx, cy, r, **kw):
    ellipse(d, (cx - r, cy - r, cx + r, cy + r), **kw)


def sparkle(d, cx, cy, r, fill):
    """Four-point ta-da sparkle."""
    w = r * 0.22
    d.polygon(pts([(cx, cy - r), (cx + w, cy - w), (cx + r, cy),
                   (cx + w, cy + w), (cx, cy + r), (cx - w, cy + w),
                   (cx - r, cy), (cx - w, cy - w)]), fill=fill)


def puff(d, cx, cy, r, alpha=150):
    """Soft flour-cloud puff: cluster of overlapping white circles."""
    for dx, dy, rr in [(0, 0, 1.0), (-0.7, 0.25, 0.65), (0.7, 0.25, 0.7),
                       (-0.35, -0.4, 0.6), (0.4, -0.35, 0.55)]:
        circle(d, cx + dx * r, cy + dy * r, rr * r,
               fill=(255, 252, 245, alpha))


def splotch(d, cx, cy, r, alpha=200):
    """Irregular flour dusting patch."""
    for _ in range(7):
        a = rng.uniform(0, math.tau)
        dist = rng.uniform(0, r * 0.55)
        rr = rng.uniform(r * 0.35, r * 0.75)
        circle(d, cx + math.cos(a) * dist, cy + math.sin(a) * dist * 0.7,
               rr, fill=(255, 253, 248, alpha))


def draw_kitchen(img):
    d = ImageDraw.Draw(img, "RGBA")

    # Arched window, left: soft daylight glow (low contrast backdrop).
    def window(dd):
        rrect(dd, (58, 120, 300, 560), 110, fill=(255, 240, 205, 255))
        rrect(dd, (58, 120, 300, 560), 110, outline=(214, 160, 110, 255),
              width=int(sc(10)))
        line(dd, [(179, 128), (179, 552)], 8, fill=(214, 160, 110, 255))
        line(dd, [(66, 340), (292, 340)], 8, fill=(214, 160, 110, 255))
        circle(dd, 128, 225, 42, fill=(255, 214, 130, 255))   # sun
        puff(dd, 225, 255, 34, alpha=200)
        puff(dd, 120, 440, 40, alpha=170)
    overlay(img, window)
    # Warm light spilling from the window across the room.
    overlay(img, lambda dd: dd.polygon(
        pts([(90, 180), (300, 300), (700, 900), (180, 900)]),
        fill=(255, 226, 165, 52)), blur=30)

    # Shelf with jars, upper right (kept muted so the robot pops).
    d = ImageDraw.Draw(img, "RGBA")
    rrect(d, (800, 268, 986, 288), 8, fill=(176, 118, 76, 255))
    for x, w, h, col in [(818, 44, 74, (233, 196, 150)),
                         (876, 38, 58, (214, 164, 120)),
                         (928, 46, 84, (240, 208, 168))]:
        rrect(d, (x, 268 - h, x + w, 268), 10, fill=col + (255,))
        rrect(d, (x + 4, 268 - h - 12, x + w - 4, 268 - h + 4), 6,
              fill=(150, 96, 62, 255))
    # Hanging utensils, right wall silhouettes.
    for x, kind in [(838, "spoon"), (892, "whisk"), (946, "ladle")]:
        line(d, [(x, 330), (x, 392)], 7, fill=(160, 110, 78, 200))
        if kind == "whisk":
            ellipse(d, (x - 20, 392, x + 20, 452), outline=(160, 110, 78, 200),
                    width=int(sc(6)))
        else:
            ellipse(d, (x - 19, 390, x + 19, 440), fill=(196, 142, 98, 210))

    # String lights swooping across the top.
    def lights(dd):
        bulb_cols = [(255, 183, 92), (255, 138, 128), (255, 214, 130),
                     (168, 216, 190)]
        prev = None
        for i in range(41):
            t = i / 40
            x = 30 + t * 964
            y = 42 + math.sin(t * math.pi * 2) * 26 + t * 14
            if prev:
                line(dd, [prev, (x, y)], 3, fill=(140, 96, 70, 200))
            prev = (x, y)
            if i % 4 == 2:
                col = bulb_cols[(i // 4) % len(bulb_cols)]
                circle(dd, x, y + 16, 17, fill=col + (70,))
                circle(dd, x, y + 16, 9, fill=col + (255,))
                circle(dd, x - 3, y + 12, 3, fill=(255, 255, 255, 255))
    overlay(img, lights)

    # Wooden counter along the bottom.
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle(box((0, 848, 1024, 1024)), fill=(196, 132, 84, 255))
    d.rectangle(box((0, 848, 1024, 878)), fill=(219, 158, 104, 255))
    for x in range(90, 1024, 170):
        line(d, [(x, 884), (x - 26, 1024)], 5, fill=(170, 110, 68, 160))
    line(d, [(0, 950), (1024, 950)], 4, fill=(170, 110, 68, 120))
    # Soft contact shadow under the robot.
    overlay(img, lambda dd: ellipse(dd, (300, 896, 740, 972),
                                    fill=(120, 66, 36, 110)), blur=16)


TEAL = (63, 168, 160, 255)
TEAL_DARK = (42, 128, 124, 255)
CREAM = (255, 243, 222, 255)
CORAL = (244, 120, 96, 255)
AMBER = (255, 176, 66, 255)
INK = (74, 48, 40, 255)


def draw_loaf_and_board(img):
    """Lopsided sourdough on a tilted board, sagging off the right edge.

    Drawn on its own layer and rotated clockwise so the whole board
    leans the way the loaf is sliding.
    """
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # Board first (loaf sits on it, droop hangs past its right end).
    rrect(d, (206, 268, 812, 314), 20, fill=(172, 112, 66, 255))
    rrect(d, (206, 268, 812, 290), 16, fill=(204, 148, 92, 255))
    for y in (284, 300):
        line(d, [(232, y), (786, y)], 3, fill=(146, 92, 52, 170))

    # Loaf body: tall golden dome, then the sad drooping right end.
    ellipse(d, (292, 92, 724, 292), fill=(222, 154, 78, 255))
    ellipse(d, (616, 158, 850, 378), fill=(222, 154, 78, 255))   # droop
    ellipse(d, (692, 282, 844, 388), fill=(210, 140, 68, 255))   # droop shade
    # Crust shading low on the dome, warm highlight high.
    overlay_loaf = Image.new("RGBA", img.size, (222, 154, 78, 0))
    od = ImageDraw.Draw(overlay_loaf)
    ellipse(od, (322, 200, 716, 304), fill=(196, 122, 54, 110))
    ellipse(od, (348, 104, 636, 212), fill=(246, 196, 120, 140))
    overlay_loaf = overlay_loaf.filter(ImageFilter.GaussianBlur(sc(14)))
    layer.alpha_composite(overlay_loaf)
    d = ImageDraw.Draw(layer)

    # Pale flour dusting across the top of the crust.
    def dust(dd):
        ellipse(dd, (372, 100, 664, 186), fill=(255, 246, 226, 150))
        ellipse(dd, (656, 176, 816, 264), fill=(255, 246, 226, 115))
    dust_layer = Image.new("RGBA", img.size, (255, 246, 226, 0))
    dust(ImageDraw.Draw(dust_layer))
    layer.alpha_composite(dust_layer.filter(ImageFilter.GaussianBlur(sc(10))))
    d = ImageDraw.Draw(layer)

    # Scored slashes: pale diagonal cuts opening along the dome.
    for cx, cy in [(408, 168), (516, 148), (620, 172)]:
        line(d, [(cx - 30, cy + 14), (cx + 30, cy - 14)], 19,
             fill=(255, 240, 210, 255))
        circle(d, cx - 30, cy + 14, 9, fill=(255, 240, 210, 255))
        circle(d, cx + 30, cy - 14, 9, fill=(255, 240, 210, 255))
    # One score on the droop, stretched as it slides.
    line(d, [(712, 262), (782, 232)], 16, fill=(255, 240, 210, 255))
    circle(d, 712, 262, 8, fill=(255, 240, 210, 255))
    circle(d, 782, 232, 8, fill=(255, 240, 210, 255))
    # Toasted speckles.
    for _ in range(46):
        x = rng.uniform(340, 810)
        y = rng.uniform(140, 300)
        circle(d, x, y, rng.uniform(2.5, 5), fill=(176, 104, 44, 130))

    # Rotate clockwise: right side sinks, loaf slides that way.
    layer = layer.rotate(-7, resample=Image.BICUBIC,
                         center=(sc(512), sc(300)))
    img.alpha_composite(layer)

    # Crumbs tumbling off the drooping end.
    d = ImageDraw.Draw(img, "RGBA")
    for x, y, r in [(858, 452, 9), (884, 512, 7), (842, 548, 6),
                    (898, 590, 5), (866, 640, 4)]:
        circle(d, x, y, r, fill=(222, 154, 78, 255))
        circle(d, x - r * 0.3, y - r * 0.3, r * 0.4,
               fill=(246, 196, 120, 255))


def draw_robot(img):
    d = ImageDraw.Draw(img, "RGBA")

    # Wobbly legs: left planted, right kicked up with effort.
    line(d, [(452, 838), (438, 916)], 40, fill=TEAL_DARK)
    line(d, [(578, 838), (646, 884), (700, 862)], 40, fill=TEAL_DARK)
    ellipse(d, (386, 902, 496, 946), fill=CORAL)          # planted foot
    ellipse(d, (662, 830, 766, 874), fill=CORAL)          # lifted foot
    ellipse(d, (386, 902, 496, 924), fill=(255, 160, 140, 255))
    ellipse(d, (662, 830, 766, 852), fill=(255, 160, 140, 255))

    # Arms straining up to the board, elbows flung wide outside the
    # head/body silhouette so the hoist reads at a glance.
    line(d, [(380, 692), (232, 524), (278, 322)], 48, fill=TEAL_DARK)
    line(d, [(380, 692), (232, 524), (278, 322)], 36, fill=TEAL)
    line(d, [(650, 692), (802, 548), (748, 372)], 48, fill=TEAL_DARK)
    line(d, [(650, 692), (802, 548), (748, 372)], 36, fill=TEAL)
    circle(d, 232, 524, 27, fill=TEAL_DARK)               # elbows
    circle(d, 802, 548, 27, fill=TEAL_DARK)
    circle(d, 278, 316, 30, fill=CREAM)                   # hands under board
    circle(d, 748, 366, 30, fill=CREAM)

    # Body leaning left, counterbalancing the sliding loaf.
    rrect(d, (356, 632, 676, 862), 72, fill=TEAL)
    rrect(d, (356, 632, 676, 700), 60, fill=(92, 190, 180, 255))
    # Apron: cream trapezoid, straps, pocket, flour all over it.
    d.polygon(pts([(424, 648), (608, 648), (646, 852), (386, 852)]),
              fill=(255, 250, 238, 255))
    line(d, [(440, 648), (470, 612)], 16, fill=(255, 250, 238, 255))
    line(d, [(592, 648), (562, 612)], 16, fill=(255, 250, 238, 255))
    rrect(d, (462, 756, 570, 838), 16, outline=(226, 196, 160, 255),
          width=int(sc(6)))
    # Little wheat sprig embroidered on the pocket.
    line(d, [(516, 828), (516, 776)], 5, fill=(222, 164, 84, 255))
    for dy in (0, 14, 28):
        line(d, [(516, 786 + dy), (496, 772 + dy)], 5,
             fill=(222, 164, 84, 255))
        line(d, [(516, 786 + dy), (536, 772 + dy)], 5,
             fill=(222, 164, 84, 255))
    # Chest light glowing proud amber above the apron.
    circle(d, 516, 672, 17, fill=AMBER)
    circle(d, 516, 672, 26, fill=(255, 176, 66, 70))

    # Head: big rounded teal shell, cream face plate.
    circle(d, 300, 512, 40, fill=CORAL)                  # ear knobs
    circle(d, 724, 512, 40, fill=CORAL)
    circle(d, 300, 512, 20, fill=AMBER)
    circle(d, 724, 512, 20, fill=AMBER)
    rrect(d, (304, 356, 720, 664), 118, fill=TEAL)
    rrect(d, (304, 356, 720, 452), 100, fill=(96, 196, 186, 255))
    ellipse(d, (356, 398, 668, 632), fill=CREAM)
    # Rosy cheeks.
    overlay(img, lambda dd: (circle(dd, 414, 548, 34,
                                    fill=(255, 150, 138, 150)),
                             circle(dd, 612, 548, 34,
                                    fill=(255, 150, 138, 150))), blur=8)
    d = ImageDraw.Draw(img, "RGBA")

    # Left eye wide and hopeful; right eye squinting with pride.
    ellipse(d, (404, 452, 478, 540), fill=(255, 255, 255, 255))
    circle(d, 444, 500, 27, fill=AMBER)
    circle(d, 444, 500, 27, fill=(255, 176, 66, 90))
    circle(d, 446, 502, 14, fill=INK)
    circle(d, 436, 488, 8, fill=(255, 255, 255, 255))
    d.arc(box((404, 452, 478, 540)), 180, 360, fill=INK, width=int(sc(7)))
    # Squint: glowing amber crescent under a proud raised brow.
    d.pieslice(box((548, 462, 628, 538)), start=15, end=165, fill=AMBER)
    d.arc(box((548, 462, 628, 538)), start=15, end=165, fill=INK,
          width=int(sc(9)))
    line(d, [(410, 436), (470, 424)], 10, fill=INK)      # hopeful brow
    line(d, [(550, 430), (624, 412)], 11, fill=INK)      # proud brow, higher

    # Tiny nose and a big open proud grin with tongue.
    circle(d, 512, 528, 9, fill=CORAL)
    d.pieslice(box((452, 528, 574, 624)), start=8, end=172, fill=INK)
    d.pieslice(box((478, 566, 548, 624)), start=0, end=180,
               fill=(255, 138, 138, 255))

    # Antenna curling out the side with a star tip.
    line(d, [(706, 402), (772, 356), (800, 392)], 12, fill=TEAL_DARK)
    sparkle(d, 806, 402, 26, AMBER)

    # Tiny chef hat askew on the top-left of the head, flour-dusted.
    hat = Image.new("RGBA", img.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(hat)
    for cx, cy, r in [(356, 352, 52), (416, 330, 60), (472, 354, 50)]:
        circle(hd, cx, cy, r, fill=(255, 252, 246, 255))
    rrect(hd, (330, 366, 500, 414), 16, fill=(255, 252, 246, 255))
    rrect(hd, (330, 396, 500, 414), 8, fill=(238, 224, 200, 255))
    hat = hat.rotate(16, resample=Image.BICUBIC, center=(sc(415), sc(390)))
    img.alpha_composite(hat)
    d = ImageDraw.Draw(img, "RGBA")

    # Flour lost the fight all over this robot: head, cheeks, apron.
    def flour(dd):
        splotch(dd, 640, 404, 40, alpha=150)
        splotch(dd, 352, 470, 32, alpha=140)
        splotch(dd, 668, 596, 34, alpha=145)
        splotch(dd, 420, 586, 24, alpha=130)   # white-dusted cheek
        splotch(dd, 606, 500, 20, alpha=115)
        splotch(dd, 452, 716, 44, alpha=120)   # apron (already cream)
        splotch(dd, 586, 800, 38, alpha=115)
        splotch(dd, 372, 668, 26, alpha=140)   # shoulders
        splotch(dd, 660, 664, 26, alpha=140)
    overlay(img, flour, blur=7)

    # Effort drops flying off.
    d = ImageDraw.Draw(img, "RGBA")
    for x, y, r in [(268, 430, 13), (238, 500, 10), (762, 486, 12)]:
        d.polygon(pts([(x, y - r * 1.7), (x - r, y + r * 0.6),
                       (x + r, y + r * 0.6)]), fill=(140, 210, 235, 255))
        circle(d, x, y + r * 0.5, r * 0.85, fill=(140, 210, 235, 255))


def draw_flour_sack(img):
    """Tipped flour sack lower-left, spilling its guts on the counter."""
    sack = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sack)
    # Spilled pile first, under the sack mouth.
    ellipse(d, (52, 896, 330, 976), fill=(255, 252, 245, 255))
    ellipse(d, (120, 872, 290, 950), fill=(255, 255, 250, 255))
    # Sack body leaning over.
    d.polygon(pts([(96, 700), (238, 664), (316, 852), (150, 916),
                   (78, 830)]), fill=(222, 192, 146, 255))
    d.polygon(pts([(96, 700), (160, 686), (196, 916), (150, 916),
                   (78, 830)]), fill=(204, 172, 124, 255))
    # Rolled-open mouth with flour heaped inside.
    ellipse(d, (84, 640, 262, 716), fill=(196, 160, 112, 255))
    ellipse(d, (100, 648, 246, 704), fill=(255, 253, 247, 255))
    puff(d, 176, 656, 40, alpha=220)
    # Stitched label with a wheat sprig.
    rrect(d, (150, 742, 262, 838), 12, fill=(250, 238, 214, 255))
    line(d, [(206, 822), (206, 762)], 6, fill=(198, 140, 72, 255))
    for dy in (0, 16, 32):
        line(d, [(206, 774 + dy), (182, 758 + dy)], 6,
             fill=(198, 140, 72, 255))
        line(d, [(206, 774 + dy), (230, 758 + dy)], 6,
             fill=(198, 140, 72, 255))
    # Tip the whole sack over toward the robot, mid-spill.
    sack = sack.rotate(-9, resample=Image.BICUBIC, center=(sc(190), sc(930)))
    img.alpha_composite(sack)

    # Flour puffs drifting around feet, sack and shoulders.
    def puffs(dd):
        puff(dd, 330, 920, 48, alpha=110)
        puff(dd, 720, 922, 42, alpha=95)
        puff(dd, 238, 640, 38, alpha=85)
        puff(dd, 800, 650, 34, alpha=80)
    overlay(img, puffs, blur=10)


def main():
    img = vertical_gradient((255, 233, 199), (247, 201, 155)).convert("RGBA")
    draw_kitchen(img)
    draw_robot(img)            # arms up, hands waiting under the board
    draw_loaf_and_board(img)   # board + sagging loaf land on the hands
    # Fingers curling over the board edge so the grip reads.
    d = ImageDraw.Draw(img, "RGBA")
    # Right hand stays hidden behind the drooping loaf end.
    for x, y in [(250, 300), (278, 292), (306, 288)]:
        circle(d, x, y, 15, fill=CREAM)
        circle(d, x, y, 15, outline=(226, 196, 160, 255), width=int(sc(3)))
    draw_flour_sack(img)

    # Ta-da sparkles around the loaf: pride, no words needed.
    d = ImageDraw.Draw(img, "RGBA")
    for x, y, r, col in [(196, 190, 30, AMBER), (852, 168, 34, AMBER),
                         (910, 300, 24, CORAL), (140, 330, 22, CORAL),
                         (512, 84, 26, AMBER), (760, 96, 20, CORAL),
                         (268, 96, 20, CORAL)]:
        sparkle(d, x, y, r, col)
        circle(d, x, y, 5, fill=(255, 255, 255, 255))
    # Drifting flour motes in the warm light.
    for _ in range(70):
        x = rng.uniform(40, 984)
        y = rng.uniform(60, 860)
        circle(d, x, y, rng.uniform(2, 4.5), fill=(255, 252, 244, 120))

    # Gentle vignette to keep the eye on robot + loaf.
    vig = Image.new("RGBA", img.size, (146, 82, 44, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box((-260, -200, 1284, 1224)), outline=(146, 82, 44, 90),
               width=int(sc(180)))
    img.alpha_composite(vig.filter(ImageFilter.GaussianBlur(sc(90))))

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    final = img.convert("RGB").resize((W, W), Image.LANCZOS)
    final.save(os.path.join(out_dir, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
