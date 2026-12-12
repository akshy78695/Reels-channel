import cairocffi as cairo, math, random, subprocess, sys, os
src = open('/home/claude/reel/make.py').read()
exec(src[:src.index("def room_bg")])                  # W, H, FPS, INK, rr, fill_stroke, glow, char, text, captions, vgrad
OUT = '/home/claude/reel5'
CAP_Y = 1730
YELLOW = (1.0, 0.84, 0.22)
SAND = (0.95, 0.72, 0.46)
SAND_D = (0.8, 0.5, 0.3)
WALL = (0.99, 0.9, 0.74)
FLOOR = (0.72, 0.47, 0.3)
SHIRTS = {'bada': (0.22, 0.5, 0.85), 'manjhla': (0.85, 0.3, 0.3), 'chhota': (0.25, 0.7, 0.45)}


NOBOX = False


def box(c, s, y=170, col=YELLOW, a=1.0, size=78, force=False):
    if NOBOX and not force:
        return
    c.save(); c.push_group()
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    w = c.text_extents(s)[4]
    while w > 860:
        size -= 4; c.set_font_size(size); w = c.text_extents(s)[4]
    rr(c, 540 - w / 2 - 50, y, w + 100, size + 80, 34); fill_stroke(c, col, 9)
    text(c, s, 540, y + size + 22, size, (0.05, 0.05, 0.05))
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()


def pop(t, t0, d=0.25):
    return min(1, max(0, (t - t0) / d))


def daadi(c, x, y, s, mouth='smile'):
    char(c, x, y, s, shirt=(0.97, 0.96, 0.92), mouth=mouth if mouth != 'smile' else 'smile', look=(0.4, 0))
    c.save(); c.translate(x, y); c.scale(s, s)
    c.save(); c.arc(0, 0, 89, 0, 7); c.clip()
    c.save(); c.translate(0, -62); c.scale(1, 0.55); c.arc(0, 0, 112, 0, 7); c.restore()
    c.set_source_rgb(0.78, 0.78, 0.8); c.fill(); c.restore()
    c.arc(0, -100, 40, 0, 7); fill_stroke(c, (0.78, 0.78, 0.8), 6)                           # bun
    for sx in (-34, 34):
        c.new_sub_path(); c.arc(sx, 8, 27, 0, 7)
    c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.move_to(-85, 90); c.line_to(85, 260); c.set_source_rgb(0.85, 0.25, 0.25); c.set_line_width(22); c.stroke()  # saree border
    c.restore()
    c.set_source_rgb(0.45, 0.28, 0.15); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)   # walking stick
    c.move_to(x + 120 * s, y + 80 * s); c.line_to(x + 140 * s, y + 330 * s); c.stroke()


def haveli(c):
    vgrad(c, (0.5, 0.78, 0.96), (0.8, 0.92, 0.98))
    c.arc(880, 260, 80, 0, 7); c.set_source_rgb(1, 0.9, 0.4); c.fill()
    for tx in (90, 990):
        rr(c, tx - 18, 900, 36, 520, 10); c.set_source_rgb(0.45, 0.3, 0.2); c.fill()
        c.arc(tx, 860, 140, 0, 7); fill_stroke(c, (0.35, 0.65, 0.35), 8)
    c.rectangle(150, 560, 780, 860); fill_stroke(c, SAND, 9)
    for k in range(9):
        rr(c, 150 + k * 89, 510, 60, 70, 6); fill_stroke(c, SAND, 8)
    for wx in (250, 830):
        c.move_to(wx - 60, 900); c.line_to(wx - 60, 720); c.arc(wx, 720, 60, math.pi, 0); c.line_to(wx + 60, 900); c.close_path()
        fill_stroke(c, (0.35, 0.25, 0.2), 8)
    c.move_to(440, 1420); c.line_to(440, 1060); c.arc(540, 1060, 100, math.pi, 0); c.line_to(640, 1420); c.close_path()
    fill_stroke(c, SAND_D, 9)
    c.rectangle(0, 1420, W, 500); c.set_source_rgb(0.88, 0.78, 0.58); c.fill()


def interior(c, board=True):
    c.set_source_rgb(*WALL); c.paint()
    c.rectangle(0, 1380, W, 540); c.set_source_rgb(*FLOOR); c.fill()
    if board:
        switchboard(c, 540, 820, (0, 0, 0))


def switchboard(c, x, y, states, s=1.0, hl=None):
    c.save(); c.translate(x, y); c.scale(s, s)
    rr(c, -330, -170, 660, 340, 30); fill_stroke(c, (0.55, 0.36, 0.22), 9)
    for i in range(3):
        sx = -200 + i * 200
        rr(c, sx - 70, -110, 140, 220, 20); fill_stroke(c, (0.97, 0.96, 0.92), 7)
        on = states[i] > 0.5
        rr(c, sx - 35, -80 if on else 0, 70, 80, 14); fill_stroke(c, (0.35, 0.8, 0.45) if on else (0.6, 0.6, 0.62), 6)
        text(c, str(i + 1), sx, 165 + 60, 70, (0.1, 0.1, 0.1))
        if hl == i:
            rr(c, sx - 85, -125, 170, 250, 26); c.set_source_rgb(1, 0.4, 0.3); c.set_line_width(10); c.stroke()
    c.restore()


def bulb(c, x, y, s, state):        # state: 'on', 'warm', 'cold', 'off'
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(0, -260); c.line_to(0, -110); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    if state == 'on':
        glow(c, 0, 0, 330, (1, 0.9, 0.4), 0.8)
    col = {'on': (1, 0.93, 0.5), 'warm': (0.98, 0.7, 0.5), 'cold': (0.75, 0.85, 0.95), 'off': (0.88, 0.88, 0.85)}[state]
    c.arc(0, 0, 85, 0, 7); fill_stroke(c, col, 7)
    rr(c, -38, -125, 76, 55, 8); fill_stroke(c, (0.6, 0.6, 0.62), 6)
    if state == 'warm':
        for k in (-50, 0, 50):
            c.move_to(k, -150)
            for j in range(4):
                c.rel_curve_to(18, -15, -18, -30, 0, -45)
        c.set_source_rgb(0.95, 0.4, 0.2); c.set_line_width(7); c.stroke()
    if state == 'cold':
        for a in range(6):
            ang = a * math.pi / 3
            c.move_to(140, -120); c.rel_line_to(40 * math.cos(ang), 40 * math.sin(ang))
        c.set_source_rgb(0.3, 0.6, 0.95); c.set_line_width(7); c.stroke()
    c.restore()


def clock(c, x, y, r, frac):
    c.arc(x, y, r, 0, 7); fill_stroke(c, (1, 1, 1), 8)
    a = -math.pi / 2 + frac * 2 * math.pi
    c.move_to(x, y); c.line_to(x + r * 0.8 * math.cos(a), y + r * 0.8 * math.sin(a))
    c.set_source_rgb(0.85, 0.25, 0.2); c.set_line_width(8); c.stroke()
    c.move_to(x, y); c.line_to(x, y - r * 0.5); c.set_source_rgb(*INK); c.stroke()


def stamp(c, s, x, y, t, t0, col=(0.9, 0.2, 0.15)):
    if t < t0:
        return
    p = min(1, (t - t0) / 0.15); sc = 1.6 - 0.6 * p
    c.save(); c.translate(x, y); c.rotate(-0.15); c.scale(sc, sc)
    c.push_group(); text(c, s, 0, 0, 120, col, stroke=14); c.pop_group_to_source(); c.paint_with_alpha(p); c.restore()


def grandsons(c, t, xs=(620, 790, 940), y=1180, looks=((-1, 0),) * 3, mouths=('flat',) * 3, hide=()):
    for (name, sc), x, lk, m in zip((('bada', 1.15), ('manjhla', 1.0), ('chhota', 0.82)), xs, looks, mouths):
        if name not in hide:
            char(c, x, y + (1 - sc) * 260, sc, shirt=SHIRTS[name], look=lk, mouth=m)


# ---------------- Part 1: the riddle ----------------
def q1(c, t):
    haveli(c)
    daadi(c, 250, 1210, 1.1, mouth='smile')
    grandsons(c, t, xs=(580, 770, 945), y=1230, looks=((-1, 0), (-1, 0), (-1, 0)), mouths=('flat', 'flat', 'o'))
    box(c, 'DAADI KI PAHELI')
    if t > 2.6:
        sc = pop(t, 2.6, 0.2)
        c.save(); c.translate(560, 860); c.scale(sc, sc)
        rr(c, -170, -60, 340, 100, 20); fill_stroke(c, (1, 0.95, 0.8), 7)
        text(c, 'HAVELI = ?', 0, 18, 56, (0.6, 0.2, 0.1)); c.restore()


def q2(c, t):
    c.set_source_rgb(*WALL); c.paint()
    c.rectangle(0, 880, W, 40); c.set_source_rgb(*FLOOR); c.fill()                 # attic floor / divider
    c.rectangle(0, 1560, W, 400); c.fill()
    for k in range(8):                                                              # staircase up the right side
        rr(c, 1000 - k * 30 - 160, 1520 - k * 80, 200, 34, 6)
    c.set_source_rgb(0.6, 0.38, 0.22); c.fill()
    switchboard(c, 400, 1230, (0, 0, 0), s=0.8, hl=None)
    a = pop(t, 1.9, 0.4)
    c.save(); c.push_group()
    c.rectangle(0, 300, W, 580); c.set_source_rgb(0.93, 0.83, 0.66); c.fill()
    rr(c, 360, 420, 360, 460, 14); fill_stroke(c, (0.5, 0.3, 0.18), 10)
    c.arc(670, 650, 18, 0, 7); c.set_source_rgb(0.9, 0.75, 0.3); c.fill()
    rr(c, 400, 520, 280, 110, 10); fill_stroke(c, (0.95, 0.9, 0.8), 6)
    text(c, 'BAND', 540, 597, 60, (0.5, 0.2, 0.1))
    c.pop_group_to_source(); c.paint_with_alpha(0.35 + 0.65 * a); c.restore()
    if t > 4.6:
        b = pop(t, 4.6)
        glow(c, 860, 560, 200, (1, 0.9, 0.4), 0.6 * b)
        bulb(c, 860, 600, 0.6, 'off')
        text(c, '?', 860, 470, 120, (0.95, 0.35, 0.2), a=b, stroke=12)
    text(c, 'UPAR', 120, 360, 50, (0.4, 0.3, 0.2), a=a, center=False)
    text(c, 'NEECHE', 120, 980, 50, (0.4, 0.3, 0.2), center=False)
    box(c, '3 SWITCH  ·  1 BULB', y=110, a=pop(t, 0.1))


def q3(c, t):
    interior(c, board=False)
    k = int(t * 6) % 8 if t < 2.0 else 0
    states = [((k >> i) & 1) for i in range(3)] if t < 2.0 else [0, 0, 0]
    switchboard(c, 540, 760, states)
    grandsons(c, t, xs=(230, 540, 850), y=1250, looks=((0, -1),) * 3)
    box(c, 'UPAR SIRF EK BAAR!', col=(1, 0.55, 0.45), a=pop(t, 2.4))


def q4(c, t):
    c.set_source_rgb(*WALL); c.paint()
    c.rectangle(0, 1500, W, 420); c.set_source_rgb(*FLOOR); c.fill()
    for k in range(10):
        rr(c, 120 + k * 80, 1460 - k * 120, 420, 40, 6)
    c.set_source_rgb(0.6, 0.38, 0.22); c.fill()
    rr(c, 820, 100, 200, 320, 10); fill_stroke(c, (0.5, 0.3, 0.18), 9)
    for who, t0, t1 in (('bada', 0.0, 1.5), ('manjhla', 1.9, 3.2)):
        if t0 <= t < t0 + 2.2:
            p = min(1, (t - t0) / (t1 - t0))
            sc = 1.1 if who == 'bada' else 0.98
            char(c, 260 + 620 * p, 1240 - 960 * p, sc, shirt=SHIRTS[who], look=(1, -1), mouth='o' if t > t1 else 'flat')
    stamp(c, 'GALAT!', 540, 820, t, 1.45)
    if t > 3.2:
        c.set_source_rgba(*WALL, 1); rr(c, 300, 680, 480, 200, 20); c.fill()
    stamp(c, 'PHIR GALAT!', 540, 820, t, 3.2)


def q5(c, t):
    interior(c, board=False)
    switchboard(c, 380, 700, (1 if t > 0.6 else 0, 0, 0), s=0.75, hl=0 if 0.6 < t < 1.6 else None)
    char(c, 380, 1230, 0.95, shirt=SHIRTS['chhota'], look=(0, -1) if t < 1.6 else (1, 0),
         mouth='smile' if t > 3.4 else 'flat')
    frac = min(1, max(0, (t - 1.6) / 1.5))
    clock(c, 800, 760, 150, frac * 2)
    text(c, '10 MIN', 800, 990, 70, (0.2, 0.2, 0.2), a=pop(t, 1.6))
    if t > 3.4:
        a = pop(t, 3.4)
        glow(c, 380, 1010, 180, (1, 0.9, 0.4), 0.8 * a)
        bulb(c, 380, 1010, 0.4, 'on')
    box(c, '10 MINUTE BAAD...', a=pop(t, 1.6))


def q6(c, t):
    haveli(c)
    c.set_source_rgba(0, 0, 0, 0.25); c.paint()
    char(c, 540, 1060, 1.2, shirt=SHIRTS['chhota'], mouth='smile', look=(0, 0))
    pul = 1 + 0.06 * math.sin(t * 6)
    c.save(); c.translate(820, 820); c.scale(pul, pul)
    text(c, '?', 0, 0, 260, YELLOW, stroke=16); c.restore()
    box(c, 'USNE KYA KIYA?', a=pop(t, 0.1), size=90)
    b = pop(t, 3.9)
    text(c, 'COMMENT KARO', 540, 1490, 70, (1, 1, 1), a=b, stroke=12)
    text(c, 'Jawab Part 2 mein  ·  @ek.tha.kissa', 540, 1570, 46, YELLOW, a=b, stroke=10)


P1 = [
    (4.4, q1, [(0.3, 'Daadi ne kaha:', False, 0.73), (1.53, 'jo ye paheli suljhaayega...', False, 1.2), (3.23, 'haveli usi ki.', False, 0.74)]),
    (5.7, q2, [(0.3, 'Neeche, teen switch.', False, 1.32), (2.23, 'Upar,', False, 0.34), (3.03, 'atari ke band kamre mein...', False, 1.28), (4.72, 'ek bulb.', False, 0.47)]),
    (5.2, q3, [(0.3, 'Switch jitni baar chaaho dabao.', False, 1.36), (2.41, 'Par upar...', False, 0.44), (3.58, 'sirf ek baar ja sakte ho.', False, 1.1)]),
    (4.3, q4, [(0.3, 'Bada pota gaya...', False, 0.73), (1.45, 'galat.', False, 0.3), (2.12, 'Manjhla gaya...', False, 0.51), (3.23, 'woh bhi galat.', False, 0.5)]),
    (4.9, q5, [(0.3, 'Chhote ne ek switch dabaya,', False, 1.05), (1.7, 'das minute intezaar kiya...', False, 1.09), (3.43, 'aur sahi jawab de diya.', False, 0.91)]),
    (5.3, q6, [(0.3, 'Usne kya kiya?', False, 0.69), (1.37, 'Comment mein batao.', False, 0.58), (2.53, 'Jawab...', False, 0.38), (3.39, 'Part 2 mein.', False, 0.48)]),
]


# ---------------- Part 2: the answer ----------------
def r1(c, t):
    global NOBOX
    NOBOX = True
    if t < 1.6:
        q1(c, 3.0)
    elif t < 4.2:
        q2(c, 5.5)
    else:
        q3(c, 4.0)
    NOBOX = False
    if t < 4.2:
        box(c, 'KAL KI PAHELI', col=(0.45, 0.85, 0.5), y=110 if t >= 1.6 else 170)
    else:
        box(c, 'UPAR SIRF EK BAAR!', col=(1, 0.55, 0.45))


def r2(c, t):
    global NOBOX
    NOBOX = True; q6(c, 2.0); NOBOX = False
    box(c, 'KAISE?  DEKHO!' if t > 1.6 else 'CHHOTE NE SAHI KAHA', col=(0.45, 0.85, 0.5), size=84)


def a1(c, t):
    interior(c, board=False)
    switchboard(c, 540, 700, (1 if t > 0.5 else 0, 0, 0), hl=0 if t > 0.5 else None)
    frac = min(1, max(0, (t - 1.9) / 1.1))
    clock(c, 540, 1180, 150, frac * 2)
    text(c, '10 MIN', 540, 1420, 70, (0.2, 0.2, 0.2), a=pop(t, 1.9))
    box(c, 'JAWAB', col=(0.45, 0.85, 0.5), a=pop(t, 0.1), size=100)


def a2(c, t):
    interior(c, board=False)
    on1 = t < 0.6
    switchboard(c, 540, 760, (1 if on1 else 0, 1 if t > 1.6 else 0, 0), hl=1 if t > 1.6 else (0 if t > 0.6 else None))
    box(c, '1 BAND  ·  2 ON', a=pop(t, 0.6))


CARDS = [('JAL RAHA', '2', 'on', (1.0, 0.93, 0.6)), ('BUJHA + GARAM', '1', 'warm', (1.0, 0.8, 0.65)),
         ('BUJHA + THANDA', '3', 'cold', (0.8, 0.9, 1.0))]


def cards(c, t, shown):
    for i, (lab, num, st, col) in enumerate(CARDS):
        a = shown[i](t) if callable(shown[i]) else shown[i]
        if a <= 0:
            continue
        y = 420 + i * 420
        c.save(); c.push_group()
        rr(c, 70, y, 940, 360, 40); fill_stroke(c, col, 9)
        bulb(c, 230, y + 210, 0.75, st)
        text(c, lab, 640, y + 150, 64, (0.1, 0.1, 0.1))
        text(c, 'SWITCH ' + num, 640, y + 270, 90, (0.75, 0.2, 0.15))
        c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()


def a3(c, t):
    c.set_source_rgb(*WALL); c.paint()
    box(c, 'UPAR JAAKAR...', a=pop(t, 0.1), y=120)
    cards(c, t, (pop(t, 1.55), 0, 0))


def a4(c, t):
    c.set_source_rgb(*WALL); c.paint()
    box(c, 'UPAR JAAKAR...', y=120)
    cards(c, t, (1, pop(t, 0.3), pop(t, 2.9)))


def a5(c, t):
    haveli(c)
    daadi(c, 330, 1190, 1.2)
    char(c, 760, 1220, 1.0, shirt=SHIRTS['chhota'], mouth='smile', look=(-1, 0))
    c.save(); c.translate(560, 1180 - 20 * math.sin(t * 5)); c.rotate(0.3)       # keys to the haveli
    c.arc(0, 0, 30, 0, 7); c.set_source_rgb(0.95, 0.75, 0.2); c.set_line_width(12); c.stroke()
    rr(c, 25, -8, 90, 16, 4); c.fill(); rr(c, 90, 8, 14, 24, 3); c.fill(); c.restore()
    rnd = random.Random(2)
    for k in range(70):                                                            # confetti
        x = rnd.uniform(0, W); y = (rnd.uniform(-400, 1000) + t * rnd.uniform(200, 400)) % 1400
        c.save(); c.translate(x, y); c.rotate(t * 3 + k)
        c.rectangle(-10, -5, 20, 10); c.set_source_rgb(*random.Random(k).choice([YELLOW, (0.9, 0.3, 0.3), (0.3, 0.6, 0.9), (0.4, 0.8, 0.5)])); c.fill(); c.restore()
    box(c, 'KYA TUMNE SAHI SOCHA?', a=pop(t, 0.1))
    b = pop(t, 1.8)
    text(c, 'AGLI PAHELI KAL', 540, 1490, 80, (1, 1, 1), a=b, stroke=12)
    text(c, 'Follow @ek.tha.kissa', 540, 1570, 50, YELLOW, a=b, stroke=10)


P2 = [
    (6.3, r1, [(0.3, 'Kal ki paheli yaad hai?', False, 1.07), (1.92, 'Neeche teen switch,', False, 0.89), (3.14, 'upar ek bulb...', False, 0.71), (4.52, 'aur upar sirf ek baar jaana tha.', False, 1.31)]),
    (3.3, r2, [(0.3, 'Chhote ne sahi jawab diya.', False, 1.11), (2.05, 'Kaise?', False, 0.28), (2.74, 'Dekho.', False, 0.26)]),
    (3.6, a1, [(0.3, 'Pehla switch on kiya...', False, 1.19), (2.04, 'aur das minute chhod diya.', False, 1.08)]),
    (3.4, a2, [(0.3, 'Phir use band kiya,', False, 0.94), (1.56, 'aur doosra switch on kar diya.', False, 1.4)]),
    (3.8, a3, [(0.3, 'Upar jaakar dekha.', False, 0.89), (1.55, 'Bulb jal raha hai?', False, 0.85), (2.75, 'Toh doosra switch.', False, 0.73)]),
    (4.9, a4, [(0.3, 'Bujha hai, par garam?', False, 1.01), (1.96, 'Toh pehla.', False, 0.38), (2.93, 'Bujha aur thanda?', False, 0.72), (4.11, 'Toh teesra.', False, 0.43)]),
    (4.0, a5, [(0.3, 'Kya tumne sahi socha tha?', False, 0.98), (1.9, 'Agli paheli...', False, 0.64), (2.8, 'kal.', False, 0.2)]),
]


def frame(scenes, i, t):
    dur, fn, caps = scenes[i]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)
    c.save(); fn(c, t); c.restore()
    captions(c, t, caps, y=CAP_Y)
    return surf


def render(scenes, name):
    files = []
    for i, (dur, _, _) in enumerate(scenes):
        tmp, fin = f'{OUT}/tmp_{name}{i}.mp4', f'{OUT}/{name}{i}.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                              '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for n in range(int(round(dur * FPS))):
            p.stdin.write(bytes(frame(scenes, i, n / FPS).get_data()))
        p.stdin.close()
        assert p.wait() == 0
        os.rename(tmp, fin); files.append(fin)
    with open(f'{OUT}/list_{name}.txt', 'w') as f:
        f.writelines(f"file '{x}'\n" for x in files)
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list_{name}.txt',
                           '-c', 'copy', f'{OUT}/video_{name}.mp4'])


if __name__ == '__main__':
    part = P1 if sys.argv[2] == 'p1' else P2
    if sys.argv[1] == 'still':
        i, t = int(sys.argv[3]), float(sys.argv[4])
        frame(part, i, t).write_to_png(f'{OUT}/still_{sys.argv[2]}_{i}_{t}.png')
    else:
        render(part, sys.argv[2])
