# Ek bhai zyada, Part 1: sample 1 review (Dec 25, 2026, against auto/ANIMATION-BENCHMARK.md)

Watched the moving video frame by frame (2 frames a second through every shot), sound off, captions ignored.

| # | Point | Result |
| --- | --- | --- |
| 1 | Recognisable without captions | PASS: bunk-bed bedroom, dining corner, sofa, tin trunk, hospital card all read at a glance |
| 2 | Every set dressed | PASS: clock, calendar, fridge magnets, trophies, curtains, steel plates; nothing floats |
| 3 | People look their age and role; twins identical | PASS: twins match in face, curly hair and green hoodie in every shot; mother has grey hair and glasses; father grey moustache |
| 4 | Feelings shown | PASS: illustrated faces show shock, nerves, smiles; the twins' laugh in the sofa clip is bigger than "smiled" |
| 5 | Bodies move naturally | PARTLY: only 2 of 14 shots really move (twins lean and laugh on the sofa; Aman digs in the trunk and lifts a paper). The other 12 are pictures with a slow camera move, so they still look like moving pictures |
| 6 | Camera and light | PASS: new shot every 2 to 5 s, push-ins, moonlight flicker at night |
| 7 | Text readable | PASS |
| 8 | Story true to itself | PASS: left-hand clue shown (picture mirrored so he eats with his left hand), card text written on screen |

Clips: c09 (sofa) and c11 (trunk) used. c13 (mother walks in) rejected: her face turns younger and her glasses
and grey hair disappear within half a second. c14 lost its GitHub machine. c01, c03, c07 still rendering.
Weak spots: clip shots are softer than the pictures (made at 480x832 and enlarged); the trunk clip has a moment
where the lid looks doubled; colour shifts slightly when a clip starts.
Voice (Charon, free key): transcript matches the script word for word; Gemini's own listening notes call
"do tha" and "judwaan" a little choppy. Needs a human listen.

# Sample 2 review (Dec 25, 2026)

Changes after feedback on sample 1: the opening bunk shot moves for its whole 8 s (twins' heads rise and tilt,
mouths open; first 14 frames of clip c01b played forward and back, because faces change shape after that); the
hospital card text sits on the card's printed lines; mother redrawn at about 45 (black hair, one grey streak, no
glasses) in the breakfast and doorway shots; whisper shot (c07) and breakfast shot (c03) now move.

| # | Point | Result |
| --- | --- | --- |
| 1-4, 6-8 | as sample 1 | PASS; card text fixed; mother no longer looks like a grandmother |
| 5 | Bodies move naturally | PARTLY: 5 of 14 shots move (opening bunk, breakfast for 1 s, whisper, sofa, trunk). Waking face, left-hand eating, scared Aman, eyes shut, card, mother in doorway, twins with glass and the ending are still pictures with a camera move |

Weak spots: the opening loop is a short back-and-forth, so the bobbing repeats about every 1.2 s; clip faces are
rounder and softer than the pictures; breakfast clip only gives 1 s before the twins start to overlap; mother may
now look young next to a grey-haired father (55). c01 at 49 frames still rendering; swap in if it holds faces longer.
Free GitHub machines: c01 lost 3 runs (two 6-hour timeouts, one dropped machine), c07 one timeout.

# Sample 3 (Dec 25, 2026): AI clips dropped

Close checks at 4 frames a second showed every AI clip changes faces: opening (eyebrows go solid black, specks,
twins stop matching), breakfast (faces melt, papa and food change), whisper (face blurs after frame 12), sofa (arm
turns into a green blob), trunk (lid doubles, papers jump). All rejected. Instead the clean pictures are moved in
place (puppet.py + puppet.json): a part of the picture bends a few pixels or turns a few degrees and fades out at
its edge, eyelids are drawn in the face's own skin colour, mouths open with the narration's loudness.
Moving now: opening (both heads rise, tilt, blink, mouths talk on "uth bhaiya, naashta thanda ho raha hai"),
breakfast (mummy lowers the plate and tilts her head, twins bob and chew, papa's newspaper shakes, all blink),
whisper (he leans toward the ear, lips move on "tujhe dikhta hai na", sleeper breathes), sofa (twins lean in and
tilt their heads at the same moment, blink together), trunk (head turns, hand lifts the papers).
Checked at 4 frames a second, close up: faces identical frame to frame, twins match. Movement is small (a few
degrees), so it reads as alive rather than as full animation. Still pictures with only a camera move: s02, s04x,
s05, s08, s10, s12, s13, s14, s15.

# Sample 4 (Dec 25, 2026): every shot moves

Opening rebuilt as a reveal: close on one brother while "Subah aankh khuli, toh mera chhota bhai" plays, then on
"do" (2.97 s) the camera swings right and the second brother pops up, then pulls back to both by 4.4 s; they blink
and talk together on "uth bhaiya". Empty-rail start not done: there is no clean wall behind the second twin to
show before he appears, and a painted one would show seams. Breakfast plate now moves further toward the table;
roti goes away from and back to the mouth in his left hand. One action added to each other shot: waking (head
lifts off the pillow), left-hand eating (bite, chew, blink), scared Aman (hand at mouth shakes, head turns, blinks),
eyes shut (face trembles, brows twitch), Aman sitting (turns his head, breathes, blinks), card (hands tremble),
mummy in doorway (head tilts, blinks, lips move on her line), twins with glass (heads turn to each other and back,
glass lifts, blink together), ending (hands shake with the card, head pulls back, one blink).
Eyelids redrawn: soft edge, colour from the skin around the eye, kept off the wall behind a face's edge. Waking
shot and mummy's breakfast blinks removed (eyes too slanted / at the face edge to cover cleanly).
Checked at 4 frames a second close up on every face: no shape changes, twins match. Weak spots: movements are
small, the left-twin close-up at the start is softer (picture enlarged about 3x), mouths are simple drawn shapes.
