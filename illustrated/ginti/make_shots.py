import json
FILM = ('still from a cinematic 2D animated horror film, painterly digital illustration with soft gradient shading, thin dark ink outlines, '
        'realistic adult proportions, brown Indian skin tones, dramatic low-key lighting, deep black shadows, moody teal and amber palette, '
        'volumetric haze, fine detail, vertical 9:16, no text, no letters, no watermark, no logo')
REF = ('character design for a cinematic 2D animated horror film, painterly digital illustration with soft gradient shading, thin dark ink outlines, '
       'realistic adult proportions, brown Indian skin tone, serious mood, plain dark grey background, soft light, no text')
KAB = 'the young man from image {n} (22, thin, short messy black hair, light stubble, faded maroon hoodie)'
PAP = 'the father from image {n} (48, heavy build, thick grey-streaked moustache, receding hair, brown shawl over a cream kurta)'
MAA = 'the mother from image {n} (45, round face, hair tied back, small red bindi, dark green saree with a grey shawl)'
DID = 'the elder sister from image {n} (26, long black braid over her shoulder, mustard yellow kurta, blue woollen shawl)'
DARK = ('pitch dark night, power cut, the only light is the orange glow of burning coals from below the frame lighting the face from underneath, '
        'and a thin cold blue moonlight rim on the hair and shoulders, heavy rain falling in the black courtyard behind, softly blurred')
S = 1.0
items = {}
def ref(k, p, seed, bg=None): items[k] = {'style': 'ref', 'size': [768, 768], 'seed': seed, 'prompt': p}
def shot(k, p, seed, refs=(), size=(896, 1584), **kw): items[k] = dict({'seed': seed, 'refs': list(refs), 'size': list(size), 'prompt': p}, **kw)
ref('kabir', 'head and shoulders portrait of a thin 22-year-old Indian man, short messy black hair, light stubble, tired dark eyes, faded maroon hoodie, front view, neutral face', 31)
ref('papa', 'head and shoulders portrait of a heavy 48-year-old Indian father, thick grey-streaked moustache, receding hair, tired eyes, brown shawl over a cream kurta, front view, stern face', 32)
ref('maa', 'head and shoulders portrait of a 45-year-old Indian mother, round face, black hair tied back in a bun, small red bindi, small gold earrings, dark green saree and a grey woollen shawl on her shoulders, front view, worried face', 33)
ref('didi', 'head and shoulders portrait of a 26-year-old Indian woman, long black braid over her shoulder, mustard yellow kurta, blue woollen shawl, front view, uneasy face', 34)
EXT = ('wide establishing shot from a narrow lane at night in heavy monsoon-like rain, an old two-storey small-town Indian house with an open iron gate in the centre, '
       'through the gate a small courtyard and a pillared verandah where four tiny people sit around a glowing coal brazier under one warm hanging bulb, '
       'warm light spilling out of barred windows, a glowing street lamp on a leaning pole on the left with a visible cone of light and rain, tangled black electric wires overhead, '
       'old houses with lit windows on both sides, wet stone road in the foreground full of puddles mirroring the amber lights, a parked old scooter on the right, stormy dark blue sky')
shot('ext_a', EXT, 41); shot('ext_b', EXT, 42)
VER = ('wide shot at night inside the pillared verandah of an old Indian house, four family members sit on low wooden stools in a circle around an iron coal brazier (angeethi) with glowing orange coals in the centre: '
       + PAP.format(n=1) + ' on the left, ' + MAA.format(n=2) + ' on the right, behind them ' + DID.format(n=3) + ' on the left side and ' + KAB.format(n=4) + ' on the right side, both facing us, '
       'one bare warm light bulb hangs from the ceiling on a long wire above them, a wide dark open archway behind them opens onto a black courtyard with heavy rain pouring down, water running off the roof edge, '
       'old cracked plaster walls, steel cups of chai on the floor')
for s, k in ((51, 'ver_a'), (52, 'ver_b')): shot(k, VER, s, ['papa', 'maa', 'didi', 'kabir'], ref_size=448)
def cu(k, who, p, seeds):
    for i, s in enumerate(seeds): shot(k + '_' + 'ab'[i], 'close-up, head and shoulders, ' + who + ', ' + p + ', ' + DARK, s, [k[3:]] , ref_size=640)
cu('cu_papa', PAP.format(n=1), 'sitting, face turned three-quarters to the right, stern and tense, eyes looking into the dark, mouth closed', (61, 62))
cu('cu_maa', MAA.format(n=1), 'sitting, face turned three-quarters to the left, anxious, pulling her shawl close with one hand, mouth closed', (63, 64))
cu('cu_didi', DID.format(n=1), 'sitting hunched, hugging her knees, frightened wide eyes looking to the side, mouth closed', (65, 66))
cu('cu_kabir', KAB.format(n=1), 'sitting, facing straight to the camera, frozen with fear, wide eyes staring forward, mouth closed, his head in the lower centre of the picture with a lot of empty black darkness above and behind his left shoulder', (67, 68))
TH = ('a terrifying ghostly figure emerging from pure black darkness, soaking wet long black hair hanging over a gaunt grey-blue dead face, sunken eye sockets, one milky white eye staring straight at the viewer between the wet strands, '
      'thin cracked lips stretched into a slow unnatural smile, water dripping from the chin, bony shoulders in a torn wet dark cloth, lit only by a cold blue flash from the side and a weak orange glow from below, plain pure black background, head and shoulders, '
      'realistic, disturbing, not cartoonish')
for s, k in ((71, 'thing_a'), (72, 'thing_b'), (73, 'thing_c')): shot(k, TH, s, size=(896, 1152))
HD = ('one long bony grey-blue dead hand with wet skin, long dirty cracked nails, reaching forward and down over an edge, fingers spread as if about to rest on a shoulder, water dripping, lit by a cold blue light from the side, plain pure black background, realistic, disturbing')
shot('hand_a', HD, 81, size=(896, 896)); shot('hand_b', HD, 82, size=(896, 896))

def edit(k, src, p, seed, size=(896, 1584), box=None, rs=None): items[k] = {'style': 'edit', 'size': list(size), 'ref_size': rs or max(size), 'seed': seed, 'refs': [src + ('@' + ','.join(map(str, box)) if box else '')], 'prompt': p}
SAME = 'the exact same picture from image 1, same camera, same drawing, every object and person in exactly the same place, nothing moved, only the light changed: '
edit('ext_dark', 'ext_b', SAME + 'total power cut at night, the street lamp is switched off, every window is completely dark and black, the hanging bulb is off, only the small orange fire in the brazier still glows on the people around it and on the wet stones near it, everything else is very dark with faint cold blue moonlight, rain', 5)
edit('ext_flash', 'ext_b', SAME + 'power cut at night, all lamps and windows are off and black, a huge lightning flash lights the whole scene with harsh cold white-blue light, bright wet walls and shining wet stones, hard black shadows, a white lightning bolt in the sky, the small orange fire still glows', 6)

items['ext_fam'] = {'style': 'edit', 'size': [1024, 768], 'ref_size': 1024, 'seed': 9, 'refs': ['ext_b@300,900,660,1170'], 'prompt': 'the same picture from image 1, same camera, same iron gates, same windows, same burning brazier, same wet stone floor, same painted style and light, but the people are replaced: exactly four adults and no children, sitting on low stools around the fire: on the left a heavy father with a moustache in a cream kurta and brown shawl and beside him a mother in a dark green saree with a grey shawl, on the right a thin young man in a maroon hoodie and beside him a young woman with a long black braid in a mustard yellow kurta and blue shawl'}
items['ext_fam2'] = dict(items['ext_fam'], seed=10)
SIL = 'full body of a very tall unnaturally thin ghostly figure standing completely still facing us, soaked long black hair hanging over the face, long thin arms hanging straight down past the knees, long bony fingers, torn wet dark cloth, bare feet, pure black silhouette with only a faint cold blue rim light, on a plain flat light grey background, head to toe visible, centred'
shot('fig_a', SIL, 91, size=(768, 1344)); shot('fig_b', SIL, 92, size=(768, 1344))

KEEP = 'the exact same picture from image 1, same face, same wet hair, same head position, same camera, same colours, same lines and same lighting, nothing changed except '
def face(k, src, box, p, seed): items[k] = {'style': 'edit', 'size': [768, 768], 'ref_size': 768, 'seed': seed, 'refs': [src + '@' + ','.join(map(str, box))], 'prompt': KEEP + p}
TB = (250, 300, 690, 740)
face('thing_grin', 'thing_b', TB, 'the mouth: the lips are stretched into an impossibly wide terrifying grin reaching almost to the ears, rows of long thin wet yellow teeth, deep creases in the cheeks, realistic and disturbing, not cartoonish', 21)
face('thing_jaw', 'thing_b', TB, 'the mouth: the jaw hangs open unnaturally far, a long black empty hole of a mouth with thin wet strands across it, realistic and disturbing, not cartoonish', 22)
# mouths and eyes for the four people round the fire
MB = (250, 320, 650, 720)
face('maa_o', 'cu_maa_a', MB, 'her mouth: the lips are open and rounded in the middle of saying "do", dark gap between the lips, scared', 101)
face('maa_e', 'cu_maa_a', MB, 'her eyes: opened much wider in fear, small pupils, eyes looking sideways to the right edge of the picture, lips slightly parted', 102)
PB = (280, 440, 700, 860)
face('papa_a', 'cu_papa_a', PB, 'his mouth: he is shouting a word, the mouth is wide open below the moustache, dark inside of the mouth, lower teeth just visible, the jaw is dropped lower', 111)
face('papa_m', 'cu_papa_a', PB, 'his mouth: the lips are slightly open below the moustache in the middle of a word, a small dark gap', 112)
KB = (245, 680, 665, 1100)
face('kab_a', 'cu_kabir_b', KB, 'his mouth: open in the middle of saying "chaar", dark gap and a hint of the upper teeth, jaw slightly dropped', 121)
face('kab_s', 'cu_kabir_b', KB, 'his eyes: both irises have moved all the way to the left corner of the eyes, he looks sideways to the left edge of the picture without turning his head, eyes very wide open in terror', 122)
face('kab_c', 'cu_kabir_b', KB, 'his eyes: both eyes are closed, eyelids down, a blink', 123)
DB = (250, 280, 670, 700)
face('did_i', 'cu_didi_a', DB, 'her mouth: the lips are open and stretched sideways in the middle of saying "teen", a small dark gap with the edges of the teeth, scared', 131)
face('did_c', 'cu_didi_a', DB, 'her eyes: both eyes are closed, eyelids down, a blink', 132)

json.dump({'size': [896, 1584], 'styles': {'shot': FILM, 'ref': REF, 'edit': ''}, 'items': items}, open('shots.json', 'w'), indent=1)
