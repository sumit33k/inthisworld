# "The Hunting Card" – an example "In this world" Roblox story

The example episode of this skill (2:20, 84 shots). Format rules and numbers: `../../STYLE_BIBLE.md` and `../../NUMBERS.md`.
Narration: `voice/story.txt` (448 words, 2:20 spoken). Check: `python -I tools/story_check.py voice/story.txt` → all OK.

**Caption:** `In this world, a monster hunts you from your 13th birthday 🃏 #roblox #robloxstory #robloxhorror #fyp`
Credit line in the description: `SCP-173 by Moto42, SCP Wiki, CC BY-SA 3.0.`

## The world
- On your 13th birthday a **black card** slides under your door. It shows the monster that will hunt you for life.
- **Every monster has one rule.** If you keep it, the monster can never touch you.
- **Every monster was once a person who broke their rule.** Nobody says this out loud. Grandma hints at it, and the twist shows it.

| person | monster | rule | the joke / the image |
|---|---|---|---|
| Mia, best friend | SCP-173 | it only moves when you blink | she blinks one eye at a time |
| the neighbor | Bloody Mary | never look into a mirror at night | not a single mirror in his house |
| Grandma | Krampus | he only takes bad people | the nicest person in town, out of pure fear |
| Dad (six years ago) | Skinwalker | never answer when it calls with the voice of someone you love | it called with Leo's voice, he answered |
| Leo, 13 | Skinwalker | (same) | the same monster that took Dad |

## Characters (Roblox R6, blocky, flat faces with brows)
- **Leo (13):** messy brown hair, navy hoodie, grey joggers.
  - Faces: worried, scared, terrified, determined, crying-smile, sleepy.
  - Also **little Leo (7)** for the flashback, in green pajamas.
- **Dad:** **red cap** (the key prop, always the same red #c8242b), plaid flannel, short beard drawn on the face.
- **Mom:** dark ponytail, cream cardigan.
- **Little sister (6):** pigtails, yellow pajamas.
- **Grandma:** grey bun, round glasses, pink cardigan, knitting.
- **Mia (13):** purple bob, orange jacket, backpack.
- **The neighbor:** bald, moustache, bathrobe.

## Monsters (our own designs, Roblox-blocky)
- **Skinwalker:** 9 ft (≈ 1.8 Leo heights, 9.2 studs), gaunt bark-grey body, long thin arms with branch-like fingers, a blocky deer-skull head with antler stumps, faint white eye glints. **Dad's red cap** sits on the skull.
- **SCP-173:** a concrete figure built from blocks, rebar showing at the joints, a crude spray-painted face (red and green). It is our own design, not the original sculpture photo.
- **Krampus:** dark fur, curled horns, chains, a sack, long red tongue. Played funny, not scary.
- **Bloody Mary:** only a pale hand and a red smear at the edge of a covered mirror frame.

## The cards (recurring prop)
- Matte black, gold border, monster art in the middle, the name in red capitals, `RULE:` + the rule in white.
- Flip animation: 8 frames, overshoot. One card per monster.
- The Skinwalker card is the hero card.

## Sets
1. **Snowy little town at night:** street, warm windows, lamp posts, a wide establishing shot plus 3 front doors.
2. **Leo's house:**
   - bedroom on the 2nd floor (bed, frosty window, desk with Dad's photo, digital clock, door with a light gap)
   - hallway, stairs, entrance with the front door
   - sister's room, Mom's room
   - exterior: yard, porch, house front with the lit 2nd-floor window, edge of the pine woods, big moon
3. **School hallway:** lockers, for Mia and 173.
4. **The neighbor's bathroom:** an empty mirror frame, covered frames along the hall.
5. **Grandma's living room:** rocking chair, fireplace, window to the snowy street.
6. **Flashback, 6 years ago:** Dad's bedroom, same house. Desaturated blue grade, soft vignette.

Look (from the bible): night must stay readable. Mean luma ≈ 0.30 (itws is 0.31), no frame below 0.06. Blue moonlight, warm windows, cold rim light on the characters, snow in the air, soft depth of field. The camera moves in 3 of 4 shots.

## Voices
- **Narrator Leo:** young male voice, calm, close to the mic, breathless in the chase.
- **Imitations:** short lines in the voices of Mom, sister and Leo himself, slightly wrong. Pitch layered under them, a short dropout or crackle, a little too slow.
- **Dad**, only once and real: "You got so tall." Warm and quiet, with no processing.
- Any voice works: a TTS voice library, another TTS, or your own recordings (2 takes per line, keep the better one).
  One file per line; the narrator as one file for the whole story.
- **Voice track:** `tools/assemble_voice.py` → `voice/voice.wav|mp3` + `voice/timeline.json` (every word with speaker and
  time). Pauses come from the script's punctuation (aligned word by word): sentence 0.24 s, comma 0.14 s, beats longer
  (0.9 s silence before "Dad?"). Mom and the sister sound through the door; the imitations get a low shadow voice,
  run 6 % slow and have a dropout. Lines sit at fixed levels against the narrator. Tempo x1.08 → **2:20**.
  Checked: `tools/voice_check.py` (every word; whisper sometimes hears a word twice, so check by length before cutting).
- Measured against the references: tempo 3.8 w/s while talking (refs 3.7–4.5), sentence pauses 0.34 s (refs 0.22–0.42).
  The reference narrators speak higher (f0 155–190 Hz) and livelier (10–14 semitones) – pick a voice like that if you can.
- **Shots on the voice:** `tools/shot_times.py` → `voice/shots.tsv`: 84 shots, 36 cuts/min, median 1.55 s. Shots 39
  (Mom's line, 4.45 s) and 45 (the sister, 3.86 s) get split into two shots each.

## Sound
- **Music:** curious music box for the world, then a low drone and heartbeat from the knock on. It drops out completely at "Dad?", and soft piano comes in for the ending.
- **Effects from actions:** card slide and flip, three knocks (always three), phone buzz, roof scratches, power-down hum when the lights go out, wind and snow at the open door, footsteps on wooden stairs, branch creaks for every creature move, one deep hit when it appears.
- Busy like the bible (a pop or whoosh on most cuts), but **silence before "Dad?"**. Master to −14 LUFS.

## Text on screen
- One word at a time, white bold rounded sans, dark outline.
- In red capitals: **SCP-173, BLOODY MARY, KRAMPUS, SKINWALKER, RED CAP, DAD**.
- Name labels LEO and MIA on the first close-up.

## Shot list (84 shots ≈ 35 per minute; one shot per phrase, shown literally)

| # | words | shot | camera |
|---|---|---|---|
| 1 | In this world, | snowy town at night, warm windows | slow push-in |
| 2 | on your thirteenth birthday, | cake with 13 candles, a kid blows | close, drift |
| 3 | you find out which monster | black card slides under a door | floor level, track with the card |
| 4 | will hunt you forever. | card flips, red glow, eyes in the door gap | snap zoom |
| 5 | My name is Leo, | Leo on his bed, worried, label LEO | push-in |
| 6 | and yesterday, I got the one | the card in his hands | over shoulder |
| 7 | that took my dad. | photo: Dad in red cap with little Leo | push-in on the cap |
| 8 | You see, it comes on a black card under your door. | three doors in a row, a card slides under each | side dolly |
| 9 | Every monster has one rule. | card close, "RULE:" glows | tilt |
| 10 | Follow it, and it can never touch you. | claw stops at an invisible wall in front of a calm kid, sparks | orbit |
| 11 | My best friend Mia | Mia at her locker waves, label MIA | push-in |
| 12 | got SCP-173. | her card flips: SCP-173 | snap |
| 13 | It can only move when you blink, | hallway: the statue is suddenly closer on each cut | locked, jump cuts |
| 14 | so Mia learned to blink one eye at a time. | Mia blinks left eye, then right eye | close, bob |
| 15 | My neighbor got Bloody Mary, | the neighbor at his door holding the card | low angle |
| 16 | so there isn't a single mirror in his house. | he shaves blind at an empty frame, foam on his nose | drift |
| 17 | And my grandma got Krampus. | Grandma knitting; Krampus passes the window behind her | slow pan |
| 18 | He only takes bad people, | Krampus stuffs a burglar into his sack | follow |
| 19 | so now she's the nicest person in town. | Grandma hands out cookies, helps a man cross the street | arc |
| 20 | Out of pure fear. | her frozen smile, eye twitching; Krampus on a roof | push-in |
| 21 | But my dad got the Skinwalker. | dark card flips: SKINWALKER | snap, shake |
| 22 | Its rule: | rule text close | tilt |
| 23 | never answer when it calls you | dark pine woods, a tall shape between the trees | slow push |
| 24 | with the voice of someone you love. | a door at night, light under it, a soft voice | locked, breathing light |
| 25 | Six years ago, | flashback grade: little Leo asleep | drift |
| 26 | it called him with my voice. | Dad wakes up in bed, eyes open, listening | push-in |
| 27 | He answered, | Dad puts on the red cap, walks to the door | follow |
| 28 | and by morning, his bed was empty. | empty bed, morning light; Mom in the doorway | slow pull-out |
| 29 | Yesterday, my card slid under the door. | Leo's door, the card slides in | floor level |
| 30 | I turned it over. | Leo's hand turns it | close |
| 31 | Skinwalker. | card reveal; Leo's shocked face | snap zoom ×2 |
| 32 | Grandma just whispered, | Grandma holds Leo's hand | two-shot |
| 33 | "Monsters weren't always monsters." | Grandma's eyes; Krampus outside the window | slow push |
| 34 | That night, I lock my door, | hand turns the lock | close |
| 35 | pull the blanket over my head, | Leo under the blanket, phone glow | top-down drift |
| 36 | and wait. | dark room, the clock on the desk | wide, still breathing |
| 37 | At three o'clock exactly, | clock 2:59 → 3:00 | macro |
| 38 | someone knocks. | door from inside, three knocks, feet shadows in the gap | locked |
| 39 | "Leo, honey? It's Mom. Open the door." | door gap, the shadow shifts | slow push |
| 40 | I don't move, | Leo's eyes over the blanket | extreme close |
| 41 | and then my phone lights up with a text from Mom: | phone glow on his face | push |
| 42 | "Are you awake? Don't leave your room." | phone screen, text bubble | screen insert |
| 43 | She's in her room, | Mom in bed, typing, terrified | handheld drift |
| 44 | so who's at my door? | door gap: the shadow has long thin legs | push, shake |
| 45 | "Leo? I'm scared, let me in." | small knocks low on the door | low angle |
| 46 | Now it sounds like my little sister. | the sister asleep in her own bed | drift |
| 47 | Then the knocking moves, | Leo's head turns slowly | orbit |
| 48 | from my door to my window. | frosty window, a long finger knocks | push |
| 49 | And my room is on the second floor. | exterior: lit 2nd-floor window, a tall shape beside it | wide, slow crane |
| 50 | Something scratches across the roof, | ceiling, snow dust falls from cracks | shake |
| 51 | and the lights go out. | the night light dies, the room turns blue | locked |
| 52 | Then, from under my bed, | under the bed: darkness | floor level push |
| 53 | a voice whispers, "Leo." | two pale eye glints open | snap |
| 54 | It's my voice. | Leo's terrified face | fast push-in |
| 55 | I run down the hall | Leo runs, camera behind | follow, fast |
| 56 | and down the stairs. | Leo jumps the stairs | whip |
| 57 | The front door is wide open, | entrance, door open, moonlight | wide |
| 58 | and snow is blowing in. | snow swirls across the floor | low angle |
| 59 | And there, in the moonlight, | doorway frames the yard | slow push |
| 60 | it's standing. | the Skinwalker at the woods' edge, backlit by the moon | held, symmetric (3–4 s) |
| 61 | It's nine feet tall, | tilt up its long legs | low angle tilt |
| 62 | with arms like dead branches | arm and branch fingers | track |
| 63 | and a face like a deer skull. | skull face, faint eye glints | slow push |
| 64 | And on its head is a red cap. | the red cap, snow on it | macro |
| 65 | Dad's red cap, | match cut to the cap in the photo (shot 7) | match cut |
| 66 | the one he wore the night he disappeared. | flashback: Dad puts on the cap (shot 27) | flashback grade |
| 67 | Suddenly, I understand what Grandma meant. | Leo's face; Grandma's whisper echoes | push |
| 68 | Every monster was once a person who broke their rule. | 3 quick shots: Krampus wears a wedding ring, 173 has a faded name tag, a hair clip on the covered mirror | snap cuts |
| 69 | Dad answered, | flashback: Dad opens the door | flashback grade |
| 70 | and now he's the one knocking. | long finger knocks on the doorframe ×3 | close |
| 71 | It steps toward me, | huge footprint in the snow | low, track |
| 72 | and its claws reach for my face. | over Leo's shoulder: the claws come closer | slow push |
| 73 | If I answer, it can take me. | Leo's eyes, a tear | extreme close |
| 74 | I answer anyway. | Leo breathes in, determined | push |
| 75 | "Dad?" | wide: tiny Leo before the giant, music cut | held, silence |
| 76 | It stops with its claws an inch from my eyes. | claw tip, Leo's eye | macro |
| 77 | And for one second, the voice that comes out of it is really his. | the skull tilts; a warm glow, Dad's face faint inside | slow push |
| 78 | "You got so tall." | Leo crying and smiling | close |
| 79 | Then it turns around | the creature turns | orbit |
| 80 | and walks back into the woods. | it walks into the woods, the red cap last | wide, still |
| 81 | Every night at three, | clock 3:00 | macro |
| 82 | someone still knocks on my door. | the door, three knocks, light gap | locked |
| 83 | I never open it. | Leo in bed looks at the door, calm | drift |
| 84 | But I always say goodnight. | exterior: the creature sits in the snow under his window, the red cap, the moon | slow pull-out, hold |

## Build (Blender, all in code)
- **R6 bodies are built from code** (rounded boxes plus face decals), so no rig file is needed.
- The face rig handles blinks and expressions.
- Before the first render, once: `lib/faces.py`, `design/card_art.py`, `design/photo_dad.py` (they draw `assets/`).
- Every shot gets its own scene. 1080×1920, 30 fps.
- Measure the first render with `tools/measure_vertical.py` against the references, then fix.

### Shots
- `lib/shot.py` (timeline from `voice/shots.tsv`, camera rig with target/focus, moves, snap zoom, shake, idle and
  blinks, snow fall, card slide/flip, sparks, barrier, `reset()` between shots), shots per part in `shots/<part>.py`
  (`SETS = {set: (build, {shot: fn})}`), render with `design/render_shots.py -- <part> <set> [--shots] [--res]
  [--samples] [--blur]` → `render/<res>/sNN/`. Cut: `tools/edit_cut.py` (captions word by word, red danger words,
  name labels). Sound of the hook: `tools/mix_hook.py` (own music-box lullaby from earshot notes, effects on the
  frames, ducking, −14 LUFS). Check sheets: `tools/shot_sheet.py`.
- Hook (shots 1–10): 37.7 cuts/min, median shot 1.33 s, camera moves in 82 %, luma 0.32, no dark frame.
- Lessons: compute positions (hand tips, card corners) BEFORE keyframing or after `frame_set`, never from a keyed
  scene at another frame; free props from characters before hiding the characters; never pipe a long Blender run
  into `Select-Object -First` (it stops Blender) – log to a file; decorative lights without shadows (EEVEE pool).

### Sets, props, light
- Code: `lib/sets.py` (leo_house, town, school, bathroom, grandma_room; each returns a Set with `.marks`, `.lights`,
  `.parts`, `.use(*groups)`), `lib/props.py` (furniture, Clock with 7-segment digits, cake, fireplace, covered
  mirrors, the hunting `card()`), `lib/look.py` (patterns, frosted glass, one-way window glow, sky, mist, post,
  exposure, depth of field).
- Test frames: `design/set_sheet.py -- <set> [--res 270x480 --samples 8]`, then `tools/stills.py` (luma like the
  references). Cards: `design/card_art.py` (portraits from our own models) and `design/card_sheet.py`.
- Light lessons:
  - Rooms are in studs, about 3x real metres, so lamps need about 10x real wattage. Bedside lamp ~600 W,
    ceiling lamp ~1600 W, room fill area ~1200 W, moon sun 2.4.
  - Display luma is gamma-encoded: doubling the mean luma needs about +1.5 stops. Set the brightness per shot with
    `look.exposure()`. Do not change the light ratios for that.
  - A light inside a closed shade or lantern is shadowed by it. Set `visible_shadow = False` on the shade.
  - Grading: lift adds a colour to the blacks (`post(lift=...)`, ADD). Never use Lift/Gamma/Gain lift below white:
    it turns the frame black.
  - Snow flakes must stay at least 10 studs from the camera, otherwise they become huge discs.
