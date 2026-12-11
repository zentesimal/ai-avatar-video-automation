# Default editing style

How the edit looks and moves unless the user says otherwise. Colors and fonts are not here: they come from the brand file (`<profile>/brand.json`, or `mockup/brand.json` for one video), which wins on colors and type. This file wins on everything else, and the user can change any rule (save lasting changes in their profile).

Default format: 16:9, 1920x1080, 25 or 30 fps (29.97 if the avatar footage comes that way). For vertical, see "Formats".

## What it's for

Videos with a presenter (usually the user's HeyGen avatar) that explain something practical: a workflow, a tool, a lesson, a result. They should look edited by a person, not like a template: a good pace, text that helps follow what is said, and sound that underlines without being noticed.

## Footage and cameras

- **Two cameras by default:** **A** front and wider, **B** three-quarter and tighter. With an avatar they are two looks of the same avatar, same room, same light, same outfit. A short may use only A.
- **Framing with room for text:** medium shot with some distance, head in the central third and at most 30 % of the frame height, one side left free (at least 600 px at 1080p) for cards.
- A and B are generated from **the same audio**: lip sync matches, gestures don't.
- Real footage from two cameras: sync them by the audio first.

## Cuts

1. **Cut between sentences, never in the middle of one.** Cut 0.1 s before the next sentence starts, so the new shot comes in already talking.
2. **Never the same camera twice in a row.** Coming back from a screen or a graphic, use the camera other than the last one.
3. **Hide joins between takes** by cutting to the other camera.
4. **No transitions between A and B**: always a hard cut. Fades only into full-screen cards, and soft transitions between related B-roll.
5. **Punch-in** (115 to 125 %) on A for a question or a punchline, back to the wide shot on the next sentence.
6. Pick a take by how well it joins the next sentence, not only by how it sounds alone.

## Pace

- Presenter shots: **4 to 8 s**. Never more than 15 s without a change (cut, card or zoom).
- Numbers, transitions and jokes: **1.5 to 3 s**, in their own shot.
- **Screen recordings** in micro-cuts of 0.5 to 2 s on what matters, with a highlight box. Never more than 10 s of a still screen.
- **The presenter is never gone more than a few seconds** in long videos: on screens and graphics they stay in a window, bottom right, with an accent border.
- Target: a change every 5 to 7 s on average. Shorts can go faster in the hook and must slow down after it: one idea per frame.

## Structure

The user decides the structure (step 2). When they ask for one, a shape that works for explainers:

1. **Hook** (5 to 20 s): a strong line or the result, and who is talking (name card the first time, if the profile has a name).
2. **Promise:** what the viewer gets, and something concrete that comes at the end. Keep it.
3. **The method**, each part with a full-screen chapter card (2 to 3 s, with a one-line summary).
4. **Proof:** before and after, or the result full screen.
5. **Recap**, call to action and a question for the comments.

## Text over the presenter

Four kinds, each with its job:

| Kind                                                                     | For                                                  | Where                                                                                 |
| ------------------------------------------------------------------------ | ---------------------------------------------------- | ------------------------------------------------------------------------------------- |
| **Side card** (small uppercase label in the accent color, text under it) | A fact, a tip, a warning                             | On the free side of the shot. In B, on the side opposite to where the presenter looks |
| **Pill** (one short line)                                                | The key idea of the sentence                         | Bottom left or top, never centred over the face                                       |
| **Prompt box** (the exact text given to an AI)                           | Showing an instruction without cutting to the screen | Bottom, centred                                                                       |
| **Big word-by-word captions**                                            | Stressing a key sentence                             | Bottom left; the key word in an accent box                                            |

Rules:

- **Each element enters on its word**, not before or after. Place them with the word timestamps.
- **In:** fade plus a short slide (about 0.35 s). **Out:** fade of 0.3 s. It stays only while that is being said.
- In long videos, big captions only on key sentences (at most one every 30 s). Videos that play muted (shorts, LinkedIn, X) get captions throughout.
- **No text on or near the face.** Keep at least **120 px** (at 1080p) between any element and the head box (hair included) for as long as it is on screen, because the head moves. If it doesn't fit, shorten the text, move it, or make it a full-screen graphic.
- Every number said out loud gets its card or list item.
- Readable on a phone: titles at least 5 % of the frame height, text 3 %.

## Full-screen graphics

- **Chapter cards:** "Step 0N" small and the title big, on the brand background with a radial glow (never a full-screen linear gradient: it bands when compressed).
- **Side-by-side comparisons:** before and after, raw and edited.
- **Lists that fill point by point**, with a check in the accent color when a point is resolved.
- Numbers in the display font and the accent color.

## B-roll

- Only where it **shows what is being said**, not as decoration. Never on top of a stretch that already has a graphic.
- Real screens and the user's own material beat generated or stock footage.
- Generated B-roll prompts: **name the camera, not the mood** ("50 mm prime, slow push-in", not "cinematic"); one subject, one place, one action; no text, logos or faces; last line "no music".
- **B-roll is silent.** Measure the audio of every clip and strip music.

## Sound

- **Voice:** clean, in front of everything. Integrated around -14 to -16 LUFS.
- **Music:** a calm bed without a strong beat, **about 25 to 30 dB under the voice**, lower while talking. It can rise a little in the hook and in stretches without voice, and goes out in the last second.
- **Effects:** soft, always under the voice and tied to what appears:
  - a short **pop** when an element comes in (card, pill, list item);
  - a short **tone** when a word is highlighted or a check appears;
  - a **chime** on chapter cards and notifications;
  - a **click** on every visible click in a screen recording;
  - a key click every other typed character.
- Effects come from a **sound map**: a list with the time of each effect and what triggers it. Nothing by ear.

## Never

- Text on the face or within 120 px of the head.
- Two shots in a row from the same camera.
- Cutting between A and B mid-sentence.
- Decorative transitions between cameras (wipes, spins, cubes).
- An element or effect that arrives before or after its word.
- Music inside B-roll.
- Generic template graphics that ignore the brand.

## How to work with the user

1. **Plan before building, and wait for approval** of each: cut list, graphics map, B-roll map, sound map (all in CUTS.md).
2. The cut list says, for each sentence, which shot and why.
3. Check the real render before showing a draft: every shot, every card on its word, nothing out of frame.
4. **Drafts at low quality**; the final render only after approval.
5. **Ask before spending credits** and say how much.
6. **Check your own work:** cameras from the same audio with no drift, elements on their word, no music in B-roll, nothing outside the frame.
7. When the user asks for a change, change only that. If something else should change, ask.
8. Say what wasn't asked but is needed (a credit line, a number to verify, a third-party logo).

## Formats

- **16:9** for YouTube, X and websites.
- **9:16** (vertical): presenter centred and tighter, text top and bottom, never on the sides. Captions throughout, because it plays muted. See `references/shorts.md`.
- **1:1 and 4:5:** like vertical, with less room top and bottom.
