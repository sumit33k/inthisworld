# In This World – a Claude Skill

*Unofficial: a free community skill, not made by or connected to Roblox, Anthropic or any creator.*

Make **"In this world, …" Roblox story videos** with Claude: from one line to a finished, measured 9:16 video.
No Roblox Studio, no animation plugin, no drawing app – the Roblox look is rebuilt in code in Blender (free), every shot
is its own little script, and every shot is checked on one sheet before the final render.

Give it one line that starts with *"In this world,"* and it builds **the rule, then the script, then the shots.**

**Contents:** [How it works](#how-it-works) · [What's inside](#whats-inside) · [What you need](#what-you-need) ·
[Install](#install) · [Quick start](#quick-start) · [Render the example](#render-the-example) · [If something
fails](#if-something-fails) · [Your freedom](#your-freedom) · [Safety](#safety) · [Legal notes](#legal-notes)

## How it works

```mermaid
flowchart LR
  A["One line"] --> B["Rule"] --> C["Script"] --> D["Shot list"] --> E["Voice"] --> F["Build in Blender"]
  F --> G["One sheet with every shot"]
  G -->|mistakes| F
  G --> H["Final render"] --> I["Measure"] --> J["Sound, captions, cut"]
```

## What's inside

| | |
|---|---|
| `SKILL.md` | the whole workflow, step by step: rule → script → shots → voice → build → check → measure → sound → cut |
| `STYLE_BIBLE.md` | the format, measured on five reference videos (86.5 M views): the beats, the picture, the text, the sound |
| `NUMBERS.md` | every number from the study and from the example |
| `lib/` | the Roblox look in Blender Python: R6 bodies with joints (`r6.py`), 23 faces drawn with math (`faces.py`), people (`cast.py`), monsters (`monsters.py`), props (`props.py`), five lit places (`sets.py`), the look (`look.py`), the shot system (`shot.py`) |
| `tools/` | `story_check.py` (the script against the measured beats), `shot_times.py` (shots on the voice), `shot_sheet.py` (one sheet with every shot), `measure_vertical.py` (cuts, motion, light, palette, frame by frame) |
| `example/the-hunting-card/` | a complete example episode (2:20, 84 shots): story and shot list, all shot scripts, design sheets, voice assembly, cut and mix |

## What you need

- A computer (Windows, macOS or Linux) – any graphics card works; the example rendered on a GTX 1050 Ti in about 5 hours.
- [Blender](https://www.blender.org) 5 (free), Python 3 with `numpy`, [ffmpeg](https://ffmpeg.org) on the PATH,
  `faster-whisper` for word times.
- A voice: any text-to-speech service you like, or your own recording.
- Claude Code (or the Claude app with skills).

## Install

**The easy way (Claude Code):** open Claude Code and type

```
Install this skill: github.com/Boozymi/in-this-world-skill
```

**By hand, Windows (PowerShell):**

```powershell
git clone https://github.com/Boozymi/in-this-world-skill.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse -Force in-this-world-skill "$HOME\.claude\skills\in-this-world"
```

**By hand, macOS / Linux:**

```bash
mkdir -p ~/.claude/skills
git clone https://github.com/Boozymi/in-this-world-skill.git ~/.claude/skills/in-this-world
```

No git? Click **Code → Download ZIP**, unzip it, name the folder `in-this-world` and put it into `~/.claude/skills/`.
Then restart Claude Code.

### In the Claude app

1. Click **Code → Download ZIP**, unzip it, rename the folder to `in-this-world` and zip that folder again.
2. In the Claude app open **Customize → Skills → + Add → Upload skill** and pick the ZIP.
   (No Skills menu? Then your app or plan doesn't offer skills yet. Paste `SKILL.md` into the chat instead.)
3. The app helps you with the rule, the script and the shot list. Rendering needs Blender on your computer, so use Claude
   Code for that part.

## Quick start

Tell Claude:

```
In this world, every shadow belongs to someone who disappeared.
```

Claude asks a few questions (language, voice, look, project folder), then works through the steps in `SKILL.md` and shows
you the script, the cast and the places for approval before it renders anything.

## Render the example

Copy `example/the-hunting-card/` to a new folder and put `lib/` and the files of `tools/` into it (Claude does this for
you). Then, in that folder:

```
python -I lib/faces.py
blender -b --factory-startup -P design/card_art.py
blender -b --factory-startup -P design/photo_dad.py
blender -b --factory-startup -P design/render_shots.py -- part2 school --shots 11 --res 270x480 --samples 4
```

The first three lines draw the faces, the cards and the framed photo – once per project. The last one renders one shot as
a quick test into `render/270x480/s11/`.

- **Time:** all 84 shots at 1080×1920 with 32 samples and motion blur took about 5 hours on a GTX 1050 Ti (4,200 frames,
  about 4 seconds each).
- **Disk:** a finished frame is a PNG of about 2 MB, the whole film about 8 GB.
- **Test small first:** 270×480 with 4–16 samples shows every mistake. Render the full size at the end.
- **Interrupted?** Start it again with `--resume`; finished shots are skipped.

## If something fails

| message | what to do |
|---|---|
| `Cannot read '…/assets/faces/mia.png': No such file or directory` | the faces are not drawn yet: `python -I lib/faces.py` |
| `Cannot read '…/assets/cards/….png'` or `…/assets/photo_dad.png` | run `design/card_art.py` and `design/photo_dad.py` in Blender |
| `Shadow buffer full, may result in missing shadows` | too many lights at once: pass fewer light groups to `use(...)` |
| `shot N: "…" not found after token …` | the words in the shot list differ from the voice: correct that row in `STORY.md` |
| `blender` / `ffmpeg` is not recognized | not on the PATH: use the full path or add its folder to the PATH |

## The two rules behind everything

1. **Measure, don't guess.** The beats, the cuts per minute and the brightness come from the references; your film is
   measured with the same tool and compared.
2. **Check what you built, not what you meant.** One sheet with every shot (first, middle and last frame) shows the
   mistakes your eyes skip – and Claude asks the scene itself (a ray from the camera) what the camera really sees.

## Your freedom

- **The skill limits nothing.** It gives you the workflow and the groundwork. What you make with it is up to you: any
  world, monster, character, story, voice, music or look. Everything you do with it is your own decision and your own
  responsibility (see [legal notes](#legal-notes)).
- **Nothing from the reference videos is in this repo:** no videos, no frames, no audio, no titles, no quotes – only the
  numbers measured on them and the beats described in our own words.

## Safety

- Everything here is plain Python and PowerShell. Read it before you run it, or ask Claude to explain it.
- No accounts, no API keys. If you use a text-to-speech service for the voice, that is between you and that service.

## Legal notes

- **Your choice, your responsibility.** What you make with this skill is entirely up to you. We only share a workflow and
  the groundwork from our study. We don't decide, check or approve what you create, publish or earn with it, and we are
  not responsible for it. Nothing here is legal, financial or business advice.
- **Violations are yours alone.** If anything you make or publish with this skill violates someone's rights (copyright,
  trademarks, personality or voice rights), a platform's rules or any law, that is entirely your responsibility. The
  author is not liable for it, and any claim, strike, takedown, fine or cost that follows is yours to deal with.
- **No warranty, no liability.** This skill is free and provided "as is" under the [MIT license](LICENSE), without any
  warranty. The author is not liable for any damage, loss, cost, claim, strike, demonetisation or other consequence that
  comes from using it, from the videos you make with it, or from what Claude does while you use it.
- **You are responsible for what you make and publish:** the rights to every character, monster, story, voice, piece of
  music, sound and image in your video, the rules of the platforms you publish on, and the terms of every service you
  use. Licensed characters need what their licence asks for (SCP entries are CC BY-SA 3.0: credit the author and the
  SCP Wiki – the example credits *SCP-173 by Moto42*).
- **Studying other videos.** Whether you may download and analyse a video (the platform's terms, the law of your country)
  is your own responsibility.
- **No promises.** View counts and other numbers were measured on the dates given and change over time. Nothing here
  promises views, income or monetisation.
- **Not affiliated.** This project is not affiliated with, endorsed or sponsored by Roblox Corporation, any creator or
  channel, Anthropic, the Blender Foundation, TikTok or YouTube. "Roblox" is a trademark of Roblox
  Corporation and "Claude" a trademark of Anthropic; all other names and trademarks belong to their owners and are only
  named to describe and identify. Every character, set and prop here is our own design, built in code.
- **What the license covers.** The MIT license covers the code and texts in this repo, which were all made for this
  project. It gives no rights to anything of others that is named here.

## Author

Made by **Mr Boozy** with Claude.
The video: *How to Make Roblox "In This World" Stories Using Claude (Full Workflow)* on [Mr Boozy](https://www.youtube.com/@boozymi).

License: [MIT](LICENSE), provided "as is" without warranty. See [legal notes](#legal-notes).
