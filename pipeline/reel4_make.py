import cairocffi as cairo, math, random, subprocess, sys, os
src = open('/home/claude/reel/make.py').read()
exec(src[:src.index("def room_bg")])                 # W, H, FPS, rr, glow, text, captions, vgrad, char ...
s2 = open('/home/claude/reel4/styles.py').read()
exec(s2[s2.index("def curls"):s2.index("def wobble")])  # curls()
OUT = '/home/claude/reel4'
BLK = (0.02, 0.02, 0.04)
PINK = (1.0, 0.6, 0.75)
PEACH = (1.0, 0.85, 0.55)
CAP_Y = 1640


def sky(c, stops):
    g = cairo.LinearGradient(0, 0, 0, H)
    for s, col in stops:
        g.add_color_stop_rgb(s, *col)
    c.set_source(g); c.paint()


def zoom(c, z, cy=960):
    c.translate(W / 2, cy); c.scale(z, z); c.translate(-W / 2, -cy)


def cell(c, x, y, r, a=1.0, col=PINK):
    glow(c, x, y, r * 4, col, 0.45 * a)
    c.new_sub_path(); c.arc(x, y, r, 0, 7); c.set_source_rgba(1, 0.88, 0.93, 0.92 * a); c.fill()


def bust(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s); c.set_source_rgb(*BLK)
    c.move_to(-430, 900); c.line_to(-430, 560); c.curve_to(-410, 170, 410, 170, 430, 560); c.line_to(430, 900); c.close_path(); c.fill()
    rr(c, -50, 110, 100, 160, 40); c.fill()
    c.save(); c.scale(1, 1.15); c.arc(0, 0, 150, 0, 7); c.restore(); c.fill()
    curls(c, 0, -70, 190, BLK, seed=4, n=18)
    c.restore()


def person(c, x, y, s, kid=False):
    c.save(); c.translate(x, y); c.scale(s, s); c.set_source_rgb(*BLK)
    c.arc(0, -150, 52, 0, 7); c.fill()
    rr(c, -62, -95, 124, 240 if not kid else 170, 50); c.fill()
    c.restore()


random.seed(21)
RISE = [(random.uniform(60, 1020), random.uniform(0, 1), random.uniform(5, 15), random.uniform(0.6, 1.4)) for _ in range(55)]
STARS = [(random.uniform(0, W), random.uniform(0, 1300), random.uniform(1, 3)) for _ in range(110)]
DROPS = [(random.uniform(0, W), random.uniform(0, H), random.uniform(900, 1300)) for _ in range(90)]
GROW = [(random.gauss(0, 1), random.gauss(0, 1), random.uniform(6, 11)) for _ in range(160)]


# 1. hook: her silhouette against a dusk sky, cells rising from her
def h1(c, t):
    sky(c, ((0, (0.05, 0.07, 0.2)), (0.45, (0.42, 0.18, 0.42)), (0.72, (0.96, 0.48, 0.3)), (1, (1.0, 0.78, 0.45))))
    zoom(c, 1.0 + 0.05 * t / 5.3, 1200)
    glow(c, 540, 1150, 700, (1, 0.85, 0.6), 0.7)
    c.arc(540, 1150, 240, 0, 7); c.set_source_rgb(1, 0.92, 0.75); c.fill()
    for x, ph, r, sp in RISE:
        y = 1300 - ((ph * 1300 + t * 120 * sp) % 1300)
        cell(c, x + 14 * math.sin(t * sp + ph * 9), y, r, a=min(1, (1300 - y) / 300))
    c.set_source_rgb(*BLK); c.rectangle(0, 1580, W, 400); c.fill()
    bust(c, 540, 1120 + 60 * (1 - min(1, t / 1.5)), 1.0)
    a = min(1, max(0, (t - 0.4) / 0.4))
    text(c, '1951', 540, 360, 150, PEACH, a=a, stroke=14)


# 2. hospital ward at night: a doctor takes a sample while she sleeps
def h2(c, t):
    sky(c, ((0, (0.04, 0.1, 0.16)), (1, (0.02, 0.04, 0.07))))
    zoom(c, 1.0 + 0.06 * t / 5.8, 1000)
    glow(c, 330, 600, 520, (0.6, 0.8, 0.9), 0.45)
    rr(c, 110, 290, 440, 600, 10); c.set_source_rgb(0.25, 0.4, 0.5); c.fill()
    c.arc(390, 470, 70, 0, 7); c.set_source_rgb(0.9, 0.95, 0.9); c.fill()
    for x, y, r in STARS[:30]:
        c.new_sub_path(); c.arc(110 + x % 440, 290 + y % 600, r, 0, 7)
    c.set_source_rgba(1, 1, 1, 0.6); c.fill()
    c.set_source_rgb(*BLK); c.set_line_width(16)
    c.rectangle(110, 290, 440, 600); c.stroke(); c.move_to(330, 290); c.line_to(330, 890); c.move_to(110, 590); c.line_to(550, 590); c.stroke()
    c.rectangle(0, 1380, W, 600); c.fill()                                         # floor
    rr(c, 60, 1180, 720, 120, 30); c.fill(); c.rectangle(80, 1290, 24, 200); c.rectangle(740, 1290, 24, 200); c.fill()
    rr(c, 50, 1020, 30, 330, 10); c.fill()                                         # bed head
    c.save(); c.translate(200, 1150); c.scale(1.2, 0.95); c.arc(0, 0, 80, 0, 7); c.restore(); c.fill()   # her head
    curls(c, 170, 1140, 90, BLK, seed=3, n=12)
    c.move_to(240, 1200); c.curve_to(380, 1080, 640, 1110, 760, 1190); c.line_to(760, 1200); c.close_path(); c.fill()
    reach = min(1, max(0, (t - 1.4) / 1.6))                                        # doctor
    c.arc(880, 900, 70, 0, 7); c.fill()
    rr(c, 800, 970, 170, 520, 60); c.fill()
    c.save(); c.translate(830, 1030); c.rotate(-0.4 - 0.5 * reach)
    rr(c, -30, 0, 60, 300, 28); c.fill(); c.restore()
    hx = 830 + 300 * math.sin(0.4 + 0.5 * reach) * -1 * -1
    hx = 830 - 300 * math.sin(0.4 + 0.5 * reach); hy = 1030 + 300 * math.cos(0.4 + 0.5 * reach)
    if t > 4.0:
        a = min(1, (t - 4.0) / 0.5)
        glow(c, hx, hy - 20, 160, PINK, 0.8 * a)
        rr(c, hx - 14, hy - 70, 28, 80, 10); c.set_source_rgba(1, 0.75, 0.85, a); c.fill()
    text(c, 'Baltimore, USA', 540, 240, 52, (0.75, 0.85, 0.9), bold=False, a=min(1, t / 0.6))


# 3. the lab: every other sample dies, hers multiplies
def h3(c, t):
    sky(c, ((0, (0.16, 0.08, 0.05)), (0.6, (0.55, 0.3, 0.12)), (1, (0.85, 0.55, 0.25))))
    zoom(c, 1.0 + 0.05 * t / 5.5, 1100)
    glow(c, 540, 700, 700, (1, 0.75, 0.4), 0.35)
    c.set_source_rgb(*BLK)                                                         # microscope, back left
    rr(c, 120, 760, 60, 330, 18); c.fill()
    c.save(); c.translate(150, 760); c.rotate(0.45); rr(c, -40, -220, 80, 240, 26); c.fill(); c.restore()
    rr(c, 70, 1080, 220, 45, 14); c.fill()
    c.rectangle(0, 1110, W, 850); c.fill()                                         # bench
    for i, x in enumerate((330, 560, 790)):                                        # other samples, back row
        fade = max(0, 1 - max(0, t - 0.6 - 0.5 * i) / 1.2)
        c.save(); c.translate(x, 1090); c.scale(1, 0.35)
        c.arc(0, 0, 80, 0, 7); c.set_source_rgba(0.9, 0.85, 0.8, 0.9); c.set_line_width(7); c.stroke(); c.restore()
        for gx, gy, r in GROW[i * 6:i * 6 + 6]:
            if fade > 0:
                cell(c, x + gx * 20, 1088 + gy * 5, r * 0.7, a=fade, col=(0.9, 0.9, 0.95))
        a = min(1, max(0, (t - 1.6 - 0.5 * i) / 0.4))
        text(c, 'X', x, 1000, 70, (0.95, 0.3, 0.25), a=a)
    x, y = 540, 1300                                                               # hers, front and centre
    c.save(); c.translate(x, y); c.scale(1, 0.38)
    c.arc(0, 0, 200, 0, 7); c.set_source_rgba(1, 0.9, 0.95, 0.95); c.set_line_width(9); c.stroke(); c.restore()
    n = int(6 + 154 * min(1, max(0, (t - 2.6) / 2.6)) ** 2)
    glow(c, x, y, 160 + 300 * n / 160, PINK, 0.5 + 0.4 * n / 160)
    sp = 0.35 + 0.65 * n / 160
    for gx, gy, r in GROW[:n]:
        cell(c, x + max(-2.4, min(2.4, gx)) * 75 * sp, y + max(-2.4, min(2.4, gy)) * 28 * sp, r * 0.8)


# 4. her cells travel the world, then to space
def h4(c, t):
    sky(c, ((0, (0.01, 0.02, 0.08)), (1, (0.05, 0.1, 0.25))))
    for x, y, r in STARS:
        c.new_sub_path(); c.arc(x, y, r, 0, 7)
    c.set_source_rgba(1, 1, 1, 0.7); c.fill()
    c.arc(540, 3300, 2100, 0, 7); c.set_source_rgb(0.03, 0.08, 0.16); c.fill()
    c.arc(540, 3300, 2100, 0, 7); c.set_source_rgba(0.4, 0.7, 1, 0.6); c.set_line_width(8); c.stroke()
    sp = min(1, t / 2.6)                                                           # cells spread over the globe
    for k in range(26):
        a = -math.pi / 2 + (k - 12.5) / 12.5 * 0.5 * sp
        x, y = 540 + 2100 * math.cos(a), 3300 + 2100 * math.sin(a)
        if y < 1420 and abs(k - 12.5) / 12.5 <= sp:
            cell(c, x, y - 12, 9)
    if t > 0.2:                                                                    # plane carrying vials
        px = -200 + 1500 * min(1, (t - 0.2) / 2.6)
        c.save(); c.translate(px, 620); c.set_source_rgb(*BLK)
        rr(c, -130, -18, 260, 36, 18); c.fill()
        c.move_to(-20, 0); c.line_to(-70, 90); c.line_to(10, 0); c.close_path(); c.fill()
        c.move_to(-20, 0); c.line_to(-70, -90); c.line_to(10, 0); c.close_path(); c.fill()
        c.move_to(-120, 0); c.line_to(-150, -55); c.line_to(-100, -5); c.close_path(); c.fill()
        c.restore()
        cell(c, px - 160, 625, 7)
    if t > 2.9:                                                                    # rocket
        p = (t - 2.9) / 1.8
        ry = 1260 - 1300 * p ** 1.6
        for k in range(10):
            glow(c, 540, ry + 150 + k * 40, 90 - k * 7, (1, 0.6, 0.25), 0.5)
        c.save(); c.translate(540, ry); c.set_source_rgb(*BLK)
        rr(c, -40, -120, 80, 240, 30); c.fill()
        c.move_to(-40, -100); c.line_to(0, -190); c.line_to(40, -100); c.close_path(); c.fill()
        c.move_to(-40, 60); c.line_to(-85, 130); c.line_to(-40, 110); c.close_path(); c.fill()
        c.move_to(40, 60); c.line_to(85, 130); c.line_to(40, 110); c.close_path(); c.fill()
        c.restore()
        cell(c, 540, ry - 40, 12)


# 5. the twist: a family at home that never knew
def h5(c, t):
    sky(c, ((0, (0.1, 0.12, 0.18)), (1, (0.2, 0.22, 0.28))))
    zoom(c, 1.0 + 0.05 * t / 7.4, 1100)
    for x, y, v in DROPS:
        yy = (y + v * t) % H
        c.move_to(x, yy); c.line_to(x - 8, yy + 40)
    c.set_source_rgba(0.75, 0.8, 0.9, 0.35); c.set_line_width(3); c.stroke()
    c.set_source_rgb(*BLK); c.rectangle(0, 1420, W, 600); c.fill()
    c.move_to(160, 1430); c.line_to(160, 900); c.line_to(540, 600); c.line_to(920, 900); c.line_to(920, 1430); c.close_path(); c.fill()
    c.rectangle(760, 640, 70, 200); c.fill()
    glow(c, 540, 1050, 380, (1, 0.8, 0.45), 0.5)
    rr(c, 330, 900, 420, 320, 6); c.set_source_rgb(1, 0.82, 0.5); c.fill()        # lit window
    person(c, 420, 1180, 1.0); person(c, 560, 1210, 0.75, kid=True); person(c, 660, 1215, 0.7, kid=True)
    c.set_source_rgb(*BLK); c.set_line_width(14)
    c.rectangle(330, 900, 420, 320); c.stroke(); c.move_to(540, 900); c.line_to(540, 1220); c.stroke()
    a = min(1, max(0, (t - 0.2) / 0.5)) * (1 - min(1, max(0, (t - 2.6) / 0.4)))
    text(c, '1920 - 1951', 540, 380, 110, PEACH, a=a, stroke=12)
    if t > 5.8:                                                                    # far away, the dish still glows
        b = min(1, (t - 5.8) / 0.6)
        glow(c, 900, 300, 220, PINK, 0.6 * b)
        cell(c, 900, 300, 16, a=b)
        text(c, 'Rs. 0', 540, 400, 130, (1, 0.4, 0.35), a=b, stroke=12)


# 6. ending: the cells still alive, named HeLa
def h6(c, t):
    c.set_source_rgb(0.02, 0.01, 0.04); c.paint()
    pulse = 1 + 0.08 * math.sin(t * 4)
    glow(c, 540, 1000, 650 * pulse, PINK, 0.55)
    for gx, gy, r in GROW:
        cell(c, 540 + gx * 110 * pulse, 1000 + gy * 110 * pulse, r)
    a = min(1, max(0, (t - 1.2) / 0.4))
    sc = 1 + 0.2 * max(0, 1 - abs(t - 1.3) / 0.2)
    c.save(); c.translate(540, 520); c.scale(sc, sc)
    text(c, 'HeLa', 0, 0, 240, (1, 0.92, 0.95), a=a, stroke=16); c.restore()
    text(c, 'Henrietta Lacks  ·  1920 - 1951', 540, 620, 46, (0.85, 0.75, 0.8), bold=False, a=a)
    b = min(1, max(0, (t - 4.4) / 0.4))
    text(c, 'Aisi ansuni kahaniyon ke liye', 540, 1500, 56, (0.9, 0.9, 0.9), bold=False, a=b)
    text(c, 'follow @ek.tha.kissa', 540, 1580, 64, PEACH, a=b)


SCENES = [
    (5.3, h1, [(0.3, 'Ye aurat 1951 mein mar gayi...', False, 1.76), (2.72, 'par uska ek hissa,', False, 0.99),
               (4.05, 'aaj bhi zinda hai.', False, 0.83)]),
    (5.8, h2, [(0.3, 'Henrietta Lacks.', False, 0.94), (1.54, 'Cancer ke ilaaj ke dauraan, doctors ne bina bataye...', False, 2.4),
               (4.34, 'uske cells nikaal liye.', False, 1.08)]),
    (5.5, h3, [(0.3, 'Lab mein baaki cells kuch hi dino mein mar jaate the.', False, 2.28),
               (3.05, 'Uske cells...', False, 0.88), (4.31, 'marte hi nahi the.', False, 0.89)]),
    (4.7, h4, [(0.3, 'Unse polio ka teeka test hua, cancer par research hui...', False, 2.79),
               (3.36, 'woh antariksh tak gaye.', False, 0.98)]),
    (7.4, h5, [(0.3, '31 saal ki umar mein Henrietta chal basi.', False, 2.35),
               (3.08, 'Uske parivaar ko saalon tak pata hi nahi chala...', False, 2.27),
               (5.76, 'aur ek paisa bhi nahi mila.', False, 1.37)]),
    (6.0, h6, [(0.3, 'Un cells ka naam hai, HeLa.', False, 1.51), (2.24, 'Aur woh aaj bhi...', False, 0.85),
               (3.51, 'zinda hain.', False, 0.56)]),
]


def frame(i, t):
    dur, fn, caps = SCENES[i]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    c.save(); fn(c, t); c.restore()
    captions(c, t, caps, y=CAP_Y)
    f = min(1, (dur - t) / 0.2) if i == 0 else min(1, t / 0.2, (dur - t) / 0.2)   # first frame starts visible (cover)
    if i == len(SCENES) - 1:
        f = min(1, t / 0.2)
    if f < 1:
        c.set_source_rgba(0, 0, 0, 1 - max(0, f)); c.paint()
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
                               '-c', 'copy', f'{OUT}/video_only4.mp4'])
