# Step 0: analysing a reference video

Optional. When the user has a video whose style they want, analyse it first and turn it into a **baseline**: the measured structure, rhythm, cutting rules, graphics, expressions and sound that the later steps follow. Worked example: `examples/reference-analysis-example.md` (a HeyGen tutorial used as the reference for a real video).

## Ask first (one message)

1. **Is there a reference video?** A file, or a URL. With no reference, skip to step 1 and use `references/DESIGN.md` as it is.
2. **Copy or reference?**
   - **Copy the format:** the new video follows the reference block by block. Same structure in the same order, each block about the same share of the length (the length itself is the user's choice, asked in step 1), the same cut rhythm per block, the same kinds of shots and graphics at the same moments, the same sound map. The script gets one line per beat of the reference, with our own content.
   - **Use as a reference:** take its rules (cutting, expressions, graphics, sound) and its rhythm numbers as guidance. The structure is ours, built for the topic.
3. **What to take from it**, if they only want part of it: structure, pacing, graphics, sound, presenter delivery.

What "copy" never covers: their words, footage, music, logos, characters or brand. We copy the format, not the content. If they ask for any of that, say so and use our own.

## Get the video

- A file the user gives: use it as is.
- A URL: confirm with the user before downloading (file name, source and size). Then `ref_analyze.py` downloads it with yt-dlp, with its subtitles when the platform has them.
- Keep the download in the video's `reference/` folder, outside git. Never upload it anywhere or use any of its frames in our video.

## 1. Measure (script, free)

```bash
python3 scripts/ref_analyze.py <file or URL> <video dir>/reference [--srt subs.srt]
```

It writes:

- `shots.csv`: one row per shot (start, end, length, audio level, what is said), with empty columns to fill by eye.
- `sheets/sheet-NN.jpg`: 3 frames per shot (at 15, 50 and 85 % of it), 8 shots per sheet, each labelled with its number, start and length.
- `transcript.srt` (from the platform's subtitles, `--srt`, or faster-whisper if it is installed) and `audio.txt` (loudness).

Cut detection uses ffmpeg's scene score at 0.18. On the HeyGen reference that found 60 of 61 real cuts with 1 false one. If a sheet shows two different shots in one row, lower `--scene` (0.12). If it splits one shot (a camera move, a flash), raise it. Re-run, then check the sheets again.

## 2. Look (Claude, from the sheets)

`Read` every sheet and fill these columns in `shots.csv`, one row per shot:

| Column                  | What goes in                                                                                                                                                                             |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `kind`                  | `A` (front), `B` (side or tighter), `SCREEN` (screen recording), `GRAPHIC` (full-screen card or animation), `CHAPTER`, `BROLL`, `PIP` (screen with the presenter in a window), `MONTAGE` |
| `block`                 | the section it belongs to (hook, problem, step 1…); the same name for every shot of a section                                                                                            |
| `framing`               | the framing and setting, in a few words                                                                                                                                                  |
| `expression`, `gesture` | the face and hands, and the word they go with                                                                                                                                            |
| `on_screen_text`        | cards, labels, numbers, checks, captions, and how they come in                                                                                                                           |
| `sound_effect`          | only when you heard or measured one (ding, whoosh, click)                                                                                                                                |

Fix the transcript where it's wrong (names, numbers): compare with what is on screen. When the screen and the voice disagree on a figure, flag it in the analysis instead of picking one.

## 3. Numbers

```bash
python3 scripts/ref_analyze.py stats <video dir>/reference
```

It prints:

- screen time and cut length per kind of shot;
- how often the same camera comes back twice in a row;
- each block with its share of the length and its average cut.

It also writes `baseline.json`, which the later steps read.

## 4. Write `reference/ANALYSIS.md`

Use the same sections as the worked example:

1. **Key fact:** anything that changes how to read it, for example "it's all made with an avatar".
2. **Structure:** the block table from `stats`, plus the shape in one sentence (hook, problem, 3 steps, proof, recap, call to action…).
3. **Rhythm:** the average cut per block, presenter time against screen time against graphics, how A and B share the time, the shortest and longest shots.
4. **Rules it follows:** each one with the shot that shows it, for example "one cut per idea", "A opens, B develops", "numbers come with fingers and a numbered card", "chapter cards 2 to 6 s".
5. **Expressions by kind of line:** a table of line type, then face and hand, then camera.
6. **Sound:**
   - music level under the voice and whether it ducks;
   - each kind of effect with its moments;
   - where the music drops.
     For a full measurement, separate voice and music first (Demucs, if the user wants the detail).
7. **How to replicate it** with our avatar and our tools: the rules in the order they're applied.
8. **To check:** anything heard or read with doubt.

Show the analysis and wait for the user's ok. This is the baseline.

## How the baseline feeds the later steps

| Step         | Copy the format                                                                                                                                          | Use as a reference                                      |
| ------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------- |
| 1. Decisions | the same kind of video and block order; the length is asked, each block keeps its share of it; propose the reference's script style                      | length, order and style free                            |
| 2. Script    | one row per beat of the reference, with its block and share of the length; same counting habits (in threes, numbered out loud)                           | the expressions table and the rules inform the delivery |
| 5. Edit      | `V.shots` follows each block's average cut and shot mix; the same graphic types at the same moments; the same number and kinds of cameras (placeholders) | the rhythm numbers are targets, not a template          |
| 6. B-roll    | the same kinds of screens at the same moments (screen recording, PIP, full screen)                                                                       | where it helps                                          |
| 7. Sound     | the same music level under the voice, the same effects on the same kinds of moments                                                                      | the same as a starting point                            |
| 9. Cameras   | framed like theirs (open front, tighter side)                                                                                                            | the same                                                |

Write in `CUTS.md` which reference rule each cut, graphic and effect follows, for example "B on the good news (ref. rule 2)".
