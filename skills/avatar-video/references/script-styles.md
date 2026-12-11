# Script styles

Offered in step 1, kept for the whole script. They are starting points, not templates: the user decides what the video says and in what order, and the style only sets how it sounds. Offer them with their example line, propose the one that fits the destination and the reference (if any), and let the user pick, mix two ("Friend chat with a Storyteller hook") or describe their own: then write its rules in the same shape as below, show them, and save them in `<profile>/styles.md` once approved, so their next videos can use it.

Every style keeps the profile's copy rules and lines short enough to cut on (one idea per line, one line per row of `script.md`). "Usual shape" is what tends to work for that style; the user's own structure always wins.

The example line is the same idea in every style, so the difference shows: _most AI tools only quote the first page of Google_ (swap it for a line from the user's own topic when showing the options).

## Friend chat

- **When:** YouTube explainers, personal brand, anything that should feel like advice from someone who did it.
- **Sounds like:** telling a friend over coffee. Contractions, short sentences, questions out loud, the odd "Look", "So", "Here's the thing". Numbers said the way people say them ("about seven hundred times").
- **Never:** "Step one" or "One, Two, Three" read like a list; "In this video we will"; textbook words.
- **Usual shape:** hook tied to the thumbnail, why it matters, the promise, the steps as chapters, close back to the thumbnail, subscribe.
- **Delivery:** voice speed 0.94; A and B alternate often; B for the asides and the good news.
- **Example:** "So here's the thing. AI doesn't read page two. If you're not on page one, you don't exist."
- Worked example: `examples/long-video-gen.py`.

## Presentation

- **When:** company videos, product launches, results, anything shown to clients or investors.
- **Sounds like:** a confident keynote. Complete sentences, no slang, precise numbers with their source, a clear thesis repeated at the end.
- **Never:** jokes that need the face to land, "guys", filler like "basically".
- **Usual shape:** thesis, context with one number, three points each with evidence, what it means for the viewer, call to action.
- **Delivery:** speed 0.92 to 0.95; longer A shots, fewer cuts; graphics carry the numbers (numbered cards, charts).
- **Example:** "Most AI assistants cite only pages that rank on the first page of Google. Below that, a brand is effectively invisible."

## Podcast

- **When:** longer videos (8 minutes or more), opinion, news commentary, interviews.
- **Sounds like:** thinking out loud. Longer riffs, tangents that come back, "I think", "honestly", reacting to its own points. One host by default; two hosts need a second voice and a second avatar or a voice-only guest (ask, and count the extra credits).
- **Never:** tight scripted lists; a hook that sounds like an ad.
- **Usual shape:** cold open with the most interesting line, topic intro, 2 to 4 segments each opening with a question, a personal take, sign-off.
- **Delivery:** speed 0.96 to 1.0; few cuts (B on reactions); lower music; on-screen text only for names, numbers and quotes.
- **Example:** "And honestly, this surprised me. You'd think AI reads everything, right? It doesn't. It reads page one, and that's it."

## Tutorial

- **When:** how-to videos, setup guides, anything the viewer follows along with.
- **Sounds like:** a patient teacher at the viewer's side. Imperatives ("open", "paste", "click"), one action per sentence, says what they'll see before showing it, checks in ("you should see a green tick").
- **Never:** skipping a click; two actions in one line; jargon without saying what it is the first time.
- **Usual shape:** what you'll have at the end (shown first), what you need, the steps numbered on screen, a check after each, common mistakes, recap.
- **Delivery:** speed 0.92; mostly screen recordings with the avatar in a window (PIP); numbered step cards; A only for the intro, transitions and outro.
- **Example:** "Open Google and search your topic. Now look at the first ten results. That's all the AI will ever read."

## Storyteller

- **When:** case studies, founder stories, a hook that needs tension, short films for social.
- **Sounds like:** narrating a story. Past tense, a person or company with a problem, scenes with detail, a turn, a lesson. Suspense before the reveal.
- **Never:** giving away the ending in the first line; a list of features.
- **Usual shape:** a moment of trouble, how it got there, the attempts that failed, the turn, the result in a number, the lesson for the viewer, call to action.
- **Delivery:** speed 0.9 to 0.94 with longer pauses before the reveals; B for the tense lines, A for the lesson; music that builds.
- **Example:** "We'd written forty posts. Good ones. And ChatGPT had never quoted a single line. Then we checked where they ranked."

## Adding a style

Ask the user for the name, a video or channel that sounds like it, and who it's for. Write When, Sounds like, Never, Usual shape, Delivery and an Example line with the same idea as above, show it, and add it to `<profile>/styles.md` once they approve it.
