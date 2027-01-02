"""Which part of each shot moves, and when. The rest is one still picture of the same shot."""
from tl import TL
FPS = 24; LEN = {n: round(b * FPS) - round(a * FPS) for n, a, b in TL}
# parts that move in a shot (left, bottom, right, top of the frame); the rest is one still picture. Shots not listed are drawn whole.
BOX = {'t1': (0, 0, 1, .72), 't3': (0, 0, 1, .54), 't18': (0, 0, 1, .56), 't4': (0, 0, 1, .72), 't6': (0, 0, 1, .74), 't7': (0, 0, 1, .86), 't9': (0, 0, 1, .80), 't10': (0, 0, 1, .74), 't11': (0, 0, 1, .84), 't14': (0, 0, 1, .66), 't15': (0, 0, .93, .67), 't16': (0, 0, 1, .90), 't17': (0, 0, 1, .73)}
MOVE = {'t2': [(0, 0), (.30, 1.45)], 't19': [(0, 0), (.45, 2.1)], 't5': [(0, 0), (2.2, 2.8)], 't8': [(0, 0), (.2, 1.5)], 't12': [(0, 0), (.06, .42)]}
def drawn(n):
    if n not in MOVE: return list(range(LEN[n]))
    out, last = [], None; mv = [f for f in range(LEN[n]) if any(a <= f / FPS <= b for a, b in MOVE[n])]
    for f in range(LEN[n]): last = f if f in mv else last; out.append(last if last is not None else mv[0])
    return out
