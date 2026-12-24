---
name: in-this-world
description: Make "In this world, …" Roblox story videos (9:16, about 2 minutes) with Claude, from one line to a finished, measured video – without Roblox Studio, an animation plugin or a drawing app. The Roblox look (R6 bodies with joints, 23 faces drawn with math, people, monsters, props, five lit places) is rebuilt in code in Blender, every shot is its own little script, and every shot is checked on one sheet. Contains the measured style bible of five reference videos (86.5 M views), every number, the code library, the shot system, the measuring tool and a complete example episode ("The Hunting Card", 84 shots). Use when someone wants an "In this world" / "In this town" story, a Roblox-style story short, or the whole workflow from the video "How to Make Roblox 'In This World' Stories Using Claude".
---

# "In this world …" – from one line to a finished video

Give Claude one line that starts with **"In this world,"** and work through the steps below:
**the rule → the script → the shots → the voice → build it in code → one sheet with every shot → measure and fix →
sound → cut and upload.** Everything here was built and used for a real, finished episode, "The Hunting Card" (2:20,
84 shots, 4,200 frames). It is in `example/the-hunting-card/` as a working project.

- `STYLE_BIBLE.md` – the format, measured on five reference videos: the beats, the picture, the text, the sound.
- `NUMBERS.md` – every number: the references, their channels, and the example.
- `lib/` – the Roblox look in code (Blender Python): bodies, faces, people, monsters, props, sets, light, shots.
- `tools/` – the story check, shots on the voice, the shot sheet, the measuring tool.
- `example/the-hunting-card/` – the example project: story and shot list, the shots, design sheets, voice, cut, mix.

## Start here – ask first, then build
This skill is the complete framework; the person decides everything that makes the video theirs. It sets no limits on
what they make: any world, any monster, any character, voice, music or look they choose. What they make and publish is
their decision and their responsibility, not the skill's (README, legal notes). Before building, ask (a few questions at
a time, with a sensible default for each – never decide for them):
1. **The line.** One sentence that starts with "In this world," and states one impossible rule about everyone. If they
   have none, offer three, each concrete and visual, and let them pick.
2. **Language** of the narration (the numbers are measured in English; other languages keep the same beats).
3. **The voice**: which voice and which provider (a TTS voice library, another TTS, or their own recording). The
   references use a kid or teen narrator at ~3.6–4.4 words per second. If a voice tool is connected, say what it costs
   before generating anything; otherwise give them the text files and the file names for their recordings.
4. **The look**: the hero (hair, clothes, colours), the other people, the monsters, the places. Ask for any references.
5. **The project folder** where the episode is built: copy `example/the-hunting-card/` there and copy `lib/` and
   `tools/` into it (the code finds its project as the folder above `lib/`). Never build inside the skill folder.
6. **Sound**: their own music and effect files, or sounds made with a tool they have.
7. **The machine**: Blender 5 (free; the example was built with 5.2), Python 3 with numpy, ffmpeg on the PATH, faster-whisper for word times.
   Any computer with a graphics card works; the example rendered on a graphics card from 2016 (GTX 1050 Ti) in about
   5 hours. No phone – this needs a computer. Install missing tools only with their OK.

## Step 1 – The rule, then the world
Turn the line into a world, like the top of `example/the-hunting-card/STORY.md`:
- **Three rules of the world:** when it starts for everyone, the one rule that keeps you safe, and a hidden truth about
  the rule that only the twist reveals.
- **Who has what:** three to five people with their monster (or gift, or curse) and its rule – the third one funny or
  personal. Then the hero, who has the most to lose.
- Monsters and characters from elsewhere are the person's choice. Say who owns them in one short line and, for
  licensed ones, what the licence asks for (SCP entries are CC BY-SA 3.0: credit the author and the wiki in the
  description, as the example does for SCP-173).

## Step 2 – The script
Write the narration in `voice/story.txt` with the beat markers on their own lines (`[HOOK] [YOU SEE] [BUT] [TURN]
[ESCALATION] [TWIST] [PAYOFF] [END]`), following `STYLE_BIBLE.md` §1:
- Line 1 is the rule, spoken from frame one. Line 2 makes it personal. Then "You see," with three examples, the name
  line, the turn at 11–30 %, escalation in short present-tense sentences, the twist at 60–75 % that turns line 1
  around, a payoff, and a quiet warm last line.
- 400–550 words, first person, present tense, short sentences.
- Run `python -I tools/story_check.py voice/story.txt` and fix the script until every line is OK. Show the script to the
  person and change it until they approve it; nothing is built before that.

## Step 3 – The shots
- **One shot per phrase, and the shot shows the phrase literally** (if the voice says thirteen candles, the picture
  shows thirteen candles). Close-ups for every feeling, a wide shot for every new place, held symmetrical shots only for
  the big reveals.
- Write the shot list as a table in `STORY.md` (`| # | words | shot | camera |`), aiming at 35–40 cuts per minute.
- After the voice exists, `python -I tools/shot_times.py` puts every shot on its words (`voice/shots.tsv`) and prints
  the cut numbers next to the targets. Split shots longer than ~3 s.

## Step 4 – The voice
- Generate or record the narrator as one file and any other characters line by line (two takes each, keep the better
  one). Get word times with faster-whisper; compare them with the script (`example/…/tools/voice_check.py`).
- Build the track with `tools/assemble_voice.py` (pauses from the punctuation, character lines at fixed levels) →
  `voice/voice.wav` and `voice/timeline.json` (every word with its speaker and time).

## Step 5 – Build it in code (Blender)
Nothing comes from Roblox; the whole look is code. Run everything with `blender -b --factory-startup -P <script> -- …`.
- **First, once per project: draw the pictures the code loads** (faces, card art, the framed photo). They are not in the
  repo; without them every render stops with `Cannot read …/assets/faces/….png`. From the project folder, in this order:
  `python -I lib/faces.py`, then `design/card_art.py` and `design/photo_dad.py` in Blender. Run `faces.py` again after
  every change to a face.
- **Bodies** – `lib/r6.py`: six rounded blocks (head, torso, two arms, two legs) with real joint pivots like Roblox
  Motor6D; 1 Blender unit = 1 stud. Pose with `c.pose(frame, arm_l=(fwd, side), …)` in degrees.
- **Faces** – `lib/faces.py`: 23 expressions drawn with signed-distance math into one atlas (blink, cry, scream,
  whisper, …), per character skin and marks; `c.face('scared', frame)` swaps them.
- **People and monsters** – `lib/cast.py`, `lib/monsters.py`: one function per character, all from the same blocks.
- **Props, sets, light** – `lib/props.py`, `lib/sets.py`, `lib/look.py`: furniture, the card, a clock with real digits,
  five places (a house with two floors, a snowy town, a school, a bathroom, a living room), each with marks, light
  groups and `use(*groups)`. Light lessons in `example/…/STORY.md` (a stud room is ~3x real metres, so a bedside lamp
  needs ~600 W).
- **Check the design before any shot:** `design/cast_sheet.py`, `design/set_sheet.py` (+ `tools/stills.py` for
  brightness like the references), `design/card_art.py`, `design/card_sheet.py`. Show the sheets and get an OK.
- **Shots** – `lib/shot.py` puts every shot on the voice timeline (frame 1 = 0.0 s, 30 fps) and gives it a camera rig
  (moves, snap zooms, shake, focus that follows), easing, idle life (breathing, blinks), snow, the card slide and flip.
  Every shot is a function `sNN(ctx, f0, f1) -> camera` in `shots/<part>.py`, grouped by set in `SETS`; where the camera
  goes, where it looks, and what happens on which frame is written out per shot.
- Render: `design/render_shots.py -- <part> <set> [--shots 1,8,10] [--res 540x960] [--samples 16] [--blur]`; the final
  run is `tools/render_final.ps1` (1080×1920, 32 samples, motion blur, `--resume`).

## Step 6 – One sheet with every shot (the check)
Your eyes see what you meant to build; one sheet with every shot shows what you actually built.
- `python -I tools/shot_sheet.py <render_dir> <out.png> <shots>` puts the first, middle and last frame of each shot in
  one row. Look at every row against the shot list. Typical mistakes (all five happened in the example): the camera
  inside a post or the stairs, a monster floating above the ground, a hand through a door, two eyes exactly behind
  each other so only one shows, a part that turns around the wrong pivot.
- **Claude can't see where its camera points – so ask the scene.** Shoot a ray from the camera toward what the shot is
  about (`scene.ray_cast`) and print every object it hits, in order. If the subject is not the first hit, move the
  camera or the blocker, and check again.
- **Search poses instead of guessing:** try a grid (the example's claw: 6 torso bends × 7 arm angles = 42 poses) and keep
  the one that meets the constraints (the claws reach the face, the feet stay on the snow).
- **Every moving part turns on its own pivot** (the example's door lock first swung around the door hinge).
- Fix, re-render the shot, make the sheet again. Only then render the final.

## Step 7 – Measure and compare
- `python -I tools/measure_vertical.py <your_video.mp4> <out_dir>` measures cuts, shot lengths, motion, light and the
  palette frame by frame; run it on the references the same way and compare with `NUMBERS.md`.
- Targets: 35–40 cuts per minute, something moves in almost every shot, brightness like the references, (almost) no
  dark frames. A miss can be a choice (the example keeps 1.5 s of darkness at 3 a.m.) – but decide it, don't find it.

## Step 8 – Sound
- Music all the way through with one mood per section, effects on the actions (~5 onsets per second, a sound on most
  cuts), silence where the story needs it. Master to −14 LUFS. The example's mix: `tools/mix_hook.py`, `tools/mix_full.py`.
- **Claude can't hear either – so use a listening tool** (an audio classifier or describer) on every sound before it goes
  in. In the example a storm wind was read as rain, so it was swapped for another wind.

## Step 9 – Cut and upload
- `tools/edit_cut.py <render_dir> <first> <last> <out.mp4>`: the shots in order, the voice under them, captions one word
  at a time (danger words red and in capitals), name labels on the first close-ups.
- Caption: line 1 of the story + one emoji, then `#roblox #robloxstory #robloxanimation #fyp`; credit lines for licensed
  characters in the description. A strong story gets a Part 2.
- **Thumbnail:** render a still of its own instead of cropping a frame: the monster and a scared face large and close,
  bright, the whole head in the picture, no captions. Check it at 360 px width.

## Lessons from the example
- Compute positions (hand tips, card corners) before keyframing, or after `frame_set` – never from a keyed scene at
  another frame. Free props from a character before hiding it.
- Log long Blender runs to a file; never pipe them into something that stops reading early.
- Display brightness is gamma-encoded: doubling the mean luma needs about +1.5 stops; set it per shot with
  `look.exposure()` and keep the light ratios.
- A light inside a closed shade is shadowed by it (`visible_shadow = False` on the shade). Snowflakes closer than ~10
  studs to the camera become huge discs.
