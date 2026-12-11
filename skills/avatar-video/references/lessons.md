# Lessons

Mistakes already paid for on real videos, and how the skill handles them now. Add new ones here when they apply to anyone; personal ones (a look, a voice setting) go in the user's profile notes.

## Voice and avatar

- **Every camera comes from the exact same audio file.** Check with `check_cam.sh`: speech starts at the same time and the long pauses fall at the same times. If they drift, the cuts show it.
- **A camera costs the same** in HeyGen's AI Studio and through the MCP. Rendering a scene and then generating it is one charge, not two.
- **Expressiveness:** without the calm motion prompts the avatar raises its eyebrows and widens its eyes. Use the A and B prompts in SKILL.md as they are.
- **Camera B turns to camera** unless the prompt says "Never turn to face the camera".
- **Outfits must match** between looks. Check the contact sheet.
- **Vertical clips need `fit "cover"`.** Without it HeyGen letterboxes a 16:9 look inside 9:16 and the clip is paid again.
- **The cover crop is the widest a 16:9 look gets in 9:16.** For a wider shot, use the letterboxed version over a blurred copy of itself (`references/shorts.md`).
- **Generate only where the avatar is on screen** when it's on screen a small part of the time: one clip per range with buffer, then one track per camera aligned to the voice.
- **HeyGen can sit 15 to 25 minutes on a clip.** Keep working with a stand-in still; cancelling is only `delete_video`.
- **Downloads** from HeyGen fail inside the sandbox.
- Fixing a sentence: regenerate only that block and splice it with `voice_edit.py replace`; it matches loudness and shifts every later timestamp.
- Voices outside HeyGen (`tts_voice.py`) keep HeyGen's timestamp format, so nothing downstream changes. Fish has no timestamps of its own; whisper times are mapped onto the script's words, and under 85 % matched means the take skipped or changed words: listen before cutting.
- A flat AI voice loses viewers in shorts: more pitch variation at the start of each block, and listen for statements that end going up.

## Graphics and B-roll

- The name card says just the name, no tagline.
- "Ask an AI" works best as a typing card (`ai_answer`), not a static card.
- A browser opening a search engine and typing the query sells "it searches" better than an abstract diagram (`browser_search`).
- Real page captures beat mockups. Capture with a tall headless Chrome window, then crop **from the top** with ffmpeg (`sips -c` crops from the centre and cuts the header).
- Cookie banners stick to the bottom of the window: cropping the bottom removes them.
- A URL or repo mentioned in the voice goes on a card too.
- Remove cards that repeat what is said without adding anything.
- Too many cards or cuts lose the viewer, above all in shorts: one idea per frame, longer holds, quick lists on one screen.
- A 16:9 slide letterboxed in a vertical video looks wrong: compose B-roll for the format.
- Typing: per-character spans hidden, shown with `tl.set`, caret blink with a finite repeat (never `repeat: -1`), key click every 2 characters.
- Straight quotes inside Python strings in gen.py break it; use typographic quotes in on-screen text.

## Sound

- A whoosh on chapter cards can sound like wind: a short chime works better for chapters and notifications.
- Music around 25 dB under the voice (volume 0.08 on a -20 LUFS bed with the voice at -16).

## Render

- `render --start X` alone fails (endSeconds undefined): always pass `--end` too.
- A draft of 3:30 at 25 fps takes 2 to 3 minutes; run it in the background.
- A render can fail with a capture timeout when the machine is busy; retry before changing the composition.
- Snapshot every new graphic at 2 or 3 times before rendering; it catches layout bugs in seconds.
- Run the HyperFrames CLI from inside `mockup/`: relative asset paths fail from anywhere else.
- Before the final render, `grep -c 'class="clip tag"' index.html` must be 0. A final render once came out with placeholder stills because gen.py was re-run with an old `VIDEO_UNTIL`.

## Delivery

- Burned-in captions mean no SRT to upload. A YouTube Short goes clean with the thumbnail apart; X gets the cover as the first 0.5 s (and any SRT shifted 0.5 s).
- The pinned comment is posted after publishing, not at upload.

## Reference analysis

- Cut detection at scene score 0.3 misses cuts between two cameras in the same set. 0.18 found 60 of 61 with 1 false cut on a test video: that is the default.
- Expressions and gestures come from 3 frames per shot: the overall tone is reliable, short gestures may be missed.
- When the screen and the transcript disagree on a number, flag it rather than pick one.
