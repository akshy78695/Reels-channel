import cairocffi as cairo, math, random, subprocess, sys, os
src = open('/home/claude/reel/make.py').read()
exec(src[:src.index("def room_bg")])            # W, H, FPS, rr, glow, text, captions ...
OUT = '/home/claude/reel6'
CAP_Y = 1730
CYAN = (0.35, 0.95, 1.0)
SUNC = (1.0, 0.62, 0.2)
EARTH = (0.15, 0.45, 0.95)
ICE = (0.85, 0.95, 1.0)
random.seed(6)
STARS = [(random.uniform(0, W), random.uniform(0, H), random.uniform(0.8, 2.8), random.uniform(0, 6)) for _ in range(220)]
BUBBLES = [(random.uniform(-60, 60), random.uniform(0, 1), random.uniform(5, 14)) for _ in range(30)]
CRITTERS = [(random.uniform(120, 960), random.uniform(1050, 1500), random.uniform(0, 6)) for _ in range(26)]


def space(c, t):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.01, 0.01, 0.05); g.add_color_stop_rgb(1, 0.05, 0.02, 0.11)
    c.set_source(g); c.paint()
    for x, y, r, ph in STARS:
        a = 0.45 + 0.4 * math.sin(t * 2 + ph)
        c.new_sub_path(); c.arc(x, y, r, 0, 7); c.set_source_rgba(1, 1, 1, a); c.fill()


def neon_box(c, s, y=150, col=CYAN, a=1.0, size=70):
    c.save(); c.push_group()
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    w = c.text_extents(s)[4]
    while w > 880:
        size -= 4; c.set_font_size(size); w = c.text_extents(s)[4]
    glow(c, 540, y + size / 2 + 40, w * 0.7, col, 0.25)
    rr(c, 540 - w / 2 - 45, y, w + 90, size + 80, 30); c.set_source_rgba(0.02, 0.03, 0.08, 0.85); c.fill_preserve()
    c.set_source_rgb(*col); c.set_line_width(6); c.stroke()
    text(c, s, 540, y + size + 22, size, (1, 1, 1))
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()


def pop(t, t0, d=0.3):
    return min(1, max(0, (t - t0) / d))


def earth(c, x, y, r, lit=1.0, light_dir=(-1, -0.4), frost=0.0):
    glow(c, x, y, r * 1.8, (0.3, 0.6, 1.0), 0.35 * lit)
    c.save(); c.arc(x, y, r, 0, 7); c.clip()
    c.set_source_rgb(*EARTH); c.paint()
    rnd = random.Random(3)
    for _ in range(9):                                                         # continents
        cx, cy = x + rnd.uniform(-0.7, 0.7) * r, y + rnd.uniform(-0.7, 0.7) * r
        c.new_sub_path(); c.save(); c.translate(cx, cy); c.scale(1, 0.6); c.arc(0, 0, r * rnd.uniform(0.15, 0.32), 0, 7); c.restore()
    c.set_source_rgb(0.2, 0.7, 0.35); c.fill()
    if frost > 0:
        c.set_source_rgba(*ICE, 0.85 * frost); c.paint()
    lx, ly = light_dir
    g = cairo.LinearGradient(x + lx * r, y + ly * r, x - lx * r, y - ly * r)
    g.add_color_stop_rgba(0, 0, 0, 0.02, 0.15 + 0.8 * (1 - lit)); g.add_color_stop_rgba(0.55, 0, 0, 0.02, 0.5 + 0.45 * (1 - lit))
    g.add_color_stop_rgba(1, 0, 0, 0.02, 0.85)
    c.set_source(g); c.paint()
    c.restore()
    c.arc(x, y, r, 0, 7); c.set_source_rgba(0.5, 0.8, 1, 0.5 * lit + 0.15); c.set_line_width(4); c.stroke()


def sun(c, x, y, r, a=1.0):
    if a <= 0:
        return
    glow(c, x, y, r * 4, SUNC, 0.6 * a)
    glow(c, x, y, r * 2, (1, 0.85, 0.4), 0.8 * a)
    c.arc(x, y, r, 0, 7); c.set_source_rgba(1, 0.92, 0.6, a); c.fill()


def ghost(c, x, y, r):
    c.set_dash([14, 12]); c.arc(x, y, r, 0, 7); c.set_source_rgba(1, 0.7, 0.4, 0.55); c.set_line_width(4); c.stroke(); c.set_dash([])


def timer(c, secs, y=560, col=(1, 0.85, 0.3)):
    m, s = int(secs) // 60, int(secs) % 60
    rr(c, 330, y, 420, 150, 24); c.set_source_rgba(0, 0, 0, 0.6); c.fill_preserve()
    c.set_source_rgb(*col); c.set_line_width(5); c.stroke()
    text(c, f'{m:02d}:{s:02d}', 540, y + 118, 110, col)


# 1. hook: the Sun blinks out
def k1(c, t):
    space(c, t)
    gone = t > 1.25
    if not gone:
        sun(c, 540, 820, 170)
    else:
        f = max(0, 1 - (t - 1.25) / 0.35)
        if f > 0:
            c.set_source_rgba(1, 0.95, 0.85, 0.8 * f); c.paint()
        p = (t - 1.25) / 1.2
        if p < 1:
            c.arc(540, 820, 170 + 600 * p, 0, 7); c.set_source_rgba(1, 0.8, 0.5, 0.6 * (1 - p)); c.set_line_width(10); c.stroke()
        ghost(c, 540, 820, 170)
    earth(c, 820, 1330, 110, lit=1.0, light_dir=(-0.5, -1))
    neon_box(c, 'AGAR SURAJ GAYAB HO JAAYE?')
    if t > 2.4:
        text(c, '?', 540, 870, 200, (1, 0.85, 0.3), a=pop(t, 2.4), stroke=12)


# 2. the last sunlight is still on its way
def k2(c, t):
    space(c, t)
    ghost(c, 150, 1000, 110)
    p = min(1, max(0, (t - 0.3) / 3.9))
    front = 150 + (930 - 150) * p
    g = cairo.LinearGradient(front - 260, 0, front, 0)
    g.add_color_stop_rgba(0, 1, 0.8, 0.4, 0); g.add_color_stop_rgba(1, 1, 0.85, 0.5, 0.55)
    c.rectangle(max(150, front - 260), 930, min(260, front - 150), 140); c.set_source(g); c.fill()
    glow(c, front, 1000, 90, (1, 0.9, 0.6), 0.9)
    earth(c, 930, 1000, 95, lit=1.0 if p < 1 else max(0, 1 - (t - 4.2) / 0.3), light_dir=(-1, 0))
    c.move_to(150, 1180); c.line_to(930, 1180); c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(3); c.stroke()
    text(c, '15 crore km', 540, 1250, 56, (0.85, 0.85, 0.95), bold=False)
    timer(c, 500 * p)
    neon_box(c, 'AAKHRI ROSHNI RASTE MEIN HAI', size=62)


# 3. gravity also travels at the speed of light
def k3(c, t):
    space(c, t)
    cx, cy, R = 540, 1000, 360
    c.set_dash([10, 14]); c.arc(cx, cy, R, 0, 7); c.set_source_rgba(0.6, 0.8, 1, 0.45); c.set_line_width(4); c.stroke(); c.set_dash([])
    ghost(c, cx, cy, 90)
    rip = (t - 0.3) / 4.6                                                          # ripple reaches the orbit at the end
    for k in range(4):
        r = R * (rip - k * 0.22)
        if 0 < r < R * 1.05:
            c.arc(cx, cy, r, 0, 7); c.set_source_rgba(0.75, 0.45, 1, 0.65 * (1 - r / (R * 1.1))); c.set_line_width(8); c.stroke()
    t_release = 4.9
    w = 0.55
    if t < t_release:
        ang = -2.2 + w * t
        ex, ey = cx + R * math.cos(ang), cy + R * math.sin(ang)
    else:
        a0 = -2.2 + w * t_release
        bx, by = cx + R * math.cos(a0), cy + R * math.sin(a0)
        d = (t - t_release) * w * R
        ex, ey = bx - math.sin(a0) * d, by + math.cos(a0) * d
        c.move_to(bx, by); c.line_to(ex, ey); c.set_source_rgba(1, 0.4, 0.4, 0.8); c.set_line_width(5); c.stroke()
    earth(c, ex, ey, 60, lit=0.9, light_dir=(cx - ex, cy - ey) if False else ((cx - ex) / R, (cy - ey) / R))
    neon_box(c, 'GRAVITY = ROSHNI KI RAFTAAR', col=(0.8, 0.55, 1.0), size=64)
    timer(c, min(500, 500 * max(0, t - 0.3) / 4.6), y=1500, col=(0.8, 0.55, 1.0))


# 4. darkness: the Moon goes out, Earth drifts away
def k4(c, t):
    space(c, t)
    dark = pop(t, 0.9, 0.4)
    drift = max(0, t - 3.8)
    ex, ey, r = 540 - 60 * drift, 1020 - 90 * drift, 300 - 22 * drift
    if drift > 0:
        for k in range(6):
            c.arc(ex + 25 * k, ey + 38 * k, r, 0, 7); c.set_source_rgba(0.3, 0.6, 1, 0.05); c.fill()
    earth(c, ex, ey, r, lit=1 - 0.85 * dark, light_dir=(-1, -0.4))
    moon_lit = 1 - pop(t, 2.4, 0.8)
    mx, my = 900, 520
    glow(c, mx, my, 160, (0.95, 0.95, 0.85), 0.4 * moon_lit)
    c.arc(mx, my, 70, 0, 7); c.set_source_rgb(0.12 + 0.75 * moon_lit, 0.12 + 0.75 * moon_lit, 0.14 + 0.68 * moon_lit); c.fill()
    c.arc(mx, my, 70, 0, 7); c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(3); c.stroke()
    neon_box(c, 'ACHANAK ANDHERA', col=(1, 0.4, 0.4), a=pop(t, 0.9))


# 5. the deep freeze
def k5(c, t):
    space(c, t)
    p1 = min(1, max(0, (t - 0.3) / 2.3)); p2 = min(1, max(0, (t - 3.3) / 2.0))
    temp = 15 - 33 * p1 - 55 * p2
    fr = 0.5 * p1 + 0.5 * p2
    earth(c, 720, 1000, 230, lit=0.55, light_dir=(-1, -0.3), frost=fr)
    rr(c, 150, 600, 90, 760, 45); c.set_source_rgba(1, 1, 1, 0.15); c.fill_preserve(); c.set_source_rgb(0.9, 0.95, 1); c.set_line_width(5); c.stroke()
    lvl = (temp + 80) / 100
    rr(c, 170, 620 + 700 * (1 - lvl), 50, 700 * lvl, 25); c.set_source_rgb(0.4, 0.75, 1.0); c.fill()
    c.arc(195, 1400, 85, 0, 7); c.set_source_rgb(0.4, 0.75, 1.0); c.fill()
    text(c, f'{int(round(temp))}°C', 560, 560, 150, (0.75, 0.9, 1.0), stroke=12)
    lab = '1 SAAL BAAD' if t > 3.3 else ('1 HAFTE BAAD' if t > 0.3 else '')
    if lab:
        neon_box(c, lab, col=(0.55, 0.85, 1.0))


# 6. life near the deep-sea vents
def k6(c, t):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.0, 0.03, 0.1); g.add_color_stop_rgb(1, 0.0, 0.01, 0.03)
    c.set_source(g); c.paint()
    c.move_to(0, 1550)
    for x in range(0, W + 60, 60):
        c.line_to(x, 1520 + 25 * math.sin(x * 0.02))
    c.line_to(W, H); c.line_to(0, H); c.close_path(); c.set_source_rgb(0.04, 0.04, 0.06); c.fill()
    glow(c, 540, 1100, 360, (1, 0.45, 0.15), 0.45 + 0.08 * math.sin(t * 4))
    c.move_to(440, 1560); c.line_to(500, 1120); c.line_to(580, 1120); c.line_to(640, 1560); c.close_path()
    c.set_source_rgb(0.08, 0.06, 0.06); c.fill()
    for bx, ph, r in BUBBLES:
        y = 1100 - ((ph * 900 + t * 160) % 900)
        c.new_sub_path(); c.arc(540 + bx + 10 * math.sin(t * 2 + ph * 9), y, r, 0, 7)
    c.set_source_rgba(1, 0.75, 0.5, 0.35); c.fill()
    a = pop(t, 3.6, 0.8)
    for x, y, ph in CRITTERS:
        glow(c, x, y, 40, (0.3, 1.0, 0.8), 0.5 * a * (0.6 + 0.4 * math.sin(t * 3 + ph)))
        c.new_sub_path(); c.arc(x, y, 6, 0, 7); c.set_source_rgba(0.6, 1, 0.9, a); c.fill()
    neon_box(c, 'SAMUNDAR KI GEHRAAI', col=(0.3, 1.0, 0.8), a=pop(t, 0.1))
    if t > 3.6:
        text(c, 'ZINDAGI?', 540, 820, 120, (0.6, 1, 0.9), a=a, stroke=12)


# 7. ending
def k7(c, t):
    space(c, t)
    earth(c, 540 + 30 * t, 1000 - 20 * t, 70, lit=0.15)
    ghost(c, 230, 1300, 60)
    neon_box(c, 'TUM 8 MINUTE MEIN', y=360, size=86)
    neon_box(c, 'KYA KARTE?', y=540, col=(1, 0.85, 0.3), size=110)
    b = pop(t, 2.2)
    text(c, 'COMMENT KARO', 540, 1460, 76, (1, 1, 1), a=b, stroke=12)
    text(c, 'Follow @ek.tha.kissa', 540, 1550, 52, CYAN, a=b, stroke=10)


SCENES = [
    (4.9, k1, [(0.3, 'Agar Suraj abhi gayab ho jaaye...', False, 1.67), (2.4, 'toh 8 minute tak,', False, 0.8), (3.51, 'tumhe pata bhi nahi chalega.', False, 1.01)]),
    (4.5, k2, [(0.3, 'Kyunki Suraj ki roshni ko hum tak pahunchne mein,', False, 2.18), (2.78, '8 minute 20 second lagte hain.', False, 1.37)]),
    (5.4, k3, [(0.3, 'Aur Dharti bhi usi raaste par ghoomti rahegi...', False, 1.83), (2.67, 'kyunki gravity bhi, roshni ki raftaar se chalti hai.', False, 2.38)]),
    (7.4, k4, [(0.3, 'Phir...', False, 0.46), (1.19, 'achanak andhera.', False, 0.87), (2.64, 'Chaand bhi bujh jaayega,', False, 1.1),
               (4.07, 'aur Dharti seedhi line mein,', False, 1.37), (5.73, 'antariksh mein bhatakne lagegi.', False, 1.34)]),
    (6.3, k5, [(0.3, 'Ek hafte mein,', False, 0.72), (1.3, 'taapmaan minus 18 degree.', False, 1.58), (3.37, 'Ek saal mein...', False, 0.68), (4.67, 'minus 73.', False, 1.21)]),
    (5.5, k6, [(0.3, 'Par samudra ki gehraai mein,', False, 1.27), (1.74, 'Dharti ki andaruni garmi ke paas...', False, 1.6), (3.92, 'zindagi shaayad bachi rahe.', False, 1.18)]),
    (4.0, k7, [(0.3, 'Tum un 8 minuton mein kya karte? Comment karo.', False, 1.98)]),
]


def frame(i, t):
    dur, fn, caps = SCENES[i]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    c.save(); fn(c, t); c.restore()
    captions(c, t, caps, y=CAP_Y)
    return surf


if __name__ == '__main__':
    if sys.argv[1] == 'still':
        i, t = int(sys.argv[2]), float(sys.argv[3])
        frame(i, t).write_to_png(f'{OUT}/still_{i}_{t}.png')
    else:
        files = []
        for i, (dur, _, _) in enumerate(SCENES):
            tmp, fin = f'{OUT}/tmp_s{i}.mp4', f'{OUT}/s{i}.mp4'
            p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}',
                                  '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                                  '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
            for n in range(int(round(dur * FPS))):
                p.stdin.write(bytes(frame(i, n / FPS).get_data()))
            p.stdin.close()
            assert p.wait() == 0
            os.rename(tmp, fin); files.append(fin)
        with open(f'{OUT}/list.txt', 'w') as f:
            f.writelines(f"file '{x}'\n" for x in files)
        subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt',
                               '-c', 'copy', f'{OUT}/video_only6.mp4'])
