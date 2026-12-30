# Channel notes for the nightly writer

Read by `writer/write.py` every night. Edit this file to steer what gets written.

## Their rules (picked by them on Dec 22, 2026; these win over anything below)
- Style: real 3D people (MakeHuman characters, `people.py`) for modern city stories. Cartoon 3D when a story
  needs Indian clothes (kurta, saree, dhoti), since the real 3D kit has western casual clothes only.
- Cast used most: the young man and the man in his 40s.
- Voice: Kore by default, with a different voice per kind of story (see the voice table in write.py).
- Story kinds (3 a night, rotate): "Kya hoga agar...", room makeover, roommates or family mini-drama,
  horror kissa, underdog or prodigy story, true story. No riddles in the nightly rotation unless they ask.
- Tone: a mix. A curious or serious story that ends on a funny line.
- Share endings: a sarcastic twist ("ये रील उनको भेजिए जो हाइट में बहुत लंबे हैं।", aimed at the opposite of who it's
  really about) or a friend with a small habit ("उस दोस्त को भेजिए जो 3D चश्मा घर ले जाता है।").
- Comment question: pick a side ("आप होते तो क्या करते, A या B?").
- Follow ask: the Part 2 hook ("Part 2 के लिए follow कीजिए") at the end, after the payoff, on an open thread.
  So write stories that can have a Part 2. Mid-story at about 70% use a re-hook ("asli twist abhi baaki hai"), not the follow ask.
- First second: the question on screen, and the voice speaking it from frame 1 (the lift riddle lost 49% of
  viewers in its first 3 seconds).
- Length: 60 to 75 seconds (their pick on Dec 23, replacing 90 s to 2 min, to compare with longer reels).
- Language: Hindi voice (Devanagari), Hinglish captions.
- Never: politics, religion and gods, blood and violence, death and suicide, real crimes, children in danger,
  brands and celebrities.
- True stories are allowed, with every fact checked on 2 good sources.
- Posting: preview 8:15 AM, posts 2, 4 and 6 PM India time.

## Keep them watching (their note, Dec 23: "hook within 3 seconds, and again at 10, 20, 30%")
The WiFi password reel (Dec 23) was called "very boring": it opened on a man's back at a wall, spent 20 s on
setup ("Rohan is 24, his day runs on his phone"), and had one quiet idea stretched over 2 minutes. Never again.
- Seconds 0-3: open on the most surprising or tense moment of the story (a cold open of the climax image or
  the strangest fact), a face or a moving person in frame from frame 1, the question on screen and spoken from
  frame 1. Never a static wall, a back view or a slow establishing shot.
- Something new every 6-10 seconds: a reveal, a twist, a raised stake or a funny reversal. Every phrase must
  add new information; cut mood lines and character introductions ("X is 24 and ...").
- Checkpoints: by 10% the conflict and what's at stake are clear; by 20% the first surprise; by 30% a first
  payoff (answer part of the question); about 50% a reversal (what we believed turns out wrong); about 70% a
  spoken re-hook ("asli twist abhi baaki hai") then the big payoff; end on an open thread for Part 2.
- Stories need a clear goal, an obstacle and someone to root for. What works in India right now (Dec 2026):
  one big reversal (Sheru Bhai shorts: a rival bids, he answers bigger), soap-opera intensity and emotion with
  a recurring lead (Bandar Apna Dost), micro-drama hooks: secret identity, revenge or comeback, betrayal,
  inheritance, the underdog proving everyone wrong. Gentle "aww" stories with no conflict lose people.
- Cuts every 3-5 seconds: shots of 2-5 s, mixing close-ups of faces and hands with wide shots; the camera
  always moves a little (push-in, pan, orbit).

## Faces (Dec 24)
Our 3D people's faces can't change expression. Show feelings with the body, hands, props, light and camera:
hands to the head, a phone dropping, sitting down slowly, a back in silhouette, a push-in on a prop. Never hold
a face close-up on a line about a feeling. Wide and medium shots of faces are fine.

## Animation quality (their notes, Dec 22)
- Walking must look natural: heel lands first, body rises and falls a little, hips and shoulders turn,
  arms swing opposite to the legs, no sliding feet.
- Arms and legs must be in natural positions: hands relaxed or holding something, elbows slightly bent,
  never stiff, crossed through the body or bent the wrong way.
- More detail in every scene: props on shelves, wall texture, light from a real source (window, lamp, diya).
- Every action must make sense (an umbrella is closed indoors, doors open before someone walks through).

## Horror look (from the horror reel they sent on Dec 21)
- Two light palettes: warm amber diya or candle light for home and safety, cold moonlit blue for danger.
- Glowing yellow eyes are the tell that someone isn't human.
- Dust in the air, dark corners (vignette), deep blacks.
- Shots of 2 to 3 seconds: face close-ups, an extreme eye close-up, prop inserts, a top-down wide.
  Camera moves are slow push-ins, small head turns and blinks.
- Captions: 2 to 4 words at a time, the danger word in red.
- Fiction only, no gore. End on a cliffhanger and the Part 2 ask.

## What has worked
- Riddles (the "Daadi ki Paheli" style paheli) and true mysteries do best.
- Viewers leave at seconds 4 to 10 when the opening is weak: open on the question or the strangest fact,
  on screen and spoken from the first frame.
- A funny "send it to the friend who ..." ending gets shares (the reel ending "send it to the friend who takes
  the 3D glasses home" was a favourite). Keep it a small, harmless habit tied to the story.
- A real payoff. Top Sheru Bhai shorts are mostly 60 s or less (14 of the top 22, about 75% of their views).
- Not working: the 3D lift riddle (Dec 22) lost 49.7% of viewers in the first 3 s and kept them 10 s on average;
  the 1RK makeover (opened on a life moment, usable tips) lost 22.5% and kept them 47 s.

## Look rules from the Dec 25 review
- Shot 1 opens close: head and shoulders or a medium shot of the person saying or hearing the hook, and the camera
  moves (push-in) or cuts by 1.5 s. Captions and the share line are drawn by the pipeline (short and big); keep each
  phrase's "cap" a natural sentence and keep the end_card "note" under about 60 characters.
- Light every face from the front, even at night: call face_fill((x, y, face height)) for each speaking person in a
  dark shot. Don't dress a main character in black in a dark room.
- Any clock, watch or screen shows the time the story says at that moment.
- Dec 28: build people only through sets.py (S.stand/S.sit/S.walk/S.talk/S.idle/S.look/S.phone): those calls
  already keep arms out of the body, hands out of pockets, thighs on the cushion and heads facing forward.
- Safe motion only (Dec 25 review): standing: talk(), idle() with clip 'talk' or 'talk_b', or idle(arms='') for
  arms hanging still ('wait' puts the hands in the pockets and the fingers come through the shirt); sitting:
  sit() with clip 'wait', 'talk' or 'talk_b' only (never 'sit_relax' or 'sit_think': people fold over).
  reach() only to a point in front of the person, on that hand's side, at arm's length (about 0.4 to 0.7 m), never
  behind them, across their body or to their own face (people.py now skips such reaches). Keep people at least
  0.3 m from tables, benches and walls they don't touch. Don't use a hand-to-face gesture (moustache, chin):
  show pride or thinking with talk() and the camera instead.
  No close-ups of anyone in a kurta (kurta_pyjama) or salwar kameez: keep them in medium or wide shots, the collar
  shows skin up close. Hanging hands must not rest in front of the jeans in view: turn the person or frame higher.

## Latest viral study (Dec 24, many Hindi Shorts with lakhs to crores of views)
- Line 1 is the danger, the taunt or the odd act, spoken from frame 1; never a setup line. Slow openings stayed under 5K
  even with scary titles.
- Makeovers that won: people mock the place, each fix answers one taunt, something breaks around 70%, the mockers come
  back and can't recognise it except for one fixed landmark (a tree, a blue door). Deadline (party, storm) helps.
- "Kyun?" stories: one odd act by a clever person, the reason at about 40%, the plan works, then his own trick hits him
  back. Exact rupees and minutes make jokes land.
- Repeat a short line from the first quarter as the last line, with roles swapped.
- Horror: one rule in line 1, voices on a phone or intercom do the work (few body movements), a flip at 50%, show the
  scary thing only in part. Ideas now used up: lift/13th floor, last local train, "the one beside you isn't real".
- Leave the last 2-3 seconds of a joke to the picture (a face reaction, the finished room) with no words.
- Put the full payoff in Part 1: Part 2s get far fewer views.

## Facts
- "What if" science reels must be correct science, checked against a real science source. Never retell viral
  myths such as "if oxygen vanished for 5 seconds the sky turns black and concrete turns to dust".
- For true stories, say only what the sources say (for example "Mediterranean, like today's Greeks", not "from Greece").

## Voice
- Gemini voice Kore. Hindi words must be pronounced properly; write every spoken line in Devanagari.
- Keep `voice.style` short (a few English words). Long English style notes once got read aloud.

## Topics already made (do not repeat)
Burari case, roommates, 1RK room makeover, dabbawala ink, Mumbai 1BHK family makeover, a coin's journey,
helmet strap, aunty on the phone, Howrah paper, railway coach turned into a home, Fairy Queen engine,
chawl life, tandoor roti, dabbawala race, aakhri local (last train horror), doodh ka gilaas horror,
chaiwala kissa, Agar Suraj gayab ho jaye, Is aadmi ne niyam toda, Spotlight effect, the lift riddle (short man and the 7th floor button), oxygen gone for 5 seconds,
Roopkund skeleton lake, Papa ka WiFi password (Papa changes the WiFi password at 11 PM).
- Dec 29: anything that hangs on a wall (AC unit, clock, mirror, sign, TV) goes through S.mount(model, x, y, z), which
  sets its back flat on the nearest wall. A prop() placed in mid-air next to a wall fails the floating check.
- Dec 30: stage stories mostly seated or standing in one room per scene; at most two short S.walk moves per reel,
  framed close so legs stay out of view where possible. Every shot now passes through lib/armguard.py, which swings
  an arm out wherever a hand or forearm would sink into the torso, hips or a thigh.
