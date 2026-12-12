import cairocffi as cairo, math, random, sys
src = open('/home/claude/reel/make.py').read()
exec(src[:src.index("def room_bg")])          # rr, fill_stroke, glow, char, text, W, H, INK, ...

BROWN = (0.40, 0.25, 0.16)
HAIR = (0.08, 0.06, 0.05)


def serif(c, s, x, y, size, col, a=1, bold=True):
    c.select_font_face('Crimson Text', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); w = c.text_extents(s)[4]
    c.move_to(x - w / 2, y); c.set_source_rgba(*col, a); c.show_text(s)


def curls(c, cx, cy, r, col, seed=1, n=16):
    rnd = random.Random(seed)
    for k in range(n):
        ang = math.pi * (1.05 + 0.9 * k / (n - 1))
        x, y = cx + r * 0.92 * math.cos(ang), cy + r * 0.85 * math.sin(ang)
        c.new_sub_path(); c.arc(x, y, r * (0.26 + 0.06 * rnd.random()), 0, 7)
    c.new_sub_path(); c.save(); c.translate(cx, cy - r * 0.35); c.scale(1, 0.6); c.arc(0, 0, r * 0.98, 0, 7); c.restore()
    c.set_source_rgb(*col); c.fill()


def wobble(c, pts, amp, seed):
    rnd = random.Random(seed)
    c.move_to(*pts[0])
    for x, y in pts[1:]:
        c.line_to(x + rnd.uniform(-amp, amp), y + rnd.uniform(-amp, amp))


def dish(c, x, y, s, rim, cell, glowc, n=26, seed=3):
    glow(c, x, y, 330 * s, glowc, 0.55)
    c.save(); c.translate(x, y); c.scale(s, s * 0.42)
    c.arc(0, 0, 230, 0, 7); c.set_source_rgba(*rim, 0.35); c.fill_preserve()
    c.set_source_rgba(*rim, 0.9); c.set_line_width(10); c.stroke(); c.restore()
    rnd = random.Random(seed)
    for _ in range(n):
        a, r = rnd.uniform(0, 7), rnd.uniform(0, 190) ** 0.5 * 13.5
        cx, cy = x + r * math.cos(a) * s, y + r * math.sin(a) * s * 0.42
        c.new_sub_path(); c.arc(cx, cy, rnd.uniform(9, 17) * s, 0, 7)
    c.set_source_rgb(*cell); c.fill()


# ---------- A. old storybook paper ----------
def style_a(c):
    c.set_source_rgb(0.93, 0.87, 0.74); c.paint()
    rnd = random.Random(5)
    for _ in range(9000):
        c.rectangle(rnd.uniform(0, W), rnd.uniform(0, H), 2, 2)
    c.set_source_rgba(0.45, 0.33, 0.2, 0.18); c.fill()
    for (x, y, r, col) in ((300, 650, 420, (0.85, 0.55, 0.45)), (800, 1300, 480, (0.55, 0.7, 0.75)), (560, 900, 300, (0.95, 0.8, 0.55))):
        c.new_sub_path(); c.arc(x, y, r, 0, 7); c.set_source_rgba(*col, 0.28); c.fill()
    g = cairo.RadialGradient(W / 2, H / 2, 600, W / 2, H / 2, 1250)
    g.add_color_stop_rgba(0, 0.3, 0.2, 0.1, 0); g.add_color_stop_rgba(1, 0.3, 0.2, 0.1, 0.55); c.set_source(g); c.paint()
    ink = (0.22, 0.14, 0.08)
    # portrait in an oval frame
    c.save(); c.translate(540, 760); c.scale(1, 1.25); c.arc(0, 0, 330, 0, 7); c.restore()
    c.set_source_rgba(0.96, 0.9, 0.78, 1); c.fill_preserve(); c.set_source_rgb(*ink); c.set_line_width(8); c.stroke()
    c.save(); c.translate(540, 760); c.scale(1, 1.25); c.arc(0, 0, 330, 0, 7); c.restore(); c.clip()
    c.move_to(260, 1300); c.curve_to(280, 1000, 800, 1000, 820, 1300); c.close_path()
    c.set_source_rgb(0.62, 0.22, 0.2); c.fill_preserve(); c.set_source_rgb(*ink); c.set_line_width(7); c.stroke()
    rr(c, 500, 900, 80, 110, 30); c.set_source_rgb(*BROWN); c.fill()
    curls(c, 540, 720, 175, HAIR, seed=2, n=18)
    c.save(); c.translate(540, 760); c.scale(1, 1.15); c.arc(0, 0, 135, 0, 7); c.restore()
    c.set_source_rgb(*BROWN); c.fill_preserve(); c.set_source_rgb(*ink); c.set_line_width(7); c.stroke()
    curls(c, 540, 700, 150, HAIR, seed=7, n=12)
    for sx in (-48, 48):
        c.move_to(540 + sx - 20, 770); c.curve_to(540 + sx - 8, 782, 540 + sx + 8, 782, 540 + sx + 20, 770)
    c.move_to(510, 845); c.curve_to(525, 862, 555, 862, 570, 845)
    c.set_source_rgb(*ink); c.set_line_width(6); c.stroke()
    for k in range(9):                                                      # pearls
        a = math.pi * (0.2 + 0.6 * k / 8)
        c.new_sub_path(); c.arc(540 + 95 * math.cos(a), 960 + 45 * math.sin(a), 11, 0, 7)
    c.set_source_rgb(0.97, 0.95, 0.9); c.fill()
    c.reset_clip()
    dish(c, 540, 1420, 1.0, ink, (0.85, 0.35, 0.4), (1.0, 0.75, 0.55))
    serif(c, 'Henrietta Lacks', 540, 250, 110, ink)
    serif(c, '1920 - 1951', 540, 330, 60, ink, a=0.7, bold=False)


# ---------- B. shadow silhouettes ----------
def style_b(c):
    g = cairo.LinearGradient(0, 0, 0, H)
    for s, col in ((0, (0.05, 0.08, 0.2)), (0.45, (0.45, 0.2, 0.45)), (0.72, (0.98, 0.5, 0.3)), (1, (1.0, 0.8, 0.45))):
        g.add_color_stop_rgb(s, *col)
    c.set_source(g); c.paint()
    glow(c, 540, 1180, 650, (1, 0.85, 0.6), 0.7)
    c.arc(540, 1180, 230, 0, 7); c.set_source_rgb(1, 0.92, 0.75); c.fill()
    rnd = random.Random(9)
    for _ in range(60):                                                     # cells rising like fireflies
        x, y = rnd.uniform(80, 1000), rnd.uniform(150, 1300)
        r = rnd.uniform(5, 16)
        glow(c, x, y, r * 4, (1.0, 0.6, 0.75), 0.5)
        c.new_sub_path(); c.arc(x, y, r, 0, 7); c.set_source_rgba(1, 0.85, 0.9, 0.9); c.fill()
    blk = (0.02, 0.02, 0.04)
    c.set_source_rgb(*blk)
    c.move_to(0, 1600)                                                       # city / hospital skyline
    for x, h in ((0, 1500), (120, 1450), (220, 1530), (330, 1480), (700, 1460), (800, 1520), (950, 1440), (1080, 1500)):
        c.line_to(x, h); c.line_to(x + 100, h)
    c.line_to(W, 1600); c.close_path(); c.fill()
    c.arc(540, 1440, 95, math.pi, 0); c.fill(); rr(c, 430, 1430, 220, 200, 4); c.fill()     # dome
    c.rectangle(534, 1290, 12, 60); c.fill()
    c.rectangle(0, 1590, W, 400); c.fill()
    # her silhouette, large, foreground
    c.move_to(140, H); c.curve_to(160, 1520, 920, 1520, 940, H); c.close_path(); c.fill()
    rr(c, 490, 1360, 100, 160, 40); c.fill()
    c.save(); c.translate(540, 1250); c.scale(1, 1.15); c.arc(0, 0, 150, 0, 7); c.restore(); c.fill()
    curls(c, 540, 1180, 190, blk, seed=4, n=18)
    # her hand holding a glowing dish
    dish(c, 840, 1560, 0.55, (1, 0.9, 0.8), (1, 0.6, 0.75), (1, 0.7, 0.8), n=14)
    text(c, 'HER CELLS', 540, 320, 120, (1, 1, 1))
    text(c, 'NEVER DIED', 540, 450, 120, (1.0, 0.85, 0.5))


# ---------- C. retro poster ----------
def style_c(c):
    cream, teal, coral, navy = (0.96, 0.91, 0.8), (0.12, 0.45, 0.47), (0.93, 0.4, 0.32), (0.1, 0.13, 0.25)
    c.set_source_rgb(*cream); c.paint()
    c.save(); c.translate(540, 1000)
    for k in range(18):                                                     # sun rays
        a = k * math.pi / 9
        c.move_to(0, 0); c.arc(0, 0, 1400, a, a + math.pi / 18); c.close_path()
    c.set_source_rgba(*teal, 0.18); c.fill(); c.restore()
    c.arc(540, 1000, 440, 0, 7); c.set_source_rgb(*coral); c.fill()
    for y in range(560, 1450, 34):                                          # halftone fade
        for x in range(90, 1000, 34):
            r = max(0, 10 * (1 - abs(y - 1000) / 450) * (1 - abs(x - 540) / 470))
            if r > 0.8:
                c.new_sub_path(); c.arc(x, y, r, 0, 7)
    c.set_source_rgba(*navy, 0.25); c.fill()
    c.move_to(200, 1500); c.curve_to(220, 1180, 860, 1180, 880, 1500); c.close_path(); c.set_source_rgb(*navy); c.fill()
    rr(c, 495, 1060, 90, 140, 30); c.set_source_rgb(*BROWN); c.fill()
    curls(c, 540, 900, 175, navy, seed=6, n=18)
    c.save(); c.translate(540, 950); c.scale(1, 1.15); c.arc(0, 0, 135, 0, 7); c.restore(); c.set_source_rgb(*BROWN); c.fill()
    curls(c, 540, 885, 150, navy, seed=8, n=12)
    for sx in (-48, 48):
        c.move_to(540 + sx - 20, 960); c.curve_to(540 + sx - 8, 972, 540 + sx + 8, 972, 540 + sx + 20, 960)
    c.set_source_rgb(*navy); c.set_line_width(7); c.stroke()
    c.rectangle(0, 1500, W, 420); c.set_source_rgb(*teal); c.fill()
    dish(c, 540, 1640, 1.0, cream, coral, (1, 0.9, 0.7), n=24)
    text(c, 'HeLa', 540, 330, 230, navy)
    text(c, '1951  ·  CELLS THAT NEVER DIED', 540, 430, 46, coral)
    rnd = random.Random(1)
    for _ in range(14000):
        c.rectangle(rnd.uniform(0, W), rnd.uniform(0, H), 2, 2)
    c.set_source_rgba(0.2, 0.15, 0.1, 0.12); c.fill()


# ---------- D. same characters as before ----------
def style_d(c):
    vgrad(c, (0.12, 0.17, 0.2), (0.04, 0.05, 0.07))
    c.rectangle(0, 1350, W, 600); c.set_source_rgb(0.08, 0.1, 0.12); c.fill()
    rr(c, 640, 330, 360, 460, 14); fill_stroke(c, (0.16, 0.24, 0.3), 10)
    glow(c, 820, 560, 300, (0.8, 0.85, 0.7), 0.3)
    rr(c, 80, 1080, 700, 200, 40); fill_stroke(c, (0.85, 0.85, 0.82), 9)                 # hospital bed
    global SKIN
    keep = SKIN; SKIN = (0.48, 0.32, 0.22)
    char(c, 340, 1000, 1.05, body=False, opn=0.0, look=(0.6, 0.1))
    SKIN = keep
    curls(c, 340, 958, 98, HAIR, seed=2, n=12)
    rr(c, 300, 1110, 560, 220, 60); fill_stroke(c, (0.55, 0.68, 0.75), 9)                # blanket
    char(c, 820, 1050, 1.4, shirt=(0.93, 0.93, 0.95), look=(-0.8, 0.2))                   # doctor
    dish(c, 960, 1320, 0.45, (0.9, 0.95, 1.0), (1, 0.45, 0.55), (1, 0.6, 0.7), n=10)
    text(c, '1951', 540, 330, 120, (1, 0.86, 0.2), stroke=12)


if __name__ == '__main__':
    for name, fn in (('A', style_a), ('B', style_b), ('C', style_c), ('D', style_d)):
        s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s); fn(c)
        s.write_to_png(f'style_{name}.png')
