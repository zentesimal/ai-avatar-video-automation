# Shorts: two ways to make them

Ask which one before writing anything for a short:

| Route                                    | When                                                              | What it costs                                                      |
| ---------------------------------------- | ----------------------------------------------------------------- | ------------------------------------------------------------------ |
| **A. Cut from a long video**             | A long video exists (or is planned) with moments that stand alone | Nothing new: the long video's cameras and voice are reused         |
| **B. Planned as a short from the start** | The short is its own piece, with its own hook and script          | Its own voice, and avatar clips only where the avatar is on screen |

Both end in the same deliverables ("Delivery" at the end). What the short says is the user's call in both; the rules below are about how to make it work in a vertical feed.

## Route A: cut from a long video

1. Pick 2 to 4 moments of 30 to 60 s that stand alone (with shorts in mind from the start, the long script marks them in `script.md`). Show the picks with their first and last line and get approval.
2. Lay out each short at 1080x1920. The layout that worked: the long video's slides or B-roll on top, one camera below switching A/B on the long video's cuts, a fixed one-line banner saying what the video is about (for whoever lands mid-scroll), a big hook card the first 3 s, burned captions. Give the presenter room around the face in the lower half; too close looks cramped. Worked example: `examples/video-versions/shorts/make_shorts.py` (paths at the top to adapt).
3. An SRT per short if the user wants one (`make_srt_shorts.py`) and a cover inside the safe zone (`make_covers.py`).
4. Each pack points to the long video ("Full video:") once it's live.

## Route B: a short planned from the start

It follows the main steps of SKILL.md with these changes.

### Script (steps 1 and 2)

- 30 to 60 s (about 100 to 150 words at speed 0.94). One idea.
- **Hook in the first 2 s**, tied to the thumbnail or cover if there is one. A question to the viewer or the result first both work.
- **Value before method:** what the viewer gets, not every step of how it's done.
- The close tells the viewer what to do next, and where (for example where the link is). Ask the user whether to end on a statement or a question; a statement often lands better.
- `script.md` with what is on screen per line in "Cam" / "On screen": `Cam A`, `Cam B`, `B-roll`, `Split screen` (split: content on top, presenter below). The user chooses which lines show the avatar.

### Voice (step 3)

- A flat voice loses the scroll. With AI voices, more pitch variation and emphasis at the start of each block (HeyGen: raise `pitchVariance`, use exclamation marks on the openers) and listen again.
- Longer pauses where the tone changes, and none where two lines should run together.
- Statements that end going up sound like questions: regenerate only that line flatter and splice it (`voice_edit.py replace`).
- If it sounds too synthetic next to the avatar videos the user likes, compare both with an EQ and match the tone (low mids, presence, air) and add a very low room tone from a real recording. Save what worked in the profile's voice notes.

### Storyboard before building (step 5)

Agree it block by block with the user before writing gen.py:

- **One idea per frame.** Never stack several cards on one line; remove cards before adding them.
- **Slower than it feels.** Too many image changes make a short feel rushed. Give each picture time; when a line lists quick steps, show them together on one screen instead of cutting between them.
- **Made for 9:16.** B-roll full screen and composed vertically; a 16:9 slide letterboxed in a vertical frame looks wrong. Formats shown in their own shape (a vertical next to a horizontal), stacked rather than side by side.
- Smooth transitions between related B-roll lines; hard cuts between unrelated ones.
- Real things over drawings: real screens, the real product, a card with the real link when the voice mentions it.

### Avatar clips (step 9): only where the avatar is on screen

- One clip per line or run of lines where the avatar appears, from a slice of `voice.wav` with **0.5 to 1 s of buffer** before and after, so the cuts can still move.
- `aspectRatio "9:16"` with **`fit "cover"`**, 1080p, the profile's look and the motion prompt. Without `fit`, HeyGen letterboxes a 16:9 look inside the vertical frame.
- Front by default; a side angle only on the lines the user picks. Different looks or avatars can share the screen in a split hook.
- Build one track per camera aligned to the whole voice (each clip at its voice time, the buffer trimmed, a still in the gaps), so gen.py keeps `data-media-start` = shot start. Change clip only at a shot cut.
- **Wide shot across the width:** the cover crop of a 16:9 look is already the widest a vertical crop gets. To show the whole person across the width, generate that line without `fit` (letterboxed) and place the 16:9 band over a blurred, darkened copy of itself:
  ```
  ffmpeg -i letterbox.mp4 -filter_complex "[0:v]fps=25,crop=1080:600:0:660,scale=1080:608,setsar=1,split[a][b];[a]scale=3412:1920,crop=1080:1920,boxblur=30:2,eq=brightness=-0.25[bg];[bg][b]overlay=0:656,format=yuv420p" -an -c:v libx264 -crf 16 wide.mp4
  ```
  (Check where the band sits in the letterboxed file first: `crop=1080:600:0:660` and `overlay=0:656` are for a 1080x1920 file with the picture in the middle.) A still from that band also works for a small tile of the presenter that looked too close.

### Delivery

- Final render after the user approves a draft. With burned-in captions, no SRT is needed.
- **YouTube Shorts:** the clean render (no cover frames) plus the thumbnail as a separate image (1080x1920). YouTube Studio on a computer may not offer a custom thumbnail for Shorts; the mobile app does when uploading.
- **X:** no custom thumbnail, so a version with the cover as the first 0.5 s. With the user's thumbnail, offer two: one with their thumbnail and one with a cover made from a frame of the hook (big text inside the safe zone). An SRT for this version is shifted 0.5 s.
- Pack: `publish/youtube.json` (3 title options, description with the links and the credits (the pops' CC BY credit and the skill's credit line unless `credit: false`), tags, `containsSyntheticMedia: true`, pinned comment) and `publish/x.md`. The pinned comment is posted **after** publishing (write it, then the three dots, Pin), and soon, if the video says the link is in the comments.
- Flag third-party faces, logos and brands in the thumbnail before they publish.

Both routes: never upload or post; the user publishes.
