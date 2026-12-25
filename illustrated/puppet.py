"""Move a clean illustrated picture without an AI video model, so faces can't change shape.

Each shot gets a list of actions in REEL/puppet.json, in the picture's own pixels (768x1344):
  {"warp": {"cx","cy","rx","ry"}, "pivot": [x, y], "dy": [...], "dx": [...], "rot": [...]}
      bends one part (a head, an arm with a plate, a newspaper) by a small move or turn; the move fades out
      smoothly at the ellipse's edge, so nothing tears. A motion is a list of terms:
      ["sin", amp, period_s, phase]   ["ease", from, to, t0, t1]   ["const", v]
  {"blink": [x, y, rx, ry], "at": [t, ...]}           an eyelid in the face's own skin colour closes and opens
  {"mouth": [x, y, half_w, max_h], "talk": [[t0, t1], ...]}   mouth opens with the narration's loudness
  {"mouth": [...], "chew": [t0, t1, rate_hz]}         mouth opens and closes at a steady rate
Lids and mouths are drawn first and the bends applied after, so they move with the head.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC_W = 768


def motion(terms, t):
    v = 0.0
    for m in terms or []:
        if m[0] == 'sin': v += m[1] * math.sin(2 * math.pi * t / m[2] + (m[3] if len(m) > 3 else 0))
        elif m[0] == 'ease':
            a, b, t0, t1 = m[1:5]; u = min(1, max(0, (t - t0) / max(1e-6, t1 - t0))); u = u * u * (3 - 2 * u)
            v += a + (b - a) * u
        elif m[0] == 'const': v += m[1]
    return v


def lid_amount(times, t):
    """0 open .. 1 shut: 2 frames down, 1 held, 3 up (at 24 fps)."""
    c = 0.0
    for b in times:
        d = t - b
        if 0 <= d < 0.083: c = max(c, d / 0.083)
        elif 0.083 <= d < 0.125: c = 1.0
        elif 0.125 <= d < 0.25: c = max(c, 1 - (d - 0.125) / 0.125)
    return c


def _skin(arr, x, y, r):
    patch = arr[max(0, y - r):y + r, max(0, x - r):x + r].reshape(-1, 3)
    return tuple(int(v) for v in np.median(patch, axis=0))


def draw_lid(img, arr, ex, ey, rx, ry, c):
    if c <= 0.02: return
    skin = _skin(arr, ex, ey + int(ry * 2.2), max(2, int(ry * 0.6)))
    S = 4; pad = 6
    w, h = int(2 * rx * 1.25) + 2 * pad, int(2 * ry * 1.45) + 2 * pad
    lay = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy = w * S / 2, h * S / 2; RX, RY = rx * 1.2 * S, ry * 1.4 * S
    edge = cy - RY + 2 * RY * c
    d.rectangle((cx - RX, cy - RY, cx + RX, edge), fill=skin + (255,))
    mask = Image.new('L', lay.size, 0); ImageDraw.Draw(mask).ellipse((cx - RX, cy - RY, cx + RX, cy + RY), fill=255)
    lay.putalpha(Image.fromarray(np.minimum(np.array(lay)[..., 3], np.array(mask))))
    sag = RY * 0.35 * c                                   # lash line: a gentle downward curve
    pts = [(cx + RX * k, edge + sag * (1 - k * k)) for k in np.linspace(-1, 1, 24)]
    d = ImageDraw.Draw(lay); d.line(pts, fill=(38, 24, 20, 255), width=int(2.2 * S * max(1, rx / 10)))
    lay = lay.resize((w, h), Image.LANCZOS)
    img.alpha_composite(lay, (int(ex - w / 2), int(ey - h / 2)))


def draw_mouth(img, mx, my, hw, mh, o):
    if o <= 0.08: return
    S = 4; w, h = int(hw * 2 + 8), int(mh * 2 + 8)
    lay = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy = w * S / 2, h * S / 2 - mh * S * 0.4
    oh = mh * o * S; ow = hw * (0.75 + 0.25 * o) * S
    box = (cx - ow, cy - oh * 0.25, cx + ow, cy + oh)
    d.ellipse(box, fill=(78, 28, 28, 255), outline=(40, 18, 16, 255), width=max(2, int(S * 1.2)))
    if o > 0.45:                                          # tongue
        d.ellipse((cx - ow * 0.55, cy + oh * 0.45, cx + ow * 0.55, cy + oh * 0.95), fill=(176, 78, 74, 255))
    lay = lay.resize((w, h), Image.LANCZOS)
    img.alpha_composite(lay, (int(mx - w / 2), int(my - h / 2 + mh * 0.4)))


def bend(arr, parts, sc):
    """arr HxWx3 float32; parts: (cx, cy, rx, ry, px, py, dx, dy, rot_deg) in output pixels."""
    if not parts: return arr
    H, W = arr.shape[:2]
    x0 = int(max(0, min(p[0] - p[2] for p in parts) - 4)); x1 = int(min(W, max(p[0] + p[2] for p in parts) + 4))
    y0 = int(max(0, min(p[1] - p[3] for p in parts) - 4)); y1 = int(min(H, max(p[1] + p[3] for p in parts) + 4))
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    SX, SY = X.copy(), Y.copy()
    for cx, cy, rx, ry, px, py, dx, dy, rot in parts:
        r = np.sqrt(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2)
        wgt = np.clip((1 - r) / 0.55, 0, 1); wgt = wgt * wgt * (3 - 2 * wgt)
        a = -math.radians(rot); ca, sa = math.cos(a), math.sin(a)
        qx, qy = X - dx - px, Y - dy - py                 # inverse of: turn about pivot, then move
        fx, fy = ca * qx - sa * qy + px, sa * qx + ca * qy + py
        SX += wgt * (fx - X); SY += wgt * (fy - Y)
    SX = np.clip(SX, 0, W - 1.001); SY = np.clip(SY, 0, H - 1.001)
    ix, iy = SX.astype(np.int32), SY.astype(np.int32); fx, fy = (SX - ix)[..., None], (SY - iy)[..., None]
    out = arr.copy()
    out[y0:y1, x0:x1] = (arr[iy, ix] * (1 - fx) * (1 - fy) + arr[iy, ix + 1] * fx * (1 - fy)
                         + arr[iy + 1, ix] * (1 - fx) * fy + arr[iy + 1, ix + 1] * fx * fy)
    return out


def render(still, acts, t, loud, flip=False, crop_top=0.0):
    """still: the enlarged clean picture (PIL RGB). t: seconds into the shot. loud(t_abs) -> 0..1 handled by caller
    through 'talk' windows given in shot time. Returns a PIL RGB image the same size."""
    ox, oy = SRC_W * crop_top / 2, 1344 * crop_top        # same crop as compose.big()
    sc = still.width / (SRC_W * (1 - crop_top))
    X = (lambda x: (SRC_W - x - ox) * sc) if flip else (lambda x: (x - ox) * sc)
    Yc = lambda y: (y - oy) * sc
    img = still.convert('RGBA'); arr0 = np.asarray(still)
    for a in acts:
        if 'blink' in a:
            ex, ey, rx, ry = a['blink']
            draw_lid(img, arr0, int(X(ex)), int(Yc(ey)), rx * sc, ry * sc, lid_amount(a['at'], t))
        elif 'mouth' in a:
            mx, my, hw, mh = a['mouth']; o = 0.0
            for t0, t1 in a.get('talk', []):
                if t0 <= t < t1: o = loud(t)
            if 'chew' in a:
                t0, t1, hz = a['chew']
                if t0 <= t < t1: o = max(0, math.sin(2 * math.pi * hz * (t - t0))) * 0.55
            draw_mouth(img, X(mx), Yc(my), hw * sc, mh * sc, min(o, 0.85))
    parts = []
    for a in acts:
        if 'warp' in a:
            w = a['warp']; px, py = a.get('pivot', [w['cx'], w['cy']])
            sgn = -1 if flip else 1
            parts.append((X(w['cx']), Yc(w['cy']), w['rx'] * sc, w['ry'] * sc, X(px), Yc(py),
                          sgn * motion(a.get('dx'), t) * sc, motion(a.get('dy'), t) * sc, sgn * motion(a.get('rot'), t)))
    arr = bend(np.asarray(img.convert('RGB')).astype(np.float32), parts, sc)
    return Image.fromarray(np.clip(arr + 0.5, 0, 255).astype(np.uint8))
