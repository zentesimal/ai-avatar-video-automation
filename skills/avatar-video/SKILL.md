---
name: avatar-video
description: Makes a talking-avatar video end to end for anyone, with or without a reference video. Asks where it will be published (YouTube, Shorts/Reels/TikTok, X, LinkedIn…) and whether there is already a thumbnail to build it around, optionally analyses a reference video (copy its format or use it as a reference), helps the user write their own script in the style they choose, gets a voice (recorded by the user, or HeyGen, ElevenLabs or Fish Audio) with word timestamps, builds the whole HyperFrames edit from those timestamps with placeholder cameras before any avatar is paid for (cut list, cards, captions, B-roll, sound map), then generates only the avatar the edit needs (HeyGen, one or more cameras), renders, and ends with a version for each destination (upload pack and thumbnails, vertical shorts cut from a long video or planned as a short from the start, X cut). Keeps the user's own avatar ids, voice, brand and rules in a private profile set up on the first run. Use when asked to "make a video", "make a video like this one", "analyse this reference video", "new YouTube video", "avatar video", "make a short", "a short from scratch", "make shorts from the video", "edit the avatar video", "add B-roll", "timed script", "render the video", "subtitles", "srt", "use my ElevenLabs voice", "Fish Audio voice", "version for X", "YouTube upload pack", or for any step of that pipeline (voice, cameras, mockup, B-roll, sound, render).
---

# Avatar video

A video with the user's AI avatar (HeyGen), with brand graphics, B-roll and a sound map, all timed from the voice. Any length and format: a 3 minute YouTube video, a 40 s short, or both. One `gen.py` per video, built on `scripts/hfvideo.py`, generates the whole edit, so changes take minutes and every cut and card lands on a spoken word.

The user decides what the video says and how it looks. The skill brings the method: what to ask, in what order, what is free and what costs credits, and the checks that catch mistakes before they are paid for.

Read when needed:

- `references/DESIGN.md`: the default editing style (cuts, rhythm, cards, sound). The user can change any rule.
- `references/script-styles.md`: script styles to offer in step 1.
- `references/reference-analysis.md`: step 0, analysing a reference video.
- `references/shorts.md`: shorts, cut from a long video or planned as a short from the start.
- `references/lessons.md`: mistakes already paid for.
- `examples/`: a real long video's `gen.py` and its versions, to copy from when writing a new one.

## Requirements

- **Claude Code** with the **HyperFrames** plugin (renders HTML to video). `node`, `python3` and `ffmpeg` installed.
- **A HeyGen account** with an avatar of the user (or of someone who agreed), used through the **HeyGen MCP** or by hand in HeyGen's AI Studio. The user signs up and picks the plan; never sign up for them.
- Optional: an ElevenLabs or Fish Audio account for the voice, `faster-whisper` to time a recorded voice, `yt-dlp` to download a reference by URL.

## The profile (first run)

Everything personal lives in the **profile folder**, `<profile>`: `$AVATAR_VIDEO_PROFILE` if set, else `~/.avatar-video/profile/` (outside the skill, so updating or reinstalling the skill never touches it; an older `profile/` inside the skill folder is still read). It holds `<profile>/profile.yaml` (presenter name, language, avatar look ids per camera, voice ids, keys method, copy rules, defaults), `<profile>/brand.json` (colors and fonts the edit uses) and `<profile>/brands/` (other brands). It is private: never commit, share or publish it.

If `<profile>/profile.yaml` doesn't exist, set it up before anything else:

1. Copy `template/profile/` to `~/.avatar-video/profile/` (or the folder in `$AVATAR_VIDEO_PROFILE`).
2. Ask, a few at a time, and fill it in:
   - the name for the name card (or none) and the language of the videos;
   - whether they already have a HeyGen avatar. If so, list their looks (`list_avatar_looks`), show them, and ask which is each camera (A front, B three-quarter, more if they want). If not, the avatar is set up in step 9; leave the ids empty;
   - their voice: record it themselves, or an AI voice (HeyGen, ElevenLabs, Fish Audio) and its id;
   - their brand: colors and fonts, a website or logo to take them from, or the default;
   - rules for every text (words to avoid, punctuation, product names);
   - how API keys reach the scripts: environment or `.env`, or a secrets manager command to put before each run (`keys.run_prefix`). Never ask for a key in the chat and never write one.
3. Show the profile and save it. Later, whenever the user decides something that should hold for every video ("always", "never", a new look, a better voice setting), offer to add it to the profile.

## Rules that never change

- **Approval at every step.** Show the result of each step and wait for "ok" before the next one.
- **Never publish, upload or post** anywhere public. The user publishes, after seeing the final files and text.
- **Ask before spending credits** (HeyGen, ElevenLabs, Fish), saying what it is and how much.
- **The user writes the video.** Propose, draft and suggest, but the topic, the message, the script and the look are theirs. Never fill in their content with your own opinions or invented claims; ask.
- **The profile's copy rules** apply to every on-screen text, title and description.
- **Credit line:** unless the profile says `credit: false`, the last line of every description the skill writes (YouTube, Shorts, X, LinkedIn) is `Made with ai-avatar-video-automation (open source): https://github.com/zentesimal/ai-avatar-video-automation`. Only there: never on screen, never in the video. Tell the user once that `credit: false` removes it.
- **Copying a format never means copying content**: no one else's words, footage, music, logos, characters or brand. Flag third-party faces, logos or brands in any thumbnail or asset before it is used.
- **The script keeps one style from start to end**, the one chosen in step 1.
- **HeyGen downloads** fail inside the sandbox; run them with the sandbox off. Never bypass a network or DNS filter.
- Commit nothing unless the user asks; video files stay out of git.

## The steps

Start a folder: `scripts/new_video.sh <dir>` (creates `voices/`, `avatar/`, `mockup/` with fonts, effects and a starter `gen.py`). Write decisions in `<dir>/PLAN.md` as they are made.

### Start: two questions in one message

**1. Where will this video be published?** As many answers as they want (offer the profile's usual destinations first):

- **YouTube long video** (16:9): chapters, thumbnails for an A/B test, upload pack, end screen.
- **Shorts, Reels, TikTok** (9:16, up to 60 s works everywhere). Then ask which way (`references/shorts.md`): **cut from a long video** (route A) or **planned as a short from the start** (route B: its own hook and script, avatar only where it appears).
- **X** (the video with the thumbnail as the first frame, or a short clip).
- **LinkedIn** (16:9 or 4:5, subtitles burned in because it plays muted).
- **Instagram feed** (4:5), **website or landing page**, **a talk or a client deck**, or any other.

**2. Do you already have a thumbnail (or a cover for the shorts)?** If so, ask for the file and save it in `<dir>/material/thumbnail/` (1280x720 for YouTube, 1080x1920 for shorts). It inspires the whole video: the hook delivers what it promises in the first seconds and the close comes back to it. Read it and write in `PLAN.md` what it says and shows. If not, step 1 asks for the idea.

What the answers change:

- **Length and style:** only a short → 30 to 60 s, hook in the first 2 s, one idea, route B rules for every later step. Long plus clips → lines that stand alone, so clips can be cut later (mark them in `script.md`).
- **Framing:** with any vertical version, keep the person centred with room above the head and graphics away from the sides; only vertical → make the avatar 9:16 directly.
- **Captions:** platforms that autoplay muted (LinkedIn, X, Reels, Shorts) get burned-in subtitles.
- **Versions (step 13):** one output per destination.

### 0. Reference video (optional)

Ask: is there a video whose style they want (file or URL)? If so, **copy its format** (block by block, same rhythm, same kinds of shots, graphics and sound, with their own content) or **use it as a reference** (its rules and rhythm as guidance, their own structure)? Then build the baseline (full procedure in `references/reference-analysis.md`):

1. `python3 scripts/ref_analyze.py <file or URL> <dir>/reference` cuts it into shots and writes `shots.csv` (timing, level, what is said), `sheets/` (3 frames per shot) and the transcript. A URL is downloaded with yt-dlp: confirm with the user first.
2. `Read` every sheet and fill each shot's kind (A, B, SCREEN, GRAPHIC…), block, framing, expression, gesture, on-screen text and sound effect.
3. `ref_analyze.py stats <dir>/reference` prints the rhythm per kind of shot and per block, and writes `baseline.json`.
4. Write `reference/ANALYSIS.md`: structure, rhythm, rules, expressions, sound, how to replicate it. Get approval: the later steps follow this baseline and `CUTS.md` cites its rules.

No reference: skip to step 1 and use `references/DESIGN.md`.

### 1. Decisions (one message)

Ask what the user wants the video to do, in their words: **topic, the one message the viewer should leave with, who it's for, and what they should do after** (subscribe, visit a link, try something). Then: length (also when copying a reference: copying takes the style and block order, not the duration; scale each block by the reference's shares), **script style** (offer the ones in `references/script-styles.md` with an example line each, or one the user describes; with a reference, propose the style it uses), language, brand (from the profile), studio or look pair (from the profile), the thumbnail idea if they had none, and what real screens or footage exist for B-roll (a site, a product, a repo, recordings).

### 2. Script

Ask how they want to write it: **they write it** (you tidy it into lines and keep their words), **they give the points** (you draft, they edit), or **you draft from the decisions** and they rewrite what doesn't sound like them. Whatever the route, the words are approved by the user line by line. Keep it in the chosen style. The styles' structures are only a starting point; the user's own order wins.

Write `script.md` as a table `| # | Block | Text (what you say) | Cam | On screen (idea) |`, one row per spoken line, numbered from 0 (the edit reads the text from column 3, so keep that column order). Also write `script-voice.txt`: the same text, blocks separated by `[pause]`. Read the script out loud in your head: lines short enough to cut on, one idea per line, no line that only makes sense on screen. Get approval.

### 3. Voice

Ask every time, even if the profile has a default: **record it yourself or generate it with AI?** Say that recording it themselves usually gives the most natural audio (their own voice, real emphasis and pauses), then do what the user chooses. Every option ends in the same two files, `voice.wav` and `voice-timestamps.json` (one entry per word: `text`, `start_time`, `end_time`), so the later steps don't change.

**Recorded by the user:** they read `script-voice.txt` in a quiet room with no echo, phone or mic 30 to 50 cm away, a few seconds of silence at the start, no music. Mistakes are fine: they repeat the sentence and we cut it. Then `python3 scripts/tts_voice.py align <take> script-voice.txt .` (faster-whisper, free; `--align elevenlabs` if it's not installed). A warning under 85 % matched means words were skipped or changed: fix the script to what was said, or cut the take, then align again.

**Generated with AI** (voice ids from the profile; prefix commands with the profile's `keys.run_prefix` if it has one):

- **HeyGen:** `create_speech_without_player` with the profile's `heygen_voice_id`, `speed` from the profile (0.94 is a good start), the video's language, `withTimestamps true`. Download outside the sandbox.
- **ElevenLabs:** `python3 scripts/tts_voice.py elevenlabs script-voice.txt . --voice <voice id> [--model eleven_v4] [--speed 0.94]`. Word times come from the characters ElevenLabs returns. Its `[audio tags]` work in the script and are left out of the timestamps.
- **Fish Audio:** `python3 scripts/tts_voice.py fish script-voice.txt . --voice <reference id> [--model s1] [--align whisper|elevenlabs]`. Fish returns audio only, so the words are timed after.

Keys come from the environment or a `.env` (`ELEVENLABS_API_KEY`, `FISH_API_KEY`). `tts_voice.py voices elevenlabs|fish` lists voice ids. Cloning (`tts_voice.py clone <name> <samples...>`) is only for the user's own voice and only with their go-ahead for that run.

Let the user listen. Fixes without redoing everything:

- a longer pause: `scripts/voice_edit.py insert-silence voice.wav voice-timestamps.json --at <s> --dur <s>`
- a rewritten or re-intoned line: record or generate only that block, then `scripts/voice_edit.py replace ... --from --to --block --block-ts` (levels and timestamps follow).
  Then level it: `ffmpeg -i voice.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 mockup/assets/voice.wav`. The avatar lip-syncs to this same file.

### 4. Timed script

`scripts/timed_script.py script-voice.txt voice-timestamps.json script-timed.md`: every sentence with start, end and the gap before it (gaps over 0.6 s in bold). Useful to re-record with the same rhythm; after a new take, re-run the timestamps.

### Steps 5 to 8: the whole video before any avatar (no credits)

Everything free is done first: cameras as placeholders, every card, graphic, screenshot, B-roll and sound. Step 8 leaves a video finished except for the presenter, so the paid step (9) is made once, for an edit that's already approved.

### 5. Edit with placeholder cameras, cards and graphics

**Cameras:** ask how many and which (A front and B three-quarter by default; C wide and D close-up are optional; a short may use only A). Stills go in `mockup/assets/cams/cam-<x>.jpg`, in this order of preference:

- a frame of the look from an earlier avatar video;
- the image the user chose for that camera (cropped around the face to the video's format);
- otherwise `python3 scripts/placeholder_cams.py mockup/assets/cams --cams A,B[,C,D] --look light|dark` (headless Chrome, sandbox off): an illustrated person at a desk in a small studio, framed per camera, so the user sees the kind of shot, the side angle and the punch-ins before any avatar exists.
  Build with `VIDEO_UNTIL=0` so every shot uses the stills (tagged "placeholder").

**Brand:** `hfvideo` takes colors and fonts from `mockup/brand.json` if the video has one, else `<profile>/brand.json` (fonts as `assets/fonts/<name>.woff2`). **Words on the graphics** (Step 01, Subscribe, AI answer, Source) follow the video's language: `V.setup(..., lang="es")` (English and Spanish built in); for another language, or to change a word, add a `"labels"` object to the brand file (keys in `LABELS` in `hfvideo.py`).

**Music:** `assets/bgm/` (HeyGen catalog via `search_audio_sounds`, or the user's own licensed track), looped with crossfades to the voice length, about -20 LUFS.

**gen.py:**

- `V.setup(HERE, voice_ts, script_md, dur)` (`size=(1080, 1920)` for vertical); times: `T(line, "word", k)` word start, `E(...)` word end, `L0(line)` line start, `CUT(t)` = t - 0.1.
- `V.shots([...])` cut list (`cam`, `pip`, `chapter`, `full`), `V.punch([...])` 120 % zooms on A.
- Every card and graphic in time order (catalog below), then `V.build(...)`, which writes `index.html`, `compositions/` and `CUTS.md` (cut list, graphics map, sound map, each with why; with a baseline, the reference rule each follows).
  Run `python3 gen.py`, then `hyperframes check --json` and `snapshot --at t1,t2,...` on every new graphic. Show the stills and CUTS.md.

Agree the storyboard with the user block by block when the video is short or dense: one idea per frame, no stacked cards, enough time on each picture.

### 6. B-roll and screenshots

Real screens beat drawn ones. `scripts/site_capture.sh URL out.jpg [height] [keep]` for a page (tall window, cropped from the top to drop a cookie banner). Then `site_scroll`, `post_cite`, `browser_search`, `phone_notification`, `ai_answer` as needed, and recordings the user gives (`full` or `pip`). For a new B-roll idea, render just that range first (`render --start X --end Y`) and show it before adding it to the whole video.

### 7. Sound

In the library: a pop on every card (`pop-a`/`pop-b`), a chime on chapters and notifications, a key click every other typed character, music about 25 dB under the voice (volume 0.08) fading out at the end. Voice -16 LUFS; the final mix near -14 LUFS (check with `ffmpeg -af ebur128`). The pops are "Woodblock" by kwahmah_02 on Freesound (CC BY 3.0): credit it in the description, or swap them for the user's own effects.

### 8. Draft of the whole video

`VIDEO_UNTIL=0 render -f 25 -q draft -o renders/<name>-placeholder-vN.mp4` (in the background). The user watches it end to end: cuts, cards, B-roll, sound, timing. Every fix goes back to steps 5 to 7. Only when they approve it, move to the avatar.

### 9. Avatar (paid)

**Avatar setup (only if there is no avatar or no look for a camera yet).**

- **Account and consent:** the user creates the HeyGen account and does HeyGen's consent step (`create_avatar_consent`) themselves. The avatar must be their own likeness or someone who agreed.
- **One image per camera:** the same person, outfit and hair in all of them, the same set or a plain background, even light, at least 1080 px tall, no filters, mouth relaxed. A: front, looking into the lens, chest up. B: 30 to 45 degrees to one side, eyes slightly off-camera, a bit tighter. C: wide. D: face and shoulders. A phone on a tripod at eye level works; shoot them in one session.
- **Creating it:** with the user's go-ahead, upload the images (`create_asset_upload`) and make a photo avatar (`create_photo_avatar`) with one look per camera (`create_avatar_looks`), or the user does it in HeyGen. With video of themselves, a digital twin (`create_digital_twin`) moves more naturally. A missing angle can be made with `create_look_remix`, but it looks less like the person.
- **Save** the look ids per camera in `<profile>/profile.yaml` so the next video reuses them.

**Short test (optional).** One 15 to 20 s clip per camera from a slice of `voice.wav` with gestures and a pause (`ffmpeg -ss <s> -t 18 -i voice.wav test.wav`). It catches a wrong look, an over-expressive face, B turning to camera or hands out of frame before paying for more. Skip it when the looks and prompts were already used.

**Generate only what the edit shows.** From the approved cut list, list the ranges where each camera is on screen. Generate one clip per range (with 0.5 to 1 s of buffer on each side) instead of the whole voice per camera when that saves credits; generate the whole voice when the camera is on screen most of the time. Say the credits before generating.

- Same final `voice.wav` for every clip (sliced with `ffmpeg -ss -t` for ranges), 1080p, the profile's look per camera, the motion prompt below. Format: the video's own (16:9, or `aspectRatio "9:16"` with **`fit "cover"`** for vertical; without `fit` the 16:9 look comes letterboxed).
- **MCP:** `create_asset_upload` (PUT with `content-type` and `x-amz-server-side-encryption: AES256`, sandbox off), `complete_asset_upload`, then `create_video_from_avatar` with `audioAssetId`, the look and the motion prompt. Poll `get_video` in background sleeps; a clip can take 15 to 25 minutes on a busy day (meanwhile render a preview with the still). Cancelling is only `delete_video`: ask first.
- **By hand (AI Studio):** give the user the audio, the look and the prompt; they render and drop the file. Same credits.

Check each file with `scripts/check_cam.sh cam.mp4`: speech starts and long pauses must match the voice; look at the contact sheet (B never turns to camera, hands in frame, same outfit). Build `mockup/assets/cams/cam-<x>.mp4` as one track per camera aligned to the whole voice (each clip at its voice time, buffer trimmed, a still where there is no clip; change clip only at a shot cut) and re-run gen.py without `VIDEO_UNTIL`.

**Motion prompts** (calm by default; without them avatars raise eyebrows and widen their eyes):

- **A:** "Front-facing, looking straight into the camera the whole time, as in the look image. Friendly, engaged expression with a relaxed face. Natural, moderate open-hand gestures that follow the speech. No exaggerated eyebrow raises, wide eyes or frowns."
- **B:** "Keep a stable three-quarter view for the whole video, exactly as in the look image, eyes looking slightly off-camera. Never turn to face the camera. Calm, relaxed face; small, natural hand gestures. Keep the hands inside the frame."

### 10. Adjustments with the real avatar

Watch the cut with the real cameras and fix what only shows now: a gesture that lands early or late (move the cut or the card a few frames), a shot where the avatar looks off, a stretch that feels long (punch-in, card, B-roll or another camera), graphics covering the face or hands, a shot too close (see the wide-shot recipe in `references/shorts.md`). Show range renders of what changed.

### 11. Render

Draft: `render -f 25 -q draft -o renders/<name>-vN.mp4`. Range preview: `render --start X --end Y` (both flags). The final high-quality render only after the user approves a draft they watched. Before it, `grep -c 'class="clip tag"' index.html` must be 0 (no placeholders left).

### 12. Subtitles

Burned-in captions are part of the edit where the destination plays muted. For an SRT to upload: `scripts/make_srt.py script-voice.txt voice-timestamps.json renders/<name>-subtitulos.srt` (one line per cue, 42 characters at most, punctuation from the script, times from the voice). Skip it when the captions are already burned in and the user doesn't want a separate track.

### 13. Versions for each destination

One output per destination chosen at the start, each shown before the next. Worked examples in `examples/video-versions/`.

- **YouTube long:** `youtube/youtube.json` and `youtube.md` (3 title options, description with chapters from the chapter cards, tags, pinned comment, settings with `containsSyntheticMedia: true`), `chapters.txt`, 2 thumbnails for an A/B test, an end screen from the last 15 to 20 s.
- **Shorts, Reels, TikTok:** route A or B in `references/shorts.md`. YouTube gets the clean video with the thumbnail as a separate image.
- **X:** X has no custom thumbnail: the video with the thumbnail as the first 0.5 s (and any SRT shifted by the same 0.5 s); or a short clip.
- **LinkedIn, Instagram feed, website:** the same edit re-framed (4:5 or 16:9), subtitles burned in where it autoplays muted.
  Every pack says the pinned comment is posted **after** publishing. Never upload or post anything.

HyperFrames CLI: `node <hyperframes plugin>/skills/hyperframes/scripts/plugin-cli.mjs <check|snapshot|render|capture>` (or `npx hyperframes <command>`), run inside `mockup/`.

## Graphics catalog (`scripts/hfvideo.py`)

| Call                                                                                            | What it shows                                                 |
| ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| `name_card(start, name)`                                                                        | Lower third with the presenter's name (from the profile)      |
| `card(cid, start, end, label, title, sub)`                                                      | Brand card, top left                                          |
| `pill(cid, start, end, text, num)` / `pill_row`                                                 | Small numbered pill / row of pills                            |
| `listcard(cid, start, end, label, items, check)`                                                | List that fills as items are said                             |
| `captions(cid, line, first, last, hl)`                                                          | Word captions with a highlighted word                         |
| `chapter(cid, start, end, n, title, summary)`                                                   | Full-screen STEP 0N card, with chime                          |
| `ai_answer(cid, start, end, question, typed_end, source_at, source)`                            | Ask-AI card: question typed, answer citing a site             |
| `typing(cid, text, t0, t1, glob)` / `blink`                                                     | Typing effect with caret and key clicks                       |
| `prompt_box(cid, start, end, text)`                                                             | Prompt to copy                                                |
| `browser_search(cid, start, end, query, enter_at, tip, tip_at, hits)`                           | Browser: search engine opens, query typed, results            |
| `site_scroll(cid, start, end, image, url, tip, scroll)`                                         | Real page in a browser, scrolling down                        |
| `post_cite(cid, start, end, image, url, question_at, visits_at, switch_at, cited_at, ask, ...)` | Real post as a customer question, then an AI answer citing it |
| `phone_notification(cid, start, end, notif_at, items, ...)`                                     | Phone lock screen with a notification whose items light up    |
| `subscribe(cid, start, end)`                                                                    | Subscribe end card                                            |
| `add(cid, start, end, html, js, css, ...)` / `sfx(t, file, vol, why)`                           | Any custom scene or effect                                    |

Shot kinds: `cam` (full camera), `pip` (B-roll with the presenter in a window, bottom right), `chapter`, `full` (full-screen B-roll, no presenter; keep it short).

## Cutting rules (defaults from DESIGN.md)

Cut 0.1 s before a sentence (`CUT`), never the same camera twice in a row, a change every 5 to 7 s in long videos, the presenter never gone more than a few seconds, a graphic only when it adds something the voice doesn't, every element in CUTS.md with its reason.

## Costs

- **HeyGen:** voice is cheap (regenerate only the block that changes); each avatar clip is charged by length at the chosen resolution, the same in AI Studio and through the MCP. Read the price HeyGen shows and say it before generating; check the balance with `get_account_info` before and after.
- **ElevenLabs and Fish Audio** bill per character on the user's plan (a 3 minute script is about 3,000 to 3,500 characters; each retake of a block costs that block again). Say the count before generating.
