# Shot analysis: a 9:32 avatar tutorial made with HeyGen Avatar 6

Source: a public tutorial video about HeyGen Avatar 6 (full video, 9:32), used as the reference for one of our own videos.
Shot by shot detail: `shots.csv` (62 shots, one row each, with the columns `kind, block, framing, expression, gesture, on_screen_text, sound_effect` and what is said).

## Key fact

At 1:33 the presenter reveals that what you are watching is their avatar, and at the close asks the viewer whether they forgot they were watching an avatar the whole time. The entire video is made with Avatar 6, so the pattern can be reproduced with the tool.

## Structure

| Block                                                  | Time         | Length | Shots | Average cut |
| ------------------------------------------------------ | ------------ | ------ | ----- | ----------- |
| Cold hook + montage of looks + title                   | 0:00 to 0:23 | 23 s   | 2     | 11.5 s      |
| Announcement, problem and the three things that change | 0:23 to 2:36 | 2:13   | 20    | 6.7 s       |
| Creating your avatar (quick version)                   | 2:36 to 3:40 | 1:04   | 9     | 7.1 s       |
| Step 01: the look                                      | 3:40 to 4:26 | 46 s   | 10    | 4.6 s       |
| Step 02: the script                                    | 4:26 to 5:24 | 58 s   | 6     | 9.6 s       |
| Step 03: the delivery and generating                   | 5:24 to 7:33 | 2:09   | 4     | 32 s        |
| Result in full screen                                  | 7:33 to 8:04 | 31 s   | 1     | 31 s        |
| Editing (HeyGen's fix and magic edit tools)            | 8:04 to 8:31 | 27 s   | 2     | 14 s        |
| 3 tips, recap and call to action                       | 8:31 to 9:32 | 1:00   | 7     | 8.6 s       |

The shape: hook, problem, solution in 3 points, tutorial in 3 numbered steps, proof (the result), 3 tips, recap with checks, call to action and a closing question for the comments. Everything comes in threes.

## Rhythm

- 62 shots in 9:32: one cut every 9.2 s on average. But the rhythm changes by block: fast (5 to 7 s) while the presenter talks, slow while the interface is shown.
- Screen time: presenter 39 % (3:42), interface recording 42 % (4:02), graphics and sample videos 19 %.
- Camera A (front, wide): 16 shots, average 6.8 s. Camera B (3/4, tighter): 14 shots, average 6.8 s. The two carry the same weight.
- Never two shots in a row from the same camera. When an interface shot or a graphic sits in between, the return to the presenter also switches camera.
- Shortest presenter shot: 1.6 s (the short line that hands over to the demo). Longest: 14.9 s (the final recap).
- The interface is allowed very long shots: 1:54 in a row in Step 03, with zooms and pans so it doesn't feel static.

## Rules it follows

1. **One cut per idea.** Each new sentence or numbered point changes camera.
2. **A to open and to hand over, B to develop and for the good news.** A when announcing the three things, when moving on to making the video, when introducing the three tips and on the joke about taking a break. B when explaining the fix, giving the good news, saying the personal avatar is ready and asking the viewer whether the result looks good.
3. **Numbers come with fingers and a card.** When the presenter counts the three things, the three tips or the third point, they hold up their fingers while a numbered card (01, 02, 03) appears at the same moment.
4. **The gesture goes with the word.** Fingers to count, pointing when referring to a spot on screen or to a link, hand on the chest on the emotional lines (for example when saying that emotion is carried by the voice), hands together in the transitions.
5. **Full-screen chapter cards** (the step number with the step name, one per step) of 2 to 6 s. They mark each step and give the viewer a breather.
6. **The presenter cuts in between interface blocks** to warn, sum up, share a secret or make a joke. They never explain the interface on camera: they explain it in voice over on top of the recording.
7. **Lists come in item by item and get ticked off** with a green check as each one is solved; the final recap repeats the list with a check next to each of the three steps.
8. **Digital zoom for variety** without a third camera (shot 14, a crop of A), and on the interface to direct the eye.
9. **Proof instead of promise.** It shows the generated video in full (31 s) in full screen, with its own script in which the avatar counts 1, 2, 3 on its fingers: it demonstrates what was just explained.

## Expressions by kind of line

| Kind of line                                             | Expression and gesture                              | Camera                        |
| -------------------------------------------------------- | --------------------------------------------------- | ----------------------------- |
| Hook / announcement                                      | open mouth, big smile, open hands toward the camera | A                             |
| Problem                                                  | serious neutral, hands together                     | B                             |
| Contrast                                                 | hand to one side, then to the other                 | A                             |
| Solution / good news                                     | broad smile, hands forward                          | B                             |
| Listing                                                  | fingers counting, eyebrows up                       | A, or a tight B on the number |
| Warning (a line asking the viewer to remember something) | serious, a hand that marks the point                | A                             |
| Secret / tip                                             | knowing look, leans in a little                     | A                             |
| Acted examples                                           | expressive, acts out each example (counts, points)  | B                             |
| Irony / humour (the break joke)                          | relaxed, hands on the chest                         | A                             |
| Emotion                                                  | warm, hand on the chest                             | B                             |
| Rhetorical or closing question                           | proud or playful smile; waves goodbye               | B or A                        |

## How to replicate it with your avatar

1. **Two angles of the same look**: a wide front one (A) and a tighter 3/4 one (B), same set and same clothes. A third look in a different set works for demos and for the result.
2. **Write the script in blocks of three** (3 problems or things, 3 steps, 3 tips) and number them out loud: one, two, three. Avatar 6 reads the script and raises the fingers.
3. **Give each line an A or a B**, alternating, following the table above. 4 to 8 s per shot; numbers and transitions, 1.5 to 2.5 s.
4. **Leave a few seconds between strong moments** (the video itself says so in its second tip): if they come too close together, the avatar has no time to make each gesture.
5. **For tutorials**, record the screen and add the voice over; cut to the presenter only to warn, sum up or make a joke. Add zooms to the recording every 5 to 10 s.
6. **Add cards**: a numbered one with each point, a full-screen chapter card for each step, and a recap with checks at the end.
7. **Close** with a recap, a call to action pointing to the description on B, and a question for the comments on A with a wave.

## Audio: voice, music and effects

Separated with Demucs (`audio/sep/htdemucs/full/vocals.wav` and `no_vocals.wav`); levels per shot in `audio/levels_per_shot.csv` and effects in `audio/effects.csv`.

- **Background music through the whole video** (99 % of the time), cut at the end (9:30).
- **Always about 17 dB under the voice.** Voice around -15 dB and music around -31 dB, the same on A, on B, on the interface and on the graphics.
- **Almost no ducking.** In the pauses the music only rises about 2 dB. It is a steady, calm bed, not music that goes up and down.
- **The music drops at specific moments**, to give weight to what is said: while the problem is explained (0:23 to 0:41, down to 25 to 30 dB under the voice), on the rhetorical question about the result (1:44), on the warning line (3:02), on the timer (5:18) and while the result video plays (7:33 to 8:04).
- **Sound effects: there are three kinds**, mixed with the music and at its same level (which is why the first pass, which looked for loud hits, only found the ones in the intro). List in `audio/effects.csv`.
  1. **Confirmation "ding"** every time a green check appears or something is shown as done: a pure, clean tone (2.66 kHz) of 0.7 to 1.1 s, always the same sound. 13 times: the list being ticked off (0:50), the check on the repetitive motion item (2:03), the photo approval label (2:23), the recording step (2:54), the verification label (3:34), the label saying the personal avatar is ready (3:37), the card revealing a new set with the same person (4:23), leaving the video generation screen (7:24), the checked lines of tips 01 and 03 (8:44, 8:59), the recap with a check on each of the three steps (9:13), and the click on the like button and the end screen (9:28, 9:30). It plays at the same time as the check appears (±0.1 s).
  2. **Short click on some sequence changes**: about 0.05 to 0.1 s long, right on the cut (from -0.2 to +0.2 s). The clearest: 1:17.6, when going back from the tight close-up to the wide shot (0.1 s after the cut), and the entry to each Step (3:40, 3:47, 4:26, 4:28). It is not on every cut: almost never between cameras A and B, but yes when entering or leaving a block (Step card, interface, final recap).
  3. **Mouse clicks in the interface recording**: short and dry on every click of the demo, mostly in Steps 01 and 02 (3:45 to 4:51) and in the editing part (8:08 to 8:19).
- The intro (0:00 to 0:27) is separate: hits on each change of the montage and two loud impacts on the Avatar 6 title (0:17 and 0:21 to 0:22).
- The hits at 1:15.8 and 1:17.2 that sound like effects belong to the music itself (its snare plays every 1.3 s and the loop repeats every 5.3 s bar). The cuts are not timed to the music.

To replicate it: calm, steady music about 17 dB under the voice, dropped 5 to 10 dB on the key lines. Use a single soft "ding" for each check or "done" label, mouse clicks in the demos and a short click or a very quiet _whoosh_ when entering each block. Loud hits only in the intro and on the title.

How it was measured: voice and music were separated with Demucs. The music loop was subtracted from the high-frequency envelope (above 2.5 kHz) by comparing each point with the same point one, two and three bars before and after. The "ding" was searched for as a sustained pure tone (`loop_residual.py`, `effects_loop.py`, `ding_search.py`). Whatever the loop doesn't explain is in `audio/peaks_without_loop.csv` (374 peaks, with noise where the music changes section). `audio/effects.csv` is the reviewed list.

## To check

- At 0:53 the graphic shows one percentage (40 %) and the transcript gives another (84 %). One of the two was misheard or misread. Check it before quoting it.
- Transcript times are approximate (±1 s); camera cuts are exact. The text from 4:26 to 5:30 and from 8:28 to the end was transcribed again separately because the first pass repeated itself.
- The soft effects were detected by measuring, not by listening. The dings are certain (the same sound 13 times, always with a check on screen). The cut clicks and interface clicks have medium confidence. There may be very soft _whooshes_ on the card entries that blend into the music.
- The expressions and gestures of the new shots come from 3 frames per shot: the overall tone is reliable, but some brief gestures may be missing.
