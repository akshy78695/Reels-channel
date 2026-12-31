"""Ready-made, checked sets for the nightly reels: dressed Indian rooms, a shop, an office, a Mumbai street and a
terrace, a cast of people who already look different, safe poses and camera framings.

Use these instead of placing walls, furniture and props yourself: every piece here stands on the floor or on a
surface (nothing floats), every wall has a real texture, skirting, switches and things on it, seats have their real
height, and the people's arms are posed so they never go into the body.

    from sets import *
    def build(shot, dur, fps):
        n = round(dur * fps)
        S = living_room(time='evening', seed=2)          # calls reset(), builds the room, lights and sky
        a = S.cast('young')                              # the young man; S.cast('father') = the man in his 40s
        b = S.cast('father')
        S.sit(a, 'sofa_l', 1, n, talk=True)             # sits at the sofa's real seat height, hands safe
        S.stand(b, 'door'); S.walk(b, 1, int(n * 0.6), 'centre'); S.talk(b, int(n * 0.6), n)
        S.look(a, 1, int(n * 0.3), b)                    # a turns his head to b (never past the shoulder)
        S.camera(n, 'over', b, a)                        # framing: 'close' (speaker, waist-up), 'face', 'over',
                                                         # 'two', 'wide' (only to open a scene)

Sets (each takes time='day'|'evening'|'night', seed=0..9 for small changes, and returns a Set):
    living_room(), bedroom(hostel=False), kitchen(), shop(kind='kirana'|'medical'|'sweets'), office(),
    street(), terrace()
S.spots lists the named places in that set (print(S.spots) shows them). Standing spots face the room's middle;
seat spots ('sofa_l', 'bed', 'chair', ...) are only for S.sit().
S.put(model, spot_or_xy, rot=0, height=None): add a real model (city.py prop names) standing on whatever surface
is under that point (a table top, a counter, the floor). Never set its height above a surface yourself.
S.cast(key, name=None, style='real'): keys in CAST (MakeHuman's short04 is the hair that reads as real hair) (young, young_b, young_c, father, uncle, boss, mother,
young_woman, aunty, grandpa, grandma). Two people in one reel never share a key.
"""
import math, random
import bpy
from mathutils import Vector
from toon import *
from city import *
from people import person
import city as _city
_FRONT = []          # names of the things hung on the open 4th wall

T = {'day': 'day', 'evening': 'evening', 'night': 'night'}

CAST = {
    'young':       dict(look='man_young', clothes=['male_casualsuit03', 'shoes02'], hair='short04', tone='wheatish'),
    'young_b':     dict(look='man_young', clothes=['male_casualsuit05', 'shoes05'], hair='short04', tone='brown',
                        colors={'male_casualsuit05': (0.55, 0.15, 0.12)},
                        shape=dict(age=0.45, weight=0.72, muscle=0.35, height=0.38,
                                   race={'asian': 0.55, 'caucasian': 0.2, 'african': 0.25})),
    'young_c':     dict(look='man_young', clothes=['male_casualsuit06', 'shoes01'], hair='short04', tone='fair',
                        colors={'male_casualsuit06': (0.15, 0.35, 0.3)},
                        shape=dict(age=0.52, weight=0.35, muscle=0.6, height=0.64,
                                   race={'asian': 0.2, 'caucasian': 0.65, 'african': 0.15})),
    'father':      dict(look='man_middle', clothes=['male_casualsuit01', 'shoes03'], hair='short04', tone='brown',
                        facial='moustache', over={'male_casualsuit01': 0.012}),
    'uncle':       dict(look='man_middle', outfit='kurta_pyjama', outfit_color=(0.86, 0.8, 0.62), hair='short04',
                        tone='wheatish', facial='beard', shape=dict(age=0.8, weight=0.75, height=0.4)),
    'boss':        dict(look='man_middle', clothes=['male_casualsuit04', 'shoes02'], hair='short04', tone='wheatish',
                        shape=dict(weight=0.55, muscle=0.55, height=0.62, race={'asian': 0.25, 'caucasian': 0.6, 'african': 0.15})),
    'mother':      dict(look='woman_middle', outfit='saree', outfit_color=(0.72, 0.18, 0.2), hair='braid01',
                        tone='wheatish', drape=False),        # the pallu band read as a lump behind the shoulder
    'young_woman': dict(look='woman_young', clothes=['female_casualsuit01', 'shoes04'], hair='ponytail01',
                        tone='wheatish'),
    'aunty':       dict(look='woman_middle', outfit='salwar_kameez', outfit_color=(0.2, 0.45, 0.4), hair='bob02',
                        tone='brown'),
    'grandpa':     dict(look='man_old', outfit='kurta_pyjama', outfit_color=(0.95, 0.94, 0.9), hair='short02',
                        tone='brown', facial='moustache', hair_color=(0.75, 0.74, 0.72)),
    'grandma':     dict(look='woman_old', outfit='saree', outfit_color=(0.92, 0.9, 0.84), hair='bob01',
                        tone='wheatish', hair_color=(0.7, 0.69, 0.67), drape=False),
}


def _reset():
    reset(); _city._PROTO.clear()


def _m(name, tex, meters=2.0, tint=None):
    return pbr(tex, meters, tint, name=f'set_{name}')


def _paint(name, col, rough=0.5, metal=0.0):
    """A painted / plastic / steel surface with a faint grain, so it never reads as a flat block."""
    key = f'set_{name}'
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(key); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60
    ramp = nt.nodes.new('ShaderNodeMix'); ramp.data_type = 'RGBA'; ramp.inputs['Factor'].default_value = 0.08
    ramp.inputs[6].default_value = (*col, 1); ramp.inputs[7].default_value = (col[0] * 0.8, col[1] * 0.8, col[2] * 0.8, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Factor'])
    nt.links.new(ramp.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    MATS[key] = m
    return m


def _wall(name, col):
    """Fresh emulsion paint: an even warm colour with a faint roller texture (not grey concrete)."""
    key = f'set_wall_{name}'
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(key); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 6
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs[6].default_value = (*col, 1); mx.inputs[7].default_value = (col[0] * 0.92, col[1] * 0.92, col[2] * 0.92, 1)
    nt.links.new(nz.outputs['Fac'], mx.inputs['Factor']); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.05
    nz2 = nt.nodes.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 180
    nt.links.new(nz2.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.85
    MATS[key] = m
    return m


PICTURES = ['aerial_beach_01', 'aerial_grass_rock', 'forest_leaves_02', 'aerial_rocks_02', 'coast_sand_rocks_02']


def _picture(name, loc, w, h, axis='y', seed=0):
    """A framed picture on a wall: a wooden frame round a photo (a beach, a hillside, leaves) facing into the room.
    axis 'y': on a wall along X (back wall, faces -Y); '+x' / '-x': on the right / left wall."""
    fr = _m('picframe', 'dark_wood', 0.6, (0.75, 0.6, 0.45))
    tex = PICTURES[seed % len(PICTURES)]
    photo = pbr(tex, max(w, h) * 1.1, (1.05, 1.0, 0.95), name=f'set_pic_{tex}')
    x, y, z = loc; t = 0.04
    if axis == 'fy':                       # the front wall: faces +Y, into the room
        _b(f'{name}_photo', (x, y + 0.012, z), (w - 0.06, 0.01, h - 0.06), photo, bevel=0)
        for nm, c, sz in (('t', (x, y + 0.02, z + h / 2 - t / 2), (w, 0.03, t)), ('b', (x, y + 0.02, z - h / 2 + t / 2), (w, 0.03, t)),
                          ('l', (x - w / 2 + t / 2, y + 0.02, z), (t, 0.03, h)), ('r', (x + w / 2 - t / 2, y + 0.02, z), (t, 0.03, h))):
            _b(f'{name}_f{nm}', c, sz, fr)
        return
    if axis == 'y':
        _b(f'{name}_photo', (x, y - 0.012, z), (w - 0.06, 0.01, h - 0.06), photo, bevel=0)
        for nm, c, sz in (('t', (x, y - 0.02, z + h / 2 - t / 2), (w, 0.03, t)), ('b', (x, y - 0.02, z - h / 2 + t / 2), (w, 0.03, t)),
                          ('l', (x - w / 2 + t / 2, y - 0.02, z), (t, 0.03, h)), ('r', (x + w / 2 - t / 2, y - 0.02, z), (t, 0.03, h))):
            _b(f'{name}_f{nm}', c, sz, fr)
    else:
        sg = -1 if axis == '+x' else 1          # the photo sits on the room side of the wall
        _b(f'{name}_photo', (x + sg * 0.012, y, z), (0.01, w - 0.06, h - 0.06), photo, bevel=0)
        for nm, c, sz in (('t', (x + sg * 0.02, y, z + h / 2 - t / 2), (0.03, w, t)), ('b', (x + sg * 0.02, y, z - h / 2 + t / 2), (0.03, w, t)),
                          ('l', (x + sg * 0.02, y - w / 2 + t / 2, z), (0.03, t, h)), ('r', (x + sg * 0.02, y + w / 2 - t / 2, z), (0.03, t, h))):
            _b(f'{name}_f{nm}', c, sz, fr)


def _glow(name, col, strength):
    key = f'set_{name}'
    if key in MATS:
        return MATS[key]
    m = emis(f'{name}_e', col, strength); MATS[key] = m
    return m


def _b(name, loc, size, m, bevel=0.006):
    return box(name, loc, size, m, bevel=bevel, outline=0)


class Set:
    def __init__(self, kind, bounds, floor_z=0.0, time='day'):
        self.kind = kind; self.bounds = bounds; self.z = floor_z; self.time = time
        self.spots = {}; self.info = {}; self.used = set(); self.cams = []

    # ------------------------------------------------------------ places
    def _spot(self, name, xy, face, seat=None):
        self.spots[name] = dict(xy=tuple(xy), face=face, seat=seat)

    def _top(self, x, y, start=2.1):
        """Height of whatever surface is under (x, y) (a table top, a counter, the floor)."""
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        hit, loc, *_ = bpy.context.scene.ray_cast(dg, Vector((x, y, self.z + start)), Vector((0, 0, -1)))
        return loc.z if hit else self.z

    def _levels(self, x, y, start=2.1):
        """Every surface under (x, y), top down (the boards of a shelf unit, then the floor)."""
        out = []; z = start
        dg = bpy.context.evaluated_depsgraph_get()
        while z > self.z + 0.05 and len(out) < 8:
            hit, loc, *_ = bpy.context.scene.ray_cast(dg, Vector((x, y, z)), Vector((0, 0, -1)))
            if not hit:
                break
            out.append(loc.z); z = loc.z - 0.04
        return out

    def _fill_shelf_y(self, x, y0, y1, depth=0.3, rs=None, kinds=('book', 'box'), rot=90.0):
        """Fill every board of a shelf unit that runs along Y at x with real book sets, boxes and baskets."""
        rs = rs or random.Random(1)
        bpy.context.view_layer.update()
        levels = self._levels(x, (y0 + y1) / 2)
        pick = {'book': [('book_encyclopedia_set_01', 0.24, 0.55)], 'file': [('book_encyclopedia_set_01', 0.24, 0.55)],
                'box': [('cardboard_box_01', 0.22, 0.4), ('CheeseBox_01', 0.14, 0.26), ('wicker_basket_01', 0.12, 0.38)]}
        for z in (levels[:-1] if levels else []):
            if z < self.z + 0.12 or z > self.z + 1.85:
                continue
            y = y0 + 0.03
            while True:
                mdl, h, w = rs.choice(pick[rs.choice(kinds)])
                if y + w > y1 - 0.02:
                    break
                prop(mdl, (x, y + w / 2, z), rot + rs.uniform(-4, 4), height=h)
                y += w + rs.uniform(0.02, 0.05)

    def _seat(self, name, xy, face):
        s = self._top(xy[0], xy[1], 1.2)
        self._spot(name, xy, face, seat=max(self.z + 0.25, s))

    def where(self, spot):
        if isinstance(spot, str):
            return self.spots[spot]
        return dict(xy=tuple(spot[:2]), face=spot[2] if len(spot) > 2 else 0.0, seat=None)

    def put(self, model, spot, rot=0.0, height=None, scale=1.0):
        s = self.where(spot)
        x, y = s['xy']
        z = self._top(x, y)
        return prop(model, (x, y, z), rot, height=height, scale=scale)

    def mount(self, model, x, y, z, height=None, scale=1.0, reach=2.0):
        """Hang a real model on the nearest wall (an AC unit, a clock, a mirror, a sign, a TV, a wall shelf): its
        back is set flat against the wall found within reach metres of (x, y) at height z (the model's bottom),
        turned to face away from it. Use this for anything that sits on a wall, never prop()/put() in mid-air.
        Returns its empty, or None when no wall is near (then use put() on a floor or table)."""
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        best = None
        for a in range(0, 360, 15):
            d = Vector((math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
            hit, loc, nrm, _i, ob, _m = bpy.context.scene.ray_cast(dg, Vector((x, y, z + 0.05)), d, distance=reach)
            if hit:
                orig = ob.original if hasattr(ob, 'original') else ob
                w = Vector(orig.dimensions) if hasattr(orig, 'dimensions') else Vector((0, 0, 0))
                if not getattr(orig, 'visible_camera', True) or max(w.x, w.y) < 0.8 or w.z < 0.8:
                    continue                  # skip the open fourth wall, posts, lamps and furniture edges
            if hit and abs(nrm.z) < 0.3 and (best is None or (loc - Vector((x, y, z + 0.05))).length < best[0]):
                best = ((loc - Vector((x, y, z + 0.05))).length, loc.copy(), Vector((nrm.x, nrm.y, 0)).normalized())
        if best is None:
            return None
        _, hp, n = best
        e = prop(model, (0, 0, 0), 0, height=height, scale=scale)
        if e is None:
            return None
        coll = e.instance_collection
        lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
        for o in coll.all_objects:
            if o.type == 'MESH':
                for v in o.bound_box:
                    w = o.matrix_world @ Vector(v); lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
        depth = (hi.y - lo.y) * e.scale.x
        f = math.degrees(math.atan2(n.x, -n.y))       # front (-Y at rot 0) along the wall's normal
        e.rotation_euler = (0, 0, math.radians(f))
        e.location = (hp.x + n.x * (depth / 2 + 0.01), hp.y + n.y * (depth / 2 + 0.01), z)
        return e

    # ------------------------------------------------------------ people
    def cast(self, key, name=None, style='real', **over):
        if key not in CAST:
            raise ValueError(f'no cast member {key!r}; use one of {sorted(CAST)}')
        kw = dict(CAST[key]); kw.update(over)
        p = person(name or key, style=style, **kw)
        p.cast_key = key
        for sd in ('L', 'R'):                # relaxed, half-curled fingers (open, splayed hands look stiff)
            p.grip(sd, 1, 0.35)
        self.used.add(key)
        self.info[p.name] = dict(p=p, seated=False, xy=(0, 0), face=0)
        return p

    def stand(self, p, spot, face=None, frame=1):
        s = self.where(spot)
        f = s['face'] if face is None else face
        p.place(s['xy'], face=f, frame=frame, z=self.z)
        self.info[p.name].update(seated=False, xy=s['xy'], face=f)
        return p

    def sit(self, p, spot, f0, f1, talk=False, seed=0):
        """Sit on a seat spot at its real height. talk=True: the right hand gestures, the left rests on the thigh."""
        s = self.where(spot)
        if s.get('seat') is None:
            raise ValueError(f'{spot!r} is not a seat; seats here: {[k for k, v in self.spots.items() if v["seat"]]}')
        f = s['face']; a = math.radians(f)
        fwd = Vector((math.sin(a), -math.cos(a)))           # the way the person faces
        xy = Vector(s['xy']) + fwd * 0.06                    # hips land 6 cm behind the place point
        p.place(tuple(xy), face=f, frame=f0, z=self.z)
        seat = s['seat'] - self.z
        p.sit(f0, f1, seat=seat, seed=seed, clip='wait', arms='')
        # a heavier body has thicker thighs: lift the hips until the bottom of the thighs rests on the cushion
        try:
            import geocheck
            bpy.context.scene.frame_set(f0)
            ppl = geocheck._people(bpy.context.evaluated_depsgraph_get())
            co, top, _ = ppl[p.rig.name]
            zs = [co[i][2] for i, b in enumerate(top) if b in ('Hips', 'LeftUpLeg', 'RightUpLeg')]
            if zs:
                low = sorted(zs)[max(0, len(zs) // 50)]           # ignore a few stray points
                lift = (s['seat'] - 0.01) - low
                if lift > 0.005:
                    seat += lift
                    p.sit(f0, f1, seat=seat, seed=seed, clip='wait', arms='')
        except Exception as e:
            print('sets.sit: no thigh check', e)
        rest = {'L': (0.17, -0.33, seat + 0.22), 'R': (-0.17, -0.33, seat + 0.22)}
        for sd in 'LR':
            p.hand_at(sd, f0, rest[sd]); p.hand_at(sd, f1, rest[sd])
        if talk:                       # the right hand comes up in front to make a point, then rests again
            rs = random.Random(seed); f = f0 + 8
            while f + 16 < f1:
                up = (-0.24 + rs.uniform(-0.03, 0.03), -0.36 + rs.uniform(-0.03, 0.03), seat + 0.3 + rs.uniform(-0.04, 0.05))
                p.hand_at('R', f, rest['R']); p.hand_at('R', f + 8, up); p.hand_at('R', f + 16, up)
                p.hand_at('R', f + 24 if f + 24 < f1 else f1, rest['R'])
                f += 24 + rs.randint(10, 30)
        self.info[p.name].update(seated=True, xy=tuple(xy), face=f)
        return p

    def walk(self, p, f0, f1, spot, style='walk'):
        s = self.where(spot)
        if abs(self.z) > 0.01:
            p.walk(f0, f1, s['xy'], ground=lambda x, y: self.z)
        else:
            p.walk(f0, f1, s['xy'], style=style)
        d = Vector(s['xy']) - Vector(self.info[p.name]['xy'])
        face = math.degrees(math.atan2(d.x, -d.y)) if d.length > 0.05 else self.info[p.name]['face']
        self.info[p.name].update(xy=s['xy'], face=face)
        return p

    def turn(self, p, f0, f1, face):
        p.turn(f0, f1, face); self.info[p.name]['face'] = face
        return p

    def talk(self, p, f0, f1, seed=0, calm=True):
        if self.info[p.name]['seated']:
            return p
        return p.talk(f0, f1, seed=seed, gesture=0.22 if calm else 0.45)

    def idle(self, p, f0, f1, seed=0):
        if self.info[p.name]['seated']:
            return p
        return p.idle(f0, f1, seed=seed, gesture=0.15)

    def look(self, p, f0, f1, at):
        """Turn p's head toward another person (or a point / spot) between f0 and f1."""
        if hasattr(at, 'rig'):
            pt = Vector((*self.info[at.name]['xy'], self.z + self.head(at)))
        elif isinstance(at, str):
            pt = Vector((*self.spots[at]['xy'], self.z + 1.4))
        else:
            pt = Vector(at)
        p.look(f0, f1, tuple(pt))
        return p

    def phone(self, p, f0, f1=None, side='R'):
        """p takes out a phone and holds it up in front to look at it (between f0 and f0+12 frames, kept till f1)."""
        ph = _b(f'{p.name}_phone', (0, 0, 0), (0.075, 0.012, 0.155), _paint('phone', (0.05, 0.05, 0.06), 0.3), bevel=0.008)
        scr = _b(f'{p.name}_phone_scr', (0, -0.007, 0), (0.066, 0.002, 0.14), _glow('phonescr', (0.6, 0.75, 1.0), 1.5), bevel=0)
        scr.parent = ph
        seated = self.info[p.name]['seated']
        p.hold_front(side, f0, f0 + 12, height=(self.where_seat(p) + 0.45) if seated else 1.15, fwd=0.32, out=0.12)
        p.hold(side, ph, offset=(0, 0.05, 0.02))
        return ph

    def where_seat(self, p):
        return 0.45

    def head(self, p):
        return 1.15 if self.info[p.name]['seated'] else (1.62 if 'woman' not in p.look_name else 1.52)

    # ------------------------------------------------------------ camera
    def _clamp(self, v):
        x0, y0, x1, y1 = self.bounds
        return Vector((min(max(v.x, x0), x1), min(max(v.y, y0), y1), v.z))

    def _ray(self, c, d, dist):
        """First thing a ray meets that the camera can see (the open 'fourth wall' is skipped)."""
        dg = bpy.context.evaluated_depsgraph_get()
        o = Vector(c); d = Vector(d).normalized(); left = dist
        for _ in range(4):
            hit, loc, nrm, idx, ob, mtx = bpy.context.scene.ray_cast(dg, o, d, distance=left)
            if not hit:
                return None
            orig = ob.original if hasattr(ob, 'original') else ob
            if getattr(orig, 'visible_camera', True):
                return orig
            step = (loc - o).length + 0.01; o = loc + d * 0.01; left -= step
            if left <= 0:
                return None
        return None

    def _sees(self, cam, pt, who_name=None):
        """True when nothing (furniture, a wall, another person) stands between the camera and the point."""
        d = pt - cam
        o = self._ray(cam, d, d.length - 0.3)
        if o is None:
            return True
        while o.parent:
            o = o.parent
        return o.type == 'ARMATURE' and o.name == who_name

    def _free(self, c, r=0.45):
        """Nothing within r metres of the camera (it isn't inside or right behind a prop, a hood or a wall)."""
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (0.7, 0.7, 0), (-0.7, 0.7, 0),
                  (0.7, -0.7, 0), (-0.7, -0.7, 0)):
            if self._ray(c, d, r) is not None:
                return False
        return True

    def _search(self, heads, faces, lens, near, far, height, names=(), room=0.45):
        """Try camera spots across the set and keep the one that sees every face, from the front, unblocked."""
        x0, y0, x1, y1 = self.bounds
        hfov = 2 * math.atan(18.0 / lens * 1080 / 1920)
        mid = sum(heads, Vector()) / len(heads)
        bpy.context.view_layer.update()
        best, bs = None, -1e9
        steps = 14
        for i in range(steps + 1):
            for j in range(steps + 1):
                c = Vector((x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * j / steps, height))
                d = mid - c; dist = d.xy.length
                if not (near <= dist <= far):
                    continue
                fwd = d.xy.normalized()
                ok = True; score = -abs(dist - (near + far) / 2) * 0.5
                for h, f in zip(heads, faces):
                    v = (h - c).xy
                    if v.length < near * 0.85:
                        ok = False; break
                    ang = math.atan2(fwd.x * v.y - fwd.y * v.x, fwd.dot(v))
                    if abs(ang) > hfov / 2 * 0.8:
                        ok = False; break
                    facing = Vector((math.sin(math.radians(f)), -math.cos(math.radians(f))))
                    score += facing.dot(-v.normalized()) * 2.0          # sees the face, not the back of the head
                if not ok:
                    continue
                if not self._free(c, room) or not all(self._sees(c, h, nm) and self._sees(c, h - Vector((0, 0, 0.35)), nm)
                                                for h, nm in zip(heads, names)):
                    continue
                if score > bs:
                    bs, best = score, c
        return best, mid

    def camera(self, n, kind='close', *who, lens=None, push=0.06, height=None, side=0.0):
        """Frame the shot (portrait 9:16). kind:
        'close' - waist-up on the first person given: the default for whoever is speaking;
        'face'  - chest-up on one person, for a reaction or a punchline;
        'over'  - over the first person's shoulder onto the second (the second speaks, waist-up);
        'two'   - both (or all) people in frame, knees-up: when they act together;
        'wide'  - the whole place: only to open a scene or show a change in the room.
        The camera spot is searched so faces are in frame, seen from the front and not blocked.
        push: share of the distance the camera drifts in over the shot. side: -1..1 swings 'over' to the other side."""
        lens = lens or {'wide': 20, 'two': 30, 'close': 42, 'face': 55, 'over': 40}[kind]
        cam, tgt = camera(lens)
        if kind in ('close', 'face') and len(who) > 1:
            who = who[:1]
        ppl = [self.info[p.name] for p in who]
        heads = [Vector((*self.info[p.name]['xy'], self.z + self.head(p) - 0.1)) for p in who]
        faces = [i['face'] for i in ppl]
        pos = None
        if kind == 'over' and len(ppl) >= 2:
            a, b = Vector(ppl[0]['xy']), Vector(ppl[1]['xy'])
            d = (b - a).normalized(); perp = Vector((-d.y, d.x))
            pos2 = a - d * 0.6 + perp * (0.32 if side >= 0 else -0.32)
            pos = Vector((pos2.x, pos2.y, heads[0].z + 0.05)); tg = heads[1] - Vector((0, 0, 0.22))
            looks_out = self.kind not in ('street', 'terrace') and (tg - pos).normalized().y < -0.25   # toward the open 4th wall
            if looks_out or not self._free(pos, 0.35) or not self._sees(pos, heads[1], who[1].name):
                kind = 'close'; who = who[1:2]; ppl = ppl[1:2]; heads = heads[1:2]; faces = faces[1:2]
                cam.data.lens = lens = 42; pos = None
        if kind == 'wide' and not ppl:
            x0, y0, x1, y1 = self.bounds
            pos = Vector((x0 + (x1 - x0) * (0.5 + 0.4 * (side or 0.6)), y0, self.z + (height or 1.75)))
            tg = Vector(((x0 + x1) / 2, (y0 + y1) * 0.55, self.z + 1.0))
        elif pos is None:
            near, far = {'wide': (2.6, 4.6), 'two': (1.8, 3.2), 'close': (1.3, 2.0), 'face': (0.95, 1.4)}.get(kind, (1.8, 3.2))
            if kind in ('close', 'face') and any(p.rig.get('wear') in ('kurta_pyjama', 'salwar_kameez') for p in who):
                near, far = 1.6, 2.3            # a kurta's collar shows skin up close: keep it a medium shot
                cam.data.lens = 36; lens = 36
            if self.kind in ('street', 'terrace'):
                far *= 1.3
            drop = {'close': 0.3, 'face': 0.12, 'two': 0.35, 'wide': 0.4}.get(kind, 0.3)   # aim at the chest, not the forehead
            h = height or (sum(x.z for x in heads) / len(heads) + 0.02)
            spread = max([(a - b).xy.length for a in heads for b in heads] + [0])
            half = math.atan(18.0 / lens * 1080 / 1920) * 0.8
            far = max(far, spread / 2 / math.tan(half) * 1.2 + 0.3)     # far enough to fit everyone side by side
            near = min(near, far * 0.8)
            names = [p.name for p in who]
            room = 0.65 if kind in ('close', 'face') else 0.45      # nothing big and blurry right in front of the lens
            pos, tg = self._search(heads, faces, lens, near, far, h, names, room)
            if pos is None:                               # nothing clear: from the front of the set
                pos, tg = self._search(heads, [0.0 for hh in heads], lens, near * 0.8, far * 1.4, h, names)
            if pos is None:
                x0, y0, x1, y1 = self.bounds
                pos = Vector((tg.x, y0, h))
            tg = tg - Vector((0, 0, drop))
        pos = self._clamp(pos)
        end = pos.lerp(tg, push)
        fw = bpy.data.objects.get('wall_front')
        if fw is not None:                 # the open 4th wall: hidden only while the camera stands outside it
            fw.visible_camera = pos.y >= 0.05
            fw.visible_shadow = pos.y >= 0.05      # else the floor strip the camera sees in front of it lies in black shadow
            for nm in _FRONT + ['sk_f']:
                o = bpy.data.objects.get(nm)
                if o is not None:
                    o.visible_camera = pos.y >= 0.05; o.visible_shadow = pos.y >= 0.05
        key(cam, 'location', 1, tuple(pos)); key(cam, 'location', n, tuple(end))
        key(tgt, 'location', 1, tuple(tg)); key(tgt, 'location', n, tuple(tg + Vector((0, 0, 0.02))))
        return cam, tgt


# ================================================================ room shell

def _shell(W, D, H, wall, floor, time, seed, back_win=None, right_win=None, door_left=1.2, ceiling_col=(0.92, 0.91, 0.88),
           skirting=(0.35, 0.25, 0.18), outside=True):
    """Four walls (x -W/2..W/2, y 0..D), floor, ceiling, skirting, switchboards, a door in the left wall at y=door_left,
    windows with grills: back_win/right_win = (centre, width) along that wall."""
    t = 0.12
    _b('floor', (0, (D - 4.0) / 2, -0.05), (W + 2 * t, D + 4.0 + 2 * t, 0.1), floor, bevel=0)
    _b('ceiling', (0, (D - 4.0) / 2, H + 0.05), (W + 2 * t, D + 4.0 + 2 * t, 0.1), _paint('ceiling', ceiling_col, 0.9), bevel=0)

    def wall_y(name, y, win):           # wall along X at y
        if not win:
            _b(name, (0, y, H / 2), (W + 2 * t, t, H), wall, bevel=0); return
        c, w = win; z0, z1 = 0.9, 2.15
        _b(name + '_l', ((-W / 2 - t + c - w / 2) / 2, y, H / 2), (c - w / 2 + W / 2 + t, t, H), wall, bevel=0)
        _b(name + '_r', ((c + w / 2 + W / 2 + t) / 2, y, H / 2), (W / 2 + t - c - w / 2, t, H), wall, bevel=0)
        _b(name + '_b', (c, y, z0 / 2), (w, t, z0), wall, bevel=0)
        _b(name + '_t', (c, y, (z1 + H) / 2), (w, t, H - z1), wall, bevel=0)
        _window(name, (c, y, (z0 + z1) / 2), w, z1 - z0, 'y')

    def wall_x(name, x, win, door=None):  # wall along Y at x
        segs = []
        cuts = []
        if win:
            cuts.append((win[0] - win[1] / 2, win[0] + win[1] / 2, 0.9, 2.15, 'win'))
        if door is not None:
            cuts.append((door - 0.45, door + 0.45, 0.0, 2.1, 'door'))
        cuts.sort()
        y = -4.0 - t
        for a, b, z0, z1, kind in cuts:
            _b(f'{name}_s{len(segs)}', (x, (y + a) / 2, H / 2), (t, a - y, H), wall, bevel=0); segs.append(1)
            if z0 > 0:
                _b(f'{name}_b{len(segs)}', (x, (a + b) / 2, z0 / 2), (t, b - a, z0), wall, bevel=0)
            _b(f'{name}_t{len(segs)}', (x, (a + b) / 2, (z1 + H) / 2), (t, b - a, H - z1), wall, bevel=0)
            if kind == 'win':
                _window(name, (x, (a + b) / 2, (z0 + z1) / 2), b - a, z1 - z0, 'x')
            else:
                _door(name, x, (a + b) / 2, open_ang=0)
            y = b
        _b(f'{name}_end', (x, (y + D + t) / 2, H / 2), (t, D + t - y, H), wall, bevel=0)

    wall_y('wall_back', D + t / 2, back_win)
    wall_y('wall_front', -t / 2, None)
    fw = bpy.data.objects['wall_front']; fw.visible_camera = False      # the open 'fourth wall' the camera looks through
    wall_x('wall_left', -W / 2 - t / 2, None, door_left)
    wall_x('wall_right', W / 2 + t / 2, right_win)
    before = set(bpy.data.objects)
    _picture('front_pic', (0.4, 0.0, 1.5), 0.7, 0.5, 'fy', seed + 3)   # seen when the camera looks back at the front wall
    _b('front_shelf', (-0.6, 0.12, 1.75), (0.8, 0.24, 0.03), _m('shelfwood', 'wood_table_worn', 1.0))
    prop('book_encyclopedia_set_01', (-0.6, 0.12, 1.765), 180, height=0.2)
    _FRONT[:] = [o.name for o in bpy.data.objects if o not in before]   # hidden with the 4th wall (seen from behind
                                                                        # they read as black boxes in mid-air)
    sk = _m('skirting', 'dark_wood', 1.0, skirting)
    for nm, loc, size in (('sk_b', (0, D - 0.008, 0.05), (W, 0.016, 0.1)), ('sk_f', (0, 0.008, 0.05), (W, 0.016, 0.1)),
                          ('sk_r', (W / 2 - 0.008, D / 2, 0.05), (0.016, D, 0.1))):
        _b(nm, loc, size, sk, bevel=0)
    # switchboards beside the door and on the back wall, a tube light on the right wall
    sw = _paint('switch', (0.93, 0.92, 0.88), 0.4)
    _b('switchboard', (-W / 2 + 0.012, door_left + 0.75, 1.25), (0.02, 0.26, 0.14), sw)
    for i in range(4):
        _b(f'switch{i}', (-W / 2 + 0.026, door_left + 0.66 + i * 0.06, 1.27), (0.01, 0.03, 0.05),
           _paint('switch_k', (0.2, 0.2, 0.22), 0.4), bevel=0.002)
    _b('switchboard2', (W / 2 - 0.6, D - 0.012, 1.25), (0.2, 0.02, 0.12), sw)
    tube = _glow('tube', (1.0, 0.98, 0.94), 6.0 if time == 'night' else 2.5)
    _b('tube_holder', (W / 2 - 0.02, D / 2, 2.35), (0.04, 1.25, 0.06), _paint('tube_h', (0.9, 0.9, 0.88)))
    _b('tubelight', (W / 2 - 0.05, D / 2, 2.35), (0.035, 1.18, 0.035), tube, bevel=0)
    # light: tube light (cool), a soft fill from the camera side, daylight through the windows
    light('AREA', (W / 2 - 0.4, D / 2, 2.3), {'day': 120, 'evening': 200, 'night': 320}[time], (0.95, 0.97, 1.0), 1.2,
          rot=(0, math.radians(-70), 0), name='tube_l')
    light('AREA', (0, 0.6, H - 0.15), {'day': 260, 'evening': 240, 'night': 180}[time],
          (1.0, 0.92, 0.82) if time != 'day' else (1, 0.97, 0.93), 2.2, name='fill')
    light('AREA', (0, D * 0.6, H - 0.1), {'day': 180, 'evening': 160, 'night': 140}[time], (1.0, 0.94, 0.86), 2.5,
          name='ceiling_bounce')                          # soft light over the whole room, so it never feels gloomy
    sky(T[time])
    if outside and back_win:
        building((back_win[0] - 6, D + 7.0), floors=6, bays=4, color=['cream', 'peach', 'blue', 'pink'][seed % 4],
                 seed=seed + 20, shops=False)
    if back_win and time != 'night':
        c, w = back_win
        light('AREA', (c, D + 0.4, 1.6), 260 if time == 'day' else 160, (1.0, 0.95, 0.85) if time == 'day' else (1.0, 0.7, 0.45),
              w * 0.9, rot=(math.radians(-90), 0, 0), name='window_l')
    # ceiling fan, touching the ceiling
    prop('ceiling_fan', (0.2, D * 0.72, H - 0.3), random.Random(seed).uniform(0, 90), height=0.3)


def _window(name, c, w, h, axis):
    fr = _m('winframe', 'wood_cabinet_worn_long', 1.0, (0.55, 0.5, 0.45))
    grill = _paint('grill', (0.12, 0.12, 0.13), 0.4, 0.6)
    x, y, z = c
    if axis == 'y':
        for dx in (-w / 2, w / 2):
            _b(f'{name}_wf{dx:.1f}', (x + dx, y, z), (0.06, 0.16, h + 0.06), fr)
        for dz in (-h / 2, h / 2):
            _b(f'{name}_wh{dz:.1f}', (x, y, z + dz), (w + 0.06, 0.16, 0.06), fr)
        for i in range(1, int(w / 0.14)):
            _b(f'{name}_g{i}', (x - w / 2 + i * w / int(w / 0.14), y - 0.05, z), (0.014, 0.014, h), grill, bevel=0)
        _b(f'{name}_sill', (x, y - 0.1, z - h / 2 - 0.02), (w + 0.2, 0.12, 0.04), _m('sill', 'granite_tile', 1.0))
        # curtains on a rod that touches the wall
        rod = _paint('rod', (0.6, 0.5, 0.3), 0.3, 0.8)
        _b(f'{name}_rod', (x, y - 0.16, z + h / 2 + 0.12), (w + 0.7, 0.03, 0.03), rod, bevel=0.01)
        for s in (-1, 1):
            _b(f'{name}_rodbr{s}', (x + s * (w / 2 + 0.3), y - 0.11, z + h / 2 + 0.12), (0.03, 0.08, 0.06), rod)
            cloth(f'{name}_curtain{s}', (x + s * (w / 2 + 0.12), y - 0.16, z + h / 2 + 0.11), 0.42, h + 0.45,
                  fabric(f'curtain_{name}', (0.7, 0.45, 0.25)), kind='towel', seed=3 + s)
    else:
        for dy in (-w / 2, w / 2):
            _b(f'{name}_wf{dy:.1f}', (x, y + dy, z), (0.16, 0.06, h + 0.06), fr)
        for dz in (-h / 2, h / 2):
            _b(f'{name}_wh{dz:.1f}', (x, y, z + dz), (0.16, w + 0.06, 0.06), fr)
        sg = 1 if x > 0 else -1
        for i in range(1, int(w / 0.14)):
            _b(f'{name}_g{i}', (x - sg * 0.05, y - w / 2 + i * w / int(w / 0.14), z), (0.014, 0.014, h), grill, bevel=0)
        _b(f'{name}_sill', (x - sg * 0.1, y, z - h / 2 - 0.02), (0.12, w + 0.2, 0.04), _m('sill', 'granite_tile', 1.0))


def _door(name, x, y, open_ang=0):
    fr = _m('doorframe', 'dark_wood', 1.0, (0.7, 0.6, 0.5))
    leaf = _m('doorleaf', 'wood_cabinet_worn_long', 1.2, (0.75, 0.6, 0.45))
    _b(f'{name}_df1', (x, y - 0.47, 1.05), (0.16, 0.06, 2.12), fr)
    _b(f'{name}_df2', (x, y + 0.47, 1.05), (0.16, 0.06, 2.12), fr)
    _b(f'{name}_df3', (x, y, 2.12), (0.16, 1.0, 0.06), fr)
    d = _b(f'{name}_leaf', (x, y, 1.04), (0.04, 0.88, 2.06), leaf)
    _b(f'{name}_handle', (x + (0.04 if x < 0 else -0.04), y + 0.33, 1.0), (0.03, 0.12, 0.025),
       _paint('handle', (0.7, 0.6, 0.35), 0.25, 0.9))
    return d


def _rug(name, loc, size, col1=(0.55, 0.15, 0.12), col2=(0.85, 0.7, 0.45)):
    m = striped(f'rug_{name}', col1, col2, 0.18, 0)
    m2 = m.copy(); m2.name = f'set_rug_{name}'
    _b(name, (loc[0], loc[1], 0.006), (size[0], size[1], 0.012), m2, bevel=0.003)


def _bed(name, x, y, L=1.95, Wd=0.95, h=0.46, face=0, sheet=(0.25, 0.4, 0.7)):
    """A simple wooden cot with a mattress, sheet and pillow; head end toward +Y when face=0. Returns seat height."""
    wood = _m('bedwood', 'dark_wood', 1.2, (0.8, 0.65, 0.5))
    _b(f'{name}_frame', (x, y, 0.2), (Wd + 0.06, L + 0.06, 0.12), wood)
    for sx in (-1, 1):
        for sy in (-1, 1):
            _b(f'{name}_leg{sx}{sy}', (x + sx * (Wd / 2 - 0.02), y + sy * (L / 2 - 0.02), 0.07), (0.07, 0.07, 0.14), wood)
    _b(f'{name}_head', (x, y + L / 2 + 0.02, 0.55), (Wd + 0.06, 0.05, 0.9), wood)
    sm = striped(f'sheet_{name}', sheet, (sheet[0] * 0.6 + 0.4, sheet[1] * 0.6 + 0.4, sheet[2] * 0.6 + 0.4), 0.12, 1)
    s2 = sm.copy(); s2.name = f'set_sheet_{name}'
    mt = _b(f'{name}_mattress', (x, y, (0.26 + h) / 2), (Wd, L, h - 0.26), s2, bevel=0.04)
    _city._round(mt)
    pil = _b(f'{name}_pillow', (x, y + L / 2 - 0.3, h + 0.06), (Wd * 0.7, 0.36, 0.12), _paint('pillow', (0.93, 0.92, 0.88), 0.8), bevel=0.05)
    _city._round(pil)
    return h


def _shelf_items(rs, x0, x1, y, z, depth=0.25, kinds=('book', 'jar', 'box'), rot=0.0):
    """Real things on a shelf top at height z between x0 and x1 (along X) at wall y: sets of books, jars and
    jugs, small boxes and baskets (real 3D models, not coloured blocks)."""
    pick = {'book': [('book_encyclopedia_set_01', 0.2, 0.5)],
            'jar': [('ceramic_vase_04', 0.18, 0.14), ('jug_01', 0.16, 0.2), ('brass_vase_01', 0.2, 0.14),
                    ('ceramic_vase_01', 0.2, 0.13)],
            'box': [('CheeseBox_01', 0.12, 0.26), ('wicker_basket_01', 0.1, 0.32), ('alarm_clock_01', 0.13, 0.17),
                    ('standing_picture_frame_01', 0.2, 0.19)]}
    x = x0 + 0.04
    while x < x1 - 0.12:
        mdl, h, w = rs.choice(pick[rs.choice(kinds)])
        if x + w > x1 - 0.02:
            break
        prop(mdl, (x + w / 2, y, z), rot + rs.uniform(-6, 6), height=h)
        x += w + rs.uniform(0.02, 0.06)


def _wall_shelf(name, x, y, z, L, rs, kinds=('book', 'jar', 'box')):
    wood = _m('shelfwood', 'wood_table_worn', 1.0)
    _b(name, (x, y - 0.12, z), (L, 0.24, 0.03), wood)
    for s in (-1, 1):
        _b(f'{name}_br{s}', (x + s * (L / 2 - 0.1), y - 0.04, z - 0.1), (0.03, 0.08, 0.18), _paint('bracket', (0.2, 0.2, 0.2), 0.4, 0.6))
    _shelf_items(rs, x - L / 2, x + L / 2, y - 0.12, z + 0.015, 0.22, kinds)


# ================================================================ the sets

def living_room(time='evening', seed=0):
    """A middle-class Indian living room (4.4 x 4.6 m): sofa under a window on the back wall, coffee table on a rug,
    TV on a long cabinet on the left wall, door in the left wall, bookshelf, plant, pictures, fan, tube light.
    Seats: sofa_l, sofa_r, chair. Standing spots: door, centre, tv, window, front_l, front_r, shelf."""
    _reset(); rs = random.Random(seed)
    W, D, H = 4.4, 4.6, 2.85
    wall_t = [(0.95, 0.86, 0.68), (0.80, 0.9, 0.8), (0.97, 0.8, 0.68), (0.8, 0.87, 0.95)][seed % 4]
    _shell(W, D, H, _wall(f'l{seed % 4}', wall_t), _m('lfloor', 'floor_tiles_06', 1.6),
           time, seed, back_win=(0.6, 1.3), door_left=0.9)
    S = Set('living_room', (-W / 2 + 0.3, -1.6, W / 2 - 0.3, D - 0.3), time=time)
    prop('sofa_02', (0.5, D - 0.5, 0), 0)
    _rug('rug', (0.5, D - 1.55), (2.0, 1.4))
    prop('modern_coffee_table_01', (0.5, D - 1.55, 0.012), 0, height=0.4)
    cab = prop('modern_wooden_cabinet', (-W / 2 + 0.27, D * 0.55, 0), 90, scale=0.75)
    # flat TV on the cabinet (glossy black panel on a stand)
    ctop = S._top(-W / 2 + 0.27, D * 0.55)
    _b('tv_stand', (-W / 2 + 0.25, D * 0.55, ctop + 0.03), (0.2, 0.3, 0.06), _paint('tvblack', (0.02, 0.02, 0.02), 0.3))
    _b('tv_neck', (-W / 2 + 0.25, D * 0.55, ctop + 0.12), (0.04, 0.06, 0.14), _paint('tvblack', (0.02, 0.02, 0.02), 0.3))
    _b('tv_panel', (-W / 2 + 0.25, D * 0.55, ctop + 0.5), (0.05, 1.15, 0.66), _paint('tvblack', (0.02, 0.02, 0.02), 0.25))
    _b('tv_screen', (-W / 2 + 0.278, D * 0.55, ctop + 0.5), (0.005, 1.09, 0.6),
       _glow('tvscreen', (0.25, 0.35, 0.5), 0.6 if time == 'night' else 0.3), bevel=0)
    S.put('potted_plant_04', (-W / 2 + 0.27, D * 0.55 + 0.75), 0)
    S.put('standing_picture_frame_01', (-W / 2 + 0.27, D * 0.55 - 0.75), 90)
    S.put('wooden_bowl_01', (0.3, D - 1.55))
    S.put('book_encyclopedia_set_01', (0.85, D - 1.55), 10, height=0.12)
    _picture('pic1', (-0.95, D, 1.28), 0.7, 0.48, 'y', seed)
    _picture('pic2', (W / 2, 3.1, 1.45), 0.4, 0.5, '+x', seed + 1)
    prop('potted_plant_01', (W / 2 - 0.4, D - 0.45, 0), 0, height=1.25)
    prop('wooden_display_shelves_01', (W / 2 - 0.2, 1.75, 0), 270, height=1.55)
    prop('side_table_01', (-0.75, D - 0.45, 0), 0, height=0.5)
    S.put('alarm_clock_01', (-0.75, D - 0.45), 20)
    prop('plastic_monobloc_chair_01' if seed % 2 else 'modern_arm_chair_01', (1.5, 2.75, 0), 250, height=0.88)
    _wall_shelf('lshelf', -1.2, D, 1.85, 0.9, rs)
    S._seat('sofa_l', (0.15, D - 0.62), 0)
    S._seat('sofa_r', (0.88, D - 0.62), 0)
    S._seat('chair', (1.52, 2.76), 250)
    S._spot('door', (-W / 2 + 0.6, 0.9), 60)
    S._spot('centre', (-0.1, 2.3), 10)
    S._spot('tv', (-W / 2 + 1.0, 2.6), 60)
    S._spot('window', (1.45, D - 1.05), 210)
    S._spot('front_l', (-0.8, 1.5), 15)
    S._spot('front_r', (0.9, 1.4), -20)
    S._spot('shelf', (W / 2 - 0.85, 1.6), 250)
    return S


def bedroom(time='night', seed=0, hostel=False):
    """A small bedroom (3.6 x 4.2 m): bed along the right wall, study table with chair, lamp and books on the left wall,
    almirah, window on the back wall, clothes on hooks. hostel=True: two cots, steel shelves, bucket, a second desk.
    Seats: bed, bed2 (hostel), chair. Standing spots: door, centre, window, almirah, front_l, front_r."""
    _reset(); rs = random.Random(seed)
    W, D, H = 3.6, 4.2, 2.8
    wall_t = [(0.8, 0.87, 0.96), (0.92, 0.86, 0.96), (0.97, 0.91, 0.7)][seed % 3]
    if hostel:
        wall_t = (0.86, 0.9, 0.82)
    _shell(W, D, H, _wall(f'b{seed % 3}{int(hostel)}', wall_t),
           _m('bfloor', 'floor_tiles_02' if not hostel else 'concrete_floor_02', 1.5), time, seed,
           back_win=(-0.3, 1.1), door_left=0.85)
    S = Set('bedroom', (-W / 2 + 0.3, -1.6, W / 2 - 0.3, D - 0.3), time=time)
    seat = _bed('bed', W / 2 - 0.52, D - 1.05, sheet=[(0.25, 0.4, 0.7), (0.7, 0.3, 0.2), (0.3, 0.55, 0.35)][seed % 3])
    S._seat('bed', (W / 2 - 0.52 - 0.475 + 0.22, D - 1.5), 270)
    # study table on the left wall with a chair facing it
    prop('wooden_table_02', (-W / 2 + 0.38, D * 0.42, 0), 90, height=0.78)
    S.put('desk_lamp_arm_01', (-W / 2 + 0.25, D * 0.42 + 0.35), 90, height=0.45)
    S.put('book_encyclopedia_set_01', (-W / 2 + 0.22, D * 0.42 - 0.25), 90, height=0.2)
    S.put('alarm_clock_01', (-W / 2 + 0.45, D * 0.42 + 0.05), 120)
    prop('dining_chair_02', (-W / 2 + 0.95, D * 0.42, 0), 270, height=0.95)
    S._seat('chair', (-W / 2 + 0.98, D * 0.42), 270)
    _wall_shelf('bshelf', -W / 2 + 0.6, D, 1.75, 0.8, rs)
    if hostel:
        _bed('bed2', -W / 2 + 0.52, D - 1.05, sheet=(0.6, 0.55, 0.2))
        S._seat('bed2', (-W / 2 + 0.52 + 0.475 - 0.22, D - 1.5), 90)
        prop('steel_frame_shelves_02', (W / 2 - 0.3, 0.9, 0), 270, height=1.9)
        S._fill_shelf_y(W / 2 - 0.3, 0.9 - 0.27, 0.9 + 0.27, 0.4, rs, kinds=('box', 'book', 'book'), rot=270)
        prop('vintage_suitcase', (W / 2 - 0.9, 0.35, 0), 0, height=0.3)
        prop('wooden_bucket_01', (0.4, 0.45, 0), 0, height=0.35)
    else:
        prop('painted_wooden_cabinet', (-W / 2 + 0.35, D - 0.35, 0), 90, height=1.8)
        S.put('potted_plant_04', (W / 2 - 0.25, 0.45))
        prop('vintage_suitcase', (W / 2 - 0.55, 0.3, 0), 0, height=0.3)
    # clothes hanging on hooks on the right wall near the front
    for i in range(2):
        hx, hy = W / 2 - 0.02, 0.9 + i * 0.4
        _b(f'hook{i}', (hx - 0.03, hy, 1.75), (0.06, 0.03, 0.03), _paint('hook', (0.3, 0.3, 0.3), 0.4, 0.7))
        cloth(f'hang{i}', (hx - 0.07, hy, 1.76), 0.38, 0.6, fabric(f'hang{i}', rs.choice(CLOTH)), kind='shirt', seed=i, face=90)
    _picture('pic1', (0.55, D, 1.55), 0.45, 0.55, 'y', seed + 2)
    S._spot('door', (-W / 2 + 0.6, 0.85), 60)
    S._spot('centre', (0.0, 2.0), 0)
    S._spot('window', (-0.3, D - 0.75), 200)
    S._spot('almirah', (-W / 2 + 0.85, D - 1.0), 230)
    S._spot('front_l', (-0.5, 1.3), 15)
    S._spot('front_r', (0.5, 1.3), -15)
    return S


def kitchen(time='day', seed=0):
    """An Indian kitchen (3.4 x 3.6 m): granite counter along the back and left walls with a gas stove, steel pots,
    jars on a wall shelf, tiled wall above the counter, a fridge, window over the sink.
    Standing spots: stove, sink, fridge, door, centre, front_l, front_r. Surfaces for S.put(): 'counter_l', 'counter_b'."""
    _reset(); rs = random.Random(seed)
    W, D, H = 3.4, 3.6, 2.8
    _shell(W, D, H, _wall('k', (0.98, 0.93, 0.8)), _m('kfloor', 'floor_tiles_06', 1.2),
           time, seed, back_win=(0.6, 0.9), door_left=0.8, outside=True)
    S = Set('kitchen', (-W / 2 + 0.3, -1.6, W / 2 - 0.3, D - 0.3), time=time)
    base = _m('kbase', 'kitchen_wood', 1.0); top = _m('ktop', 'granite_tile', 1.0, (0.4, 0.38, 0.36))
    tile = _m('ktile', 'floor_tiles_02', 0.6, (0.95, 0.95, 0.95))
    _b('counter_back', (0.15, D - 0.32, 0.43), (W - 0.3, 0.6, 0.86), base)
    _b('countertop_back', (0.15, D - 0.32, 0.88), (W - 0.26, 0.64, 0.04), top)
    _b('counter_left', (-W / 2 + 0.32, D * 0.45, 0.43), (0.6, D * 0.5, 0.86), base)
    _b('countertop_left', (-W / 2 + 0.32, D * 0.45, 0.88), (0.64, D * 0.5, 0.04), top)
    _b('dado_back', (0, D - 0.006, 1.2), (W, 0.012, 0.6), tile, bevel=0)
    _b('dado_left', (-W / 2 + 0.006, D * 0.55, 1.2), (0.012, D * 0.9, 0.6), tile, bevel=0)
    for i in range(3):        # cabinet doors with handles
        _b(f'kdoor{i}', (-0.9 + i * 0.75, D - 0.015 - 0.6, 0.45), (0.7, 0.02, 0.7), _m('kdoor', 'wood_cabinet_worn_long', 1.0))
        _b(f'khandle{i}', (-0.9 + i * 0.75 + 0.25, D - 0.64, 0.7), (0.12, 0.02, 0.02), _paint('handle', (0.7, 0.6, 0.35), 0.25, 0.9))
    # gas stove: steel body with two black burners
    sx = -0.6
    _b('stove', (sx, D - 0.35, 0.94), (0.68, 0.4, 0.08), _paint('steel', (0.78, 0.78, 0.8), 0.25, 1.0))
    for i, dx in enumerate((-0.17, 0.17)):
        cyl(f'burner{i}', (sx + dx, D - 0.35, 0.99), 0.07, 0.025, _paint('burner', (0.05, 0.05, 0.05), 0.5, 0.5), outline=0)
    S.put('brass_pot_02', (sx - 0.17, D - 0.35), 0)
    # sink: steel basin set into the counter under the window
    _b('sink', (0.6, D - 0.35, 0.86), (0.55, 0.42, 0.06), _paint('steel', (0.78, 0.78, 0.8), 0.25, 1.0))
    _b('tap', (0.6, D - 0.12, 1.0), (0.03, 0.03, 0.2), _paint('steel', (0.78, 0.78, 0.8), 0.25, 1.0))
    _b('tap_s', (0.6, D - 0.18, 1.1), (0.03, 0.14, 0.03), _paint('steel', (0.78, 0.78, 0.8), 0.25, 1.0))
    S.put('jug_01', (1.25, D - 0.35), 30, height=0.2)
    S.put('wooden_bowl_01', (-W / 2 + 0.32, D * 0.32))
    for i, nm in enumerate(('food_apple_01', 'food_lime_01', 'lemon')):
        S.put(nm, (-W / 2 + 0.25 + i * 0.07, D * 0.32 + 0.03))
    S.put('ceramic_vase_04', (-W / 2 + 0.3, D * 0.6), 0, height=0.22)
    _wall_shelf('kshelf', -0.6, D, 1.75, 1.3, rs, kinds=('jar', 'jar', 'box'))
    _wall_shelf('kshelf2', -0.6, D, 2.15, 1.3, rs, kinds=('jar', 'box'))
    # fridge on the right
    fr = _paint('fridge', (0.85, 0.86, 0.87), 0.3, 0.2)
    _b('fridge', (W / 2 - 0.36, D - 0.4, 0.85), (0.62, 0.65, 1.7), fr, bevel=0.03)
    _b('fridge_line', (W / 2 - 0.36, D - 0.73, 1.15), (0.6, 0.01, 0.01), _paint('tvblack', (0.02, 0.02, 0.02), 0.3), bevel=0)
    _b('fridge_handle', (W / 2 - 0.12, D - 0.75, 1.3), (0.025, 0.03, 0.35), _paint('steel', (0.78, 0.78, 0.8), 0.25, 1.0))
    S.put('potted_plant_04', (W / 2 - 0.36, D - 0.4))
    S._spot('stove', (sx, D - 1.05), 150)
    S._spot('sink', (0.6, D - 1.05), 210)
    S._spot('fridge', (W / 2 - 0.55, D - 1.35), 200)
    S._spot('door', (-W / 2 + 0.6, 0.8), 60)
    S._spot('centre', (0.1, 1.8), 10)
    S._spot('front_l', (-0.4, 1.3), 15)
    S._spot('front_r', (0.7, 1.3), -15)
    S._spot('counter_l', (-W / 2 + 0.32, D * 0.45), 0)
    S._spot('counter_b', (0.0, D - 0.35), 0)
    return S


def shop(kind='kirana', time='day', seed=0, name=None):
    """Inside a small shop seen from the customer side (4.0 x 3.6 m): back wall of stocked shelves (packets and dabbas,
    medicine boxes or trays of sweets), a wooden counter with a cash register and jars, signboard, tube light; the front
    is open to the street. Spots: keeper (behind the counter), customer, customer2, door (at the front), shelf."""
    _reset(); rs = random.Random(seed)
    W, D, H = 4.0, 3.6, 2.9
    t = 0.12
    floor = _m('sfloor', 'floor_tiles_06', 0.8, (0.9, 0.88, 0.85))
    wall = _wall('s', (0.97, 0.92, 0.78))
    _b('floor', (0, D / 2 - 1.5, -0.05), (W + 2 * t, D + 3 + 2 * t, 0.1), floor, bevel=0)
    _b('ceiling', (0, D / 2, H + 0.05), (W + 2 * t, D + 2 * t, 0.1), _paint('ceiling', (0.92, 0.91, 0.88), 0.9), bevel=0)
    _b('wall_back', (0, D + t / 2, H / 2), (W + 2 * t, t, H), wall, bevel=0)
    _b('wall_left', (-W / 2 - t / 2, D / 2, H / 2), (t, D + 2 * t, H), wall, bevel=0)
    _b('wall_right', (W / 2 + t / 2, D / 2, H / 2), (t, D + 2 * t, H), wall, bevel=0)
    _b('shutter_box', (0, -0.02, H - 0.2), (W + 0.2, 0.3, 0.4),
       striped('shutter0', (0.55, 0.56, 0.58), (0.42, 0.43, 0.45), 0.06, axis=2), bevel=0)
    shelf_m = _m('shelfwood', 'wood_table_worn', 1.0)
    label_map = {'kirana': 'KIRANA', 'medical': 'MEDICAL', 'sweets': 'SWEETS'}
    shop_stock('stock', label_map.get(kind, 'KIRANA'), 0.0, D - 0.2, W - 0.2, shelf_m, rs, lambda o: o)
    for i, x in enumerate((-W / 2 + 0.3, W / 2 - 0.3)):       # shelf uprights so the shelves stand on something
        _b(f'upright{i}', (x, D - 0.2, 1.25), (0.05, 0.36, 2.5), shelf_m)
    # counter
    cw = _m('counter', 'wood_planks', 1.0, (0.85, 0.7, 0.55))
    _b('counter', (0, 1.6, 0.47), (W - 1.2, 0.6, 0.94), cw)
    _b('counter_top', (0, 1.6, 0.96), (W - 1.1, 0.66, 0.04), _m('ctop', 'granite_tile', 1.0, (0.45, 0.42, 0.4)))
    S = Set('shop', (-W / 2 + 0.3, -1.2, W / 2 - 0.3, D - 0.6), time=time)
    S.put('CashRegister_01', (0.8, 1.65), 180, height=0.35)
    for i in range(3):
        S.put('ceramic_vase_01', (-1.1 + i * 0.25, 1.5), 0, height=0.24)
    S.put('wicker_basket_01', (-0.6, 1.55), 10)
    _b('signboard', (0, -0.05, H - 0.65), (W - 0.2, 0.06, 0.5), _paint('sign', [(0.75, 0.1, 0.1), (0.1, 0.25, 0.6), (0.95, 0.7, 0.1)][seed % 3], 0.5))
    label('signtext', name or {'kirana': 'GUPTA KIRANA', 'medical': 'SHREE MEDICAL', 'sweets': 'MAHALAXMI SWEETS'}.get(kind, 'GENERAL STORE'),
          (0, -0.085, H - 0.65), 0.26, (1, 1, 1), emit=0.5)
    tube = _glow('tube', (1.0, 0.98, 0.94), 4.0)
    _b('tubelight', (0, D - 0.6, H - 0.03), (1.2, 0.04, 0.04), tube, bevel=0)
    light('AREA', (0, D - 0.9, H - 0.15), 220, (0.95, 0.97, 1.0), 1.5, name='tube_l')
    light('AREA', (0, -0.6, 2.4), 160, (1.0, 0.95, 0.88), 2.5, rot=(math.radians(60), 0, 0), name='front_fill')
    sky(T[time])
    _city.street(-15, 15, -3.0, 9.0, lamps=False)
    building((-9, -16), floors=5, bays=5, color='peach', seed=seed + 30, face=180)
    prop('ceiling_fan', (-0.8, D * 0.55, H - 0.36), 30, height=0.36)
    S._spot('keeper', (0.0, 2.25), 0)
    S._spot('customer', (-0.35, 0.8), 160)
    S._spot('customer2', (0.75, 0.85), 200)
    S._spot('door', (0.0, -0.6), 180)
    S._spot('shelf', (-1.2, 2.65), 160)
    return S


def office(time='day', seed=0):
    """A small office (4.6 x 4.4 m): a metal desk with a monitor, files and a chair behind it, a visitor chair, steel
    shelves of files, window, water bottle, notice board, tube light. Seats: desk (behind the desk), visitor.
    Standing spots: door, centre, window, shelf, front_l, front_r."""
    _reset(); rs = random.Random(seed)
    W, D, H = 4.6, 4.4, 2.9
    _shell(W, D, H, _wall('o', (0.93, 0.94, 0.95)), _m('ofloor', 'large_grey_tiles', 1.2),
           time, seed, back_win=(1.2, 1.4), door_left=1.0, ceiling_col=(0.95, 0.95, 0.95))
    S = Set('office', (-W / 2 + 0.3, -1.6, W / 2 - 0.3, D - 0.3), time=time)
    prop('metal_office_desk', (0.0, D - 1.3, 0), 180, height=0.78)
    top = S._top(0.0, D - 1.3)
    _b('monitor', (-0.45, D - 1.15, top + 0.3), (0.55, 0.04, 0.34), _paint('tvblack', (0.02, 0.02, 0.02), 0.3))
    _b('monitor_scr', (-0.45, D - 1.172, top + 0.3), (0.5, 0.005, 0.29), _glow('scr', (0.55, 0.65, 0.8), 0.8), bevel=0)
    _b('monitor_neck', (-0.45, D - 1.13, top + 0.08), (0.05, 0.04, 0.14), _paint('tvblack', (0.02, 0.02, 0.02), 0.3))
    _b('monitor_base', (-0.45, D - 1.13, top + 0.008), (0.22, 0.16, 0.016), _paint('tvblack', (0.02, 0.02, 0.02), 0.3))
    _b('keyboard', (-0.4, D - 1.45, top + 0.012), (0.42, 0.14, 0.024), _paint('kb', (0.15, 0.15, 0.16), 0.5))
    for i in range(3):
        _b(f'file{i}', (0.78, D - 1.0, top + 0.02 + i * 0.035), (0.3, 0.22, 0.034), _paint(f'file{i}', [(0.85, 0.7, 0.3), (0.3, 0.5, 0.75), (0.75, 0.3, 0.25)][i], 0.7))
    cyl('bottle', (0.15, D - 1.15, top + 0.13), 0.035, 0.26, _paint('bottle', (0.3, 0.5, 0.8), 0.15, 0.0), outline=0)
    prop('dining_chair_02', (0.0, D - 0.42, 0), 0, height=0.95)
    S._seat('desk', (0.0, D - 0.45), 0)
    prop('SchoolChair_01', (0.25, D - 2.4, 0), 180, height=0.9)
    S._seat('visitor', (0.25, D - 2.42), 180)
    prop('steel_frame_shelves_01', (-W / 2 + 0.3, D - 0.75, 0), 90, height=2.0)
    S._fill_shelf_y(-W / 2 + 0.3, D - 0.75 - 0.5, D - 0.75 + 0.5, 0.4, rs)
    _b('noticeboard', (W / 2 - 0.02, D * 0.4, 1.5), (0.03, 1.1, 0.75), _m('cork', 'brown_planks_03', 0.5, (0.8, 0.6, 0.4)))
    for i in range(5):
        _b(f'note{i}', (W / 2 - 0.04, D * 0.4 - 0.4 + i * 0.2, 1.4 + (i % 2) * 0.25), (0.005, 0.15, 0.2),
           _paint(f'note{i % 3}', [(0.95, 0.95, 0.9), (0.95, 0.9, 0.5), (0.7, 0.85, 0.95)][i % 3], 0.8), bevel=0)
    prop('potted_plant_02', (W / 2 - 0.45, D - 0.45, 0), 0, height=0.85)
    prop('metal_trash_can', (0.9, D - 0.7, 0), 0, height=0.4)
    S._spot('door', (-W / 2 + 0.6, 1.0), 60)
    S._spot('centre', (-0.6, 1.7), 15)
    S._spot('window', (1.3, D - 0.8), 210)
    S._spot('shelf', (-W / 2 + 0.95, D - 0.9), 250)
    S._spot('front_l', (-0.9, 1.3), 15)
    S._spot('front_r', (1.1, 1.3), -20)
    return S


def street(time='evening', seed=0):
    """A Mumbai street (the benchmark-approved proof scene): apartment blocks with shops, footpath (0.2 m high), road,
    rickshaws, a tree, chairs, crates, bins, cables. Spots on the footpath: shop, pavement_l, pavement, pavement_r,
    chai_chair (seat), road (on the road surface, z 0). Cameras stay at street level."""
    _reset()
    sky(T[time])
    _city.street(-28, 28, 0.0, 10.0)
    building((-8.0, 0.0), floors=7, bays=5, color=['peach', 'cream', 'pink'][seed % 3], seed=1 + seed)
    building((8.4, 0.0), floors=6, bays=4, color='blue', seed=2 + seed)
    building((-22.6, 0.0), floors=8, bays=4, color='cream', seed=3 + seed)
    building((21.6, 0.0), floors=5, bays=3, color='pink', seed=4 + seed)
    rickshaw((-2.0, -4.6), face=180, name='rick1')
    rickshaw((4.5, -9.5), face=0, name='rick2')
    tree((14.5, -2.0), 6.5, 1)
    for i, (x, r) in enumerate(((0.8, 20), (1.5, -15), (5.9, 160))):
        prop('plastic_monobloc_chair_01', (x, -2.2, 0.2), r, height=0.82)
    prop('wooden_crate_01', (-4.5, -0.7, 0.2), 10, height=0.45)
    prop('wooden_crate_02', (-4.3, -0.7, 0.65), -5, height=0.4)
    prop('utility_box_01', (7.6, -0.5, 0.2), 0, height=1.3)
    prop('metal_trash_can', (-6.2, -2.5, 0.2), 0, height=0.9)
    prop('potted_plant_01', (-1.8, -0.6, 0.2), 0, height=0.9)
    S = Set('street', (-12, -14, 12, -0.6), floor_z=0.2, time=time)
    S._seat('chai_chair', (0.8, -2.2), 20)
    S._spot('shop', (-3.3, -0.9), 0)
    S._spot('pavement_l', (-4.0, -1.8), 90)
    S._spot('pavement', (-3.2, -1.6), 30)
    S._spot('pavement_r', (-1.3, -1.75), 290)
    S.spots['road'] = dict(xy=(0.5, -6.0), face=0, seat=None)
    if time != 'day':
        light('AREA', (0, -6, 4), 400, (1.0, 0.85, 0.7), 6, name='street_fill')
    return S


def terrace(time='evening', seed=0):
    """A building's flat roof: tiled floor, parapet walls, a water tank on a stand, a clothesline with washing, potted
    plants, a stair-room door, neighbouring buildings behind. Spots: parapet, centre, line, door, tank, front_l."""
    _reset(); rs = random.Random(seed)
    sky(T[time])
    tiles = _m('tiles', 'floor_tiles_06', 2.2)
    _b('terrace_slab', (0, 0, -0.1), (14, 14, 0.2), tiles, bevel=0)
    par = _m('parapet', 'painted_plaster_wall', 2.0, (0.82, 0.78, 0.72))
    _b('para_back', (0, 6.8, 0.45), (14, 0.3, 0.9), par, bevel=0)
    _b('para_left', (-6.8, 0, 0.45), (0.3, 14, 0.9), par, bevel=0)
    _b('para_right', (6.8, 0, 0.45), (0.3, 14, 0.9), par, bevel=0)
    _b('para_front', (0, -6.8, 0.45), (14, 0.3, 0.9), par, bevel=0)
    building((-12, 16), floors=5, bays=4, color='peach', seed=2 + seed, shops=False)
    building((8, 20), floors=7, bays=5, color='cream', seed=5 + seed, shops=False)
    building((-25, 4), floors=6, bays=4, color='blue', seed=7 + seed, shops=False, face=90)
    # water tank on a brick stand
    _b('tank_stand', (-4.8, 4.2, 0.3), (1.8, 1.8, 0.6), _m('brick', 'red_brick', 1.2))
    cyl('water_tank', (-4.8, 4.2, 1.4), 0.75, 1.6, _paint('tank', (0.1, 0.12, 0.13), 0.35), outline=0)
    cyl('tank_cap', (-4.8, 4.2, 2.26), 0.3, 0.12, _paint('tank', (0.1, 0.12, 0.13), 0.35), outline=0)
    # stair room with a door
    sw = _m('stairwall', 'cracked_concrete_wall', 1.8, (0.86, 0.82, 0.75))
    _b('stair_room', (3.5, 4.5, 1.3), (3.0, 2.6, 2.6), sw, bevel=0)
    _b('stair_roof', (3.5, 4.5, 2.65), (3.2, 2.8, 0.1), _paint('slab', (0.6, 0.6, 0.6), 0.9), bevel=0)
    _b('stair_door', (3.5, 3.19, 1.05), (0.95, 0.04, 2.05), _m('doorleaf', 'wood_cabinet_worn_long', 1.2, (0.4, 0.6, 0.45)))
    # clothesline between two posts
    post = _paint('post', (0.25, 0.25, 0.28), 0.4, 0.8)
    cyl('post1', (-3.0, 1.0, 0.9), 0.03, 1.8, post, outline=0)
    cyl('post2', (-3.0, -3.0, 0.9), 0.03, 1.8, post, outline=0)
    wire('line', [(-3.0, 1.0, 1.75), (-3.0, -3.0, 1.75)], 0.004, mat('cord', (0.8, 0.8, 0.85)))
    for i, (yy, k) in enumerate(((0.3, 'towel'), (-0.6, 'shirt'), (-1.6, 'saree'), (-2.4, 'pants'))):
        cloth(f'wash{i}', (-3.0, yy, 1.75), 0.6, 0.9, fabric(f'wash{i}', rs.choice(CLOTH)), kind=k, seed=i, face=90)
    for i, (x, y, h) in enumerate(((5.8, -5.8, 0.8), (-5.8, -5.8, 0.6), (5.8, 1.0, 0.7))):
        prop(['potted_plant_01', 'potted_plant_02', 'potted_plant_01'][i], (x, y, 0), 0, height=h)
    prop('plastic_monobloc_chair_01', (1.2, 2.0, 0), 200, height=0.85)
    S = Set('terrace', (-6.3, -6.3, 6.3, 6.3), time=time)
    S._seat('chair', (1.2, 2.0), 200)
    S._spot('parapet', (0.0, 6.1), 180)
    S._spot('centre', (0.0, 1.0), 0)
    S._spot('line', (-2.2, -0.8), 270)
    S._spot('door', (3.5, 2.6), 0)
    S._spot('tank', (-4.0, 2.8), 40)
    S._spot('front_l', (-1.0, -2.0), 10)
    return S


SETS = {'living_room': living_room, 'bedroom': bedroom, 'kitchen': kitchen, 'shop': shop, 'office': office,
        'street': street, 'terrace': terrace}
